#!/usr/bin/env python3
"""
Hyper-PPT Generation Workflow
=============================
使用 Claude Code SDK 实现 1 Architect + 10 Workers 并行生成 PPT

目标：总时间 < 3 分钟

架构：
1. Architect Agent: 生成 10 页蓝图 JSON
2. 10 个 Worker Agents: 并行生成每页 React 代码

Usage:
    python run_ppt_generation.py "你的演示主题"
    python run_ppt_generation.py --topic "AI 驱动的未来办公" --output ./output
"""

import asyncio
import json
import os
import sys
import time
import tempfile
import logging
import traceback
import io
from datetime import datetime
from pathlib import Path
from typing import Any
from dataclasses import dataclass

# === Windows Unicode 兼容性修复 ===
# 确保 Windows 控制台支持 UTF-8 输出
if sys.platform == 'win32':
    # 设置控制台代码页为 UTF-8
    try:
        import ctypes
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    except Exception:
        pass
    # 重新配置标准输出为 UTF-8
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Context Assembly (IMPROVE_SPEC implementation)
from context_assembly import build_worker_prompt_a, build_architect_prompt_a, assemble_worker_context

# Typography Pre-computation Layer (04_type_spec implementation)
from design_templates import (
    get_typography_config,
    get_typography_config_from_selection,  # 新增: Architect 自由选择字体
    select_font_stack,
    generate_google_fonts_url,
    select_theme_template,
    FONT_STACKS,
    GOOGLE_FONTS_URLS
)

# Color Post-Processor (自动替换硬编码颜色为 Token Classes)
from color_post_processor import process_slide_colors

# Font Post-Processor (自动添加字体 Token Classes)
from font_post_processor import process_slide_fonts

# Load environment variables from .env file (override system env)
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

# Anthropic API for Architect (JSON generation)
import anthropic

# Claude Code SDK imports for Workers (file operations)
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage, ToolUseBlock, ToolResultBlock, SystemMessage

# === Configuration ===
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
CONTEXT_DIR = PROJECT_ROOT / "context"
CONTEXT_PACK_PATH = PROJECT_ROOT / "context_pack.json"
LOGS_DIR = PROJECT_ROOT / "scripts" / "logs"

# Windows command line length limit (PR #427 logic)
_CMD_LENGTH_LIMIT = 8000  # Conservative limit for Windows

# Timing targets (seconds)
ARCHITECT_TIMEOUT = 60  # 1 minute for blueprint
WORKER_TIMEOUT = 90     # 1.5 minutes per worker (parallel)
TOTAL_TIMEOUT = 180     # 3 minutes total


# ============================================
# LOGGING SYSTEM - 详细日志系统
# ============================================

class PPTLogger:
    """
    PPT 生成日志系统
    - 每次运行创建独立日志文件
    - 同时输出到控制台和文件
    - 记录所有关键步骤的详细信息
    """

    def __init__(self, topic: str):
        self.topic = topic
        self.start_time = datetime.now()
        self.run_id = self.start_time.strftime("%Y%m%d_%H%M%S")

        # 确保日志目录存在
        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        # 日志文件路径
        safe_topic = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in topic)[:30]
        self.log_file = LOGS_DIR / f"{self.run_id}_{safe_topic}.log"
        self.json_log_file = LOGS_DIR / f"{self.run_id}_{safe_topic}_data.json"

        # 设置 logging
        self.logger = logging.getLogger(f"PPT_{self.run_id}")
        self.logger.setLevel(logging.DEBUG)

        # 清除已有的 handlers
        self.logger.handlers = []

        # 文件 handler - 详细日志
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)

        # 控制台 handler - 简洁输出
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(message)s')
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

        # 结构化数据收集 (用于 JSON 日志)
        self.data = {
            "run_id": self.run_id,
            "topic": topic,
            "start_time": self.start_time.isoformat(),
            "config": {
                "project_root": str(PROJECT_ROOT),
                "routes_dir": str(ROUTES_DIR),
                "architect_timeout": ARCHITECT_TIMEOUT,
                "worker_timeout": WORKER_TIMEOUT,
                "total_timeout": TOTAL_TIMEOUT,
            },
            "architect": {},
            "workers": {},
            "result": {},
            "errors": [],
            "events": []
        }

        self._log_event("SYSTEM", "Logger initialized", {
            "log_file": str(self.log_file),
            "json_log_file": str(self.json_log_file)
        })

    def _log_event(self, category: str, message: str, data: dict = None):
        """记录事件到结构化数据"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "elapsed_seconds": (datetime.now() - self.start_time).total_seconds(),
            "category": category,
            "message": message,
            "data": data or {}
        }
        self.data["events"].append(event)

    def header(self, title: str):
        """打印标题头"""
        line = "=" * 70
        self.logger.info(f"\n{line}")
        self.logger.info(f"  {title}")
        self.logger.info(f"{line}")
        self._log_event("HEADER", title)

    def section(self, title: str):
        """打印章节标题"""
        line = "-" * 50
        self.logger.info(f"\n{line}")
        self.logger.info(f"  {title}")
        self.logger.info(f"{line}")
        self._log_event("SECTION", title)

    def info(self, message: str, data: dict = None):
        """普通信息"""
        self.logger.info(f"   {message}")
        if data:
            self.logger.debug(f"   DATA: {json.dumps(data, ensure_ascii=False, default=str)[:500]}")
        self._log_event("INFO", message, data)

    def debug(self, message: str, data: dict = None):
        """调试信息 (只写文件)"""
        self.logger.debug(f"   [DEBUG] {message}")
        if data:
            self.logger.debug(f"   [DEBUG DATA] {json.dumps(data, ensure_ascii=False, default=str)}")
        self._log_event("DEBUG", message, data)

    def success(self, message: str, data: dict = None):
        """成功信息"""
        self.logger.info(f"   ✅ {message}")
        self._log_event("SUCCESS", message, data)

    def warning(self, message: str, data: dict = None):
        """警告信息"""
        self.logger.warning(f"   ⚠️  {message}")
        self._log_event("WARNING", message, data)
        self.data["errors"].append({"type": "warning", "message": message, "data": data})

    def error(self, message: str, exception: Exception = None, data: dict = None):
        """错误信息"""
        self.logger.error(f"   ❌ {message}")
        error_data = data or {}
        if exception:
            error_data["exception_type"] = type(exception).__name__
            error_data["exception_message"] = str(exception)
            error_data["traceback"] = traceback.format_exc()
            self.logger.error(f"   [EXCEPTION] {type(exception).__name__}: {exception}")
            self.logger.debug(f"   [TRACEBACK]\n{traceback.format_exc()}")
        self._log_event("ERROR", message, error_data)
        self.data["errors"].append({"type": "error", "message": message, "data": error_data})

    def progress(self, prefix: str, message: str, color: str = ""):
        """进度信息 (带颜色)"""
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
        # 控制台带颜色
        print(f"{c}{prefix}{r} {message}")
        # 文件无颜色
        self.logger.debug(f"{prefix} {message}")
        self._log_event("PROGRESS", f"{prefix} {message}")

    def log_architect_input(self, topic: str, prompt: str):
        """记录 Architect 输入"""
        self.data["architect"]["input"] = {
            "topic": topic,
            "prompt_length": len(prompt),
            "prompt_preview": prompt[:1000] + "..." if len(prompt) > 1000 else prompt
        }
        self.debug("Architect input prepared", {
            "topic": topic,
            "prompt_length": len(prompt)
        })

    def log_architect_output(self, raw_output: str, parsed_blueprint: dict = None, error: str = None):
        """记录 Architect 输出"""
        self.data["architect"]["output"] = {
            "raw_length": len(raw_output) if raw_output else 0,
            "raw_preview": raw_output[:2000] + "..." if raw_output and len(raw_output) > 2000 else raw_output,
            "parsed_success": parsed_blueprint is not None,
            "slides_count": len(parsed_blueprint.get("slides", [])) if parsed_blueprint else 0,
            "has_design_system": "design_system" in parsed_blueprint if parsed_blueprint else False,
            "error": error
        }
        if parsed_blueprint:
            self.data["architect"]["blueprint"] = parsed_blueprint
        self.debug("Architect output received", {
            "raw_length": len(raw_output) if raw_output else 0,
            "parsed_success": parsed_blueprint is not None
        })

    def log_architect_tokens(self, input_tokens: int, output_tokens: int):
        """记录 Architect Token 使用"""
        self.data["architect"]["tokens"] = {
            "input": input_tokens,
            "output": output_tokens,
            "total": input_tokens + output_tokens
        }
        self.info(f"Architect Tokens: {input_tokens:,} in + {output_tokens:,} out = {input_tokens + output_tokens:,}")

    def log_worker_start(self, slide_index: int, slide_blueprint: dict):
        """记录 Worker 启动"""
        if slide_index not in self.data["workers"]:
            self.data["workers"][slide_index] = {}
        self.data["workers"][slide_index]["input"] = {
            "slide_index": slide_index,
            "slide_type": slide_blueprint.get("type", "unknown"),
            "blueprint": slide_blueprint
        }
        self.debug(f"Worker {slide_index} started", {
            "slide_type": slide_blueprint.get("type", "unknown"),
            "title": slide_blueprint.get("title", "")[:50]
        })

    def log_worker_prompt(self, slide_index: int, prompt: str, prompt_file: str = None):
        """记录 Worker Prompt"""
        self.data["workers"][slide_index]["prompt"] = {
            "length": len(prompt),
            "preview": prompt[:1000] + "..." if len(prompt) > 1000 else prompt,
            "saved_to_file": prompt_file
        }
        self.debug(f"Worker {slide_index} prompt prepared", {
            "prompt_length": len(prompt),
            "prompt_file": prompt_file
        })

    def log_worker_output(self, slide_index: int, code: str, file_path: str, success: bool, error: str = None):
        """记录 Worker 输出"""
        self.data["workers"][slide_index]["output"] = {
            "success": success,
            "code_length": len(code) if code else 0,
            "code_preview": code[:500] + "..." if code and len(code) > 500 else code,
            "file_path": file_path,
            "file_exists": Path(file_path).exists() if file_path else False,
            "error": error
        }
        if success:
            self.debug(f"Worker {slide_index} output success", {
                "code_length": len(code) if code else 0,
                "file_path": file_path
            })
        else:
            self.debug(f"Worker {slide_index} output failed", {
                "error": error
            })

    def log_worker_tokens(self, slide_index: int, input_tokens: int, output_tokens: int):
        """记录 Worker Token 使用"""
        self.data["workers"][slide_index]["tokens"] = {
            "input": input_tokens,
            "output": output_tokens,
            "total": input_tokens + output_tokens
        }

    def log_file_operation(self, operation: str, file_path: str, success: bool, content_length: int = 0, error: str = None):
        """记录文件操作"""
        self._log_event("FILE_OP", f"{operation}: {file_path}", {
            "operation": operation,
            "file_path": str(file_path),
            "success": success,
            "content_length": content_length,
            "error": error
        })
        if success:
            self.debug(f"File {operation}: {file_path} ({content_length} bytes)")
        else:
            self.warning(f"File {operation} failed: {file_path} - {error}")

    def log_result(self, result: 'GenerationResult'):
        """记录最终结果"""
        self.data["result"] = {
            "success": result.success,
            "slides_generated": result.slides_generated,
            "slides_count": len(result.slides_generated),
            "total_time_seconds": result.total_time_seconds,
            "architect_time_seconds": result.architect_time_seconds,
            "worker_time_seconds": result.worker_time_seconds,
            "errors_count": len(result.errors),
            "errors": result.errors,
            "token_usage": {
                "input": result.token_usage.input_tokens if result.token_usage else 0,
                "output": result.token_usage.output_tokens if result.token_usage else 0,
                "total": result.token_usage.total if result.token_usage else 0
            }
        }

    def save(self):
        """保存 JSON 日志"""
        self.data["end_time"] = datetime.now().isoformat()
        self.data["total_duration_seconds"] = (datetime.now() - self.start_time).total_seconds()

        try:
            self.json_log_file.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2, default=str),
                encoding="utf-8"
            )
            self.logger.info(f"\n📁 日志已保存:")
            self.logger.info(f"   文本日志: {self.log_file}")
            self.logger.info(f"   JSON日志: {self.json_log_file}")
        except Exception as e:
            self.logger.error(f"保存 JSON 日志失败: {e}")

    def print_summary(self):
        """打印摘要"""
        self.section("执行摘要")
        elapsed = (datetime.now() - self.start_time).total_seconds()

        result = self.data.get("result", {})
        arch_tokens = self.data.get("architect", {}).get("tokens", {})

        self.logger.info(f"   运行ID: {self.run_id}")
        self.logger.info(f"   主题: {self.topic}")
        self.logger.info(f"   总耗时: {elapsed:.1f}s")
        self.logger.info(f"   成功页数: {result.get('slides_count', 0)}/10")
        self.logger.info(f"   错误数量: {len(self.data.get('errors', []))}")

        if self.data.get("errors"):
            self.logger.info(f"\n   错误列表:")
            for err in self.data["errors"][:5]:  # 只显示前5个
                self.logger.info(f"   - [{err['type']}] {err['message'][:100]}")


# 全局 logger 实例
logger: PPTLogger = None


def create_sdk_options_with_long_prompt(
    system_prompt: str,
    temp_dir: Path,
    **kwargs
) -> tuple[ClaudeAgentOptions, Path | None]:
    """
    Create ClaudeAgentOptions, handling long system_prompt by writing to temp file.

    Implements PR #427 logic: when system_prompt exceeds command line limit,
    write it to a temp file and instruct agent to read it first.

    Returns: (options, temp_file_path or None)
    """
    # Estimate command line length (rough: prompt + other args)
    estimated_cmd_len = len(system_prompt) + 500

    logger.debug(f"Checking prompt length: {len(system_prompt)} chars, estimated cmd: {estimated_cmd_len}")

    if estimated_cmd_len > _CMD_LENGTH_LIMIT:
        # Write system prompt to temp file
        temp_file = temp_dir / f"system_prompt_{os.getpid()}_{time.time_ns()}.md"
        temp_file.write_text(system_prompt, encoding="utf-8")
        logger.log_file_operation("WRITE", str(temp_file), True, len(system_prompt))

        # Use short system prompt that tells agent to read the file
        short_system = f"读取 {temp_file.relative_to(kwargs.get('cwd', temp_dir))} 获取完整系统指令。"

        # Enable Read tool if not already enabled
        allowed_tools = kwargs.get("allowed_tools", [])
        if "Read" not in allowed_tools:
            allowed_tools = ["Read"] + list(allowed_tools)
            kwargs["allowed_tools"] = allowed_tools

        # Increase max_turns if needed for Read operation
        max_turns = kwargs.get("max_turns", 1)
        if max_turns < 2:
            kwargs["max_turns"] = max_turns + 1

        logger.debug(f"Long prompt written to temp file", {
            "temp_file": str(temp_file),
            "original_length": len(system_prompt),
            "short_system": short_system
        })

        options = ClaudeAgentOptions(system_prompt=short_system, **kwargs)
        return options, temp_file
    else:
        # Normal case: use system_prompt directly
        options = ClaudeAgentOptions(system_prompt=system_prompt, **kwargs)
        return options, None


@dataclass
class TokenUsage:
    """Token usage tracking."""
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens

    def __add__(self, other: 'TokenUsage') -> 'TokenUsage':
        return TokenUsage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens
        )


# ============================================
# IMPROVE_SPEC: 本地验证机制
# ============================================

import re

@dataclass
class ValidationResult:
    """TSX 代码验证结果"""
    valid: bool
    errors: list
    warnings: list


def validate_slide_tsx(code: str, slide_index: int) -> ValidationResult:
    """
    本地 Python 验证 TSX 代码结构
    快速检查，不依赖 AI，< 10ms

    验证规则 (IMPROVE_SPEC Layer 1):
    1. 第一行必须是 createFileRoute import
    2. 必须有 SlideWrapper
    3. 必须有正确的 Route export
    4. 不能有 export default
    5. 必须从 @/components 导入
    6. 不能从 lucide-react 导入 Route
    7. 必须有组件函数定义
    """
    errors = []
    warnings = []

    if not code or not code.strip():
        errors.append("代码为空")
        return ValidationResult(valid=False, errors=errors, warnings=warnings)

    lines = code.strip().split('\n')
    first_line = lines[0].strip() if lines else ""

    # Rule 1: 第一行必须是 createFileRoute import
    if not first_line.startswith("import { createFileRoute }"):
        errors.append(
            f"第一行必须是 createFileRoute import，实际: {first_line[:60]}..."
        )

    # Rule 2: 必须有 SlideWrapper
    if "SlideWrapper" not in code:
        errors.append("缺少 SlideWrapper 组件")

    # Rule 3: 必须有正确的 Route export
    route_pattern = rf"export\s+const\s+Route\s*=\s*createFileRoute\s*\(\s*['\"]\/slide_{slide_index}['\"]\s*\)"
    if not re.search(route_pattern, code):
        errors.append(
            f"缺少正确的 Route export: export const Route = createFileRoute('/slide_{slide_index}')"
        )

    # Rule 4: 不能有 export default
    if re.search(r"export\s+default", code):
        errors.append("不允许使用 export default，应使用 export const Route")

    # Rule 5: 必须从 @/components 导入
    if "@/components" not in code:
        warnings.append("建议从 @/components 统一导入组件")

    # Rule 6: 检查 lucide-react Route 冲突
    if "from 'lucide-react'" in code or 'from "lucide-react"' in code:
        lucide_import = re.search(r"import\s*\{([^}]+)\}\s*from\s*['\"]lucide-react['\"]", code)
        if lucide_import and "Route" in lucide_import.group(1):
            errors.append("不要从 lucide-react 导入 Route (与 TanStack Router 冲突)")

    # Rule 7: 检查组件函数存在
    component_pattern = rf"function\s+Slide{slide_index}\s*\("
    if not re.search(component_pattern, code, re.IGNORECASE):
        # 也接受 SlideX 格式 (X 可以不等于 slide_index)
        if not re.search(r"function\s+Slide\w*\s*\(", code):
            errors.append(f"缺少组件函数定义: function Slide{slide_index}()")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )


def build_fix_prompt(slide_index: int, errors: list) -> str:
    """
    构建修复提示词
    当验证失败时，为重试构建明确的修复指令
    """
    error_list = "\n".join(f"- {e}" for e in errors)

    return f"""代码验证失败，请修复以下问题:

