#!/usr/bin/env python3
"""
Hyper-PPT Generation Workflow - Single Worker with Template Support
====================================================================
使用精简提示词系统 + 可选风格模板，生成干净、专业的 PPT

核心改进：
- 砍掉 80% 选项，只保留核心组件
- 禁止装饰元素 (GradientOrb, FloatingShape 等)
- 禁止 3D 元素
- 禁止循环动画
- 支持多种风格模板 (--template 参数)

Usage:
    python run_ppt_generation_single_worker.py "你的演示主题"
    python run_ppt_generation_single_worker.py "主题" --template luminex
"""

import asyncio
import json
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
from dataclasses import dataclass

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage, ToolUseBlock

# === Configuration ===
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# Prompt files
CONTEXT_PACK_CLEAR = PROMPTS_DIR / "context_pack_clear.json"
ARCHITECT_PROMPT = PROMPTS_DIR / "architect_prompt_final_clear.md"
WORKER_PROMPT = PROMPTS_DIR / "worker_prompt_template_clear.md"

# Style templates
TEMPLATES = {
    "default": None,  # Use context_pack_clear.json defaults (blue accent)
    "luminex": PROMPTS_DIR / "ppt_template_1.md",  # Red business style
}


def print_progress(prefix: str, message: str, color: str = ""):
    colors = {"green": "\033[92m", "yellow": "\033[93m", "blue": "\033[94m", "red": "\033[91m", "reset": "\033[0m"}
    c = colors.get(color, "")
    r = colors["reset"] if c else ""
    print(f"{c}{prefix}{r} {message}")


@dataclass
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0
    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens
    def __add__(self, other: 'TokenUsage') -> 'TokenUsage':
        return TokenUsage(self.input_tokens + other.input_tokens, self.output_tokens + other.output_tokens)


@dataclass
class GenerationResult:
    success: bool
    blueprint: dict | None
    slides_generated: list[int]
    total_time_seconds: float
    architect_time_seconds: float
    worker_time_seconds: float
    errors: list[str]
    token_usage: TokenUsage = None


