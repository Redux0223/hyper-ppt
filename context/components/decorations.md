# Decorations Component Reference

## ⚠️ Style A Budget Rules

Decorations are high-risk for visual clutter. Strict limits apply:

1. **Max 2 decorations per slide** (decor_budget_max)
2. **Low intensity by default** (opacity 0.2-0.4)
3. **Background role only** — never compete with content
4. **Subtle animation** — no attention-grabbing motion

---

## Available Components

### DeconLine
Animated decorative line:
```tsx
import { DeconLine } from '@/components'

<DeconLine
  position="top-right"    // top-left | top-right | bottom-left | bottom-right
  color="#3b82f6"
  opacity={0.3}
  length={200}
/>
```

### FloatingShape
Geometric background element:
```tsx
import { FloatingShape } from '@/components'

<FloatingShape
  shape="circle"          // circle | square | triangle
  size={120}
  color="#3b82f6"
  opacity={0.2}
  position={{ top: '10%', right: '5%' }}
  animate={true}          // subtle float
/>
```

### GradientOrb
Glowing orb effect:
```tsx
import { GradientOrb } from '@/components'

<GradientOrb
  color="#3b82f6"
  size={300}
  blur={80}
  opacity={0.3}
  position={{ top: '-10%', left: '-5%' }}
/>
```

### GeometricBackground
Pattern background:
```tsx
import { GeometricBackground } from '@/components'

<GeometricBackground
  pattern="grid"          // grid | dots | lines
  color="#334155"
  opacity={0.1}
  spacing={40}
/>
```

### BreakFrameBox
Framed content container:
```tsx
import { BreakFrameBox } from '@/components'

<BreakFrameBox
  borderColor="#3b82f6"
  className="p-8"
>
  <h2>Content inside frame</h2>
</BreakFrameBox>
```

---

## Style A Guidelines

### When to Use Decorations
✅ Cover slides (establish visual identity)
✅ CTA slides (add energy)
✅ Large whitespace areas (subtle fill)

### When NOT to Use
❌ Data/chart slides (distraction)
❌ Text-heavy slides (clutter)
❌ Already has strong hero visual

### Intensity Settings

| Context | Opacity | Size |
|---------|---------|------|
| Subtle background | 0.1-0.2 | Large (200-400px) |
| Accent element | 0.3-0.4 | Medium (100-200px) |
| **Never use** | >0.5 | Any |

### Position Strategy
Place decorations in corners or edges, never center:
```tsx
// ✅ Good positions
position={{ top: '-5%', right: '-5%' }}
position={{ bottom: '10%', left: '5%' }}

// ❌ Bad positions
position={{ top: '50%', left: '50%' }}  // Center competes
```

### Color Rules
- Use only `accent_color` from global_style
- Or use muted grays from theme
- Never introduce new colors

---

## Safe Patterns

### Subtle Corner Accent
```tsx
<div className="absolute top-0 right-0 -z-10">
  <GradientOrb
    color="#3b82f6"
    size={400}
    blur={100}
    opacity={0.2}
  />
</div>
```

### Background Grid
```tsx
<div className="absolute inset-0 -z-10">
  <GeometricBackground
    pattern="grid"
    color="#334155"
    opacity={0.05}
  />
</div>
```

### Paired Decorations (Max 2)
```tsx
{/* Top-right orb */}
<GradientOrb
  color="#3b82f6"
  size={300}
  opacity={0.15}
  position={{ top: '-10%', right: '-5%' }}
/>

{/* Bottom-left line */}
<DeconLine
  position="bottom-left"
  color="#3b82f6"
  opacity={0.2}
/>
```

---

## Anti-Patterns (Never Do)

```tsx
// ❌ Too many decorations
<>
  <FloatingShape />
  <FloatingShape />
  <GradientOrb />
  <DeconLine />
  <GeometricBackground />
</>

// ❌ High opacity
<GradientOrb opacity={0.8} />

// ❌ Center placement
<FloatingShape position={{ top: '50%', left: '50%' }} />

// ❌ Competing with content
<div className="relative">
  <GradientOrb size={500} opacity={0.6} />
  <h1>Title gets lost</h1>
</div>
```
