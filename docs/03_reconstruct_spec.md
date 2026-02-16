# Hyper-PPT 2.0 完整技术规范

> 合并自: 01_SDK_IMPROVE_SPEC.md + 02_seperate_improve_SPEC.md
>
> 创建日期: 2024-12-31
>
> 核心理念: **充分发挥 Coding Agent 的创造力与编程能力 + 工程约束保障代码质量**

---

## 目录

1. [执行摘要](#一执行摘要)
2. [项目架构](#二项目架构)
3. [2025设计趋势研究](#三2025设计趋势研究)
4. [Worker创意自由度系统](#四worker创意自由度系统)
5. [文件结构与数据分离](#五文件结构与数据分离)
6. [关键Bug分析](#六关键bug分析)
7. [SDK能力与验证机制](#七sdk能力与验证机制)
8. [重试机制设计](#八重试机制设计)
9. [Prompt增强](#九prompt增强)
10. [基础设施现状分析](#十基础设施现状分析)
11. [组件库增强](#十一组件库增强)
12. [性能优化指南](#十二性能优化指南)
13. [统一实施路线图](#十三统一实施路线图)
14. [预期效果](#十四预期效果)
15. [附录](#附录)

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

### 1.3 约束条件

| 约束 | 值 | 说明 |
|:-----|:---|:-----|
| **时间限制** | < 3 分钟 (180s) | 总生成时间目标 |
| **成功率目标** | ≥ 90% | 当前约 80%，需提升 |
| **架构约束** | 1 Architect + 10 Workers | 保持并行模式 |

### 1.4 最终方案选择

经过 17 个专家智能体的深度分析和讨论，最终选择 **渐进式增强方案**:

```
✅ 选择: 本地验证 + 重试机制 + max_turns 适度提升
❌ 放弃: ClaudeSDKClient 全面重构 (风险高、时间成本大)
```

---

## 二、项目架构

### 2.1 新架构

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
│                         │                                            │
│                         ▼                                            │
│  Phase 2.5: 本地验证 + 重试 [新增]                                   │
│  ┌───────────────────────────────────────────────────────────┐      │
│  │  验证: validate_slide_tsx() — Python正则验证结构             │      │
│  │  重试: 验证失败时构建修复Prompt，max_attempts=2              │      │
│  └───────────────────────────────────────────────────────────┘      │
│                         │                                            │
│                         ▼                                            │
│  Phase 3: 用户微调                                                   │
│  ┌───────────────────────────────────────────────────────────┐      │
│  │  用户只需修改 slide_X.data.ts 中的文字/数字                   │      │
│  │  无需触碰复杂的 TSX 布局代码                                  │      │
│  │  PPT 实时反映内容变化                                        │      │
│  └───────────────────────────────────────────────────────────┘      │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 时间预算分析

#### 当前时间分布

```
总时间: ~150s

Architect: 60s
├─ API 调用: 50s
├─ JSON 解析: 5s
└─ 文件写入: 5s

Workers (并行): 90s
├─ Prompt 文件写入: 5s
├─ API 调用: 70s
├─ 响应处理: 10s
└─ 文件写入: 5s
```

#### 优化后时间分布

```
总时间: ~161s (+11s)

Architect: 65s (+5s)
├─ API 调用 (2轮): 55s
├─ JSON 解析: 5s
└─ 文件写入: 5s

Workers (并行): 95s (+5s)
├─ Prompt 文件写入: 5s
├─ API 调用 (含重试): 75s
├─ 本地验证: <1s
├─ 响应处理: 10s
└─ 文件写入: 5s

本地验证: <1s
```

#### 时间约束验证

| 指标 | 限制 | 优化后 | 状态 |
|------|------|--------|------|
| 总时间 | < 180s | 161s | ✅ 通过 |
| Architect | ≤ 60s | 65s | ⚠️ 略超 |
| Workers | ≤ 90s | 95s | ⚠️ 略超 |

**结论**: 总时间仍在 3 分钟限制内，单阶段略超可接受。

---

## 三、2025设计趋势研究

> 以下研究成果来自 11 个并行调研智能体的深度分析

### 3.1 获奖演示设计核心原则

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

### 3.2 GSAP 高级动画技术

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

### 3.3 Framer Motion 高级模式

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

### 3.4 数据可视化惊艳技术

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

### 3.5 3D/WebGL 惊艳效果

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

### 3.6 排版与字体趋势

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

### 3.7 2025 配色系统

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

### 3.8 微交互设计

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

### 3.9 滚动驱动动画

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

## 四、Worker创意自由度系统

### 4.1 Freedom Level 定义

| Level | 布局 | 动画 | 3D | 适用场景 |
|:------|:-----|:-----|:---|:---------|
| **high** | 非对称、破格、创意布局 | 强烈、戏剧性、多层编排 | 必须使用 | cover, hook, cta |
| **medium** | 标准模式 + 创意变体 | 适中、优雅 | 可选 | solution, product |
| **constrained** | 严格遵循 layout_contract | 最小化、可预测 | 禁止 | problem, proof (数据可读性优先) |

### 4.2 每页类型的推荐配置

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

### 4.3 工程约束边界

无论 freedom_level 为何值，以下工程约束**不可打破**：

| 约束 | 原因 | 适用范围 |
|:-----|:-----|:---------|
| 第一行必须是 `import { createFileRoute }` | TanStack Router 要求 | 所有slide |
| 必须使用 SlideWrapper 包裹 | 路由和动画系统依赖 | 所有slide |
| 必须以 `export const Route = createFileRoute` 结尾 | TanStack Router 要求 | 所有slide |
| 禁止 `export default` | 与 TanStack Router 冲突 | 所有slide |
| 禁止从 lucide-react 导入 Route | 命名冲突 | 所有slide |

**freedom_level 控制的是视觉创意空间**，包括：
- 布局是否对称、是否破格
- 动画是否戏剧化、是否使用高级效果
- 是否使用3D元素、粒子效果
- 颜色搭配的大胆程度、渐变使用

**而非代码结构的自由度**。即使 freedom_level = "high"，代码仍需符合工程约束。

---

## 五、文件结构与数据分离

### 5.1 双文件模式

每个 slide 由两个文件组成：

```
src/routes/
├── slide_1.data.ts      # 用户可编辑的数据
├── slide_1.tsx          # AI 生成的惊艳布局代码
├── slide_2.data.ts
├── slide_2.tsx
└── ...
```

### 5.2 数据文件模板 (.data.ts)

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

### 5.3 布局文件模板 (.tsx)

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

### 5.4 核心原则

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

## 六、关键Bug分析

### 6.1 Bug 1: 双文件捕获丢失

**位置**: `scripts/run_ppt_generation.py` Line 1017-1024

**问题代码**:
```python
if block.name == "Write":
    code = block.input.get("content", "")  # 每次覆盖前一次!
    file_path = block.input.get("file_path", "")
```

**问题**: 如果 Worker 在一次对话中多次调用 Write 工具 (例如先写数据文件再写 TSX)，只会保留最后一次的内容。

**影响**:
- 可能丢失正确的 TSX 代码
- 导致验证失败或文件内容错误

**修复方案**:
```python
if block.name == "Write":
    file_path = block.input.get("file_path", "")
    content = block.input.get("content", "")
    # 只保留目标 slide 文件的内容
    if f"slide_{slide_index}.tsx" in file_path:
        code = content
```

### 6.2 Bug 2: hard_rules.md 导出规则矛盾

**位置**: `context/core/hard_rules.md`

**问题**: 文件中存在相互矛盾的导出规则:

```markdown
# 矛盾 1:
"使用 export default function SlideX()"

# 矛盾 2 (正确的):
"使用 export const Route = createFileRoute('/slide_X')({ component: SlideX })"
```

**影响**:
- Worker 可能生成 `export default` 格式
- 导致 TanStack Router 警告或路由注册失败

**修复方案**: 删除 `export default` 相关规则，统一为 TanStack Router 格式。

---

## 七、SDK能力与验证机制

### 7.1 SDK能力研究

#### 当前使用的 SDK 功能

```python
# 当前代码使用的功能
from claude_agent_sdk import (
    query,                    # ✅ 使用中 - 单次查询
    ClaudeAgentOptions,       # ✅ 使用中 - 配置选项
    AssistantMessage,         # ✅ 使用中 - 消息处理
    ToolUseBlock,             # ✅ 使用中 - 工具调用捕获
    ResultMessage,            # ✅ 使用中 - 结果和 token 统计
)
```

#### 未使用但可用的 SDK 功能

```python
# 未使用的高级功能
from claude_agent_sdk import (
    ClaudeSDKClient,          # ❌ 未使用 - 会话状态管理
    # Hooks (未导入):
    # - PreToolUse            # ❌ 未使用 - 工具调用前拦截
    # - PostToolUse           # ❌ 未使用 - 工具调用后验证
)
```

#### ClaudeSDKClient vs query() 对比

| 特性 | query() | ClaudeSDKClient |
|------|---------|-----------------|
| 调用方式 | 单次异步迭代 | 会话上下文管理 |
| 状态管理 | 无 | 支持多轮会话状态 |
| 代码复杂度 | 低 | 中 |
| 重构成本 | 无 | 高 (~200行) |
| 适用场景 | 简单任务 | 复杂多轮对话 |

**决定**: 当前阶段继续使用 `query()`，通过重试机制实现多轮效果。

### 7.2 验证层级设计

```
┌─────────────────────────────────────────────────────────────┐
│                    3 层验证架构                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Layer 1: 结构验证 (Python 正则, <10ms)                      │
│  ├─ 第一行是否为 createFileRoute import                      │
│  ├─ 是否包含 SlideWrapper                                    │
│  ├─ 是否有正确的 Route export                                │
│  └─ 是否有禁止的 export default                              │
│                                                              │
│  Layer 2: TypeScript 检查 (可选, ~2s)                        │
│  └─ npx tsc --noEmit src/routes/slide_X.tsx                 │
│                                                              │
│  Layer 3: 构建验证 (最终, ~10s)                              │
│  └─ npm run build                                           │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 7.3 Layer 1: 结构验证函数

```python
import re
from dataclasses import dataclass

@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]
    warnings: list[str]

def validate_slide_tsx(code: str, slide_index: int) -> ValidationResult:
    """
    本地 Python 验证 TSX 代码结构
    快速检查，不依赖 AI，< 10ms
    """
    errors = []
    warnings = []

    # Rule 1: 第一行必须是 createFileRoute import
    lines = code.strip().split('\n')
    first_line = lines[0].strip() if lines else ""
    if not first_line.startswith("import { createFileRoute }"):
        errors.append(
            f"第一行必须是 createFileRoute import，实际: {first_line[:60]}..."
        )

    # Rule 2: 必须有 SlideWrapper
    if "SlideWrapper" not in code:
        errors.append("缺少 SlideWrapper 组件")

    # Rule 3: 必须有正确的 Route export
    route_pattern = rf"export\s+const\s+Route\s*=\s*createFileRoute\s*\(\s*['\"]\/slide_{slide_index}['\"]\s*\)"
    if not re.search(route_pattern, code):
        errors.append(
            f"缺少正确的 Route export: export const Route = createFileRoute('/slide_{slide_index}')"
        )

    # Rule 4: 不能有 export default
    if re.search(r"export\s+default", code):
        errors.append("不允许使用 export default，应使用 export const Route")

    # Rule 5: 必须从 @/components 导入
    if "@/components" not in code:
        warnings.append("建议从 @/components 统一导入组件")

    # Rule 6: 检查 lucide-react Route 冲突
    if "from 'lucide-react'" in code:
        lucide_import = re.search(r"import\s*\{([^}]+)\}\s*from\s*['\"]lucide-react['\"]", code)
        if lucide_import and "Route" in lucide_import.group(1):
            errors.append("不要从 lucide-react 导入 Route (与 TanStack Router 冲突)")

    # Rule 7: 检查组件函数存在
    component_pattern = rf"function\s+Slide{slide_index}\s*\("
    if not re.search(component_pattern, code, re.IGNORECASE):
        # 也接受 SlideX 格式 (X 可以不等于 slide_index)
        if not re.search(r"function\s+Slide\w*\s*\(", code):
            errors.append(f"缺少组件函数定义: function Slide{slide_index}()")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )
```

### 7.4 验证集成到 Worker 流程

```python
async def run_worker_with_validation(
    slide_index: int,
    slide_blueprint: dict,
    design_system: dict,
    global_style: dict = None,
    global_budgets: dict = None,
    max_attempts: int = 2
) -> tuple[int, bool, str, TokenUsage]:
    """
    带验证和重试的 Worker 执行流程
    """
    total_tokens = TokenUsage()

    for attempt in range(1, max_attempts + 1):
        logger.info(f"Worker {slide_index}: Attempt {attempt}/{max_attempts}")

        # Step 1: 生成代码 (现有逻辑)
        code, tokens = await generate_slide_code(slide_index, slide_blueprint, ...)
        total_tokens += tokens

        if not code:
            if attempt >= max_attempts:
                return (slide_index, False, "No code produced", total_tokens)
            continue

        # Step 2: 本地验证
        validation = validate_slide_tsx(code, slide_index)

        if validation.valid:
            # 验证通过
            logger.success(f"Worker {slide_index}: Validation passed")
            for w in validation.warnings:
                logger.warning(f"Worker {slide_index}: {w}")

            # Step 3: 写入文件
            slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"
            slide_file.write_text(code, encoding="utf-8")

            return (slide_index, True, "", total_tokens)

        # 验证失败
        logger.warning(f"Worker {slide_index}: Validation failed", {
            "errors": validation.errors,
            "attempt": attempt
        })

        if attempt < max_attempts:
            # Step 4: 构建修复提示并重试
            fix_prompt = build_fix_prompt(slide_index, validation.errors)
            # 重新生成...

    return (slide_index, False, f"Max attempts reached: {validation.errors}", total_tokens)
```

### 7.5 双文件模式验证说明

验证机制主要针对 `.tsx` 文件：

| 文件类型 | 验证方式 | 说明 |
|:---------|:---------|:-----|
| `slide_X.tsx` | `validate_slide_tsx()` | Python正则验证TanStack Router格式 |
| `slide_X.data.ts` | TypeScript编译器 | `npm run build` 时自动检查类型 |

这是合理的职责分工：
- `.tsx` 是路由系统核心，格式错误会导致应用崩溃，需要快速本地验证
- `.data.ts` 是纯数据文件，TypeScript 编译器已提供完整类型检查

---

## 八、重试机制设计

### 8.1 重试策略

| 参数 | 值 | 理由 |
|------|-----|------|
| max_attempts | 2 | 时间约束 (每次 ~30s) |
| 退避策略 | 无 | 并行执行，无需等待 |
| 重试触发 | 验证失败 | 本地快速验证 |

### 8.2 修复提示词构建

```python
def build_fix_prompt(slide_index: int, errors: list[str]) -> str:
    """构建修复提示词"""
    error_list = "\n".join(f"- {e}" for e in errors)

    return f"""代码验证失败，请修复以下问题:

{error_list}

## 修复要求
1. 保持原有设计意图和布局
2. 只修复上述错误，不要大幅重写
3. 确保第一行是: import {{ createFileRoute }} from '@tanstack/react-router'
4. 确保使用 SlideWrapper 包裹
5. 确保最后导出: export const Route = createFileRoute('/slide_{slide_index}')({{ component: Slide{slide_index} }})

重新生成代码并保存到 src/routes/slide_{slide_index}.tsx"""
```

### 8.3 重试流程图

```
┌─────────────────────────────────────────────────────────────┐
│                    Worker 重试流程                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────┐                                            │
│  │ 读取 Prompt │                                            │
│  └──────┬──────┘                                            │
│         ▼                                                    │
│  ┌─────────────┐                                            │
│  │ 生成代码    │ ◄───────────────────────────┐              │
│  └──────┬──────┘                             │              │
│         ▼                                    │              │
│  ┌─────────────┐                             │              │
│  │ 本地验证    │                             │              │
│  └──────┬──────┘                             │              │
│         │                                    │              │
│    ┌────┴────┐                               │              │
│    │ 通过?   │                               │              │
│    └────┬────┘                               │              │
│    Yes  │  No                                │              │
│    │    │                                    │              │
│    │    ▼                                    │              │
│    │  ┌─────────────┐                        │              │
│    │  │ attempt < 2 │───Yes──► 构建修复Prompt ┘              │
│    │  └──────┬──────┘                                       │
│    │         │ No                                           │
│    │         ▼                                              │
│    │  ┌─────────────┐                                       │
│    │  │ 返回失败    │                                       │
│    │  └─────────────┘                                       │
│    ▼                                                        │
│  ┌─────────────┐                                            │
│  │ 写入文件    │                                            │
│  │ 返回成功    │                                            │
│  └─────────────┘                                            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 九、Prompt增强

### 9.1 Architect Prompt增强

#### 新增创意指导字段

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

#### Architect 自检增强

```python
options = ClaudeAgentOptions(
    model="opus",
    system_prompt="""你是PPT蓝图的艺术总监 (Style A)。
生成完整10页JSON蓝图。

⚠️ 生成后自检:
1. 是否有 10 页 slides (index 1-10)
2. 每页是否有 visual_intent, layout_contract, anchor_type
3. JSON 是否完整闭合

如果不完整，补充缺失内容后重新 Write。""",
    allowed_tools=["Write", "Read"],  # 新增 Read
    max_turns=2  # 1 → 2
)
```

### 9.2 Worker Prompt分层设计

```
Worker Prompt 结构:
├── Layer 1: Hard Rules (工程约束，不可打破)
├── Layer 2: Visual Contract (视觉合约，来自Architect)
├── Layer 3: Design Grammar (2025设计语法)
├── Layer 4: Component Toolkit (按allowed_families动态加载)
└── Layer 5: Pre-Flight Check (生成后自检清单)
```

#### Layer 1: Hard Rules (10 Rules)

```markdown
1. MUST wrap in SlideWrapper with h-full w-full
2. MUST use px-16 lg:px-20 py-16 margins
3. MUST have exactly ONE visual anchor
4. Maximum 3 text hierarchy levels
5. Title must be largest element (text-4xl+)
6. NEVER more than 2 font weights
7. MUST use only approved color palette
8. NEVER add background containers to text
9. NEVER use looping animations
10. NEVER exceed budget limits
```

#### Layer 2: Visual Contract (Injected)

```markdown
## Budgets
- Decoration: {decor_budget_max}
- Motion: {motion_budget_max}
- Colors: {color_budget_total}

## Layout Contract
- Intent: {visual_intent}
- Hero Ratio: {hero_ratio}
- Density: {density}

## Anchor
- Type: {anchor_type}
- This MUST be the visual centerpiece
```

#### Layer 3: Design Grammar

```markdown
## Core Principles
1. ONE hero, everything else supports
2. Generous whitespace
3. Typography as architecture

## Color Philosophy
- Monochromatic + single accent
- High contrast for readability

## Motion Philosophy
- Entrance only, no loops
- Staggered revelation
```

#### Layer 5: Pre-Flight Self-Check

```markdown
Before output, mentally verify:
□ SlideWrapper is root
□ Large margins used
□ Exactly ONE anchor dominant
□ Decoration count ≤ budget
□ Animation count ≤ budget
□ Color count ≤ budget
□ No looping animations
□ Text readable (high contrast)
□ Chart axes visible on theme
□ All imports at top
```

#### 完整 Worker Prompt 模板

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

## ⚠️ 关键工程规则 (生成后心里自检):
1. 第一行必须是: import { createFileRoute } from '@tanstack/react-router'
2. 必须使用 SlideWrapper 包裹全部内容
3. 必须以 export const Route = createFileRoute('/slide_X')({ component: SlideX }) 结尾
4. 禁止使用 export default
5. Write工具必须使用相对路径: src/routes/slide_X.tsx
```

### 9.3 max_turns 优化

| 组件 | 当前 | 优化后 | 变化 | 用途 |
|------|------|--------|------|------|
| Architect | 1 | 2 | +1 | 自检蓝图完整性 |
| Worker | 3 | 4 | +1 | 可选自检/修复 |

---

## 十、基础设施现状分析

### 10.1 依赖包状态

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

### 10.2 CSS 架构问题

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

### 10.3 动画架构问题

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

### 10.4 组件库差距分析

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

### 10.5 项目结构差距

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

## 十一、组件库增强

### 11.1 新增动画组件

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

### 11.2 增强现有图表组件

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

### 11.3 3D 组件增强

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

## 十二、性能优化指南

### 12.1 60fps 保证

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

### 12.2 3D 性能优化

```typescript
// 按需渲染
<Canvas frameloop="demand" />

// 使用实例化渲染
<instancedMesh args={[geometry, material, 1000]} />

// 几何体/材质复用
const sharedGeometry = useMemo(() => new BoxGeometry(1, 1, 1), []);
const sharedMaterial = useMemo(() => new MeshStandardMaterial(), []);
```

### 12.3 减少运动偏好支持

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

## 十三、统一实施路线图

### Phase 0: Bug修复 (P0)

**预计时间**: 15 分钟

| 任务 | 文件 | 说明 |
|------|------|------|
| 修复双文件捕获 | `scripts/run_ppt_generation.py` | Line 1017-1024 |
| 修复 hard_rules.md | `context/core/hard_rules.md` | 删除 export default 规则 |

### Phase 1: 基础设施准备 (P1)

**预计时间**: 2-3 小时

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

### Phase 2: 验证+重试机制 (P1)

**预计时间**: 30 分钟

| 任务 | 文件 | 说明 |
|------|------|------|
| 添加 ValidationResult 类 | `scripts/run_ppt_generation.py` | Line ~430 |
| 添加 validate_slide_tsx() | `scripts/run_ppt_generation.py` | Line ~435 |
| 添加 build_fix_prompt() | `scripts/run_ppt_generation.py` | Line ~480 |
| 重构 run_worker() | `scripts/run_ppt_generation.py` | Line ~844 |

### Phase 3: 组件增强 (P1)

**预计时间**: 3-4 小时

- [ ] KineticText - 逐字入场动画
- [ ] GlowButton - 发光按钮
- [ ] MeshGradientBg - Mesh 渐变背景
- [ ] Timeline - 时间线组件
- [ ] TeamCard - 团队卡片
- [ ] GlassChartContainer - 玻璃拟态容器

### Phase 4: 3D增强 (P2)

**预计时间**: 2-3 小时

- [ ] ParticleField - 粒子背景
- [ ] GlassOrb - 玻璃材质球体
- [ ] PostProcessingEffects - 后处理发光

### Phase 5: 动画增强 (P2)

**预计时间**: 2 小时

- [ ] 图表逐条生长动画
- [ ] 数字滚动完成脉冲
- [ ] 卡片悬停升起效果
- [ ] 按钮悬停发光效果

### Phase 6: Prompt优化 (P1)

**预计时间**: 1 小时

| 任务 | 文件 | 说明 |
|------|------|------|
| Architect max_turns 1→2 | `scripts/run_ppt_generation.py` | Line 573 |
| Architect 添加 Read 工具 | `scripts/run_ppt_generation.py` | Line 570 |
| Worker max_turns 3→4 | `scripts/run_ppt_generation.py` | Line 988 |
| 增强 Architect system_prompt | `scripts/run_ppt_generation.py` | Line 568-569 |
| 增强 Worker system_prompt | `scripts/run_ppt_generation.py` | Line 983-984 |

---

## 十四、预期效果

### 14.1 工程指标

| 指标 | 当前 | 优化后 | 提升 |
|------|------|--------|------|
| 成功率 | ~80% | ≥90% | +12.5% |
| TanStack 路由警告 | 偶发 | 消除 | -100% |
| 代码验证覆盖 | 0% | 100% | +100% |
| 总时间 | 150s | 161s | +7% |

### 14.2 WOW Factor 指标

| 类别 | 当前 | 潜力 | 差距 |
|:-----|:-----|:-----|:-----|
| 动画复杂度 | 4/10 | 9/10 | +125% |
| 视觉层次 | 5/10 | 9/10 | +80% |
| 3D 集成 | 2/10 | 8/10 | +300% |
| 微交互 | 1/10 | 8/10 | +700% |
| 颜色叙事 | 3/10 | 9/10 | +200% |
| **整体 WOW** | **3.3/10** | **8.7/10** | **+163%** |

### 14.3 基础设施改进

| 指标 | 优化前 | 优化后 |
|:-----|:-------|:-------|
| 动画复杂度 | 4/10 | 8/10 |
| 3D 效果 | 2/10 | 7/10 |
| 微交互 | 1/10 | 7/10 |
| CSS 可维护性 | 单文件 327 行 | 模块化 6 文件 |
| 动画复用性 | 0% (每个 slide 重复) | 100% (variants 库) |
| AI Worker 可用组件 | 59 个 | 68+ 个 |

### 14.4 最终效果

用户看到生成的 PPT 时会说：

> "哇！这个 PPT 真厉害！动效好流畅，设计好精致！"

而不是：

> "嗯，还行，看起来像模板填充的。"

---

## 附录

### 附录 A: 修改文件清单

| 文件 | 修改类型 | 说明 |
|------|----------|------|
| `scripts/run_ppt_generation.py` | 修改 | 验证机制、重试逻辑、Bug修复 |
| `context/core/hard_rules.md` | 修改 | 删除 export default 规则 |
| `package.json` | 修改 | 添加 gsap, postprocessing 依赖 |
| `src/index.css` | 修改 | 改为 `@import './styles/index.css'` |
| `src/main.tsx` | 修改 | 更新 CSS 导入路径 |
| `src/components/index.ts` | 修改 | 添加新组件导出 |
| `src/components/Charts.tsx` | 修改 | 添加入场动画配置 |
| `src/components/AnimatedText.tsx` | 修改 | 添加 splitType 逐字模式 |
| `src/components/ThreeElements.tsx` | 修改 | 集成 Bloom 效果 |

### 附录 B: 新建文件清单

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

### 附录 C: 测试验证计划

#### 单元测试

```python
def test_validate_slide_tsx_valid():
    """测试有效代码通过验证"""
    valid_code = """import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper } from '@/components'

function Slide1() {
  return <SlideWrapper>Content</SlideWrapper>
}

export const Route = createFileRoute('/slide_1')({
  component: Slide1,
})"""

    result = validate_slide_tsx(valid_code, 1)
    assert result.valid == True
    assert len(result.errors) == 0

def test_validate_slide_tsx_missing_route():
    """测试缺少 Route export"""
    invalid_code = """import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper } from '@/components'

function Slide1() {
  return <SlideWrapper>Content</SlideWrapper>
}

export default Slide1"""

    result = validate_slide_tsx(invalid_code, 1)
    assert result.valid == False
    assert any("Route export" in e for e in result.errors)
```

#### 集成测试

```bash
# 生成测试
python scripts/run_ppt_generation.py "测试主题"

# 验证生成结果
for i in {1..10}; do
  if [ -f "src/routes/slide_$i.tsx" ]; then
    echo "✅ slide_$i.tsx exists"
    head -1 "src/routes/slide_$i.tsx"
  else
    echo "❌ slide_$i.tsx missing"
  fi
done

# 构建验证
npm run build
```

### 附录 D: 参考资源

#### 研究来源
- Anthropic Claude Frontend Design Skills
- GSAP ScrollTrigger Documentation
- Framer Motion Advanced Patterns
- Three.js / React Three Fiber Docs
- 2025 UI/UX Design Trend Reports
- Award-Winning Pitch Deck Examples

#### 推荐学习
- [GSAP ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)
- [Framer Motion Variants](https://motion.dev/docs/react-variants)
- [Three.js Journey](https://threejs-journey.com/)
- [Codrops Tutorials](https://tympanus.net/codrops/)

#### 重要更新

> **GSAP 全面免费** (2024年底)
>
> GreenSock 宣布 GSAP 及所有插件 (包括 SplitText, MorphSVG, DrawSVG, ScrollSmoother 等)
> 全部免费开放使用！这意味着我们可以无成本使用顶级动画能力。
>
> - 官方公告: [GSAP Goes Free](https://gsap.com/blog/gsap-goes-free/)
> - 安装: `npm install gsap @gsap/react`

---

## 变更记录

| 版本 | 日期 | 作者 | 变更内容 |
|:----|:----|:----|:--------|
| 1.0.0 | 2024-12-31 | Engineering Team | 合并 01_SDK_IMPROVE_SPEC.md 和 02_seperate_improve_SPEC.md |

---

*本文档合并自 01_SDK_IMPROVE_SPEC.md (SDK优化规范) 和 02_seperate_improve_SPEC.md (2.0重构规范)，完整保留两份文件的所有内容，并添加了协调章节以明确设计自由度与工程约束的关系。*
