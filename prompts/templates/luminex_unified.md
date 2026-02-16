# Luminex Template - Unified Worker Prompt

> **This is the ONLY source of truth. Follow EXACTLY.**

---

## Design System

### Colors (ONLY use these)

| Purpose | Tailwind Class |
|:---|:---|
| Primary Accent | `text-red-600`, `bg-red-600`, `border-red-600` |
| Light Background | `bg-white`, `bg-slate-50` |
| Dark Background (Hero/CTA ONLY) | `bg-slate-900` |
| Primary Text | `text-slate-900` |
| Secondary Text | `text-slate-600`, `text-slate-700` |
| Muted Text | `text-slate-400`, `text-slate-500` |
| White Text (on dark bg) | `text-white`, `text-white/80` |
| Chart Color | `#dc2626` (red-600) |

### Typography

```tsx
// Hero Title (slide 1, 10)
className="text-5xl lg:text-7xl font-black leading-tight"

// Section Title
className="text-4xl lg:text-5xl font-bold text-slate-900"

// Subtitle
className="text-xl lg:text-2xl font-light text-slate-600"

// Body Text
className="text-lg text-slate-700 leading-relaxed"

// Category Label
className="text-sm font-bold tracking-widest uppercase text-red-600"

// KPI Number
className="text-3xl lg:text-5xl font-black text-red-600"

// KPI Label
className="text-xs font-bold uppercase tracking-wider text-slate-400"
```

### Spacing

```tsx
// Page Container
<div className="h-full px-12 lg:px-20 py-12 lg:py-16">

// Max Width Wrapper
<div className="max-w-6xl mx-auto w-full">

// Section Gap
<div className="space-y-8 lg:space-y-12">

// Card Gap
<div className="grid gap-6 lg:gap-8">
```

---

## Forbidden (NEVER use)

- GradientOrb, FloatingShape, DeconLine, GeometricBackground
- Model3DShowcase, Floating3DShapes, Scene3DDeco, Icon3D
- MetricCard, BreakFrameBox
- `repeat: Infinity` (no loop animations)
- `text-accent-blue`, `text-accent-gold`, `text-accent-purple` (old colors)
- `bg-black`, `bg-gray-900` (use `bg-slate-900` for dark pages)
- `style={{ color: '#xxx' }}` (use Tailwind classes)

---

## 7 Page Type Templates

### Type 1: COVER (slide 1) - Dark Hero

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText, HeroImage } from '@/components'

export const Route = createFileRoute('/slide_1')({
  component: Slide1,
})

function Slide1() {
  return (
    <SlideWrapper className="bg-slate-900">
      <HeroImage query="business technology abstract" title="" subtitle="" />
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/50 to-black/30" />
      <div className="relative z-10 h-full flex flex-col items-center justify-center px-12 text-center">
        <div className="w-24 h-1 bg-red-600 mb-8" />
        <p className="text-sm font-bold tracking-widest uppercase text-red-500 mb-6">
          CATEGORY LABEL
        </p>
        <AnimatedText direction="up" delay={0.1} className="text-5xl lg:text-7xl font-black text-white leading-tight mb-6">
          Main Title Here
        </AnimatedText>
        <AnimatedText direction="up" delay={0.2} className="text-xl lg:text-2xl text-white/80 font-light max-w-3xl">
          Subtitle description text
        </AnimatedText>
      </div>
    </SlideWrapper>
  )
}
```

### Type 2: HOOK (slide 2) - Big Number

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText, AnimatedNumber } from '@/components'

export const Route = createFileRoute('/slide_2')({
  component: Slide2,
})

function Slide2() {
  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-12 lg:px-20 py-12 flex flex-col items-center justify-center text-center">
        <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-8">
          KEY INSIGHT
        </p>
        <div className="text-7xl lg:text-9xl font-black text-red-600 mb-6">
          <AnimatedNumber value={73} suffix="%" delay={0.2} />
        </div>
        <AnimatedText direction="up" delay={0.4} className="text-2xl lg:text-3xl font-bold text-slate-900 mb-4">
          Compelling Statement
        </AnimatedText>
        <AnimatedText direction="up" delay={0.5} className="text-lg text-slate-600 max-w-2xl">
          Supporting description that explains the significance of this number.
        </AnimatedText>
      </div>
    </SlideWrapper>
  )
}
```

### Type 3: SPLIT (slides 3,4,5,6) - Left Text, Right Visual

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText } from '@/components'
import { motion } from 'framer-motion'
import { Check } from 'lucide-react'

