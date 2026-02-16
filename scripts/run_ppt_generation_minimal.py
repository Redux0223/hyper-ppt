#!/usr/bin/env python3
"""
Hyper-PPT Generation - Minimal Design Version
==============================================
使用极简设计系统，生成干净、专业的 PPT

核心改变：
- 禁止装饰元素 (GradientOrb, FloatingShape 等)
- 禁止循环动画
- 固定配色 (白底 + 蓝色强调)
- 每种页面类型有固定布局模板

Usage:
    python run_ppt_generation_minimal.py "你的演示主题"
"""

import asyncio
import json
import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
from dataclasses import dataclass

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage, ToolUseBlock

PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"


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
    slides_generated: list[int]
    total_time_seconds: float
    errors: list[str]
    token_usage: TokenUsage = None


async def run_architect(topic: str) -> tuple[dict | None, TokenUsage]:
    """Phase 1: Generate blueprint JSON."""
    token_usage = TokenUsage()
    print("\n" + "="*60)
    print("PHASE 1: Architect - 生成蓝图")
    print("="*60)

    start_time = time.time()

    prompt = f"""为主题 "{topic}" 生成10页PPT蓝图。

输出 JSON 格式:
```json
{{
  "slides": [
    {{
      "slide_number": 1,
      "type": "cover",
      "title": "主标题",
      "subtitle": "副标题",
      "bullets": ["要点1", "要点2", "要点3"],
      "data_points": [{{"value": "85%", "label": "标签"}}],
      "has_3d": false
    }}
  ]
}}
```

10页类型顺序: cover, hook, problem, insight, solution, product, proof, roadmap, team, cta

规则:
- 第6页(product)设 has_3d: true，其他页 false
- 每页必须有 title 和 bullets
- data_points 仅在 hook/problem/proof 页需要

用 Write 工具保存到 blueprint_output.json"""

    print_progress("   [ARCH]", "生成蓝图...", "blue")

    try:
        options = ClaudeAgentOptions(
            model="sonnet",
            system_prompt="你是PPT蓝图生成器。输出JSON，用Write保存。",
            allowed_tools=["Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=1
        )

        blueprint_json = ""
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock) and block.name == "Write":
                        blueprint_json = block.input.get("content", "")
            elif isinstance(message, ResultMessage):
                if message.usage:
                    token_usage.input_tokens = message.usage.get('input_tokens', 0)
                    token_usage.output_tokens = message.usage.get('output_tokens', 0)

        elapsed = time.time() - start_time
        print(f"   Architect 完成 ({elapsed:.1f}s)")

        if not blueprint_json:
            blueprint_file = PROJECT_ROOT / "blueprint_output.json"
            if blueprint_file.exists():
                blueprint_json = blueprint_file.read_text(encoding="utf-8")

        # Parse JSON
        clean = blueprint_json.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            clean = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        if clean.startswith("json"):
            clean = clean[4:].strip()

        blueprint = json.loads(clean)
        print(f"   生成了 {len(blueprint.get('slides', []))} 页蓝图")
        return blueprint, token_usage

    except Exception as e:
        print(f"   Architect 失败: {e}")
        return None, token_usage


