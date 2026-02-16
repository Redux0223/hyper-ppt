"""
PPT Generation Quality Assurance System
========================================

Complete QA framework for validating generated TSX code.

Features:
1. Code Validation Rules - Syntactic and structural validation
2. PreToolUse Hooks - Intercept and validate before file write
3. Self-Check Prompts - Fast automated verification
4. Error Recovery Strategy - Automatic fix and retry mechanism
5. Quality Metrics - Success rate tracking and monitoring

Author: Test Automation Engineer
Version: 1.0.0
"""

import re
import json
import time
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, NamedTuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


# ============================================================
# 1. VALIDATION RULES
# ============================================================

class ValidationLevel(Enum):
    """Validation severity levels."""
    CRITICAL = "critical"  # Must pass, otherwise reject
    ERROR = "error"        # Should pass, auto-fix attempted
    WARNING = "warning"    # May pass, logged for review


@dataclass
class ValidationRule:
    """Single validation rule definition."""
    id: str
    name: str
    level: ValidationLevel
    description: str
    pattern: Optional[str] = None  # Regex pattern to check
    must_exist: bool = True        # True = must match, False = must NOT match
    fix_suggestion: Optional[str] = None
    auto_fix: Optional[str] = None  # Regex replacement for auto-fix


class ValidationResult(NamedTuple):
    """Result of a single validation check."""
    rule_id: str
    passed: bool
    level: ValidationLevel
    message: str
    line_number: Optional[int] = None
    fix_suggestion: Optional[str] = None


@dataclass
class ValidationReport:
    """Complete validation report for a slide."""
    slide_index: int
    timestamp: str
    passed: bool
    critical_failures: List[ValidationResult] = field(default_factory=list)
    errors: List[ValidationResult] = field(default_factory=list)
    warnings: List[ValidationResult] = field(default_factory=list)
    auto_fixed: List[str] = field(default_factory=list)
    score: float = 0.0  # 0-100
    validation_time_ms: float = 0.0


# ============================================================
# TSX VALIDATION RULES DEFINITION
# ============================================================

