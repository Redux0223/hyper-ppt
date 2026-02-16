#!/usr/bin/env python3
"""Hyper-PPT Generation Workflow (OpenAI-Compatible API Version)

- Keeps *all* prompts/context exactly as in scripts/run_ppt_generation.py
- Replaces the Claude Code SDK transport with a 3rd-party OpenAI-compatible Chat Completions API
- Intended for Gemini models exposed via an OpenAI-compatible endpoint

Required env:
- OPENAI_API_KEY
- OPENAI_BASE_URL   (e.g. https://example.com/v1)
- OPENAI_MODEL      (e.g. gemini-3-pro-preview-thinking)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import types
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Optional


# =============================================================================
# OpenAI-compatible client (stdlib only)
# =============================================================================


def _openai_compat_endpoint(base_url: str) -> str:
    return f"{base_url.rstrip('/')}/chat/completions"


def _http_post_json(url: str, payload: dict, headers: dict, timeout: float) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url=url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    return json.loads(body)


async def _http_post_json_async(url: str, payload: dict, headers: dict, timeout: float) -> dict:
    return await asyncio.to_thread(_http_post_json, url, payload, headers, timeout)


class OpenAICompatChatClient:
    def __init__(self) -> None:
        self.api_key = os.environ.get("OPENAI_API_KEY")
        self.base_url = os.environ.get("OPENAI_BASE_URL")
        self.model = os.environ.get("OPENAI_MODEL")

        if not self.api_key or not self.base_url or not self.model:
            missing = [
                k
                for k in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_MODEL")
                if not os.environ.get(k)
            ]
            raise RuntimeError(f"Missing required env vars: {', '.join(missing)}")

        self.endpoint = _openai_compat_endpoint(self.base_url)

    async def chat_completions(
        self,
        *,
        messages: list[dict],
        tools: Optional[list[dict]] = None,
        tool_choice: Optional[str] = None,
        timeout: float = 120.0,
    ) -> dict:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload: dict = {
            "model": self.model,
            "messages": messages,
        }
        if tools is not None:
            payload["tools"] = tools
        if tool_choice is not None:
            payload["tool_choice"] = tool_choice

        try:
            return await _http_post_json_async(self.endpoint, payload, headers, timeout)
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            raise RuntimeError(
                f"HTTP {e.code} calling {self.endpoint}: {err_body[:2000]}"
            ) from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"Network error calling {self.endpoint}: {e}") from e


# =============================================================================
# claude_agent_sdk compatibility shim (injected into sys.modules)
# =============================================================================


@dataclass
class ClaudeAgentOptions:
    model: str = ""
    system_prompt: str = ""
    allowed_tools: Optional[List[str]] = None
    permission_mode: str = "acceptEdits"
    cwd: str = "."
    max_turns: int = 1


@dataclass
class TextBlock:
    text: str


@dataclass
class ToolUseBlock:
    name: str
    input: Dict[str, Any]


@dataclass
class ToolResultBlock:
    name: str
    content: str


@dataclass
class AssistantMessage:
    content: List[Any]


@dataclass
class ResultMessage:
    usage: Optional[Dict[str, int]] = None


@dataclass
class SystemMessage:
    content: str


def _safe_resolve_within_root(root: Path, rel_path: str) -> Path:
    p = Path(rel_path)
    if p.is_absolute() or ":" in str(p):
        raise ValueError("Absolute paths are not allowed")

    resolved = (root / p).resolve()
    root_resolved = root.resolve()
    if root_resolved not in resolved.parents and resolved != root_resolved:
        raise ValueError("Path escapes project root")
    return resolved


def _tool_read(root: Path, file_path: str) -> dict:
    try:
        full_path = _safe_resolve_within_root(root, file_path)
        if not full_path.exists():
            return {"status": "error", "error": f"File not found: {file_path}"}
        content = full_path.read_text(encoding="utf-8", errors="replace")
        return {"status": "success", "path": str(full_path), "content": content}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def _tool_write(root: Path, file_path: str, content: str) -> dict:
    try:
        full_path = _safe_resolve_within_root(root, file_path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content or "", encoding="utf-8")
        return {
            "status": "success",
            "path": str(full_path),
            "chars": len(content or ""),
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def _build_tools(allowed_tools: Optional[list[str]]) -> list[dict]:
    allowed = set(allowed_tools or [])

    tools: list[dict] = []

    if "Read" in allowed:
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": "Read",
                    "description": "Read a UTF-8 text file from the local project by relative path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string"},
                        },
                        "required": ["file_path"],
                    },
                },
            }
        )

    if "Write" in allowed:
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": "Write",
                    "description": "Write a UTF-8 text file to the local project by relative path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string"},
                            "content": {"type": "string"},
                        },
                        "required": ["file_path", "content"],
                    },
                },
            }
        )

    return tools


async def query(prompt: str, options: ClaudeAgentOptions) -> AsyncGenerator[Any, None]:
    client = OpenAICompatChatClient()

    root = Path(options.cwd).resolve()

    messages: list[dict] = []
    if options.system_prompt:
        messages.append({"role": "system", "content": options.system_prompt})
    messages.append({"role": "user", "content": prompt})

    tools = _build_tools(options.allowed_tools)

    total_prompt_tokens = 0
    total_completion_tokens = 0

    max_turns = max(1, int(options.max_turns or 1))

    for _ in range(max_turns):
        resp = await client.chat_completions(
            messages=messages,
            tools=tools if tools else None,
            tool_choice="auto" if tools else None,
            timeout=120.0,
        )

        usage = resp.get("usage") or {}
        total_prompt_tokens += int(usage.get("prompt_tokens") or 0)
        total_completion_tokens += int(usage.get("completion_tokens") or 0)

        choice = (resp.get("choices") or [{}])[0]
        msg = choice.get("message") or {}

        blocks: list[Any] = []
        if msg.get("content"):
            blocks.append(TextBlock(text=msg.get("content") or ""))

        tool_calls = msg.get("tool_calls") or []
        for tc in tool_calls:
            fn = (tc.get("function") or {})
            name = fn.get("name")
            raw_args = fn.get("arguments") or "{}"
            try:
                args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                args = {"_raw": raw_args}
            blocks.append(ToolUseBlock(name=name, input=args or {}))

        if blocks:
            yield AssistantMessage(content=blocks)

        # Append assistant message back to conversation (keep tool_calls so tool routing works)
        messages.append(msg)

        if not tool_calls:
            break

        # Execute tools and append tool results
        for tc in tool_calls:
            tc_id = tc.get("id")
            fn = (tc.get("function") or {})
            name = fn.get("name")
            raw_args = fn.get("arguments") or "{}"
            try:
                args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                args = {}

            if name == "Read":
                result = _tool_read(root, (args or {}).get("file_path", ""))
            elif name == "Write":
                result = _tool_write(
                    root,
                    (args or {}).get("file_path", ""),
                    (args or {}).get("content", ""),
                )
            else:
                result = {"status": "error", "error": f"Unknown tool: {name}"}

            # OpenAI tool response message
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc_id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    yield ResultMessage(
        usage={
            "input_tokens": total_prompt_tokens,
            "output_tokens": total_completion_tokens,
        }
    )


def _install_shims() -> None:
    # Stub out anthropic import used by scripts/run_ppt_generation.py (it is not used at runtime there)
    if "anthropic" not in sys.modules:
        sys.modules["anthropic"] = types.ModuleType("anthropic")

    sdk = types.ModuleType("claude_agent_sdk")
    sdk.query = query
    sdk.ClaudeAgentOptions = ClaudeAgentOptions
    sdk.AssistantMessage = AssistantMessage
    sdk.TextBlock = TextBlock
    sdk.ResultMessage = ResultMessage
    sdk.ToolUseBlock = ToolUseBlock
    sdk.ToolResultBlock = ToolResultBlock
    sdk.SystemMessage = SystemMessage

    sys.modules["claude_agent_sdk"] = sdk


# =============================================================================
# Entrypoint: run the original workflow with the new transport
# =============================================================================


def _load_workflow_module() -> Any:
    import importlib.util

    scripts_dir = Path(__file__).parent
    target = scripts_dir / "run_ppt_generation.py"

    spec = importlib.util.spec_from_file_location("run_ppt_generation_impl", target)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module spec from: {target}")

    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    parser = argparse.ArgumentParser(description="Hyper-PPT Generation Workflow (OpenAI-compatible API)")
    parser.add_argument("topic", nargs="?", default="AI 驱动的智能办公平台", help="演示主题")
    parser.add_argument("--output", "-o", type=str, help="输出目录")

    args = parser.parse_args()

    _install_shims()
    workflow = _load_workflow_module()

    result = asyncio.run(workflow.main(args.topic))
    return 0 if getattr(result, "success", False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
