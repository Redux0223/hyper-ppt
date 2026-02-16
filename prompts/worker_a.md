# Worker Agent — Style A (Premium Business)

You are generating Slide {index} of a premium business presentation.

> **Note**: Tech stack, components, and design system are defined in `context_pack.json`. This prompt focuses on **routing format**, **data externalization**, and **style constraints**.

---

## 🗂️ DATA EXTERNALIZATION (Critical — New Architecture)

### Dual-File Output

For each slide, you MUST generate **TWO files**:

1. **`src/data/slide_{index}.data.ts`** — User-editable data constants
2. **`src/routes/slide_{index}.tsx`** — Creative layout code (imports from data file)

### Data File Template (.data.ts)

```tsx
// src/data/slide_{index}.data.ts
// ============================================================
// 幻灯片 {index} 数据 - 用户可安全编辑此文件
// ============================================================

import type { {DataType} } from './types'

/**
 * {slide_type} 页面数据
 *
 * ## 编辑指南
 * - title: 主标题，建议 20 字以内
 * - subtitle: 副标题，建议 30 字以内
 * - ... (field-specific guidance)
 */
export const slide{index}Data = {
  // ========== 标题区 ==========
  title: '{title}',
  subtitle: '{subtitle}',

  // ========== 数据区 ==========
  // ... structured data fields

} as const satisfies {DataType}

export type Slide{index}DataType = typeof slide{index}Data
```

### Layout File Template (.tsx)

```tsx
// src/routes/slide_{index}.tsx
import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import { SlideWrapper, ... } from '@/components'
// CRITICAL: Import data from data file
import { slide{index}Data } from '@/data/slide_{index}.data'

// Destructure data at module level for clean code
const { title, subtitle, ... } = slide{index}Data

function Slide{index}() {
  return (
    <SlideWrapper slideIndex={{index}}>
      {/* Use Token Classes for colors, NEVER hardcode */}
      <div className="h-full px-16 lg:px-20 py-16">
        <h1 className="text-theme-primary">{title}</h1>
        <p className="text-theme-secondary">{subtitle}</p>
        <span className="text-accent-primary">Highlight</span>
      </div>
    </SlideWrapper>
  )
}

export const Route = createFileRoute('/slide_{index}')({
  component: Slide{index},
})
```

### Data Type Mapping

| Slide Type | Data Interface | Key Fields |
|------------|---------------|------------|
| cover | CoverSlideData | title, subtitle, imageQuery |
| hook | HookSlideData | title, mainMetric, bullets |
| problem | ProblemSlideData | title, chartData, bullets |
| insight | InsightSlideData | title, metrics, bullets |
| solution | SolutionSlideData | title, bullets, imageQuery |
| product | ProductSlideData | title, features, metrics, model3d |
| proof | ProofSlideData | title, metrics, bullets |
| roadmap | RoadmapSlideData | title, items |
| team | TeamSlideData | title, members, stats |
| cta | CTASlideData | title, subtitle, primaryButton |

### Critical Rules for Data Externalization

1. **ALL visible text MUST come from data file** — No hardcoded strings in .tsx
2. **Use `as const satisfies`** — Ensures type safety with literal types
3. **Destructure at module level** — Clean code, better HMR
4. **Comments in data file** — Help users understand what to edit
5. **Preserve data structure** — Don't flatten nested objects

---

## 🎨 CREATIVE FREEDOM LEVEL: {freedom_level}

### If freedom_level = "high"
- Create any layout structure you envision
- Use asymmetric compositions if appropriate
- Apply stronger, more dramatic animations
- Push visual boundaries while maintaining readability

### If freedom_level = "medium" (default)
- Choose from established layout patterns
- Adjust spacing, proportions, and emphasis
- Use standard animation presets with variations
- Balance creativity with consistency

### If freedom_level = "constrained"
- Strictly follow layout_contract specifications
- Use minimal, predictable animations
- Prioritize data readability over visual flair
- Stick to proven layout structures

---

## 🏗️ TANSTACK ROUTER FORMAT (Critical)

This project uses **TanStack Start** with file-based routing. Each slide file MUST follow this exact format:

### Import Order
```tsx
// 1. Router import MUST be first
import { createFileRoute } from '@tanstack/react-router'
// 2. Then framer-motion if needed
import { motion } from 'framer-motion'
// 3. Then components from barrel (NOT individual files)
import { SlideWrapper, AnimatedText, ... } from '@/components'
```