TSX_VALIDATION_RULES = [
    # === CRITICAL: Structure ===
    ValidationRule(
        id="C001",
        name="TanStack Router Import",
        level=ValidationLevel.CRITICAL,
        description="Must import createFileRoute from @tanstack/react-router",
        pattern=r"import\s*\{\s*createFileRoute\s*\}\s*from\s*['\"]@tanstack/react-router['\"]",
        must_exist=True,
        fix_suggestion="Add: import { createFileRoute } from '@tanstack/react-router'",
        auto_fix=None
    ),
    ValidationRule(
        id="C002",
        name="Route Export",
        level=ValidationLevel.CRITICAL,
        description="Must export Route with createFileRoute",
        pattern=r"export\s+const\s+Route\s*=\s*createFileRoute\s*\(\s*['\"]\/slide_\d+['\"]\s*\)",
        must_exist=True,
        fix_suggestion="Add: export const Route = createFileRoute('/slide_X')({ component: SlideX })",
    ),
    ValidationRule(
        id="C003",
        name="SlideWrapper Import",
        level=ValidationLevel.CRITICAL,
        description="Must import SlideWrapper from @/components",
        pattern=r"import\s*\{[^}]*SlideWrapper[^}]*\}\s*from\s*['\"]@\/components['\"]",
        must_exist=True,
        fix_suggestion="Add SlideWrapper to imports from '@/components'",
    ),
    ValidationRule(
        id="C004",
        name="SlideWrapper Usage",
        level=ValidationLevel.CRITICAL,
        description="Component must be wrapped in SlideWrapper",
        pattern=r"<SlideWrapper[^>]*>",
        must_exist=True,
        fix_suggestion="Wrap content in <SlideWrapper className='h-full w-full bg-[#0f172a]'>",
    ),
    ValidationRule(
        id="C005",
        name="Route Path Match",
        level=ValidationLevel.CRITICAL,
        description="Route path must match slide index in filename",
        # This rule needs dynamic validation, pattern set during check
        pattern=None,  # Set dynamically
        must_exist=True,
    ),

    # === ERROR: Layout Requirements ===
    ValidationRule(
        id="E001",
        name="Large Margins",
        level=ValidationLevel.ERROR,
        description="Must use large margins px-16 lg:px-20 py-16",
        pattern=r"px-16\s+lg:px-20|lg:px-20\s+px-16|px-16.*py-16",
        must_exist=True,
        fix_suggestion="Add className='px-16 lg:px-20 py-16' to main container",
        auto_fix=None
    ),
    ValidationRule(
        id="E002",
        name="Full Height/Width",
        level=ValidationLevel.ERROR,
        description="SlideWrapper must have h-full w-full",
        pattern=r"<SlideWrapper[^>]*className=['\"][^'\"]*h-full[^'\"]*w-full[^'\"]*['\"]|<SlideWrapper[^>]*className=['\"][^'\"]*w-full[^'\"]*h-full[^'\"]*['\"]",
        must_exist=True,
        fix_suggestion="Add h-full w-full to SlideWrapper className",
    ),
    ValidationRule(
        id="E003",
        name="Background Color",
        level=ValidationLevel.ERROR,
        description="SlideWrapper must have a background color",
        pattern=r"<SlideWrapper[^>]*className=['\"][^'\"]*bg-\[?#?[a-zA-Z0-9]+\]?[^'\"]*['\"]|<SlideWrapper[^>]*className=['\"][^'\"]*bg-slate-\d+[^'\"]*['\"]",
        must_exist=True,
        fix_suggestion="Add background color like bg-[#0f172a] or bg-slate-900",
    ),

    # === ERROR: Import Quality ===
    ValidationRule(
        id="E010",
        name="No Direct File Imports",
        level=ValidationLevel.ERROR,
        description="Must not import from individual component files",
        pattern=r"from\s*['\"]@\/components\/[A-Za-z]+['\"]",
        must_exist=False,  # Must NOT match
        fix_suggestion="Use barrel import: import { ... } from '@/components'",
    ),
    ValidationRule(
        id="E011",
        name="Import at Top",
        level=ValidationLevel.ERROR,
        description="First line must be import statement",
        pattern=r"^\s*import\s+",
        must_exist=True,
        fix_suggestion="Ensure file starts with import statements",
    ),

    # === WARNING: Animation Rules ===
    ValidationRule(
        id="W001",
        name="No Infinite Loops",
        level=ValidationLevel.WARNING,
        description="Must not use infinite/repeat animations",
        pattern=r"repeat:\s*Infinity|repeat:\s*-1|repeatType:\s*['\"]loop['\"]",
        must_exist=False,
        fix_suggestion="Remove repeat: Infinity or similar looping animations",
    ),
    ValidationRule(
        id="W002",
        name="No Text Background Containers",
        level=ValidationLevel.WARNING,
        description="Should not wrap text in background containers",
        pattern=r"<div[^>]*className=['\"][^'\"]*bg-(?:white|gray|slate)[^'\"]*[\/]?\d*[^'\"]*['\"][^>]*>\s*(?:<[^>]*>)*\s*[^<\s]+",
        must_exist=False,
        fix_suggestion="Remove background containers from text elements",
    ),

    # === WARNING: Typography ===
    ValidationRule(
        id="W010",
        name="Title Size",
        level=ValidationLevel.WARNING,
        description="Title should use large text size (text-4xl or larger)",
        pattern=r"<h1[^>]*className=['\"][^'\"]*text-(?:4xl|5xl|6xl|7xl|8xl|9xl)[^'\"]*['\"]|<h1[^>]*>[^<]*</h1>",
        must_exist=True,
        fix_suggestion="Use text-5xl or larger for main titles",
    ),

    # === WARNING: Code Quality ===
    ValidationRule(
        id="W020",
        name="No Default Export",
        level=ValidationLevel.WARNING,
        description="Should use Route export instead of default export",
        pattern=r"export\s+default\s+function",
        must_exist=False,
        fix_suggestion="Remove 'default' keyword, use Route export instead",
    ),
    ValidationRule(
        id="W021",
        name="Framer Motion Import",
        level=ValidationLevel.WARNING,
        description="If using motion, must import from framer-motion",
        # This needs conditional check
        pattern=r"(?=.*<motion\.)(?=.*import.*from\s*['\"]framer-motion['\"])|(?!.*<motion\.)",
        must_exist=True,
        fix_suggestion="Add: import { motion } from 'framer-motion'",
    ),
]


# ============================================================
# 2. TSX VALIDATOR CLASS
# ============================================================

