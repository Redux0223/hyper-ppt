#!/usr/bin/env python3
"""
Hyper-PPT Generation Workflow (Gemini CLI Version)
===================================================
使用 Gemini CLI (gaccode.com 代理) 实现 1 Architect + 10 Workers 并行生成 PPT

此版本通过调用 Gemini CLI 来绕过 OAuth2 认证问题。

Usage:
    python run_ppt_generation_gemini_cli.py "你的演示主题"
"""

import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from dataclasses import dataclass
from typing import Optional


def print_progress(prefix: str, message: str, color: str = ""):
    """Print progress message with optional color."""
    colors = {
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "cyan": "\033[96m",
        "red": "\033[91m",
        "reset": "\033[0m"
    }
    c = colors.get(color, "")
    r = colors["reset"] if c else ""
    print(f"{c}{prefix}{r} {message}")


# === Configuration ===
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
CONTEXT_PACK_PATH = PROJECT_ROOT / "context_pack.json"

# Timing targets (seconds)
TOTAL_TIMEOUT = 180  # 3 minutes total

# Model configuration (使用代理支持的模型)
MODEL = "gemini-3-pro"


@dataclass
class GenerationResult:
    """Result of the PPT generation workflow."""
    success: bool
    blueprint: dict | None
    slides_generated: list[int]
    total_time_seconds: float
    architect_time_seconds: float
    worker_time_seconds: float
    errors: list[str]


def run_gemini_cli(prompt: str, cwd: Path, timeout: int = 120) -> tuple[bool, str]:
    """
    Run Gemini CLI with a prompt using positional argument.
    Uses PowerShell pipe to send empty string to skip announcements.
    
    Returns: (success, output)
    """
    try:
        # Escape special characters for PowerShell
        escaped_prompt = prompt.replace('"', '`"').replace('\n', ' ')
        
        # PowerShell: pipe empty string to skip "Press Enter" announcement
        # Use default model from settings (gemini-2.5-pro works)
        cmd = f'powershell -Command \'"" | gemini --yolo "{escaped_prompt}"\''
        
        result = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            timeout=timeout,
            shell=True,
        )
        
        # Decode output
        stdout = result.stdout.decode('utf-8', errors='replace') if result.stdout else ""
        stderr = result.stderr.decode('utf-8', errors='replace') if result.stderr else ""
        output = stdout + stderr
        
        # Check for success indicators
        success = result.returncode == 0 or "Tool Calls:" in output or "ready to help" in output
        return success, output
        
    except subprocess.TimeoutExpired:
        return False, "Timeout"
    except Exception as e:
        return False, str(e)


def run_architect(topic: str) -> tuple[dict | None, float]:
    """
    Phase 1: Run Architect to generate blueprint JSON.
    Uses Gemini CLI.
    
    Returns: (blueprint dict or None, elapsed_time)
    """
    print("\n" + "="*60)
    print("PHASE 1: Architect - 生成蓝图")
    print("="*60)
    
    start_time = time.time()
    print_progress("   [NET]", f"调用 Gemini CLI ({MODEL})...", "blue")
    
    # Architect prompt - 直接输出 JSON，Python 负责写入文件
    prompt = f'''为主题 "{topic}" 生成10页PPT蓝图，直接输出完整的JSON（不要用markdown代码块包裹）。

JSON结构:
{{"design_system":{{"primary_color":"#hex","secondary_color":"#hex","background":"bg-white","mood":"tech"}},"slides":[{{"slide_number":1,"type":"cover","title":"标题","subtitle":"副标题","description":"描述","bullets":["要点"],"data_points":[],"image_query":"keywords","3d_element":null}}]}}

规则:
1. 10页slide，type顺序: cover,hook,problem,insight,solution,product,proof,roadmap,team,cta
2. 每页必须有description和bullets
3. 只输出JSON，不要任何其他文字'''

    success, output = run_gemini_cli(prompt, PROJECT_ROOT, timeout=90)
    elapsed = time.time() - start_time
    
    if not success:
        print(f"\nArchitect 失败: {output[:200]}")
        return None, elapsed
    
    print(f"\nArchitect 完成 ({elapsed:.1f}s)")
    
    # 从 CLI 输出中提取 JSON
    try:
        # 找到 JSON 开始和结束位置
        json_start = output.find('{"')
        if json_start == -1:
            json_start = output.find('{\n')
        json_end = output.rfind('}') + 1
        
        if json_start == -1 or json_end <= json_start:
            print(f"   未找到 JSON 输出")
            return None, elapsed
        
        json_str = output[json_start:json_end]
        blueprint = json.loads(json_str)
        
        # 写入文件
        blueprint_file = PROJECT_ROOT / "blueprint_output.json"
        blueprint_file.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")
        
        print(f"   生成了 {len(blueprint.get('slides', []))} 页蓝图")
        return blueprint, elapsed
    except json.JSONDecodeError as e:
        print(f"   JSON 解析失败: {e}")
        print(f"   输出片段: {output[json_start:json_start+200] if json_start != -1 else output[:200]}")
        return None, elapsed