async def run_architect(topic: str) -> tuple[dict | None, TokenUsage]:
    """Phase 1: Generate blueprint JSON using clear architect prompt."""
    token_usage = TokenUsage()
    print("\n" + "="*60)
    print("PHASE 1: Architect - 生成蓝图 (Clear Version)")
    print("="*60)

    start_time = time.time()

    # Load architect prompt template
    architect_template = ARCHITECT_PROMPT.read_text(encoding="utf-8") if ARCHITECT_PROMPT.exists() else ""

    user_prompt = f"""为主题 "{topic}" 生成10页PPT蓝图。

{architect_template}

---

## 重要提醒
- 不要生成 3d_element 字段
- background 只能是 "bg-white"
- 内容要具体、有深度

用 Write 工具保存到 blueprint_output.json"""

    print_progress("   [ARCH]", "生成蓝图...", "blue")

    try:
        options = ClaudeAgentOptions(
            model="sonnet",
            system_prompt="你是PPT蓝图架构师。生成结构化JSON蓝图，用Write保存。",
            allowed_tools=["Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=1
        )

        blueprint_json = ""
        async for message in query(prompt=user_prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock) and block.name == "Write":
                        blueprint_json = block.input.get("content", "")
                        print("W", end="", flush=True)
                    elif isinstance(block, TextBlock):
                        print(".", end="", flush=True)
            elif isinstance(message, ResultMessage):
                if message.usage:
                    token_usage.input_tokens = message.usage.get('input_tokens', 0)
                    token_usage.output_tokens = message.usage.get('output_tokens', 0)

        elapsed = time.time() - start_time
        print(f"\n   Architect 完成 ({elapsed:.1f}s)")

        # Fallback: read from file if not captured
        if not blueprint_json:
            blueprint_file = PROJECT_ROOT / "blueprint_output.json"
            if blueprint_file.exists():
                blueprint_json = blueprint_file.read_text(encoding="utf-8")

        # Parse JSON
        clean = blueprint_json.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            clean = "\n".join(lines[1:-1] if lines[-1].strip() in ["```", "```json"] else lines[1:])
        if clean.startswith("json"):
            clean = clean[4:].strip()

        blueprint = json.loads(clean)

        # Ensure global_constraints exists
        if "global_constraints" not in blueprint:
            blueprint["global_constraints"] = {
                "background": "bg-white",
                "accent_color": "blue-600"
            }

        # Save normalized blueprint
        output_path = PROJECT_ROOT / "blueprint_output.json"
        output_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")

        print(f"   生成了 {len(blueprint.get('slides', []))} 页蓝图")
        return blueprint, token_usage

    except Exception as e:
        print(f"\n   Architect 失败: {e}")
        return None, token_usage


async def run_single_worker(blueprint: dict, template_name: str = "default") -> tuple[list[int], list[str], float, TokenUsage]:
    """Phase 2: Single Worker generates all slides using clear prompt system with optional template."""
    token_usage = TokenUsage()
    print("\n" + "="*60)
    print(f"PHASE 2: Worker - 生成幻灯片 (Template: {template_name})")
    print("="*60)

    slides = blueprint.get("slides", [])
    global_constraints = blueprint.get("global_constraints", {})

    # Create temp directory
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)

    # Load clear context pack
    context_pack = {}
    if CONTEXT_PACK_CLEAR.exists():
        context_pack = json.loads(CONTEXT_PACK_CLEAR.read_text(encoding="utf-8"))

    # Load worker prompt template
    worker_template = ""
    if WORKER_PROMPT.exists():
        worker_template = WORKER_PROMPT.read_text(encoding="utf-8")

    # Load style template if specified
    style_template = ""
    template_path = TEMPLATES.get(template_name)
    if template_path and template_path.exists():
        style_template = template_path.read_text(encoding="utf-8")
        print_progress("   [TEMPLATE]", f"加载风格模板: {template_name}", "blue")

    # Build slides JSON
    slides_json = json.dumps(slides, ensure_ascii=False, indent=2)
    constraints_json = json.dumps(global_constraints, ensure_ascii=False, indent=2)

    # Extract key sections from context pack
    components_whitelist = json.dumps(context_pack.get("components_whitelist", {}), ensure_ascii=False, indent=2)
    components_blacklist = json.dumps(context_pack.get("components_blacklist", []), ensure_ascii=False, indent=2)
    design_system = json.dumps(context_pack.get("design_system_fixed", {}), ensure_ascii=False, indent=2)
    animation_rules = json.dumps(context_pack.get("animation_rules", {}), ensure_ascii=False, indent=2)
    quality_checklist = json.dumps(context_pack.get("quality_checklist", []), ensure_ascii=False, indent=2)

    # Build style template section
    style_section = ""
    if style_template:
        style_section = f"""
---

## 风格模板 (重要! 必须严格遵循此风格)

{style_template}

---
"""

    # Build mega prompt
    mega_prompt = f"""# 生成 10 张专业风格幻灯片

{worker_template}

---

## 全局约束 (Architect 定义，必须遵守)

{constraints_json}
{style_section}
---

## 10 页蓝图数据

{slides_json}

---

## 允许的组件 (白名单)

{components_whitelist}

---

## 禁止的组件 (黑名单)

{components_blacklist}

---

## 固定设计系统

{design_system}

---

## 动画规则

{animation_rules}

---

## 质量检查清单

{quality_checklist}

---

## 输出要求 (关键!)

你必须使用 Write 工具依次生成 10 个 TSX 文件。每次调用 Write 工具时:
- file_path: 完整路径如 "src/routes/slide_1.tsx"
- content: 完整的 TSX 代码

依次生成:
1. src/routes/slide_1.tsx
2. src/routes/slide_2.tsx
3. src/routes/slide_3.tsx
4. src/routes/slide_4.tsx
5. src/routes/slide_5.tsx
6. src/routes/slide_6.tsx
7. src/routes/slide_7.tsx
8. src/routes/slide_8.tsx
9. src/routes/slide_9.tsx
10. src/routes/slide_10.tsx

每个文件必须:
1. 第一行是 import 语句 (import {{ createFileRoute }} from '@tanstack/react-router')
2. 使用 createFileRoute('/slide_X')
3. SlideWrapper className 符合模板风格
4. 无禁止组件 (GradientOrb, FloatingShape, Model3DShowcase 等)
5. 无循环动画 (repeat: Infinity)
6. 无内联颜色 style={{{{ color: '#xxx' }}}}
7. 代码简洁，每文件不超过 80 行

现在开始! 先用 Read 读取完整指令，然后立即开始用 Write 生成第一个文件。"""

    # Write to temp file
    prompt_file = tmp_dir / "worker_clear_prompt.md"
    prompt_file.write_text(mega_prompt, encoding="utf-8")

    start_time = time.time()

    try:
        print_progress("   [WORKER]", "生成中...", "yellow")

        options = ClaudeAgentOptions(
            model="sonnet",
            system_prompt="你是极简主义PPT开发者。生成干净、专业的React代码。禁止装饰元素、3D组件、循环动画。",
            allowed_tools=["Read", "Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=25
        )

        short_prompt = "读取 .tmp/worker_clear_prompt.md 获取完整指令，然后依次生成 10 个 slide 文件。"

        written_files = set()
        async for message in query(prompt=short_prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock) and block.name == "Write":
                        file_path = block.input.get("file_path", "")
                        if "slide_" in file_path and file_path.endswith(".tsx"):
                            try:
                                slide_num = int(file_path.split("slide_")[1].split(".")[0])
                                written_files.add(slide_num)
                                print_progress(f"   [W]", f"Slide {slide_num}", "green")
                            except:
                                pass
            elif isinstance(message, ResultMessage):
                if message.usage:
                    token_usage.input_tokens = message.usage.get('input_tokens', 0)
                    token_usage.output_tokens = message.usage.get('output_tokens', 0)

        elapsed = time.time() - start_time
        print(f"\n   Worker 完成 ({elapsed:.1f}s)")

        # Verify files
        successful = []
        errors = []

        # Forbidden patterns to check (base patterns)
        forbidden_patterns = [
            "GradientOrb",
            "FloatingShape",
            "DeconLine",
            "GeometricBackground",
            "Model3DShowcase",
            "Floating3DShapes",
            "repeat: Infinity",
        ]

        # Template-specific allowed backgrounds
        # Luminex template allows dark backgrounds for Hero/CTA pages
        if template_name == "default":
            forbidden_patterns.extend(["bg-black", "bg-gray-900", "bg-slate-900", "bg-[#0A0A0A]"])

        for i in range(1, 11):
            slide_file = ROUTES_DIR / f"slide_{i}.tsx"
            if slide_file.exists():
                content = slide_file.read_text(encoding="utf-8")
                if len(content) > 50 and "createFileRoute" in content:
                    # Check for forbidden patterns
                    has_forbidden = False
                    for pattern in forbidden_patterns:
                        if pattern in content:
                            errors.append(f"Slide {i}: 包含禁止元素 '{pattern}'")
                            has_forbidden = True
                            break
                    if not has_forbidden:
                        successful.append(i)
                else:
                    errors.append(f"Slide {i}: 内容不完整")
            else:
                errors.append(f"Slide {i}: 文件未生成")

        print(f"   结果: {len(successful)}/10 成功")
        print(f"   Tokens: {token_usage.input_tokens:,} in + {token_usage.output_tokens:,} out = {token_usage.total:,}")

        if errors:
            print(f"   警告:")
            for err in errors[:3]:  # Show first 3 errors
                print(f"     - {err}")

        return successful, errors, elapsed, token_usage

    except Exception as e:
        elapsed = time.time() - start_time
        print_progress("   [ERROR]", str(e), "red")
        return [], [str(e)], elapsed, token_usage


def launch_preview():
    """Launch dev server and browser."""
    print("\n" + "="*60)
    print("启动预览...")
    print("="*60)
    try:
        subprocess.Popen(["npm", "run", "dev"], cwd=str(PROJECT_ROOT), shell=True,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        webbrowser.open("http://localhost:5173")
        print_progress("   [OK]", "浏览器已打开", "green")
    except Exception as e:
        print_progress("   [ERROR]", f"预览启动失败: {e}", "red")


async def main(topic: str, template_name: str = "default") -> GenerationResult:
    """Main workflow."""
    print("\n" + "="*60)
    print("Hyper-PPT Generation - Template Mode")
    print(f"主题: {topic}")
    print(f"模板: {template_name}")
    print("="*60)

    total_start = time.time()
    errors = []

    # Phase 1: Architect
    architect_start = time.time()
    blueprint, arch_tokens = await run_architect(topic)
    architect_time = time.time() - architect_start
    total_tokens = arch_tokens

    if not blueprint:
        return GenerationResult(False, None, [], time.time() - total_start, architect_time, 0, ["Architect failed"], total_tokens)

    # Phase 2: Worker with template
    successful, worker_errors, worker_time, worker_tokens = await run_single_worker(blueprint, template_name)
    errors.extend(worker_errors)
    total_tokens = total_tokens + worker_tokens

    total_time = time.time() - total_start

    # Report
    print("\n" + "="*60)
    print("完成!")
    print("="*60)
    print(f"   总时间: {total_time:.1f}s")
    print(f"   Architect: {architect_time:.1f}s")
    print(f"   Worker: {worker_time:.1f}s")
    print(f"   成功: {len(successful)}/10 页")
    print(f"   Tokens: {total_tokens.total:,}")

    return GenerationResult(
        success=len(successful) >= 8,
        blueprint=blueprint,
        slides_generated=successful,
        total_time_seconds=total_time,
        architect_time_seconds=architect_time,
        worker_time_seconds=worker_time,
        errors=errors,
        token_usage=total_tokens
    )


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Hyper-PPT Generation with Template Support")
    parser.add_argument("topic", nargs="?", default="AI 产品发布会", help="演示主题")
    parser.add_argument("--template", "-t", choices=list(TEMPLATES.keys()), default="default",
                        help="风格模板: default (蓝色极简) / luminex (红色商务)")
    parser.add_argument("--no-preview", action="store_true", help="不自动启动预览")
    args = parser.parse_args()

    print(f"\n可用模板: {list(TEMPLATES.keys())}")
    result = asyncio.run(main(args.topic, args.template))

    if result.success and not args.no_preview:
        launch_preview()

    sys.exit(0 if result.success else 1)