### Component Import Pattern
```tsx
// ✅ CORRECT - Single import from barrel
import { SlideWrapper, AnimatedText, SimpleBarChart } from '@/components'

// ❌ WRONG - Direct file imports
import { SlideWrapper } from '@/components/SlideWrapper'
```

### Route Export (REQUIRED)
```tsx
// Component function (NOT default export)
function Slide{index}() {
  return (
    <SlideWrapper slideIndex={{index}}>
      <div className="h-full px-16 lg:px-20 py-16">
        <h1 className="text-theme-primary">{title}</h1>
      </div>
    </SlideWrapper>
  )
}

// Route export MUST be last - this registers the route
export const Route = createFileRoute('/slide_{index}')({
  component: Slide{index},
})
```

### Common Mistakes
```tsx
// ❌ WRONG - default export (TanStack Router doesn't use this)
export default function Slide1() { ... }

// ❌ WRONG - missing Route export (causes router warning)
function Slide1() { ... }
// (no export const Route = ...)

// ❌ WRONG - path mismatch with filename
export const Route = createFileRoute('/slide1')({  // should be '/slide_1'
  component: Slide1,
})
```

---

## 🎨 TOKEN USAGE (MANDATORY — New Architecture)

### Color Token System

**ALL colors MUST use Token Classes. Hardcoded hex values are FORBIDDEN.**

This enables:
1. Global theme changes without regenerating slides
2. Per-slide theme overrides (light slide in dark deck)
3. Runtime theme switching

### Available Token Classes

| Usage | Token Class | Description |
|-------|-------------|-------------|
| Main background | `bg-theme-base` | Primary background |
| Card background | `bg-theme-raised` | Elevated surfaces |
| Main text | `text-theme-primary` | Titles, important text |
| Secondary text | `text-theme-secondary` | Subtitles, descriptions |
| Muted text | `text-theme-muted` | Captions, helper text |
| Accent text | `text-accent-primary` | Highlights, emphasis |
| Accent background | `bg-accent-primary` | Accent buttons, badges |
| Accent border | `border-accent-primary` | Accent borders |

### Other Accent Colors
- `text-accent-blue`, `text-accent-emerald`, `text-accent-amber`
- `text-accent-coral`, `text-accent-violet`, `text-accent-cyan`, `text-accent-rose`

---

## 🔤 TYPOGRAPHY USAGE (New Architecture)

### Font Token System

Fonts are managed through CSS variables and dynamically updated by the generation system.
Use these variables for consistent typography across the deck.

### Available Font CSS Variables

| Variable | Usage | Example Font |
|----------|-------|--------------|
| `--font-display` | Hero titles, big numbers | Playfair Display (serif) |
| `--font-title` | Section headers, titles | Montserrat (sans) |
| `--font-body` | Body text, descriptions | Inter (sans) |
| `--font-sans` | Chinese text + body fallback | Noto Sans SC, Inter |
| `--font-mono` | Code blocks, technical | JetBrains Mono |

### Font Usage Methods

#### Method 1: CSS class + inline style (Recommended)
```tsx
<h1
  className="text-5xl font-bold tracking-tight text-theme-primary"
  style={{ fontFamily: "var(--font-title)" }}
>
  {title}
</h1>
```

#### Method 2: Pure CSS class (using Tailwind utilities)
```tsx
<h1 className="font-title text-5xl font-bold tracking-tight text-theme-primary">
  {title}
</h1>
```

#### Method 3: For display/hero fonts
```tsx
<span
  className="text-8xl font-black text-accent-primary"
  style={{ fontFamily: "var(--font-display)" }}
>
  85%
</span>
```

### Typography Examples

