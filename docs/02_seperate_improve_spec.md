# Hyper-PPT 2.0 重构规范

> AI 驱动的惊艳演示文稿生成系统
>
> 核心理念：**充分发挥 Coding Agent 的创造力与编程能力**

---

## 一、执行摘要

### 1.1 核心理念澄清

**错误理解** ❌
```
AI 生成 JSON 数据 → 预设渲染器映射显示
(限制了 AI 创造力，变成模板填充)
```

**正确理念** ✅
```
AI 充分发挥想象力 → 生成惊艳的 TSX 代码 + 可编辑数据
(用户后期可修改数据，但视觉创意完全由 AI 驱动)
```

### 1.2 架构目标

| 目标 | 描述 |
|:-----|:-----|
| **WOW Factor** | 一眼就让人惊叹的视觉效果 |
| **AI 创造力最大化** | 不限制 AI，让其自由发挥设计才华 |
| **数据可编辑** | 用户可修改 constants 中的文字/数字 |
| **视觉惊艳** | 动效、3D、渐变、微交互全部拉满 |
| **代码质量** | 可维护、类型安全、性能优化 |

### 1.3 新架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Hyper-PPT 2.0 架构                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Phase 1: Architect Agent (创意规划)                                 │
│  ┌─────────────────────────────────────────┐                        │
│  │  输入: 用户主题                           │                        │
│  │  输出: blueprint.json                     │                        │
│  │  - 全局风格 (色彩叙事、动效强度)            │                        │
│  │  - 每页视觉意图 + 创意自由度               │                        │
│  │  - freedom_level: high/medium/constrained │                        │
│  └─────────────────────────────────────────┘                        │
│                         │                                            │
│                         ▼                                            │
│  Phase 2: 10 Worker Agents (并行创作)                                │
│  ┌───────────────────────────────────────────────────────────┐      │
│  │  每个 Worker 收到:                                          │      │
│  │  - 视觉意图 + 创意自由度                                     │      │
│  │  - 2025 设计趋势知识 (本规范)                                │      │
│  │  - 组件库 API                                               │      │
│  │                                                             │      │
│  │  输出:                                                       │      │
│  │  - slide_X.data.ts (用户可编辑的数据)                         │      │
│  │  - slide_X.tsx (惊艳的布局/动效/3D 代码)                      │      │
│  └───────────────────────────────────────────────────────────┘      │
│                                                                      │
│  Phase 3: 用户微调                                                   │
│  ┌───────────────────────────────────────────────────────────┐      │
│  │  用户只需修改 slide_X.data.ts 中的文字/数字                   │      │
│  │  无需触碰复杂的 TSX 布局代码                                  │      │
│  │  PPT 实时反映内容变化                                        │      │
│  └───────────────────────────────────────────────────────────┘      │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 二、2025 设计趋势研究成果

> 以下研究成果来自 11 个并行调研智能体的深度分析

### 2.1 获奖演示设计核心原则

**极简公式**
```
内容占比: 30-40%
留白占比: 60-70%
每页焦点: 仅 1 个
```

**WOW Factor 要素**
| 要素 | 实现方式 |
|:-----|:---------|
| 视觉层次 | 标题比正文大 50%+，使用 3:1 缩放比 |
| 动态节奏 | 入场动画 + 错开延迟 (stagger) |
| 深度感 | 渐变背景 + 阴影 + 3D 元素 |
| 精准强调 | 每页 1 个高亮元素，颜色/尺寸突出 |
| 呼吸感 | 充足的 padding，不拥挤 |

### 2.2 GSAP 高级动画技术

**ScrollTrigger 模式**
```typescript
// 视差滚动效果
gsap.to('.parallax-layer', {
  y: () => -window.innerHeight * depth,
  ease: 'none',
  scrollTrigger: {
    trigger: '.section',
    start: 'top bottom',
    end: 'bottom top',
    scrub: true,  // 关键: 与滚动同步
  }
});
```

**文字逐字入场**
```typescript
// SplitText 字符动画
gsap.from(split.chars, {
  autoAlpha: 0,
  y: 50,
  rotationX: -90,
  transformOrigin: 'top center',
  stagger: 0.03,  // 每字符间隔
  duration: 0.6,
  ease: 'back.out(1.7)'
});
```

**时间线编排**
```typescript
const tl = gsap.timeline();
tl.from('.title', { y: -50, autoAlpha: 0 })
  .from('.subtitle', { y: 20, autoAlpha: 0 }, '-=0.3')  // 提前 0.3s 开始
  .from('.content', { y: 30, autoAlpha: 0, stagger: 0.1 }, '<0.1');  // 同时
```

### 2.3 Framer Motion 高级模式

**布局动画 (layoutId)**
```typescript
// 跨组件共享元素过渡
<motion.div layoutId="card-1" />  // 点击前
<motion.div layoutId="card-1" className="expanded" />  // 点击后，自动变形
```