class TSXValidator:
    """
    Validates generated TSX code against defined rules.

    Usage:
        validator = TSXValidator()
        report = validator.validate(code, slide_index=1)
        if not report.passed:
            print(report.critical_failures)
    """

    def __init__(self, rules: List[ValidationRule] = None):
        self.rules = rules or TSX_VALIDATION_RULES
        self.logger = logging.getLogger("TSXValidator")

    def validate(
        self,
        code: str,
        slide_index: int,
        strict: bool = True
    ) -> ValidationReport:
        """
        Validate TSX code against all rules.

        Args:
            code: The TSX code to validate
            slide_index: The slide number (1-10)
            strict: If True, ERROR level failures also cause rejection

        Returns:
            ValidationReport with all findings
        """
        start_time = time.time()
        report = ValidationReport(
            slide_index=slide_index,
            timestamp=datetime.now().isoformat(),
            passed=True
        )

        # Run all validation rules
        for rule in self.rules:
            result = self._check_rule(rule, code, slide_index)

            if not result.passed:
                if result.level == ValidationLevel.CRITICAL:
                    report.critical_failures.append(result)
                    report.passed = False
                elif result.level == ValidationLevel.ERROR:
                    report.errors.append(result)
                    if strict:
                        report.passed = False
                else:
                    report.warnings.append(result)

        # Calculate score
        total_rules = len(self.rules)
        failed_critical = len(report.critical_failures)
        failed_error = len(report.errors)
        failed_warning = len(report.warnings)

        # Weighted scoring: critical=3, error=2, warning=1
        deductions = (failed_critical * 30) + (failed_error * 15) + (failed_warning * 5)
        report.score = max(0, 100 - deductions)

        report.validation_time_ms = (time.time() - start_time) * 1000

        return report

    def _check_rule(
        self,
        rule: ValidationRule,
        code: str,
        slide_index: int
    ) -> ValidationResult:
        """Check a single rule against the code."""

        # Handle special dynamic rules
        if rule.id == "C005":
            # Route path must match slide index
            pattern = rf"createFileRoute\s*\(\s*['\"]\/slide_{slide_index}['\"]\s*\)"
            matches = re.search(pattern, code)
            passed = matches is not None
            return ValidationResult(
                rule_id=rule.id,
                passed=passed,
                level=rule.level,
                message=f"Route path {'matches' if passed else 'does NOT match'} slide index {slide_index}",
                fix_suggestion=f"Change route path to '/slide_{slide_index}'" if not passed else None
            )

        # Handle W021 (conditional framer-motion import)
        if rule.id == "W021":
            uses_motion = re.search(r"<motion\.", code) is not None
            has_import = re.search(r"import.*from\s*['\"]framer-motion['\"]", code) is not None
            passed = not uses_motion or has_import
            return ValidationResult(
                rule_id=rule.id,
                passed=passed,
                level=rule.level,
                message="Framer motion import is correct" if passed else "Uses motion but missing framer-motion import",
                fix_suggestion=rule.fix_suggestion if not passed else None
            )

        # Standard pattern matching
        if rule.pattern is None:
            return ValidationResult(
                rule_id=rule.id,
                passed=True,
                level=rule.level,
                message="No pattern defined, skipped"
            )

        try:
            matches = re.search(rule.pattern, code, re.MULTILINE)
            if rule.must_exist:
                passed = matches is not None
            else:
                passed = matches is None

            # Find line number for failures
            line_number = None
            if not passed and matches:
                line_number = code[:matches.start()].count('\n') + 1

            return ValidationResult(
                rule_id=rule.id,
                passed=passed,
                level=rule.level,
                message=f"{rule.name}: {'PASS' if passed else 'FAIL'} - {rule.description}",
                line_number=line_number,
                fix_suggestion=rule.fix_suggestion if not passed else None
            )
        except re.error as e:
            return ValidationResult(
                rule_id=rule.id,
                passed=True,
                level=rule.level,
                message=f"Regex error in rule {rule.id}: {e}"
            )

    def auto_fix(self, code: str, report: ValidationReport) -> Tuple[str, List[str]]:
        """
        Attempt to automatically fix common issues.

        Returns:
            Tuple of (fixed_code, list_of_fixes_applied)
        """
        fixed_code = code
        fixes_applied = []

        # Fix 1: Add TanStack Router import if missing
        if any(r.rule_id == "C001" for r in report.critical_failures):
            if not re.search(r"import.*createFileRoute.*from.*@tanstack/react-router", code):
                fixed_code = f"import {{ createFileRoute }} from '@tanstack/react-router'\n{fixed_code}"
                fixes_applied.append("Added TanStack Router import")

        # Fix 2: Ensure SlideWrapper import exists
        if any(r.rule_id == "C003" for r in report.critical_failures):
            # Check if there's already an @/components import
            comp_import = re.search(r"import\s*\{([^}]+)\}\s*from\s*['\"]@\/components['\"]", fixed_code)
            if comp_import:
                imports = comp_import.group(1)
                if "SlideWrapper" not in imports:
                    new_imports = f"SlideWrapper, {imports.strip()}"
                    fixed_code = re.sub(
                        r"(import\s*\{)([^}]+)(\}\s*from\s*['\"]@\/components['\"])",
                        f"\\g<1>{new_imports}\\g<3>",
                        fixed_code
                    )
                    fixes_applied.append("Added SlideWrapper to component imports")
            else:
                # Add new import line after TanStack import
                fixed_code = re.sub(
                    r"(import\s*\{\s*createFileRoute\s*\}\s*from\s*['\"]@tanstack/react-router['\"])",
                    "\\g<1>\nimport { SlideWrapper } from '@/components'",
                    fixed_code
                )
                fixes_applied.append("Added @/components import with SlideWrapper")

        # Fix 3: Remove default export keyword
        if any(r.rule_id == "W020" for r in report.warnings):
            fixed_code = re.sub(
                r"export\s+default\s+function\s+(\w+)",
                r"function \1",
                fixed_code
            )
            fixes_applied.append("Removed default export keyword")

        # Fix 4: Add Route export if missing
        if any(r.rule_id == "C002" for r in report.critical_failures):
            slide_index = report.slide_index
            if not re.search(r"export\s+const\s+Route\s*=\s*createFileRoute", fixed_code):
                # Find function name
                func_match = re.search(r"function\s+(Slide\d+|Slide_\d+)", fixed_code)
                func_name = func_match.group(1) if func_match else f"Slide{slide_index}"

                # Add Route export at the end
                route_export = f"\n\nexport const Route = createFileRoute('/slide_{slide_index}')({{\n  component: {func_name},\n}})\n"
                fixed_code = fixed_code.rstrip() + route_export
                fixes_applied.append(f"Added Route export for slide_{slide_index}")

        return fixed_code, fixes_applied