{error_list}

## 修复要求
1. 保持原有设计意图和布局
2. 只修复上述错误，不要大幅重写
3. 确保第一行是: import {{ createFileRoute }} from '@tanstack/react-router'
4. 确保使用 SlideWrapper 包裹
5. 确保最后导出: export const Route = createFileRoute('/slide_{slide_index}')({{ component: Slide{slide_index} }})
6. 禁止使用 export default

重新生成代码并保存到 src/routes/slide_{slide_index}.tsx"""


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
    token_usage: TokenUsage = None


# ============================================
# BLUEPRINT VALIDATION (详细日志)
# ============================================

VALID_3D_THEMES = {'ev-car', 'tech-product', 'smart-office', 'industrial', 'mobile-device'}


def validate_blueprint(blueprint: dict, log: 'PPTLogger') -> tuple[bool, list[str]]:
    """
    验证 Blueprint 结构完整性，输出详细日志

    检查项:
    1. theme_config 必填字段
    2. 3D 组件 theme 值有效性
    3. global_style 和 global_budgets 存在性
    4. slides 完整性

    Returns: (is_valid, error_messages)
    """
    errors = []
    warnings = []

    log.section("Blueprint 验证")

    # === 1. 检查 theme_config ===
    log.info("检查 theme_config...")
    theme_config = blueprint.get("theme_config")
    if not theme_config:
        errors.append("❌ 缺少 theme_config 字段 (Architect 未生成)")
        log.warning("theme_config 缺失", {
            "expected": "theme_config with mode, colors",
            "actual": "None"
        })
    else:
        log.success("theme_config 存在")

        # 验证 theme_config 结构
        mode = theme_config.get("mode")
        colors = theme_config.get("colors", {})

        log.debug("theme_config 详情", {
            "mode": mode,
            "has_colors": bool(colors),
            "color_keys": list(colors.keys()) if colors else []
        })

        if not mode:
            warnings.append("⚠️ theme_config.mode 缺失")
            log.warning("theme_config.mode 缺失")
        else:
            log.info(f"  主题模式: {mode}")

        # 检查颜色子结构
        required_color_groups = ['bg', 'text', 'accent', 'semantic', 'chart', 'glass']
        for group in required_color_groups:
            if group not in colors:
                warnings.append(f"⚠️ theme_config.colors.{group} 缺失")
                log.warning(f"colors.{group} 缺失")
            else:
                log.debug(f"  colors.{group}: ✓ ({len(colors[group])} 个值)")

    # === 2. 检查 global_style ===
    log.info("检查 global_style...")
    global_style = blueprint.get("global_style")
    if not global_style:
        warnings.append("⚠️ 缺少 global_style 字段")
        log.warning("global_style 缺失")
    else:
        log.success("global_style 存在", {
            "base_theme": global_style.get("base_theme"),
            "accent_color": global_style.get("accent_color"),
            "typography_mode": global_style.get("typography_mode")
        })

    # === 3. 检查 global_budgets ===
    log.info("检查 global_budgets...")
    global_budgets = blueprint.get("global_budgets")
    if not global_budgets:
        warnings.append("⚠️ 缺少 global_budgets 字段")
        log.warning("global_budgets 缺失")
    else:
        log.success("global_budgets 存在", {
            "color_budget": global_budgets.get("color_budget_total"),
            "decor_budget": global_budgets.get("decor_budget_max"),
            "motion_budget": global_budgets.get("motion_budget_max")
        })

    # === 4. 检查 slides ===
    log.info("检查 slides...")
    slides = blueprint.get("slides", [])
    if len(slides) < 10:
        warnings.append(f"⚠️ slides 不完整: {len(slides)}/10")
        log.warning(f"slides 数量不足: {len(slides)}/10")
    else:
        log.success(f"slides 完整: {len(slides)} 页")

    # === 5. 检查 3D 组件 theme 值 ===
    log.info("检查 3D 组件配置...")
    invalid_3d_themes = []
    for slide in slides:
        slide_index = slide.get("index", slide.get("slide_number", "?"))
        anchor_type = slide.get("anchor_type")

        if anchor_type == "3d":
            log.debug(f"  Slide {slide_index}: anchor_type=3d")

            # 检查 3d_element.theme
            element_3d = slide.get("3d_element") or {}
            theme_value = element_3d.get("theme", "")

            if theme_value:
                if theme_value not in VALID_3D_THEMES:
                    invalid_3d_themes.append({
                        "slide": slide_index,
                        "theme": theme_value,
                        "valid_options": list(VALID_3D_THEMES)
                    })
                    errors.append(f"❌ Slide {slide_index}: 无效的 3D theme '{theme_value}'")
                    log.error(f"Slide {slide_index}: 无效的 3D theme", data={
                        "invalid_theme": theme_value,
                        "valid_themes": list(VALID_3D_THEMES)
                    })
                else:
                    log.success(f"  Slide {slide_index}: 3D theme '{theme_value}' ✓")
            else:
                log.debug(f"  Slide {slide_index}: 3D anchor 但未指定 theme (将使用默认)")

    if not invalid_3d_themes:
        log.success("3D 组件配置有效")

    # === 汇总 ===
    log.section("验证结果汇总")
    log.info(f"错误: {len(errors)} 个")
    log.info(f"警告: {len(warnings)} 个")

    for err in errors:
        log.error(err)
    for warn in warnings:
        log.warning(warn)

    is_valid = len(errors) == 0
    if is_valid:
        log.success("Blueprint 验证通过 ✓")
    else:
        log.error("Blueprint 验证失败")

    return is_valid, errors + warnings


# =============================================================================
# THEME CONFIG GENERATOR
# =============================================================================

def write_theme_config(blueprint: dict) -> bool:
    """
    Write theme.config.ts from blueprint's theme_config.
    This injects Architect-generated colors into the React theme system.

    Returns: True if successful, False otherwise
    """
    global logger

    logger.section("Theme Config 生成")

    theme_config = blueprint.get("theme_config")
    if not theme_config:
        logger.warning("Blueprint 缺少 theme_config，使用默认配色")
        logger.debug("生成默认 theme_config", {
            "reason": "theme_config not in blueprint",
            "fallback": "based on global_style.base_theme"
        })

        # Generate default based on base_theme
        global_style = blueprint.get("global_style", {})
        base_theme = global_style.get("base_theme", "dark_premium")
        accent_color = global_style.get("accent_color", "#3b82f6")

        is_dark = "dark" in base_theme.lower()
        theme_config = generate_default_theme_config(is_dark, accent_color)

        logger.info(f"默认配色方案: mode={'dark' if is_dark else 'light'}, accent={accent_color}")
    else:
        logger.success("使用 Architect 生成的 theme_config")
        mode = theme_config.get("mode", "unknown")
        colors = theme_config.get("colors", {})
        accent = colors.get("accent", {}).get("primary", "unknown")
        logger.info(f"配色方案: mode={mode}, primary_accent={accent}")
        logger.debug("theme_config 完整内容", theme_config)

    theme_path = PROJECT_ROOT / "src" / "theme" / "theme.config.ts"

    try:
        ts_content = generate_theme_config_ts(theme_config)
        theme_path.parent.mkdir(parents=True, exist_ok=True)
        theme_path.write_text(ts_content, encoding="utf-8")
        logger.log_file_operation("WRITE", str(theme_path), True, len(ts_content))
        logger.success(f"theme.config.ts 已写入 ({len(ts_content)} 字符)")

        # 记录生成的关键颜色值
        colors = theme_config.get("colors", {})
        logger.info("注入的颜色值:")
        logger.info(f"  bg.base: {colors.get('bg', {}).get('base', 'N/A')}")
        logger.info(f"  text.primary: {colors.get('text', {}).get('primary', 'N/A')}")
        logger.info(f"  accent.primary: {colors.get('accent', {}).get('primary', 'N/A')}")

        return True
    except Exception as e:
        logger.error(f"写入 theme.config.ts 失败", exception=e)
        return False


def generate_default_theme_config(is_dark: bool, accent_primary: str) -> dict:
    """Generate default theme_config based on mode and accent color."""
    if is_dark:
        return {
            "mode": "dark",
            "colors": {
                "bg": {
                    "base": "#09090B",
                    "raised": "#18181B",
                    "elevated": "#27272A",
                    "surface": "#3F3F46"
                },
                "text": {
                    "primary": "#FAFAFA",
                    "secondary": "#A1A1AA",
                    "muted": "#71717A",
                    "disabled": "#52525B"
                },
                "accent": {
                    "blue": "#60A5FA",
                    "emerald": "#34D399",
                    "amber": "#D4A574",
                    "coral": "#FB923C",
                    "violet": "#A78BFA",
                    "cyan": "#22D3EE",
                    "rose": "#FB7185",
                    "primary": accent_primary
                },
                "semantic": {
                    "success": "#4ADE80",
                    "warning": "#FBBF24",
                    "error": "#F87171",
                    "info": "#60A5FA"
                },
                "chart": {
                    "axis": "#71717A",
                    "grid": "#3F3F46",
                    "tooltip": "#27272A",
                    "colors": [accent_primary, "#34D399", "#FBBF24", "#A78BFA", "#22D3EE", "#FB7185"]
                },
                "glass": {
                    "bg": "rgba(255, 255, 255, 0.05)",
                    "border": "rgba(255, 255, 255, 0.1)",
                    "shadow": "rgba(0, 0, 0, 0.3)"
                }
            }
        }
    else:
        return {
            "mode": "light",
            "colors": {
                "bg": {
                    "base": "#FAFAFA",
                    "raised": "#FFFFFF",
                    "elevated": "#F4F4F5",
                    "surface": "#E4E4E7"
                },
                "text": {
                    "primary": "#09090B",
                    "secondary": "#52525B",
                    "muted": "#71717A",
                    "disabled": "#A1A1AA"
                },
                "accent": {
                    "blue": "#60A5FA",
                    "emerald": "#34D399",
                    "amber": "#D4A574",
                    "coral": "#FB923C",
                    "violet": "#A78BFA",
                    "cyan": "#22D3EE",
                    "rose": "#FB7185",
                    "primary": accent_primary
                },
                "semantic": {
                    "success": "#4ADE80",
                    "warning": "#FBBF24",
                    "error": "#F87171",
                    "info": "#60A5FA"
                },
                "chart": {
                    "axis": "#71717A",
                    "grid": "#E4E4E7",
                    "tooltip": "#FFFFFF",
                    "colors": [accent_primary, "#34D399", "#FBBF24", "#A78BFA", "#22D3EE", "#FB7185"]
                },
                "glass": {
                    "bg": "rgba(0, 0, 0, 0.03)",
                    "border": "rgba(0, 0, 0, 0.08)",
                    "shadow": "rgba(0, 0, 0, 0.1)"
                }
            }
        }


def generate_theme_config_ts(theme_config: dict) -> str:
    """Generate TypeScript content for theme.config.ts."""
    mode = theme_config.get("mode", "light")
    colors = theme_config.get("colors", {})
    bg = colors.get("bg", {})
    text = colors.get("text", {})
    accent = colors.get("accent", {})
    semantic = colors.get("semantic", {})
    chart = colors.get("chart", {})
    glass = colors.get("glass", {})

    chart_colors_str = ", ".join([f"'{c}'" for c in chart.get("colors", [])])

    return f'''/**
 * Theme Configuration
 * HYPER-PPT 2.0 Design Token System
 *
 * ⚠️ AUTO-GENERATED BY ARCHITECT AGENT
 * This file is regenerated on each PPT generation run.
 * Manual edits will be overwritten.
 *
 * Generated at: {datetime.now().isoformat()}
 */

export type ThemeMode = 'light' | 'dark'

export interface ThemeColors {{
  bg: {{
    base: string
    raised: string
    elevated: string
    surface: string
  }}
  text: {{
    primary: string
    secondary: string
    muted: string
    disabled: string
  }}
  accent: {{
    blue: string
    emerald: string
    amber: string
    coral: string
    violet: string
    cyan: string
    rose: string
    primary: string
  }}
  semantic: {{
    success: string
    warning: string
    error: string
    info: string
  }}
  chart: {{
    axis: string
    grid: string
    tooltip: string
    colors: string[]
  }}
  glass: {{
    bg: string
    border: string
    shadow: string
  }}
}}

export interface ThemeConfig {{
  mode: ThemeMode
  colors: ThemeColors
}}

// =============================================================================
// LIGHT THEME PRESET
// =============================================================================
export const lightTheme: ThemeColors = {{
  bg: {{
    base: '#FAFAFA',
    raised: '#FFFFFF',
    elevated: '#F4F4F5',
    surface: '#E4E4E7',
  }},
  text: {{
    primary: '#09090B',
    secondary: '#52525B',
    muted: '#71717A',
    disabled: '#A1A1AA',
  }},
  accent: {{
    blue: '#60A5FA',
    emerald: '#34D399',
    amber: '#D4A574',
    coral: '#FB923C',
    violet: '#A78BFA',
    cyan: '#22D3EE',
    rose: '#FB7185',
    primary: '#60A5FA',
  }},
  semantic: {{
    success: '#4ADE80',
    warning: '#FBBF24',
    error: '#F87171',
    info: '#60A5FA',
  }},
  chart: {{
    axis: '#71717A',
    grid: '#E4E4E7',
    tooltip: '#FFFFFF',
    colors: ['#60A5FA', '#34D399', '#FBBF24', '#A78BFA', '#22D3EE', '#FB7185'],
  }},
  glass: {{
    bg: 'rgba(0, 0, 0, 0.03)',
    border: 'rgba(0, 0, 0, 0.08)',
    shadow: 'rgba(0, 0, 0, 0.1)',
  }},
}}

// =============================================================================
// DARK THEME PRESET
// =============================================================================
export const darkTheme: ThemeColors = {{
  bg: {{
    base: '#09090B',
    raised: '#18181B',
    elevated: '#27272A',
    surface: '#3F3F46',
  }},
  text: {{
    primary: '#FAFAFA',
    secondary: '#A1A1AA',
    muted: '#71717A',
    disabled: '#52525B',
  }},
  accent: {{
    blue: '#60A5FA',
    emerald: '#34D399',
    amber: '#D4A574',
    coral: '#FB923C',
    violet: '#A78BFA',
    cyan: '#22D3EE',
    rose: '#FB7185',
    primary: '#60A5FA',
  }},
  semantic: {{
    success: '#4ADE80',
    warning: '#FBBF24',
    error: '#F87171',
    info: '#60A5FA',
  }},
  chart: {{
    axis: '#71717A',
    grid: '#3F3F46',
    tooltip: '#27272A',
    colors: ['#60A5FA', '#34D399', '#FBBF24', '#A78BFA', '#22D3EE', '#FB7185'],
  }},
  glass: {{
    bg: 'rgba(255, 255, 255, 0.05)',
    border: 'rgba(255, 255, 255, 0.1)',
    shadow: 'rgba(0, 0, 0, 0.3)',
  }},
}}

// =============================================================================
// CURRENT THEME (Generated by Architect)
// =============================================================================
export const currentTheme: ThemeConfig = {{
  mode: '{mode}',
  colors: {{
    bg: {{
      base: '{bg.get("base", "#FAFAFA")}',
      raised: '{bg.get("raised", "#FFFFFF")}',
      elevated: '{bg.get("elevated", "#F4F4F5")}',
      surface: '{bg.get("surface", "#E4E4E7")}',
    }},
    text: {{
      primary: '{text.get("primary", "#09090B")}',
      secondary: '{text.get("secondary", "#52525B")}',
      muted: '{text.get("muted", "#71717A")}',
      disabled: '{text.get("disabled", "#A1A1AA")}',
    }},
    accent: {{
      blue: '{accent.get("blue", "#60A5FA")}',
      emerald: '{accent.get("emerald", "#34D399")}',
      amber: '{accent.get("amber", "#D4A574")}',
      coral: '{accent.get("coral", "#FB923C")}',
      violet: '{accent.get("violet", "#A78BFA")}',
      cyan: '{accent.get("cyan", "#22D3EE")}',
      rose: '{accent.get("rose", "#FB7185")}',
      primary: '{accent.get("primary", "#60A5FA")}',
    }},
    semantic: {{
      success: '{semantic.get("success", "#4ADE80")}',
      warning: '{semantic.get("warning", "#FBBF24")}',
      error: '{semantic.get("error", "#F87171")}',
      info: '{semantic.get("info", "#60A5FA")}',
    }},
    chart: {{
      axis: '{chart.get("axis", "#71717A")}',
      grid: '{chart.get("grid", "#E4E4E7")}',
      tooltip: '{chart.get("tooltip", "#FFFFFF")}',
      colors: [{chart_colors_str}],
    }},
    glass: {{
      bg: '{glass.get("bg", "rgba(0, 0, 0, 0.03)")}',
      border: '{glass.get("border", "rgba(0, 0, 0, 0.08)")}',
      shadow: '{glass.get("shadow", "rgba(0, 0, 0, 0.1)")}',
    }},
  }},
}}

// =============================================================================
// CONVENIENCE EXPORTS
// =============================================================================
export const colors = currentTheme.colors
export const mode = currentTheme.mode

/**
 * Get colors for a specific theme mode
 */
export function getThemeColors(themeMode: ThemeMode): ThemeColors {{
  return themeMode === 'dark' ? darkTheme : lightTheme
}}

/**
 * Create a custom theme by merging with base theme
 */
export function createTheme(
  baseMode: ThemeMode,
  overrides: Partial<ThemeColors>
): ThemeColors {{
  const base = getThemeColors(baseMode)
  return {{
    ...base,
    ...overrides,
    bg: {{ ...base.bg, ...overrides.bg }},
    text: {{ ...base.text, ...overrides.text }},
    accent: {{ ...base.accent, ...overrides.accent }},
    semantic: {{ ...base.semantic, ...overrides.semantic }},
    chart: {{ ...base.chart, ...overrides.chart }},
    glass: {{ ...base.glass, ...overrides.glass }},
  }}
}}
'''


# =============================================================================
# TYPOGRAPHY CONFIG GENERATOR (04_type_spec implementation)
# =============================================================================

def write_typography_config(blueprint: dict, topic: str) -> bool:
    """
    Write typography.config.ts from pre-computed typography config.
    This integrates the Python pre-computation layer (design_templates.py).

    Args:
        blueprint: The Architect blueprint
        topic: Original user topic (for keyword matching)

    Returns: True if successful, False otherwise
    """
    global logger

    logger.section("Typography Config 生成")

    # === 预计算层集成 ===
    # 1. 从 blueprint 获取 typography_selection (可选覆盖)
    typography_selection = blueprint.get("typography_selection", {})

    # 2. 检查是否是 Architect 的自由字体选择 (新模式)
    # 如果 typography_selection 包含 display_font, title_font 等字段，使用自由选择模式
    if typography_selection.get("display_font") or typography_selection.get("title_font"):
        # === 新模式: Architect 从 font_library 自由选择字体 ===
        logger.info("检测到 Architect 自由字体选择模式")
        typography_config = get_typography_config_from_selection(typography_selection)

        if typography_config.get("selected_stack") == "custom":
            logger.success("字体栈: 自定义组合 (Architect 自由选择)")
        else:
            logger.warning("字体选择验证失败，回退到默认 tech 栈")
    else:
        # === 旧模式: 使用预定义字体栈 ===
        override_stack = typography_selection.get("font_stack")
        title_override = typography_selection.get("title_font_override")
        display_override = typography_selection.get("display_font_override")

        # 调用 Python 预计算函数获取 typography_config
        typography_config = get_typography_config(
            topic=topic,
            override_stack=override_stack,
            title_font_override=title_override,
            display_font_override=display_override
        )

        selected_stack = typography_config.get("selected_stack", "editorial")
        stack_name = FONT_STACKS.get(selected_stack, {}).get("name", selected_stack)
        logger.success(f"字体栈选择: {selected_stack} ({stack_name})")

        if override_stack:
            logger.info(f"  (Architect 覆盖: {override_stack})")

    # 3. 输出字体选择信息
    logger.info(f"  Display: {typography_config['fonts']['display']['family']}")
    logger.info(f"  Title: {typography_config['fonts']['title']['family']}")
    logger.info(f"  Body: {typography_config['fonts']['body']['family']}")
    logger.info(f"  Chinese: {typography_config['fonts']['chinese']['family']}")

    # 3. 注入到 blueprint 中供后续使用
    blueprint["typography_config"] = typography_config

    # 4. 生成 TypeScript 文件
    typography_path = PROJECT_ROOT / "src" / "theme" / "typography.config.ts"

    try:
        ts_content = generate_typography_config_ts(typography_config)
        typography_path.parent.mkdir(parents=True, exist_ok=True)
        typography_path.write_text(ts_content, encoding="utf-8")
        logger.log_file_operation("WRITE", str(typography_path), True, len(ts_content))
        logger.success(f"typography.config.ts 已写入 ({len(ts_content)} 字符)")
        return True
    except Exception as e:
        logger.error(f"写入 typography.config.ts 失败", exception=e)
        return False


def generate_typography_config_ts(typography_config: dict) -> str:
    """Generate TypeScript content for typography.config.ts."""
    fonts = typography_config.get("fonts", {})
    scale = typography_config.get("scale", {})
    selected_stack = typography_config.get("selected_stack", "editorial")
    google_fonts_url = typography_config.get("google_fonts_url", "")

    # Build font definitions
    font_defs = []
    for role, font_def in fonts.items():
        family = font_def.get("family", "Inter")
        fallback = font_def.get("fallback", "sans-serif")
        font_defs.append(f"""    {role}: {{
      family: '{family}',
      fallback: '{fallback}',
      stack: "'{family}', {fallback}",
    }}""")

    fonts_ts = ",\n".join(font_defs)

    # Build scale definitions
    scale_defs = []
    for level, level_def in scale.items():
        size = level_def.get("size", "text-lg")
        weight = level_def.get("weight", "font-normal")
        tracking = level_def.get("tracking", "tracking-normal")
        leading = level_def.get("leading", "leading-normal")
        scale_defs.append(f"""    {level}: {{
      size: '{size}',
      weight: '{weight}',
      tracking: '{tracking}',
      leading: '{leading}',
    }}""")

    scale_ts = ",\n".join(scale_defs)

    return f'''/**
 * Typography Configuration
 * HYPER-PPT 2.0 Font Token System
 *
 * AUTO-GENERATED BY run_ppt_generation.py
 * This file is regenerated on each PPT generation run.
 *
 * Generated at: {datetime.now().isoformat()}
 * Selected Stack: {selected_stack}
 */

export interface FontDefinition {{
  family: string
  fallback: string
  stack: string
}}

export interface ScaleLevel {{
  size: string
  weight: string
  tracking: string
  leading: string
}}

export interface TypographyConfig {{
  selectedStack: string
  googleFontsUrl: string
  fonts: Record<string, FontDefinition>
  scale: Record<string, ScaleLevel>
}}

export const currentTypography: TypographyConfig = {{
  selectedStack: '{selected_stack}',
  googleFontsUrl: '{google_fonts_url}',
  fonts: {{
{fonts_ts}
  }},
  scale: {{
{scale_ts}
  }},
}}

// Convenience exports
export const fonts = currentTypography.fonts
export const scale = currentTypography.scale

/**
 * Get font stack for a role
 */
export function getFontStack(role: keyof typeof currentTypography.fonts): string {{
  return currentTypography.fonts[role]?.stack || currentTypography.fonts.body.stack
}}

/**
 * Get scale styles for a level
 */
export function getScaleStyles(level: keyof typeof currentTypography.scale): ScaleLevel {{
  return currentTypography.scale[level] || currentTypography.scale.body
}}
'''


def update_index_html_fonts(typography_config: dict) -> bool:
    """
    Update index.html with the new Google Fonts link.
    Replaces existing fonts.googleapis.com link with the generated URL.

    Args:
        typography_config: Typography config with google_fonts_url

    Returns: True if successful, False otherwise
    """
    global logger

    logger.section("更新 index.html Google Fonts")

    index_html_path = PROJECT_ROOT / "index.html"

    if not index_html_path.exists():
        logger.error("index.html 不存在")
        return False

    try:
        html_content = index_html_path.read_text(encoding="utf-8")

        # Get the new Google Fonts URL
        new_fonts_url = typography_config.get("google_fonts_url", "")

        if not new_fonts_url:
            logger.warning("No Google Fonts URL in typography_config, using default")
            return True

        # Find and replace existing Google Fonts link
        # Pattern: <link href="https://fonts.googleapis.com/css2?..." rel="stylesheet">
        pattern = r'<link\s+href="https://fonts\.googleapis\.com/css2\?[^"]*"\s+rel="stylesheet"\s*/?>'
        replacement = f'<link href="{new_fonts_url}" rel="stylesheet">'

        new_html, count = re.subn(pattern, replacement, html_content)

        if count > 0:
            index_html_path.write_text(new_html, encoding="utf-8")
            logger.log_file_operation("WRITE", str(index_html_path), True, len(new_html))
            logger.success(f"Google Fonts link 已更新")
            logger.info(f"  URL: {new_fonts_url[:80]}...")
            return True
        else:
            logger.warning("未找到现有的 Google Fonts link，尝试添加...")
            # Try to add before </head>
            if "</head>" in html_content:
                link_tag = f'    <link href="{new_fonts_url}" rel="stylesheet">\n  '
                new_html = html_content.replace("</head>", link_tag + "</head>")
                index_html_path.write_text(new_html, encoding="utf-8")
                logger.success("Google Fonts link 已添加")
                return True
            else:
                logger.error("无法找到 </head> 标签")
                return False

    except Exception as e:
        logger.error(f"更新 index.html 失败", exception=e)
        return False


def update_css_font_variables(typography_config: dict) -> bool:
    """
    Update src/index.css with new font CSS variables.
    This ensures CSS variables match the typography_config.

    Args:
        typography_config: Typography config with fonts

    Returns: True if successful, False otherwise
    """
    global logger

    logger.section("更新 CSS 字体变量")

    index_css_path = PROJECT_ROOT / "src" / "index.css"

    if not index_css_path.exists():
        logger.error("src/index.css 不存在")
        return False

    try:
        css_content = index_css_path.read_text(encoding="utf-8")

        fonts = typography_config.get("fonts", {})

        # Build new font variable definitions
        display_font = fonts.get("display", {})
        title_font = fonts.get("title", {})
        body_font = fonts.get("body", {})
        chinese_font = fonts.get("chinese", {})
        mono_font = fonts.get("mono", {})

        new_font_vars = f"""  /* Typography - AUTO-GENERATED by run_ppt_generation.py */
  --font-display: '{display_font.get("family", "Playfair Display")}', {display_font.get("fallback", "serif")};
  --font-title: '{title_font.get("family", "Montserrat")}', {title_font.get("fallback", "sans-serif")};
  --font-sans: '{chinese_font.get("family", "Noto Sans SC")}', '{body_font.get("family", "Inter")}', {body_font.get("fallback", "sans-serif")};
  --font-body: '{body_font.get("family", "Inter")}', {body_font.get("fallback", "sans-serif")};
  --font-mono: '{mono_font.get("family", "JetBrains Mono")}', {mono_font.get("fallback", "monospace")};"""

        # Pattern to match existing font variable block
        # Matches from "/* Typography" comment to the last --font-* line
        pattern = r'/\* Typography[^*]*\*/\s*--font-display:[^;]+;\s*--font-title:[^;]+;\s*--font-sans:[^;]+;\s*--font-body:[^;]+;\s*--font-mono:[^;]+;'

        new_css, count = re.subn(pattern, new_font_vars, css_content, flags=re.DOTALL)

        if count > 0:
            index_css_path.write_text(new_css, encoding="utf-8")
            logger.log_file_operation("WRITE", str(index_css_path), True, len(new_css))
            logger.success("CSS 字体变量已更新")
            logger.info(f"  --font-display: {display_font.get('family')}")
            logger.info(f"  --font-title: {title_font.get('family')}")
            logger.info(f"  --font-body: {body_font.get('family')}")
            return True
        else:
            logger.warning("未找到现有的字体变量定义，CSS 保持不变")
            return True

    except Exception as e:
        logger.error(f"更新 CSS 字体变量失败", exception=e)
        return False


async def run_architect(topic: str) -> tuple[dict | None, TokenUsage]:
    """
    Phase 1: Run Architect Agent to generate blueprint JSON.
    Uses Claude Code SDK for API access.

    Returns: (blueprint dict or None, token_usage)
    """
    global logger
    token_usage = TokenUsage()

    logger.header("PHASE 1: Architect Agent - 生成蓝图")
    logger.info(f"主题: {topic}")

    start_time = time.time()

    # === IMPROVE_SPEC v2: 使用 architect_a.md 提示词文件 ===
    # 从文件加载完整的 Architect 提示词，包含 theme_config 必填要求
    architect_prompt_file = PROMPTS_DIR / "architect_a.md"
    if architect_prompt_file.exists():
        architect_base_prompt = architect_prompt_file.read_text(encoding="utf-8")
        logger.success(f"加载 architect_a.md ({len(architect_base_prompt)} 字符)")
        logger.debug("Architect prompt loaded from file", {
            "file": str(architect_prompt_file),
            "length": len(architect_base_prompt)
        })
    else:
        logger.warning("architect_a.md 不存在，使用内置提示词")
        architect_base_prompt = ""

    # 构建完整的用户提示词
    user_prompt = f"""{architect_base_prompt}