**弹簧物理**
```typescript
const springConfig = {
  stiffness: 100,  // 刚度 - 越高越弹
  damping: 10,     // 阻尼 - 越低越弹
  mass: 1,         // 质量 - 越大越慢
};
```

**Variants 编排系统**
```typescript
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.3,
      when: 'beforeChildren',
    }
  }
};

const itemVariants = {
  hidden: { opacity: 0, y: 20, filter: 'blur(10px)' },
  visible: { opacity: 1, y: 0, filter: 'blur(0px)' }
};
```

### 2.4 数据可视化惊艳技术

**图表入场动画**
```typescript
// 柱状图逐条生长
<Bar
  animationBegin={index * 100}  // 错开开始
  animationDuration={600}
  animationEasing="ease-out"
/>
```

**数字滚动器**
```typescript
// 使用 spring 物理的数字动画
const count = useMotionValue(0);
const rounded = useTransform(count, Math.round);
animate(count, targetValue, { duration: 2 });
```

**玻璃拟态图表容器**
```css
.glass-chart {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 16px;
}
```

### 2.5 3D/WebGL 惊艳效果

**React Three Fiber 产品展示**
```typescript
import { Float, MeshTransmissionMaterial } from '@react-three/drei';

// 悬浮 + 自动旋转的产品模型
<Float speed={2} rotationIntensity={0.5} floatIntensity={1}>
  <mesh>
    <boxGeometry />
    <MeshTransmissionMaterial
      transmission={1}      // 玻璃透明
      thickness={0.5}       // 折射深度
      chromaticAberration={0.03}  // 彩虹边缘
    />
  </mesh>
</Float>
```

**粒子背景**
```typescript
// 使用 InstancedMesh 实现 5000+ 粒子 60fps
<instancedMesh args={[geometry, material, 5000]}>
  {/* 在 useFrame 中更新每个粒子位置 */}
</instancedMesh>
```

**后处理发光**
```typescript
import { EffectComposer, Bloom } from '@react-three/postprocessing';

<EffectComposer>
  <Bloom
    luminanceThreshold={0.6}
    intensity={1.5}
    radius={0.8}
  />
</EffectComposer>
```

### 2.6 排版与字体趋势

**2025 字体层级**
```css
--text-display-xl: clamp(6rem, 15vw, 12rem);   /* 超大标题 */
--text-display-lg: clamp(4rem, 10vw, 8rem);    /* 大标题 */
--text-h1: clamp(2.5rem, 5vw, 4rem);           /* H1 */
--text-body: clamp(1rem, 2vw, 1.25rem);        /* 正文 */

/* 紧凑行高用于大标题 */
--leading-tight: 0.85;
/* 负字间距用于大标题 */
--tracking-tight: -0.04em;
```

**动态排版效果**
```typescript
// 渐变文字
<span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-500 to-purple-500">
  Gradient Text
</span>

// 描边文字
<span style={{ WebkitTextStroke: '2px white', color: 'transparent' }}>
  Outline Text
</span>

// 遮罩揭示
<motion.div
  initial={{ clipPath: 'inset(0 100% 0 0)' }}
  animate={{ clipPath: 'inset(0 0 0 0)' }}
>
  Reveal Text
</motion.div>
```

### 2.7 2025 配色系统

**暗色高级主题**
```css
/* 背景层级 (不用纯黑) */
--bg-base: #09090B;       /* 最深层 */
--bg-raised: #18181B;     /* 卡片背景 */
--bg-elevated: #27272A;   /* 悬浮层 */

/* 文字层级 */
--text-primary: #FAFAFA;   /* 主文字 */
--text-secondary: #A1A1AA; /* 次要文字 */
--text-muted: #71717A;     /* 辅助文字 */

/* 强调色 */
--accent-blue: #60A5FA;
--accent-emerald: #34D399;
--accent-amber: #D4A574;
```

**Mesh 渐变背景**
```css
.mesh-gradient {
  background-color: #09090B;
  background-image:
    radial-gradient(at 40% 20%, hsla(220, 80%, 60%, 0.15) 0px, transparent 50%),
    radial-gradient(at 80% 0%, hsla(280, 50%, 50%, 0.10) 0px, transparent 50%),
    radial-gradient(at 0% 100%, hsla(30, 70%, 50%, 0.08) 0px, transparent 50%);
}
```

**发光效果 (用于强调)**
```css
.glow-blue {
  box-shadow:
    0 0 20px rgba(96, 165, 250, 0.15),
    0 0 40px rgba(96, 165, 250, 0.08),
    0 0 60px rgba(96, 165, 250, 0.04);
}
```

### 2.8 微交互设计

**按钮悬停效果**
```typescript
<motion.button
  whileHover={{
    scale: 1.05,
    boxShadow: '0 0 30px rgba(96, 165, 250, 0.3)'
  }}
  whileTap={{ scale: 0.98 }}
  transition={{ type: 'spring', stiffness: 400, damping: 17 }}
>
  Hover Me
</motion.button>
```