export const Route = createFileRoute('/slide_3')({
  component: Slide3,
})

function Slide3() {
  const points = [
    'Point one with brief description',
    'Point two with brief description',
    'Point three with brief description',
  ]

  return (
    <SlideWrapper className="bg-slate-50">
      <div className="h-full px-12 lg:px-20 py-12 flex items-center">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-16 max-w-6xl mx-auto w-full">
          {/* Left: Text */}
          <div className="flex flex-col justify-center space-y-6">
            <p className="text-sm font-bold tracking-widest uppercase text-red-600">
              SECTION LABEL
            </p>
            <AnimatedText direction="up" className="text-3xl lg:text-4xl font-bold text-slate-900">
              Section Title
            </AnimatedText>
            <p className="text-lg text-slate-600 border-l-4 border-red-600 pl-6">
              Brief description paragraph explaining the key concept.
            </p>
            <ul className="space-y-3 mt-4">
              {points.map((item, i) => (
                <motion.li
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.3 + i * 0.1 }}
                  className="flex items-start gap-3"
                >
                  <div className="w-6 h-6 rounded-full bg-red-100 text-red-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Check size={14} strokeWidth={3} />
                  </div>
                  <span className="text-lg text-slate-800">{item}</span>
                </motion.li>
              ))}
            </ul>
          </div>
          {/* Right: Visual placeholder */}
          <div className="flex items-center justify-center">
            <div className="w-full aspect-square bg-slate-200 rounded-2xl flex items-center justify-center">
              <span className="text-slate-400">Visual Element</span>
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### Type 4: GRID (slide 6) - Feature Cards

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText } from '@/components'
import { motion } from 'framer-motion'
import { Target, Zap, Users, Globe } from 'lucide-react'

export const Route = createFileRoute('/slide_6')({
  component: Slide6,
})