# ============================================================
# 3. PRETOOLUSE HOOK
# ============================================================

class HookContext:
    """Context passed to hooks."""
    def __init__(
        self,
        slide_index: int,
        validator: TSXValidator,
        max_retries: int = 2,
        current_retry: int = 0
    ):
        self.slide_index = slide_index
        self.validator = validator
        self.max_retries = max_retries
        self.current_retry = current_retry
        self.validation_history: List[ValidationReport] = []


async def validate_tsx_code(
    input_data: dict,
    tool_use_id: str,
    ctx: HookContext
) -> dict:
    """
    PreToolUse hook to validate TSX code before writing.

    This hook intercepts Write tool calls and validates the code.
    If validation fails, it either auto-fixes or requests retry.

    Args:
        input_data: The tool input (contains file_path and content)
        tool_use_id: Unique identifier for this tool use
        ctx: Hook context with validator and retry info

    Returns:
        dict with:
            - action: "allow" | "block" | "modify"
            - content: Modified content (if action is "modify")
            - feedback: Message to send back to agent (if action is "block")
            - validation_report: The validation results
    """
    file_path = input_data.get("file_path", "")
    content = input_data.get("content", "")

    # Only validate slide TSX files
    slide_match = re.search(r"slide_(\d+)\.tsx$", file_path)
    if not slide_match:
        return {"action": "allow"}

    slide_index = int(slide_match.group(1))

    # Run validation
    report = ctx.validator.validate(content, slide_index, strict=True)
    ctx.validation_history.append(report)

    # If passed, allow write
    if report.passed:
        return {
            "action": "allow",
            "validation_report": _report_to_dict(report)
        }

    # Try auto-fix
    if report.errors or report.critical_failures:
        fixed_code, fixes = ctx.validator.auto_fix(content, report)

        if fixes:
            # Re-validate fixed code
            fixed_report = ctx.validator.validate(fixed_code, slide_index, strict=True)

            if fixed_report.passed:
                return {
                    "action": "modify",
                    "content": fixed_code,
                    "validation_report": _report_to_dict(fixed_report),
                    "auto_fixes_applied": fixes
                }

    # Auto-fix failed, check retry count
    if ctx.current_retry < ctx.max_retries:
        feedback = _generate_fix_feedback(report)
        return {
            "action": "block",
            "feedback": feedback,
            "validation_report": _report_to_dict(report),
            "retry_requested": True,
            "retry_number": ctx.current_retry + 1
        }

    # Max retries exceeded, use degraded strategy
    return {
        "action": "block",
        "feedback": "Maximum retries exceeded. Applying fallback template.",
        "validation_report": _report_to_dict(report),
        "use_fallback": True
    }


