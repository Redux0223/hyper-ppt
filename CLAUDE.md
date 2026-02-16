# Hyper-PPT Module 项目文档

## 项目概述

Hyper-PPT 是一个基于 React 的演示文稿生成系统，采用 AI Agent 架构实现自动化 PPT 生成。项目通过 Architect + Workers 并行架构，能在 3 分钟内生成 10 页高质量的 React 幻灯片。

## 技术栈

| 类别 | 技术 | 版本 |
|:---|:---|:---|
| 框架 | React | 19.1.0 |
| 构建工具 | Vite | 6.3.5 |
| 路由 | TanStack Router | 1.141.2 |
| 样式 | TailwindCSS | 4.1.18 |
| 动画 | Framer Motion | 12.23.26 |
| 图表 | Recharts | 2.15.3 |
| 图标 | Lucide React | 0.562.0 |
| 3D渲染 | React Three Fiber | 9.1.2 |
| 3D工具 | @react-three/drei | 10.0.6 |
| 3D引擎 | Three.js | 0.175.0 |
| 3D动画 | Theatre.js | 0.7.2 |
| 手势 | react-swipeable | 7.0.2 |

## 项目结构

```
module_latest/
├── src/
│   ├── main.tsx                 # 应用入口
│   ├── index.css                # 全局样式 & 设计系统
│   ├── routeTree.gen.ts         # TanStack Router 自动生成
│   ├── data/                    # [新增] 数据文件目录
│   │   ├── types.ts             # 数据类型定义
│   │   └── slide_*.data.ts      # 幻灯片数据 (Worker生成)
│   ├── routes/
│   │   ├── __root.tsx           # 根路由 (导航逻辑、切换动画)
│   │   ├── index.tsx            # 首页重定向
│   │   └── slide_1~10.tsx       # 幻灯片布局 (Agent生成)
│   └── components/
│       ├── index.ts             # 组件导出汇总
│       ├── SlideWrapper.tsx     # 幻灯片容器
│       ├── AnimatedText.tsx     # 文本动画组件
│       ├── DeconElements.tsx    # 装饰元素组件
│       ├── ThreeElements.tsx    # 3D基础形状组件
│       ├── ExplodedView3D.tsx   # 3D爆炸视图组件
│       ├── Model3DBuiltIn.tsx   # 内置3D产品模型
│       ├── Charts.tsx           # 图表组件集合
│       └── UnsplashImage.tsx    # 图片组件
├── scripts/
│   ├── run_ppt_generation.py    # 主生成脚本 (Claude SDK)
│   ├── context_assembly.py      # 上下文组装 (动态加载组件文档)
│   └── ppt_tools.py             # PPT工具函数 (含数据文件写入)
├── prompts/
│   ├── architect_a.md           # Architect提示词 (含freedom_level)
│   ├── worker_a.md              # Worker提示词 (双文件输出)
│   └── RESEARCH_SUMMARY.md      # 设计研究总结
├── context/
│   └── core/
│       └── hard_rules.md        # 强制规则 (含TanStack Router格式)
├── context_pack.json            # 组件API & 设计规范 (全局上下文)
├── blueprint_output.json        # 生成的蓝图输出
├── seperate_improve_spec.md     # 混合架构规范 v2
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## 核心工作流

### 生成架构: 1 Architect + 10 Workers (Style A)

```
┌─────────────────────────────────────────────────────────────┐
│                    Hyper-PPT Generation                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Phase 1: Architect Agent (≤60s)                            │
│  ┌─────────────────────────────────────┐                    │
│  │  输入: 用户主题                       │                    │
│  │  输出: blueprint_output.json         │                    │
│  │  - global_style (主题/配色/字体)       │                    │
│  │  - global_budgets (装饰/动效/颜色预算) │                    │
│  │  - slides[10] (每页视觉合约)          │                    │
│  └─────────────────────────────────────┘                    │
│                         │                                    │
│                         ▼                                    │
│  Phase 2: Context Assembly (动态加载)                         │
│  ┌─────────────────────────────────────┐                    │
│  │  加载: context_pack.json             │                    │
│  │  加载: worker_a.md (精简版)          │                    │
│  │  加载: 组件文档 (按allowed_families)  │                    │
│  │  注入: 视觉合约占位符                │                    │
│  └─────────────────────────────────────┘                    │
│                         │                                    │
│                         ▼                                    │
│  Phase 3: 10 Worker Agents (并行, ≤90s)                      │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                    │
│  │ W1  │ │ W2  │ │ W3  │ │ W4  │ │ W5  │  ...               │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                    │
│     │       │       │       │       │                        │
│     ▼       ▼       ▼       ▼       ▼                        │
│  slide_1  slide_2  slide_3  slide_4  slide_5  ...           │
│   .tsx     .tsx     .tsx     .tsx     .tsx                   │
│   (createFileRoute格式)                                         │
│                                                              │
│  目标总时间: < 3 分钟                                         │
└─────────────────────────────────────────────────────────────┘
```

### 执行命令

```bash
# 生成 PPT
python scripts/run_ppt_generation.py "AI 驱动的智能办公平台"