async def run_minimal_worker(blueprint: dict) -> tuple[list[int], list[str], float, TokenUsage]:
    """Phase 2: Generate all slides with minimal design."""
    token_usage = TokenUsage()
    print("\n" + "="*60)
    print("PHASE 2: Minimal Worker - 生成极简风格幻灯片")
    print("="*60)

    slides = blueprint.get("slides", [])
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)

    # Read minimal design system
    design_system_path = PROJECT_ROOT / "prompts" / "minimal_design_system.md"
    if design_system_path.exists():
        design_system = design_system_path.read_text(encoding="utf-8")
    else:
        design_system = "使用极简设计：白底、蓝色强调、无装饰元素"

    slides_json = json.dumps(slides, ensure_ascii=False, indent=2)

    mega_prompt = f"""# 生成 10 张极简风格幻灯片

你是**极简主义 PPT 设计师**。生成 slide_1.tsx 到 slide_10.tsx。

## 设计系统 (必须严格遵守!)

{design_system}

---

## 蓝图数据

{slides_json}

---

## 输出要求

使用 Write 工具依次生成 10 个文件:
- src/routes/slide_1.tsx
- src/routes/slide_2.tsx
- ...
- src/routes/slide_10.tsx

每个文件必须:
1. 第一行是 import
2. 使用 createFileRoute('/slide_X')
3. SlideWrapper className="bg-white" 或 "bg-slate-50"
4. 无装饰元素 (禁止 GradientOrb, FloatingShape 等)
5. 无循环动画
6. 代码简洁，不超过 60 行

开始生成!"""

    prompt_file = tmp_dir / "minimal_prompt.md"
    prompt_file.write_text(mega_prompt, encoding="utf-8")

    start_time = time.time()

    try:
        print_progress("   [WORKER]", "生成中...", "yellow")

        options = ClaudeAgentOptions(
            model="opus",
            system_prompt="你是极简主义PPT设计师。生成干净、专业的代码。禁止装饰元素和循环动画。",
            allowed_tools=["Read", "Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=25
        )

        # 直接把关键指令放在 prompt 里，不依赖文件读取
        short_prompt = f"""请依次生成 10 个 slide 文件。

关键规则：
- 白色背景 (bg-white)
- 禁止 GradientOrb、FloatingShape、循环动画
- 每个文件路径：src/routes/slide_1.tsx 到 slide_10.tsx
- 使用 createFileRoute

蓝图数据已在 .tmp/minimal_prompt.md，请先读取它，然后用 Write 工具生成文件。"""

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
        for i in range(1, 11):
            slide_file = ROUTES_DIR / f"slide_{i}.tsx"
            if slide_file.exists():
                content = slide_file.read_text(encoding="utf-8")
                if len(content) > 50 and "createFileRoute" in content:
                    # Check for forbidden elements
                    forbidden = ["GradientOrb", "FloatingShape", "repeat: Infinity", "GeometricBackground"]
                    has_forbidden = any(f in content for f in forbidden)
                    if has_forbidden:
                        errors.append(f"Slide {i}: 包含禁止元素")
                    else:
                        successful.append(i)
                else:
                    errors.append(f"Slide {i}: 内容不完整")
            else:
                errors.append(f"Slide {i}: 文件未生成")

        print(f"   结果: {len(successful)}/10 成功")
        return successful, errors, elapsed, token_usage

    except Exception as e:
        elapsed = time.time() - start_time
        print_progress("   [ERROR]", str(e), "red")
        return [], [str(e)], elapsed, token_usage


def launch_preview():
    print("\n" + "="*60)
    print("启动预览...")
    print("="*60)
    try:
        subprocess.Popen(["npm", "run", "dev"], cwd=str(PROJECT_ROOT), shell=True,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        webbrowser.open("http://localhost:5173")
    except Exception as e:
        print(f"   预览启动失败: {e}")


async def main(topic: str) -> GenerationResult:
    print("\n" + "="*60)
    print("Hyper-PPT - Minimal Design Version")
    print(f"主题: {topic}")
    print("="*60)

    total_start = time.time()
    errors = []

    # Phase 1
    blueprint, arch_tokens = await run_architect(topic)
    total_tokens = arch_tokens

    if not blueprint:
        return GenerationResult(False, [], time.time() - total_start, ["Architect failed"], total_tokens)

    # Phase 2
    successful, worker_errors, worker_time, worker_tokens = await run_minimal_worker(blueprint)
    errors.extend(worker_errors)
    total_tokens = total_tokens + worker_tokens

    total_time = time.time() - total_start

    print("\n" + "="*60)
    print("完成!")
    print("="*60)
    print(f"   总时间: {total_time:.1f}s")
    print(f"   成功: {len(successful)}/10 页")
    print(f"   Tokens: {total_tokens.total:,}")

    return GenerationResult(len(successful) >= 8, successful, total_time, errors, total_tokens)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="?", default="AI 产品发布会", help="演示主题")
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args()

    result = asyncio.run(main(args.topic))

    if result.success and not args.no_preview:
        launch_preview()

    sys.exit(0 if result.success else 1)
