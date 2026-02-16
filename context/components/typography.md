# Typography & Animation Reference

## Text Components

### AnimatedText
Wrap text for entrance animation:
```tsx
import { AnimatedText } from '@/components'

<AnimatedText delay={0.2}>
  <h1 className="text-5xl font-bold text-white">Title</h1>
</AnimatedText>
```

### AnimatedNumber
Counting animation for statistics:
```tsx
import { AnimatedNumber } from '@/components'

<AnimatedNumber
  value={127}
  suffix="B"
  prefix="$"
  className="text-7xl font-bold text-white"
  duration={1.5}
/>
```

### AnimatedNumberWheel
Slot-machine style number:
```tsx
import { AnimatedNumberWheel } from '@/components'

<AnimatedNumberWheel
  value={2024}
  className="text-6xl font-bold"
/>
```

### AnimatedList
Staggered list items:
```tsx
import { AnimatedList } from '@/components'

<AnimatedList
  items={['Point one', 'Point two', 'Point three']}
  className="space-y-4"
  itemClassName="text-lg text-slate-300"
  staggerDelay={0.1}
/>
```

---

## Typography Scale (Style A)

| Level | Class | Usage |
|-------|-------|-------|
| Hero | `text-6xl lg:text-7xl font-bold` | Cover titles, big stats |
| Title | `text-4xl lg:text-5xl font-bold` | Slide titles |
| Subtitle | `text-xl lg:text-2xl` | Supporting headlines |
| Body | `text-lg` | Paragraph text |
| Caption | `text-sm` | Labels, footnotes |

### Dark Theme Colors
```tsx
// Primary text
className="text-white"
className="text-slate-100"

// Secondary text
className="text-slate-400"

// Muted text
className="text-slate-500"
```

### Light Theme Colors
```tsx
// Primary text
className="text-slate-900"

// Secondary text
className="text-slate-600"

// Muted text
className="text-slate-500"
```

---

## Animation Patterns

### Basic Entrance
```tsx
import { motion } from 'framer-motion'

<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ delay: 0.2, duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
>
  Content
</motion.div>
```

### Staggered Children
```tsx
const container = {
  animate: { transition: { staggerChildren: 0.1 } }
}

const item = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 }
}

<motion.div variants={container} initial="initial" animate="animate">
  <motion.h1 variants={item}>Title</motion.h1>
  <motion.p variants={item}>Subtitle</motion.p>
  <motion.div variants={item}>Content</motion.div>
</motion.div>
```

---

## Style A Guidelines

### Hierarchy Rules
1. **ONE dominant text** (title) per slide
2. **Max 3 levels** of text size
3. **Max 2 font weights** (normal + bold)

### Spacing
```tsx
// Between title and subtitle
className="mt-4"

// Between sections
className="mt-8" or className="mt-12"

// Between list items
className="space-y-4"
```

### Animation Limits
- Max 6 animated elements per slide
- Use delays: 0, 0.1, 0.2, 0.3...
- Max total delay: 0.6s
- NO looping animations

### Big Number Pattern
```tsx
<div className="text-center">
  <AnimatedNumber
    value={127}
    suffix="B"
    prefix="$"
    className="text-8xl font-bold text-white"
  />
  <p className="text-xl text-slate-400 mt-4">
    Market Size by 2030
  </p>
</div>
```