**卡片悬停升起**
```typescript
<motion.div
  whileHover={{
    y: -8,
    boxShadow: '0 20px 40px rgba(0, 0, 0, 0.3)'
  }}
  transition={{ duration: 0.3, ease: [0.22, 1, 0.36, 1] }}
>
  Card Content
</motion.div>
```

**磁吸效果**
```typescript
const handleMouseMove = (e) => {
  const rect = buttonRef.current.getBoundingClientRect();
  const x = (e.clientX - rect.left - rect.width / 2) * 0.3;
  const y = (e.clientY - rect.top - rect.height / 2) * 0.3;
  gsap.to(buttonRef.current, { x, y, duration: 0.4 });
};
```

### 2.9 滚动驱动动画

**CSS 原生滚动时间轴**
```css
@keyframes scroll-reveal {
  from { opacity: 0; transform: translateY(50px); }
  to { opacity: 1; transform: translateY(0); }
}

.scroll-reveal {
  animation: scroll-reveal linear;
  animation-timeline: view();
  animation-range: entry 0% cover 40%;
}
```

**Framer Motion 滚动视差**
```typescript
const { scrollYProgress } = useScroll({ target: ref });
const y = useTransform(scrollYProgress, [0, 1], [-100, 100]);
const opacity = useTransform(scrollYProgress, [0, 0.5, 1], [0, 1, 0]);

<motion.div style={{ y, opacity }}>
  Parallax Content
</motion.div>
```

**全页滚动吸附**
```css
.presentation-container {
  scroll-snap-type: y mandatory;
  scroll-behavior: smooth;
}

.slide {
  scroll-snap-align: start;
  scroll-snap-stop: always;
}
```

---

## 三、Worker 创意自由度系统

### 3.1 Freedom Level 定义

| Level | 布局 | 动画 | 3D | 适用场景 |
|:------|:-----|:-----|:---|:---------|
| **high** | 非对称、破格、创意布局 | 强烈、戏剧性、多层编排 | 必须使用 | cover, hook, cta |
| **medium** | 标准模式 + 创意变体 | 适中、优雅 | 可选 | solution, product |
| **constrained** | 严格遵循 layout_contract | 最小化、可预测 | 禁止 | problem, proof (数据可读性优先) |

### 3.2 每页类型的推荐配置

```typescript
const SLIDE_CREATIVE_CONFIG = {
  cover: {
    freedom_level: 'high',
    must_have: ['background_image', 'cinematic_entrance'],
    animation_intensity: 'dramatic',
    recommend_3d: true,
  },
  hook: {
    freedom_level: 'high',
    must_have: ['big_number_animation', 'impact_visual'],
    animation_intensity: 'dramatic',
    recommend_3d: true,
  },
  problem: {
    freedom_level: 'constrained',
    must_have: ['chart', 'clear_hierarchy'],
    animation_intensity: 'subtle',
    recommend_3d: false,
  },
  insight: {
    freedom_level: 'medium',
    must_have: ['chart', 'key_metric'],
    animation_intensity: 'moderate',
    recommend_3d: false,
  },
  solution: {
    freedom_level: 'medium',
    must_have: ['step_reveal', 'image_or_icon'],
    animation_intensity: 'moderate',
    recommend_3d: true,
  },
  product: {
    freedom_level: 'high',
    must_have: ['3d_model', 'feature_highlight'],
    animation_intensity: 'dramatic',
    recommend_3d: true,  // 必须
  },
  proof: {
    freedom_level: 'constrained',
    must_have: ['data_comparison', 'animated_numbers'],
    animation_intensity: 'subtle',
    recommend_3d: false,
  },
  roadmap: {
    freedom_level: 'medium',
    must_have: ['timeline', 'phase_markers'],
    animation_intensity: 'moderate',
    recommend_3d: false,
  },
  team: {
    freedom_level: 'medium',
    must_have: ['avatar_cards', 'hover_expand'],
    animation_intensity: 'subtle',
    recommend_3d: false,
  },
  cta: {
    freedom_level: 'high',
    must_have: ['glowing_button', 'impact_statement'],
    animation_intensity: 'dramatic',
    recommend_3d: true,
  },
};
```

---

## 四、文件结构与数据分离

### 4.1 双文件模式

每个 slide 由两个文件组成：

```
src/routes/
├── slide_1.data.ts      # 用户可编辑的数据
├── slide_1.tsx          # AI 生成的惊艳布局代码
├── slide_2.data.ts
├── slide_2.tsx
└── ...
```

### 4.2 数据文件模板 (.data.ts)

```typescript
// src/routes/slide_1.data.ts

export const slideData = {
  // === 用户可编辑区域 ===
  title: '智能城市交通系统',
  subtitle: '构建未来出行的智慧蓝图',

  // 图片搜索词 (英文)
  imageQuery: 'futuristic smart city traffic aerial view',

  // === 以下由 Architect 生成，用户通常不修改 ===
  type: 'cover' as const,
  accentColor: '#60a5fa',
} as const;

export type SlideData = typeof slideData;
```

