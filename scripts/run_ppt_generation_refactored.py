#!/usr/bin/env python3
"""
Hyper-PPT Generation Workflow (Refactored)
==========================================
使用 ClaudeSDKClient 实现 1 Architect + 10 Workers 并行生成 PPT

核心改进:
1. ClaudeSDKClient 封装多轮对话
2. 每轮可验证 + 自动修复
3. 更清晰的 Token 追踪
4. 更好的并行控制

目标: 总时间 < 3 分钟

Usage:
    python run_ppt_generation_refactored.py "你的演示主题"
"""

import asyncio
import json
import sys
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

# Load environment variables
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

# Local imports
from context_assembly import build_worker_prompt_a
from claude_sdk_client import (
    ClaudeSDKClient,
    TokenUsage,
    TurnStatus,
    JsonValidator,
    TsxValidator,
    GenerationStats,
    run_architect_optimized,
    run_workers_parallel_optimized,
)


# === Configuration ===
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
LOGS_DIR = PROJECT_ROOT / "scripts" / "logs"

# Timing targets
ARCHITECT_TIMEOUT = 60
WORKER_TIMEOUT = 90
TOTAL_TIMEOUT = 180


# ============================================================
# Logging Setup
# ============================================================

def setup_logger(topic: str) -> logging.Logger:
    """Setup logger for the generation run."""
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in topic)[:30]

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"{run_id}_{safe_topic}.log"

    logger = logging.getLogger(f"PPT_{run_id}")
    logger.setLevel(logging.DEBUG)
    logger.handlers = []

    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter('%(message)s'))
    logger.addHandler(console_handler)

    return logger


def print_header(title: str):
    """Print section header."""
    line = "=" * 60
    print(f"\n{line}")
    print(f"  {title}")
    print(line)


def print_progress(prefix: str, message: str, color: str = ""):
    """Print progress with color."""
    colors = {
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "red": "\033[91m",
        "reset": "\033[0m"
    }
    c = colors.get(color, "")
    r = colors["reset"] if c else ""
    print(f"{c}{prefix}{r} {message}")


# ============================================================
# Architect Agent (Refactored)
# ============================================================