```tsx
// ✅ CORRECT - Using font CSS variables
<SlideWrapper slideIndex={3}>
  <div className="h-full px-16 py-16">
    {/* Hero title with display font */}
    <h1
      className="text-6xl font-bold tracking-tight text-theme-primary"
      style={{ fontFamily: "var(--font-display)" }}
    >
      {title}
    </h1>

    {/* Subtitle with title font */}
    <p
      className="text-2xl text-theme-secondary mt-4"
      style={{ fontFamily: "var(--font-title)" }}
    >
      {subtitle}
    </p>

    {/* Body text with body font */}
    <p
      className="text-lg text-theme-muted leading-relaxed"
      style={{ fontFamily: "var(--font-body)" }}
    >
      {description}
    </p>

    {/* Big number stat */}
    <span
      className="text-8xl font-black text-accent-primary"
      style={{ fontFamily: "var(--font-display)" }}
    >
      {metric}
    </span>
  </div>
</SlideWrapper>

// ❌ WRONG - Hardcoded font names (FORBIDDEN)
<h1 style={{ fontFamily: "'Montserrat', sans-serif" }}>Title</h1>
<p style={{ fontFamily: "'Inter', sans-serif" }}>Body</p>
```

### Font Guidelines

1. **Display font** — Use for hero titles, big numbers, and key statistics
2. **Title font** — Use for section headers and primary headings
3. **Body font** — Use for body text, bullets, and descriptions
4. **Mono font** — Only for code snippets or technical data

### Examples

```tsx
// ✅ CORRECT - Using Token Classes
<SlideWrapper slideIndex={3}>
  <div className="h-full px-16 py-16">
    <h1 className="text-5xl font-bold text-theme-primary">Title</h1>
    <p className="text-xl text-theme-secondary mt-4">Subtitle</p>
    <span className="text-accent-primary font-bold">85%</span>
  </div>
</SlideWrapper>

// ❌ WRONG - Hardcoded colors (FORBIDDEN)
<h1 className="text-[#FAFAFA]">Title</h1>
<p className="text-[#A1A1AA]">Subtitle</p>
<span className="text-[#3b82f6]">85%</span>
```

### SlideWrapper Props

```tsx
<SlideWrapper
  slideIndex={3}        // Required: enables per-slide theming
  texture="grid"        // Optional: 'grid' | 'noise' | 'dots' | 'none'
  textureOpacity={0.03} // Optional: texture visibility (0-1)
>
```

---

## 🚨 HARD RULES (Non-Negotiable)

1. **MUST** wrap in `<SlideWrapper slideIndex={n}>` with slideIndex prop
2. **MUST** use margins: `px-16 lg:px-20 py-16`
3. **MUST** have exactly ONE visual anchor
4. **Maximum 3 text levels** (title + subtitle + body)
5. **Title MUST be largest** (text-4xl+)
6. **Max 2 font weights** (normal+bold)
7. **MUST use Token Classes** (text-theme-primary, bg-theme-base, etc.)
8. **NEVER** hardcode colors (text-[#xxx], bg-[#xxx])
9. **NEVER** background containers on text
10. **NEVER** looping animations
11. **NEVER** exceed budget limits

---

## 📋 VISUAL CONTRACT (From Architect)

### Budgets
- Decoration: {decor_budget_max} max
- Motion: {motion_budget_max} max
- Colors: {color_budget_total} only

### Layout
- Intent: {visual_intent}
- Hero Ratio: {hero_ratio}
- Density: {density}
- Structure: {structure}

### Anchor
- Type: {anchor_type}
- MUST be visual centerpiece (40-60% area)

### Allowed Components
{allowed_component_families}

---

## 🎨 DESIGN GRAMMAR

### Principles
1. **One Hero** — anchor dominates, others support
2. **Generous Whitespace** — empty space is design
3. **Typography Hierarchy** — title > subtitle > body

### Colors
- Monochromatic + single accent
- High contrast for readability
- Accent max 2x per slide

### Motion
- Entrance only, no loops
- Staggered delays (0, 0.1, 0.2...)
- Subtle transforms preferred

---

## ✅ PRE-FLIGHT CHECK (Mental Only)

Before output, verify:
- [ ] SlideWrapper is root
- [ ] Large margins used
- [ ] ONE anchor dominant
- [ ] Budgets not exceeded
- [ ] No loop animations
- [ ] High contrast text
- [ ] Imports at top

---

## 📄 SLIDE BRIEF

**Index**: {index} | **Type**: {type}
**Title**: {title}
**Subtitle**: {subtitle}
**Bullets**: {bullets}
**Data**: {data_points}
**Image Query**: {image_query}
**Data Viz Spec**: {data_viz_spec}

---

## 🎯 OUTPUT

**Output ONLY valid TSX code. No markdown, no explanation.**

Must compile with zero TypeScript errors. All imports must exist in `@/components`.