### 4.3 布局文件模板 (.tsx)

```typescript
// src/routes/slide_1.tsx
import { createFileRoute } from '@tanstack/react-router'
import { motion } from 'framer-motion'
import { slideData } from './slide_1.data'
import { SlideWrapper, BackgroundImage, AnimatedText } from '@/components'

function SlideCover() {
  // 从数据文件读取内容
  const { title, subtitle, imageQuery, accentColor } = slideData;

  return (
    <SlideWrapper>
      <BackgroundImage query={imageQuery} overlay overlayOpacity={0.55}>
        {/* AI 生成的创意布局代码 */}
        <div className="relative z-10 h-full flex flex-col justify-center px-20 py-16">

          {/* 装饰性渐变光球 */}
          <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-blue-500/20 rounded-full blur-3xl" />

          {/* 动态标题入场 */}
          <motion.h1
            className="text-7xl lg:text-9xl font-black tracking-tighter text-white"
            initial={{ opacity: 0, y: 50, filter: 'blur(10px)' }}
            animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
            transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
          >
            {title}
          </motion.h1>

          {/* 副标题延迟入场 */}
          <motion.p
            className="text-2xl text-white/80 mt-6 max-w-2xl"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
          >
            {subtitle}
          </motion.p>

          {/* 强调色装饰线 */}
          <motion.div
            className="mt-12 h-1 rounded-full origin-left"
            style={{ backgroundColor: accentColor }}
            initial={{ scaleX: 0, width: 100 }}
            animate={{ scaleX: 1 }}
            transition={{ delay: 0.5, duration: 0.6 }}
          />
        </div>
      </BackgroundImage>
    </SlideWrapper>
  );
}

export const Route = createFileRoute('/slide_1')({
  component: SlideCover,
});
```

### 4.4 核心原则

1. **数据文件 (.data.ts)**
   - 纯 TypeScript 对象
   - 用户可直接修改文字、数字、图片关键词
   - 使用 `as const` 确保类型推断

2. **布局文件 (.tsx)**
   - AI 自由发挥创意
   - 包含所有视觉效果：动画、3D、渐变、微交互
   - 从 `.data.ts` 导入数据
   - 用户通常不需要修改

---

## 五、Architect Prompt 增强

### 5.1 新增创意指导字段

```json
{
  "global_style": {
    "base_theme": "dark_premium",
    "primary_color": "#3b82f6",
    "accent_color": "#60a5fa",
    "typography_mode": "editorial",

    // 新增: 创意指导
    "creative_direction": {
      "mood": "dramatic",
      "motion_intensity": "high",
      "use_3d": true,
      "color_narrative": "从冷色(问题)过渡到暖色(解决方案)",
      "visual_metaphor": "科技与人文的融合"
    }
  },

  "global_budgets": {
    "color_budget_total": 3,
    "decor_budget_max": 2,
    "motion_budget_max": 8,  // 提高动画预算
    "loop_animation_allowed": false,
    "3d_scenes_max": 4  // 新增: 最多 4 页使用 3D
  },

  "slides": [
    {
      "index": 1,
      "type": "cover",
      "freedom_level": "high",  // 关键: 创意自由度
      "must_have_effects": ["cinematic_entrance", "parallax_background"],
      "visual_intent": "dramatic",
      // ... 其他字段
    }
  ]
}
```

### 5.2 Worker Prompt 增强

```markdown
# Worker V2 - 惊艳视觉创作者

## 你的角色
你是顶尖的前端视觉创作者，你的作品让人一眼就说："哇！"

## 创意自由度: {{freedom_level}}

### 如果 freedom_level = "high":
- 打破常规布局，使用非对称设计
- 使用戏剧性动画 (旋转、缩放、模糊过渡)
- 必须使用 3D 元素或粒子效果
- 可以使用全屏图片、渐变背景、光效

### 如果 freedom_level = "medium":
- 在标准布局基础上添加创意元素
- 使用优雅但不夸张的动画
- 3D 可选，推荐使用微交互

### 如果 freedom_level = "constrained":
- 严格遵循 layout_contract
- 动画最小化，仅用于入场
- 禁止 3D，优先数据可读性

## 必须实现的效果
{{must_have_effects}}

## 2025 设计趋势 (必须应用)
1. Mesh 渐变背景 (而非纯色)
2. 逐字/逐词入场动画
3. 悬停微交互 (卡片升起、按钮发光)
4. 弹簧物理动画 (不是线性)
5. 玻璃拟态效果 (blur + 半透明)
6. 3D 元素增强深度感

## 禁止行为
- 不要使用 Inter, Roboto 等过于常见的字体
- 不要使用纯黑背景 (#000000)
- 不要让所有元素同时入场
- 不要使用默认阴影，要用彩色阴影
- 不要生成"AI 审美" (千篇一律的紫色渐变)
```

---

## 六、基础设施现状分析

> 以下分析来自 3 个并行探索智能体对项目依赖、组件库、CSS 架构的深度审计

### 6.1 依赖包状态

