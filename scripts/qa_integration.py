"""
QA Integration Module
=====================

Integrates the QA validation system with the PPT generation workflow.

This module provides:
1. Pre-generation validation hooks
2. Post-generation validation with auto-repair
3. Integration with run_ppt_generation.py
4. Reporting and metrics collection

Usage:
    from qa_integration import QAIntegratedGenerator

    generator = QAIntegratedGenerator()
    result = await generator.generate_with_qa("AI 驱动的办公平台")
    generator.print_qa_report()
"""

import asyncio
import json
import time
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any
from dataclasses import dataclass

from qa_validation import (
    TSXValidator,
    ValidationReport,
    ErrorRecoveryStrategy,
    RecoveryConfig,
    QualityMonitor,
    HookContext,
    validate_tsx_code,
    create_qa_enhanced_worker_prompt,
    get_self_check_prompt,
)


PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
LOGS_DIR = PROJECT_ROOT / "scripts" / "logs"


@dataclass
class QAGenerationResult:
    """Result of QA-enhanced generation."""
    slide_index: int
    success: bool
    validation_report: Optional[ValidationReport]
    code: Optional[str]
    attempts: int
    auto_fixes_applied: List[str]
    used_fallback: bool
    generation_time_seconds: float
    error_message: Optional[str] = None


class QAIntegratedGenerator:
    """
    PPT Generator with integrated QA validation.

    Features:
    - Pre-validation hooks
    - Post-generation validation
    - Automatic error recovery
    - Quality metrics tracking
    """

    def __init__(
        self,
        max_retries: int = 2,
        enable_auto_fix: bool = True,
        enable_fallback: bool = True,
        strict_validation: bool = True
    ):
        self.validator = TSXValidator()
        self.recovery = ErrorRecoveryStrategy(RecoveryConfig(
            max_retries=max_retries,
            use_fallback_on_max_retries=enable_fallback
        ))
        self.monitor = QualityMonitor()
        self.enable_auto_fix = enable_auto_fix
        self.strict_validation = strict_validation

    async def validate_and_fix_slide(
        self,
        code: str,
        slide_index: int,
        slide_blueprint: dict,
        attempt: int = 1
    ) -> QAGenerationResult:
        """
        Validate generated slide code and attempt fixes if needed.

        Args:
            code: Generated TSX code
            slide_index: Slide number (1-10)
            slide_blueprint: Blueprint data for this slide
            attempt: Current attempt number

        Returns:
            QAGenerationResult with validation outcome
        """
        start_time = time.time()
        auto_fixes = []
        used_fallback = False

        # Step 1: Initial validation
        report = self.validator.validate(code, slide_index, strict=self.strict_validation)

        if report.passed:
            return QAGenerationResult(
                slide_index=slide_index,
                success=True,
                validation_report=report,
                code=code,
                attempts=attempt,
                auto_fixes_applied=[],
                used_fallback=False,
                generation_time_seconds=time.time() - start_time
            )

        # Step 2: Try auto-fix
        if self.enable_auto_fix:
            fixed_code, fixes = self.validator.auto_fix(code, report)

            if fixes:
                auto_fixes = fixes
                self.recovery.record_auto_fix()

                # Re-validate fixed code
                fixed_report = self.validator.validate(fixed_code, slide_index, strict=self.strict_validation)

                if fixed_report.passed:
                    return QAGenerationResult(
                        slide_index=slide_index,
                        success=True,
                        validation_report=fixed_report,
                        code=fixed_code,
                        attempts=attempt,
                        auto_fixes_applied=auto_fixes,
                        used_fallback=False,
                        generation_time_seconds=time.time() - start_time
                    )

        # Step 3: Check if max retries exceeded
        if attempt >= self.recovery.config.max_retries:
            if self.recovery.config.use_fallback_on_max_retries:
                # Use fallback template
                fallback_code = self.recovery.get_fallback_template(slide_index, slide_blueprint)
                self.recovery.record_fallback()

                fallback_report = self.validator.validate(fallback_code, slide_index, strict=False)

                return QAGenerationResult(
                    slide_index=slide_index,
                    success=True,  # Fallback counts as success
                    validation_report=fallback_report,
                    code=fallback_code,
                    attempts=attempt,
                    auto_fixes_applied=auto_fixes,
                    used_fallback=True,
                    generation_time_seconds=time.time() - start_time
                )
            else:
                self.recovery.record_skip()
                return QAGenerationResult(
                    slide_index=slide_index,
                    success=False,
                    validation_report=report,
                    code=code,
                    attempts=attempt,
                    auto_fixes_applied=auto_fixes,
                    used_fallback=False,
                    generation_time_seconds=time.time() - start_time,
                    error_message=f"Validation failed after {attempt} attempts"
                )

        # Step 4: Signal retry needed
        return QAGenerationResult(
            slide_index=slide_index,
            success=False,
            validation_report=report,
            code=code,
            attempts=attempt,
            auto_fixes_applied=auto_fixes,
            used_fallback=False,
            generation_time_seconds=time.time() - start_time,
            error_message="Retry requested"
        )

    def get_enhanced_prompt(
        self,
        base_prompt: str,
        slide_index: int,
        previous_results: List[QAGenerationResult] = None
    ) -> str:
        """
        Enhance worker prompt with QA context.

        Args:
            base_prompt: Original worker prompt
            slide_index: Slide number
            previous_results: Previous failed attempts

        Returns:
            Enhanced prompt string
        """
        failed_reports = []
        if previous_results:
            failed_reports = [
                r.validation_report for r in previous_results
                if r.validation_report and not r.validation_report.passed
            ]

        return create_qa_enhanced_worker_prompt(base_prompt, slide_index, failed_reports)

    def start_monitoring(self) -> str:
        """Start QA monitoring for a generation run."""
        return self.monitor.start_run()

    def record_result(self, result: QAGenerationResult):
        """Record a generation result for metrics."""
        if result.validation_report:
            self.monitor.record_validation(
                result.validation_report,
                was_auto_fixed=len(result.auto_fixes_applied) > 0,
                was_retry=result.attempts > 1,
                used_fallback=result.used_fallback
            )

    def end_monitoring(self):
        """End monitoring and return metrics."""
        return self.monitor.end_run()

    def print_qa_report(self):
        """Print QA summary report."""
        self.monitor.print_summary()

        recovery_stats = self.recovery.get_stats()
        print("\nRecovery Statistics:")
        print(f"  Auto-fixes applied:  {recovery_stats['auto_fixes']}")
        print(f"  Retries performed:   {recovery_stats['retries']}")
        print(f"  Fallbacks used:      {recovery_stats['fallbacks_used']}")
        print(f"  Slides skipped:      {recovery_stats['skipped']}")

    def save_qa_report(self, output_path: str = None):
        """Save QA report to JSON file."""
        if output_path is None:
            output_path = str(LOGS_DIR / f"qa_report_{self.monitor.current_metrics.run_id if self.monitor.current_metrics else 'latest'}.json")

        self.monitor.save_report(output_path)
        return output_path


