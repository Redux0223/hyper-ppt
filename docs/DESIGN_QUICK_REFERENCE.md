# Hyper-PPT Quick Reference: Design Specifications

## Color Palettes

### Dark Premium (Recommended for Tech)
```css
/* Copy these values directly into your slides */

/* Backgrounds */
bg-[#0A0A0F]     /* Primary dark */
bg-[#14141A]     /* Elevated surface */
bg-[#1E1E26]     /* Card surface */

/* Text */
text-[#F5F5F7]   /* Primary text */
text-[#A1A1AA]   /* Secondary text */
text-[#71717A]   /* Muted text */

/* Accents */
text-[#3B82F6]   /* Blue accent */
text-[#8B5CF6]   /* Violet accent */
text-[#22C55E]   /* Success green */
text-[#F59E0B]   /* Warning amber */
text-[#06B6D4]   /* Highlight cyan */
text-[#EF4444]   /* Error red */

/* Gradients (use in style prop) */
background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%)  /* Hero gradient */
background: radial-gradient(circle, rgba(59,130,246,0.15) 0%, transparent 70%)  /* Glow */
```

### Light Professional
```css
/* Backgrounds */
bg-white         /* Primary */
bg-slate-50      /* Secondary */
bg-slate-100     /* Tertiary */

/* Text */
text-slate-900   /* Primary */
text-slate-600   /* Secondary */
text-slate-400   /* Muted */

/* Accents */
text-blue-600    /* Primary accent */
text-violet-600  /* Secondary accent */
text-green-600   /* Success */
text-amber-600   /* Warning */
```

---

## Typography Classes

### Tailwind Classes to Use

```tsx
// Hero Titles (Cover, CTA)
<h1 className="text-7xl lg:text-9xl font-black tracking-tight">

// Section Titles
<h1 className="text-5xl lg:text-7xl font-bold tracking-tight">

// Subsection Titles
<h2 className="text-3xl lg:text-4xl font-semibold">

// Body Text
<p className="text-lg lg:text-xl leading-relaxed">

// KPI Numbers
<span className="text-6xl lg:text-8xl font-black">

// Labels/Metadata
<span className="text-sm font-medium uppercase tracking-wider">

// Captions
<p className="text-base text-zinc-400">
```

### Font Combinations
```tsx
// Display + Sans (Tech/Modern)
font-display + font-sans  // 'Playfair Display' + 'Inter'

// Title + Sans (Corporate)
font-title + font-sans    // 'Montserrat' + 'Inter'
```

---

## Layout Templates

### 1. Centered Hero (Cover, Hook, CTA)
```tsx
<div className="h-full flex flex-col justify-center items-center px-20 py-16 text-center">
  <h1 className="text-7xl lg:text-9xl font-black">{title}</h1>
  <p className="text-2xl text-zinc-400 mt-8 max-w-3xl">{subtitle}</p>
  <div className="mt-16">{accentElement}</div>
</div>
```

### 2. Golden Ratio Split (Solution, Product)
```tsx
<div className="h-full grid grid-cols-5 gap-12 px-20 py-16 items-center">
  <div className="col-span-3">  {/* 60% - Content */}
    <h1 className="text-5xl font-bold">{title}</h1>
    <div className="mt-8">{content}</div>
  </div>
  <div className="col-span-2">  {/* 40% - Visual */}
    {visual}
  </div>
</div>
```

### 3. Triptych (Problem, Proof)
```tsx
<div className="h-full px-20 py-16 flex flex-col">
  <header className="mb-12">
    <h1 className="text-5xl font-bold">{title}</h1>
  </header>
  <div className="flex-1 grid grid-cols-3 gap-8">
    {items.map(item => (
      <div key={item.id} className="flex flex-col">
        <Icon className="w-12 h-12 text-blue-500 mb-4" />
        <h3 className="text-2xl font-semibold mb-2">{item.title}</h3>
        <p className="text-zinc-400">{item.description}</p>
      </div>
    ))}
  </div>
</div>
```