#### 缺失的关键包

| 包名 | 目标版本 | 用途 | 影响 |
|:-----|:---------|:-----|:-----|
| `gsap` | 3.14.2 | 高级动画引擎 | 无法实现 SplitText 逐字动画、ScrollTrigger |
| `@gsap/react` | 2.1.0 | GSAP React 集成 | 无法在 React 中优雅使用 GSAP hooks |
| `@react-three/postprocessing` | 3.0.4 | 3D 后处理效果 | 无法实现 Bloom 发光、色差等效果 |
| `postprocessing` | 6.36.4 | 后处理核心库 | @react-three/postprocessing 的依赖 |

> **好消息**: GSAP 已全面免费开放，包括 SplitText、ScrollTrigger、MorphSVG 等高级插件！

#### 可选更新的包

| 包名 | 当前版本 | 最新版本 | 风险级别 | 建议 |
|:-----|:---------|:---------|:---------|:-----|
| `three` | 0.175.0 | 0.182.0 | 🟢 低 | 推荐更新，性能优化 |
| `vite` | 6.4.1 | 7.3.0 | 🟡 中 | 需测试兼容性 |
| `@vitejs/plugin-react` | 4.7.0 | 5.1.2 | 🟡 中 | 配合 Vite 升级 |
| `recharts` | 2.15.3 | 3.x | 🔴 高 | 暂不升级，API 变化大 |

### 6.2 CSS 架构问题

#### 当前状态

```
src/index.css — 327 行单文件
├── CSS 变量定义 (~70 行)
├── Reset 样式 (~15 行)
├── Typography 工具类 (~40 行)
├── Color 工具类 (~30 行)
├── Glow 效果 (~25 行)
├── Animations (@keyframes) (~50 行)
├── Background 图案 (~30 行)
├── Slide 布局 (~30 行)
└── Glass 效果 (~25 行)
```

#### 问题清单

| 问题 | 影响 | 解决方案 |
|:-----|:-----|:---------|
| 单文件过大 | 难以维护和查找 | 拆分为模块化 CSS |
| 无响应式排版 | 字体大小不适配不同屏幕 | 使用 `clamp()` 函数 |
| 缺少动画时序变量 | 动画时间硬编码 | 添加 `--duration-*` 变量 |
| 无 `tailwind.config.ts` | 无法扩展 Tailwind 主题 | 创建配置文件 |
| 2025 设计变量缺失 | 颜色系统不完整 | 添加 `--bg-base`, `--bg-raised` 等 |

#### 目标结构

```
src/styles/
├── _tokens.css         # CSS 变量 (颜色、字体、间距、时序)
├── _base.css           # Reset + 基础样式
├── _typography.css     # 排版工具类 + clamp() 响应式
├── _animations.css     # @keyframes + 动画工具类
├── _glass.css          # 玻璃拟态效果
├── _glow.css           # 发光效果
└── index.css           # @import 入口文件
```

### 6.3 动画架构问题

#### 当前状态

```typescript
// ❌ 问题: 相同的 variants 在 10 个 slide 文件中重复定义
// slide_1.tsx
const fadeUpVariants = { initial: { opacity: 0, y: 20 }, animate: { ... } }

// slide_2.tsx
const fadeUpVariants = { initial: { opacity: 0, y: 20 }, animate: { ... } }

// slide_3.tsx ... 重复 ...
```

#### 解决方案: 集中式 Variants 库

```typescript
// src/animations/variants.ts (新建)
export const containerVariants = {
  initial: {},
  animate: { transition: { staggerChildren: 0.1, delayChildren: 0.1 } },
}

export const fadeUpVariants = {
  initial: { opacity: 0, y: 20 },
  animate: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] }
  },
}

export const blurFocusVariants = {
  initial: { opacity: 0, filter: 'blur(10px)' },
  animate: { opacity: 1, filter: 'blur(0px)', transition: { duration: 0.8 } },
}

export const scalePopVariants = {
  initial: { opacity: 0, scale: 0.9 },
  animate: {
    opacity: 1,
    scale: 1,
    transition: { duration: 0.5, ease: [0.34, 1.56, 0.64, 1] }
  },
}

export const lineDrawVariants = {
  initial: { scaleX: 0, originX: 0 },
  animate: { scaleX: 1, transition: { duration: 0.8, ease: [0.22, 1, 0.36, 1] } },
}

export const slideLeftVariants = {
  initial: { opacity: 0, x: -40 },
  animate: { opacity: 1, x: 0, transition: { duration: 0.6 } },
}

export const slideRightVariants = {
  initial: { opacity: 0, x: 40 },
  animate: { opacity: 1, x: 0, transition: { duration: 0.6 } },
}
```

### 6.4 组件库差距分析

#### 现有组件 (59 个)