---

# 当前任务

主题: {topic}

## ⚠️ 关键要求 (MUST DO)

1. **必须生成 theme_config 字段** - 这是强制要求！
   根据主题 "{topic}" 选择合适的配色方案：
   - 科技/AI/智能相关 → dark mode + #3b82f6 (蓝色)
   - 金融/商业相关 → dark mode + #34d399 (绿色)
   - 教育/培训相关 → light mode + #60a5fa (亮蓝)
   - 医疗/健康相关 → light mode + #14b8a6 (青色)

2. **必须生成完整的 10 页** - 从 index 1 到 10

3. **3D 组件约束** - 如果使用 anchor_type: "3d"，必须指定有效的 3d_element.theme:
   - 有效值: 'ev-car' | 'tech-product' | 'smart-office' | 'industrial' | 'mobile-device'
   - ❌ 禁止: 'tech', 'office', 'car' 等缩写

4. **使用 Write 工具保存到 blueprint_output.json**

## theme_config 必须包含的结构

```json
{{
  "theme_config": {{
    "mode": "dark",
    "colors": {{
      "bg": {{
        "base": "#09090B",
        "raised": "#18181B",
        "elevated": "#27272A",
        "surface": "#3F3F46"
      }},
      "text": {{
        "primary": "#FAFAFA",
        "secondary": "#A1A1AA",
        "muted": "#71717A",
        "disabled": "#52525B"
      }},
      "accent": {{
        "blue": "#60A5FA",
        "emerald": "#34D399",
        "amber": "#D4A574",
        "coral": "#FB923C",
        "violet": "#A78BFA",
        "cyan": "#22D3EE",
        "rose": "#FB7185",
        "primary": "#3b82f6"
      }},
      "semantic": {{
        "success": "#4ADE80",
        "warning": "#FBBF24",
        "error": "#F87171",
        "info": "#60A5FA"
      }},
      "chart": {{
        "axis": "#71717A",
        "grid": "#3F3F46",
        "tooltip": "#27272A",
        "colors": ["#3b82f6", "#34d399", "#fbbf24", "#a78bfa", "#22d3ee", "#fb7185"]
      }},
      "glass": {{
        "bg": "rgba(255, 255, 255, 0.05)",
        "border": "rgba(255, 255, 255, 0.1)",
        "shadow": "rgba(0, 0, 0, 0.3)"
      }}
    }}
  }}
}}
```

