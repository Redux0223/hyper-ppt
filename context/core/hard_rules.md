# Hard Rules — Non-Negotiable

These rules apply to ALL slides. Violation = unusable output.

---

## Structure

0. **TanStack Router Format Required**
   ```tsx
   // ✅ Correct - export Route with createFileRoute
   import { createFileRoute } from '@tanstack/react-router'

   function SlideX() { return <SlideWrapper>...</SlideWrapper> }

   export const Route = createFileRoute('/slide_X')({
     component: SlideX,
   })

   // ❌ Wrong - only default export
   export default function SlideX() { ... }
   ```

1. **SlideWrapper Required**
   ```tsx
   // ✅ Correct - with slideIndex for per-slide theming
   <SlideWrapper slideIndex={3}>
     <div className="h-full px-16 lg:px-20 py-16">
       <h1 className="text-theme-primary">Title</h1>
     </div>
   </SlideWrapper>

   // ❌ Wrong - no wrapper
   <div className="h-full w-full">
   ```

2. **Large Margins Only**
   ```tsx
   // ✅ Correct
   className="px-16 lg:px-20 py-16"

   // ❌ Wrong - too small
   className="px-8 py-8"
   className="px-12 py-12"
   ```

3. **One Visual Anchor**
   - Every slide has exactly ONE dominant element
   - Choose: chart OR image OR big_number OR 3d
   - Never multiple competing anchors

---

## Textured Background（纹理背景）

**SlideWrapper 默认带有微妙网格纹理，永远不会出现纯黑色背景。**

3.5. **纹理自动启用**
   ```tsx
   // ✅ Correct - 使用 slideIndex 和默认纹理
   <SlideWrapper slideIndex={3}>

   // ✅ Correct - 指定纹理类型
   <SlideWrapper slideIndex={3} texture="noise">
   <SlideWrapper slideIndex={3} texture="dots">

   // ❌ Forbidden - 禁止禁用纹理
   <SlideWrapper texture="none">
   ```

   **可用纹理类型:**
   | 类型 | 描述 | 适用场景 |
   |:---|:---|:---|
   | `grid` | 60px 网格线 (默认) | 科技、数据类 |
   | `noise` | SVG 噪点纹理 | 高端、编辑风格 |
   | `dots` | 20px 圆点 | 现代、活泼 |

---

## BackgroundImage Component

4. **BackgroundImage 自动处理层级**
   ```tsx
   // ✅ Correct - children 自动显示在图片之上
   <BackgroundImage query="abstract dark" overlayOpacity={0.6}>
     <div className="h-full flex flex-col justify-center px-16 py-16">
       <h1>标题</h1>
     </div>
   </BackgroundImage>

   // ❌ Wrong - 不要添加 relative z-10
   <BackgroundImage query="...">
     <div className="relative z-10">...</div>
   </BackgroundImage>

   // ❌ Wrong - overlay 参数不存在
   <BackgroundImage overlay={true} overlayOpacity={0.5}>
   ```

5. **BackgroundImage Props**
   - `query` (required): 图片搜索词
   - `overlayOpacity`: 遮罩透明度 (0-1), 默认 0.5
   - `blur`: 模糊效果 (boolean)
   - `className`: 额外样式
   - **注意**: 没有 `overlay` 参数，遮罩始终启用

---

## 3D Components

6. **Themed3DScene 有效 theme 值**
   ```tsx
   // ✅ Valid theme values ONLY
   theme="ev-car"           // 电动车
   theme="tech-product"     // 科技产品 (MacBook)
   theme="smart-office"     // 智能办公
   theme="industrial"       // 工业制造
   theme="mobile-device"    // 移动设备 (iPhone)

   // ❌ Invalid - 会导致错误
   theme="tech"             // 使用 'tech-product'
   theme="office"           // 使用 'smart-office'
   theme="car"              // 使用 'ev-car'
   theme="phone"            // 使用 'mobile-device'
   ```

---

## Typography