| 类别 | 组件数 | 代表组件 |
|:-----|:-------|:---------|
| 布局 | 1 | SlideWrapper |
| 动画文本 | 3 | AnimatedText, AnimatedNumber, AnimatedList |
| 装饰元素 | 5 | DeconLine, FloatingShape, GradientOrb, GeometricBackground, BreakFrameBox |
| 图表 | 10 | SimpleLineChart, SimpleBarChart, SimplePieChart, MetricCard, GaugeChart... |
| 3D | 8 | Model3DShowcase, ExplodedView3D, Scene3DDeco, Floating3DShapes, Icon3D... |
| 图片 | 6 | UnsplashImage, HeroImage, ImageContentSplit, ImageGrid, BackgroundImage, ImageCard |

#### 缺失组件 (2025 设计趋势所需)

| 优先级 | 组件 | 用途 | 依赖 |
|:-------|:-----|:-----|:-----|
| 🔴 HIGH | `KineticText` | 逐字/逐词入场动画 | gsap, @gsap/react |
| 🔴 HIGH | `GlowButton` | 发光悬停按钮 (CTA 页) | framer-motion |
| 🔴 HIGH | `MeshGradientBg` | Mesh 渐变背景 | CSS |
| 🟡 MEDIUM | `Timeline` | 路线图时间线组件 | framer-motion |
| 🟡 MEDIUM | `TeamCard` | 团队成员卡片 | framer-motion |
| 🟡 MEDIUM | `GlassChartContainer` | 玻璃拟态图表容器 | CSS |
| 🟡 MEDIUM | `ParallaxLayer` | 滚动视差层 | framer-motion |
| 🟡 MEDIUM | `ParticleField` | 3D 粒子背景 | @react-three/fiber |
| 🟡 MEDIUM | `PostProcessingEffects` | 3D 后处理封装 | @react-three/postprocessing |

### 6.5 项目结构差距

#### 当前结构

```
src/
├── main.tsx
├── index.css           # 单文件 327 行
├── routeTree.gen.ts
├── routes/             # 10 个 slide 文件
└── components/         # 59 个组件
```

#### 目标结构

```
src/
├── main.tsx
├── routeTree.gen.ts
├── styles/             # [新建] 模块化 CSS
│   ├── _tokens.css
│   ├── _base.css
│   ├── _typography.css
│   ├── _animations.css
│   ├── _glass.css
│   └── index.css
├── animations/         # [新建] 动画相关
│   ├── variants.ts     # Framer Motion variants 库
│   └── index.ts
├── hooks/              # [新建] 自定义 hooks
│   ├── useGSAP.ts      # GSAP React hook 封装
│   └── index.ts
├── data/               # [新建] 数据文件目录
│   └── slide_X.data.ts
├── routes/
│   └── slide_X.tsx
└── components/         # [增强] 新增 9 个组件
    ├── KineticText.tsx
    ├── GlowButton.tsx
    ├── MeshGradientBg.tsx
    ├── Timeline.tsx
    ├── TeamCard.tsx
    ├── GlassChartContainer.tsx
    ├── ParallaxLayer.tsx
    ├── ParticleField.tsx
    ├── PostProcessingEffects.tsx
    └── index.ts        # 更新导出
```

---

## 七、视觉效果差距分析

### 7.1 当前 WOW 因子评分

| 类别 | 当前 | 潜力 | 差距 |
|:-----|:-----|:-----|:-----|
| 动画复杂度 | 4/10 | 9/10 | +125% |
| 视觉层次 | 5/10 | 9/10 | +80% |
| 3D 集成 | 2/10 | 8/10 | +300% |
| 微交互 | 1/10 | 8/10 | +700% |
| 颜色叙事 | 3/10 | 9/10 | +200% |
| **整体 WOW** | **3.3/10** | **8.7/10** | **+163%** |

### 7.2 关键改进点

| 改进点 | 当前状态 | 目标状态 |
|:-------|:---------|:---------|
| 背景 | 纯色 `#0f172a` | Mesh 渐变 + 光球装饰 |
| 标题入场 | 简单淡入 | 逐字揭示 + 模糊过渡 |
| 图表 | 静态显示 | 逐条生长 + 数字滚动 |
| 3D | 仅 2/10 页使用 | 4/10 页使用 |
| 悬停 | 无 | 卡片升起、发光效果 |
| 颜色 | 单一强调色 | 每页类型专属色彩情绪 |

---

## 八、组件库增强建议

### 8.1 新增动画组件

```typescript
// src/components/KineticText.tsx
// 逐字入场动画
interface KineticTextProps {
  text: string;
  variant: 'character' | 'word' | 'line';
  effect: 'slide' | 'fade' | 'blur' | 'rotate';
  stagger?: number;
  delay?: number;
}

// src/components/GlowButton.tsx
// 发光按钮
interface GlowButtonProps {
  children: React.ReactNode;
  glowColor?: string;
  pulseAnimation?: boolean;
}

// src/components/ParallaxLayer.tsx
// 视差层
interface ParallaxLayerProps {
  children: React.ReactNode;
  speed: number;  // -1 to 1
}

// src/components/MeshGradientBg.tsx
// Mesh 渐变背景
interface MeshGradientBgProps {
  colors: [string, string, string];
  animated?: boolean;
}
```