# 开发模式预览
npm run dev

# 构建生产版本
npm run build
```

## 数据结构

### Blueprint JSON Schema (Style A)

```json
{
  "global_style": {
    "base_theme": "dark_premium | light_premium",
    "primary_color": "#3b82f6",
    "accent_color": "#60a5fa",
    "background_color": "#0f172a",
    "text_color": "#f8fafc",
    "font_family": "Inter",
    "mood": "professional | tech | creative"
  },
  "global_budgets": {
    "decor_budget_max": 2,
    "motion_budget_max": 6,
    "color_budget_total": 3
  },
  "slides": [
    {
      "index": 1,
      "type": "cover | content | data_viz | product_showcase",
      "title": "结论性标题",
      "subtitle": "副标题",
      "bullets": ["要点1", "要点2"],
      "data_points": [
        {"label": "效率提升", "value": 85}
      ],
      "image_query": "modern office technology",
      "data_viz_spec": {
        "type": "bar | line | pie | area | radar",
        "data": [...]
      },
      "visual_intent": "editorial | analytical | inspirational",
      "layout_contract": {
        "structure": "single_hero | dual_split | triptych",
        "hero_ratio": 0.6,
        "density": 0.4
      },
      "anchor_type": "chart | image | 3d_model | metric",
      "allowed_component_families": ["charts", "images", "typography"]
    }
  ]
}
```

### Slide 类型映射

| 序号 | 类型 | 用途 | 特征 |
|:---|:---|:---|:---|
| 1 | cover | 封面 | 大标题居中 + HeroImage |
| 2 | hook | 钩子 | 震撼大数字 + 趋势图 |
| 3 | problem | 痛点 | 左右分栏 + BarChart |
| 4 | insight | 洞察 | 核心洞察 + PieChart |
| 5 | solution | 方案 | 3步解决路径 + LineChart |
| 6 | product | 产品 | 功能展示 + 3D模型 |
| 7 | proof | 证据 | 数据对比 + AnimatedNumber |
| 8 | roadmap | 路线图 | 时间线 + 4节点 |
| 9 | team | 团队 | 2-3人 + 头像 |
| 10 | cta | 行动号召 | CTA按钮 + 联系方式 |

## 数据流

```
用户输入主题
      │
      ▼
┌─────────────────┐
│ Architect Agent │ ──────► blueprint_output.json
│   (architect_a.md)│         (global_style + budgets + 10页视觉合约)
└─────────────────┘
      │
      ▼ 读取蓝图
┌─────────────────┐
│ Context Assembly │ ──────► 动态构建完整提示词
│ (context_assembly.py)│        ├─ context_pack.json (组件API/设计系统)
│                        │        ├─ worker_a.md (TanStack格式/约束)
│                        │        ├─ hard_rules.md (强制规则)
│                        │        └─ 组件文档 (按allowed_families动态加载)
└─────────────────┘
      │
      ▼ 并行分发 (10个Worker)
┌─────────────────────────────────────────┐
│           10 Worker Agents               │
│  (Claude SDK + Write工具)                │
│  每个Worker收到:                          │
│  - 完整提示词 (包含视觉合约)               │
│  - global_style + global_budgets          │
│                                          │
│  Worker 1 ──► slide_1.tsx (createFileRoute格式)
│  Worker 2 ──► slide_2.tsx (createFileRoute格式)
│  ...                                     │
│  Worker 10 ──► slide_10.tsx (createFileRoute格式)
└─────────────────────────────────────────┘
      │
      ▼
┌─────────────────┐
│ TanStack Router │ ──────► 路由自动注册 (无警告)
│ (routeTree.gen) │
└─────────────────┘
      │
      ▼
┌─────────────────┐
│   __root.tsx    │ ──────► 导航 + 切换动画
│  (AnimatePresence)│
└─────────────────┘
      │
      ▼
   浏览器渲染
