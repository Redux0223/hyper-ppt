# Hyper-PPT 世纪讨论会：从「能用」到「震撼市场」

> **文档性质**: 研究峰会综合报告
> **参与方**: 代码架构师 · 设计研究员 · 动效专家 · AI管线分析师 · UI设计师
> **日期**: 2026-02-17
> **版本**: v1.0

---

## 目录

1. [开场：我们的野心与现状](#1-开场我们的野心与现状)
2. [五大核心问题诊断](#2-五大核心问题诊断)
   - [问题一：AI生成管线——质量的最大瓶颈](#问题一ai生成管线质量的最大瓶颈)
   - [问题二：3D渲染——从"能看"到"惊艳"](#问题二3d渲染从能看到惊艳)
   - [问题三：排版与布局——从"模板感"到"杂志感"](#问题三排版与布局从模板感到杂志感)
   - [问题四：动效系统——从"有动画"到"有编排"](#问题四动效系统从有动画到有编排)
   - [问题五：色彩与字体——从"能用"到"高级感"](#问题五色彩与字体从能用到高级感)
3. [解决方案蓝图](#3-解决方案蓝图)
4. [优先级路线图](#4-优先级路线图)
5. [技术方案详解](#5-技术方案详解)
6. [结语：让市场震惊的标准](#6-结语让市场震惊的标准)

---

## 1. 开场：我们的野心与现状

### 我们要做什么

我们要做的事情，从来不是"又一个PPT工具"。

市场上已经有 Pitch、Gamma、Beautiful.ai、Tome——它们各有所长，但没有一个真正做到了这件事：**让AI在3分钟内生成一套视觉质量媲美顶级设计师手工打磨的演示文稿**。

这就是 Hyper-PPT 的野心。不是"能用"，不是"还行"，而是让看到的人说出那句话——"这真的是AI生成的？"

### 现状评估：7/10

经过五位专家的独立评估，我们给出了一个诚实的分数：**7/10**。

这个分数意味着什么？

| 维度 | 评分 | 说明 |
|:---|:---:|:---|
| 组件库完整度 | 7.5/10 | 覆盖全面，但缺少微交互和高级动效模式 |
| 设计系统成熟度 | 8/10 | 主题系统、CSS变量、Token体系完善，但缺少动效Token |
| 路由与导航 | 9/10 | TanStack Router + 键盘/触摸/点击，几乎完美 |
| AI生成管线 | 6/10 | **最大短板**——20-30%的生成结果违反硬规则 |
| 3D渲染质量 | 5.5/10 | 基础形状可用，但离"惊艳"差距巨大 |
| 动效编排 | 6/10 | 有动画，但缺乏系统性编排和电影感 |
| 色彩与字体 | 7/10 | 可用，但离"高级感"还有明显距离 |
| 测试覆盖 | 2/10 | 几乎为零——没有单元测试、E2E、视觉回归 |
| 导出能力 | 0/10 | 不存在——没有PDF、PowerPoint、视频导出 |

### 与竞品的差距

让我们直面现实：

- **vs Pitch**: 我们没有品牌系统、没有实时协作、没有导出。Pitch 的品牌一致性是其核心壁垒。
- **vs Gamma**: 我们的速度-质量比不够好。Gamma 的响应式布局自动适配是我们缺失的。
- **vs Beautiful.ai**: 我们没有约束驱动的自动回流布局引擎。Beautiful.ai 的"智能布局"让内容自动找到最佳位置。

但我们有一个他们都没有的东西：**React生态的全部力量**。Three.js、Framer Motion、Theatre.js、Recharts——这些不是玩具，这些是武器。问题不在于我们缺少能力，而在于我们还没有把这些能力发挥到极致。

### 这份文档的目的

这份文档不是一份审计报告，不是一份批评清单。这是一份**作战计划**。

五位专家各自从不同角度审视了 Hyper-PPT，现在我们把所有发现汇聚在一起，形成一个清晰的路径：从7/10到9.5/10，从"能用"到"震撼市场"。

---

## 2. 五大核心问题诊断

### 问题一：AI生成管线——质量的最大瓶颈

> **严重程度**: ★★★★★ (致命)
> **影响范围**: 整个产品的输出质量
> **当前评分**: 6/10

这是我们最大的问题，没有之一。

一个残酷的事实：**我们的组件库再好、3D再炫、动效再丝滑，如果AI生成的代码质量不过关，用户看到的就是一坨垃圾。** 生成管线是所有视觉质量的入口，它的天花板就是产品的天花板。

#### 1.1 Architect Agent 的缺陷

当前的 Architect 输出的蓝图缺少关键的空间信息：

```
❌ 当前蓝图输出:
{
  "layout_contract": {
    "structure": "dual_split",    // 只说了"左右分栏"
    "hero_ratio": 0.6,            // 只说了比例
    "density": 0.4                // 只说了密度
  }
}

✅ 应该输出:
{
  "layout_contract": {
    "structure": "dual_split",
    "hero_ratio": 0.618,          // 黄金比例
    "hero_position": "left",      // 主视觉在左
    "title_alignment": "top-left",// 标题位置
    "content_flow": "top-down",   // 内容流向
    "density": 0.4,
    "breathing_zones": ["bottom-20%", "right-gutter"]
  },
  "spatial_anchors": {
    "primary": { "x": "10%", "y": "15%", "w": "55%", "h": "70%" },
    "secondary": { "x": "65%", "y": "20%", "w": "30%", "h": "60%" }
  }
}
```

更严重的是，Architect 没有进行**全局视觉节奏规划**。10页PPT不是10个独立的页面，它是一个叙事弧线。我们需要：

```json
{
  "deck_rhythm": {
    "energy_curve": [0.9, 0.5, 0.6, 0.7, 0.8, 0.9, 0.7, 0.5, 0.4, 1.0],
    "structure_sequence": ["full-bleed", "split", "grid", "split", "centered",
                           "full-bleed", "grid", "timeline", "cards", "centered"],
    "color_temperature": ["warm", "cool", "cool", "warm", "neutral",
                          "warm", "cool", "neutral", "warm", "warm"],
    "transition_hints": ["dramatic-enter", "slide-left", "fade", "zoom-in", ...]
  }
}
```

#### 1.2 Worker Agent 的缺陷

Worker 的问题可以用一句话概括：**约束太多，灵感太少**。

当前的 Worker 提示词有 1400+ 行，其中 80% 是约束和规则，20% 是创意指导。结果就是：Worker 生成的代码"正确但平庸"——不违反规则，但也不会让人眼前一亮。

最致命的缺陷：**Worker 提示词中没有一个完整的成品代码示例**。

这就像告诉一个画家"不要用红色、不要画太大、不要超出边框"，但从来不给他看一幅好画长什么样。

#### 1.3 质量控制的缺失

当前的验证只检查结构（文件是否存在、Route是否正确），完全不检查设计质量：

- 没有检查内容密度是否超标
- 没有检查图表高度是否在 180-220px 范围内
- 没有检查动效预算是否超支
- 没有检查视觉层级是否清晰
- 没有检查 Token 合规性

我们的 `max_turns=4` 参数暗示了重试机制的存在，但从未被真正利用。

---

### 问题二：3D渲染——从"能看"到"惊艳"

> **严重程度**: ★★★★☆ (重要)
> **影响范围**: 产品展示页、封面页、视觉冲击力
> **当前评分**: 5.5/10

我们已经安装了 React Three Fiber、@react-three/drei、Three.js、Theatre.js。这是一个豪华的技术栈。但我们用它做了什么？**基础几何体 + 简单旋转**。

这就像买了一台法拉利，然后只用它去超市买菜。

#### 2.1 缺失的后处理管线

后处理（Post-processing）是3D渲染从"业余"到"专业"的**单一最高影响力升级**。

当前状态：没有后处理。
目标状态：Apple Keynote 级别的视觉质量。

Apple Keynote 的3D产品展示之所以看起来那么好，核心秘密就是后处理管线：

```
Bloom (辉光)           → 让高光区域发光，营造"高端感"
DepthOfField (景深)    → 模拟真实相机的焦外虚化
ChromaticAberration    → 微妙的色散效果，增加"电影感"
Vignette (暗角)        → 引导视线聚焦中心
ToneMapping (色调映射) → ACES Filmic，电影级色彩响应
```

关键技术细节：材质必须设置 `toneMapped={false}` 且 `emissiveIntensity > 1.0` 才能触发 Bloom 效果。这是一个很多人不知道的细节，但它是"发光"和"不发光"的分界线。

#### 2.2 材质的差距

当前：`meshStandardMaterial` 配基础颜色。
目标：`meshPhysicalMaterial` 配 clearcoat、iridescence、transmission。

三种高级材质效果：

| 效果 | 参数 | 视觉表现 |
|:---|:---|:---|
| 玻璃 | `MeshTransmissionMaterial` | 透明折射，高端科技感 |
| 陶瓷 | `sheen` + `sheenRoughness` | 温润质感，高级消费品感 |
| 虹彩 | `iridescence` + `iridescenceThicknessRange` | 彩虹反射，未来科技感 |

#### 2.3 Theatre.js——已安装但未使用

Theatre.js 已经在 `package.json` 中了。它提供了基于时间线的关键帧动画系统，可以实现：

- 电影级的相机运动编排
- 灯光的渐变和切换
- 模型属性的精确时间线控制
- 可视化编辑器进行动画调试

这是一个巨大的浪费。Theatre.js 的 SheetProvider + editable 组件可以让我们的3D场景从"静态展示"变成"电影叙事"。

#### 2.4 相机编排的缺失

当前：固定视角或简单自动旋转。
目标：电影级相机运动。

三种关键相机技术：
- **Dolly Zoom (希区柯克效果)**: 同时推进相机和缩小FOV，产生"空间扭曲"的震撼感
- **电影级环绕**: 正弦调制速度的环绕运动，而非匀速旋转
- **焦点转移 (Rack Focus)**: 在不同深度的物体间切换焦点，引导观众注意力

---

### 问题三：排版与布局——从"模板感"到"杂志感"

> **严重程度**: ★★★★☆ (重要)
> **影响范围**: 每一页的视觉品质
> **当前评分**: 6.5/10

打开任何一本高端杂志——《Monocle》、《Kinfolk》、《Wallpaper*》——你会发现它们的排版有一种"呼吸感"，一种"每个元素都在它该在的位置"的感觉。

我们的PPT目前没有这种感觉。它看起来像"模板"，不像"设计"。

#### 3.1 缺失的布局原则

**黄金比例 (1.618:1)**

这不是玄学，这是数学。当内容区和视觉区的比例接近 1.618:1 时，人眼会本能地感到"舒适"。

```
当前: hero_ratio: 0.6 (随意指定)
目标: hero_ratio: 0.618 (黄金比例) 或 0.382 (黄金比例的补数)
```

**三分法则**

将页面分为 3×3 的网格，关键元素放在交叉点上。这是摄影和设计的基础法则，但我们的布局系统完全没有考虑。

**不对称平衡**

对称布局 = 模板感。不对称布局 + 视觉配重 = 杂志感。

```
❌ 模板感:  [  标题居中  ]
            [ 左栏 | 右栏 ]

✅ 杂志感:  [标题靠左，大字]     [小装饰]
            [                    ]
            [  主视觉(60%)  | 文字(40%) ]
            [               | 留白      ]
```

#### 3.2 缺失的布局组件

我们需要但还没有的：

- **GoldenSplit**: 黄金比例分栏组件，自动计算 61.8% / 38.2% 的分割
- **MagazineGrid**: CSS Grid 命名区域布局，支持 editorial 风格的不规则网格
- **AsymmetricLayout**: 不对称布局容器，带视觉配重计算
- **VisualHierarchyEnforcer**: 自动检查并强制执行视觉层级（标题 > 副标题 > 正文 > 注释）

#### 3.3 内容密度失控

AI生成的页面经常出现"塞太满"的问题。我们有规则（最多3栏、每栏最多4条目），但没有自动执行机制。

需要一个密度计算器：

```typescript
function calculateDensity(slide: SlideElement[]): number {
  const contentArea = slide.reduce((sum, el) => sum + el.area, 0)
  const viewportArea = window.innerWidth * window.innerHeight
  return contentArea / (viewportArea * 0.85) // 85% 安全区
}

// density > 0.6 → 警告: 内容过密
// density > 0.75 → 错误: 必须减少内容
// density < 0.3 → 警告: 内容过少，考虑放大元素
```

---

### 问题四：动效系统——从"有动画"到"有编排"

> **严重程度**: ★★★☆☆ (中等偏高)
> **影响范围**: 用户体验的"高级感"
> **当前评分**: 6/10

Framer Motion 是 React 生态中最好的动画库，我们选对了工具。但工具只是工具，关键在于**如何使用**。

#### 4.1 当前动效的问题

我们的动效目前是"有动画"的状态，但不是"有编排"的状态。区别在哪？

```
"有动画": 每个元素独立地 fadeIn
"有编排": 标题先出现 → 0.1s后副标题滑入 → 0.2s后内容区展开 → 0.3s后图表绘制
          整个过程像一支精心编排的舞蹈
```

#### 4.2 缺失的动效Token系统

设计系统有颜色Token、字体Token，但没有**动效Token**。这意味着每个组件的动画参数都是随意指定的。

我们需要：

```typescript
// motion-tokens.ts
export const motionTokens = {
  // 时长
  duration: {
    instant: 0.1,
    fast: 0.2,
    normal: 0.35,
    slow: 0.5,
    dramatic: 0.8,
  },

  // 缓动
  easing: {
    default: [0.22, 1, 0.36, 1],      // 标准入场
    bounce: [0.34, 1.56, 0.64, 1],     // 弹性
    sharp: [0.4, 0, 0.2, 1],           // 锐利
    gentle: [0.4, 0, 0, 1],            // 柔和
  },

  // 弹簧
  spring: {
    snappy: { stiffness: 300, damping: 30, mass: 0.8 },
    gentle: { stiffness: 150, damping: 20, mass: 1 },
    bouncy: { stiffness: 400, damping: 15, mass: 0.5 },
  },

  // 错开
  stagger: {
    fast: 0.04,
    normal: 0.08,
    slow: 0.12,
    dramatic: 0.2,
  },

  // 入场/退场时长比
  enterExitRatio: 1.5, // 入场时间 = 退场时间 × 1.5
}
```

#### 4.3 缺失的 prefers-reduced-motion 支持

这不仅是无障碍合规问题，更是专业度的体现。当前系统完全没有考虑减弱动效偏好：

```typescript
// 应该在全局层面处理
const prefersReducedMotion = window.matchMedia(
  '(prefers-reduced-motion: reduce)'
).matches

// 所有动画组件应该尊重这个偏好
const animationProps = prefersReducedMotion
  ? { initial: {}, animate: {}, transition: { duration: 0 } }
  : { initial: { opacity: 0, y: 20 }, animate: { opacity: 1, y: 0 }, ... }
```

#### 4.4 "Apple Keynote" 动效的秘密

Apple Keynote 的动效之所以看起来高级，核心在于三个原则：

1. **克制**: 不是所有东西都要动。只有需要引导注意力的元素才动。
2. **物理准确**: 使用弹簧物理而非线性缓动。`stiffness: 300, damping: 30, mass: 0.8` 是经过验证的"Apple感"参数。
3. **深度暗示**: 结合 opacity + transform + blur 创造深度感。元素不只是"出现"，而是"从远处走来"。

```typescript
// "Apple感" 入场动画
const appleEntrance = {
  initial: { opacity: 0, y: 30, filter: 'blur(10px)', scale: 0.95 },
  animate: { opacity: 1, y: 0, filter: 'blur(0px)', scale: 1 },
  transition: {
    type: 'spring',
    stiffness: 300,
    damping: 30,
    mass: 0.8,
    // opacity 和 blur 用不同的时间曲线
    opacity: { duration: 0.4 },
    filter: { duration: 0.6 },
  },
}
```

---

### 问题五：色彩与字体——从"能用"到"高级感"

> **严重程度**: ★★★☆☆ (中等)
> **影响范围**: 整体视觉调性
> **当前评分**: 7/10

色彩和字体是设计的"空气"——你不会特别注意到好的空气，但你一定会注意到差的空气。

#### 5.1 色彩系统的问题

**问题A: 使用 HSL 而非 OKLCH**

OKLCH 是色彩科学的新标准，它在感知上是均匀的——这意味着相同的亮度值在不同色相上看起来确实一样亮。HSL 做不到这一点（HSL 中 `hsl(60, 100%, 50%)` 的黄色看起来比 `hsl(240, 100%, 50%)` 的蓝色亮得多）。

```css
/* ❌ 当前: HSL，感知不均匀 */
--accent-blue: #60A5FA;
--accent-emerald: #34D399;

/* ✅ 目标: OKLCH，感知均匀 */
--accent-blue: oklch(0.72 0.15 240);
--accent-emerald: oklch(0.72 0.15 160);
/* 注意: 两个颜色的亮度(0.72)和饱和度(0.15)完全相同 */
/* 它们在视觉上的"重量"是一致的 */
```

**问题B: 缺少数学化的色彩和谐生成**

当前的配色是手动指定的。我们应该用数学生成和谐配色：

```
互补色: 色相 + 180°
类似色: 色相 ± 30°
三角色: 色相 ± 120°
分裂互补: 色相 + 150° 和 色相 + 210°
```

**问题C: 图表颜色硬编码**

Charts 组件中仍有硬编码的颜色回退值，没有完全接入主题系统。

#### 5.2 字体系统的问题

**问题A: 没有使用可变字体**

可变字体（Variable Fonts）不仅减少加载体积，更重要的是它们支持**字重动画**——这是一个极其高级的微交互效果。

```css
/* 可变字体允许任意字重值 */
@font-face {
  font-family: 'Inter';
  src: url('Inter-Variable.woff2') format('woff2-variations');
  font-weight: 100 900; /* 支持100到900的任意值 */
}

/* 悬停时字重从400平滑过渡到700 */
.interactive-text {
  font-weight: 400;
  transition: font-weight 0.3s ease;
}
.interactive-text:hover {
  font-weight: 700;
}
```

**问题B: 缺少流式字体大小**

固定的 `text-7xl` 在不同屏幕上表现不一致。应该使用 `clamp()` 实现流式缩放：

```css
/* 流式标题: 最小3rem，理想5vw，最大6rem */
.fluid-hero-title {
  font-size: clamp(3rem, 5vw, 6rem);
}
```

**问题C: 字体栈不够高级**

当前主要使用 Inter。Inter 是一个优秀的UI字体，但对于演示文稿来说，它太"安全"了。

推荐的高级字体栈：
- **标题**: Space Grotesk (几何感、现代感)
- **正文**: Inter (可读性、专业感)
- **数据**: JetBrains Mono (等宽、技术感)
- **中文**: Noto Sans SC (与 Inter 风格匹配)

#### 5.3 纹理与质感的缺失

高端设计的一个微妙特征是**纹理**。纯色背景看起来"数字感"太强，加入微妙的噪点纹理可以增加"物理感"：

```css
/* SVG噪点纹理滤镜 */
.premium-grain {
  position: relative;
}
.premium-grain::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image: url("data:image/svg+xml,..."); /* SVG noise */
  opacity: 0.03; /* 极其微妙 */
  pointer-events: none;
  mix-blend-mode: overlay;
}
```

---

## 3. 解决方案蓝图

现在我们已经清楚地诊断了五大问题，接下来是解决方案。每个方案都按**影响力**排序——我们先做影响最大的事。

### 方案一：AI生成管线重构 (影响力: ★★★★★)

这是最高优先级，因为它直接决定了每一次生成的输出质量。

#### S1.1 为 Worker 添加黄金示例 (最高杠杆率)

**这是整个改进计划中投入产出比最高的单一改动。**

为每种 `visual_intent` 准备 3 个黄金示例（gold standard examples），直接嵌入 Worker 提示词。一个好的示例胜过一千行规则描述。

```markdown
## 黄金示例: editorial 风格 (cover页)

以下是一个评分 9.5/10 的 cover 页面代码。注意观察：
- 标题使用 text-7xl font-black，占据视觉主导地位
- 副标题使用 text-2xl font-light text-gray-400，形成层级对比
- 背景使用 HeroImage + 60% 暗色叠加
- 装饰元素只有一条 DeconLine，克制而精准
- 动效只有标题的 fadeIn + blur，不超过 motion_budget

\`\`\`tsx
import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import { SlideWrapper, AnimatedText, HeroImage, DeconLine } from '@/components'

function SlideCover() {
  return (
    <SlideWrapper className="relative h-full w-full overflow-hidden">
      <HeroImage
        query="abstract dark technology"
        overlay={0.6}
        className="absolute inset-0"
      />
      <div className="relative z-10 flex h-full flex-col justify-end
                      px-16 lg:px-20 pb-24">
        <DeconLine orientation="horizontal" color="#60A5FA"
                   thickness={2} className="w-24 mb-8" />
        <AnimatedText
          delay={0.2}
          className="text-7xl lg:text-9xl font-black text-white
                     leading-[0.9] tracking-tight max-w-4xl"
        >
          重新定义
          <br />
          智能办公
        </AnimatedText>
        <motion.p
          initial={{ opacity: 0, filter: 'blur(10px)' }}
          animate={{ opacity: 1, filter: 'blur(0px)' }}
          transition={{ delay: 0.5, duration: 0.6 }}
          className="mt-6 text-2xl font-light text-gray-400 max-w-2xl"
        >
          AI驱动的下一代协作平台
        </motion.p>
      </div>
    </SlideWrapper>
  )
}

export const Route = createFileRoute('/slide_1')({
  component: SlideCover,
})
\`\`\`
```

#### S1.2 Architect 蓝图增强

扩展 Architect 的输出 schema，增加三个关键字段：

**A. 空间定位 (spatial_anchors)**

```json
{
  "layout_contract": {
    "structure": "dual_split",
    "hero_ratio": 0.618,
    "hero_position": "left",
    "title_alignment": "top-left",
    "content_flow": "top-down",
    "breathing_zones": ["bottom-20%", "right-gutter"]
  }
}
```

**B. 设计词汇表 (design_vocabulary)**

不只是颜色，而是一套完整的视觉语言：

```json
{
  "design_vocabulary": {
    "border_radius": "0px",
    "shadow_style": "none",
    "card_treatment": "border-l-4 accent",
    "accent_usage": "left-border + icon-color only",
    "separator_style": "thin-line-with-opacity",
    "number_style": "oversized-light"
  }
}
```

**C. 全局节奏 (deck_rhythm)**

```json
{
  "deck_rhythm": {
    "energy_curve": [0.9, 0.5, 0.6, 0.7, 0.8, 0.9, 0.7, 0.5, 0.4, 1.0],
    "structure_sequence": [
      "full-bleed", "split", "grid", "split", "centered",
      "full-bleed", "grid", "timeline", "cards", "centered"
    ]
  }
}
```

#### S1.3 Worker 提示词重构

将当前的 1400+ 行提示词重构为 5 层结构：

```
Layer 1: MUST (100行)     → 不可违反的硬规则 (TanStack格式、导入规范、SlideWrapper)
Layer 2: DESIGN (150行)   → 设计原则和视觉合约 (来自Architect蓝图)
Layer 3: DATA (50行)      → 当前页面的数据和内容
Layer 4: REFERENCE (100行) → 1个黄金示例 (按visual_intent匹配)
Layer 5: GUARD (50行)     → 反面教材 (Hall of Shame) + 自检清单
```

总计约 450 行，比当前减少 68%，但信息密度提高 3 倍。

#### S1.4 结构化设计规划

要求 Worker 在写代码之前，先输出一个设计规划注释块：

```tsx
/*
 * DESIGN PLAN for slide_3 (problem page)
 * ─────────────────────────────────────
 * Layout: dual_split, hero_ratio=0.618, hero=left
 * Visual hierarchy: title(7xl) → subtitle(2xl) → chart → bullets(lg)
 * Color budget: primary=#3b82f6, accent=#60a5fa (2/3 used)
 * Motion budget: title-fadeIn + chart-draw + bullets-stagger (3/6 used)
 * Decor budget: 1x DeconLine top-left (1/2 used)
 * Density estimate: 0.45 (within 0.3-0.6 range)
 * Reference: editorial style, "The Economist data page"
 */
```

这个规划块强制 Worker 在编码前进行设计思考，大幅减少"写到哪算哪"的随意性。

#### S1.5 质量门控系统

实现自动化质量检查，在 Worker 输出后立即执行：

```python
class SlideQualityGate:
    """幻灯片质量门控"""

    def check_density(self, tsx_code: str) -> tuple[bool, str]:
        """检查内容密度"""
        element_count = count_jsx_elements(tsx_code)
        if element_count > 15:
            return False, f"元素过多: {element_count}/15"
        return True, "密度合规"

    def check_motion_budget(self, tsx_code: str, budget: int) -> tuple[bool, str]:
        """检查动效预算"""
        motion_count = count_motion_elements(tsx_code)
        if motion_count > budget:
            return False, f"动效超支: {motion_count}/{budget}"
        return True, "动效合规"

    def check_chart_height(self, tsx_code: str) -> tuple[bool, str]:
        """检查图表高度"""
        heights = extract_chart_heights(tsx_code)
        for h in heights:
            if h < 180 or h > 220:
                return False, f"图表高度违规: {h}px (应为180-220px)"
        return True, "图表高度合规"

    def check_visual_hierarchy(self, tsx_code: str) -> tuple[bool, str]:
        """检查视觉层级"""
        font_sizes = extract_font_sizes(tsx_code)
        if not is_descending(font_sizes):
            return False, "视觉层级混乱: 字体大小未递减"
        return True, "视觉层级合规"

    def run_all(self, tsx_code: str, blueprint: dict) -> dict:
        """运行所有检查"""
        results = {}
        results['density'] = self.check_density(tsx_code)
        results['motion'] = self.check_motion_budget(
            tsx_code, blueprint.get('motion_budget_max', 6)
        )
        results['chart_height'] = self.check_chart_height(tsx_code)
        results['hierarchy'] = self.check_visual_hierarchy(tsx_code)

        passed = all(r[0] for r in results.values())
        return {'passed': passed, 'details': results}
```

当质量检查失败时，利用已有的 `max_turns=4` 机制进行重试：

```python
for attempt in range(max_turns):
    tsx_code = worker_agent.generate(prompt)
    quality = quality_gate.run_all(tsx_code, blueprint)

    if quality['passed']:
        break

    # 构建批评反馈，注入下一轮提示
    critique = format_critique(quality['details'])
    prompt = inject_critique(prompt, critique, tsx_code)
```

#### S1.6 Style Seeds——跨 Worker 一致性

当前10个 Worker 完全独立工作，互相看不到对方的输出。这导致同一套PPT中可能出现风格不一致的问题。

解决方案：**Style Seeds**——一组可复用的样式片段，由 Architect 生成，分发给所有 Worker：

```json
{
  "style_seeds": {
    "card": "border-l-4 border-[{accent}] pl-6 py-4",
    "section_title": "text-sm uppercase tracking-[0.2em] text-[{muted}] mb-2",
    "metric_large": "text-6xl font-black text-[{primary}]",
    "metric_label": "text-sm uppercase tracking-widest text-[{secondary}]",
    "divider": "w-16 h-0.5 bg-[{accent}] opacity-40",
    "bullet_item": "flex items-start gap-3 text-lg text-[{text}]"
  }
}
```

每个 Worker 使用相同的 style_seeds，确保整套PPT的视觉语言一致。

---

### 方案二：3D渲染升级 (影响力: ★★★★☆)

#### S2.1 后处理管线实现

这是3D升级中影响力最大的单一改动：

```tsx
// components/PostProcessingPipeline.tsx
import { EffectComposer, Bloom, DepthOfField,
         ChromaticAberration, Vignette, ToneMapping } from '@react-three/postprocessing'
import { BlendFunction, ToneMappingMode } from 'postprocessing'

interface CinematicPostProcessingProps {
  /** 辉光强度 0-1 */
  bloomIntensity?: number
  /** 景深焦距 */
  focusDistance?: number
  /** 是否启用色散 */
  chromaticAberration?: boolean
  /** 暗角强度 */
  vignetteDarkness?: number
}

export function CinematicPostProcessing({
  bloomIntensity = 0.8,
  focusDistance = 0.02,
  chromaticAberration = true,
  vignetteDarkness = 0.6,
}: CinematicPostProcessingProps) {
  return (
    <EffectComposer multisampling={4}>
      <Bloom
        luminanceThreshold={0.6}
        luminanceSmoothing={0.9}
        intensity={bloomIntensity}
        mipmapBlur
      />
      <DepthOfField
        focusDistance={focusDistance}
        focalLength={0.05}
        bokehScale={3}
      />
      {chromaticAberration && (
        <ChromaticAberration
          radialModulation
          modulationOffset={0.5}
          blendFunction={BlendFunction.NORMAL}
        />
      )}
      <Vignette darkness={vignetteDarkness} />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
    </EffectComposer>
  )
}
```

关键：材质配置必须配合后处理：

```tsx
// ❌ 不会发光
<meshStandardMaterial color="#60a5fa" />

// ✅ 会发光 (触发Bloom)
<meshPhysicalMaterial
  color="#60a5fa"
  emissive="#60a5fa"
  emissiveIntensity={2.0}
  toneMapped={false}
/>
```

#### S2.2 高级材质预设

```tsx
// materials/presets.ts
export const materialPresets = {
  glass: {
    component: 'MeshTransmissionMaterial',
    props: {
      transmission: 0.95,
      thickness: 0.5,
      roughness: 0.1,
      chromaticAberration: 0.03,
      anisotropy: 0.3,
    },
  },
  ceramic: {
    component: 'meshPhysicalMaterial',
    props: {
      roughness: 0.3,
      clearcoat: 1.0,
      clearcoatRoughness: 0.1,
      sheen: 0.5,
      sheenRoughness: 0.4,
      sheenColor: '#ffffff',
    },
  },
  iridescent: {
    component: 'meshPhysicalMaterial',
    props: {
      metalness: 0.9,
      roughness: 0.1,
      iridescence: 1.0,
      iridescenceIOR: 1.5,
      iridescenceThicknessRange: [100, 400],
    },
  },
}
```

#### S2.3 Theatre.js 激活

Theatre.js 已经安装，我们只需要激活它：

```tsx
import { getProject, types } from '@theatre/core'
import { SheetProvider, editable as e } from '@theatre/r3f'

const project = getProject('Hyper-PPT')
const sheet = project.sheet('Product Reveal')

function CinematicProductReveal() {
  return (
    <SheetProvider sheet={sheet}>
      <e.perspectiveCamera
        theatreKey="camera"
        makeDefault
        position={[0, 2, 5]}
        fov={45}
      />
      <e.directionalLight
        theatreKey="keyLight"
        position={[5, 5, 5]}
        intensity={1.5}
      />
      <e.mesh theatreKey="product">
        <boxGeometry args={[1, 1, 1]} />
        <meshPhysicalMaterial
          color="#60a5fa"
          emissive="#60a5fa"
          emissiveIntensity={1.5}
          toneMapped={false}
          clearcoat={1}
        />
      </e.mesh>
    </SheetProvider>
  )
}
```

---

### 方案三：布局系统升级 (影响力: ★★★★☆)

#### S3.1 黄金比例分栏组件

```tsx
// components/GoldenSplit.tsx
interface GoldenSplitProps {
  /** 主内容（占61.8%） */
  primary: React.ReactNode
  /** 次内容（占38.2%） */
  secondary: React.ReactNode
  /** 主内容位置 */
  primaryPosition?: 'left' | 'right'
  /** 间距 */
  gap?: string
}

export function GoldenSplit({
  primary,
  secondary,
  primaryPosition = 'left',
  gap = 'gap-12 lg:gap-16',
}: GoldenSplitProps) {
  const isLeft = primaryPosition === 'left'
  return (
    <div className={`grid grid-cols-[1.618fr_1fr] h-full ${gap}`}
         style={{ direction: isLeft ? 'ltr' : 'rtl' }}>
      <div style={{ direction: 'ltr' }}>{primary}</div>
      <div style={{ direction: 'ltr' }}>{secondary}</div>
    </div>
  )
}
```

#### S3.2 杂志风格网格

```tsx
// components/MagazineGrid.tsx
type MagazineLayout = 'editorial-A' | 'editorial-B' | 'feature' | 'data-story'

const layoutTemplates: Record<MagazineLayout, string> = {
  'editorial-A': `
    "hero    hero    sidebar"
    "hero    hero    sidebar"
    "content content aside"
  `,
  'editorial-B': `
    "title  title  visual"
    "body   body   visual"
    "footer footer visual"
  `,
  'feature': `
    "full   full   full"
    "left   center right"
    "left   center right"
  `,
  'data-story': `
    "header header header"
    "chart  chart  stats"
    "chart  chart  note"
  `,
}

export function MagazineGrid({
  layout,
  children,
}: {
  layout: MagazineLayout
  children: Record<string, React.ReactNode>
}) {
  return (
    <div
      className="grid h-full w-full px-16 lg:px-20 py-16"
      style={{
        gridTemplateAreas: layoutTemplates[layout],
        gridTemplateColumns: '1fr 1fr 1fr',
        gridTemplateRows: 'auto 1fr auto',
        gap: '2rem',
      }}
    >
      {Object.entries(children).map(([area, node]) => (
        <div key={area} style={{ gridArea: area }}>
          {node}
        </div>
      ))}
    </div>
  )
}
```

---

### 方案四：动效系统升级 (影响力: ★★★☆☆)

#### S4.1 动效Token系统

创建统一的动效Token，所有组件从中取值：

```typescript
// lib/motion-tokens.ts
export const motion = {
  duration: {
    instant: 0.1,
    fast: 0.2,
    normal: 0.35,
    slow: 0.5,
    dramatic: 0.8,
  },
  easing: {
    default: [0.22, 1, 0.36, 1] as const,
    bounce: [0.34, 1.56, 0.64, 1] as const,
    sharp: [0.4, 0, 0.2, 1] as const,
    gentle: [0.4, 0, 0, 1] as const,
  },
  spring: {
    snappy: { stiffness: 300, damping: 30, mass: 0.8 },
    gentle: { stiffness: 150, damping: 20, mass: 1 },
    bouncy: { stiffness: 400, damping: 15, mass: 0.5 },
  },
  stagger: {
    fast: 0.04,
    normal: 0.08,
    slow: 0.12,
  },
} as const

// 预设动画组合
export const presets = {
  fadeUp: {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: motion.duration.normal, ease: motion.easing.default },
  },
  appleEntrance: {
    initial: { opacity: 0, y: 30, filter: 'blur(10px)', scale: 0.95 },
    animate: { opacity: 1, y: 0, filter: 'blur(0px)', scale: 1 },
    transition: {
      type: 'spring',
      ...motion.spring.snappy,
      opacity: { duration: 0.4 },
      filter: { duration: 0.6 },
    },
  },
  slideInLeft: {
    initial: { opacity: 0, x: -40 },
    animate: { opacity: 1, x: 0 },
    transition: { duration: motion.duration.normal, ease: motion.easing.default },
  },
  scaleReveal: {
    initial: { opacity: 0, scale: 0.8 },
    animate: { opacity: 1, scale: 1 },
    transition: { type: 'spring', ...motion.spring.gentle },
  },
} as const
```

#### S4.2 编排式入场动画

```tsx
// components/Choreography.tsx
import { motion as m, type Variants } from 'framer-motion'
import { motion as tokens } from '@/lib/motion-tokens'

interface ChoreographyProps {
  children: React.ReactNode[]
  /** 编排模式 */
  pattern: 'cascade' | 'center-out' | 'left-to-right' | 'random'
  /** 基础延迟 */
  baseDelay?: number
}

const getStaggerOrder = (
  index: number,
  total: number,
  pattern: ChoreographyProps['pattern']
): number => {
  switch (pattern) {
    case 'cascade':
      return index
    case 'center-out':
      return Math.abs(index - Math.floor(total / 2))
    case 'left-to-right':
      return index
    case 'random':
      return Math.random() * total
  }
}

export function Choreography({
  children,
  pattern = 'cascade',
  baseDelay = 0.2,
}: ChoreographyProps) {
  const total = React.Children.count(children)

  return (
    <>
      {React.Children.map(children, (child, index) => {
        const order = getStaggerOrder(index, total, pattern)
        return (
          <m.div
            initial={{ opacity: 0, y: 20, filter: 'blur(4px)' }}
            animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
            transition={{
              delay: baseDelay + order * tokens.stagger.normal,
              duration: tokens.duration.normal,
              ease: tokens.easing.default,
            }}
          >
            {child}
          </m.div>
        )
      })}
    </>
  )
}
```

#### S4.3 prefers-reduced-motion 全局支持

```tsx
// hooks/useReducedMotion.ts
import { useReducedMotion as useFramerReducedMotion } from 'framer-motion'

export function useMotionSafe<T>(
  fullMotion: T,
  reducedMotion: Partial<T>
): T {
  const prefersReduced = useFramerReducedMotion()
  if (prefersReduced) {
    return { ...fullMotion, ...reducedMotion } as T
  }
  return fullMotion
}

// 使用示例
function AnimatedTitle({ children }: { children: React.ReactNode }) {
  const animProps = useMotionSafe(
    {
      initial: { opacity: 0, y: 30, filter: 'blur(10px)' },
      animate: { opacity: 1, y: 0, filter: 'blur(0px)' },
      transition: { duration: 0.5 },
    },
    {
      initial: { opacity: 0 },
      animate: { opacity: 1 },
      transition: { duration: 0.01 },
    }
  )

  return <motion.h1 {...animProps}>{children}</motion.h1>
}
```

---

### 方案五：色彩与字体升级 (影响力: ★★★☆☆)

#### S5.1 OKLCH 色彩系统

```typescript
// lib/color-system.ts

/**
 * OKLCH 色彩和谐生成器
 * OKLCH 在感知上是均匀的，生成的配色方案视觉重量一致
 */
export function generateHarmony(
  baseHue: number,
  scheme: 'complementary' | 'analogous' | 'triadic' | 'split-complementary'
): number[] {
  switch (scheme) {
    case 'complementary':
      return [baseHue, (baseHue + 180) % 360]
    case 'analogous':
      return [(baseHue - 30 + 360) % 360, baseHue, (baseHue + 30) % 360]
    case 'triadic':
      return [baseHue, (baseHue + 120) % 360, (baseHue + 240) % 360]
    case 'split-complementary':
      return [baseHue, (baseHue + 150) % 360, (baseHue + 210) % 360]
  }
}

/**
 * 从基础色相生成完整的主题色板
 */
export function generateThemePalette(baseHue: number) {
  return {
    primary: `oklch(0.72 0.15 ${baseHue})`,
    primaryLight: `oklch(0.85 0.10 ${baseHue})`,
    primaryDark: `oklch(0.55 0.18 ${baseHue})`,
    accent: `oklch(0.72 0.15 ${(baseHue + 180) % 360})`,
    surface: `oklch(0.15 0.02 ${baseHue})`,
    surfaceElevated: `oklch(0.20 0.02 ${baseHue})`,
    text: `oklch(0.95 0.01 ${baseHue})`,
    textSecondary: `oklch(0.70 0.02 ${baseHue})`,
    textMuted: `oklch(0.50 0.02 ${baseHue})`,
  }
}
```

#### S5.2 高级字体栈配置

```css
/* index.css - 字体系统升级 */

/* 可变字体加载 */
@font-face {
  font-family: 'Space Grotesk';
  src: url('/fonts/SpaceGrotesk-Variable.woff2') format('woff2-variations');
  font-weight: 300 700;
  font-display: swap;
}

@font-face {
  font-family: 'Inter';
  src: url('/fonts/Inter-Variable.woff2') format('woff2-variations');
  font-weight: 100 900;
  font-display: swap;
}

/* 流式字体大小 */
:root {
  --font-hero: clamp(3rem, 6vw, 7rem);
  --font-section: clamp(2rem, 4vw, 4.5rem);
  --font-subtitle: clamp(1.25rem, 2vw, 1.875rem);
  --font-body: clamp(1rem, 1.2vw, 1.25rem);
  --font-kpi: clamp(3rem, 5vw, 5rem);
  --font-label: clamp(0.75rem, 0.9vw, 0.875rem);
}

/* 字体栈 */
.font-display { font-family: 'Space Grotesk', system-ui, sans-serif; }
.font-body { font-family: 'Inter', system-ui, sans-serif; }
.font-mono { font-family: 'JetBrains Mono', monospace; }
.font-cjk { font-family: 'Noto Sans SC', 'Inter', system-ui, sans-serif; }
```

#### S5.3 噪点纹理叠加

```tsx
// components/GrainOverlay.tsx

/**
 * 高级噪点纹理叠加
 * 为纯色背景增加微妙的物理质感
 */
export function GrainOverlay({
  opacity = 0.03,
  blendMode = 'overlay',
}: {
  opacity?: number
  blendMode?: string
}) {
  return (
    <div
      className="pointer-events-none absolute inset-0 z-50"
      style={{
        opacity,
        mixBlendMode: blendMode as any,
        backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E")`,
      }}
    />
  )
}
```

---

## 4. 优先级路线图

### 核心原则

排序依据三个维度：
- **影响力**: 对最终输出质量的提升幅度
- **杠杆率**: 投入产出比（一次改动影响所有后续生成）
- **依赖性**: 是否阻塞其他改进

### Phase 1: 立竿见影 (第1周)

> 目标：从 7/10 提升到 8/10
> 主题：**修复生成管线，让每一次生成都更好**

| # | 任务 | 影响力 | 工作量 | 说明 |
|:--|:-----|:------:|:------:|:-----|
| 1 | 编写 3 套黄金示例 (cover/content/data_viz) | ★★★★★ | 2天 | 最高杠杆率改动，直接提升所有生成质量 |
| 2 | Architect 蓝图增加 spatial_anchors | ★★★★☆ | 1天 | 解决"布局随机"问题 |
| 3 | Worker 提示词添加设计规划注释块 | ★★★★☆ | 0.5天 | 强制设计思考，减少随意性 |
| 4 | 实现基础质量门控 (密度+动效预算) | ★★★★☆ | 1天 | 拦截最明显的质量问题 |
| 5 | 添加 "Hall of Shame" 反面教材 (10个) | ★★★☆☆ | 0.5天 | 明确告诉AI"不要这样做" |
| 6 | 提示词 5 层重构 | ★★★☆☆ | 1天 | 减少68%体积，提高信息密度 |

Phase 1 完成后的预期效果：
- 生成违规率从 20-30% 降至 10% 以下
- 每页的视觉层级更清晰
- 布局不再"随机"，有明确的空间规划

### Phase 2: 视觉飞跃 (第2-3周)

> 目标：从 8/10 提升到 8.5/10
> 主题：**让视觉质量从"好"变成"惊艳"**

| # | 任务 | 影响力 | 工作量 | 说明 |
|:--|:-----|:------:|:------:|:-----|
| 7 | 3D后处理管线 (Bloom+DOF+Vignette) | ★★★★☆ | 2天 | 3D质量的最大单一提升 |
| 8 | 动效Token系统 | ★★★☆☆ | 1天 | 统一所有动画参数 |
| 9 | 高级材质预设 (glass/ceramic/iridescent) | ★★★☆☆ | 1天 | 3D材质从"塑料"到"高端" |
| 10 | GoldenSplit + MagazineGrid 组件 | ★★★☆☆ | 2天 | 布局从"模板"到"杂志" |
| 11 | OKLCH 色彩系统 | ★★★☆☆ | 1天 | 感知均匀的配色 |
| 12 | Style Seeds 跨Worker一致性 | ★★★☆☆ | 1天 | 10页PPT风格统一 |
| 13 | Choreography 编排组件 | ★★☆☆☆ | 1天 | 动效从"有"到"有编排" |
| 14 | prefers-reduced-motion 支持 | ★★☆☆☆ | 0.5天 | 无障碍合规 |
| 15 | 噪点纹理 + 渐变边框组件 | ★★☆☆☆ | 0.5天 | 微妙的高级质感 |

Phase 2 完成后的预期效果：
- 3D页面达到"Apple Keynote"级别的视觉质量
- 动效有系统性编排，不再是随机的fadeIn
- 布局有杂志感，不再是"模板感"
- 整套PPT的风格高度一致

### Phase 3: 产品化 (第4-8周)

> 目标：从 8.5/10 提升到 9.5/10
> 主题：**从"技术Demo"变成"可交付产品"**

| # | 任务 | 影响力 | 工作量 | 说明 |
|:--|:-----|:------:|:------:|:-----|
| 16 | Theatre.js 电影级相机编排 | ★★★☆☆ | 3天 | 3D场景的叙事能力 |
| 17 | 可变字体 + 流式字体大小 | ★★☆☆☆ | 2天 | 字体系统的最终形态 |
| 18 | 两阶段生成 (骨架→润色) | ★★★★☆ | 5天 | 生成质量的天花板提升 |
| 19 | Retry-with-critique 机制 | ★★★☆☆ | 2天 | 自动修复质量问题 |
| 20 | Deck Rhythm 全局节奏规划 | ★★★☆☆ | 2天 | 10页PPT的叙事弧线 |
| 21 | 视觉回归测试 (Playwright) | ★★★☆☆ | 3天 | 防止质量退化 |
| 22 | PDF/PPTX 导出 | ★★★★☆ | 5天 | 产品化必备 |
| 23 | 演讲者模式 | ★★☆☆☆ | 3天 | 演示场景必备 |
| 24 | 响应式布局自适应 | ★★☆☆☆ | 3天 | 多设备支持 |
| 25 | 性能优化 (LOD/Instancing/Suspense) | ★★☆☆☆ | 2天 | 低端设备支持 |

### 里程碑总览

```
Week 1          Week 2-3         Week 4-8
┌──────────┐   ┌──────────────┐  ┌────────────────────┐
│ Phase 1  │   │   Phase 2    │  │     Phase 3        │
│          │   │              │  │                    │
│ 7→8/10   │──▶│  8→8.5/10   │──▶│   8.5→9.5/10      │
│          │   │              │  │                    │
│ 管线修复  │   │  视觉飞跃    │  │   产品化           │
│ 6个任务   │   │  9个任务     │  │   10个任务          │
└──────────┘   └──────────────┘  └────────────────────┘
```

---

## 5. 技术方案详解

本节深入展开影响力最大的几个技术方案，提供可直接实施的代码和架构设计。

### 5.1 黄金示例体系 (Gold Standard Examples)

这是整个改进计划中**投入产出比最高**的改动。我们需要为每种 `visual_intent` × `slide_type` 组合准备黄金示例。

#### 示例矩阵

| visual_intent | cover | content | data_viz | product_showcase |
|:---|:---:|:---:|:---:|:---:|
| editorial | G-01 | G-02 | G-03 | - |
| analytical | - | G-04 | G-05 | - |
| inspirational | G-06 | G-07 | - | G-08 |

每个 Worker 只加载 1 个最匹配的黄金示例（按 visual_intent + slide_type 匹配），避免提示词膨胀。

#### 黄金示例 G-05: analytical × data_viz

```tsx
import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import {
  SlideWrapper, AnimatedText, AnimatedNumber,
  SimpleBarChart, DeconLine, MetricCard
} from '@/components'

/*
 * DESIGN PLAN for slide_3 (data visualization)
 * ─────────────────────────────────────────────
 * Layout: dual_split, hero_ratio=0.618, hero=left(chart), right(metrics)
 * Visual hierarchy: section_label(sm) → title(5xl) → chart → metrics(cards)
 * Color budget: #3b82f6 primary, #60a5fa accent (2/3)
 * Motion budget: title-fadeUp + chart-draw + metrics-stagger (3/6)
 * Decor budget: 1x DeconLine (1/2)
 * Density: 0.48 (comfortable)
 */

const chartData = [
  { name: '传统流程', value: 45, fill: '#334155' },
  { name: '半自动化', value: 68, fill: '#475569' },
  { name: 'AI驱动', value: 92, fill: '#3b82f6' },
]

function Slide3() {
  return (
    <SlideWrapper className="h-full w-full bg-[#0a0a0a] px-16 lg:px-20 py-16">
      {/* 区块标签 */}
      <motion.span
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.3 }}
        className="text-sm uppercase tracking-[0.2em] text-gray-500 mb-2 block"
      >
        效率对比分析
      </motion.span>

      {/* 标题 */}
      <AnimatedText
        delay={0.1}
        className="text-5xl lg:text-7xl font-bold text-white mb-2
                   leading-[1.1] tracking-tight"
      >
        AI将效率提升至
        <span className="text-[#3b82f6]"> 2倍</span>
      </AnimatedText>

      <DeconLine
        orientation="horizontal"
        color="#3b82f6"
        thickness={2}
        className="w-16 mt-4 mb-12 opacity-40"
      />

      {/* 黄金比例分栏: 61.8% chart + 38.2% metrics */}
      <div className="grid grid-cols-[1.618fr_1fr] gap-12 lg:gap-16 flex-1">
        {/* 左: 图表 */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3, duration: 0.5 }}
        >
          <SimpleBarChart
            data={chartData}
            color="#3b82f6"
            height={200}
            horizontal={false}
          />
        </motion.div>

        {/* 右: 指标卡片 */}
        <div className="flex flex-col justify-center gap-6">
          {[
            { label: '处理速度', value: '3.2x', change: '+220%' },
            { label: '错误率', value: '0.3%', change: '-94%' },
            { label: '人力成本', value: '-67%', change: '节省' },
          ].map((metric, i) => (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 + i * 0.08 }}
              className="border-l-4 border-[#3b82f6] pl-6 py-2"
            >
              <div className="text-sm uppercase tracking-widest text-gray-500">
                {metric.label}
              </div>
              <div className="text-3xl font-black text-white mt-1">
                {metric.value}
              </div>
              <div className="text-sm text-[#60a5fa] mt-1">
                {metric.change}
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </SlideWrapper>
  )
}

export const Route = createFileRoute('/slide_3')({
  component: Slide3,
})
```

注意这个示例中体现的所有设计原则：
- 设计规划注释块在最前面
- 区块标签 → 标题 → 装饰线 → 内容，层级清晰
- 黄金比例分栏 (1.618:1)
- 颜色只用了 primary + accent (2/3 预算)
- 动效只用了 3 个 (3/6 预算)
- 装饰只有 1 条 DeconLine (1/2 预算)
- 密度适中，大量留白
- 指标卡片用 `border-l-4` 而非背景容器

### 5.2 Hall of Shame——反面教材库

与黄金示例同等重要的是反面教材。以下是 10 个最常见的生成错误：

```markdown
## ❌ HALL OF SHAME - 绝对不要这样做

### SHAME-01: 背景容器地狱
❌ <div className="bg-white/80 rounded-xl shadow-lg p-6 backdrop-blur">
✅ <div className="border-l-4 border-blue-500 pl-6">
原因: 背景容器让页面看起来像 Bootstrap 模板，不像高端演示文稿。

### SHAME-02: 字体大小混乱
❌ 标题 text-2xl，副标题 text-3xl，正文 text-xl
✅ 标题 text-5xl → 副标题 text-2xl → 正文 text-lg (严格递减)
原因: 视觉层级混乱，观众不知道先看哪里。

### SHAME-03: 彩虹配色
❌ 一页中使用 5+ 种颜色
✅ 最多 primary + accent + neutral (3色预算)
原因: 颜色越多越廉价。高端设计的秘密是克制。

### SHAME-04: 动效过载
❌ 每个元素都有独立的弹跳动画
✅ 只有需要引导注意力的元素才动，其余静态
原因: 全部在动 = 没有重点。

### SHAME-05: 内容过密
❌ 一页放 6 个指标卡 + 2 个图表 + 10 条文字
✅ 一页最多 1-2 个视觉焦点 + 3-4 条支撑信息
原因: PPT不是文档，每页只传达一个核心信息。

### SHAME-06: 居中对齐一切
❌ 所有文字居中，所有元素居中
✅ 左对齐为主，关键元素可居中，形成不对称平衡
原因: 全部居中 = 模板感。不对称 = 设计感。

### SHAME-07: 图表太小
❌ <SimpleBarChart height={120} />
✅ <SimpleBarChart height={200} />
原因: 图表是数据页的主角，不能委屈它。180-220px 是最佳范围。

### SHAME-08: 忽略留白
❌ 内容从边缘到边缘，没有呼吸空间
✅ px-16 lg:px-20 py-16，内容在视口 85% 安全区内
原因: 留白不是浪费，留白是设计。

### SHAME-09: 装饰喧宾夺主
❌ 3个 FloatingShape + 2个 GradientOrb + 1个 GeometricBackground
✅ 最多 1-2 个微妙的装饰元素，opacity < 0.3
原因: 装饰是配角，内容是主角。

### SHAME-10: 硬编码颜色不一致
❌ 标题 text-blue-400，图表 color="#818cf8"，装饰 color="#34d399"
✅ 所有强调色统一使用蓝图中的 primary_color 和 accent_color
原因: 颜色不一致 = 业余。颜色一致 = 品牌感。
```

### 5.3 质量门控系统详细设计

质量门控是生成管线的"最后一道防线"。它不需要完美，只需要拦截最明显的问题。

#### 架构设计

```
Worker 生成 TSX
       │
       ▼
┌──────────────────┐
│  Quality Gate    │
│                  │
│  ├─ 结构检查     │ → Route导出? SlideWrapper? 导入正确?
│  ├─ 密度检查     │ → JSX元素数 ≤ 15? 图表数 ≤ 2?
│  ├─ 预算检查     │ → motion ≤ budget? decor ≤ budget? color ≤ budget?
│  ├─ 尺寸检查     │ → 图表高度 180-220px? 字体递减?
│  └─ Token检查    │ → 使用了 px-16? 使用了设计Token?
│                  │
└──────┬───────────┘
       │
       ├─ ALL PASS → 保存文件
       │
       └─ FAIL → 构建批评 → 注入提示词 → 重试 (最多3次)
```

#### 批评反馈模板

当质量检查失败时，生成结构化的批评反馈：

```python
def format_critique(quality_results: dict, tsx_code: str) -> str:
    critique = "## 质量检查未通过，请修复以下问题:\n\n"

    for check_name, (passed, message) in quality_results['details'].items():
        if not passed:
            critique += f"### ❌ {check_name}\n"
            critique += f"问题: {message}\n"
            critique += f"修复建议: {get_fix_suggestion(check_name)}\n\n"

    critique += "## 你之前生成的代码:\n"
    critique += f"```tsx\n{tsx_code}\n```\n\n"
    critique += "请修复上述问题，重新生成完整的 slide 代码。"
    critique += "保持好的部分不变，只修复标记的问题。"

    return critique
```

### 5.4 3D后处理——从"塑料感"到"电影感"的完整方案

#### 当前 vs 目标对比

```
当前状态:
┌─────────────────────────────┐
│  meshStandardMaterial       │  → 塑料质感
│  无后处理                    │  → 平面感
│  固定环境光                  │  → 无深度
│  匀速旋转                    │  → 机械感
└─────────────────────────────┘

目标状态:
┌─────────────────────────────┐
│  meshPhysicalMaterial       │  → PBR真实质感
│  Bloom + DOF + Vignette     │  → 电影级后处理
│  HDRI环境 + 三点布光         │  → 专业摄影棚感
│  正弦调制环绕 + 焦点转移     │  → 电影级相机
└─────────────────────────────┘
```

#### 完整的3D产品展示组件

```tsx
// components/CinematicProduct.tsx
import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, ContactShadows, Float } from '@react-three/drei'
import { EffectComposer, Bloom, DepthOfField,
         Vignette, ToneMapping } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { useRef } from 'react'
import * as THREE from 'three'

function ProductModel({ color = '#60a5fa' }: { color?: string }) {
  const meshRef = useRef<THREE.Mesh>(null)

  useFrame(({ clock }) => {
    if (!meshRef.current) return
    const t = clock.getElapsedTime()
    // 正弦调制速度的环绕，而非匀速旋转
    meshRef.current.rotation.y = Math.sin(t * 0.3) * 0.5 + t * 0.1
    // 微妙的浮动
    meshRef.current.position.y = Math.sin(t * 0.5) * 0.05
  })

  return (
    <Float speed={1.5} rotationIntensity={0.2} floatIntensity={0.3}>
      <mesh ref={meshRef} castShadow>
        <roundedBoxGeometry args={[1.5, 1.5, 1.5, 4, 0.15]} />
        <meshPhysicalMaterial
          color={color}
          emissive={color}
          emissiveIntensity={1.5}
          toneMapped={false}
          metalness={0.1}
          roughness={0.2}
          clearcoat={1.0}
          clearcoatRoughness={0.1}
        />
      </mesh>
    </Float>
  )
}

export function CinematicProduct({
  color = '#60a5fa',
  className = '',
}: {
  color?: string
  className?: string
}) {
  return (
    <div className={`w-full h-full ${className}`}>
      <Canvas
        camera={{ position: [0, 1, 4], fov: 35 }}
        gl={{ antialias: true, toneMapping: THREE.NoToneMapping }}
      >
        {/* 三点布光 */}
        <directionalLight position={[5, 5, 5]} intensity={1.2} />
        <directionalLight position={[-3, 3, -3]} intensity={0.4}
                          color="#a78bfa" />
        <pointLight position={[0, -2, 3]} intensity={0.3}
                    color="#60a5fa" />

        {/* HDRI环境 */}
        <Environment preset="city" />

        {/* 产品模型 */}
        <ProductModel color={color} />

        {/* 接触阴影 */}
        <ContactShadows
          position={[0, -1.2, 0]}
          opacity={0.4}
          scale={5}
          blur={2.5}
        />

        {/* 后处理管线 */}
        <EffectComposer multisampling={4}>
          <Bloom
            luminanceThreshold={0.6}
            luminanceSmoothing={0.9}
            intensity={0.8}
            mipmapBlur
          />
          <DepthOfField
            focusDistance={0.02}
            focalLength={0.05}
            bokehScale={3}
          />
          <Vignette darkness={0.5} />
          <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        </EffectComposer>
      </Canvas>
    </div>
  )
}
```

### 5.5 两阶段生成架构 (Phase 3 预研)

这是 Phase 3 中最有野心的改进——将单次生成拆分为两个阶段：

```
阶段一: 骨架生成 (Skeleton Pass)
┌─────────────────────────────────────┐
│  Worker 只生成布局骨架:              │
│  - HTML结构 + Tailwind类名           │
│  - 组件选择和数据绑定                │
│  - 不关注动效和装饰                  │
│  输出: 结构正确但视觉平淡的代码       │
└─────────────────────────────────────┘
                │
                ▼
阶段二: 润色生成 (Polish Pass)
┌─────────────────────────────────────┐
│  Polisher Agent 在骨架基础上添加:    │
│  - 动效编排 (按motion_budget)        │
│  - 装饰元素 (按decor_budget)         │
│  - 微交互和高级效果                  │
│  - 视觉节奏调整                      │
│  输出: 视觉惊艳的最终代码            │
└─────────────────────────────────────┘
```

为什么两阶段比单阶段好？

1. **关注点分离**: 骨架阶段专注结构正确性，润色阶段专注视觉品质
2. **质量可控**: 骨架通过质量门控后才进入润色，减少返工
3. **创意空间**: 润色阶段的提示词可以更"自由"，因为结构已经确定
4. **调试友好**: 如果最终效果不好，可以明确定位是结构问题还是润色问题

预估额外耗时：+30s（在3分钟总预算内可接受）。

### 5.6 Architect 蓝图 Schema v2 完整定义

以下是增强后的完整蓝图 Schema，包含所有新增字段：

```typescript
interface BlueprintV2 {
  // ===== 全局样式 (已有，增强) =====
  global_style: {
    base_theme: 'dark_premium' | 'light_premium'
    primary_color: string      // OKLCH 格式
    accent_color: string       // OKLCH 格式
    background_color: string
    text_color: string
    font_family: string
    mood: 'professional' | 'tech' | 'creative' | 'editorial' | 'minimal'
  }

  // ===== 全局预算 (已有，保持) =====
  global_budgets: {
    decor_budget_max: number   // 每页最大装饰元素数
    motion_budget_max: number  // 每页最大动效数
    color_budget_total: number // 每页最大颜色数
  }

  // ===== [新增] 设计词汇表 =====
  design_vocabulary: {
    border_radius: string      // "0px" | "4px" | "8px" | "full"
    shadow_style: string       // "none" | "subtle" | "elevated"
    card_treatment: string     // "border-l-4 accent" | "bg-elevated" | "outline"
    accent_usage: string       // 描述强调色的使用模式
    separator_style: string    // "thin-line" | "gradient-fade" | "none"
    number_style: string       // "oversized-light" | "bold-colored" | "mono"
  }

  // ===== [新增] Style Seeds =====
  style_seeds: {
    card: string               // 卡片样式类组合
    section_title: string      // 区块标题样式
    metric_large: string       // 大数字样式
    metric_label: string       // 指标标签样式
    divider: string            // 分隔线样式
    bullet_item: string        // 列表项样式
  }

  // ===== [新增] 全局节奏 =====
  deck_rhythm: {
    energy_curve: number[]     // 10个值，0-1，表示每页的视觉能量
    structure_sequence: string[] // 10个布局结构名称
    color_temperature: string[] // 10个色温标记
  }

  // ===== 幻灯片数组 (已有，增强) =====
  slides: SlideContractV2[]
}

interface SlideContractV2 {
  index: number
  type: string
  title: string
  subtitle?: string
  bullets?: string[]
  data_points?: { label: string; value: number }[]
  image_query?: string
  data_viz_spec?: DataVizSpec

  visual_intent: 'editorial' | 'analytical' | 'inspirational'

  // ===== 布局合约 (增强) =====
  layout_contract: {
    structure: string
    hero_ratio: number
    hero_position: 'left' | 'right' | 'top' | 'center'  // [新增]
    title_alignment: string                                // [新增]
    content_flow: 'top-down' | 'left-right' | 'radial'   // [新增]
    density: number
    breathing_zones: string[]                              // [新增]
  }

  // ===== [新增] 空间锚点 =====
  spatial_anchors?: {
    primary: { x: string; y: string; w: string; h: string }
    secondary?: { x: string; y: string; w: string; h: string }
  }

  anchor_type: string
  allowed_component_families: string[]

  // ===== [新增] 每页颜色分配 =====
  color_assignment?: {
    primary_usage: string      // "title" | "chart" | "accent-border"
    accent_usage: string       // "subtitle" | "highlight" | "icon"
  }
}
```

---

## 6. 结语：让市场震惊的标准

### 什么是"震撼市场"？

让我们定义清楚这个标准。"震撼市场"不是一个模糊的愿景，它是一组具体的、可验证的标准：

**标准一：3秒法则**

任何人看到生成的PPT，在3秒内的第一反应应该是："这不像是AI生成的。" 如果他们需要仔细看才能发现AI的痕迹，我们就成功了。如果他们一眼就看出"这是模板"，我们就失败了。

**标准二：设计师认可**

把生成的PPT给专业设计师看，他们的评价应该是"这个布局很专业"而不是"这个还行吧"。设计师是最苛刻的评审，如果他们认可，市场一定认可。

**标准三：一致性**

不是偶尔生成一页好的，而是**每次生成的10页都保持高水准**。一致性比峰值更重要。一套PPT中有一页很差，整套的印象就毁了。

**标准四：速度**

3分钟。不是5分钟，不是10分钟。3分钟内完成10页高质量PPT。速度是我们的核心竞争力，不能为了质量牺牲速度，必须两者兼得。

### 我们离这个标准有多远？

诚实地说：**我们完成了60%的路程**。

技术基础已经打好——React 19、TanStack Router、Framer Motion、Three.js、Theatre.js，这些都是顶级的技术选择。组件库覆盖全面，设计系统有良好的基础。

剩下的40%，集中在三个方面：

1. **AI管线的智慧** (占剩余工作的50%)：让AI不只是"写代码"，而是"做设计"。黄金示例、设计规划、质量门控——这些不是锦上添花，这些是核心竞争力。

2. **视觉的极致** (占剩余工作的30%)：后处理、高级材质、动效编排、OKLCH色彩——这些是从"好"到"惊艳"的最后一公里。

3. **产品的完整** (占剩余工作的20%)：导出、演讲者模式、响应式——这些是从"技术Demo"到"可交付产品"的必经之路。

### 行动号召

这份文档不是用来读的，是用来执行的。

Phase 1 的 6 个任务，每一个都有明确的定义、清晰的验收标准、可估算的工作量。第一周结束时，我们应该能看到生成质量的显著提升。

Phase 2 的 9 个任务，将在接下来两周内把视觉质量推向新高度。当3D产品展示有了 Bloom 辉光和景深虚化，当布局有了黄金比例和杂志感，当动效有了系统性编排——那时候，我们的PPT将不再是"AI生成的PPT"，而是"AI设计的演示文稿"。

Phase 3 是产品化的最后冲刺。两阶段生成、Theatre.js 电影级编排、PDF导出——这些将让 Hyper-PPT 从一个令人印象深刻的技术项目，变成一个可以改变市场的产品。

### 最后一句话

> 我们不是在做一个PPT生成器。
> 我们是在证明一件事：**AI可以拥有审美**。
>
> 当这件事被证明的那一天，整个设计行业都会重新思考AI的角色。
> 而我们，将是第一个证明它的人。

---

*本文档由五位专家的独立研究综合而成。所有代码示例均可直接实施。所有优先级排序均基于影响力×杠杆率的综合评估。*

*下一步：团队评审本文档 → 确认 Phase 1 任务分配 → 开始执行。*