# ============================================================
# HOOK IMPLEMENTATIONS FOR CLAUDE SDK
# ============================================================

class PreToolUseHook:
    """
    Hook implementation for intercepting Write tool calls.

    This can be integrated with Claude SDK's hook system to validate
    code before it's written to disk.
    """

    def __init__(self, generator: QAIntegratedGenerator):
        self.generator = generator
        self.contexts: Dict[int, HookContext] = {}

    def get_context(self, slide_index: int) -> HookContext:
        """Get or create hook context for a slide."""
        if slide_index not in self.contexts:
            self.contexts[slide_index] = HookContext(
                slide_index=slide_index,
                validator=self.generator.validator,
                max_retries=self.generator.recovery.config.max_retries
            )
        return self.contexts[slide_index]

    async def on_tool_use(
        self,
        tool_name: str,
        tool_input: dict,
        tool_use_id: str
    ) -> Dict[str, Any]:
        """
        Called before a tool is executed.

        Args:
            tool_name: Name of the tool (e.g., "Write")
            tool_input: Tool input parameters
            tool_use_id: Unique ID for this tool use

        Returns:
            Dict with action and optional modifications
        """
        if tool_name != "Write":
            return {"action": "allow"}

        file_path = tool_input.get("file_path", "")

        # Check if it's a slide file
        import re
        slide_match = re.search(r"slide_(\d+)\.tsx$", file_path)
        if not slide_match:
            return {"action": "allow"}

        slide_index = int(slide_match.group(1))
        ctx = self.get_context(slide_index)

        # Validate using the hook
        result = await validate_tsx_code(tool_input, tool_use_id, ctx)

        # Update retry count if blocked
        if result.get("action") == "block" and result.get("retry_requested"):
            ctx.current_retry += 1
            self.generator.recovery.record_retry()

        return result


# ============================================================
# BATCH VALIDATION UTILITY
# ============================================================