### 8.2 增强现有图表组件

```typescript
// Charts.tsx 增强

// 新增: 图表入场动画包装器
export function AnimatedChartWrapper({
  children,
  revealDirection = 'bottom',
  stagger = 0.08
}) {
  // 使用 Intersection Observer 触发动画
}

// 新增: 玻璃拟态容器
export function GlassChartContainer({ children }) {
  return (
    <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl p-6">
      {children}
    </div>
  );
}

// 增强: AnimatedNumber 添加完成回调
export function AnimatedNumber({
  value,
  onComplete,
  springConfig = { stiffness: 60, damping: 18 }
}) {
  // 数字动画完成后触发脉冲效果
}
```

### 8.3 3D 组件增强

```typescript
// src/components/Scene3DEnhanced.tsx

// 新增: 粒子背景
export function ParticleField({
  count = 2000,
  color = '#60a5fa',
  speed = 0.5
});

// 新增: 玻璃材质
export function GlassOrb({
  radius = 1,
  transmission = 0.95,
  chromaticAberration = 0.03
});

// 新增: 后处理效果
export function PostProcessingEffects({
  bloom = true,
  bloomIntensity = 1.5
});
```

---

## 九、性能优化指南

### 9.1 60fps 保证

**仅动画化 GPU 加速属性**
```typescript
// 好 - GPU 加速
transform: translateX() translateY() scale() rotate()
opacity
filter: blur()

// 避免 - 触发重排
width, height, margin, padding, top, left
```

**will-change 管理**
```typescript
// 动画开始前添加
element.style.willChange = 'transform, opacity';

// 动画结束后移除
element.style.willChange = 'auto';
```

### 9.2 3D 性能优化

```typescript
// 按需渲染
<Canvas frameloop="demand" />

// 使用实例化渲染
<instancedMesh args={[geometry, material, 1000]} />

// 几何体/材质复用
const sharedGeometry = useMemo(() => new BoxGeometry(1, 1, 1), []);
const sharedMaterial = useMemo(() => new MeshStandardMaterial(), []);
```

### 9.3 减少运动偏好支持

```typescript
import { useReducedMotion } from 'framer-motion';

function AnimatedComponent() {
  const shouldReduceMotion = useReducedMotion();

  const variants = shouldReduceMotion
    ? { hidden: { opacity: 0 }, visible: { opacity: 1 } }
    : { hidden: { opacity: 0, y: 50 }, visible: { opacity: 1, y: 0 } };

  return <motion.div variants={variants} />;
}
```

---

## 十、实施检查清单

### Phase 0: 基础设施准备 (新增)

#### 依赖安装
- [ ] `npm install gsap @gsap/react` — GSAP 动画引擎
- [ ] `npm install @react-three/postprocessing postprocessing` — 3D 后处理
- [ ] (可选) `npm update three @types/three` — 更新 Three.js

#### CSS 架构重构
- [ ] 创建 `src/styles/` 目录
- [ ] 拆分 `index.css` 为模块化文件 (`_tokens.css`, `_base.css`, etc.)
- [ ] 添加 2025 设计系统变量 (`--bg-base`, `--text-display-xl`, etc.)
- [ ] 添加响应式排版 `clamp()` 函数
- [ ] 创建 `tailwind.config.ts` 主题扩展

#### 动画架构
- [ ] 创建 `src/animations/variants.ts` — 集中式 Framer Motion variants
- [ ] 创建 `src/hooks/useGSAP.ts` — GSAP React hook 封装
- [ ] 更新 `src/animations/index.ts` 导出

#### 项目结构
- [ ] 创建 `src/data/` 目录 (用于 `.data.ts` 文件)
- [ ] 更新 `main.tsx` 导入路径

### Phase 1: 基础设施

- [ ] 创建 `.data.ts` + `.tsx` 双文件模板
- [ ] 更新 Architect prompt 添加创意指导字段
- [ ] 更新 Worker prompt 添加 2025 设计趋势知识

### Phase 2: 组件增强

- [ ] KineticText - 逐字入场动画
- [ ] GlowButton - 发光按钮
- [ ] MeshGradientBg - Mesh 渐变背景
- [ ] ParallaxLayer - 视差层
- [ ] GlassChartContainer - 玻璃拟态容器

### Phase 3: 3D 增强

- [ ] ParticleField - 粒子背景
- [ ] GlassOrb - 玻璃材质球体
- [ ] PostProcessingEffects - 后处理发光

### Phase 4: 动画增强

- [ ] 图表逐条生长动画
- [ ] 数字滚动完成脉冲
- [ ] 卡片悬停升起效果
- [ ] 按钮悬停发光效果

### Phase 5: Worker 模板

- [ ] 为每种 slide type 创建参考实现
- [ ] 确保 freedom_level 正确应用
- [ ] 验证 must_have_effects 都已实现

---

## 十一、总结

### 核心理念

