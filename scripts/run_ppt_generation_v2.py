#!/usr/bin/env python3
"""
Hyper-PPT Generation v2 - Unified Template Approach
====================================================
Key improvements over v1:
- ONE unified template file per style (no conflicts)
- Template-aware Architect
- Simplified Worker prompt
- No conflicting instructions

Usage:
    python run_ppt_generation_v2.py "Your Topic"
    python run_ppt_generation_v2.py "Your Topic" --template luminex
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
TEMPLATES_DIR = PROJECT_ROOT / "prompts" / "templates"

# Available templates
TEMPLATES = {
    "luminex": {
        "architect": TEMPLATES_DIR / "luminex_architect.md",
        "worker": TEMPLATES_DIR / "luminex_unified.md",
        "accent": "red-600",
    },
}


def print_progress(prefix: str, message: str, color: str = ""):
    colors = {"green": "\033[92m", "yellow": "\033[93m", "blue": "\033[94m", "red": "\033[91m", "cyan": "\033[96m", "reset": "\033[0m"}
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


async def run_architect(topic: str, template_name: str) -> tuple[dict | None, TokenUsage, float]:
    """Phase 1: Generate blueprint using template-specific Architect."""
    token_usage = TokenUsage()

    print("\n" + "=" * 60)
    print(f"PHASE 1: Architect ({template_name} style)")
    print("=" * 60)

    start_time = time.time()

    template = TEMPLATES.get(template_name)
    if not template:
        print_progress("   [ERROR]", f"Template '{template_name}' not found", "red")
        return None, token_usage, 0

    # Load template-specific Architect prompt
    architect_prompt = ""
    if template["architect"].exists():
        architect_prompt = template["architect"].read_text(encoding="utf-8")

    user_prompt = f"""Topic: "{topic}"

{architect_prompt}

Generate the blueprint JSON and save to blueprint_output.json using Write tool.
"""

    print_progress("   [ARCH]", "Generating blueprint...", "blue")

    try:
        options = ClaudeAgentOptions(
            model="sonnet",
            system_prompt=f"You are a PPT blueprint architect for {template_name} business style. Generate structured JSON blueprints.",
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
        print(f"\n   Architect done ({elapsed:.1f}s)")

        # Fallback: read from file if not captured
        if not blueprint_json:
            blueprint_file = PROJECT_ROOT / "blueprint_output.json"
            if blueprint_file.exists():
                blueprint_json = blueprint_file.read_text(encoding="utf-8")

        # Parse JSON (handle code blocks)
        clean = blueprint_json.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            clean = "\n".join(lines[1:-1] if lines[-1].strip().startswith("```") else lines[1:])
        if clean.startswith("json"):
            clean = clean[4:].strip()

        blueprint = json.loads(clean)

        # Save normalized
        output_path = PROJECT_ROOT / "blueprint_output.json"
        output_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")

        slide_count = len(blueprint.get('slides', []))
        print_progress("   [OK]", f"Generated {slide_count} slide blueprints", "green")

        return blueprint, token_usage, elapsed

    except Exception as e:
        elapsed = time.time() - start_time
        print_progress("   [ERROR]", str(e), "red")
        return None, token_usage, elapsed


async def run_worker(blueprint: dict, template_name: str) -> tuple[list[int], list[str], float, TokenUsage]:
    """Phase 2: Generate all slides using unified template."""
    token_usage = TokenUsage()

    print("\n" + "=" * 60)
    print(f"PHASE 2: Worker ({template_name} style)")
    print("=" * 60)

    template = TEMPLATES.get(template_name)
    if not template:
        return [], [f"Template '{template_name}' not found"], 0, token_usage

    # Load unified template
    worker_template = ""
    if template["worker"].exists():
        worker_template = template["worker"].read_text(encoding="utf-8")
        print_progress("   [TEMPLATE]", f"Loaded {template_name} unified template", "cyan")

    # Create temp directory
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(exist_ok=True)

    # Build blueprint JSON
    slides_json = json.dumps(blueprint.get("slides", []), ensure_ascii=False, indent=2)

    # Build the mega prompt - ONLY template + blueprint data
    mega_prompt = f"""{worker_template}

---

## Blueprint Data (fill content from this)

```json
{slides_json}
```

---

## Action Required

Read the template above, then generate all 10 slide files using Write tool.
For each slide, use the corresponding type template and fill in content from blueprint data.

