"""
ClaudeSDKClient - Multi-turn Conversation Client
================================================
基于 claude_agent_sdk 封装的多轮对话客户端

核心功能:
1. 可控的多轮对话 (2-3 turns)
2. 每轮响应收集和验证
3. Token 追踪
4. 并行执行支持

设计原则:
- 封装 query() 的复杂性
- 提供清晰的 turn-by-turn 控制
- 支持 asyncio 并行
"""

import asyncio
import json
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, AsyncIterator
import logging

# Claude Agent SDK imports
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
    ResultMessage,
    ToolUseBlock,
    ToolResultBlock,
)


# ============================================================
# Data Classes
# ============================================================

@dataclass
class TokenUsage:
    """Token usage tracking for a single turn or cumulative."""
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

    def __repr__(self) -> str:
        return f"TokenUsage(in={self.input_tokens:,}, out={self.output_tokens:,}, total={self.total:,})"


class TurnStatus(Enum):
    """Status of a single turn."""
    SUCCESS = "success"
    VALIDATION_FAILED = "validation_failed"
    ERROR = "error"
    TIMEOUT = "timeout"


@dataclass
class ToolCall:
    """Record of a tool call made during a turn."""
    name: str
    input: Dict[str, Any]
    output: Optional[str] = None


@dataclass
class TurnResult:
    """Result of a single conversation turn."""
    turn_number: int
    status: TurnStatus
    text_content: str = ""
    tool_calls: List[ToolCall] = field(default_factory=list)
    captured_outputs: Dict[str, Any] = field(default_factory=dict)
    tokens: TokenUsage = field(default_factory=TokenUsage)
    elapsed_seconds: float = 0.0
    error_message: Optional[str] = None
    validation_errors: List[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return self.status == TurnStatus.SUCCESS

    def get_write_content(self, file_pattern: str = None) -> Optional[str]:
        """Get content from Write tool calls, optionally filtered by file pattern."""
        for tool in self.tool_calls:
            if tool.name == "Write":
                file_path = tool.input.get("file_path", "")
                content = tool.input.get("content", "")
                if file_pattern is None or file_pattern in file_path:
                    return content
        return None


@dataclass
class ConversationResult:
    """Result of a multi-turn conversation."""
    success: bool
    turns: List[TurnResult] = field(default_factory=list)
    final_output: Any = None
    total_tokens: TokenUsage = field(default_factory=TokenUsage)
    total_elapsed_seconds: float = 0.0
    errors: List[str] = field(default_factory=list)

    @property
    def turn_count(self) -> int:
        return len(self.turns)


# ============================================================
# Validators
# ============================================================

class OutputValidator:
    """Base class for output validators."""

    def validate(self, turn_result: TurnResult) -> Tuple[bool, List[str]]:
        """
        Validate a turn result.

        Returns:
            (is_valid, list of error messages)
        """
        raise NotImplementedError


class JsonValidator(OutputValidator):
    """Validates JSON output from Write tool."""

    def __init__(self, required_keys: List[str] = None, min_items: Dict[str, int] = None):
        self.required_keys = required_keys or []
        self.min_items = min_items or {}

    def validate(self, turn_result: TurnResult) -> Tuple[bool, List[str]]:
        errors = []
        content = turn_result.get_write_content(".json")

        if not content:
            return False, ["No JSON content written"]

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            return False, [f"Invalid JSON: {e}"]

        for key in self.required_keys:
            if key not in data:
                errors.append(f"Missing required key: {key}")

        for key, min_count in self.min_items.items():
            items = data.get(key, [])
            if not isinstance(items, list):
                errors.append(f"Key '{key}' is not a list")
            elif len(items) < min_count:
                errors.append(f"Key '{key}' has {len(items)} items, expected at least {min_count}")

        return len(errors) == 0, errors


class TsxValidator(OutputValidator):
    """Validates TSX code output."""

    def __init__(
        self,
        required_imports: List[str] = None,
        forbidden_patterns: List[str] = None,
        min_lines: int = 20
    ):
        self.required_imports = required_imports or ["createFileRoute"]
        self.forbidden_patterns = forbidden_patterns or []
        self.min_lines = min_lines

    def validate(self, turn_result: TurnResult) -> Tuple[bool, List[str]]:
        errors = []
        content = turn_result.get_write_content(".tsx")

        if not content:
            return False, ["No TSX content written"]

        lines = content.split("\n")
        if len(lines) < self.min_lines:
            errors.append(f"Code too short: {len(lines)} lines (min: {self.min_lines})")

        # Check first line is import
        if lines and not lines[0].strip().startswith("import"):
            errors.append("First line must be an import statement")

        for required in self.required_imports:
            if required not in content:
                errors.append(f"Missing required import/pattern: {required}")

        for forbidden in self.forbidden_patterns:
            if forbidden in content:
                errors.append(f"Contains forbidden pattern: {forbidden}")

        return len(errors) == 0, errors


class FileExistsValidator(OutputValidator):
    """Validates that specified files were created."""

    def __init__(self, expected_files: List[Path]):
        self.expected_files = expected_files

    def validate(self, turn_result: TurnResult) -> Tuple[bool, List[str]]:
        errors = []
        for file_path in self.expected_files:
            if not file_path.exists():
                errors.append(f"File not created: {file_path}")
            elif file_path.stat().st_size < 50:
                errors.append(f"File too small: {file_path}")
        return len(errors) == 0, errors


# ============================================================
# ClaudeSDKClient
# ============================================================

class ClaudeSDKClient:
    """
    Multi-turn conversation client for Claude Agent SDK.

    支持:
    - 可控的多轮对话
    - 每轮验证
    - 自动修复轮次
    - Token 追踪
    - 并行执行

    Example:
        client = ClaudeSDKClient(
            model="opus",
            cwd="/path/to/project",
            system_prompt="You are a code generator."
        )

        # Turn 1: Generate
        result1 = await client.turn("Generate the code", validator=TsxValidator())

        # Turn 2: Fix if needed
        if not result1.success:
            result2 = await client.turn(f"Fix these issues: {result1.validation_errors}")

        # Get final result
        final = client.get_conversation_result()
    """

    def __init__(
        self,
        model: str = "opus",
        system_prompt: str = "",
        cwd: str = ".",
        allowed_tools: List[str] = None,
        permission_mode: str = "acceptEdits",
        max_turns_per_query: int = 3,
        timeout_seconds: float = 90.0,
        logger: logging.Logger = None
    ):
        """
        Initialize the client.

        Args:
            model: Claude model to use ("opus", "sonnet", etc.)
            system_prompt: System prompt for the conversation
            cwd: Working directory for file operations
            allowed_tools: List of allowed tools (default: ["Read", "Write"])
            permission_mode: Permission mode for tools
            max_turns_per_query: Max turns within a single query call
            timeout_seconds: Timeout for each query call
            logger: Optional logger instance
        """
        self.model = model
        self.system_prompt = system_prompt
        self.cwd = cwd
        self.allowed_tools = allowed_tools or ["Read", "Write"]
        self.permission_mode = permission_mode
        self.max_turns_per_query = max_turns_per_query
        self.timeout_seconds = timeout_seconds
        self.logger = logger or logging.getLogger(__name__)

        # Conversation state
        self._turns: List[TurnResult] = []
        self._total_tokens = TokenUsage()
        self._start_time: Optional[float] = None
        self._conversation_id: Optional[str] = None

    def reset(self) -> None:
        """Reset conversation state for a new conversation."""
        self._turns = []
        self._total_tokens = TokenUsage()
        self._start_time = None
        self._conversation_id = None

    async def turn(
        self,
        prompt: str,
        validator: OutputValidator = None,
        capture_write_content: bool = True,
        extra_context: str = ""
    ) -> TurnResult:
        """
        Execute a single conversation turn.

        Args:
            prompt: User prompt for this turn
            validator: Optional validator for the output
            capture_write_content: Whether to capture Write tool content
            extra_context: Additional context to prepend to prompt

        Returns:
            TurnResult with status, content, and validation info
        """
        if self._start_time is None:
            self._start_time = time.time()

        turn_number = len(self._turns) + 1
        turn_start = time.time()

        # Build full prompt
        full_prompt = f"{extra_context}\n\n{prompt}" if extra_context else prompt

        # Configure options
        options = ClaudeAgentOptions(
            model=self.model,
            system_prompt=self.system_prompt,
            allowed_tools=self.allowed_tools,
            permission_mode=self.permission_mode,
            cwd=self.cwd,
            max_turns=self.max_turns_per_query
        )

        result = TurnResult(turn_number=turn_number)

        try:
            async for message in query(prompt=full_prompt, options=options):
                await self._process_message(message, result, capture_write_content)

        except asyncio.TimeoutError:
            result.status = TurnStatus.TIMEOUT
            result.error_message = f"Turn timed out after {self.timeout_seconds}s"
            self.logger.error(f"Turn {turn_number} timeout")

        except Exception as e:
            result.status = TurnStatus.ERROR
            result.error_message = str(e)
            self.logger.error(f"Turn {turn_number} error: {e}")

        result.elapsed_seconds = time.time() - turn_start

        # Validate if validator provided
        if validator and result.status not in (TurnStatus.ERROR, TurnStatus.TIMEOUT):
            is_valid, errors = validator.validate(result)
            if is_valid:
                result.status = TurnStatus.SUCCESS
            else:
                result.status = TurnStatus.VALIDATION_FAILED
                result.validation_errors = errors
        elif result.status not in (TurnStatus.ERROR, TurnStatus.TIMEOUT):
            result.status = TurnStatus.SUCCESS

        # Update totals
        self._total_tokens = self._total_tokens + result.tokens
        self._turns.append(result)

        self.logger.info(
            f"Turn {turn_number}: {result.status.value} | "
            f"Tools: {len(result.tool_calls)} | "
            f"Tokens: {result.tokens.total:,} | "
            f"Time: {result.elapsed_seconds:.1f}s"
        )

        return result

    async def _process_message(
        self,
        message: Any,
        result: TurnResult,
        capture_write_content: bool
    ) -> None:
        """Process a single message from the query stream."""
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    result.text_content += block.text
                elif isinstance(block, ToolUseBlock):
                    tool_call = ToolCall(
                        name=block.name,
                        input=block.input or {}
                    )
                    result.tool_calls.append(tool_call)

                    # Capture Write content
                    if capture_write_content and block.name == "Write":
                        content = block.input.get("content", "")
                        file_path = block.input.get("file_path", "")
                        if content:
                            result.captured_outputs[file_path] = content

        elif isinstance(message, ResultMessage):
            if message.usage:
                result.tokens.input_tokens = message.usage.get('input_tokens', 0)
                result.tokens.output_tokens = message.usage.get('output_tokens', 0)

    async def turn_with_retry(
        self,
        prompt: str,
        validator: OutputValidator,
        max_retries: int = 2,
        fix_prompt_template: str = "Please fix these issues:\n{errors}\n\nOriginal task: {original}"
    ) -> TurnResult:
        """
        Execute a turn with automatic retry on validation failure.

        Args:
            prompt: Initial prompt
            validator: Validator for output
            max_retries: Maximum retry attempts
            fix_prompt_template: Template for retry prompts

        Returns:
            Final TurnResult (success or last failure)
        """
        result = await self.turn(prompt, validator)

        for retry in range(max_retries):
            if result.success:
                break

            if result.status == TurnStatus.VALIDATION_FAILED:
                errors_text = "\n".join(f"- {e}" for e in result.validation_errors)
                fix_prompt = fix_prompt_template.format(
                    errors=errors_text,
                    original=prompt
                )
                self.logger.info(f"Retry {retry + 1}/{max_retries} for validation errors")
                result = await self.turn(fix_prompt, validator)
            else:
                # Don't retry on ERROR or TIMEOUT
                break

        return result

    def get_conversation_result(self) -> ConversationResult:
        """Get the complete conversation result."""
        success = any(t.success for t in self._turns)
        final_output = None

        # Get output from last successful turn
        for turn in reversed(self._turns):
            if turn.success and turn.captured_outputs:
                final_output = turn.captured_outputs
                break

        errors = []
        for turn in self._turns:
            if turn.error_message:
                errors.append(f"Turn {turn.turn_number}: {turn.error_message}")
            errors.extend(turn.validation_errors)

        elapsed = time.time() - self._start_time if self._start_time else 0

        return ConversationResult(
            success=success,
            turns=self._turns,
            final_output=final_output,
            total_tokens=self._total_tokens,
            total_elapsed_seconds=elapsed,
            errors=errors
        )

    @property
    def total_tokens(self) -> TokenUsage:
        return self._total_tokens

    @property
    def turn_count(self) -> int:
        return len(self._turns)


# ============================================================
# Parallel Execution Utilities
# ============================================================

class ParallelClientPool:
    """
    Pool for managing parallel ClaudeSDKClient executions.

    Supports running multiple independent conversations in parallel
    while tracking aggregate statistics.
    """

    def __init__(
        self,
        model: str = "opus",
        cwd: str = ".",
        max_concurrent: int = 10,
        logger: logging.Logger = None
    ):
        self.model = model
        self.cwd = cwd
        self.max_concurrent = max_concurrent
        self.logger = logger or logging.getLogger(__name__)
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._results: Dict[str, ConversationResult] = {}
        self._total_tokens = TokenUsage()

    async def run_task(
        self,
        task_id: str,
        system_prompt: str,
        prompts: List[str],
        validators: List[OutputValidator] = None,
        allowed_tools: List[str] = None
    ) -> ConversationResult:
        """
        Run a multi-turn task.

        Args:
            task_id: Unique identifier for this task
            system_prompt: System prompt
            prompts: List of prompts for each turn
            validators: Optional validators for each turn
            allowed_tools: Allowed tools

        Returns:
            ConversationResult
        """
        async with self._semaphore:
            client = ClaudeSDKClient(
                model=self.model,
                system_prompt=system_prompt,
                cwd=self.cwd,
                allowed_tools=allowed_tools or ["Read", "Write"],
                logger=self.logger
            )

            validators = validators or [None] * len(prompts)

            for i, (prompt, validator) in enumerate(zip(prompts, validators)):
                result = await client.turn(prompt, validator)
                if not result.success and i < len(prompts) - 1:
                    # Early exit if intermediate turn fails
                    self.logger.warning(f"Task {task_id} failed at turn {i + 1}")
                    break

            conv_result = client.get_conversation_result()
            self._results[task_id] = conv_result
            self._total_tokens = self._total_tokens + conv_result.total_tokens

            return conv_result

    async def run_parallel(
        self,
        tasks: List[Dict[str, Any]]
    ) -> Dict[str, ConversationResult]:
        """
        Run multiple tasks in parallel.

        Args:
            tasks: List of task configs, each with:
                - task_id: str
                - system_prompt: str
                - prompts: List[str]
                - validators: Optional[List[OutputValidator]]
                - allowed_tools: Optional[List[str]]

        Returns:
            Dict mapping task_id to ConversationResult
        """
        async_tasks = []
        for task in tasks:
            async_task = self.run_task(
                task_id=task["task_id"],
                system_prompt=task["system_prompt"],
                prompts=task["prompts"],
                validators=task.get("validators"),
                allowed_tools=task.get("allowed_tools")
            )
            async_tasks.append(async_task)

        await asyncio.gather(*async_tasks, return_exceptions=True)
        return self._results

    @property
    def total_tokens(self) -> TokenUsage:
        return self._total_tokens


# ============================================================
# High-level Functions for PPT Generation
# ============================================================

async def run_architect_optimized(
    topic: str,
    project_root: Path,
    logger: logging.Logger = None
) -> Tuple[Optional[dict], TokenUsage]:
    """
    Architect Agent with 2-turn flow:
    - Turn 1: Generate blueprint
    - Turn 2: Validate and fix if incomplete

    Args:
        topic: PPT topic
        project_root: Project root path
        logger: Optional logger

    Returns:
        (blueprint dict or None, token_usage)
    """
    logger = logger or logging.getLogger(__name__)

    client = ClaudeSDKClient(
        model="opus",
        system_prompt="""你是PPT蓝图的艺术总监 (Style A)。
生成完整10页JSON蓝图，包含:
- global_style
- global_budgets
- 每页: visual_intent, layout_contract, anchor_type, allowed_component_families

用Write工具保存到blueprint_output.json。""",
        cwd=str(project_root),
        allowed_tools=["Write"],
        max_turns_per_query=1,
        logger=logger
    )

    # Turn 1: Generate blueprint
    generate_prompt = f"""为主题 "{topic}" 生成10页PPT蓝图JSON (Style A: 统一、稳定、商业高端风格)。

## 输出要求
1. 必须生成完整的10页 (index 1-10)
2. JSON必须完整闭合
3. 使用 Write 工具保存到 blueprint_output.json

## JSON Schema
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
  "design_system": {{...}},
  "slides": [
    {{
      "index": 1,
      "type": "cover",
      "title": "...",
      "visual_intent": "dramatic",
      "layout_contract": {{"hero_ratio": 0.6, "density": 0.2, "structure": "single_hero"}},
      "anchor_type": "image",
      "allowed_component_families": ["Images", "Typography"]
    }}
    ... (共10页)
  ]
}}

开始生成!"""

    validator = JsonValidator(
        required_keys=["slides", "global_style"],
        min_items={"slides": 10}
    )

    result = await client.turn_with_retry(
        prompt=generate_prompt,
        validator=validator,
        max_retries=1,
        fix_prompt_template="""蓝图不完整，请修复:
{errors}

必须:
1. 确保有完整的10页slides
2. JSON格式正确闭合
3. 重新用Write保存到blueprint_output.json"""
    )

    if result.success:
        # Parse the blueprint
        content = result.get_write_content(".json")
        if content:
            try:
                blueprint = json.loads(content)
                # Save to file
                output_path = project_root / "blueprint_output.json"
                output_path.write_text(
                    json.dumps(blueprint, ensure_ascii=False, indent=2),
                    encoding="utf-8"
                )
                return blueprint, client.total_tokens
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")

    # Fallback: try to read from file
    blueprint_file = project_root / "blueprint_output.json"
    if blueprint_file.exists():
        try:
            content = blueprint_file.read_text(encoding="utf-8")
            blueprint = json.loads(content)
            return blueprint, client.total_tokens
        except Exception as e:
            logger.error(f"Fallback read failed: {e}")

    return None, client.total_tokens


async def run_worker_optimized(
    slide_index: int,
    slide_blueprint: dict,
    global_style: dict,
    global_budgets: dict,
    project_root: Path,
    worker_prompt: str,
    logger: logging.Logger = None
) -> Tuple[int, bool, str, TokenUsage]:
    """
    Worker Agent with 2-3 turn flow:
    - Turn 1: Read prompt file and generate
    - Turn 2: Validate output
    - Turn 3: Fix if needed (optional)

    Args:
        slide_index: Slide number (1-10)
        slide_blueprint: This slide's blueprint data
        global_style: Global style config
        global_budgets: Global budget config
        project_root: Project root path
        worker_prompt: Pre-built worker prompt
        logger: Optional logger

    Returns:
        (slide_index, success, error_message, token_usage)
    """
    logger = logger or logging.getLogger(__name__)

    # Write prompt to temp file
    tmp_dir = project_root / ".tmp"
    tmp_dir.mkdir(exist_ok=True)
    prompt_file = tmp_dir / f"worker_{slide_index}_prompt.md"
    prompt_file.write_text(worker_prompt, encoding="utf-8")

    client = ClaudeSDKClient(
        model="opus",
        system_prompt="""你是顶级React设计师。
按指令生成TSX代码。
Write工具必须使用相对路径如 src/routes/slide_X.tsx。""",
        cwd=str(project_root),
        allowed_tools=["Read", "Write"],
        max_turns_per_query=3,
        logger=logger
    )

    slide_file = project_root / "src" / "routes" / f"slide_{slide_index}.tsx"
    slide_type = slide_blueprint.get("type", "content")

    # Turn 1: Generate
    generate_prompt = f"""读取 .tmp/worker_{slide_index}_prompt.md 获取完整指令，然后生成代码。

必须用 Write 工具保存到相对路径 src/routes/slide_{slide_index}.tsx

页面类型: {slide_type}
视觉意图: {slide_blueprint.get('visual_intent', 'editorial')}
锚点类型: {slide_blueprint.get('anchor_type', 'chart')}"""

    # Define validator
    validator = TsxValidator(
        required_imports=["createFileRoute", "SlideWrapper"],
        forbidden_patterns=["repeat: Infinity"] if not global_budgets.get("loop_animation_allowed", False) else [],
        min_lines=25
    )

    result = await client.turn_with_retry(
        prompt=generate_prompt,
        validator=validator,
        max_retries=1,
        fix_prompt_template="""代码有问题，请修复:
{errors}

重新生成并用Write保存到 src/routes/slide_{slide_index}.tsx

原始要求: {original}"""
    )

    # Ensure file exists locally (handle remote path issue)
    if result.success:
        content = result.get_write_content(".tsx")
        if content and not slide_file.exists():
            slide_file.parent.mkdir(parents=True, exist_ok=True)
            slide_file.write_text(content, encoding="utf-8")
            logger.info(f"Worker {slide_index}: Local write fallback")

    conv_result = client.get_conversation_result()

    if conv_result.success:
        return (slide_index, True, "", client.total_tokens)
    else:
        error_msg = "; ".join(conv_result.errors) or "Unknown error"
        return (slide_index, False, error_msg, client.total_tokens)


async def run_workers_parallel_optimized(
    blueprint: dict,
    project_root: Path,
    build_worker_prompt_func: Callable,
    logger: logging.Logger = None,
    max_concurrent: int = 10
) -> Tuple[List[int], List[str], float, TokenUsage]:
    """
    Run 10 Worker Agents in parallel with optimized multi-turn flow.

    Args:
        blueprint: Complete blueprint from Architect
        project_root: Project root path
        build_worker_prompt_func: Function to build worker prompts
        logger: Optional logger
        max_concurrent: Max concurrent workers

    Returns:
        (successful_slides, errors, elapsed_time, total_token_usage)
    """
    logger = logger or logging.getLogger(__name__)
    start_time = time.time()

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

    # Create tasks
    tasks = []
    semaphore = asyncio.Semaphore(max_concurrent)

    async def bounded_worker(idx: int, slide_bp: dict) -> Tuple[int, bool, str, TokenUsage]:
        async with semaphore:
            # Build prompt using provided function
            worker_prompt = build_worker_prompt_func(
                slide_index=idx,
                slide_blueprint=slide_bp,
                global_style=global_style,
                global_budgets=global_budgets
            )
            return await run_worker_optimized(
                slide_index=idx,
                slide_blueprint=slide_bp,
                global_style=global_style,
                global_budgets=global_budgets,
                project_root=project_root,
                worker_prompt=worker_prompt,
                logger=logger
            )

    for i in range(1, 11):
        slide_bp = slides[i-1] if i <= len(slides) else {
            "index": i,
            "type": "placeholder",
            "title": f"Slide {i}"
        }
        tasks.append(bounded_worker(i, slide_bp))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Process results
    successful = []
    errors = []
    total_tokens = TokenUsage()

    for result in results:
        if isinstance(result, Exception):
            errors.append(f"Worker exception: {str(result)}")
        elif isinstance(result, tuple):
            slide_idx, success, error, worker_tokens = result
            total_tokens = total_tokens + worker_tokens
            if success:
                successful.append(slide_idx)
            else:
                errors.append(f"Slide {slide_idx}: {error}")

    elapsed = time.time() - start_time
    logger.info(f"Workers completed: {len(successful)}/10 in {elapsed:.1f}s")

    return successful, errors, elapsed, total_tokens


# ============================================================
# Token Statistics Utilities
# ============================================================

@dataclass
class GenerationStats:
    """Complete statistics for a PPT generation run."""
    architect_tokens: TokenUsage = field(default_factory=TokenUsage)
    worker_tokens: TokenUsage = field(default_factory=TokenUsage)
    architect_time_seconds: float = 0.0
    worker_time_seconds: float = 0.0
    total_time_seconds: float = 0.0
    slides_generated: int = 0
    slides_failed: int = 0

    @property
    def total_tokens(self) -> TokenUsage:
        return self.architect_tokens + self.worker_tokens

    @property
    def success_rate(self) -> float:
        total = self.slides_generated + self.slides_failed
        return self.slides_generated / total if total > 0 else 0.0

    def to_dict(self) -> dict:
        return {
            "architect_tokens": {
                "input": self.architect_tokens.input_tokens,
                "output": self.architect_tokens.output_tokens,
                "total": self.architect_tokens.total
            },
            "worker_tokens": {
                "input": self.worker_tokens.input_tokens,
                "output": self.worker_tokens.output_tokens,
                "total": self.worker_tokens.total
            },
            "total_tokens": self.total_tokens.total,
            "architect_time_seconds": self.architect_time_seconds,
            "worker_time_seconds": self.worker_time_seconds,
            "total_time_seconds": self.total_time_seconds,
            "slides_generated": self.slides_generated,
            "slides_failed": self.slides_failed,
            "success_rate": self.success_rate
        }

    def print_summary(self) -> None:
        print("\n" + "=" * 60)
        print("Generation Statistics")
        print("=" * 60)
        print(f"  Architect: {self.architect_tokens.total:,} tokens ({self.architect_time_seconds:.1f}s)")
        print(f"  Workers:   {self.worker_tokens.total:,} tokens ({self.worker_time_seconds:.1f}s)")
        print(f"  Total:     {self.total_tokens.total:,} tokens ({self.total_time_seconds:.1f}s)")
        print(f"  Success:   {self.slides_generated}/10 slides ({self.success_rate:.0%})")
        print("=" * 60)


# ============================================================
# Test / Example
# ============================================================

if __name__ == "__main__":
    async def test_client():
        """Test the ClaudeSDKClient."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            client = ClaudeSDKClient(
                model="sonnet",
                system_prompt="You are a helpful assistant.",
                cwd=str(tmp_path),
                allowed_tools=["Write"]
            )

            # Simple test turn
            result = await client.turn(
                "Write a JSON file with {\"test\": true} to test.json",
                validator=JsonValidator(required_keys=["test"])
            )

            print(f"Turn result: {result.status}")
            print(f"Tokens: {result.tokens}")
            print(f"Tool calls: {[t.name for t in result.tool_calls]}")

            conv = client.get_conversation_result()
            print(f"Conversation success: {conv.success}")

    asyncio.run(test_client())