```

## 核心组件

### 1. 布局组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| SlideWrapper | 幻灯片容器 (必须) | className |

### 2. 动画组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| AnimatedText | 文字入场动画 | delay, direction, duration |
| AnimatedNumber | 数字滚动动画 | value, prefix, suffix, decimals |
| AnimatedList | 列表错开动画 | items, stagger, bullet |

### 3. 装饰组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| DeconLine | 装饰线条 | orientation, color, thickness |
| FloatingShape | 浮动几何图形 | shape, size, color, opacity |
| GradientOrb | 渐变光球 | color, size, blur |
| GeometricBackground | 背景纹理 | variant, shapes |
| BreakFrameBox | 偏移边框容器 | accentColor, offset |

### 4. 图表组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| SimpleLineChart | 趋势折线图 | data, color, height |
| SimpleBarChart | 对比柱状图 | data, color, horizontal |
| SimplePieChart | 占比饼图 | data, colors, innerRadius |
| SimpleAreaChart | 面积图 | data, color, gradient |
| SimpleRadarChart | 雷达图 | data, color |
| SimpleFunnelChart | 漏斗图 | data, colors |
| SimpleComposedChart | 组合图 | data, barColor, lineColor |
| MetricCard | KPI卡片 | label, value, change, icon |
| ProgressBar | 进度条 | value, max, color, label |
| GaugeChart | 仪表盘 | value, max, color, label |

### 5. 3D组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| Model3DShowcase | 产品3D展示 | model, environment, title |
| Themed3DScene | 主题化3D场景 | theme, title, subtitle |
| ProductShowcase | 产品展示布局 | model, productName, features |
| ExplodedView3D | 爆炸分解视图 | preset, autoExplode, labels |
| Scene3DDeco | 装饰性3D场景 | variant, color |
| Floating3DShapes | 浮动3D形状 | variant, color, count |
| Icon3D | 3D图标 | icon, color, size |
| Bar3D | 3D柱状图 | data, color |

### 6. 图片组件

| 组件 | 用途 | 关键Props |
|:---|:---|:---|
| UnsplashImage | 基础图片 | query, overlay, blur |
| HeroImage | 全屏背景+标题 | query, title, subtitle, align |
| ImageContentSplit | 图文分栏 | query, imagePosition, children |
| ImageGrid | 图片网格 | queries, columns, captions |
| BackgroundImage | 背景图容器 | query, children, overlayOpacity |
| ImageCard | 图片卡片 | query, title, description |

## 设计规范

### 配色系统

```css
/* 背景色 */
--bg-base: #0A0A0A
--bg-card: #1A1A1A
--bg-elevated: #262626

/* 文字色 */
--text-primary: #F5F5F5
--text-secondary: #A3A3A3
--text-muted: #737373

/* 强调色 */
--accent-blue: #60A5FA
--accent-emerald: #34D399
--accent-amber: #D4A574
--accent-coral: #FB923C

/* 语义色 */
--success: #4ADE80
--warning: #FBBF24
--error: #F87171
```

### 字体层级

| 用途 | Class |
|:---|:---|
| Hero标题 | text-7xl lg:text-9xl font-black |
| 章节标题 | text-5xl lg:text-7xl font-bold |
| 副标题 | text-2xl lg:text-3xl font-light text-gray-600 |
| 正文 | text-lg lg:text-xl leading-relaxed |
| KPI数字 | text-6xl lg:text-8xl font-black |
| KPI标签 | text-sm uppercase tracking-widest |

### 布局规则 (强制)

1. **间距规则**
   - 页面边距: `px-16 lg:px-20 py-16`
   - 区块间距: `gap-12 lg:gap-16`
   - 内容安全区: 视口85%，四周15%留白

2. **内容密度**
   - 最多3栏内容
   - 每栏最多4条目
   - 一页最多2个图表
   - 单图表高度: 180-220px

3. **垂直分布**
   - 标题区: 顶部20-25%
   - 内容区: 中部50-60%
   - 呼吸区: 底部15-20%

### 设计哲学

```
核心原则: 极简、留白、呼吸感

❌ 禁止:
- 给文字加背景容器 (bg-white/80, bg-gray-100)
- 给数据加 rounded shadow border
- text-xs 用于可见文本
- 元素过于密集

✅ 推荐:
- 文字直接显示在纯色背景上
- border-l-4 左侧彩条装饰段落
- 字体层级区分信息级别
- 充分留白
```

## 导航系统

### 路由配置

```typescript
// __root.tsx
const SLIDE_ORDER = [
  '/slide_1', '/slide_2', '/slide_3', '/slide_4', '/slide_5',
  '/slide_6', '/slide_7', '/slide_8', '/slide_9', '/slide_10',
]
```

### 导航方式

| 方式 | 操作 |
|:---|:---|
| 键盘 | → ↓ Space 下一页, ← ↑ 上一页 |
| 触摸 | 左滑下一页, 右滑上一页 |
| 点击 | 底部导航点 |

### 切换动画

```typescript
// Framer Motion
initial: { opacity: 0, x: 50 }
animate: { opacity: 1, x: 0 }
exit: { opacity: 0, x: -50 }
transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] }
```

## 开发指南

### Agent 开发规则

1. **只修改 slide_X.tsx 文件**
2. **必须使用 SlideWrapper 包裹**
3. **从 @/components 导入组件**
4. **禁止导入 Route 图标** (与 TanStack Router 冲突)

### Slide 文件模板 (TanStack Router格式)

```tsx
// 1. Router import MUST be first
import { createFileRoute } from '@tanstack/react-router'
// 2. Then framer-motion if needed
import { motion } from 'framer-motion'
// 3. Then components from barrel (NOT individual files)
import { SlideWrapper, AnimatedText, SimpleBarChart } from '@/components'