Start now! Generate slide_1.tsx first.
"""

    # Save to temp file
    prompt_file = tmp_dir / "worker_prompt_v2.md"
    prompt_file.write_text(mega_prompt, encoding="utf-8")

    start_time = time.time()

    try:
        print_progress("   [WORKER]", "Generating slides...", "yellow")

        options = ClaudeAgentOptions(
            model="sonnet",
            system_prompt=f"You are a React PPT developer using {template_name} style. Generate clean, professional slide code following the template EXACTLY.",
            allowed_tools=["Read", "Write"],
            permission_mode="acceptEdits",
            cwd=str(PROJECT_ROOT),
            max_turns=25
        )

        short_prompt = "Read .tmp/worker_prompt_v2.md for complete instructions, then generate all 10 slide files."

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
        print(f"\n   Worker done ({elapsed:.1f}s)")

        # Verify files
        successful = []
        errors = []

        # Forbidden patterns (universal)
        forbidden_patterns = [
            "GradientOrb",
            "FloatingShape",
            "DeconLine",
            "GeometricBackground",
            "Model3DShowcase",
            "Floating3DShapes",
            "repeat: Infinity",
            "text-accent-blue",
            "text-accent-gold",
        ]

        for i in range(1, 11):
            slide_file = ROUTES_DIR / f"slide_{i}.tsx"
            if slide_file.exists():
                content = slide_file.read_text(encoding="utf-8")
                if len(content) > 50 and "createFileRoute" in content:
                    has_forbidden = False
                    for pattern in forbidden_patterns:
                        if pattern in content:
                            errors.append(f"Slide {i}: contains forbidden '{pattern}'")
                            has_forbidden = True
                            break
                    if not has_forbidden:
                        successful.append(i)
                else:
                    errors.append(f"Slide {i}: incomplete content")
            else:
                errors.append(f"Slide {i}: file not generated")

        print_progress("   [RESULT]", f"{len(successful)}/10 slides passed validation", "cyan")
        print(f"   Tokens: {token_usage.input_tokens:,} in + {token_usage.output_tokens:,} out = {token_usage.total:,}")

        if errors:
            print("   Warnings:")
            for err in errors[:5]:
                print(f"     - {err}")

        return successful, errors, elapsed, token_usage

    except Exception as e:
        elapsed = time.time() - start_time
        print_progress("   [ERROR]", str(e), "red")
        return [], [str(e)], elapsed, token_usage


def launch_preview():
    """Launch dev server and browser."""
    print("\n" + "=" * 60)
    print("Launching preview...")
    print("=" * 60)
    try:
        subprocess.Popen(["npm", "run", "dev"], cwd=str(PROJECT_ROOT), shell=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        webbrowser.open("http://localhost:5173")
        print_progress("   [OK]", "Browser opened", "green")
    except Exception as e:
        print_progress("   [ERROR]", f"Preview failed: {e}", "red")


async def main(topic: str, template_name: str = "luminex") -> GenerationResult:
    """Main workflow."""
    print("\n" + "=" * 60)
    print("Hyper-PPT Generation v2 - Unified Template")
    print(f"Topic: {topic}")
    print(f"Template: {template_name}")
    print("=" * 60)

    if template_name not in TEMPLATES:
        print_progress("[ERROR]", f"Unknown template: {template_name}", "red")
        print(f"Available: {list(TEMPLATES.keys())}")
        return GenerationResult(False, None, [], 0, 0, 0, [f"Unknown template: {template_name}"])

    total_start = time.time()
    errors = []

    # Phase 1: Architect
    blueprint, arch_tokens, architect_time = await run_architect(topic, template_name)
    total_tokens = arch_tokens

    if not blueprint:
        return GenerationResult(False, None, [], time.time() - total_start, architect_time, 0, ["Architect failed"], total_tokens)

    # Phase 2: Worker
    successful, worker_errors, worker_time, worker_tokens = await run_worker(blueprint, template_name)
    errors.extend(worker_errors)
    total_tokens = total_tokens + worker_tokens

    total_time = time.time() - total_start

    # Final report
    print("\n" + "=" * 60)
    print("COMPLETE")
    print("=" * 60)
    print(f"   Total time: {total_time:.1f}s")
    print(f"   Architect: {architect_time:.1f}s")
    print(f"   Worker: {worker_time:.1f}s")
    print(f"   Success: {len(successful)}/10 slides")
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

    parser = argparse.ArgumentParser(description="Hyper-PPT Generation v2 - Unified Template")
    parser.add_argument("topic", nargs="?", default="AI 智能办公解决方案", help="Presentation topic")
    parser.add_argument("--template", "-t", choices=list(TEMPLATES.keys()), default="luminex",
                        help="Style template")
    parser.add_argument("--no-preview", action="store_true", help="Don't auto-launch preview")
    args = parser.parse_args()

    print(f"\nAvailable templates: {list(TEMPLATES.keys())}")

    result = asyncio.run(main(args.topic, args.template))

    if result.success and not args.no_preview:
        launch_preview()

    sys.exit(0 if result.success else 1)