def _report_to_dict(report: ValidationReport) -> dict:
    """Convert ValidationReport to JSON-serializable dict."""
    return {
        "slide_index": report.slide_index,
        "timestamp": report.timestamp,
        "passed": report.passed,
        "score": report.score,
        "validation_time_ms": report.validation_time_ms,
        "critical_failures": [
            {"rule_id": r.rule_id, "message": r.message, "fix": r.fix_suggestion}
            for r in report.critical_failures
        ],
        "errors": [
            {"rule_id": r.rule_id, "message": r.message, "fix": r.fix_suggestion}
            for r in report.errors
        ],
        "warnings": [
            {"rule_id": r.rule_id, "message": r.message}
            for r in report.warnings
        ],
        "auto_fixed": report.auto_fixed
    }


def _generate_fix_feedback(report: ValidationReport) -> str:
    """Generate feedback message for agent to fix issues."""
    lines = [
        "## Validation Failed - Please Fix\n",
        f"Score: {report.score}/100\n"
    ]

    if report.critical_failures:
        lines.append("\n### CRITICAL Issues (Must Fix):\n")
        for r in report.critical_failures:
            lines.append(f"- [{r.rule_id}] {r.message}")
            if r.fix_suggestion:
                lines.append(f"  Fix: {r.fix_suggestion}")

    if report.errors:
        lines.append("\n### Errors:\n")
        for r in report.errors:
            lines.append(f"- [{r.rule_id}] {r.message}")
            if r.fix_suggestion:
                lines.append(f"  Fix: {r.fix_suggestion}")

    lines.append("\n\nPlease regenerate the code with these fixes applied.")
    return "\n".join(lines)


# ============================================================
# 4. SELF-CHECK PROMPT
# ============================================================

SELF_CHECK_PROMPT = """## Quick Self-Check (< 15 seconds)

Before outputting the TSX code, verify ALL of the following:

### CRITICAL CHECKS (All must be TRUE):
1. [ ] First import is: `import { createFileRoute } from '@tanstack/react-router'`
2. [ ] Last export is: `export const Route = createFileRoute('/slide_{index}')({ component: Slide{index} })`
3. [ ] SlideWrapper is imported from '@/components' (barrel import)
4. [ ] Root element is <SlideWrapper className="h-full w-full bg-...">

### STRUCTURE CHECKS:
5. [ ] Main container has `px-16 lg:px-20 py-16` margins
6. [ ] Only ONE visual anchor (chart OR image OR big_number OR 3d)
7. [ ] Title is the largest text element (text-4xl+)

### FORBIDDEN ITEMS (All must be FALSE):
8. [ ] NO `export default function`
9. [ ] NO `repeat: Infinity` or looping animations
10. [ ] NO `import { X } from '@/components/X'` (direct file imports)
11. [ ] NO `<div className="bg-white/80">text</div>` (text backgrounds)

### OUTPUT FORMAT:
```tsx
// Line 1: MUST be import statement
import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import { SlideWrapper, ... } from '@/components'

// Data imports if needed
import { slide{index}Data } from '@/data/slide_{index}.data'

function Slide{index}() {
  return (
    <SlideWrapper className="h-full w-full bg-[#0f172a]">
      <div className="px-16 lg:px-20 py-16">
        {/* content */}
      </div>
    </SlideWrapper>
  )
}

// LAST: Route export
export const Route = createFileRoute('/slide_{index}')({
  component: Slide{index},
})
```

If any check fails, FIX IT before output. Do not explain - just output valid code.
"""


def get_self_check_prompt(slide_index: int) -> str:
    """Get self-check prompt with slide index filled in."""
    return SELF_CHECK_PROMPT.replace("{index}", str(slide_index))


# ============================================================
# 5. ERROR RECOVERY STRATEGY
# ============================================================

@dataclass
class RecoveryConfig:
    """Configuration for error recovery."""
    max_retries: int = 2
    retry_delay_seconds: float = 1.0
    use_fallback_on_max_retries: bool = True
    fallback_template_path: Optional[Path] = None


