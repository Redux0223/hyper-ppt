# Charts Component Reference

## Available Charts

### SimpleLineChart
```tsx
import { SimpleLineChart } from '@/components'

<SimpleLineChart
  data={[
    { name: 'Q1', value: 100 },
    { name: 'Q2', value: 150 },
    { name: 'Q3', value: 180 },
    { name: 'Q4', value: 220 }
  ]}
  dataKey="value"
  color="blue"      // blue | purple | gold | green | red | orange | teal
  height={280}      // recommended: 250-300
  showGrid={true}
  showAxis={true}
/>
```

### SimpleBarChart
```tsx
import { SimpleBarChart } from '@/components'

<SimpleBarChart
  data={[{ name: 'Category A', value: 50 }, ...]}
  dataKey="value"
  color="blue"
  height={260}
  horizontal={false}  // true for ranking/comparison
/>
```

### SimpleAreaChart
```tsx
import { SimpleAreaChart } from '@/components'

<SimpleAreaChart
  data={[{ name: 'Jan', value: 100 }, ...]}
  dataKey="value"
  color="blue"
  height={280}
  gradient={true}   // gradient fill effect
/>
```

### SimplePieChart
```tsx
import { SimplePieChart } from '@/components'

<SimplePieChart
  data={[
    { name: 'Segment A', value: 40 },
    { name: 'Segment B', value: 30 },
    { name: 'Segment C', value: 30 }
  ]}
  colors={['blue', 'green', 'gold']}
  height={300}
  innerRadius={0}     // >0 for donut
  showLabels={true}
/>
```

### SimpleRadarChart
```tsx
import { SimpleRadarChart } from '@/components'

<SimpleRadarChart
  data={[
    { subject: 'Speed', value: 80 },
    { subject: 'Quality', value: 90 },
    { subject: 'Cost', value: 70 }
  ]}
  color="blue"
  height={300}
/>
```

---

## Metric Components

### MetricCard
```tsx
import { MetricCard } from '@/components'

<MetricCard
  label="Total Revenue"
  value="$127M"
  change={12.5}       // positive = green arrow
  color="blue"
  delay={0.2}
/>
```

### ProgressBar
```tsx
import { ProgressBar } from '@/components'

<ProgressBar
  value={75}
  max={100}
  color="blue"
  height={12}
  showLabel={true}
  label="Completion"
/>
```

### GaugeChart
```tsx
import { GaugeChart } from '@/components'

<GaugeChart
  value={85}
  max={100}
  color="blue"
  size={200}
  label="Performance Score"
/>
```

---

## Style A Guidelines

### Height Limits
- Standard: 250-300px
- Compact (two-column): 180-220px
- Never exceed 350px

### Color Usage
- Use `color` prop matching `accent_color`
- For multi-series, limit to 3-4 colors
- Prefer: blue, green, gold (high contrast)

### Dark Theme Compatibility
Charts auto-adapt tooltips. For custom styling:
```tsx
// Axis and grid are theme-aware by default
// If needed, override with:
<XAxis stroke="#94a3b8" />  // for dark theme
<CartesianGrid stroke="#334155" strokeDasharray="3 3" />
```

### Data Point Limits
- Line/Area: 6-12 points optimal
- Bar: 4-8 categories
- Pie: 3-5 segments max

### Emphasis
To highlight a data point:
```tsx
// Use annotation instead of many labels
<text x={...} y={...} className="text-lg font-bold fill-white">
  $127B by 2030
</text>
```
