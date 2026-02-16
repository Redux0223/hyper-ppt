# Style Grammar — Style A (Premium Business)

## Core Philosophy

> "Less is More, Clarity is King"

Every design decision serves one goal: **make the message unmistakable**.

---

## Visual Hierarchy

### 1. One Hero Principle

Each slide has ONE dominant visual element. Everything else supports it.

```
Hero Element (40-60% visual weight)
├── Title (frames the hero)
├── Subtitle (explains the hero)
└── Supporting elements (minimal, background)
```

**Choosing Your Hero:**
| Slide Type | Recommended Hero |
|------------|------------------|
| Data/Insight | Chart or Big Number |
| Product | 3D Model or Hero Image |
| Concept | Illustration or Image |
| CTA | Big Number or Bold Text |

### 2. Generous Whitespace

Empty space is not wasted space—it's intentional design.

- **Prefer wider margins** over filling content
- **Let elements breathe** with ample gaps
- **Resist the urge to add** decorations to "empty" areas

### 3. Typography as Architecture

Text creates structure. Use it deliberately.

```
TITLE (text-5xl font-bold)
Establishes slide purpose
↓
Subtitle (text-xl text-muted)
Provides context
↓
Body (text-lg, minimal)
Only if necessary
```

---

## Color Philosophy

### Monochromatic + Single Accent

```
Base Theme (dark_premium or light_premium)
├── Background: Primary surface
├── Text Primary: High contrast
├── Text Secondary: Supporting info
└── Accent: ONE color, used sparingly
```

### Accent Usage Rules

- **Maximum 2 uses per slide**
- Use for: key data points, CTAs, emphasis
- Never for: body text, backgrounds, decorations

### Contrast Requirements

| Theme | Text on Background |
|-------|-------------------|
| dark_premium | text-white, text-slate-100 |
| light_premium | text-slate-900, text-slate-800 |

---

## Motion Philosophy

### Entrance Only

Elements animate IN once, then stop.

```tsx
// ✅ Good - entrance animation
initial={{ opacity: 0, y: 20 }}
animate={{ opacity: 1, y: 0 }}
transition={{ duration: 0.6 }}

// ❌ Bad - looping
animate={{ rotate: 360 }}
transition={{ repeat: Infinity }}
```

### Staggered Revelation

Create reading order through delay:

```tsx
// Hero appears first
<motion.div transition={{ delay: 0 }}>
  <Chart />
</motion.div>

// Title follows
<motion.h1 transition={{ delay: 0.1 }}>Title</motion.h1>

// Supporting content last
<motion.p transition={{ delay: 0.2 }}>Subtitle</motion.p>
```

### Subtle Transforms

Prefer minimal, elegant motion:
- **Opacity**: 0 → 1
- **Translate Y**: 20px → 0
- **Scale**: 0.95 → 1

Avoid dramatic or distracting:
- Large translations (>50px)
- Rotations
- Bouncy easings

---

## Data Visualization

### Story First

Before designing a chart, answer:
> "What is the ONE thing the viewer should remember?"

Then emphasize that visually.

### Minimal Chrome

Reduce visual noise:
- Light grid lines (`strokeDasharray="3 3"`)
- Minimal axis labels
- Remove unnecessary legends
- Let data dominate

### Annotation Over Labels

```tsx
// ✅ Better - single callout
<text>$127B by 2030</text>

// ❌ Worse - many labels
{data.map(d => <text>{d.label}: {d.value}</text>)}
```

---

## Layout Patterns

### Single Hero

```
┌─────────────────────────────────┐
│  Title                          │
│  Subtitle                       │
│                                 │
│         ┌───────────┐           │
│         │   HERO    │           │
│         │  (chart/  │           │
│         │   image)  │           │
│         └───────────┘           │
│                                 │
│  Caption or supporting text     │
└─────────────────────────────────┘
```

### Two Column

```
┌─────────────────────────────────┐
│  Title                          │
├────────────────┬────────────────┤
│                │                │
│    Text        │     HERO       │
│    Content     │    (visual)    │
│                │                │
└────────────────┴────────────────┘
```

### Grid (3 items)

```
┌─────────────────────────────────┐
│  Title                          │
├──────────┬──────────┬───────────┤
│  Item 1  │  Item 2  │  Item 3   │
│  (stat)  │  (stat)  │  (stat)   │
└──────────┴──────────┴───────────┘
```

---

## Quality Checklist

Before finalizing, verify:

- [ ] ONE clear hero element
- [ ] Generous whitespace
- [ ] Max 3 text levels
- [ ] Colors within budget
- [ ] No looping animations
- [ ] High contrast text
- [ ] Clean, simple layout
