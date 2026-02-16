# PPT Template 1: Luminex 商务风格

> 基于 Luminex International 设计规范，适用于 B2B 商务演示、产品发布会、企业介绍等场景

---

## 核心设计原则

**一句话总结：专业、克制、高端 —— 像顶级咨询公司的提案，不像廉价模板**

### 视觉基调
- 白色/浅灰主背景 + 红色强调色
- 玻璃态卡片 (glass-panel)
- 大字体层级对比
- 充足留白

---

## 色彩系统

```typescript
// 主色
const colors = {
  primary: '#D32F2F',     // 品牌红 - 用于强调、按钮、边框
  black: '#111111',       // 主黑 - 用于 CTA 背景
  white: '#FFFFFF',       // 主白 - 默认背景
  slate50: '#F8FAFC',     // 浅灰 - 备选背景
}

// Tailwind 使用
// 强调色: text-red-600, bg-red-600, border-red-600
// 正文色: text-slate-900, text-slate-700, text-slate-600
// 弱文字: text-slate-400, text-slate-500
```

### 场景用色

| 页面类型 | 背景 | 文字 | 强调 |
|:---|:---|:---|:---|
| 默认页 | bg-white / bg-slate-50 | text-slate-900 | text-red-600 |
| Hero 封面 | bg-black + 图片 | text-white | text-red-500 |
| Section 章节 | bg-red-600 | text-white | - |
| CTA 结尾 | bg-slate-900 | text-white | text-red-500 |

---

## 字体层级

```typescript
// 超大标题 (Hero)
className="text-6xl lg:text-8xl font-black text-slate-900 leading-tight"

// 章节标题
className="text-5xl lg:text-7xl font-bold text-slate-900 leading-tight"

// 页面标题
className="text-3xl lg:text-5xl font-bold text-slate-900"

// 副标题
className="text-xl lg:text-2xl font-light text-slate-600"

// 正文
className="text-lg text-slate-700 leading-relaxed"

// 列表项
className="text-lg text-slate-800"

// KPI 数字
className="text-4xl lg:text-6xl font-black text-red-600"

// KPI 标签
className="text-sm uppercase tracking-wider text-slate-500"

// 分类标签
className="text-sm font-bold tracking-widest uppercase text-red-600"
```

---

## 间距系统

```typescript
// 页面容器
<div className="h-full px-12 lg:px-20 py-12 lg:py-16">

// 内容最大宽度
<div className="max-w-6xl mx-auto">

// 区块间距
<div className="space-y-8 lg:space-y-12">

// 网格间距
<div className="grid gap-6 lg:gap-8">

// 底部留白 (为导航栏)
<div className="pb-20">
```

---

## 7 种页面类型模板

### 1. TITLE - 封面页 (Hero 变体)

```tsx
function SlideCover() {
  return (
    <SlideWrapper className="bg-slate-900">
      {/* 背景图 */}
      <HeroImage
        query="business technology abstract"
        title=""
        subtitle=""
      />

      {/* 遮罩 */}
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/50 to-black/30" />

      {/* 内容 */}
      <div className="relative z-10 h-full flex flex-col items-center justify-center px-12 text-center">

        {/* 红色分隔线 */}
        <div className="w-24 h-1 bg-red-600 mb-8" />

        {/* 分类标签 */}
        <p className="text-sm font-bold tracking-widest uppercase text-red-500 mb-6">
          分类标签
        </p>

        {/* 主标题 */}
        <AnimatedText direction="up" delay={0.1} className="text-5xl lg:text-7xl font-black text-white leading-tight mb-6">
          主标题文案
        </AnimatedText>

        {/* 副标题 */}
        <AnimatedText direction="up" delay={0.2} className="text-xl lg:text-2xl text-white/80 font-light max-w-3xl">
          副标题说明文案，简洁有力
        </AnimatedText>
      </div>
    </SlideWrapper>
  )
}
```

### 2. TITLE - 章节页 (Section 变体)

```tsx
function SlideSection() {
  return (
    <SlideWrapper className="bg-red-600">
      {/* 斜切装饰背景 */}
      <div className="absolute top-0 right-0 w-2/3 h-full bg-black/10 skew-x-12 translate-x-1/4" />

      {/* 大水印编号 */}
      <p className="absolute -top-16 -left-8 text-[16rem] font-black text-white/10 select-none">
        01
      </p>

      {/* 内容 */}
      <div className="relative z-10 h-full flex flex-col justify-center px-12 lg:px-20 pt-24">

        {/* 白色分隔线 */}
        <div className="w-24 h-1.5 bg-white mb-8" />

        {/* 主标题 */}
        <AnimatedText direction="up" delay={0.1} className="text-5xl lg:text-8xl font-black text-white leading-none mb-6">
          章节标题
        </AnimatedText>

        {/* 副标题 */}
        <AnimatedText direction="up" delay={0.2} className="text-xl lg:text-3xl text-white/90 font-light max-w-3xl">
          章节说明文案
        </AnimatedText>
      </div>
    </SlideWrapper>
  )
}
```