def run_worker(slide_index: int, slide_blueprint: dict, design_system: dict) -> tuple[int, bool, str]:
    """
    Run a single Worker to generate slide code.
    Uses Gemini CLI.
    
    Returns: (slide_index, success, error_message)
    """
    slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"
    slide_type = slide_blueprint.get("type", "content")
    
    # Load context pack for component APIs
    context_pack = {}
    if CONTEXT_PACK_PATH.exists():
        context_pack = json.loads(CONTEXT_PACK_PATH.read_text(encoding="utf-8"))
    
    components_api = json.dumps(context_pack.get("components", {}), ensure_ascii=False, indent=2)[:2000]
    
    # Worker prompt - 直接输出代码，Python 负责写入文件
    prompt = f'''生成 slide_{slide_index}.tsx 的完整 React 代码。直接输出代码，不要用markdown代码块包裹。

蓝图: {json.dumps(slide_blueprint, ensure_ascii=False)}
设计: {json.dumps(design_system, ensure_ascii=False)}
类型: {slide_type}

要求:
1. TanStack Router: createFileRoute('/slide_{slide_index}')
2. 最外层SlideWrapper
3. framer-motion动画
4. 边距px-16 py-16
5. 第一行必须是import

只输出代码，不要任何解释文字。'''

    print_progress(f"   [W{slide_index}]", "生成中...", "yellow")
    
    success, output = run_gemini_cli(prompt, PROJECT_ROOT, timeout=90)
    
    if not success:
        print_progress(f"   [W{slide_index}]", f"失败: {output[:50]}", "red")
        return (slide_index, False, output[:100])
    
    # 从输出中提取代码
    try:
        # 查找 import 语句开始位置
        code_start = output.find("import ")
        if code_start == -1:
            print_progress(f"   [W{slide_index}]", "未找到代码", "red")
            return (slide_index, False, "No import found")
        
        # 提取代码（从 import 到结尾，去掉 CLI 的结束信息）
        code = output[code_start:]
        
        # 去掉可能的 CLI 结尾信息
        for marker in ["What would you like", "Exit code", "Tool Calls", "╭─", "╰─"]:
            marker_pos = code.find(marker)
            if marker_pos != -1:
                code = code[:marker_pos]
        
        code = code.strip()
        
        if len(code) < 100:
            print_progress(f"   [W{slide_index}]", "代码太短", "red")
            return (slide_index, False, f"Code too short: {len(code)} chars")
        
        # 写入文件
        slide_file.parent.mkdir(parents=True, exist_ok=True)
        slide_file.write_text(code, encoding="utf-8")
        
        print_progress(f"   [W{slide_index}]", f"完成 ({len(code)} chars)", "green")
        return (slide_index, True, "")
        
    except Exception as e:
        print_progress(f"   [W{slide_index}]", f"错误: {e}", "red")
        return (slide_index, False, str(e))


async def run_worker_async(slide_index: int, slide_blueprint: dict, design_system: dict) -> tuple[int, bool, str]:
    """Async wrapper for run_worker - enables parallel execution via asyncio."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, run_worker, slide_index, slide_blueprint, design_system)


async def run_workers_parallel(blueprint: dict) -> tuple[list[int], list[str], float]:
    """
    Phase 2: Run 10 Workers in PARALLEL using asyncio.gather.
    Each worker runs independently (no shared session).
    
    Returns: (successful_slides, errors, elapsed_time)
    """
    print("\n" + "="*60)
    print("PHASE 2: Workers - 并行生成幻灯片")
    print("="*60)
    
    slides = blueprint.get("slides", [])
    design_system = blueprint.get("design_system", {})
    
    start_time = time.time()
    
    # Create async tasks for all 10 workers (independent, no shared session)
    tasks = []
    for i in range(1, min(11, len(slides) + 1)):
        slide_blueprint = slides[i-1] if i <= len(slides) else {"slide_number": i, "type": "content"}
        task = run_worker_async(i, slide_blueprint, design_system)
        tasks.append(task)
    
    print(f"   启动 {len(tasks)} 个并行 Workers...")
    
    # Execute all workers in parallel
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Process results
    successful = []
    errors = []
    for result in results:
        if isinstance(result, Exception):
            errors.append(str(result))
        else:
            slide_idx, success, error = result
            if success:
                successful.append(slide_idx)
            else:
                errors.append(f"Slide {slide_idx}: {error}")
    
    elapsed = time.time() - start_time
    print(f"\n   结果: {len(successful)}/10 成功 ({elapsed:.1f}s)")
    
    return successful, errors, elapsed


async def main(topic: str) -> GenerationResult:
    """
    Main workflow: Architect + Workers
    """
    print("\n" + "="*60)
    print("Hyper-PPT Generation Workflow (Gemini CLI)")
    print(f"主题: {topic}")
    print(f"模型: {MODEL}")
    print("="*60)
    
    total_start = time.time()
    errors = []
    
    # Phase 1: Architect
    blueprint, architect_time = run_architect(topic)
    
    if not blueprint:
        return GenerationResult(
            success=False,
            blueprint=None,
            slides_generated=[],
            total_time_seconds=time.time() - total_start,
            architect_time_seconds=architect_time,
            worker_time_seconds=0,
            errors=["Architect failed to generate blueprint"]
        )
    
    # Phase 2: Workers
    successful_slides, worker_errors, worker_time = await run_workers_parallel(blueprint)
    errors.extend(worker_errors)
    
    total_time = time.time() - total_start
    
    # Final report
    print("\n" + "="*60)
    print("Generation Complete!")
    print("="*60)
    print(f"   总时间: {total_time:.1f}s")
    print(f"   Architect: {architect_time:.1f}s")
    print(f"   Workers: {worker_time:.1f}s")
    print(f"   成功: {len(successful_slides)}/10 页")
    print("="*60)
    
    return GenerationResult(
        success=len(successful_slides) >= 8,
        blueprint=blueprint,
        slides_generated=successful_slides,
        total_time_seconds=total_time,
        architect_time_seconds=architect_time,
        worker_time_seconds=worker_time,
        errors=errors
    )


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Hyper-PPT Generation (Gemini CLI)")
    parser.add_argument("topic", nargs="?", default="AI 驱动的智能办公平台", help="演示主题")
    
    args = parser.parse_args()
    
    result = asyncio.run(main(args.topic))
    sys.exit(0 if result.success else 1)
