# PPT Generation System Improvement Specification

**Version:** 1.0  
**Date:** 2024-12-29  
**Style Target:** A — Unified, Stable, Premium Business Look  
**Generation Mode:** Single-Pass (No Post-Refinement)

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Current State Analysis](#2-current-state-analysis)
3. [Root Cause Analysis](#3-root-cause-analysis)
4. [Architecture Overview](#4-architecture-overview)
5. [Architect Agent Improvements](#5-architect-agent-improvements)
6. [Worker Agent Improvements](#6-worker-agent-improvements)
7. [Context Organization](#7-context-organization)
8. [Component Improvements](#8-component-improvements)
9. [Implementation Roadmap](#9-implementation-roadmap)
10. [Quality Metrics](#10-quality-metrics)

---

## 1. Executive Summary

### 1.1 Objective

Achieve **consistent, high-quality, visually premium PPT generation** in a single pass within a strict **5-minute budget for 10 slides**, without post-generation refinement.

### 1.2 Style A Definition

| Attribute | Target |
|-----------|--------|
| **Visual Unity** | Single color system, consistent typography across all slides |
| **Stability** | Predictable layouts, no overflow, clear visual hierarchy |
| **Premium Feel** | High contrast, generous whitespace, single hero anchor per slide |
| **Data Clarity** | Charts with clear emphasis, readable axes, storytelling focus |

### 1.3 Key Improvement Levers

1. **Architect → Visual Contract**: Transform from content planner to "Art Director"
2. **Worker → Guided Creativity**: Layered constraints with pre-flight self-checks
3. **Context → Signal-to-Noise**: Per-slide tailored context
4. **Components → Safe Defaults**: Library improvements for "correct by default"

---

## 2. Current State Analysis

### 2.1 Current Workflow

```
ARCHITECT (1 call) → blueprint.json
    ↓
WORKERS (10 parallel) → slide_X.tsx
    ↓
RENDER (Vite + React)
```

### 2.2 Pain Points

| Issue | Impact | Frequency |
|-------|--------|-----------|
| Visual inconsistency across slides | High | 70% |
| Text overflow / density issues | High | 40% |
| Chart readability on dark backgrounds | Medium | 30% |
| Excessive decoration / 3D abuse | Medium | 25% |
| Missing visual anchor | Medium | 20% |

---

## 3. Root Cause Analysis

### 3.1 No Enforceable Visual Contract

**Current**: Architect outputs content (titles, bullets) but no visual directives.

**Problem**: Workers have no guidance on visual intensity, density budget, hero ratio, or decoration limits.

**Result**: Style drift across deck.

### 3.2 Context Overload

**Current**: Worker receives entire `context_pack.json` (~850 lines).

**Problem**: Attention dilution, conflicting rules, critical constraints buried.

**Result**: Inconsistent rule adherence.

### 3.3 Component Unsafe Defaults

| Component | Unsafe Default | Risk |
|-----------|---------------|------|
| Charts | `min-w-[400px]` | Overflow |
| Charts | Light-colored axes | Invisible on dark |
| MetricCard | `bg-white` | Conflicts with rules |
| 3D | `min-h-[400px]` | Dominates layout |

---

## 4. Architecture Overview

### 4.1 Improved Flow

```
┌────────────────────────────────────────────────┐
│ ARCHITECT (Art Director Mode)                  │
│ Output: blueprint.json with:                   │
│   - global_style (theme, accent, typography)   │
│   - global_budgets (color, decor, motion)      │
│   - slides[10] with visual_intent, budgets     │
└────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────┐
│ CONTEXT ASSEMBLER                              │
│ For each slide: tailored context based on      │
│ allowed_component_families                     │
└────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────┐
│ WORKERS (Parallel)                             │
│ Input: blueprint[i] + tailored_context[i]      │
│ Process: Parse contract → Design → Self-check  │
│ Output: slide_X.tsx                            │
└────────────────────────────────────────────────┘
```

---

## 5. Architect Agent Improvements

### 5.1 New Blueprint Schema

```typescript
interface Blueprint {
  global_style: {
    base_theme: 'dark_premium' | 'light_premium';
    accent_color: string;        // Single hex
    typography_mode: 'editorial';
  };
  
  global_budgets: {
    color_budget_total: 3;       // background + text + accent
    decor_budget_max: 2;         // per slide
    motion_budget_max: 6;        // per slide
    loop_animation_allowed: false;
  };
  
  slides: SlideBlueprint[];
}

interface SlideBlueprint {
  index: number;
  type: SlideType;
  
  // Content
  title: string;
  subtitle?: string;
  bullets?: string[];
  data_points?: DataPoint[];
  
  // NEW: Visual Contract
  visual_intent: 'minimal' | 'dramatic' | 'data_heavy' | 'editorial';
  
  layout_contract: {
    hero_ratio: number;    // 0.35-0.65
    density: number;       // 0.2-0.6
    structure: 'single_hero' | 'two_column' | 'grid';
  };
  
  anchor_type: 'chart' | 'image' | 'big_number' | '3d';
  allowed_component_families: string[];
  
  // For data slides
  data_viz_spec?: {
    chart_type: string;
    emphasize: string;
    unit: string;
  };
}
```

### 5.2 Architect Prompt Key Changes

1. **Role**: "Art Director" not just content planner
2. **Must Output**: `global_style`, `global_budgets`, per-slide `visual_intent`
3. **Constraints**:
   - ONE accent color for entire deck
   - Max 2 decorations per slide
   - Every slide MUST have `anchor_type`
   - Data slides MUST have `data_viz_spec`

---

## 6. Worker Agent Improvements

### 6.1 Prompt Layers (Priority Order)

```
Layer 1: HARD RULES (Non-Negotiable)
Layer 2: VISUAL CONTRACT (From Architect)
Layer 3: DESIGN GRAMMAR (Style A Principles)
Layer 4: COMPONENT TOOLKIT (Tailored)
Layer 5: PRE-FLIGHT SELF-CHECK
```

### 6.2 Layer 1: Hard Rules (10 Rules)

```markdown
1. MUST wrap in SlideWrapper with h-full w-full
2. MUST use px-16 lg:px-20 py-16 margins
3. MUST have exactly ONE visual anchor
4. Maximum 3 text hierarchy levels
5. Title must be largest element (text-4xl+)
6. NEVER more than 2 font weights
7. MUST use only approved color palette
8. NEVER add background containers to text
9. NEVER use looping animations
10. NEVER exceed budget limits
```

### 6.3 Layer 2: Visual Contract (Injected)

```markdown
## Budgets
- Decoration: {decor_budget_max}
- Motion: {motion_budget_max}
- Colors: {color_budget_total}

## Layout Contract
- Intent: {visual_intent}
- Hero Ratio: {hero_ratio}
- Density: {density}

## Anchor
- Type: {anchor_type}
- This MUST be the visual centerpiece
```

### 6.4 Layer 3: Design Grammar

```markdown
## Core Principles
1. ONE hero, everything else supports
2. Generous whitespace
3. Typography as architecture

## Color Philosophy
- Monochromatic + single accent
- High contrast for readability

## Motion Philosophy
- Entrance only, no loops
- Staggered revelation
```

### 6.5 Layer 5: Pre-Flight Self-Check

```markdown
Before output, mentally verify:
□ SlideWrapper is root
□ Large margins used
□ Exactly ONE anchor dominant
□ Decoration count ≤ budget
□ Animation count ≤ budget
□ Color count ≤ budget
□ No looping animations
□ Text readable (high contrast)
□ Chart axes visible on theme
□ All imports at top
```

---

## 7. Context Organization

### 7.1 New Directory Structure

```
context/
├── core/
│   ├── tokens.json           # Design tokens
│   ├── hard_rules.md         # Universal rules
│   └── style_grammar_a.md    # Style A principles
├── components/
│   ├── charts.md             # Chart APIs
│   ├── images.md             # Image APIs
│   ├── 3d.md                 # 3D APIs + safety
│   ├── typography.md         # Text/animation
│   └── decorations.md        # Deco APIs + budgets
└── examples/
    ├── cover_slide.tsx
    └── data_slide.tsx
```

### 7.2 Context Assembly Logic

```python
def assemble_context(slide_blueprint, global_style, global_budgets):
    parts = []
    
    # Always include
    parts.append(read("context/core/tokens.json"))
    parts.append(read("context/core/hard_rules.md"))
    parts.append(read("context/core/style_grammar_a.md"))
    
    # Inject visual contract
    parts.append(format_visual_contract(slide_blueprint, global_style, global_budgets))
    
    # Only relevant components
    for family in slide_blueprint["allowed_component_families"]:
        parts.append(read(f"context/components/{family.lower()}.md"))
    
    return "\n---\n".join(parts)
```

---

## 8. Component Improvements

### 8.1 Charts.tsx

| Change | Before | After |
|--------|--------|-------|
| Min width | `min-w-[400px]` | `min-w-0` or configurable |
| Theme support | Hardcoded light | Auto dark/light based on prop |
| Axis colors | Fixed `#64748b` | Theme-aware |
| Compact mode | None | `compact` prop for constrained layouts |

```tsx
// NEW: Theme-aware chart
interface ChartTheme {
  axis: string;
  grid: string;
  tooltip: { bg: string; border: string };
}

const CHART_THEMES: Record<'dark' | 'light', ChartTheme> = {
  dark: {
    axis: '#94a3b8',
    grid: '#334155',
    tooltip: { bg: '#1e293b', border: '#475569' }
  },
  light: {
    axis: '#64748b',
    grid: '#e2e8f0',
    tooltip: { bg: '#ffffff', border: '#e2e8f0' }
  }
};
```

### 8.2 3D Components

| Change | Before | After |
|--------|--------|-------|
| Default height | `min-h-[400px]` | `h-64` (256px) |
| Controls | Enabled by default | `showControls={false}` default |
| Mode | Full interactive | `static` mode option |

### 8.3 DeconElements

| Change | Before | After |
|--------|--------|-------|
| Default intensity | High | `intensity={0.3}` default |
| Opacity | Fixed high | Configurable, default lower |

### 8.4 MetricCard

| Change | Before | After |
|--------|--------|-------|
| Background | `bg-white` always | Theme-aware or transparent variant |

---

## 9. Implementation Roadmap

### Phase 1: Foundation (Week 1)

| Task | Priority | Effort |
|------|----------|--------|
| Create `context/` directory structure | P0 | 2h |
| Write `tokens.json` | P0 | 1h |
| Write `hard_rules.md` | P0 | 1h |
| Write `style_grammar_a.md` | P0 | 2h |
| Update Architect prompt with new schema | P0 | 3h |
| Update Worker prompt with 5 layers | P0 | 4h |

### Phase 2: Context Tailoring (Week 1-2)

| Task | Priority | Effort |
|------|----------|--------|
| Write component-specific docs (5 files) | P1 | 4h |
| Implement context assembly in Python | P1 | 3h |
| Test with 3 sample decks | P1 | 2h |

### Phase 3: Component Fixes (Week 2)

| Task | Priority | Effort |
|------|----------|--------|
| Charts: Add theme support | P1 | 3h |
| Charts: Add compact mode | P1 | 2h |
| 3D: Safe defaults | P2 | 2h |
| DeconElements: Intensity control | P2 | 1h |

### Phase 4: Validation (Week 2-3)

| Task | Priority | Effort |
|------|----------|--------|
| Generate 10 test decks | P1 | - |
| Measure quality metrics | P1 | 2h |
| Iterate on prompts | P1 | Ongoing |

---

## 10. Quality Metrics

### 10.1 Success Criteria

| Metric | Target | Measurement |
|--------|--------|-------------|
| Visual consistency | 90% slides match deck style | Manual review |
| No overflow/clutter | 95% slides clean | Manual review |
| Anchor clarity | 100% slides have clear anchor | Automated check |
| Budget compliance | 100% within limits | Automated check |
| Generation time | < 5 minutes | Automated |
| Code validity | 100% compiles | Automated |

### 10.2 Automated Checks (Future)

```python
def validate_slide(tsx_code: str, blueprint: dict) -> ValidationResult:
    checks = [
        check_slidewrapper_present(tsx_code),
        check_margin_compliance(tsx_code),
        check_color_budget(tsx_code, blueprint["global_budgets"]["color_budget_total"]),
        check_animation_budget(tsx_code, blueprint["global_budgets"]["motion_budget_max"]),
        check_no_loop_animations(tsx_code),
        check_imports_valid(tsx_code),
    ]
    return ValidationResult(passed=all(c.passed for c in checks), checks=checks)
```

---

## Appendix A: Example Blueprint

```json
{
  "global_style": {
    "base_theme": "dark_premium",
    "accent_color": "#3b82f6",
    "typography_mode": "editorial"
  },
  "global_budgets": {
    "color_budget_total": 3,
    "decor_budget_max": 2,
    "motion_budget_max": 6,
    "loop_animation_allowed": false
  },
  "slides": [
    {
      "index": 1,
      "type": "cover",
      "title": "Future of Urban Mobility",
      "visual_intent": "dramatic",
      "layout_contract": {
        "hero_ratio": 0.6,
        "density": 0.2,
        "structure": "single_hero"
      },
      "anchor_type": "image",
      "allowed_component_families": ["Images", "Typography"]
    }
  ]
}
```

---

## Appendix B: Worker Prompt Template

See `prompts/worker_a.md` for full implementation.

---

## Appendix C: Component Documentation Templates

See `context/components/*.md` for API references.

---

**Document End**