// 4. Data/constants outside component (if any)
const chartData = [
  { name: 'Q1', value: 400 },
  { name: 'Q2', value: 300 },
]

// 5. Component function (NOT default export)
function SlideX() {
  return (
    <SlideWrapper className="h-full w-full bg-[#0f172a] px-16 lg:px-20 py-16">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <AnimatedText className="text-4xl font-bold text-white mb-4">
          Slide Title
        </AnimatedText>
        <SimpleBarChart data={chartData} color="#60a5fa" height={200} />
      </motion.div>
    </SlideWrapper>
  )
}

// 6. Route export MUST be last - this registers the route
export const Route = createFileRoute('/slide_X')({
  component: SlideX,
})
```

### 关键改进

1. **TanStack Router兼容**: 使用 `createFileRoute` + `export const Route`，避免路由警告
2. **导入规范**: 统一从 `@/components` 导入，不使用文件路径
3. **样式约束**: 遵循 Style A 的 `px-16 lg:px-20 py-16` 边距规则
4. **预算控制**: 装饰、动效、颜色数量受 global_budgets 约束

## 脚本说明

### run_ppt_generation.py

主生成脚本，实现 Architect + Context Assembly + Workers 架构:

1. **Phase 1**: 调用 Claude API (使用 architect_a.md) 生成蓝图 JSON
2. **Phase 2**: Context Assembly 动态构建 Worker 提示词
   - 加载 context_pack.json (全局上下文)
   - 加载 worker_a.md (精简版，专注TanStack格式)
   - 按 allowed_families 动态加载组件文档
   - 注入视觉合约占位符
3. **Phase 3**: 10 个 Worker 并行生成 slide TSX (createFileRoute格式)
4. **Token 追踪**: 记录输入/输出 token 消耗
5. **超时控制**: 总时间 < 3 分钟
6. **错误处理**: 安全处理 blueprint 中的 None 值

### context_assembly.py

上下文组装模块，实现动态提示词构建:

- `load_core_context()`: 加载核心规则和设计语法
- `format_visual_contract()`: 格式化视觉合约占位符
- `load_component_docs()`: 按 allowed_families 动态加载组件文档
- `build_worker_prompt_a()`: 构建完整的 Worker 提示词
- `safe_float()`: 安全处理数值字段，处理 None 和非数值情况

### ppt_tools.py

领域专用工具:

- `write_blueprint_json`: 写入蓝图 JSON
- `write_slide_tsx`: 写入 slide 文件
- `read_prompt_file`: 读取提示词文件

## 性能目标

| 阶段 | 时间限制 |
|:---|:---|
| Architect | ≤ 60s |
| Context Assembly | ≤ 5s |
| Workers (并行) | ≤ 90s |
| 总计 | < 180s (3分钟) |
| 成功率 | ≥ 80% (8/10页) |

## 关键改进总结

### 1. 架构升级
- **新增 Context Assembly 阶段**: 动态加载组件文档，避免提示词冗余
- **分离职责**: 
  - `context_pack.json` = 全局组件API和设计系统
  - `worker_a.md` = TanStack Router格式 + Style A约束

### 2. TanStack Router 兼容
- **解决路由警告**: 所有 slide 文件使用 `createFileRoute` + `export const Route`
- **标准化导入**: 统一从 `@/components` 导入，不使用文件路径
- **路径匹配**: 确保 `/slide_X` 与文件名 `slide_X.tsx` 一致

### 3. Style A 约束强化
- **预算控制**: decor_budget_max, motion_budget_max, color_budget_total
- **视觉合约**: visual_intent, layout_contract, anchor_type
- **强制规则**: 通过 hard_rules.md 明确不可协商的约束

### 4. 错误处理增强
- **安全处理 None 值**: context_assembly.py 中的 safe_float() 函数
- **组件导出一致性**: 修复 src/components/index.ts 与实际文件的差异
- **TypeScript 错误修复**: 移除无效 props，清理未使用导入