function Slide6() {
  const items = [
    { icon: Target, title: 'Feature One', desc: 'Brief feature description' },
    { icon: Zap, title: 'Feature Two', desc: 'Brief feature description' },
    { icon: Users, title: 'Feature Three', desc: 'Brief feature description' },
    { icon: Globe, title: 'Feature Four', desc: 'Brief feature description' },
  ]

  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-12 lg:px-20 py-12 flex flex-col justify-center">
        <div className="max-w-5xl mx-auto w-full">
          <div className="text-center mb-12">
            <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">FEATURES</p>
            <AnimatedText direction="up" className="text-3xl lg:text-5xl font-bold text-slate-900 mb-4">
              Core Capabilities
            </AnimatedText>
            <p className="text-lg text-slate-600">Supporting subtitle text</p>
          </div>
          <div className="grid grid-cols-2 gap-6">
            {items.map((item, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + i * 0.1 }}
                className="bg-slate-50 rounded-2xl p-8"
              >
                <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center mb-4">
                  <item.icon size={24} className="text-red-600" />
                </div>
                <h3 className="text-xl font-bold text-slate-900 mb-2">{item.title}</h3>
                <p className="text-slate-600">{item.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### Type 5: STATS (slide 7) - KPI Numbers

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText, AnimatedNumber, SimpleBarChart } from '@/components'

export const Route = createFileRoute('/slide_7')({
  component: Slide7,
})

function Slide7() {
  const stats = [
    { label: 'Metric One', value: 85, suffix: '%' },
    { label: 'Metric Two', value: 70, suffix: '%' },
    { label: 'Metric Three', value: 90, suffix: '%' },
  ]

  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-12 lg:px-20 py-12 flex items-center">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 max-w-6xl mx-auto w-full">
          <div className="flex flex-col justify-center space-y-8">
            <div>
              <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">RESULTS</p>
              <AnimatedText direction="up" className="text-3xl lg:text-4xl font-bold text-slate-900 mb-4">
                Proven Impact
              </AnimatedText>
              <p className="text-lg text-slate-600 border-l-4 border-red-600 pl-6">
                Key results description
              </p>
            </div>
            <div className="grid grid-cols-3 gap-4">
              {stats.map((stat, i) => (
                <div key={i} className="bg-slate-50 rounded-xl p-4">
                  <p className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">{stat.label}</p>
                  <p className="text-2xl lg:text-3xl font-black text-red-600">
                    <AnimatedNumber value={stat.value} suffix={stat.suffix} delay={0.2 + i * 0.1} />
                  </p>
                </div>
              ))}
            </div>
          </div>
          <div className="flex items-center justify-center">
            <div className="w-full bg-slate-50 rounded-2xl p-8">
              <SimpleBarChart
                data={[
                  { name: 'A', value: 80 },
                  { name: 'B', value: 65 },
                  { name: 'C', value: 90 },
                  { name: 'D', value: 45 },
                ]}
                color="#dc2626"
                height={200}
              />
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### Type 6: TIMELINE (slide 8) - Roadmap

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText } from '@/components'
import { motion } from 'framer-motion'

export const Route = createFileRoute('/slide_8')({
  component: Slide8,
})

function Slide8() {
  const phases = [
    { num: '01', title: 'Phase One', desc: 'Description of first phase' },
    { num: '02', title: 'Phase Two', desc: 'Description of second phase' },
    { num: '03', title: 'Phase Three', desc: 'Description of third phase' },
    { num: '04', title: 'Phase Four', desc: 'Description of fourth phase' },
  ]

  return (
    <SlideWrapper className="bg-slate-50">
      <div className="h-full px-12 lg:px-20 py-12 flex flex-col justify-center">
        <div className="max-w-5xl mx-auto w-full">
          <div className="text-center mb-12">
            <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">ROADMAP</p>
            <AnimatedText direction="up" className="text-3xl lg:text-5xl font-bold text-slate-900">
              Implementation Path
            </AnimatedText>
          </div>
          <div className="grid grid-cols-4 gap-4">
            {phases.map((phase, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + i * 0.15 }}
                className="bg-white rounded-xl p-6 border-t-4 border-red-600"
              >
                <p className="text-4xl font-black text-slate-200 mb-3">{phase.num}</p>
                <h3 className="text-lg font-bold text-slate-900 mb-2">{phase.title}</h3>
                <p className="text-sm text-slate-600">{phase.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### Type 7: CTA (slide 10) - Call to Action

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText, HeroImage } from '@/components'
import { motion } from 'framer-motion'
import { ArrowRight } from 'lucide-react'

export const Route = createFileRoute('/slide_10')({
  component: Slide10,
})

function Slide10() {
  const steps = ['Step One', 'Step Two', 'Step Three']

  return (
    <SlideWrapper className="bg-slate-900">
      <HeroImage query="business handshake future" title="" subtitle="" />
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/70 to-black/40" />
      <div className="relative z-10 h-full flex flex-col items-center justify-center px-12 text-center">
        <p className="text-sm font-bold tracking-widest uppercase text-red-500 border border-red-500/30 px-4 py-1 rounded-full mb-8">
          TAKE ACTION
        </p>
        <AnimatedText direction="up" delay={0.1} className="text-5xl lg:text-7xl font-black text-white mb-6">
          Start Your Journey
        </AnimatedText>
        <AnimatedText direction="up" delay={0.2} className="text-xl lg:text-2xl text-slate-300 font-light max-w-2xl mb-12">
          Contact us today for a personalized consultation
        </AnimatedText>
        <div className="grid grid-cols-3 gap-6 mb-12 max-w-3xl">
          {steps.map((step, i) => (
            <div key={i} className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
              <p className="text-3xl font-black text-white/30 mb-2">0{i + 1}</p>
              <p className="text-white">{step}</p>
            </div>
          ))}
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="bg-red-600 text-white px-10 py-4 text-lg font-bold uppercase tracking-wider rounded-full flex items-center gap-3 shadow-lg shadow-red-600/30"
        >
          Get Started <ArrowRight size={20} />
        </motion.button>
      </div>
    </SlideWrapper>
  )
}
```

---

## Output Instructions

Generate 10 TSX files using Write tool:
1. `src/routes/slide_1.tsx` - COVER type
2. `src/routes/slide_2.tsx` - HOOK type
3. `src/routes/slide_3.tsx` - SPLIT type (problem)
4. `src/routes/slide_4.tsx` - SPLIT type (insight)
5. `src/routes/slide_5.tsx` - SPLIT type (solution)
6. `src/routes/slide_6.tsx` - GRID type (product)
7. `src/routes/slide_7.tsx` - STATS type (proof)
8. `src/routes/slide_8.tsx` - TIMELINE type (roadmap)
9. `src/routes/slide_9.tsx` - SPLIT type (team)
10. `src/routes/slide_10.tsx` - CTA type

**Rules:**
- First line MUST be `import { createFileRoute } from '@tanstack/react-router'`
- Use ONLY components from templates above
- Use ONLY colors defined in Design System
- Fill in actual content from blueprint data
- Keep each file under 80 lines