async def run_architect_v2(
    topic: str,
    logger: logging.Logger
) -> tuple[Optional[dict], TokenUsage]:
    """
    Architect Agent with ClaudeSDKClient.

    2-turn flow:
    - Turn 1: Generate complete blueprint
    - Turn 2: Validate and fix if incomplete
    """
    print_header("PHASE 1: Architect Agent - Blueprint Generation")
    print(f"   Topic: {topic}")

    start_time = time.time()

    client = ClaudeSDKClient(
        model="opus",
        system_prompt="""你是PPT蓝图的艺术总监 (Style A: Premium Business)。

你的任务是生成完整的10页JSON蓝图，包含:
- global_style: 主题、强调色、排版模式
- global_budgets: 装饰、动效、颜色预算
- slides[]: 10页的视觉合同

必须使用 Write 工具保存到 blueprint_output.json。""",
        cwd=str(PROJECT_ROOT),
        allowed_tools=["Write"],
        max_turns_per_query=2,
        logger=logger
    )

    # Turn 1: Generate
    generate_prompt = f"""为主题 "{topic}" 生成10页PPT蓝图JSON。

## 完整 Schema

```json
{{
  "global_style": {{
    "base_theme": "dark_premium",
    "accent_color": "#3b82f6",
    "typography_mode": "editorial"
  }},
  "global_budgets": {{
    "color_budget_total": 3,
    "decor_budget_max": 2,
    "motion_budget_max": 6,
    "loop_animation_allowed": false
  }},
  "design_system": {{
    "primary_color": "#3b82f6",
    "background": "bg-slate-900",
    "text_primary": "text-white"
  }},
  "slides": [
    {{
      "index": 1,
      "type": "cover",
      "title": "震撼标题",
      "subtitle": "副标题",
      "bullets": ["要点1", "要点2"],
      "image_query": "technology office",
      "visual_intent": "dramatic",
      "layout_contract": {{
        "hero_ratio": 0.6,
        "density": 0.2,
        "structure": "single_hero"
      }},
      "anchor_type": "image",
      "allowed_component_families": ["Images", "Typography"],
      "data_viz_spec": null
    }}
  ]
}}
```

## 10 页类型规划

| Index | Type | visual_intent | anchor_type |
|-------|------|---------------|-------------|
| 1 | cover | dramatic | image |
| 2 | hook | dramatic | big_number |
| 3 | problem | editorial | chart |
| 4 | insight | data_heavy | chart |
| 5 | solution | minimal | image |
| 6 | product | product_hero | 3d |
| 7 | proof | data_heavy | chart |
| 8 | roadmap | editorial | chart |
| 9 | team | minimal | image |
| 10 | cta | dramatic | big_number |

## 关键要求

1. **必须生成完整 10 页**
2. **JSON 必须正确闭合**
3. **每页必须有**: visual_intent, layout_contract, anchor_type, allowed_component_families
4. **使用 Write 保存到 blueprint_output.json**

开始生成!"""

    validator = JsonValidator(
        required_keys=["slides", "global_style", "global_budgets"],
        min_items={"slides": 10}
    )

    print_progress("   [TURN 1]", "Generating blueprint...", "blue")
    result1 = await client.turn(generate_prompt, validator)

    # Check if validation passed
    if result1.status == TurnStatus.VALIDATION_FAILED:
        # Turn 2: Fix
        errors_text = "\n".join(f"- {e}" for e in result1.validation_errors)
        fix_prompt = f"""蓝图验证失败，请修复以下问题:

{errors_text}

要求:
1. 补全缺失的页面 (必须有完整10页)
2. 确保 JSON 格式正确闭合
3. 重新用 Write 保存到 blueprint_output.json"""

        print_progress("   [TURN 2]", f"Fixing issues: {len(result1.validation_errors)} errors", "yellow")
        result2 = await client.turn(fix_prompt, validator)
    else:
        result2 = result1

    elapsed = time.time() - start_time

    # Get conversation result
    conv = client.get_conversation_result()

    # Parse blueprint
    blueprint = None
    if conv.success:
        for turn in reversed(conv.turns):
            content = turn.get_write_content(".json")
            if content:
                try:
                    blueprint = json.loads(content)
                    break
                except json.JSONDecodeError:
                    continue

    # Fallback: read from file
    if not blueprint:
        blueprint_file = PROJECT_ROOT / "blueprint_output.json"
        if blueprint_file.exists():
            try:
                blueprint = json.loads(blueprint_file.read_text(encoding="utf-8"))
                logger.info("Blueprint loaded from file fallback")
            except Exception as e:
                logger.error(f"Failed to read blueprint file: {e}")

    if blueprint:
        # Save normalized blueprint
        output_path = PROJECT_ROOT / "blueprint_output.json"
        output_path.write_text(
            json.dumps(blueprint, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        slides_count = len(blueprint.get("slides", []))
        print_progress("   [SUCCESS]", f"Blueprint generated: {slides_count} slides in {elapsed:.1f}s", "green")
        print(f"   Tokens: {conv.total_tokens}")
    else:
        print_progress("   [FAILED]", f"Blueprint generation failed after {elapsed:.1f}s", "red")

    return blueprint, conv.total_tokens


# ============================================================
# Worker Agent (Refactored)
# ============================================================

async def run_worker_v2(
    slide_index: int,
    slide_blueprint: dict,
    global_style: dict,
    global_budgets: dict,
    logger: logging.Logger
) -> tuple[int, bool, str, TokenUsage]:
    """
    Worker Agent with ClaudeSDKClient.

    2-3 turn flow:
    - Turn 1: Read instructions + Generate code
    - Turn 2: Validate TSX output
    - Turn 3: Fix if validation failed (optional)
    """
    slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"
    slide_type = slide_blueprint.get("type", "content")
    visual_intent = slide_blueprint.get("visual_intent", "editorial")
    anchor_type = slide_blueprint.get("anchor_type", "chart")

    # Build worker prompt using context_assembly
    try:
        worker_prompt = build_worker_prompt_a(
            slide_index=slide_index,
            slide_blueprint=slide_blueprint,
            global_style=global_style,
            global_budgets=global_budgets
        )
    except Exception as e:
        logger.warning(f"Worker {slide_index}: Failed to build prompt: {e}")
        worker_prompt = f"""生成 slide_{slide_index}.tsx
类型: {slide_type}
标题: {slide_blueprint.get('title', '')}
使用 SlideWrapper + createFileRoute"""

    # Write prompt to temp file
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)
    prompt_file = tmp_dir / f"worker_{slide_index}_prompt.md"
    prompt_file.write_text(worker_prompt, encoding="utf-8")

    # Create client
    client = ClaudeSDKClient(
        model="opus",
        system_prompt="""你是顶级React设计师，专注于生成高质量的TSX幻灯片代码。

规则:
1. 代码第一行必须是 import 语句
2. 必须使用 createFileRoute 注册路由
3. 必须使用 SlideWrapper 包裹内容
4. Write 工具使用相对路径: src/routes/slide_X.tsx
5. 禁止循环动画 (除非明确允许)""",
        cwd=str(PROJECT_ROOT),
        allowed_tools=["Read", "Write"],
        max_turns_per_query=3,
        logger=logger
    )

    # Define validator
    forbidden = ["repeat: Infinity"] if not global_budgets.get("loop_animation_allowed", False) else []
    validator = TsxValidator(
        required_imports=["createFileRoute", "SlideWrapper"],
        forbidden_patterns=forbidden,
        min_lines=25
    )

    # Turn 1: Generate
    generate_prompt = f"""请执行以下步骤:

1. 读取 .tmp/worker_{slide_index}_prompt.md 获取完整的设计规范
2. 根据规范生成 TSX 代码
3. 使用 Write 工具保存到 src/routes/slide_{slide_index}.tsx

页面信息:
- 索引: {slide_index}
- 类型: {slide_type}
- 视觉意图: {visual_intent}
- 锚点类型: {anchor_type}
- 标题: {slide_blueprint.get('title', '')}

开始!"""

    print_progress(f"   [W{slide_index}]", f"Generating ({slide_type}, {visual_intent})...", "yellow")

    result = await client.turn_with_retry(
        prompt=generate_prompt,
        validator=validator,
        max_retries=1,
        fix_prompt_template=f"""代码有问题，请修复:

{{errors}}

重新生成并保存到 src/routes/slide_{slide_index}.tsx

代码必须:
1. 第一行是 import
2. 包含 createFileRoute('/slide_{slide_index}')
3. 使用 SlideWrapper 包裹
4. 符合 Style A 的设计规范"""
    )

    conv = client.get_conversation_result()

    # Ensure file exists locally (handle remote path issue)
    if conv.success:
        content = result.get_write_content(".tsx")
        if content and not slide_file.exists():
            slide_file.parent.mkdir(parents=True, exist_ok=True)
            slide_file.write_text(content, encoding="utf-8")
            logger.info(f"Worker {slide_index}: Local write fallback applied")

    if conv.success:
        print_progress(f"   [W{slide_index}]", f"Success ({conv.total_tokens.total} tokens)", "green")
        return (slide_index, True, "", conv.total_tokens)
    else:
        error_msg = "; ".join(conv.errors)[:100] or "Unknown error"
        print_progress(f"   [W{slide_index}]", f"Failed: {error_msg}", "red")
        return (slide_index, False, error_msg, conv.total_tokens)


# ============================================================
# Parallel Workers (Refactored)
# ============================================================

async def run_workers_parallel_v2(
    blueprint: dict,
    logger: logging.Logger,
    max_concurrent: int = 10
) -> tuple[list[int], list[str], float, TokenUsage]:
    """
    Run 10 Worker Agents in parallel with ClaudeSDKClient.
    """
    print_header("PHASE 2: Worker Agents - Parallel Slide Generation")

    slides = blueprint.get("slides", [])
    global_style = blueprint.get("global_style", {
        "base_theme": "dark_premium",
        "accent_color": "#3b82f6",
        "typography_mode": "editorial"
    })
    global_budgets = blueprint.get("global_budgets", {
        "color_budget_total": 3,
        "decor_budget_max": 2,
        "motion_budget_max": 6,
        "loop_animation_allowed": False
    })

    print(f"   Blueprint: {len(slides)} slides")
    print(f"   Style: {global_style.get('base_theme')}, Accent: {global_style.get('accent_color')}")
    print(f"   Budgets: decor={global_budgets.get('decor_budget_max')}, motion={global_budgets.get('motion_budget_max')}")

    start_time = time.time()
    semaphore = asyncio.Semaphore(max_concurrent)

    async def bounded_worker(idx: int, slide_bp: dict):
        async with semaphore:
            return await run_worker_v2(
                slide_index=idx,
                slide_blueprint=slide_bp,
                global_style=global_style,
                global_budgets=global_budgets,
                logger=logger
            )

    # Create tasks
    tasks = []
    for i in range(1, 11):
        slide_bp = slides[i-1] if i <= len(slides) else {
            "index": i,
            "type": "placeholder",
            "title": f"Slide {i}"
        }

        # Ensure required fields
        if "visual_intent" not in slide_bp:
            type_to_intent = {
                "cover": "dramatic", "hook": "dramatic", "cta": "dramatic",
                "problem": "editorial", "insight": "data_heavy", "proof": "data_heavy",
                "solution": "minimal", "product": "product_hero", "team": "minimal",
                "roadmap": "editorial"
            }
            slide_bp["visual_intent"] = type_to_intent.get(slide_bp.get("type"), "editorial")

        if "anchor_type" not in slide_bp:
            type_to_anchor = {
                "cover": "image", "hook": "big_number", "problem": "chart",
                "insight": "chart", "solution": "image", "product": "3d",
                "proof": "chart", "roadmap": "chart", "team": "image", "cta": "big_number"
            }
            slide_bp["anchor_type"] = type_to_anchor.get(slide_bp.get("type"), "chart")

        if "allowed_component_families" not in slide_bp:
            anchor = slide_bp["anchor_type"]
            if anchor == "chart":
                slide_bp["allowed_component_families"] = ["Charts", "Typography"]
            elif anchor == "image":
                slide_bp["allowed_component_families"] = ["Images", "Typography"]
            elif anchor == "3d":
                slide_bp["allowed_component_families"] = ["3D", "Typography"]
            else:
                slide_bp["allowed_component_families"] = ["Typography"]

        tasks.append(bounded_worker(i, slide_bp))

    # Execute in parallel
    print("\n   Starting parallel execution...")
    results = await asyncio.gather(*tasks, return_exceptions=True)

    elapsed = time.time() - start_time

    # Process results
    successful = []
    errors = []
    total_tokens = TokenUsage()

    for result in results:
        if isinstance(result, Exception):
            errors.append(f"Exception: {str(result)}")
        elif isinstance(result, tuple):
            slide_idx, success, error, worker_tokens = result
            total_tokens = total_tokens + worker_tokens
            if success:
                successful.append(slide_idx)
            else:
                errors.append(f"Slide {slide_idx}: {error}")

    # Verify files
    print("\n   File verification:")
    for i in range(1, 11):
        slide_file = ROUTES_DIR / f"slide_{i}.tsx"
        if slide_file.exists():
            size = len(slide_file.read_text(encoding="utf-8"))
            status = "OK" if i in successful else "WARN"
            print(f"     slide_{i}.tsx: {size} bytes [{status}]")
        else:
            print(f"     slide_{i}.tsx: NOT FOUND")

    print(f"\n   Results: {len(successful)}/10 successful in {elapsed:.1f}s")
    print(f"   Tokens: {total_tokens}")

    return successful, errors, elapsed, total_tokens


# ============================================================
# Main Workflow
# ============================================================

async def main(topic: str) -> GenerationStats:
    """
    Main workflow: Architect + 10 Parallel Workers (Refactored)
    """
    logger = setup_logger(topic)

    print_header("Hyper-PPT Generation (Refactored)")
    print(f"   Topic: {topic}")
    print(f"   Target: < {TOTAL_TIMEOUT}s")
    print(f"   Project: {PROJECT_ROOT}")

    stats = GenerationStats()
    total_start = time.time()

    # Ensure directories exist
    ROUTES_DIR.mkdir(parents=True, exist_ok=True)

    # Phase 1: Architect
    arch_start = time.time()
    blueprint, arch_tokens = await run_architect_v2(topic, logger)
    stats.architect_time_seconds = time.time() - arch_start
    stats.architect_tokens = arch_tokens

    if not blueprint:
        print_progress("   [ABORT]", "Architect failed, cannot continue", "red")
        stats.total_time_seconds = time.time() - total_start
        stats.print_summary()
        return stats

    # Phase 2: Workers
    worker_start = time.time()
    successful, errors, worker_time, worker_tokens = await run_workers_parallel_v2(
        blueprint, logger
    )
    stats.worker_time_seconds = time.time() - worker_start
    stats.worker_tokens = worker_tokens
    stats.slides_generated = len(successful)
    stats.slides_failed = 10 - len(successful)

    stats.total_time_seconds = time.time() - total_start

    # Final summary
    print_header("Generation Complete!")

    if stats.total_time_seconds < TOTAL_TIMEOUT:
        print_progress("   [TARGET]", f"Achieved! {stats.total_time_seconds:.1f}s < {TOTAL_TIMEOUT}s", "green")
    else:
        print_progress("   [TARGET]", f"Missed: {stats.total_time_seconds:.1f}s > {TOTAL_TIMEOUT}s", "yellow")

    stats.print_summary()

    # Save stats to log
    stats_file = LOGS_DIR / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_stats.json"
    stats_file.write_text(
        json.dumps(stats.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return stats


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hyper-PPT Generation (Refactored)")
    parser.add_argument("topic", nargs="?", default="AI 驱动的智能办公平台", help="Presentation topic")
    parser.add_argument("--concurrent", "-c", type=int, default=10, help="Max concurrent workers")

    args = parser.parse_args()

    stats = asyncio.run(main(args.topic))

    # Exit code based on success rate
    sys.exit(0 if stats.success_rate >= 0.8 else 1)
