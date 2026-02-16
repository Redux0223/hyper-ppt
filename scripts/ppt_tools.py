"""
PPT Generation Tools for Gemini ADK
====================================
领域专用工具，替代 Claude SDK 的通用 Write/Read 工具。

设计原则:
- 最小暴露面: 不暴露任意 file_path，只允许写入特定位置
- 结构化返回: 返回 JSON-serializable dict
- ToolContext 驱动: 使用 tool_context 管理状态
"""

import json
from pathlib import Path
from typing import Any, Dict


def write_blueprint_json(
    blueprint_json: str,
    project_root: str,
) -> Dict[str, Any]:
    """
    Write the deck blueprint JSON to a fixed project location.
    
    Args:
        blueprint_json: The JSON string containing the blueprint
        project_root: The project root directory path
    
    Returns:
        Dict with status, path, and character count
    """
    root = Path(project_root).resolve()
    out_path = root / "blueprint_output.json"
    
    # Parse and re-format JSON for consistency
    try:
        parsed = json.loads(blueprint_json)
        formatted = json.dumps(parsed, ensure_ascii=False, indent=2)
        out_path.write_text(formatted, encoding="utf-8")
    except json.JSONDecodeError:
        # If parsing fails, write as-is
        out_path.write_text(blueprint_json, encoding="utf-8")
    
    return {
        "status": "success",
        "path": str(out_path),
        "chars": len(blueprint_json)
    }


def write_slide_tsx(
    slide_index: int,
    tsx_code: str,
    project_root: str,
) -> Dict[str, Any]:
    """
    Write a slide TSX file to src/routes/slide_{n}.tsx.

    Args:
        slide_index: The slide number (1-10)
        tsx_code: The TSX code content
        project_root: The project root directory path

    Returns:
        Dict with status, slide_index, path, and character count
    """
    root = Path(project_root).resolve()
    out_path = root / "src" / "routes" / f"slide_{slide_index}.tsx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(tsx_code, encoding="utf-8")

    return {
        "status": "success",
        "slide_index": slide_index,
        "path": str(out_path),
        "chars": len(tsx_code)
    }


def write_slide_data_ts(
    slide_index: int,
    data_ts_code: str,
    project_root: str,
) -> Dict[str, Any]:
    """
    Write a slide data TypeScript file to src/data/slide_{n}.data.ts.

    This is part of the new hybrid architecture where:
    - Data files (.data.ts) contain user-editable constants
    - Layout files (.tsx) contain AI-generated creative layouts

    Args:
        slide_index: The slide number (1-10)
        data_ts_code: The TypeScript code content for data constants
        project_root: The project root directory path

    Returns:
        Dict with status, slide_index, path, and character count
    """
    root = Path(project_root).resolve()
    out_path = root / "src" / "data" / f"slide_{slide_index}.data.ts"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(data_ts_code, encoding="utf-8")

    return {
        "status": "success",
        "slide_index": slide_index,
        "path": str(out_path),
        "chars": len(data_ts_code),
        "file_type": "data"
    }


def write_slide_pair(
    slide_index: int,
    data_ts_code: str,
    tsx_code: str,
    project_root: str,
) -> Dict[str, Any]:
    """
    Write both data and layout files for a slide (atomic operation).

    This ensures both files are written together in the new hybrid architecture.

    Args:
        slide_index: The slide number (1-10)
        data_ts_code: The TypeScript code for data constants (.data.ts)
        tsx_code: The TSX layout code (.tsx)
        project_root: The project root directory path

    Returns:
        Dict with status, both paths, and character counts
    """
    root = Path(project_root).resolve()

    # Write data file
    data_path = root / "src" / "data" / f"slide_{slide_index}.data.ts"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(data_ts_code, encoding="utf-8")

    # Write layout file
    tsx_path = root / "src" / "routes" / f"slide_{slide_index}.tsx"
    tsx_path.parent.mkdir(parents=True, exist_ok=True)
    tsx_path.write_text(tsx_code, encoding="utf-8")

    return {
        "status": "success",
        "slide_index": slide_index,
        "data_path": str(data_path),
        "tsx_path": str(tsx_path),
        "data_chars": len(data_ts_code),
        "tsx_chars": len(tsx_code)
    }


def read_prompt_file(
    file_path: str,
    project_root: str,
) -> Dict[str, Any]:
    """
    Read a prompt file from the project directory.
    
    Args:
        file_path: Relative path to the file within project_root
        project_root: The project root directory path
    
    Returns:
        Dict with status and content
    """
    root = Path(project_root).resolve()
    full_path = root / file_path
    
    if not full_path.exists():
        return {
            "status": "error",
            "error": f"File not found: {file_path}"
        }
    
    try:
        content = full_path.read_text(encoding="utf-8")
        return {
            "status": "success",
            "path": str(full_path),
            "content": content,
            "chars": len(content)
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


# Tool descriptions for Gemini ADK
TOOL_DESCRIPTIONS = {
    "write_blueprint_json": """Write the complete PPT blueprint JSON to blueprint_output.json.
Call this tool once you have generated the full 10-slide blueprint structure.
The blueprint_json parameter should be a valid JSON string.""",

    "write_slide_tsx": """Write a React TSX slide component to src/routes/slide_{n}.tsx.
The slide_index should be 1-10.
The tsx_code should be complete, runnable TSX code starting with import statements.""",

    "read_prompt_file": """Read a prompt or instruction file from the project directory.
Use this to read detailed instructions stored in .tmp/ or prompts/ directories."""
}