请立即使用 Write 工具生成完整的 blueprint JSON。"""

    logger.log_architect_input(topic, user_prompt)
    logger.progress("   [NET]", "调用 Claude Code SDK...", "blue")

    # Output file path for blueprint
    blueprint_file = PROJECT_ROOT / "blueprint_output.json"

    try:
        # Use Claude Code SDK with Write tool only (fast single-turn)
        options = ClaudeAgentOptions(
            model="opus",
            system_prompt="""你是PPT蓝图的艺术总监 (Style A)。

【强制要求】
1. 生成完整10页JSON蓝图
2. 必须包含 theme_config 字段 (动态配色方案)
3. 必须包含 global_style, global_budgets
4. 每页必须有 visual_intent, layout_contract, anchor_type
5. 3D 页面的 3d_element.theme 必须使用有效值: 'ev-car', 'tech-product', 'smart-office', 'industrial', 'mobile-device'

用Write工具保存到blueprint_output.json。""",
            allowed_tools=["Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=2  # IMPROVE_SPEC: 1→2 允许自检
        )

        logger.debug("SDK options configured", {
            "model": "opus",
            "allowed_tools": ["Write"],
            "max_turns": 1,
            "cwd": str(PROJECT_ROOT)
        })

        file_prompt = user_prompt

        blueprint_json = ""
        message_count = 0
        tool_use_count = 0

        async for message in query(prompt=file_prompt, options=options):
            message_count += 1
            logger.debug(f"Received message #{message_count}", {"type": type(message).__name__})

            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        tool_use_count += 1
                        logger.debug(f"ToolUseBlock: {block.name}", {
                            "tool": block.name,
                            "input_keys": list(block.input.keys()) if block.input else []
                        })
                        if block.name == "Write":
                            content = block.input.get("content", "")
                            file_path = block.input.get("file_path", "")
                            if content:
                                blueprint_json = content
                                logger.debug("Write tool captured content", {
                                    "content_length": len(content),
                                    "file_path": file_path
                                })
                                print("W", end="", flush=True)
                    elif isinstance(block, TextBlock):
                        logger.debug(f"TextBlock received", {"length": len(block.text)})
                        print(".", end="", flush=True)
            elif isinstance(message, ResultMessage):
                logger.debug("ResultMessage received", {
                    "has_usage": message.usage is not None
                })
                if message.usage:
                    token_usage.input_tokens = message.usage.get('input_tokens', 0)
                    token_usage.output_tokens = message.usage.get('output_tokens', 0)
                    logger.log_architect_tokens(token_usage.input_tokens, token_usage.output_tokens)

        elapsed = time.time() - start_time
        print()  # newline after progress dots
        logger.success(f"Architect 完成 ({elapsed:.1f}s)", {
            "elapsed": elapsed,
            "message_count": message_count,
            "tool_use_count": tool_use_count
        })

        # 尝试获取 JSON 输出
        if not blueprint_json:
            logger.warning("Write tool 未捕获到内容，尝试读取文件...")
            if blueprint_file.exists():
                blueprint_json = blueprint_file.read_text(encoding="utf-8")
                logger.log_file_operation("READ", str(blueprint_file), True, len(blueprint_json))
                logger.info(f"从文件读取成功: {len(blueprint_json)} bytes")
            else:
                logger.error("未获取到 JSON 输出，文件也不存在", data={
                    "blueprint_file": str(blueprint_file),
                    "file_exists": False
                })
                logger.log_architect_output(None, None, "No JSON output captured and file does not exist")
                return None, token_usage

        logger.debug("Raw JSON output", {"length": len(blueprint_json), "preview": blueprint_json[:500]})

    except Exception as e:
        logger.error(f"Architect API 错误", exception=e)
        logger.log_architect_output(None, None, str(e))
        return None, token_usage

    # Parse JSON
    logger.section("解析 Architect JSON 输出")
    try:
        clean_json = blueprint_json.strip()
        logger.debug("Cleaning JSON", {"original_length": len(blueprint_json)})

        # Remove markdown code block markers
        if clean_json.startswith("```"):
            lines = clean_json.split("\n")
            clean_json = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
            logger.debug("Removed markdown code block")
        if clean_json.startswith("json"):
            clean_json = clean_json[4:].strip()
            logger.debug("Removed 'json' prefix")

        # Try to parse, if fails try to fix common issues
        try:
            blueprint = json.loads(clean_json)
            logger.success("JSON 解析成功")
        except json.JSONDecodeError as e:
            logger.warning(f"JSON 不完整，尝试修复...", {"error": str(e), "position": e.pos})

            # 策略1: 尝试找到最后一个完整的 slide 对象
            blueprint = None

            # 找到所有完整的 slide 对象的结束位置
            # 查找 "slide_number": X 的模式来定位每个 slide
            import re
            slide_pattern = r'"slide_number"\s*:\s*(\d+)'
            slide_matches = list(re.finditer(slide_pattern, clean_json))

            logger.debug("Found slide markers", {"count": len(slide_matches)})

            if slide_matches:
                # 从最后一个 slide 开始，逐个尝试截断并修复
                for i in range(len(slide_matches) - 1, 0, -1):
                    # 找到当前 slide 开始位置之前的 '{'
                    slide_start = slide_matches[i].start()
                    # 向前查找这个 slide 对象的开始 '{'
                    brace_count = 0
                    obj_start = slide_start
                    for j in range(slide_start, -1, -1):
                        if clean_json[j] == '}':
                            brace_count += 1
                        elif clean_json[j] == '{':
                            if brace_count == 0:
                                obj_start = j
                                break
                            brace_count -= 1

                    # 截断到这个 slide 之前（保留完整的前面的 slides）
                    truncated = clean_json[:obj_start].rstrip().rstrip(',')

                    # 补充闭合括号
                    open_braces = truncated.count('{') - truncated.count('}')
                    open_brackets = truncated.count('[') - truncated.count(']')
                    truncated += ']' * open_brackets + '}' * open_braces

                    logger.debug(f"Trying truncation before slide {i+1}", {
                        "truncate_pos": obj_start,
                        "open_braces": open_braces,
                        "open_brackets": open_brackets
                    })

                    try:
                        blueprint = json.loads(truncated)
                        slides_count = len(blueprint.get("slides", []))
                        logger.success(f"JSON 修复成功 (保留了 {slides_count} 页)")
                        break
                    except json.JSONDecodeError:
                        continue

            # 策略2: 如果策略1失败，尝试原来的简单修复
            if blueprint is None:
                last_valid = clean_json.rfind('}')
                if last_valid > 0:
                    test_json = clean_json[:last_valid+1]
                    open_braces = test_json.count('{') - test_json.count('}')
                    open_brackets = test_json.count('[') - test_json.count(']')
                    test_json += ']' * open_brackets + '}' * open_braces
                    logger.debug("Fallback: simple brace fix", {
                        "open_braces": open_braces,
                        "open_brackets": open_brackets,
                        "added_chars": ']' * open_brackets + '}' * open_braces
                    })
                    try:
                        blueprint = json.loads(test_json)
                        logger.success("JSON 修复成功 (简单修复)")
                    except Exception as fix_error:
                        logger.error("JSON 修复失败", exception=fix_error)
                        raise e
                else:
                    raise e

            if blueprint is None:
                raise e

        # Normalize design_system field (may be in various locations)
        logger.debug("Normalizing blueprint structure...")
        design_sys = (blueprint.get("design_system") or
                     blueprint.get("design_guidelines") or
                     blueprint.get("designGuidelines") or
                     blueprint.get("metadata", {}).get("theme") or
                     blueprint.get("metadata", {}).get("design_system"))

        # Handle nested structure (presentation.slides or just slides)
        if "presentation" in blueprint and "slides" in blueprint["presentation"]:
            blueprint = {"slides": blueprint["presentation"]["slides"]}
            logger.debug("Extracted slides from nested 'presentation' structure")

        # Ensure design_system is present at top level
        if design_sys:
            blueprint["design_system"] = design_sys
            logger.debug("design_system found and set")
        elif "design_guidelines" in blueprint:
            blueprint["design_system"] = blueprint.pop("design_guidelines")
            logger.debug("Renamed design_guidelines to design_system")
        elif "designGuidelines" in blueprint:
            blueprint["design_system"] = blueprint.pop("designGuidelines")
            logger.debug("Renamed designGuidelines to design_system")
        elif "metadata" in blueprint and "theme" in blueprint["metadata"]:
            blueprint["design_system"] = blueprint["metadata"]["theme"]
            logger.debug("Extracted design_system from metadata.theme")
        else:
            logger.warning("No design_system found in blueprint")

        # Normalize slide fields
        slides = blueprint.get("slides", [])
        logger.info(f"处理 {len(slides)} 页幻灯片数据...")

        # 完整性验证：检查 slides 数量
        if len(slides) < 10:
            logger.warning(f"蓝图不完整: 只有 {len(slides)} 页 (期望 10 页)", {
                "slides_count": len(slides),
                "expected": 10,
                "missing": 10 - len(slides)
            })
            # 如果 slides 太少，可能是截断太严重，记录但继续处理
            if len(slides) < 5:
                logger.error(f"蓝图严重不完整: 只有 {len(slides)} 页，无法继续")
                logger.log_architect_output(blueprint_json, blueprint, f"Only {len(slides)} slides generated")
                return None, token_usage

        for i, slide in enumerate(slides):
            slide_num = slide.get("slide_number", i + 1)
            # Handle image_suggestion from various sources
            if "image_suggestion" not in slide:
                content = slide.get("content", {})
                design_notes = slide.get("design_notes", {})
                img_sug = (slide.get("visual_suggestion") or
                          (content.get("visual_description") if isinstance(content, dict) else None) or
                          (content.get("image_suggestion") if isinstance(content, dict) else None) or
                          (design_notes.get("visual_description") if isinstance(design_notes, dict) else None))
                if img_sug:
                    slide["image_suggestion"] = img_sug
            # Ensure 3d_element exists
            if "3d_element" not in slide:
                slide["3d_element"] = None

            logger.debug(f"Slide {slide_num} processed", {
                "type": slide.get("type"),
                "title": slide.get("title", "")[:30],
                "has_bullets": "bullets" in slide,
                "has_data_points": "data_points" in slide,
                "has_image_query": "image_query" in slide,
                "3d_element": slide.get("3d_element")
            })

        # Save to file
        output_path = PROJECT_ROOT / "blueprint_output.json"
        output_content = json.dumps(blueprint, ensure_ascii=False, indent=2)
        output_path.write_text(output_content, encoding="utf-8")
        logger.log_file_operation("WRITE", str(output_path), True, len(output_content))

        logger.success(f"生成了 {len(slides)} 页蓝图")
        logger.info(f"已保存: {output_path}")

        logger.log_architect_output(blueprint_json, blueprint)

        return blueprint, token_usage

    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析最终失败", exception=e, data={
            "error_position": e.pos,
            "error_line": e.lineno,
            "raw_preview": blueprint_json[:500] if blueprint_json else None
        })
        logger.log_architect_output(blueprint_json, None, str(e))
        return None, token_usage


async def run_worker(slide_index: int, slide_blueprint: dict, design_system: dict, global_style: dict = None, global_budgets: dict = None, typography_config: dict = None) -> tuple[int, bool, str, TokenUsage]:
    """
    Run a single Worker Agent to generate slide code.
    Uses Claude Code SDK with single-turn query and Write tool.

    IMPROVE_SPEC: 使用裁剪后的 context 和新的 6 层约束提示词 (含 Typography Contract)

    Args:
        slide_index: 1-10
        slide_blueprint: This slide's data from Architect (包含 visual_intent, layout_contract, anchor_type)
        design_system: Global design system from Architect (colors, typography, animation)
        global_style: Style A 全局样式 (base_theme, accent_color, typography_mode)
        global_budgets: Style A 全局预算 (color, decor, motion limits)

    Returns: (slide_index, success, error_message, token_usage)
    """
    global logger
    token_usage = TokenUsage()
    slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"
    slide_type = slide_blueprint.get("type", "content")

    logger.log_worker_start(slide_index, slide_blueprint)

    # Create temp directory for prompt files
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)

    # === IMPROVE_SPEC: 设置默认的 global_style 和 global_budgets ===
    if global_style is None:
        global_style = {
            "base_theme": "dark_premium",
            "accent_color": "#3b82f6",
            "typography_mode": "editorial"
        }
    
    if global_budgets is None:
        global_budgets = {
            "color_budget_total": 3,
            "decor_budget_max": 2,
            "motion_budget_max": 6,
            "loop_animation_allowed": False
        }
    
    # 确保 slide_blueprint 有必要的字段 (兼容旧蓝图)
    if "visual_intent" not in slide_blueprint:
        # 根据 slide type 推断 visual_intent
        type_to_intent = {
            "cover": "dramatic", "hook": "dramatic", "cta": "dramatic",
            "problem": "editorial", "insight": "data_heavy", "proof": "data_heavy",
            "solution": "minimal", "product": "product_hero", "team": "minimal",
            "roadmap": "editorial"
        }
        slide_blueprint["visual_intent"] = type_to_intent.get(slide_type, "editorial")
    
    if "layout_contract" not in slide_blueprint:
        slide_blueprint["layout_contract"] = {
            "hero_ratio": 0.5,
            "density": 0.4,
            "structure": "single_hero"
        }
    
    if "anchor_type" not in slide_blueprint:
        # 根据 slide type 推断 anchor_type
        type_to_anchor = {
            "cover": "image", "hook": "big_number", "problem": "chart",
            "insight": "chart", "solution": "image", "product": "3d",
            "proof": "chart", "roadmap": "chart", "team": "image", "cta": "big_number"
        }
        slide_blueprint["anchor_type"] = type_to_anchor.get(slide_type, "chart")
    
    if "allowed_component_families" not in slide_blueprint:
        # 根据 anchor_type 推断允许的组件族
        anchor = slide_blueprint["anchor_type"]
        if anchor == "chart":
            slide_blueprint["allowed_component_families"] = ["Charts", "Typography"]
        elif anchor == "image":
            slide_blueprint["allowed_component_families"] = ["Images", "Typography"]
        elif anchor == "3d":
            slide_blueprint["allowed_component_families"] = ["3D", "Typography"]
        else:
            slide_blueprint["allowed_component_families"] = ["Typography"]

    # Design system from Architect (not hardcoded)
    design_system_json = json.dumps(design_system, ensure_ascii=False, indent=2)

    # === IMPROVE_SPEC: 使用新的 context assembly 构建裁剪后的提示词 ===
    try:
        worker_prompt = build_worker_prompt_a(
            slide_index=slide_index,
            slide_blueprint=slide_blueprint,
            global_style=global_style,
            global_budgets=global_budgets,
            typography_config=typography_config
        )
        logger.debug(f"Worker {slide_index}: IMPROVE_SPEC prompt built", {
            "prompt_length": len(worker_prompt),
            "visual_intent": slide_blueprint.get("visual_intent"),
            "anchor_type": slide_blueprint.get("anchor_type"),
            "families": slide_blueprint.get("allowed_component_families"),
            "has_typography": typography_config is not None
        })
    except Exception as e:
        logger.warning(f"Worker {slide_index}: Failed to build IMPROVE_SPEC prompt, using fallback", {"error": str(e)})
        # Fallback to simple prompt
        worker_prompt = f"""# 🎬 Slide {slide_index} 代码生成 (Style A)