```
❌ 错误: AI 生成 JSON → 固定渲染器映射
✅ 正确: AI 发挥创意 → 生成惊艳代码 → 数据可编辑
```

### 关键改进

1. **AI 创意最大化**: Worker 根据 freedom_level 自由发挥
2. **2025 设计趋势**: Mesh 渐变、逐字动画、3D、微交互
3. **数据可编辑**: 用户修改 `.data.ts`，布局代码不变
4. **WOW Factor +163%**: 从 3.3/10 提升到 8.7/10

### 基础设施改进 (新增)

| 指标 | 优化前 | 优化后 |
|:-----|:-------|:-------|
| 动画复杂度 | 4/10 | 8/10 |
| 3D 效果 | 2/10 | 7/10 |
| 微交互 | 1/10 | 7/10 |
| CSS 可维护性 | 单文件 327 行 | 模块化 6 文件 |
| 动画复用性 | 0% (每个 slide 重复) | 100% (variants 库) |
| AI Worker 可用组件 | 59 个 | 68+ 个 |

### 最终效果

用户看到生成的 PPT 时会说：

> "哇！这个 PPT 真厉害！动效好流畅，设计好精致！"

而不是：

> "嗯，还行，看起来像模板填充的。"

---

## 附录: 参考资源

### 研究来源
- Anthropic Claude Frontend Design Skills
- GSAP ScrollTrigger Documentation
- Framer Motion Advanced Patterns
- Three.js / React Three Fiber Docs
- 2025 UI/UX Design Trend Reports
- Award-Winning Pitch Deck Examples

### 推荐学习
- [GSAP ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)
- [Framer Motion Variants](https://motion.dev/docs/react-variants)
- [Three.js Journey](https://threejs-journey.com/)
- [Codrops Tutorials](https://tympanus.net/codrops/)

### 重要更新

> **GSAP 全面免费** (2024年底)
>
> GreenSock 宣布 GSAP 及所有插件 (包括 SplitText, MorphSVG, DrawSVG, ScrollSmoother 等)
> 全部免费开放使用！这意味着我们可以无成本使用顶级动画能力。
>
> - 官方公告: [GSAP Goes Free](https://gsap.com/blog/gsap-goes-free/)
> - 安装: `npm install gsap @gsap/react`

---

## 附录 B: 文件清单

### 新建文件清单

| 文件路径 | 用途 | 优先级 |
|:---------|:-----|:-------|
| `src/styles/_tokens.css` | CSS 变量 (2025 设计系统) | 🟡 MEDIUM |
| `src/styles/_base.css` | Reset + 基础样式 | 🟡 MEDIUM |
| `src/styles/_typography.css` | 排版工具类 | 🟡 MEDIUM |
| `src/styles/_animations.css` | @keyframes 动画 | 🟡 MEDIUM |
| `src/styles/_glass.css` | 玻璃拟态效果 | 🟡 MEDIUM |
| `src/styles/_glow.css` | 发光效果 | 🟡 MEDIUM |
| `src/styles/index.css` | CSS 入口 (@import) | 🟡 MEDIUM |
| `src/animations/variants.ts` | Framer Motion variants 库 | 🔴 HIGH |
| `src/animations/index.ts` | 动画模块导出 | 🔴 HIGH |
| `src/hooks/useGSAP.ts` | GSAP React hook | 🔴 HIGH |
| `src/hooks/index.ts` | Hooks 导出 | 🟢 LOW |
| `src/components/KineticText.tsx` | 逐字动画组件 | 🔴 HIGH |
| `src/components/GlowButton.tsx` | 发光按钮组件 | 🔴 HIGH |
| `src/components/MeshGradientBg.tsx` | Mesh 渐变背景 | 🔴 HIGH |
| `src/components/Timeline.tsx` | 时间线组件 | 🟡 MEDIUM |
| `src/components/TeamCard.tsx` | 团队卡片组件 | 🟡 MEDIUM |
| `src/components/GlassChartContainer.tsx` | 玻璃图表容器 | 🟡 MEDIUM |
| `src/components/ParallaxLayer.tsx` | 视差层组件 | 🟡 MEDIUM |
| `src/components/ParticleField.tsx` | 3D 粒子背景 | 🟡 MEDIUM |
| `src/components/PostProcessingEffects.tsx` | 3D 后处理 | 🟡 MEDIUM |
| `tailwind.config.ts` | Tailwind 主题扩展 | 🟡 MEDIUM |

### 修改文件清单

| 文件路径 | 修改内容 |
|:---------|:---------|
| `package.json` | 添加 gsap, @gsap/react, postprocessing 依赖 |
| `src/index.css` | 改为 `@import './styles/index.css'` |
| `src/main.tsx` | 更新 CSS 导入路径 |
| `src/components/index.ts` | 添加新组件导出 |
| `src/components/Charts.tsx` | 添加入场动画配置 |
| `src/components/AnimatedText.tsx` | 添加 splitType 逐字模式 |
| `src/components/ThreeElements.tsx` | 集成 Bloom 效果 |