7. **Maximum 3 Levels**
   - Title (largest)
   - Subtitle OR Body (medium)
   - Caption (smallest, optional)

8. **Title Dominance**
   ```tsx
   // ✅ Title is largest
   <h1 className="text-5xl font-bold">Title</h1>
   <p className="text-xl">Subtitle</p>

   // ❌ Subtitle competes
   <h1 className="text-3xl">Title</h1>
   <p className="text-2xl font-bold">Subtitle</p>
   ```

9. **Two Weights Maximum**
   - Use: normal + bold
   - Or: medium + semibold
   - Never: light + medium + bold + black

---

## Colors (Token Classes 强制)

10. **必须使用 Token Classes**
    ```tsx
    // ✅ 正确 - 使用 Token Classes
    className="bg-theme-base text-theme-primary"
    className="text-theme-secondary"   // secondary text
    className="text-accent-primary"    // accent

    // ❌ 禁止 - 硬编码颜色值
    className="bg-[#09090B] text-[#FAFAFA]"
    className="text-[#A1A1AA]"
    className="text-[#3b82f6]"

    // ❌ 禁止 - Tailwind 默认色
    className="bg-slate-900 text-white"
    ```

    **可用 Token Classes:**
    | 用途 | Token Class |
    |:---|:---|
    | 主背景 | `bg-theme-base` |
    | 卡片背景 | `bg-theme-raised` |
    | 悬浮背景 | `bg-theme-elevated` |
    | 主文字 | `text-theme-primary` |
    | 次文字 | `text-theme-secondary` |
    | 辅助文字 | `text-theme-muted` |
    | 强调色 | `text-accent-primary` |
    | 强调背景 | `bg-accent-primary` |
    | 强调边框 | `border-accent-primary` |

    **其他强调色:**
    `text-accent-blue`, `text-accent-emerald`, `text-accent-amber`,
    `text-accent-coral`, `text-accent-violet`, `text-accent-cyan`, `text-accent-rose`

11. **High Contrast (自动保证)**
    ```tsx
    // ✅ Token Classes 自动保证对比度
    <h1 className="text-theme-primary">标题</h1>
    <p className="text-theme-secondary">内容</p>

    // ❌ 禁止手动调低对比度
    className="text-theme-muted" // 仅用于辅助信息，不用于主内容
    ```

---

## Forbidden

12. **No Text Backgrounds**
    ```tsx
    // ❌ Forbidden
    <div className="bg-white/80 p-4">
      <p>Text with background</p>
    </div>

    // ✅ Allowed - text directly on slide
    <p className="text-theme-primary">Direct text</p>
    ```

13. **No Looping Animations**
    ```tsx
    // ❌ Forbidden
    animate={{ rotate: 360 }}
    transition={{ repeat: Infinity }}

    // ✅ Allowed - entrance only
    initial={{ opacity: 0 }}
    animate={{ opacity: 1 }}
    ```

14. **Budget Limits**
    - Decorations ≤ decor_budget_max
    - Animated elements ≤ motion_budget_max
    - Colors ≤ color_budget_total

---

## Code Quality

15. **Imports First**
    ```tsx
    // ✅ Correct order - TanStack Router import must be FIRST
    import { createFileRoute } from '@tanstack/react-router'
    import { motion } from 'framer-motion'
    import { SlideWrapper } from '@/components'

    function SlideX() {
      return <SlideWrapper>...</SlideWrapper>
    }

    export const Route = createFileRoute('/slide_X')({
      component: SlideX,
    })
    ```

16. **No Default Export**
    ```tsx
    // ❌ Forbidden - conflicts with TanStack Router
    export default function SlideX() { ... }

    // ✅ Required - use named Route export
    export const Route = createFileRoute('/slide_X')({
      component: SlideX,
    })
    ```

17. **No lucide-react Route Import**
    ```tsx
    // ❌ Forbidden - naming conflict
    import { Route } from 'lucide-react'

    // ✅ Use alternative icon name
    import { Navigation, MapPin } from 'lucide-react'
    ```