## 📋 本页蓝图数据
{json.dumps(slide_blueprint, ensure_ascii=False, indent=2)}

## 🎨 设计系统
{design_system_json}

## 🚨 Hard Rules
1. 必须用 SlideWrapper 包裹，h-full w-full
2. 必须使用大边距 px-16 lg:px-20 py-16
3. 必须有一个视觉锚点 ({slide_blueprint.get("anchor_type", "chart")})
4. 禁止给文字加背景容器
5. 禁止循环动画

## 🎯 输出
使用 Write 工具保存到 src/routes/slide_{slide_index}.tsx
代码第一行必须是 import"""

    start_time = time.time()
    try:
        logger.progress(f"   [W{slide_index}]", f"生成中 (类型: {slide_type}, 意图: {slide_blueprint.get('visual_intent', 'editorial')})...", "yellow")

        # === IMPROVE_SPEC: 写入裁剪后的提示词到临时文件 ===
        prompt_file = tmp_dir / f"worker_{slide_index}_prompt.md"
        prompt_file.write_text(worker_prompt, encoding="utf-8")
        logger.log_file_operation("WRITE", str(prompt_file), True, len(worker_prompt))
        logger.log_worker_prompt(slide_index, worker_prompt, str(prompt_file))

        # Short prompt that tells agent to read the file
        # 强调使用相对路径，避免远程服务器路径问题
        # 强化：必须立即使用工具，不要输出思考文本
        short_prompt = f"""读取 .tmp/worker_{slide_index}_prompt.md 获取完整指令，然后用 Write 工具写入代码。