### 3. SPLIT - 左文右图分栏页

```tsx
function SlideSplit() {
  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-12 lg:px-20 py-12 flex items-center">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-16 max-w-6xl mx-auto w-full">

          {/* 左侧：文字区 */}
          <div className="flex flex-col justify-center space-y-6">

            {/* 分类标签 */}
            <p className="text-sm font-bold tracking-widest uppercase text-red-600">
              分类标签
            </p>

            {/* 标题 */}
            <AnimatedText direction="up" delay={0.1} className="text-3xl lg:text-4xl font-bold text-slate-900">
              页面标题
            </AnimatedText>

            {/* 副标题 */}
            <p className="text-lg text-slate-600 font-light">
              副标题说明
            </p>

            {/* 正文 (带左边框) */}
            <p className="text-lg text-slate-700 leading-relaxed border-l-4 border-red-600 pl-6">
              正文内容，详细描述产品、服务或案例的具体信息。
            </p>

            {/* 要点列表 */}
            <ul className="space-y-3">
              {['要点一：简短描述', '要点二：简短描述', '要点三：简短描述'].map((item, i) => (
                <li key={i} className="flex items-start gap-3">
                  <div className="w-6 h-6 rounded-full bg-red-100 text-red-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Check size={14} strokeWidth={3} />
                  </div>
                  <span className="text-lg text-slate-800">{item}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* 右侧：图片区 */}
          <div className="flex items-center justify-center">
            <ImageContentSplit query="business technology" imagePosition="right">
              <div /> {/* 占位 */}
            </ImageContentSplit>
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### 4. GRID - 卡片网格页

```tsx
function SlideGrid() {
  const items = [
    { icon: Target, title: '功能一', desc: '功能描述文案' },
    { icon: Zap, title: '功能二', desc: '功能描述文案' },
    { icon: Users, title: '功能三', desc: '功能描述文案' },
    { icon: Globe, title: '功能四', desc: '功能描述文案' },
  ]

  return (
    <SlideWrapper className="bg-slate-50">
      <div className="h-full px-12 lg:px-20 py-12 flex flex-col justify-center">
        <div className="max-w-5xl mx-auto w-full">

          {/* 标题区 */}
          <div className="text-center mb-12">
            <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">分类标签</p>
            <AnimatedText direction="up" className="text-3xl lg:text-5xl font-bold text-slate-900 mb-4">
              页面标题
            </AnimatedText>
            <p className="text-lg text-slate-600">副标题说明</p>
          </div>

          {/* 卡片网格 */}
          <div className="grid grid-cols-2 gap-6">
            {items.map((item, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + i * 0.1 }}
                className="bg-white/70 backdrop-blur-sm border border-white/50 rounded-2xl p-8 hover:bg-white hover:shadow-lg transition-all"
              >
                {/* 图标 */}
                <div className="w-12 h-12 bg-slate-100 rounded-xl flex items-center justify-center mb-4">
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

### 5. STATS - 数据展示页

```tsx
function SlideStats() {
  const stats = [
    { label: '指标一', value: '85%', sub: '说明文字' },
    { label: '指标二', value: '10x', sub: '说明文字' },
    { label: '指标三', value: '500+', sub: '说明文字' },
  ]

  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-12 lg:px-20 py-12 flex items-center">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 max-w-6xl mx-auto w-full">

          {/* 左侧：文字 + 数据卡片 */}
          <div className="flex flex-col justify-center space-y-8">

            {/* 标题区 */}
            <div>
              <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">分类标签</p>
              <AnimatedText direction="up" className="text-3xl lg:text-4xl font-bold text-slate-900 mb-4">
                页面标题
              </AnimatedText>
              <p className="text-lg text-slate-600 border-l-4 border-red-600 pl-6">
                正文描述内容
              </p>
            </div>

            {/* 数据卡片 */}
            <div className="grid grid-cols-3 gap-4">
              {stats.map((stat, i) => (
                <div key={i} className="bg-slate-50 rounded-xl p-4">
                  <p className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">{stat.label}</p>
                  <p className="text-2xl lg:text-3xl font-black text-red-600 mb-1">
                    <AnimatedNumber value={parseInt(stat.value) || 0} suffix={stat.value.replace(/\d+/, '')} delay={0.2 + i * 0.1} />
                  </p>
                  <p className="text-sm text-slate-600">{stat.sub}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 右侧：图表 */}
          <div className="flex items-center justify-center">
            <div className="w-full bg-slate-50 rounded-2xl p-8">
              <SimpleBarChart
                data={[
                  { name: '项目A', value: 80 },
                  { name: '项目B', value: 65 },
                  { name: '项目C', value: 90 },
                  { name: '项目D', value: 45 },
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

### 6. TABLE - 表格对比页

```tsx
function SlideTable() {
  const columns = ['对比项', '方案A', '方案B', '方案C']
  const rows = [
    ['特性一', '✓', '✓', '✗'],
    ['特性二', '✓', '✗', '✓'],
    ['特性三', '✓', '✓', '✓'],
  ]

  return (
    <SlideWrapper className="bg-slate-50">
      <div className="h-full px-12 lg:px-20 py-12 flex flex-col justify-center">
        <div className="max-w-5xl mx-auto w-full">

          {/* 标题区 */}
          <div className="text-center mb-8">
            <p className="text-sm font-bold tracking-widest uppercase text-red-600 mb-4">分类标签</p>
            <AnimatedText direction="up" className="text-3xl lg:text-4xl font-bold text-slate-900 mb-4">
              对比分析
            </AnimatedText>
          </div>

          {/* 表格 */}
          <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
            <table className="w-full">
              <thead>
                <tr className="bg-slate-100">
                  {columns.map((col, i) => (
                    <th key={i} className={`p-4 text-left font-bold text-slate-800 ${i === 1 ? 'bg-red-600 text-white' : ''}`}>
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((row, rIdx) => (
                  <tr key={rIdx} className="border-t border-slate-100">
                    {row.map((cell, cIdx) => (
                      <td key={cIdx} className={`p-4 ${cIdx === 0 ? 'font-bold text-slate-900' : 'text-center'} ${cIdx === 1 ? 'bg-red-50' : ''}`}>
                        {cell === '✓' ? <Check className="w-5 h-5 text-red-600 mx-auto" /> :
                         cell === '✗' ? <X className="w-5 h-5 text-slate-300 mx-auto" /> : cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </SlideWrapper>
  )
}
```

### 7. CTA - 行动召唤页

```tsx
function SlideCTA() {
  return (
    <SlideWrapper className="bg-slate-900">
      <div className="h-full flex flex-col items-center justify-center px-12 text-center">

        {/* 标签 */}
        <p className="text-sm font-bold tracking-widest uppercase text-red-500 border border-red-500/30 px-4 py-1 rounded-full mb-8">
          即刻行动
        </p>

        {/* 主标题 */}
        <AnimatedText direction="up" delay={0.1} className="text-5xl lg:text-7xl font-black text-white mb-6">
          开启您的旅程
        </AnimatedText>

        {/* 副标题 */}
        <AnimatedText direction="up" delay={0.2} className="text-xl lg:text-2xl text-slate-300 font-light max-w-2xl mb-12">
          立即联系我们，获取专属解决方案
        </AnimatedText>

        {/* 步骤卡片 */}
        <div className="grid grid-cols-3 gap-6 mb-12 max-w-4xl">
          {['第一步：咨询了解', '第二步：方案定制', '第三步：落地执行'].map((step, i) => (
            <div key={i} className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6 text-left">
              <p className="text-3xl font-black text-white/30 mb-2">0{i + 1}</p>
              <p className="text-white">{step.split('：')[1]}</p>
            </div>
          ))}
        </div>

        {/* CTA 按钮 */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="bg-red-600 text-white px-10 py-4 text-lg font-bold uppercase tracking-wider rounded-full flex items-center gap-3 shadow-lg shadow-red-600/30"
        >
          立即预约咨询 <ArrowRight size={20} />
        </motion.button>
      </div>
    </SlideWrapper>
  )
}
```

---

## 动画规范

### 入场动画
```typescript
// 容器：子元素错开
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.1, delayChildren: 0.1 }
  }
}

// 单元素：从下淡入
const itemVariants = {
  hidden: { y: 20, opacity: 0 },
  visible: { y: 0, opacity: 1, transition: { duration: 0.4, ease: 'easeOut' } }
}

// 图片：缩放淡入
const imageVariants = {
  hidden: { scale: 0.95, opacity: 0 },
  visible: { scale: 1, opacity: 1, transition: { duration: 0.6, ease: 'easeOut' } }
}
```

### 禁止的动画
- ❌ repeat: Infinity (循环动画)
- ❌ 旋转动画
- ❌ 大幅缩放
- ❌ 闪烁/呼吸动画

---

## 玻璃态效果

```css
/* 亮色玻璃面板 */
.glass-panel {
  @apply bg-white/70 backdrop-blur-sm border border-white/50 shadow-lg;
}

/* Tailwind 写法 */
className="bg-white/70 backdrop-blur-sm border border-white/50 rounded-2xl shadow-lg"
```

---

## 质量检查清单

生成每页前确认：
- [ ] 背景是 bg-white / bg-slate-50 / bg-red-600 / bg-slate-900？
- [ ] 强调色只用 red-600 系列？
- [ ] 没有装饰组件 (GradientOrb 等)？
- [ ] 没有循环动画？
- [ ] 字体层级清晰？
- [ ] 间距充足，留白合理？
- [ ] 代码简洁，不超过 80 行？

---

## 组件导入参考

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText, AnimatedNumber, AnimatedList } from '@/components'
import { SimpleBarChart, SimpleLineChart, SimplePieChart } from '@/components'
import { HeroImage, ImageContentSplit } from '@/components'
import { motion } from 'framer-motion'
import { Check, X, ArrowRight, Target, Zap, Users, Globe } from 'lucide-react'
```

---

*模板版本：v1.0 | 风格：Luminex 商务风*