### 4. Dashboard Grid (Proof, Data)
```tsx
<div className="h-full px-20 py-16 flex flex-col">
  <header className="flex justify-between items-start mb-8">
    <h1 className="text-4xl font-bold">{title}</h1>
    <MetricCard value={primaryMetric} />
  </header>
  <div className="flex-1 grid grid-cols-3 gap-8">
    <div className="col-span-2">
      <SimpleBarChart data={data} height={280} />
    </div>
    <div className="space-y-4">
      {secondaryMetrics.map(m => <MetricCard key={m.label} {...m} />)}
    </div>
  </div>
</div>
```

### 5. Timeline (Roadmap)
```tsx
<div className="h-full px-20 py-16 flex flex-col">
  <header className="mb-12">
    <h1 className="text-5xl font-bold">{title}</h1>
  </header>
  <div className="flex-1 flex items-center">
    <div className="w-full relative">
      {/* Timeline Track */}
      <div className="absolute top-6 left-0 right-0 h-1 bg-zinc-800" />
      <motion.div
        className="absolute top-6 left-0 h-1 bg-blue-500"
        initial={{ width: 0 }}
        animate={{ width: '100%' }}
        transition={{ duration: 1.5, ease: 'easeOut' }}
      />
      {/* Timeline Nodes */}
      <div className="flex justify-between relative">
        {phases.map((phase, i) => (
          <div key={phase.id} className="flex flex-col items-center w-1/3">
            <div className="w-4 h-4 rounded-full bg-blue-500 z-10" />
            <div className="mt-6 text-center">
              <p className="text-blue-500 font-bold">{phase.period}</p>
              <h3 className="text-xl font-semibold mt-2">{phase.title}</h3>
              <p className="text-zinc-400 mt-1">{phase.description}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  </div>
</div>
```

---

## Animation Variants

### Copy-Paste Framer Motion Variants

```tsx
// Container with stagger
const container = {
  initial: { opacity: 0 },
  animate: {
    opacity: 1,
    transition: { staggerChildren: 0.08, delayChildren: 0.1 }
  }
};

// Fade up (most used)
const fadeUp = {
  initial: { opacity: 0, y: 20 },
  animate: {
    opacity: 1, y: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] }
  }
};

// Scale pop (for emphasis)
const scalePop = {
  initial: { opacity: 0, scale: 0.9 },
  animate: {
    opacity: 1, scale: 1,
    transition: { duration: 0.5, ease: [0.34, 1.56, 0.64, 1] }
  }
};

// Blur focus (for titles)
const blurFocus = {
  initial: { opacity: 0, filter: 'blur(10px)' },
  animate: {
    opacity: 1, filter: 'blur(0px)',
    transition: { duration: 0.8, ease: [0.22, 1, 0.36, 1] }
  }
};

// Slide from left
const slideLeft = {
  initial: { opacity: 0, x: -30 },
  animate: {
    opacity: 1, x: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] }
  }
};

// Slide from right
const slideRight = {
  initial: { opacity: 0, x: 30 },
  animate: {
    opacity: 1, x: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] }
  }
};

// Line draw
const lineDraw = {
  initial: { scaleX: 0 },
  animate: {
    scaleX: 1,
    transition: { duration: 0.8, ease: [0.22, 1, 0.36, 1] }
  }
};
```

### Usage Example
```tsx
<motion.div variants={container} initial="initial" animate="animate">
  <motion.h1 variants={fadeUp}>{title}</motion.h1>
  <motion.p variants={fadeUp}>{subtitle}</motion.p>
  {items.map((item, i) => (
    <motion.div key={i} variants={fadeUp}>{item}</motion.div>
  ))}
</motion.div>
```

---

## Chart Guidelines

### Chart Heights
```tsx
// Small (inline, dashboard tiles)
height={160}

// Medium (standard charts)
height={220}

// Large (hero charts)
height={300}

// Maximum
height={380}
```

