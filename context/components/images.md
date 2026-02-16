# Images Component Reference

## Available Components

### UnsplashImage
基础图片组件：
```tsx
import { UnsplashImage } from '@/components'

<UnsplashImage
  query="modern architecture cityscape"
  className="w-full h-64 rounded-xl"
  alt="City skyline"
  overlay={false}        // 可选：显示暗色遮罩
  overlayOpacity={0.3}   // 遮罩透明度 (0-1)
  blur={false}           // 可选：模糊效果
/>
```

### HeroImage
全宽 Hero 图片，自带文字叠加：
```tsx
import { HeroImage } from '@/components'

<HeroImage
  query="technology abstract"
  title="主标题"
  subtitle="副标题"
  align="center"         // 'left' | 'center' | 'right'
  overlayOpacity={0.4}
/>
```

### ImageContentSplit
图文分栏布局：
```tsx
import { ImageContentSplit } from '@/components'

<ImageContentSplit
  query="team collaboration"
  imagePosition="right"  // 'left' | 'right'
  className="h-full"
>
  <h2>Your Content Here</h2>
  <p>Description text...</p>
</ImageContentSplit>
```

### BackgroundImage
⚠️ **重要：正确使用方式**

全屏背景图片容器。组件**自动处理层级**，children 会自动显示在图片之上。

```tsx
import { BackgroundImage } from '@/components'

// ✅ 正确用法 - 不需要 relative z-10
<BackgroundImage
  query="dark abstract texture"
  overlayOpacity={0.6}   // 暗色遮罩透明度
  blur={false}           // 可选：模糊背景
>
  <div className="h-full flex flex-col justify-center px-16 py-16">
    <h1 className="text-[#FAFAFA] text-6xl font-bold">标题</h1>
    <p className="text-[#A1A1AA] text-xl mt-4">副标题</p>
  </div>
</BackgroundImage>

// ❌ 错误用法 - 不要添加 overlay={true} 或 relative z-10
<BackgroundImage query="..." overlay={true}>  {/* overlay 参数不存在 */}
  <div className="relative z-10">  {/* 不需要 z-10，组件自动处理 */}
    ...
  </div>
</BackgroundImage>
```

**BackgroundImage Props:**
| Prop | Type | Default | Description |
|------|------|---------|-------------|
| query | string | required | 图片搜索关键词 |
| children | ReactNode | required | 叠加在图片上的内容 |
| overlayOpacity | number | 0.5 | 暗色遮罩透明度 (0-1) |
| blur | boolean | false | 是否模糊背景 |
| className | string | '' | 容器额外样式 |

### ImageGrid
多图网格：
```tsx
import { ImageGrid } from '@/components'

<ImageGrid
  queries={["office", "meeting", "presentation"]}
  columns={3}           // 2 | 3 | 4
  gap={4}               // 间距
  captions={["办公室", "会议", "演示"]}  // 可选标题
/>
```

### ImageCard
带标题的图片卡片：
```tsx
import { ImageCard } from '@/components'

<ImageCard
  query="portrait professional"
  title="John Doe"
  description="CEO & Founder"
  className="w-64"
/>
```

---

## Style A Guidelines

### Query Best Practices
```tsx
// ✅ Good queries (specific, visual, English)
query="futuristic city night neon"
query="minimal office workspace white"
query="abstract geometric blue dark"
query="smart home interior ambient lighting"

// ❌ Bad queries (vague, conceptual)
query="success"
query="growth"
query="innovation"
```

### Size Recommendations
| Usage | Height | Notes |
|-------|--------|-------|
| Hero (cover) | h-full | 全屏背景 |
| Two-column | h-64 to h-80 | 与文字平衡 |
| Grid item | h-48 to h-56 | 紧凑布局 |
| Background | h-full | 配合 overlay |

### Overlay Usage
为了确保文字可读性：
```tsx
// Dark mode 推荐
<BackgroundImage query="abstract dark" overlayOpacity={0.6}>
  <h1 className="text-[#FAFAFA]">可读的标题</h1>
  <p className="text-[#A1A1AA]">副标题</p>
</BackgroundImage>
```

### Rounded Corners
统一圆角：
```tsx
className="rounded-xl"   // 标准
className="rounded-2xl"  // 大卡片
className="rounded-lg"   // 小元素
```

### Loading States
组件内置骨架屏加载效果，无需额外处理。

---

## Common Patterns

### Cover Slide (封面页)
```tsx
<SlideWrapper className="h-full w-full bg-[#09090B] relative overflow-hidden">
  <BackgroundImage query="abstract dark technology" overlayOpacity={0.65}>
    <div className="h-full flex flex-col justify-center px-16 lg:px-20 py-16">
      <motion.h1
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-6xl lg:text-7xl font-bold text-[#FAFAFA]"
      >
        主标题
      </motion.h1>
      <motion.p
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="text-xl text-[#A1A1AA] mt-6"
      >
        副标题
      </motion.p>
    </div>
  </BackgroundImage>
</SlideWrapper>
```

### Two-Column with Image
```tsx
<div className="grid grid-cols-2 gap-12 h-full items-center px-16 lg:px-20">
  <div>
    <h2 className="text-4xl font-bold text-[#FAFAFA]">内容标题</h2>
    <p className="text-[#A1A1AA] mt-4">描述文字</p>
  </div>
  <UnsplashImage
    query="relevant image"
    className="w-full h-80 rounded-xl"
  />
</div>
```

---

## ⚠️ 常见错误

### 1. BackgroundImage 使用错误
```tsx
// ❌ 错误：overlay 参数不存在
<BackgroundImage overlay={true} overlayOpacity={0.5}>

// ✅ 正确：只用 overlayOpacity
<BackgroundImage overlayOpacity={0.5}>
```

### 2. 不必要的 z-index
```tsx
// ❌ 错误：BackgroundImage 已自动处理层级
<BackgroundImage query="...">
  <div className="relative z-10">...</div>
</BackgroundImage>

// ✅ 正确：直接写内容
<BackgroundImage query="...">
  <div className="h-full flex ...">...</div>
</BackgroundImage>
```

### 3. 浅色骨架屏
组件已更新为深色骨架屏，适配 dark mode。无需额外处理。