class ErrorRecoveryStrategy:
    """
    Handles error recovery for failed slide generation.

    Recovery Flow:
    1. Validation fails -> Try auto-fix
    2. Auto-fix fails -> Request agent retry with feedback
    3. Max retries exceeded -> Use fallback template
    4. All else fails -> Log and skip slide
    """

    def __init__(self, config: RecoveryConfig = None):
        self.config = config or RecoveryConfig()
        self.logger = logging.getLogger("ErrorRecovery")
        self.recovery_stats = {
            "auto_fixes": 0,
            "retries": 0,
            "fallbacks_used": 0,
            "skipped": 0
        }

    def get_fallback_template(self, slide_index: int, slide_blueprint: dict) -> str:
        """
        Generate a safe fallback template for a slide.

        This is used when all recovery attempts fail.
        """
        slide_type = slide_blueprint.get("type", "content")
        title = slide_blueprint.get("title", f"Slide {slide_index}")
        subtitle = slide_blueprint.get("subtitle", "")

        return f'''import {{ createFileRoute }} from '@tanstack/react-router'
import {{ motion }} from 'framer-motion'
import {{ SlideWrapper, AnimatedText }} from '@/components'

function Slide{slide_index}() {{
  return (
    <SlideWrapper className="h-full w-full bg-[#0f172a]">
      <div className="h-full flex flex-col justify-center px-16 lg:px-20 py-16">
        <motion.div
          initial={{{{ opacity: 0, y: 20 }}}}
          animate={{{{ opacity: 1, y: 0 }}}}
          transition={{{{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}}}
        >
          <h1 className="text-5xl lg:text-6xl font-bold text-white mb-4">
            {title}
          </h1>
          {f'<p className="text-xl text-slate-400">{subtitle}</p>' if subtitle else ''}
        </motion.div>

        <motion.div
          initial={{{{ opacity: 0 }}}}
          animate={{{{ opacity: 1 }}}}
          transition={{{{ delay: 0.3, duration: 0.6 }}}}
          className="mt-8"
        >
          <div className="text-slate-500 text-sm">
            [Fallback template - {slide_type} slide]
          </div>
        </motion.div>
      </div>
    </SlideWrapper>
  )
}}

export const Route = createFileRoute('/slide_{slide_index}')({{
  component: Slide{slide_index},
}})
'''

    def record_auto_fix(self):
        """Record successful auto-fix."""
        self.recovery_stats["auto_fixes"] += 1

    def record_retry(self):
        """Record retry attempt."""
        self.recovery_stats["retries"] += 1

    def record_fallback(self):
        """Record fallback template usage."""
        self.recovery_stats["fallbacks_used"] += 1

    def record_skip(self):
        """Record skipped slide."""
        self.recovery_stats["skipped"] += 1

    def get_stats(self) -> dict:
        """Get recovery statistics."""
        return self.recovery_stats.copy()


# ============================================================
# 6. QUALITY METRICS AND MONITORING
# ============================================================

@dataclass
class QualityMetrics:
    """Quality metrics for a generation run."""
    run_id: str
    start_time: str
    end_time: Optional[str] = None

    # Success metrics
    total_slides: int = 10
    slides_passed_first_try: int = 0
    slides_passed_after_fix: int = 0
    slides_passed_after_retry: int = 0
    slides_used_fallback: int = 0
    slides_failed: int = 0

    # Score metrics
    average_score: float = 0.0
    min_score: float = 100.0
    max_score: float = 0.0

    # Time metrics
    total_validation_time_ms: float = 0.0
    average_validation_time_ms: float = 0.0

    # Rule violation stats
    critical_violations: int = 0
    error_violations: int = 0
    warning_violations: int = 0

    # Most common issues
    top_violations: List[Tuple[str, int]] = field(default_factory=list)


