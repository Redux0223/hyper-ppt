# Hyper-PPT Module 技术规格文档

**版本**: 1.1.0
**创建日期**: 2025-12-27
**最后更新**: 2025-12-27
**状态**: Draft
**作者**: Engineering Team

---

## 目录

1. [项目概述](#1-项目概述)
2. [当前问题分析](#2-当前问题分析)
3. [技术规范](#3-技术规范)
4. [系统性优化方案](#4-系统性优化方案)
5. [实施计划](#5-实施计划)
6. [验收标准与测试方案](#6-验收标准与测试方案)
7. [风险评估与缓解](#7-风险评估与缓解)
8. [附录](#8-附录)

---

## 术语表

| 术语 | 英文 | 定义 |
|:----|:----|:----|
| Architect Agent | - | 负责生成 10 页蓝图 JSON 的 AI 代理，Phase 1 运行 |
| Worker Agent | - | 负责将单页蓝图转换为 TSX 代码的 AI 代理，Phase 2 并行运行 10 个 |
| Blueprint | 蓝图 | Architect 生成的结构化 JSON，包含 design_system 和 slides 数组 |
| Golden Example | 黄金模板 | 符合所有设计规范的参考代码模板 |
| Spring 动画 | - | Framer Motion 的物理弹簧动画，基于 stiffness/damping 参数 |
| Tween 动画 | - | 基于时间和 easing 曲线的插值动画 |
| Validator | 验证器 | 自动检测代码违规的 Python 脚本 |
| Reviewer Agent | - | 自动修复违规代码的 AI 代理 (可选) |
| SlideWrapper | - | 必须包裹每个 slide 的 React 容器组件 |
| Context Pack | - | 包含组件 API 和设计规范的 JSON 配置文件 |

---

## 1. 项目概述

### 1.1 项目简介

Hyper-PPT 是一个基于 React 的演示文稿生成系统，采用 AI Agent 架构实现自动化 PPT 生成。系统通过 **Architect + Workers 并行架构**，目标在 **3 分钟内**生成 **10 页高质量**的 React 幻灯片。

### 1.2 技术栈

| 类别 | 技术 | 版本 | 用途 |
|:---|:---|:---|:---|
| 框架 | React | 19.1.0 | UI 框架 |
| 构建工具 | Vite | 6.3.5 | 开发/构建 |
| 路由 | TanStack Router | 1.141.2 | 文件路由系统 |
| 样式 | TailwindCSS | 4.1.18 | 原子化 CSS |
| 动画 | Framer Motion | 12.23.26 | 页面/元素动画 |
| 图表 | Recharts | 2.15.3 | 数据可视化 |
| 图标 | Lucide React | 0.562.0 | 矢量图标 |
| 3D 渲染 | React Three Fiber | 9.1.2 | 3D 场景 |
| 3D 工具 | @react-three/drei | 10.0.6 | 3D 辅助组件 |
| 手势 | react-swipeable | 7.0.2 | 触摸滑动 |

### 1.3 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Hyper-PPT Generation                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Phase 1: Architect Agent (≤60s)                            │
│  ┌─────────────────────────────────────┐                    │
│  │  输入: 用户主题                       │                    │
│  │  输出: blueprint_output.json         │                    │
│  │  - design_system (配色/字体/动效)     │                    │
│  │  - slides[10] (每页蓝图数据)          │                    │
│  └─────────────────────────────────────┘                    │
│                         │                                    │
│                         ▼                                    │
│  Phase 2: 10 Worker Agents (并行, ≤90s)                      │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                    │
│  │ W1  │ │ W2  │ │ W3  │ │ W4  │ │ W5  │  ...               │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                    │
│     │       │       │       │       │                        │
│     ▼       ▼       ▼       ▼       ▼                        │
│  slide_1  slide_2  slide_3  slide_4  slide_5  ...           │
│   .tsx     .tsx     .tsx     .tsx     .tsx                   │
│                                                              │
│  目标总时间: < 3 分钟                                         │
└─────────────────────────────────────────────────────────────┘
```

### 1.4 项目结构

```
module_latest/
├── src/
│   ├── main.tsx                 # 应用入口
│   ├── index.css                # 全局样式 & 设计系统
│   ├── routeTree.gen.ts         # TanStack Router 自动生成
│   ├── routes/
│   │   ├── __root.tsx           # 根路由 (导航逻辑、切换动画)
│   │   ├── index.tsx            # 首页重定向
│   │   └── slide_1~10.tsx       # 幻灯片页面 (Agent 生成)
│   └── components/              # 可复用组件库
├── scripts/
│   ├── run_ppt_generation.py    # 主生成脚本 (Claude SDK)
│   ├── validate_slides.py       # 验证脚本 (新增)
│   └── logs/                    # 生成日志目录
├── context_pack.json            # 组件 API & 设计规范
├── blueprint_output.json        # 生成的蓝图输出
└── SPEC.md                      # 本文档
```

### 1.5 假设与约束

#### 假设条件

| 假设 | 说明 |
|:----|:----|
| API 可用性 | Claude API 服务正常可用，响应时间 < 30s |
| 网络环境 | 可访问 Claude API (`api.anthropic.com`) 和 Unsplash API |
| 磁盘空间 | 本地有 ≥ 100MB 可用空间存储生成文件和日志 |
| 运行权限 | 脚本有权限读写 `src/routes/` 目录 |

#### 约束条件

| 约束 | 说明 |
|:----|:----|
| 固定页数 | 单次生成固定为 10 页 |
| 时间目标 | 总生成时间 < 180 秒 (3 分钟) |
| 无实时预览 | 需生成完成后通过 `npm run dev` 查看 |
| 单一主题 | 一次生成对应一个用户主题 |
| 中文输出 | 默认生成中文内容，图片 query 使用英文 |

### 1.6 依赖与环境

#### 运行时依赖

| 依赖 | 版本要求 | 说明 |
|:----|:--------|:----|
| Node.js | ≥ 18.0.0 | 前端运行环境 |
| Python | ≥ 3.10 | 生成脚本运行环境 |
| npm/pnpm | 最新稳定版 | 包管理器 |

#### Python 依赖

```bash
pip install anthropic python-dotenv claude-code-sdk
```

#### 环境变量

| 变量名 | 必需 | 说明 |
|:------|:----|:----|
| `ANTHROPIC_API_KEY` | 是 | Claude API 密钥 |

配置方式:
```bash
# 方式 1: 环境变量
export ANTHROPIC_API_KEY="sk-ant-..."

# 方式 2: .env 文件 (scripts/.env)
ANTHROPIC_API_KEY=sk-ant-...
```

#### 开发环境设置

```bash
# 1. 安装前端依赖
npm install

# 2. 安装 Python 依赖
pip install -r scripts/requirements.txt

# 3. 配置 API Key
echo "ANTHROPIC_API_KEY=sk-ant-..." > scripts/.env

# 4. 运行生成
python scripts/run_ppt_generation.py "你的主题"

# 5. 预览结果
npm run dev
```

---

## 2. 当前问题分析

### 2.1 问题清单

| # | 问题描述 | 根本原因 | 影响范围 | 优先级 |
|:--|:--------|:--------|:--------|:------|
| 1 | 首页文字与白色背景融合 | SlideWrapper 硬编码 `bg-white` + z-index 混乱 | slide_1.tsx | P0 |
| 2 | 数字动画只有渐变效果 | AnimatedNumber 仅用 opacity+scale | 全局组件 | P1 |
| 3 | 页面布局不协调 | `justify-center` + `mb-*` 破坏视觉平衡 | slide_4/5/7 | P1 |
| 4 | 页面切换闪屏 | Spring(~800ms) vs Opacity(250ms) 不同步 | __root.tsx | P0 |

---

### 2.2 问题详细分析

#### 2.2.1 问题 1：首页文字展示不清晰

**关键文件**: `src/components/SlideWrapper.tsx:15`, `src/routes/slide_1.tsx`

**根本原因**:

1. SlideWrapper 第 15 行硬编码 `bg-white`，当传入深色背景时样式覆盖不确定
2. 背景装饰元素无显式 z-index，与内容层级混乱

**修复方案**:

| 修改项 | 当前 | 修复后 |
|:------|:-----|:------|
| SlideWrapper | `bg-white ${className}` | `${className}` (移除硬编码) |
| 默认背景 | 无 | 添加 `bg-white` 作为 className 默认值 |
| 背景装饰 | 无 z-index | 显式 `z-0` |
| 内容区 | z-10 | 保持 z-10 |

---

#### 2.2.2 问题 2：数字动画效果

**关键文件**: `src/components/AnimatedText.tsx:72-100`

**当前实现**:
```tsx
initial={{ opacity: 0, scale: 0.5 }}
animate={{ opacity: 1, scale: 1 }}
// 仅淡入+缩放，无数字滚动
```

**目标效果**: 老虎机式轮盘滚动 (Slot Machine Wheel Effect)

**修复方案**: 新建 `AnimatedNumberWheel` 组件

**完整实现代码**:

```tsx
// src/components/AnimatedNumberWheel.tsx

import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { useEffect, useMemo } from 'react'

interface AnimatedNumberWheelProps {
  value: number
  prefix?: string
  suffix?: string
  delay?: number
  className?: string
  duration?: number
  decimals?: number
}

const DIGIT_HEIGHT = 48 // px
const DIGITS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

function DigitWheel({
  digit,
  delay = 0,
  duration = 1.5
}: {
  digit: number
  delay?: number
  duration?: number
}) {
  const mv = useMotionValue(0)
  const spring = useSpring(mv, {
    stiffness: 100,
    damping: 30,
    duration: duration
  })

  const y = useTransform(spring, (latest) => {
    const current = Math.floor(latest) % 10
    const offset = (10 + digit - current) % 10
    let displacement = -offset * DIGIT_HEIGHT
    // 最短路径优化
    if (offset > 5) {
      displacement = (10 - offset) * DIGIT_HEIGHT
    }
    return displacement
  })

  useEffect(() => {
    const timer = setTimeout(() => {
      // 滚动多圈后停在目标数字
      mv.set(digit + 20)
    }, delay * 1000)
    return () => clearTimeout(timer)
  }, [digit, delay, mv])

  return (
    <div
      className="relative overflow-hidden"
      style={{ height: DIGIT_HEIGHT }}
    >
      <motion.div style={{ y }}>
        {DIGITS.map((n) => (
          <div
            key={n}
            className="flex items-center justify-center"
            style={{ height: DIGIT_HEIGHT }}
          >
            {n}
          </div>
        ))}
      </motion.div>
    </div>
  )
}

export function AnimatedNumberWheel({
  value,
  prefix = '',
  suffix = '',
  delay = 0,
  className = '',
  duration = 1.5,
  decimals = 0,
}: AnimatedNumberWheelProps) {
  // 处理小数
  const displayValue = decimals > 0
    ? value.toFixed(decimals)
    : Math.floor(value).toString()

  // 分解为数字数组
  const digits = useMemo(() => {
    return displayValue.split('').map((char, index) => ({
      char,
      isDigit: /\d/.test(char),
      key: `${index}-${char}`,
    }))
  }, [displayValue])

  return (
    <motion.span
      className={`inline-flex items-center ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ delay, duration: 0.3 }}
    >
      {prefix && (
        <motion.span
          initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: delay + 0.1 }}
        >
          {prefix}
        </motion.span>
      )}

      {digits.map(({ char, isDigit, key }, index) =>
        isDigit ? (
          <DigitWheel
            key={key}
            digit={parseInt(char)}
            delay={delay + index * 0.05}
            duration={duration}
          />
        ) : (
          <span key={key}>{char}</span>
        )
      )}

      {suffix && (
        <motion.span
          initial={{ opacity: 0, x: 10 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: delay + digits.length * 0.05 + 0.1 }}
        >
          {suffix}
        </motion.span>
      )}
    </motion.span>
  )
}
```

---

#### 2.2.3 问题 3：页面布局不协调

**关键文件**: `src/routes/slide_4.tsx`, `slide_5.tsx`, `slide_7.tsx`

**问题分析**:

| Slide | 问题 | 原因 |
|:------|:-----|:-----|
| slide_4 | 内容靠上 | `justify-center` + `mb-12` 破坏视觉中心 |
| slide_5 | 图表过大 | 雷达图 `height=280px` 超出 220px 限制 |
| slide_5 | 两栏不对称 | `items-start` 导致顶对齐 |
| slide_7 | KPI 右偏 | `flex-wrap` 在宽屏留大量右侧空白 |

**修复方案**:

| 修改项 | 当前 | 修复后 |
|:------|:-----|:------|
| 垂直对齐 | `items-start` | `items-center` |
| 图表高度 | 280px | 200px |
| 内容约束 | 无 | `max-w-6xl mx-auto` |
| 标题区 | 不固定 | `pt-20` 固定 |

---

#### 2.2.4 问题 4：页面切换闪屏

**关键文件**: `src/routes/__root.tsx:9-30`

**当前配置**:
```tsx
const pageVariants = {
  animate: {
    transition: {
      x: { type: 'spring', stiffness: 260, damping: 30 },  // ~800ms
      opacity: { duration: 0.25 }  // 250ms
    }
  }
}
```

**问题**: Spring 动画约 800ms，Opacity 仅 250ms，不同步导致闪屏

**修复方案**:
```tsx
const pageVariants = {
  initial: (direction: number) => ({
    x: direction > 0 ? '100%' : '-100%',
    opacity: 0,
  }),
  animate: {
    x: 0,
    opacity: 1,
    transition: {
      duration: 0.35,
      ease: [0.16, 1, 0.3, 1]  // 统一 Tween
    }
  },
  exit: (direction: number) => ({
    x: direction < 0 ? '100%' : '-100%',
    opacity: 0,
    transition: {
      duration: 0.3,
      ease: [0.16, 1, 0.3, 1]
    }
  })
}
```

**配置对比**:

| 属性 | 当前 | 修复后 |
|:----|:----|:------|
| 动画类型 | Spring | Tween |
| 入场时长 | ~800ms | 350ms |
| 退场时长 | ~800ms | 300ms |
| 总切换时长 | ~1.6s | ~650ms |

---

## 3. 技术规范

### 3.1 设计系统

#### 3.1.1 配色系统

```css
/* 背景色 */
--bg-base: #0A0A0A           /* 基础背景 */
--bg-card: #1A1A1A           /* 卡片背景 */
--bg-elevated: #262626       /* 提升元素 */

/* 文字色 */
--text-primary: #F5F5F5      /* 主文字 */
--text-secondary: #A3A3A3    /* 次要文字 */
--text-muted: #737373        /* 弱化文字 */

/* 强调色 */
--accent-blue: #60A5FA       /* 科技蓝 */
--accent-emerald: #34D399    /* 增长绿 */
--accent-amber: #D4A574      /* 奢华金 */
--accent-coral: #FB923C      /* 创意橙 */

/* 语义色 */
--success: #4ADE80           /* 正向 */
--warning: #FBBF24           /* 警告 */
--error: #F87171             /* 负向 */
```

#### 3.1.2 字体层级

| 用途 | Class | 示例 |
|:----|:-----|:----|
| Hero 标题 | `text-7xl lg:text-9xl font-black` | 封面大标题 |
| 章节标题 | `text-5xl lg:text-7xl font-bold` | 页面标题 |
| 副标题 | `text-2xl lg:text-3xl font-light text-gray-600` | 说明文字 |
| 正文 | `text-lg lg:text-xl leading-relaxed` | 段落内容 |
| KPI 数字 | `text-6xl lg:text-8xl font-black` | 关键数据 |
| KPI 标签 | `text-sm uppercase tracking-widest` | 数据标签 |

**禁止**: `text-xs` 用于任何可见文本

#### 3.1.3 布局规则

**间距规则**:
| 类型 | 规范值 | 禁止值 |
|:----|:------|:------|
| 页面边距 | `px-16 lg:px-20 py-16` | `px-8`, `px-12`, `py-8`, `py-12` |
| 区块间距 | `gap-12 lg:gap-16` | `gap-4`, `gap-6`, `gap-8` |
| 安全区 | 视口 85% | 内容贴边 |

**内容密度**:
| 规则 | 限制 |
|:----|:----|
| 最大栏数 | 3 栏 |
| 每栏最大条目 | 4 条 |
| 每页最大图表 | 2 个 |
| 单图表高度 | 180-220px (最大 250px) |

**垂直分布**:
| 区域 | 占比 |
|:----|:----|
| 标题区 | 顶部 20-25% |
| 内容区 | 中部 50-60% |
| 呼吸区 | 底部 15-20% |

### 3.2 设计哲学

**核心原则**: 极简、留白、呼吸感

**禁止模式 (Anti-patterns)**:
| 模式 | 原因 |
|:----|:----|
| `bg-white/80`, `bg-gray-100` 包裹文字 | 形成马赛克效果 |
| `rounded shadow border` 包裹数据 | 像后台管理系统 |
| `text-xs` 可见文本 | 可读性差 |
| 元素过于密集 | 缺乏呼吸感 |

**推荐模式 (Good Patterns)**:
| 模式 | 效果 |
|:----|:----|
| 文字直接显示在纯色背景 | 干净专业 |
| `border-l-4` 左侧彩条装饰 | 结构清晰 |
| 字体层级区分信息 | 层次分明 |
| 充分留白 | 高级感 |

### 3.3 动画规范

#### 3.3.1 时长指南

| 类型 | 时长 | 用途 |
|:----|:----|:----|
| 微反馈 | ~100ms | 按钮/切换/勾选 |
| 组件入场 | 200-300ms | 元素出现/视图变化 |
| 大幅移动 | 300-400ms | 页面切换/大范围变化 |
| 最大时长 | ≤500ms | 避免用户等待 |

**规则**: 入场略慢、退场略快（入场 300ms，退场 200-250ms）

#### 3.3.2 Easing 指南

| 场景 | Easing | 贝塞尔曲线 |
|:----|:------|:---------|
| 页面切换 | 快出慢入 | `[0.16, 1, 0.3, 1]` |
| 元素入场 | 标准入场 | `[0.22, 1, 0.36, 1]` |
| 退场 | 加速离开 | `[0.4, 0, 1, 1]` |
| 禁止 | linear | - (生硬) |

#### 3.3.3 无障碍

```tsx
// 必须支持 reduced motion
const prefersReducedMotion =
  window.matchMedia('(prefers-reduced-motion: reduce)').matches

const variants = prefersReducedMotion
  ? { initial: { opacity: 0 }, animate: { opacity: 1 } }  // 降级
  : fullAnimationVariants
```

### 3.4 组件 API 规范

#### 3.4.1 SlideWrapper (必需)

```tsx
import { SlideWrapper } from '@/components'

<SlideWrapper className="bg-white">
  {/* 内容 */}
</SlideWrapper>
```

**规则**:
- 必须是组件最外层容器
- 禁止在外层添加其他容器
- className 传入背景色覆盖

#### 3.4.2 组件速查表

| 类别 | 组件 | 关键 Props |
|:----|:----|:----------|
| 动画 | AnimatedText | delay, direction, duration |
| 动画 | AnimatedNumber | value, prefix, suffix |
| 动画 | AnimatedList | items, stagger, bullet |
| 图表 | SimpleLineChart | data, color, height |
| 图表 | SimpleBarChart | data, color, horizontal |
| 图表 | SimplePieChart | data, colors, innerRadius |
| 图表 | SimpleRadarChart | data, color, height (≤220px) |
| 3D | Model3DShowcase | model, environment, scale |
| 图片 | HeroImage | query (英文), title, align |
| 图片 | ImageContentSplit | query, imagePosition |

---

## 4. 系统性优化方案

### 4.1 问题根因分析

| 问题类型 | 根本原因 | 系统性解决方案 |
|:--------|:--------|:--------------|
| 布局混乱 | Worker Prompt 规则太多，关键规则被稀释 | Prompt 分层 + 机器可验证规则 |
| 样式不一致 | 设计系统未强制约束 | Design Tokens + Validator |
| 文件路径错误 | SDK 远程执行环境不同 | 相对路径强制 + 本地回写 |
| 内容质量不稳定 | 无质量检查环节 | Reviewer Agent + 自动化验证 |

### 4.2 优化方案 1: Prompt 三层架构

**当前问题**: Worker prompt 1400+ 行，关键规则仅占 7%

**优化方案**:

```
Layer 1: System Prompt (~300 words)
  → 角色定义 + 5 条黄金规则 + 输出格式

Layer 2: Task Prompt (~500 words)
  → 本页蓝图 + 设计 Tokens + 类型专属指令

Layer 3: Reference (按需加载)
  → 组件 API 文档 + Golden Example
```

**预期效果**:

| 指标 | 当前 | 优化后 |
|:----|:----|:------|
| Prompt 总长度 | 1400+ 行 | ~500 行 |
| 关键规则占比 | 7% | 40%+ |

### 4.3 优化方案 2: Context Pack 模块化

**当前问题**: 1255 行单一 JSON，page_toolkit 占 750 行

**模块化结构**:
```
context/
├── core.json           # (~200 行) 始终加载
├── components/         # 按需加载
│   ├── charts.json
│   ├── 3d.json
│   └── images.json
├── design/
│   ├── rules.json      # 机器可验证规则
│   └── forbidden.json  # 禁止模式清单
└── templates/          # Golden Examples (10 个)
```

### 4.4 优化方案 3: Validator + Reviewer

**增强版 Pipeline**:

```
Phase 1: Architect → blueprint.json
              ↓
Phase 2: Workers (并行) → slide_*.tsx
              ↓
Phase 3: Validator → validation_report.json  [新增]
              ↓
Phase 4: Reviewer Agent → 修复违规  [新增, 可选]
```

**Validator 完整实现**:

```python
#!/usr/bin/env python3
"""
Slide Validator - 自动检测代码违规
Usage: python validate_slides.py [--routes-dir PATH] [--output PATH]
"""

import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict

@dataclass
class ValidationResult:
    file_path: str
    errors: List[str]
    warnings: List[str]

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0

# 禁止模式
FORBIDDEN_PATTERNS = [
    ("bg-white/80", "禁止半透明背景包裹文字"),
    ("bg-gray-100", "禁止灰色背景包裹文字"),
    ("bg-slate-100", "禁止灰色背景包裹文字"),
    ("text-xs", "禁止使用 text-xs"),
]

# 间距警告
BAD_SPACING = ["px-8", "px-12", "py-8", "py-12"]

# 图表高度正则 (覆盖多种格式)
HEIGHT_PATTERNS = [
    r'height\s*[=:]\s*["\']?(\d+)',     # height=200, height: 200
    r'height=\{(\d+)\}',                 # height={200}
    r'height:\s*(\d+)px',                # CSS: height: 200px
]

def validate_slide(file_path: Path) -> ValidationResult:
    """验证单个 slide 文件"""
    if not file_path.exists():
        return ValidationResult(
            str(file_path),
            [f"文件不存在: {file_path.name}"],
            []
        )

    content = file_path.read_text(encoding='utf-8')
    errors = []
    warnings = []

    # 1. 检查禁止模式
    for pattern, message in FORBIDDEN_PATTERNS:
        if pattern in content:
            errors.append(f"{message}: 发现 '{pattern}'")

    # 2. 检查间距规则
    for pattern in BAD_SPACING:
        if pattern in content:
            warnings.append(f"间距不足: 建议使用 px-16+，当前: {pattern}")

    # 3. 检查图表高度
    for pattern in HEIGHT_PATTERNS:
        for match in re.finditer(pattern, content):
            height = int(match.group(1))
            if height > 250:
                errors.append(f"图表过高: {height}px > 250px (最大限制)")
            elif height > 220:
                warnings.append(f"图表高度偏大: {height}px (建议 180-220px)")

    # 4. 检查 SlideWrapper 使用
    if "SlideWrapper" not in content:
        errors.append("缺少 SlideWrapper 组件")

    # 5. 检查导入语句
    if not content.strip().startswith("import"):
        errors.append("文件第一行必须是 import 语句")

    # 6. 检查 Route 图标冲突
    if "from 'lucide-react'" in content and ", Route" in content:
        errors.append("禁止从 lucide-react 导入 Route 图标 (与 TanStack Router 冲突)")

    return ValidationResult(str(file_path), errors, warnings)

def validate_all_slides(routes_dir: Path) -> Dict[int, ValidationResult]:
    """验证所有 slide 文件"""
    results = {}
    for i in range(1, 11):
        slide_file = routes_dir / f"slide_{i}.tsx"
        results[i] = validate_slide(slide_file)
    return results

def generate_report(results: Dict[int, ValidationResult]) -> dict:
    """生成验证报告"""
    passed = sum(1 for r in results.values() if r.passed)
    failed = sum(1 for r in results.values() if not r.passed)

    return {
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{passed / len(results) * 100:.1f}%"
        },
        "details": {
            k: asdict(v) for k, v in results.items()
        }
    }

def main():
    parser = argparse.ArgumentParser(description="Slide Validator")
    parser.add_argument(
        "--routes-dir",
        default="src/routes",
        help="Routes 目录路径"
    )
    parser.add_argument(
        "--output",
        default="validation_report.json",
        help="报告输出路径"
    )
    parser.add_argument(
        "--fail-on-error",
        action="store_true",
        help="存在错误时返回非零退出码"
    )
    args = parser.parse_args()

    routes_dir = Path(args.routes_dir)
    if not routes_dir.exists():
        print(f"❌ 目录不存在: {routes_dir}")
        return 1

    print(f"🔍 验证 {routes_dir} 中的 slide 文件...")
    results = validate_all_slides(routes_dir)
    report = generate_report(results)

    # 输出报告
    output_path = Path(args.output)
    output_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )

    # 打印摘要
    summary = report["summary"]
    print(f"\n{'='*50}")
    print(f"验证完成: {summary['passed']}/{summary['total']} 通过 ({summary['pass_rate']})")
    print(f"{'='*50}")

    # 打印详细错误
    for slide_num, result in results.items():
        if result.errors:
            print(f"\n❌ slide_{slide_num}.tsx:")
            for err in result.errors:
                print(f"   - {err}")
        if result.warnings:
            print(f"\n⚠️  slide_{slide_num}.tsx:")
            for warn in result.warnings:
                print(f"   - {warn}")

    print(f"\n📄 报告已保存: {output_path}")

    if args.fail_on_error and summary["failed"] > 0:
        return 1
    return 0

if __name__ == "__main__":
    exit(main())
```

---

## 5. 实施计划

### 5.1 实施优先级

| 阶段 | 内容 | 优先级 | 预计工期 |
|:----|:----|:------|:--------|
| Phase A | 当前 4 个问题修复 | P0 | 1-2 天 |
| Phase B1 | Prompt 三层架构 | P1 | 2-3 天 |
| Phase B2 | Context Pack 模块化 | P1 | 2-3 天 |
| Phase B3 | Validator 脚本 | P2 | 1 天 |
| Phase B4 | Golden Examples | P2 | 3-4 天 |
| Phase B5 | Reviewer Agent | P3 | 2-3 天 |

### 5.2 Phase A: 修改文件清单

| 文件 | 修改内容 | 优先级 |
|:----|:--------|:------|
| `src/routes/__root.tsx` | Spring → Tween，统一 350ms | P0 |
| `src/components/SlideWrapper.tsx` | 移除 bg-white 硬编码 | P0 |
| `src/components/AnimatedNumberWheel.tsx` | 新增轮盘动画组件 | P1 |
| `src/routes/slide_1.tsx` | z-index 层级修复 | P1 |
| `src/routes/slide_4.tsx` | 布局调整 | P1 |
| `src/routes/slide_5.tsx` | 图表高度 + 布局 | P1 |
| `src/routes/slide_7.tsx` | KPI 布局调整 | P1 |

### 5.3 Phase A: 修复顺序

```
Phase A-1 (P0): 页面切换闪屏
  → 修改 __root.tsx
  → 测试切换流畅度

Phase A-2 (P0): 首页文字显示
  → 修改 SlideWrapper.tsx
  → 修改 slide_1.tsx z-index

Phase A-3 (P1): 布局优化
  → 修改 slide_4/5/7.tsx
  → 限制图表高度

Phase A-4 (P1): 数字动画
  → 新增 AnimatedNumberWheel
  → 更新组件导出
```

### 5.4 Phase B: 新建文件清单

| 文件/目录 | 内容 |
|:---------|:----|
| `prompts/system_prompt.md` | 核心 System Prompt |
| `prompts/task_templates/` | 10 个页面类型模板 |
| `context/core.json` | 核心配置 |
| `context/design/rules.json` | 机器可验证规则 |
| `context/templates/` | 10 个 Golden Examples |
| `scripts/validate_slides.py` | 验证脚本 |

---

## 6. 验收标准与测试方案

### 6.1 Phase A 验收标准

#### 6.1.1 页面切换 (问题 4)

| 验收项 | 标准 | 测试方法 |
|:------|:----|:--------|
| 切换时间 | ≤ 650ms | Chrome DevTools Performance 录制 |
| 无闪屏 | 无可见白屏/跳动 | 肉眼观察 + 录屏慢放 |
| 动画同步 | X 轴和透明度同步 | DevTools Animation 面板 |
| 导航支持 | 键盘/触摸/点击 | 功能测试 |

**页面切换性能测试步骤**:
1. 打开 Chrome DevTools → Performance 面板
2. 点击录制按钮
3. 连续按右箭头切换 5 次
4. 停止录制
5. 查看 "Main" 线程，每次切换的 Task 总时长应 ≤ 700ms

#### 6.1.2 首页文字 (问题 1)

| 验收项 | 标准 | 测试方法 |
|:------|:----|:--------|
| 文字可见性 | WCAG AA 对比度 ≥ 4.5:1 | Chrome Lighthouse |
| z-index | 背景 < 内容 | DevTools Elements 检查 |
| 首帧渲染 | 无模糊残留 | 录屏检查第一帧 |

#### 6.1.3 页面布局 (问题 3)

| 验收项 | 标准 | 测试方法 |
|:------|:----|:--------|
| slide_4 居中 | 内容在视觉中心 | 截图 + 辅助线检查 |
| slide_5 图表 | height ≤ 220px | 代码审查 + DevTools |
| slide_5 对齐 | 两栏垂直居中 | DevTools Elements |
| slide_7 KPI | 均匀分布 | 截图检查 |
| 边距 | ≥ px-16 | 代码审查 |

#### 6.1.4 数字动画 (问题 2)

| 验收项 | 标准 | 测试方法 |
|:------|:----|:--------|
| 轮盘效果 | 数字滚动可见 | 肉眼观察 |
| prefix/suffix | 正确显示 | 功能测试 |
| 小数支持 | 小数点正确显示 | 功能测试 |
| 动画时长 | 可配置 | 代码审查 |

### 6.2 Phase B 验收标准

| 模块 | 验收项 | 标准 |
|:----|:------|:----|
| Prompt | System Prompt 长度 | ≤ 300 words |
| Prompt | 关键规则占比 | ≥ 40% |
| Context | core.json 行数 | ≤ 200 行 |
| Validator | 检测禁止模式 | 100% 覆盖 |
| Validator | 报告格式 | 有效 JSON |
| Templates | 模板数量 | 10 个 |

### 6.3 性能指标

| 指标 | 基线目标 | 优化目标 | 验收标准 |
|:----|:--------|:--------|:---------|
| 总生成时间 | < 180s | < 150s | ≤ 180s |
| Architect 时间 | ≤ 60s | ≤ 45s | ≤ 60s |
| Workers 时间 | ≤ 90s | ≤ 75s | ≤ 90s |
| 成功率 | ≥ 80% | ≥ 90% | ≥ 80% (8/10) |
| 页面切换时间 | ≤ 700ms | ≤ 500ms | ≤ 700ms |

### 6.4 自动化测试

#### 6.4.1 Validator 集成

```bash
# 生成后自动验证
python scripts/run_ppt_generation.py "主题" && \
python scripts/validate_slides.py --fail-on-error
```

#### 6.4.2 视觉回归测试 (可选)

```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'http://localhost:5173',
    screenshot: 'on',
  },
})

// tests/slides.spec.ts
import { test, expect } from '@playwright/test'

test('slide visual regression', async ({ page }) => {
  for (let i = 1; i <= 10; i++) {
    await page.goto(`/slide_${i}`)
    await page.waitForTimeout(1000) // 等待动画
    await expect(page).toHaveScreenshot(`slide_${i}.png`, {
      maxDiffPixelRatio: 0.01,
    })
  }
})
```

---

## 7. 风险评估与缓解

### 7.1 风险矩阵

| 风险 | 可能性 | 影响 | 等级 | 缓解措施 |
|:----|:------|:----|:----|:--------|
| API 限流/超时 | 中 | 高 | 🟠 | 重试机制 + 指数退避 |
| Worker 部分失败 | 高 | 中 | 🟠 | 允许 2/10 失败，记录日志 |
| 生成代码语法错误 | 中 | 高 | 🟠 | Validator 检查 + 本地编译测试 |
| 样式不符合规范 | 高 | 低 | 🟡 | Validator 自动检测 |
| 3D 模型加载失败 | 低 | 中 | 🟡 | 降级为 2D 替代方案 |
| Unsplash API 不可用 | 低 | 低 | 🟢 | 使用本地占位图 |

### 7.2 错误处理策略

#### 7.2.1 Architect 失败

```python
# 重试策略
MAX_RETRIES = 2
RETRY_DELAY = 5  # 秒

for attempt in range(MAX_RETRIES + 1):
    try:
        blueprint = await run_architect(topic)
        if blueprint:
            break
    except Exception as e:
        if attempt < MAX_RETRIES:
            logger.warning(f"Architect 失败，{RETRY_DELAY}s 后重试...")
            await asyncio.sleep(RETRY_DELAY)
        else:
            logger.error("Architect 最终失败，终止生成")
            raise
```

#### 7.2.2 Worker 部分失败

```python
# 当前策略: ≥8/10 成功即通过
MIN_SUCCESS_COUNT = 8

if len(successful_slides) >= MIN_SUCCESS_COUNT:
    logger.info(f"生成完成: {len(successful_slides)}/10 成功")
else:
    logger.error(f"生成失败: 仅 {len(successful_slides)}/10 成功")
```

### 7.3 回滚策略

#### 7.3.1 代码修改回滚

```bash
# Phase A 修改前备份
git checkout -b backup/pre-phase-a
git add -A && git commit -m "备份: Phase A 修改前"

# 修改失败时回滚
git checkout main
git reset --hard backup/pre-phase-a
```

#### 7.3.2 生成文件回滚

```bash
# 生成前备份现有 slides
cp -r src/routes/slide_*.tsx .backup/

# 生成失败时恢复
cp .backup/slide_*.tsx src/routes/
```

### 7.4 监控指标

| 指标 | 采集方式 | 告警阈值 |
|:----|:--------|:--------|
| 生成成功率 | 日志分析 | < 70% |
| 平均生成时间 | 日志分析 | > 200s |
| Token 使用量 | API 响应 | > 100k/次 |
| Validator 通过率 | 验证报告 | < 80% |

---

## 8. 附录

### 8.1 Slide 类型映射

| 序号 | 类型 | 用途 | 推荐组件 |
|:----|:----|:----|:--------|
| 1 | cover | 封面 | HeroImage + 大标题 |
| 2 | hook | 钩子 | AnimatedNumber + AreaChart |
| 3 | problem | 痛点 | 左右分栏 + BarChart |
| 4 | insight | 洞察 | 核心洞察 + PieChart |
| 5 | solution | 方案 | 3步路径 + LineChart |
| 6 | product | 产品 | Model3DShowcase + 功能列表 |
| 7 | proof | 证据 | AnimatedNumber + 对比图 |
| 8 | roadmap | 路线图 | 时间线 + 4节点 |
| 9 | team | 团队 | 2-3人 + 头像 |
| 10 | cta | 行动号召 | CTA按钮 + 联系方式 |

### 8.2 Blueprint JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["design_system", "slides"],
  "properties": {
    "design_system": {
      "type": "object",
      "properties": {
        "primary_color": { "type": "string", "pattern": "^#[0-9a-fA-F]{6}$" },
        "secondary_color": { "type": "string", "pattern": "^#[0-9a-fA-F]{6}$" },
        "background": { "type": "string" },
        "mood": { "enum": ["tech", "professional", "creative"] }
      }
    },
    "slides": {
      "type": "array",
      "minItems": 10,
      "maxItems": 10,
      "items": {
        "type": "object",
        "required": ["slide_number", "type", "title"],
        "properties": {
          "slide_number": { "type": "integer", "minimum": 1, "maximum": 10 },
          "type": { "enum": ["cover", "hook", "problem", "insight", "solution", "product", "proof", "roadmap", "team", "cta"] },
          "title": { "type": "string", "maxLength": 50 },
          "subtitle": { "type": "string", "maxLength": 100 },
          "description": { "type": "string", "maxLength": 300 },
          "bullets": { "type": "array", "maxItems": 4 },
          "data_points": { "type": "array", "maxItems": 3 },
          "image_query": { "type": "string" },
          "use_hero_image": { "type": "boolean" },
          "3d_element": { "enum": ["car", "macbook", "iphone", "drone", null] }
        }
      }
    }
  }
}
```

### 8.3 常用命令速查

```bash
# 开发
npm run dev              # 启动开发服务器
npm run build            # 生产构建

# 生成
python scripts/run_ppt_generation.py "主题"

# 验证
python scripts/validate_slides.py
python scripts/validate_slides.py --fail-on-error  # CI 模式

# 日志
ls scripts/logs/         # 查看生成日志
```

### 8.4 Tailwind Class 速查

```
# 间距
px-16 lg:px-20 py-16     # 页面边距
gap-12 lg:gap-16         # 区块间距

# 字体
text-7xl lg:text-9xl font-black   # Hero
text-5xl lg:text-7xl font-bold    # 章节
text-2xl lg:text-3xl font-light   # 副标题
text-lg lg:text-xl                # 正文
text-sm uppercase tracking-widest # 标签

# 布局
flex items-center justify-center  # 居中
max-w-6xl mx-auto                 # 内容约束
```

### 8.5 Icon 禁用列表

```tsx
// ❌ 禁止
import { Route } from 'lucide-react'  // 与 TanStack Router 冲突

// ✅ 替代
import { Navigation, Map } from 'lucide-react'
```

---

## 变更记录

| 版本 | 日期 | 作者 | 变更内容 |
|:----|:----|:----|:--------|
| 1.0.0 | 2025-12-27 | Engineering Team | 初始版本 |
| 1.1.0 | 2025-12-27 | Engineering Team | 增加术语表、假设约束、依赖环境、测试方案、风险评估章节；完善代码示例；统一数据一致性 |

---

*本文档为 Hyper-PPT Module 项目的技术规格文档，包含系统架构、问题分析、技术规范、优化方案、实施计划、测试方案和风险评估。*