【关键规则】
1. 立即使用 Read 工具读取指令文件
2. 读取后立即使用 Write 工具写入 TSX 代码
3. 禁止输出任何解释、思考或说明文本
4. Write 工具必须使用相对路径: src/routes/slide_{slide_index}.tsx
5. 禁止使用绝对路径"""

        # Simple short system prompt to avoid command line limit
        # All detailed instructions are in the temp file
        # 强调相对路径要求 + 强制使用工具
        options = ClaudeAgentOptions(
            model="opus",
            system_prompt="""你是顶级React设计师，专门生成TSX代码。

【强制规则】
1. 只使用工具操作，禁止输出解释文本
2. 立即用 Read 工具读取指令，然后用 Write 工具写入代码
3. Write 工具必须使用相对路径如 src/routes/slide_X.tsx
4. 禁止使用绝对路径
5. 输出必须是有效的 TSX 代码，不是说明文字""",
            allowed_tools=["Read", "Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=4  # IMPROVE_SPEC: 3→4 允许验证后修复
        )

        logger.debug(f"Worker {slide_index}: SDK options configured", {
            "model": "opus",
            "allowed_tools": ["Read", "Write"],
            "max_turns": 3,
            "short_prompt": short_prompt
        })

        code = ""
        assistant_text = ""
        message_count = 0
        tool_uses = []

        async for message in query(prompt=short_prompt, options=options):
            message_count += 1

            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        tool_uses.append({
                            "tool": block.name,
                            "input_keys": list(block.input.keys()) if block.input else []
                        })
                        logger.debug(f"Worker {slide_index}: ToolUseBlock", {
                            "tool": block.name,
                            "message_num": message_count
                        })
                        if block.name == "Write":
                            # Capture the code from Write tool input
                            # IMPROVE_SPEC: 只保留目标 slide_X.tsx 文件的内容，避免覆盖
                            write_path = block.input.get("file_path", "")
                            write_content = block.input.get("content", "")
                            # 只保留目标 slide 文件的内容 (修复双文件捕获 Bug)
                            if f"slide_{slide_index}.tsx" in write_path:
                                code = write_content
                                logger.debug(f"Worker {slide_index}: Write tool captured TSX", {
                                    "code_length": len(code),
                                    "file_path": write_path
                                })
                            else:
                                logger.debug(f"Worker {slide_index}: Write tool (non-target)", {
                                    "file_path": write_path,
                                    "content_length": len(write_content)
                                })
                    elif isinstance(block, TextBlock):
                        assistant_text += block.text
                        logger.debug(f"Worker {slide_index}: TextBlock", {
                            "text_length": len(block.text)
                        })
            elif isinstance(message, ResultMessage):
                if message.usage:
                    token_usage.input_tokens = message.usage.get('input_tokens', 0)
                    token_usage.output_tokens = message.usage.get('output_tokens', 0)
                    logger.log_worker_tokens(slide_index, token_usage.input_tokens, token_usage.output_tokens)

        logger.debug(f"Worker {slide_index}: Query completed", {
            "message_count": message_count,
            "tool_uses": tool_uses,
            "code_captured": len(code) > 0,
            "assistant_text_length": len(assistant_text)
        })

        # Fallback 1: if Write tool didn't capture, read the file
        if not code and slide_file.exists():
            code = slide_file.read_text(encoding="utf-8")
            logger.debug(f"Worker {slide_index}: Fallback 1 - read from file", {
                "file_path": str(slide_file),
                "code_length": len(code)
            })
            logger.log_file_operation("READ", str(slide_file), True, len(code))

        # Fallback 2: if agent returned code as plain text, persist it ourselves
        if not code and assistant_text.strip():
            logger.debug(f"Worker {slide_index}: Fallback 2 - extract from assistant text")
            cleaned = assistant_text.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
                cleaned = cleaned.strip()
            code = cleaned

        if not code:
            error_msg = "No code was produced or written"
            logger.error(f"Worker {slide_index}: {error_msg}", data={
                "message_count": message_count,
                "tool_uses": tool_uses,
                "assistant_text_preview": assistant_text[:500] if assistant_text else None
            })
            logger.log_worker_output(slide_index, None, str(slide_file), False, error_msg)
            return (slide_index, False, error_msg, token_usage)

        # ⚠️ 关键修复：确保文件存在，如果不存在则本地写入
        # 这解决了 Claude SDK 使用错误绝对路径导致文件写到远程服务器的问题
        if slide_file.exists():
            actual_content = slide_file.read_text(encoding="utf-8")
            logger.debug(f"Worker {slide_index}: File verification", {
                "file_exists": True,
                "file_size": len(actual_content),
                "content_matches": actual_content == code,
                "first_line": actual_content.split('\n')[0][:100] if actual_content else None
            })
        else:
            # 文件不存在 - 使用捕获的代码本地写入
            logger.warning(f"Worker {slide_index}: File not found, writing locally...", {
                "expected_path": str(slide_file),
                "code_length": len(code)
            })
            try:
                slide_file.write_text(code, encoding="utf-8")
                logger.success(f"Worker {slide_index}: Local write successful")
                logger.log_file_operation("WRITE", str(slide_file), True, len(code))
            except Exception as write_err:
                logger.error(f"Worker {slide_index}: Local write failed", exception=write_err)
                logger.log_worker_output(slide_index, code, str(slide_file), False, f"Local write failed: {write_err}")
                return (slide_index, False, f"Local write failed: {write_err}", token_usage)

        # ============================================
        # COLOR POST-PROCESSOR: 自动替换硬编码颜色为 Token Classes
        # ============================================
        try:
            # 读取当前文件内容 (可能是SDK写入的，也可能是本地写入的)
            current_code = slide_file.read_text(encoding="utf-8")

            # 获取主题模式 (dark/light)
            theme_mode = "dark"
            if global_style and isinstance(global_style, dict):
                base_theme = global_style.get("base_theme", "dark_premium")
                theme_mode = "light" if "light" in base_theme.lower() else "dark"

            # 执行颜色后处理
            processed_code, color_stats = process_slide_colors(current_code, slide_index, theme_mode, verbose=False)

            # 如果有替换，写回文件
            if color_stats["total_replacements"] > 0 or color_stats["slide_index_added"]:
                slide_file.write_text(processed_code, encoding="utf-8")
                logger.success(f"Worker {slide_index}: Color post-processing applied", {
                    "replacements": color_stats["total_replacements"],
                    "bg": color_stats["bg_replacements"],
                    "text": color_stats["text_replacements"],
                    "accent": color_stats["accent_replacements"],
                    "slideIndex_added": color_stats["slide_index_added"]
                })
                # 更新 code 变量用于后续验证
                code = processed_code
            else:
                logger.debug(f"Worker {slide_index}: No color replacements needed")

        except Exception as post_err:
            logger.warning(f"Worker {slide_index}: Color post-processing failed", {
                "error": str(post_err)
            })
            # 后处理失败不影响整体流程，继续验证

        # ============================================
        # FONT POST-PROCESSING (与颜色后处理平行)
        # 为标题元素添加字体 Token Classes
        # ============================================
        try:
            # 读取最新代码（可能被颜色后处理修改过）
            current_code = slide_file.read_text(encoding="utf-8")

            # 执行字体后处理
            processed_code, font_stats = process_slide_fonts(current_code, slide_index, verbose=False)

            # 如果有修改，写回文件
            if font_stats["total_modifications"] > 0:
                slide_file.write_text(processed_code, encoding="utf-8")
                logger.success(f"Worker {slide_index}: Font post-processing applied", {
                    "total": font_stats["total_modifications"],
                    "fontFamily_replacements": font_stats["font_family_replacements"],
                    "title_additions": font_stats["title_font_additions"],
                    "metric_additions": font_stats["metric_font_additions"]
                })
                # 更新 code 变量用于后续验证
                code = processed_code
            else:
                logger.debug(f"Worker {slide_index}: No font modifications needed")

        except Exception as font_err:
            logger.warning(f"Worker {slide_index}: Font post-processing failed", {
                "error": str(font_err)
            })
            # 后处理失败不影响整体流程，继续验证

        # ============================================
        # IMPROVE_SPEC: 本地验证
        # ============================================
        validation = validate_slide_tsx(code, slide_index)

        if not validation.valid:
            # 验证失败 - 记录错误
            logger.warning(f"Worker {slide_index}: 验证失败", {
                "errors": validation.errors,
                "warnings": validation.warnings
            })
            # 即使验证失败，文件已经写入，仍返回成功但记录警告
            # 这样用户可以手动修复，而不是完全失败
            for err in validation.errors:
                logger.warning(f"Worker {slide_index}: Validation error - {err}")

        if validation.warnings:
            for warn in validation.warnings:
                logger.debug(f"Worker {slide_index}: Validation warning - {warn}")

        elapsed = time.time() - start_time

        # 如果验证通过或只有警告，视为成功
        if validation.valid:
            logger.progress(f"   [W{slide_index}]", f"完成 ({elapsed:.1f}s) | {token_usage.total} tokens | ✓ 验证通过", "green")
        else:
            logger.progress(f"   [W{slide_index}]", f"完成 ({elapsed:.1f}s) | {token_usage.total} tokens | ⚠ 验证警告", "yellow")

        logger.log_worker_output(slide_index, code, str(slide_file), True)

        return (slide_index, True, "", token_usage)

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Worker {slide_index}: 异常", exception=e)
        logger.progress(f"   [W{slide_index}]", f"失败 ({elapsed:.1f}s): {str(e)[:50]}", "red")
        logger.log_worker_output(slide_index, None, str(slide_file), False, str(e))
        return (slide_index, False, str(e), token_usage)


async def run_workers_parallel(blueprint: dict) -> tuple[list[int], list[str], float, TokenUsage]:
    """
    Phase 2: Run 10 Worker Agents in parallel.
    Uses Claude Code SDK with single-turn queries for each worker.

    Returns: (successful_slides, errors, elapsed_time, total_token_usage)
    """
    global logger
    total_tokens = TokenUsage()

    logger.header("PHASE 2: Worker Agents - 并行生成 10 页幻灯片")

    slides = blueprint.get("slides", [])
    design_system = blueprint.get("design_system", {})  # Get design system from Architect

    # === IMPROVE_SPEC: 提取 global_style 和 global_budgets ===
    global_style = blueprint.get("global_style", {
        "base_theme": "dark_premium",
        "accent_color": "#3b82f6",
        "typography_mode": "editorial"
    })

    # 注入 theme_config 到 global_style 中，供 Workers 使用
    theme_config = blueprint.get("theme_config")
    if theme_config:
        global_style["theme_config"] = theme_config
        logger.success("theme_config 已注入到 global_style")
        logger.debug("注入的 theme_config", {
            "mode": theme_config.get("mode"),
            "colors_keys": list(theme_config.get("colors", {}).keys())
        })
    else:
        logger.warning("Blueprint 缺少 theme_config，Workers 将使用默认颜色")

    global_budgets = blueprint.get("global_budgets", {
        "color_budget_total": 3,
        "decor_budget_max": 2,
        "motion_budget_max": 6,
        "loop_animation_allowed": False
    })

    # === 04_type_spec: 提取 typography_config ===
    typography_config = blueprint.get("typography_config")
    if typography_config:
        logger.success("typography_config 已加载")
        logger.debug("Typography 配置", {
            "selected_stack": typography_config.get("selected_stack"),
            "fonts": {k: v.get("family") for k, v in typography_config.get("fonts", {}).items()}
        })
    else:
        logger.warning("Blueprint 缺少 typography_config，Workers 将使用默认字体")

    logger.info(f"蓝图包含 {len(slides)} 页")
    logger.info(f"Style A 配置: theme={global_style.get('base_theme')}, accent={global_style.get('accent_color')}")

    if len(slides) != 10:
        logger.warning(f"蓝图中只有 {len(slides)} 页，将补齐到 10 页")

    if design_system:
        logger.info(f"使用 Architect 定义的设计系统")
        logger.debug("Design system", design_system)
    else:
        logger.warning("未找到设计系统，使用默认值")
        design_system = {
            "colors": {
                "background": "bg-slate-900" if global_style.get("base_theme") == "dark_premium" else "bg-white",
                "text_primary": "text-white" if global_style.get("base_theme") == "dark_premium" else "text-slate-900",
                "text_secondary": "text-slate-400" if global_style.get("base_theme") == "dark_premium" else "text-slate-600",
                "accent_primary": global_style.get("accent_color", "#3b82f6")
            },
            "typography": {
                "title_size": "text-5xl lg:text-6xl",
                "subtitle_size": "text-xl lg:text-2xl",
                "body_size": "text-lg",
                "font_weight": "font-bold"
            },
            "animation": {"easing": "[0.22, 1, 0.36, 1]", "duration": 0.6, "stagger_delay": 0.1}
        }

    start_time = time.time()

    # Create tasks for all 10 workers (using Claude Code SDK)
    # === IMPROVE_SPEC: 传递 global_style, global_budgets, typography_config ===
    tasks = []
    for i in range(1, 11):
        slide_blueprint = slides[i-1] if i <= len(slides) else {"slide_number": i, "type": "placeholder", "index": i}
        task = asyncio.create_task(run_worker(i, slide_blueprint, design_system, global_style, global_budgets, typography_config))
        tasks.append(task)
        logger.info(f"启动 Worker {i} (类型: {slide_blueprint.get('type', 'unknown')}, 意图: {slide_blueprint.get('visual_intent', 'N/A')})")

    # Wait for all workers with timeout
    logger.section("等待所有 Workers 完成...")
    results = await asyncio.gather(*tasks, return_exceptions=True)

    elapsed = time.time() - start_time

    # Process results
    successful = []
    errors = []

    logger.section("Workers 结果汇总")

    for result in results:
        if isinstance(result, Exception):
            error_msg = f"Worker exception: {str(result)}"
            errors.append(error_msg)
            logger.error(error_msg, exception=result)
        elif isinstance(result, tuple):
            slide_idx, success, error, worker_tokens = result
            total_tokens = total_tokens + worker_tokens
            if success:
                successful.append(slide_idx)
                logger.success(f"Slide {slide_idx} 完成")
            else:
                error_msg = f"Slide {slide_idx}: {error}"
                errors.append(error_msg)
                logger.error(f"Slide {slide_idx} 失败: {error}")

    logger.info(f"\n结果: {len(successful)}/10 成功 ({elapsed:.1f}s)")
    logger.info(f"Workers 总计 Tokens: {total_tokens.input_tokens:,} in + {total_tokens.output_tokens:,} out = {total_tokens.total:,}")

    # Log which files were actually created
    logger.section("文件验证")
    for i in range(1, 11):
        slide_file = ROUTES_DIR / f"slide_{i}.tsx"
        if slide_file.exists():
            content = slide_file.read_text(encoding="utf-8")
            first_line = content.split('\n')[0] if content else "(empty)"
            logger.debug(f"slide_{i}.tsx", {
                "exists": True,
                "size": len(content),
                "first_line": first_line[:80]
            })
            if i in successful:
                logger.success(f"slide_{i}.tsx: {len(content)} bytes")
            else:
                logger.warning(f"slide_{i}.tsx: exists but marked as failed")
        else:
            logger.error(f"slide_{i}.tsx: 文件不存在!")

    return successful, errors, elapsed, total_tokens


async def main(topic: str) -> GenerationResult:
    """
    Main workflow: Architect + 10 Parallel Workers
    """
    global logger
    logger = PPTLogger(topic)

    logger.header("Hyper-PPT Generation Workflow")
    logger.info(f"主题: {topic}")
    logger.info(f"目标时间: < {TOTAL_TIMEOUT}s")
    logger.info(f"项目根目录: {PROJECT_ROOT}")
    logger.info(f"路由目录: {ROUTES_DIR}")
    logger.info(f"日志目录: {LOGS_DIR}")

    total_start = time.time()
    errors = []

    # Load context pack
    logger.section("加载配置文件")
    if CONTEXT_PACK_PATH.exists():
        try:
            context_pack = json.loads(CONTEXT_PACK_PATH.read_text(encoding="utf-8"))
            logger.success(f"context_pack.json 加载成功 ({len(context_pack)} 个顶级键)")
            logger.debug("context_pack keys", {"keys": list(context_pack.keys())})
        except Exception as e:
            logger.error("context_pack.json 解析失败", exception=e)
            context_pack = {}
    else:
        context_pack = {}
        logger.warning("context_pack.json 不存在，使用空配置")

    # Ensure routes directory exists
    if not ROUTES_DIR.exists():
        ROUTES_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"创建路由目录: {ROUTES_DIR}")

    # Phase 1: Architect
    architect_start = time.time()
    blueprint, architect_tokens = await run_architect(topic)
    architect_time = time.time() - architect_start
    total_tokens = architect_tokens

    if not blueprint:
        error_msg = "Architect failed to generate blueprint"
        logger.error(error_msg)

        result = GenerationResult(
            success=False,
            blueprint=None,
            slides_generated=[],
            total_time_seconds=time.time() - total_start,
            architect_time_seconds=architect_time,
            worker_time_seconds=0,
            errors=[error_msg],
            token_usage=total_tokens
        )
        logger.log_result(result)
        logger.print_summary()
        logger.save()
        return result

    # Save blueprint for debugging
    blueprint_path = PROJECT_ROOT / "blueprint_output.json"
    blueprint_content = json.dumps(blueprint, ensure_ascii=False, indent=2)
    blueprint_path.write_text(blueprint_content, encoding="utf-8")
    logger.log_file_operation("WRITE", str(blueprint_path), True, len(blueprint_content))
    logger.info(f"蓝图已保存: {blueprint_path}")

    # Validate blueprint structure (详细日志)
    is_valid, validation_errors = validate_blueprint(blueprint, logger)
    if not is_valid:
        logger.warning("Blueprint 验证发现问题，但继续执行...")
        errors.extend(validation_errors)

    # Write theme.config.ts from blueprint
    logger.section("Writing Theme Configuration")
    write_theme_config(blueprint)

    # Write typography.config.ts from pre-computed config (04_type_spec)
    logger.section("Writing Typography Configuration")
    write_typography_config(blueprint, topic)

    # Update index.html with Google Fonts link
    typography_config = blueprint.get("typography_config", {})
    if typography_config:
        update_index_html_fonts(typography_config)
        update_css_font_variables(typography_config)

    # Phase 2: Workers (using Claude Code SDK)
    successful_slides, worker_errors, worker_time, worker_tokens = await run_workers_parallel(blueprint)
    errors.extend(worker_errors)
    total_tokens = total_tokens + worker_tokens

    total_time = time.time() - total_start

    # Final report
    logger.header("Generation Complete!")
    logger.info(f"总时间: {total_time:.1f}s")
    logger.info(f"Architect: {architect_time:.1f}s")
    logger.info(f"Workers: {worker_time:.1f}s")
    logger.info(f"成功: {len(successful_slides)}/10 页")

    if total_time < TOTAL_TIMEOUT:
        logger.success(f"目标达成! (< {TOTAL_TIMEOUT}s)")
    else:
        logger.warning(f"超时 (>{TOTAL_TIMEOUT}s)")

    # Token usage summary
    logger.section("Token Usage Summary")
    logger.info(f"Architect: {architect_tokens.input_tokens:,} in + {architect_tokens.output_tokens:,} out = {architect_tokens.total:,}")
    logger.info(f"Workers:   {worker_tokens.input_tokens:,} in + {worker_tokens.output_tokens:,} out = {worker_tokens.total:,}")
    logger.info(f"总计:      {total_tokens.input_tokens:,} in + {total_tokens.output_tokens:,} out = {total_tokens.total:,}")

    result = GenerationResult(
        success=len(successful_slides) >= 8,  # At least 80% success
        blueprint=blueprint,
        slides_generated=successful_slides,
        total_time_seconds=total_time,
        architect_time_seconds=architect_time,
        worker_time_seconds=worker_time,
        errors=errors,
        token_usage=total_tokens
    )

    logger.log_result(result)
    logger.print_summary()
    logger.save()

    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hyper-PPT Generation Workflow")
    parser.add_argument("topic", nargs="?", default="AI 驱动的智能办公平台", help="演示主题")
    parser.add_argument("--output", "-o", type=str, help="输出目录")

    args = parser.parse_args()

    result = asyncio.run(main(args.topic))

    # Exit with appropriate code
    sys.exit(0 if result.success else 1)