async def validate_all_slides(
    routes_dir: Path = ROUTES_DIR,
    verbose: bool = True
) -> Dict[int, ValidationReport]:
    """
    Validate all existing slide files.

    Args:
        routes_dir: Directory containing slide files
        verbose: Print results

    Returns:
        Dict mapping slide_index to ValidationReport
    """
    validator = TSXValidator()
    results = {}

    for i in range(1, 11):
        slide_file = routes_dir / f"slide_{i}.tsx"

        if not slide_file.exists():
            if verbose:
                print(f"Slide {i}: FILE NOT FOUND")
            continue

        code = slide_file.read_text(encoding="utf-8")
        report = validator.validate(code, i)
        results[i] = report

        if verbose:
            status = "PASS" if report.passed else "FAIL"
            print(f"Slide {i}: {status} (Score: {report.score:.0f}/100)")

            if not report.passed:
                for r in report.critical_failures:
                    print(f"  CRITICAL: {r.message}")
                for r in report.errors[:3]:
                    print(f"  ERROR: {r.message}")

    return results


async def repair_all_slides(
    routes_dir: Path = ROUTES_DIR,
    blueprint_path: Path = None,
    dry_run: bool = True
) -> Dict[int, Tuple[bool, List[str]]]:
    """
    Attempt to auto-repair all slide files.

    Args:
        routes_dir: Directory containing slide files
        blueprint_path: Path to blueprint JSON
        dry_run: If True, don't actually write files

    Returns:
        Dict mapping slide_index to (success, list_of_fixes)
    """
    validator = TSXValidator()
    results = {}

    # Load blueprint if provided
    blueprint = {}
    if blueprint_path and blueprint_path.exists():
        blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))

    for i in range(1, 11):
        slide_file = routes_dir / f"slide_{i}.tsx"

        if not slide_file.exists():
            results[i] = (False, ["File not found"])
            continue

        code = slide_file.read_text(encoding="utf-8")
        report = validator.validate(code, i)

        if report.passed:
            results[i] = (True, ["Already valid"])
            continue

        # Try auto-fix
        fixed_code, fixes = validator.auto_fix(code, report)

        if fixes:
            fixed_report = validator.validate(fixed_code, i)

            if fixed_report.passed:
                if not dry_run:
                    slide_file.write_text(fixed_code, encoding="utf-8")
                    print(f"Slide {i}: REPAIRED - {fixes}")
                else:
                    print(f"Slide {i}: WOULD REPAIR - {fixes}")

                results[i] = (True, fixes)
            else:
                results[i] = (False, fixes + ["Fix incomplete"])
        else:
            results[i] = (False, ["No auto-fix available"])

    return results


# ============================================================
# CLI ENTRY POINT
# ============================================================

def main():
    """CLI for QA integration utilities."""
    import argparse

    parser = argparse.ArgumentParser(description="PPT QA Integration Utilities")
    parser.add_argument("command", choices=["validate", "repair", "report"],
                       help="Command to execute")
    parser.add_argument("--routes-dir", "-r", default=str(ROUTES_DIR),
                       help="Path to routes directory")
    parser.add_argument("--blueprint", "-b", help="Path to blueprint JSON")
    parser.add_argument("--dry-run", action="store_true",
                       help="Don't write changes for repair")
    parser.add_argument("--output", "-o", help="Output path for report")

    args = parser.parse_args()

    routes_dir = Path(args.routes_dir)

    if args.command == "validate":
        print("\n=== Validating All Slides ===\n")
        results = asyncio.run(validate_all_slides(routes_dir))

        passed = sum(1 for r in results.values() if r.passed)
        total = len(results)
        print(f"\n=== Summary: {passed}/{total} slides passed ===")

    elif args.command == "repair":
        print("\n=== Attempting Slide Repairs ===\n")
        blueprint_path = Path(args.blueprint) if args.blueprint else None
        results = asyncio.run(repair_all_slides(routes_dir, blueprint_path, args.dry_run))

        repaired = sum(1 for success, _ in results.values() if success)
        total = len(results)
        print(f"\n=== Summary: {repaired}/{total} slides repaired ===")

    elif args.command == "report":
        print("\n=== Generating QA Report ===\n")
        generator = QAIntegratedGenerator()
        generator.start_monitoring()

        # Validate all slides
        results = asyncio.run(validate_all_slides(routes_dir, verbose=False))
        for slide_idx, report in results.items():
            result = QAGenerationResult(
                slide_index=slide_idx,
                success=report.passed,
                validation_report=report,
                code=None,
                attempts=1,
                auto_fixes_applied=[],
                used_fallback=False,
                generation_time_seconds=0
            )
            generator.record_result(result)

        generator.end_monitoring()
        generator.print_qa_report()

        if args.output:
            generator.save_qa_report(args.output)
            print(f"\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()