class QualityMonitor:
    """
    Monitors and tracks quality metrics across generation runs.

    Usage:
        monitor = QualityMonitor()
        monitor.start_run()

        for slide_idx in range(1, 11):
            report = validator.validate(code, slide_idx)
            monitor.record_validation(report)

        metrics = monitor.end_run()
        monitor.save_report("output/qa_report.json")
    """

    def __init__(self):
        self.logger = logging.getLogger("QualityMonitor")
        self.current_metrics: Optional[QualityMetrics] = None
        self.violation_counts: Dict[str, int] = {}
        self.all_reports: List[ValidationReport] = []
        self.historical_metrics: List[QualityMetrics] = []

    def start_run(self, run_id: str = None) -> str:
        """Start a new monitoring run."""
        run_id = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_metrics = QualityMetrics(
            run_id=run_id,
            start_time=datetime.now().isoformat()
        )
        self.violation_counts = {}
        self.all_reports = []
        return run_id

    def record_validation(
        self,
        report: ValidationReport,
        was_auto_fixed: bool = False,
        was_retry: bool = False,
        used_fallback: bool = False
    ):
        """Record a validation result."""
        if not self.current_metrics:
            raise RuntimeError("Call start_run() first")

        self.all_reports.append(report)

        # Update score metrics
        self.current_metrics.average_score = (
            (self.current_metrics.average_score * (len(self.all_reports) - 1) + report.score)
            / len(self.all_reports)
        )
        self.current_metrics.min_score = min(self.current_metrics.min_score, report.score)
        self.current_metrics.max_score = max(self.current_metrics.max_score, report.score)

        # Update time metrics
        self.current_metrics.total_validation_time_ms += report.validation_time_ms
        self.current_metrics.average_validation_time_ms = (
            self.current_metrics.total_validation_time_ms / len(self.all_reports)
        )

        # Update violation counts
        for r in report.critical_failures:
            self.current_metrics.critical_violations += 1
            self.violation_counts[r.rule_id] = self.violation_counts.get(r.rule_id, 0) + 1
        for r in report.errors:
            self.current_metrics.error_violations += 1
            self.violation_counts[r.rule_id] = self.violation_counts.get(r.rule_id, 0) + 1
        for r in report.warnings:
            self.current_metrics.warning_violations += 1
            self.violation_counts[r.rule_id] = self.violation_counts.get(r.rule_id, 0) + 1

        # Update success tracking
        if report.passed:
            if used_fallback:
                self.current_metrics.slides_used_fallback += 1
            elif was_retry:
                self.current_metrics.slides_passed_after_retry += 1
            elif was_auto_fixed:
                self.current_metrics.slides_passed_after_fix += 1
            else:
                self.current_metrics.slides_passed_first_try += 1
        else:
            self.current_metrics.slides_failed += 1

    def end_run(self) -> QualityMetrics:
        """End the current run and return metrics."""
        if not self.current_metrics:
            raise RuntimeError("No active run")

        self.current_metrics.end_time = datetime.now().isoformat()

        # Calculate top violations
        sorted_violations = sorted(
            self.violation_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        self.current_metrics.top_violations = sorted_violations[:5]

        # Store in history
        self.historical_metrics.append(self.current_metrics)

        metrics = self.current_metrics
        self.current_metrics = None
        return metrics

    def get_success_rate(self) -> float:
        """Calculate overall success rate (slides that pass validation)."""
        if not self.current_metrics:
            return 0.0

        total_passed = (
            self.current_metrics.slides_passed_first_try +
            self.current_metrics.slides_passed_after_fix +
            self.current_metrics.slides_passed_after_retry +
            self.current_metrics.slides_used_fallback
        )
        return (total_passed / self.current_metrics.total_slides) * 100

    def save_report(self, output_path: str):
        """Save metrics report to JSON file."""
        if not self.current_metrics and not self.historical_metrics:
            self.logger.warning("No metrics to save")
            return

        report_data = {
            "current": self._metrics_to_dict(self.current_metrics) if self.current_metrics else None,
            "historical": [self._metrics_to_dict(m) for m in self.historical_metrics],
            "all_reports": [_report_to_dict(r) for r in self.all_reports]
        }

        Path(output_path).write_text(
            json.dumps(report_data, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        self.logger.info(f"QA report saved to {output_path}")

    def _metrics_to_dict(self, metrics: QualityMetrics) -> dict:
        """Convert QualityMetrics to JSON-serializable dict."""
        return {
            "run_id": metrics.run_id,
            "start_time": metrics.start_time,
            "end_time": metrics.end_time,
            "total_slides": metrics.total_slides,
            "slides_passed_first_try": metrics.slides_passed_first_try,
            "slides_passed_after_fix": metrics.slides_passed_after_fix,
            "slides_passed_after_retry": metrics.slides_passed_after_retry,
            "slides_used_fallback": metrics.slides_used_fallback,
            "slides_failed": metrics.slides_failed,
            "success_rate": self.get_success_rate(),
            "average_score": round(metrics.average_score, 2),
            "min_score": metrics.min_score,
            "max_score": metrics.max_score,
            "total_validation_time_ms": round(metrics.total_validation_time_ms, 2),
            "average_validation_time_ms": round(metrics.average_validation_time_ms, 2),
            "critical_violations": metrics.critical_violations,
            "error_violations": metrics.error_violations,
            "warning_violations": metrics.warning_violations,
            "top_violations": metrics.top_violations
        }

    def print_summary(self):
        """Print a summary of the current/last run."""
        metrics = self.current_metrics or (self.historical_metrics[-1] if self.historical_metrics else None)
        if not metrics:
            print("No metrics available")
            return

        print("\n" + "=" * 60)
        print("  QUALITY ASSURANCE SUMMARY")
        print("=" * 60)
        print(f"  Run ID:          {metrics.run_id}")
        print(f"  Success Rate:    {self.get_success_rate():.1f}%")
        print(f"  Average Score:   {metrics.average_score:.1f}/100")
        print()
        print("  Slides Breakdown:")
        print(f"    First Try:     {metrics.slides_passed_first_try}")
        print(f"    After Fix:     {metrics.slides_passed_after_fix}")
        print(f"    After Retry:   {metrics.slides_passed_after_retry}")
        print(f"    Fallback:      {metrics.slides_used_fallback}")
        print(f"    Failed:        {metrics.slides_failed}")
        print()
        print("  Violations:")
        print(f"    Critical:      {metrics.critical_violations}")
        print(f"    Errors:        {metrics.error_violations}")
        print(f"    Warnings:      {metrics.warning_violations}")
        print()
        if metrics.top_violations:
            print("  Top Issues:")
            for rule_id, count in metrics.top_violations[:3]:
                print(f"    {rule_id}: {count} occurrences")
        print("=" * 60 + "\n")


# ============================================================
# 7. INTEGRATION WITH GENERATION WORKFLOW
# ============================================================

def create_qa_enhanced_worker_prompt(
    base_prompt: str,
    slide_index: int,
    previous_failures: List[ValidationReport] = None
) -> str:
    """
    Enhance worker prompt with QA context.

    Args:
        base_prompt: Original worker prompt
        slide_index: Slide number
        previous_failures: Previous validation failures for this slide (if retry)

    Returns:
        Enhanced prompt with self-check and failure context
    """
    parts = [base_prompt]

    # Add self-check prompt
    parts.append("\n\n---\n")
    parts.append(get_self_check_prompt(slide_index))

    # Add context from previous failures
    if previous_failures:
        parts.append("\n\n---\n")
        parts.append("## PREVIOUS ATTEMPT FAILURES (Fix These):\n")
        for report in previous_failures:
            for failure in report.critical_failures + report.errors:
                parts.append(f"- [{failure.rule_id}] {failure.message}")
                if failure.fix_suggestion:
                    parts.append(f"  Required Fix: {failure.fix_suggestion}")
            parts.append("")

    return "\n".join(parts)


# ============================================================
# 8. CLI AND TESTING
# ============================================================

def main():
    """CLI entry point for testing validation."""
    import argparse

    parser = argparse.ArgumentParser(description="PPT QA Validation System")
    parser.add_argument("--file", "-f", help="TSX file to validate")
    parser.add_argument("--slide", "-s", type=int, default=1, help="Slide index")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s"
    )

    validator = TSXValidator()

    if args.file:
        # Validate a specific file
        code = Path(args.file).read_text(encoding="utf-8")
        report = validator.validate(code, args.slide)

        print(f"\nValidation Report for slide_{args.slide}.tsx")
        print(f"Passed: {report.passed}")
        print(f"Score: {report.score}/100")
        print(f"Time: {report.validation_time_ms:.2f}ms")

        if report.critical_failures:
            print("\nCritical Failures:")
            for r in report.critical_failures:
                print(f"  [{r.rule_id}] {r.message}")

        if report.errors:
            print("\nErrors:")
            for r in report.errors:
                print(f"  [{r.rule_id}] {r.message}")

        if report.warnings:
            print("\nWarnings:")
            for r in report.warnings:
                print(f"  [{r.rule_id}] {r.message}")

        # Try auto-fix if needed
        if not report.passed:
            print("\n--- Attempting Auto-Fix ---")
            fixed_code, fixes = validator.auto_fix(code, report)
            if fixes:
                print(f"Applied fixes: {fixes}")
                fixed_report = validator.validate(fixed_code, args.slide)
                print(f"After fix - Passed: {fixed_report.passed}, Score: {fixed_report.score}")
            else:
                print("No auto-fixes available")

    else:
        # Run demo validation
        print("PPT QA Validation System")
        print("Use --file to validate a specific TSX file")
        print("\nDemo: Testing validation rules...")

        demo_code_good = '''import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import { SlideWrapper, AnimatedText } from '@/components'

function Slide1() {
  return (
    <SlideWrapper className="h-full w-full bg-[#0f172a]">
      <div className="px-16 lg:px-20 py-16">
        <h1 className="text-5xl font-bold text-white">Title</h1>
      </div>
    </SlideWrapper>
  )
}

export const Route = createFileRoute('/slide_1')({
  component: Slide1,
})
'''

        demo_code_bad = '''export default function Slide1() {
  return (
    <div className="h-full w-full">
      <h1>Title</h1>
    </div>
  )
}
'''

        print("\n--- Testing GOOD code ---")
        good_report = validator.validate(demo_code_good, 1)
        print(f"Passed: {good_report.passed}, Score: {good_report.score}")

        print("\n--- Testing BAD code ---")
        bad_report = validator.validate(demo_code_bad, 1)
        print(f"Passed: {bad_report.passed}, Score: {bad_report.score}")
        print(f"Critical failures: {len(bad_report.critical_failures)}")
        for r in bad_report.critical_failures:
            print(f"  - {r.rule_id}: {r.message}")


if __name__ == "__main__":
    main()
