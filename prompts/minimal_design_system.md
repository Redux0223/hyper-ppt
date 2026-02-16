# Minimal PPT Design System v2.0

## 核心原则：Less is More

**一句话总结：干净、克制、专业 —— 像 Apple Keynote，不像节日贺卡**

---

## 绝对禁止清单 (违反任何一条 = 失败)

### 装饰禁令
- ❌ GradientOrb - 禁止使用
- ❌ FloatingShape - 禁止使用
- ❌ 浮动粒子动画 - 禁止使用
- ❌ 装饰性线条 (decorative lines) - 禁止使用
- ❌ 网格背景 (grid pattern) - 禁止使用
- ❌ 渐变遮罩超过2层 - 禁止使用

### 动画禁令
- ❌ 循环动画 (repeat: Infinity) - 除图表外禁止
- ❌ 呼吸动画 (opacity pulse) - 禁止使用
- ❌ 旋转动画 (rotate) - 禁止使用
- ❌ 超过5个独立动画元素 - 禁止使用
- ❌ 动画时长超过0.8s - 禁止使用

### 布局禁令
- ❌ 超过2种强调色 - 禁止使用
- ❌ 黑色背景 (bg-black) - 禁止使用，改用 bg-white 或 bg-slate-50
- ❌ 内联 style={{ color: '#xxx' }} - 禁止使用，用 Tailwind class

---

## 允许使用的组件 (白名单)

### 必须使用
- SlideWrapper (className="bg-white" 或 "bg-slate-50")
- AnimatedText (direction="fade" 或 "up", delay≤0.5s)

### 可选使用 (每页最多选2个)
- AnimatedNumber (用于关键KPI)
- AnimatedList (用于要点列表)
- SimpleBarChart / SimpleLineChart / SimplePieChart (每页最多1个图表)
- HeroImage (仅封面页和CTA页)
- Model3DShowcase (仅产品页)

### 禁止使用
- GradientOrb
- FloatingShape
- DeconLine
- GeometricBackground
- Floating3DShapes
- Scene3DDeco

---

## 配色系统 (固定)

```
背景：bg-white 或 bg-slate-50
主文字：text-slate-900
次文字：text-slate-600
强调色：text-blue-600 (唯一强调色)
数据色：text-emerald-600 (仅用于正向数据)
```

**禁止使用：** 橙色、金色、紫色、渐变色

---

## 10种页面类型的固定布局

### 1. cover (封面)
```
布局：居中单焦点
结构：
  - 主标题 text-7xl font-black 居中
  - 副标题 text-2xl text-slate-600 居中
  - 无装饰、无背景图
动画：仅标题 fade-in，delay=0
```

### 2. hook (钩子)
```
布局：居中单焦点
结构：
  - 一个大数字 text-9xl font-black text-blue-600 居中
  - 数字标签 text-xl text-slate-600
  - 一句话说明 text-2xl
动画：数字 count-up
```

### 3. problem (痛点)
```
布局：上下两部分
结构：
  - 上：标题 + 一句话描述
  - 下：横向 SimpleBarChart (高度160px)
动画：标题 fade，图表 bar-grow
```

### 4. insight (洞察)
```
布局：左右分栏 (6:4)
结构：
  - 左：大标题 + 3个要点 (AnimatedList)
  - 右：SimplePieChart (高度200px)
动画：列表 stagger
```

### 5. solution (方案)
```
布局：三列等宽
结构：
  - 标题横跨顶部
  - 3个解决方案卡片，每个仅含：图标 + 标题 + 一句话
动画：三列 stagger 进入
```

### 6. product (产品)
```
布局：左右分栏 (5:5)
结构：
  - 左：3-4个功能点 (纯文字列表)
  - 右：Model3DShowcase (若蓝图有3d_element)
动画：无循环动画
```

### 7. proof (证据)
```
布局：横向3-4个KPI
结构：
  - 标题居中顶部
  - 3-4个 AnimatedNumber 横排
动画：数字 count-up，stagger
```

### 8. roadmap (路线图)
```
布局：横向时间线
结构：
  - 4个节点横排
  - 每个节点：时间 + 标题 + 一句话
  - 节点间用细线连接
动画：从左到右 stagger
```

### 9. team (团队)
```
布局：横向2-3人
结构：
  - 每人：圆形占位图 + 姓名 + 职位
  - 无详细介绍
动画：fade-in
```

### 10. cta (行动号召)
```
布局：居中单焦点
结构：
  - 一句话号召 text-5xl
  - 一个按钮样式的联系方式
  - 无背景图
动画：fade-in
```

---

## 代码模板

每个 slide 必须遵循此精简结构：

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper, AnimatedText } from '@/components'

export const Route = createFileRoute('/slide_X')({
  component: SlideX,
})

function SlideX() {
  return (
    <SlideWrapper className="bg-white">
      <div className="h-full px-20 py-16 flex flex-col justify-center">
        {/* 内容区 - 保持简洁 */}
      </div>
    </SlideWrapper>
  )
}
```

---

## 质量检查清单

生成每页后自检：
1. [ ] 背景是纯白或浅灰？
2. [ ] 装饰元素为0？
3. [ ] 循环动画为0？
4. [ ] 强调色只有蓝色？
5. [ ] 元素总数≤10个？
6. [ ] 代码行数≤80行？

**任何一项不通过 = 重新生成**