### Chart Colors by Theme

**Dark Theme:**
```tsx
color="blue"      // #3B82F6
color="violet"    // #8B5CF6
color="cyan"      // #06B6D4
color="green"     // #22C55E
color="amber"     // #F59E0B
```

**For Pie/Multi-series:**
```tsx
colors={['blue', 'violet', 'cyan', 'green']}
```

### Chart Best Practices

1. **One hero chart per slide maximum**
2. **Support with 2-3 metric cards**
3. **Always include chart title/context**
4. **Add trend indicators when relevant**
5. **Use animation (built into components)**

---

## Spacing Reference

### Safe Zones (Always Use)
```tsx
px-16 lg:px-20    // Horizontal padding
py-12 lg:py-16    // Vertical padding
```

### Gaps
```tsx
gap-4             // Tight (list items)
gap-6 lg:gap-8    // Standard (components)
gap-8 lg:gap-12   // Wide (sections)
gap-12 lg:gap-16  // Extra wide (major blocks)
```

### Max Widths
```tsx
max-w-3xl         // Text blocks (65ch)
max-w-5xl         // Content areas
max-w-7xl         // Full layouts
```

---

## Slide Type Quick Reference

| Type | Layout | Hero Element | Color Accent |
|:-----|:-------|:-------------|:-------------|
| Cover | Centered Hero | Title | Gradient |
| Hook | Asymmetric | Big Numbers | Warning/Highlight |
| Problem | Triptych | Pain Icons | Error-tinted |
| Insight | Magazine | Key Quote | Success |
| Solution | Process Flow | Steps | Primary |
| Product | Product Hero | 3D Model | Highlight |
| Proof | Dashboard | Metrics | Success |
| Roadmap | Timeline | Phases | Primary gradient |
| Team | Cards | Avatars | Warm accent |
| CTA | Centered Hero | Button | Gradient |

---

## Common Patterns

### Gradient Text
```tsx
<span
  className="text-7xl font-black"
  style={{
    background: 'linear-gradient(135deg, #F5F5F7 0%, #A1A1AA 100%)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent'
  }}
>
  {text}
</span>
```

### Background Glow
```tsx
<div
  className="absolute inset-0 opacity-40"
  style={{
    background: 'radial-gradient(ellipse at 70% 40%, rgba(59,130,246,0.2) 0%, transparent 60%)'
  }}
/>
```

### Accent Line
```tsx
<motion.div
  className="h-1 bg-gradient-to-r from-blue-500 to-violet-500 rounded-full"
  initial={{ width: 0 }}
  animate={{ width: 100 }}
  transition={{ delay: 0.5, duration: 0.8 }}
/>
```

### Metric Card Pattern
```tsx
<div className="text-center">
  <AnimatedNumber
    value={value}
    suffix={unit}
    className="text-5xl font-bold text-white"
  />
  <p className="text-sm text-zinc-400 mt-2 uppercase tracking-wider">
    {label}
  </p>
</div>
```

### Icon + Text Item
```tsx
<div className="flex items-start gap-4">
  <div className="w-10 h-10 rounded-lg bg-blue-500/10 flex items-center justify-center">
    <Icon className="w-5 h-5 text-blue-500" />
  </div>
  <div>
    <h3 className="text-lg font-semibold">{title}</h3>
    <p className="text-zinc-400 mt-1">{description}</p>
  </div>
</div>
```

---

## Do's and Don'ts

### DO
- Use large typography (text-5xl+) for titles
- Maintain consistent spacing (px-16+, gap-8+)
- Create clear focal points per slide
- Use animation purposefully
- Vary layouts between slide types
- Let content breathe with white space

### DON'T
- Add backgrounds to text containers
- Use text-xs or text-sm for visible content
- Pack too many elements per slide
- Use the same layout for every slide
- Animate everything simultaneously
- Use more than 3-4 colors per slide
