# Hyper-PPT Module

> 预配置的 React + TanStack Router PPT 生成模板，专为 AI Agent 并行生成优化。

## 快速开始

```bash
# 安装依赖 (已预装所有需要的库)
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build
```

## 项目结构

```
module_latest/
├── src/
│   ├── components/        # 共享组件 (Agent 不应修改)
│   │   ├── SlideWrapper.tsx
│   │   ├── AnimatedText.tsx
│   │   ├── DeconElements.tsx
│   │   ├── Charts.tsx
│   │   └── index.ts
│   ├── routes/
│   │   ├── __root.tsx     # 导航逻辑 (Agent 不应修改)
│   │   ├── index.tsx      # 重定向到 slide_1
│   │   ├── slide_1.tsx    # ← Agent 只需修改这些文件
│   │   ├── slide_2.tsx
│   │   ├── ...
│   │   └── slide_10.tsx
│   ├── main.tsx
│   └── index.css          # 设计系统 Token
├── context_pack.json      # Agent 参考手册
├── package.json
└── README.md
```

## Agent 使用指南

### 1. 每个 Slide 是独立的

每个 `slide_X.tsx` 文件是一个独立的 React 组件。Agent 只需要：

1. 读取 `context_pack.json` 了解可用组件
2. 根据 Blueprint 替换 slide 内容
3. 保持文件结构不变

### 2. 可用组件

所有组件通过统一入口导入：

```tsx
import { 
  SlideWrapper, 
  AnimatedText, 
  AnimatedNumber,
  AnimatedList,
  GeometricBackground,
  DeconLine,
  FloatingShape,
  BreakFrameBox,
  GradientOrb,
  SimpleLineChart,
  SimpleBarChart,
  SimplePieChart,
  MetricCard,
} from '@/components'
```

### 3. 设计规范

- **背景**: 默认黑色 (`bg-black`)
- **主色**: 青色 (`#00D4FF`), 紫色 (`#9D00FF`), 金色 (`#C9A227`)
- **字体**: 标题用 `font-title`, 正文用 `font-sans`
- **动画**: 所有元素使用 `AnimatedText` 包裹实现入场动画

### 4. 导航

- **键盘**: 方向键 / 空格键
- **触摸**: 左右滑动
- **进度条**: 顶部显示当前进度
- **页码**: 右下角显示

## 并行生成架构

此模板设计用于 **Hyper-PPT Engine** 的并行生成流程：

1. **Architect Agent** 读取用户主题，生成 Blueprint JSON
2. **Swarm Dispatcher** 将 Blueprint 拆分为 10 个任务
3. **Worker Agents** 并行生成 10 个 slide_X.tsx 文件
4. **Visual Validator** (可选) 截图验证视觉效果

## License

MIT
