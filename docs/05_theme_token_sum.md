# Design Token 全链路设计总结

## 概述

本文档记录了 HYPER-PPT 2.0 主题 Token 系统的完整设计与实现过程，实现了**通过修改单一配置文件即可改变所有 slide 颜色**的目标。

---

## 1. 问题诊断

### 1.1 原始问题

Worker Agent 生成的 slide 代码使用硬编码颜色值，导致 Token 链路断裂：

```tsx
// ❌ Worker 生成的代码 (问题)
<div className="text-[#FAFAFA] bg-[#09090B]">
  <span className="text-[#3b82f6]">强调文字</span>
</div>
```

### 1.2 链路断裂分析

```
Architect ✅ → Context Assembly ✅ → Worker ❌ → Runtime ❌
                                      ↓
                              Worker 硬编码颜色
                              text-[#FAFAFA]
                              bg-[#09090B]
                                      ↓
                              修改 theme.config.ts 无效
```

### 1.3 根本原因

1. **Worker 提示词指令被忽略** - 尽管提示词包含使用 Token Classes 的指令，但 LLM 仍输出硬编码值
2. **缺乏强制机制** - 没有后处理步骤确保颜色使用 Token
3. **三套冲突的颜色定义** - theme.config.ts、_tokens.css、硬编码值

---

## 2. 解决方案架构

### 2.1 Token 全链路设计

```
┌─────────────────────────────────────────────────────────────┐
│              TOKEN FLOW (修复后)                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  theme.config.ts (唯一真相源)                                │
│       ↓                                                      │
│  ThemeProvider.injectCssVariables()                         │
│       ↓                                                      │
│  :root CSS 变量                                              │
│  --bg-base, --text-primary, --accent-primary, etc.          │
│       ↓                                                      │
│  _tokens.css Token Utility Classes                          │
│  .text-theme-primary { color: var(--text-primary); }        │
│  .bg-theme-base { background-color: var(--bg-base); }       │
│       ↓                                                      │
│  Worker 生成代码 (硬编码颜色)                                 │
│       ↓                                                      │
│  Color Post-Processor (自动替换)                             │
│  text-[#FAFAFA] → text-theme-primary                        │
│       ↓                                                      │
│  最终 slide 文件 (使用 Token Classes)                        │
│       ↓                                                      │
│  修改 theme.config.ts → 全部颜色变化 ✅                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Per-Slide 主题系统

```
┌─────────────────────────────────────────────────────────────┐
│              PER-SLIDE THEMING                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  slideThemes.ts                                             │
│  ┌─────────────────────────────────┐                        │
│  │ slideThemes[2] = { mode: 'light' } │                     │
│  └─────────────────────────────────┘                        │
│       ↓                                                      │
│  SlideWrapper (slideIndex={2})                              │
│       ↓                                                      │
│  getSlideThemeColors(2, globalColors, globalMode)           │
│       ↓                                                      │
│  返回 lightTheme (白色背景 + 黑色文字)                       │
│       ↓                                                      │
│  injectSlideVariables() 在元素上覆盖 CSS 变量               │
│       ↓                                                      │
│  Slide 2 显示为浅色主题，其他页保持深色                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 核心文件结构

```
src/
├── theme/
│   ├── theme.config.ts      # 唯一真相源：颜色定义
│   ├── slideThemes.ts       # Per-slide 主题覆盖配置
│   ├── ThemeProvider.tsx    # 主题上下文 + CSS 变量注入
│   ├── injectCssVariables.ts # CSS 变量注入工具
│   └── index.ts             # 统一导出
├── styles/
│   └── _tokens.css          # Token Utility Classes 定义
├── components/
│   └── SlideWrapper.tsx     # 支持 per-slide 主题的容器
└── routes/
    └── slide_*.tsx          # 使用 Token Classes 的 slide 文件

scripts/
├── run_ppt_generation.py    # 主生成脚本 (含后处理集成)
└── color_post_processor.py  # 颜色后处理器
```

---

## 4. 关键实现

### 4.1 theme.config.ts - 唯一真相源

```typescript
// src/theme/theme.config.ts

export const lightTheme: ThemeColors = {
  bg: {
    base: '#FAFAFA',      // 主背景 - 白色
    raised: '#FFFFFF',    // 卡片背景
    elevated: '#F4F4F5',  // 悬浮层
    surface: '#E4E4E7',   // 表面层
  },
  text: {
    primary: '#09090B',   // 主文字 - 黑色
    secondary: '#52525B', // 次文字
    muted: '#71717A',     // 辅助文字
    disabled: '#A1A1AA',  // 禁用文字
  },
  accent: {
    primary: '#3b82f6',   // 主强调色
    blue: '#60A5FA',
    emerald: '#34D399',
    // ...
  },
  // ...
}

export const darkTheme: ThemeColors = {
  bg: {
    base: '#09090B',      // 主背景 - 深黑
    raised: '#18181B',
    elevated: '#27272A',
    surface: '#3F3F46',
  },
  text: {
    primary: '#FAFAFA',   // 主文字 - 白色
    secondary: '#A1A1AA',
    muted: '#71717A',
    disabled: '#52525B',
  },
  // ...
}
```

### 4.2 _tokens.css - Token Utility Classes

```css
/* src/styles/_tokens.css */

/* Background Tokens */
.bg-theme-base { background-color: var(--bg-base); }
.bg-theme-raised { background-color: var(--bg-raised); }
.bg-theme-elevated { background-color: var(--bg-elevated); }

/* Text Tokens */
.text-theme-primary { color: var(--text-primary); }
.text-theme-secondary { color: var(--text-secondary); }
.text-theme-muted { color: var(--text-muted); }

/* Accent Tokens */
.text-accent-primary { color: var(--accent-primary); }
.bg-accent-primary { background-color: var(--accent-primary); }
.border-accent-primary { border-color: var(--accent-primary); }

/* Semantic Tokens */
.text-semantic-success { color: var(--color-success); }
.bg-semantic-warning { background-color: var(--color-warning); }
```

### 4.3 slideThemes.ts - Per-Slide 配置

```typescript
// src/theme/slideThemes.ts

export const slideThemes: Record<number, SlideThemeOverride | null> = {
  1: null,                    // 使用全局主题 (dark)
  2: { mode: 'light' },       // 强制浅色主题 (白色背景)
  3: null,
  4: null,
  5: null,
  6: null,
  7: null,
  8: null,
  9: null,
  10: null,
}

export function getSlideThemeColors(
  slideIndex: number,
  globalColors: ThemeColors,
  globalMode: ThemeMode
): ThemeColors {
  const override = slideThemes[slideIndex]

  if (!override || !override.mode) {
    return globalColors
  }

  if (override.mode === globalMode) {
    return globalColors
  }

  return override.mode === 'dark' ? darkTheme : lightTheme
}
```

### 4.4 SlideWrapper.tsx - Per-Slide 主题注入

```tsx
// src/components/SlideWrapper.tsx

export function SlideWrapper({
  children,
  className = '',
  slideIndex,
  texture = 'grid',
}: SlideWrapperProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const { colors: globalColors, mode: globalMode } = useTheme()

  // 获取当前 slide 的有效颜色
  const effectiveColors = slideIndex
    ? getSlideThemeColors(slideIndex, globalColors, globalMode)
    : globalColors

  // 注入 per-slide CSS 变量
  useEffect(() => {
    if (containerRef.current && slideIndex && slideThemes[slideIndex]) {
      injectSlideVariables(containerRef.current, effectiveColors)
    }
  }, [slideIndex, effectiveColors])

  return (
    <div
      ref={containerRef}
      className={`... bg-theme-base ${className}`}
    >
      {children}
    </div>
  )
}
```

### 4.5 color_post_processor.py - 颜色后处理

```python
# scripts/color_post_processor.py

DARK_THEME_COLORS = {
    "bg": {
        "#09090B": "bg-theme-base",
        "#18181B": "bg-theme-raised",
        "#27272A": "bg-theme-elevated",
    },
    "text": {
        "#FAFAFA": "text-theme-primary",
        "#A1A1AA": "text-theme-secondary",
        "#71717A": "text-theme-muted",
    },
    "accent": {
        "#3b82f6": "text-accent-primary",
        "#60A5FA": "text-accent-blue",
        "#34D399": "text-accent-emerald",
    }
}

def process_slide_colors(code: str, slide_index: int, theme: str = "dark"):
    """
    自动替换硬编码颜色为 Token Classes

    转换示例:
    - text-[#FAFAFA] → text-theme-primary
    - bg-[#09090B] → bg-theme-base
    - text-[#3b82f6] → text-accent-primary
    """
    mapping = build_replacement_map(theme)

    for pattern, replacement in mapping.items():
        code = code.replace(pattern, replacement)

    # 确保 SlideWrapper 有 slideIndex
    code = ensure_slide_index(code, slide_index)

    return code, stats
```

### 4.6 run_ppt_generation.py - 集成后处理

```python
# scripts/run_ppt_generation.py (line 2110-2145)

# Worker 生成文件后，自动执行颜色后处理
try:
    current_code = slide_file.read_text(encoding="utf-8")

    # 获取主题模式
    theme_mode = "dark"
    if global_style:
        base_theme = global_style.get("base_theme", "dark_premium")
        theme_mode = "light" if "light" in base_theme.lower() else "dark"

    # 执行颜色后处理
    processed_code, color_stats = process_slide_colors(
        current_code, slide_index, theme_mode
    )

    # 写回处理后的代码
    if color_stats["total_replacements"] > 0:
        slide_file.write_text(processed_code, encoding="utf-8")
        logger.success(f"Worker {slide_index}: Color post-processing applied")

except Exception as e:
    logger.warning(f"Post-processing failed: {e}")
```

---

## 5. 颜色映射表

### 5.1 背景色映射

| 硬编码值 | Token Class | CSS 变量 |
|:---|:---|:---|
| `bg-[#09090B]` | `bg-theme-base` | `var(--bg-base)` |
| `bg-[#18181B]` | `bg-theme-raised` | `var(--bg-raised)` |
| `bg-[#27272A]` | `bg-theme-elevated` | `var(--bg-elevated)` |
| `bg-[#3F3F46]` | `bg-theme-surface` | `var(--bg-surface)` |

### 5.2 文字色映射

| 硬编码值 | Token Class | CSS 变量 |
|:---|:---|:---|
| `text-[#FAFAFA]` | `text-theme-primary` | `var(--text-primary)` |
| `text-[#A1A1AA]` | `text-theme-secondary` | `var(--text-secondary)` |
| `text-[#71717A]` | `text-theme-muted` | `var(--text-muted)` |
| `text-[#52525B]` | `text-theme-disabled` | `var(--text-disabled)` |

### 5.3 强调色映射

| 硬编码值 | Token Class | CSS 变量 |
|:---|:---|:---|
| `text-[#3b82f6]` | `text-accent-primary` | `var(--accent-primary)` |
| `bg-[#3b82f6]` | `bg-accent-primary` | `var(--accent-primary)` |
| `border-[#3b82f6]` | `border-accent-primary` | `var(--accent-primary)` |
| `text-[#60A5FA]` | `text-accent-blue` | `var(--accent-blue)` |
| `text-[#34D399]` | `text-accent-emerald` | `var(--accent-emerald)` |

---

## 6. 使用指南

### 6.1 全局改色

修改 `src/theme/theme.config.ts` 中的颜色值：

```typescript
// 将全局主强调色从蓝色改为绿色
export const darkTheme: ThemeColors = {
  // ...
  accent: {
    primary: '#10b981',  // 改为绿色
    // ...
  },
}
```

**效果**：所有使用 `text-accent-primary` 的元素自动变为绿色。

### 6.2 单页改色

修改 `src/theme/slideThemes.ts`：

```typescript
export const slideThemes = {
  1: null,                    // 深色主题
  2: { mode: 'light' },       // 浅色主题 (白色背景)
  3: null,
  // ...
}
```

**效果**：Slide 2 使用白色背景 + 黑色文字，其他页保持深色。

### 6.3 批量处理现有 slides

```bash
# 运行颜色后处理器
python scripts/color_post_processor.py --routes src/routes --theme dark --verbose
```

**输出示例**：
```
✅ slide_1.tsx: 3 替换, slideIndex=添加
✅ slide_2.tsx: 7 替换, slideIndex=添加
⏭️  slide_3.tsx: 无需修改
...
总计: 72 个颜色替换
```

---

## 7. 测试验证

### 7.1 生成测试

```bash
python scripts/run_ppt_generation.py "Token测试-智能办公平台"
```

**结果**：
- 10/10 slides 生成成功
- 72 个硬编码颜色自动替换为 Token Classes
- 所有 SlideWrapper 自动添加 slideIndex

### 7.2 构建验证

```bash
npm run build
```

**结果**：构建成功，无 TypeScript 错误。

### 7.3 运行时验证

1. 启动开发服务器：`npm run dev`
2. 访问 `/slide_2` - 显示白色背景（已配置 light mode）
3. 访问其他页 - 显示深色背景（全局 dark mode）
4. 修改 `theme.config.ts` 中的颜色 → 刷新后所有页面颜色变化

---

## 8. 最佳实践

### 8.1 Slide 代码规范

```tsx
// ✅ 正确：使用 Token Classes
<SlideWrapper slideIndex={3} className="bg-theme-base">
  <h1 className="text-theme-primary">标题</h1>
  <p className="text-theme-secondary">副标题</p>
  <button className="bg-accent-primary text-white">按钮</button>
</SlideWrapper>

// ❌ 错误：硬编码颜色 (会被后处理器自动修复)
<div className="text-[#FAFAFA] bg-[#09090B]">
  <span className="text-[#3b82f6]">文字</span>
</div>
```

### 8.2 主题配置规范

```typescript
// slideThemes.ts - 清晰的主题覆盖
export const slideThemes = {
  1: null,                    // 使用全局主题
  2: { mode: 'light' },       // 明确指定浅色
  3: null,
  4: { mode: 'dark' },        // 强制深色（即使全局是浅色）
  // ...
}
```

### 8.3 后处理器使用

- **自动模式**：生成脚本已集成，无需手动调用
- **手动模式**：`python scripts/color_post_processor.py -r src/routes`
- **单文件**：`python scripts/color_post_processor.py -s 3` (只处理 slide_3)

---

## 9. 总结

### 9.1 实现成果

| 目标 | 状态 |
|:---|:---|
| 全局改色（修改配置即生效） | ✅ 完成 |
| Per-slide 主题覆盖 | ✅ 完成 |
| Worker 硬编码自动修复 | ✅ 完成 |
| 运行时主题切换 | ✅ 完成 |
| TypeScript 类型安全 | ✅ 完成 |

### 9.2 关键文件

| 文件 | 职责 |
|:---|:---|
| `theme.config.ts` | 颜色定义（唯一真相源） |
| `slideThemes.ts` | Per-slide 主题配置 |
| `_tokens.css` | Token Utility Classes |
| `SlideWrapper.tsx` | 主题注入容器 |
| `color_post_processor.py` | 硬编码颜色自动修复 |

### 9.3 设计原则

1. **单一真相源** - 所有颜色定义集中在 `theme.config.ts`
2. **CSS 变量桥接** - Token Classes 使用 CSS 变量，支持运行时覆盖
3. **后处理保障** - 即使 Worker 输出硬编码，也会被自动修复
4. **渐进增强** - Per-slide 主题是可选功能，不影响全局主题

---

## 10. Q&A 实现过程记录

本节记录了 Token 系统设计与实现过程中的关键对话和决策。

### Q1: 验证自动化脚本功能

**用户需求**：
> "自行探索、测试、研究自动化脚本是否可以正常运行并验证功能可行性直至确认生效"

**执行步骤**：

1. **检查 Python 依赖**
   ```bash
   python -c "import anthropic; import claude_agent_sdk; print('OK')"
   # 结果: OK
   ```

2. **验证 API Key 配置**
   ```bash
   python -c "import os; print(len(os.environ.get('ANTHROPIC_API_KEY', '')))"
   # 结果: 142 (已配置)
   ```

3. **测试 context_assembly.py Token Classes 输出**
   ```python
   from context_assembly import build_worker_prompt_a
   prompt = build_worker_prompt_a(slide_index=1, ...)
   assert "text-theme-primary" in prompt  # ✅ 通过
   assert "bg-theme-base" in prompt       # ✅ 通过
   ```

4. **运行完整生成测试**
   ```bash
   python scripts/run_ppt_generation.py "Token测试-智能办公平台"
   # 结果: 10/10 slides 生成成功, 115.7s
   ```

**发现问题**：
- 生成的 slide 文件仍使用硬编码颜色 `text-[#FAFAFA]`
- Worker 忽略了提示词中的 Token Classes 指令

---

### Q2: 添加颜色后处理系统

**用户需求**：
> "添加后处理自动替换硬编码颜色为 Token Classes，而不改变提示词本身，将这些颜色全都与 token 中的绑定，只通过改变 token 即可改变 ppt 中的色彩"

**解决方案**：

1. **创建 `color_post_processor.py`**
   - 定义颜色映射表 (hex → Token Class)
   - 实现 `process_slide_colors()` 替换函数
   - 实现 `ensure_slide_index()` 确保 SlideWrapper 有 slideIndex

2. **集成到 `run_ppt_generation.py`**
   ```python
   # Worker 生成文件后执行
   processed_code, stats = process_slide_colors(code, slide_index, theme_mode)
   slide_file.write_text(processed_code)
   ```

3. **测试后处理效果**
   ```bash
   python scripts/color_post_processor.py --routes src/routes --theme dark --verbose
   # 结果: 72 个颜色替换
   ```

**验证结果**：
```tsx
// 处理前
<h1 className="text-[#FAFAFA]">标题</h1>

// 处理后
<h1 className="text-theme-primary">标题</h1>
```

---

### Q3: 将第二页背景改为白色

**用户需求**：
> "请你尝试将第二页背景改为白色"

**实现方式**：

修改 `src/theme/slideThemes.ts`：
```typescript
export const slideThemes = {
  1: null,
  2: { mode: 'light' },  // 添加这行
  3: null,
  // ...
}
```

**验证**：
```bash
npm run build  # 构建成功
npm run dev    # 访问 /slide_2 显示白色背景
```

**效果**：
- Slide 2 背景: `#FAFAFA` (白色)
- Slide 2 文字: `#09090B` (黑色)
- 其他页保持深色主题

---

## 11. 详细使用指南

### 11.1 场景一：全局更换主题色

**需求**：将所有页面的主强调色从蓝色改为紫色

**步骤**：

1. 打开 `src/theme/theme.config.ts`
2. 找到 `darkTheme.accent.primary` 和 `lightTheme.accent.primary`
3. 修改颜色值：
   ```typescript
   accent: {
     primary: '#8b5cf6',  // 从 #3b82f6 改为紫色
     // ...
   }
   ```
4. 保存文件，刷新浏览器

**影响范围**：所有使用 `text-accent-primary`、`bg-accent-primary`、`border-accent-primary` 的元素

---

### 11.2 场景二：单页使用不同主题

**需求**：让第 5 页使用浅色主题（白色背景）

**步骤**：

1. 打开 `src/theme/slideThemes.ts`
2. 修改对应配置：
   ```typescript
   export const slideThemes = {
     // ...
     5: { mode: 'light' },  // 添加或修改这行
     // ...
   }
   ```
3. 确保 `slide_5.tsx` 中的 SlideWrapper 有 `slideIndex={5}`
4. 保存文件，刷新浏览器

**注意**：文字颜色会自动适配（浅色背景用深色文字）

---

### 11.3 场景三：批量修复已有 slides

**需求**：项目中已有的 slides 使用硬编码颜色，需要批量转换

**方式一：命令行批量处理**
```bash
cd scripts
python color_post_processor.py --routes ../src/routes --theme dark --verbose
```

**方式二：处理单个文件**
```bash
python color_post_processor.py --slide 3 --routes ../src/routes
```

**方式三：在 Python 中调用**
```python
from color_post_processor import process_slide_colors

code = open("src/routes/slide_1.tsx").read()
processed, stats = process_slide_colors(code, slide_index=1, theme="dark")
print(f"替换了 {stats['total_replacements']} 处颜色")
```

---

### 11.4 场景四：新增自定义 Token Class

**需求**：添加一个新的语义颜色 Token

**步骤**：

1. 在 `src/theme/theme.config.ts` 添加颜色值：
   ```typescript
   semantic: {
     success: '#4ADE80',
     warning: '#FBBF24',
     error: '#F87171',
     info: '#60A5FA',
     highlight: '#FACC15',  // 新增
   }
   ```

2. 在 `src/styles/_tokens.css` 添加 Token Class：
   ```css
   .text-semantic-highlight { color: var(--color-highlight); }
   .bg-semantic-highlight { background-color: var(--color-highlight); }
   ```

3. 在 `src/theme/injectCssVariables.ts` 添加注入：
   ```typescript
   root.style.setProperty('--color-highlight', colors.semantic.highlight)
   ```

4. (可选) 在 `color_post_processor.py` 添加映射：
   ```python
   "semantic": {
     "#FACC15": "text-semantic-highlight",
   }
   ```

---

### 11.5 场景五：调试主题问题

**问题**：某个页面颜色不对

**调试步骤**：

1. **检查 SlideWrapper 是否有 slideIndex**
   ```tsx
   <SlideWrapper slideIndex={3}>  // 必须有这个 prop
   ```

2. **检查 slideThemes.ts 配置**
   ```typescript
   slideThemes[3]  // null = 使用全局, { mode: 'light' } = 浅色
   ```

3. **检查浏览器 DevTools**
   - 选中元素，查看 Computed Styles
   - 检查 CSS 变量值：`--bg-base`, `--text-primary` 等
   - 查看是否被其他样式覆盖

4. **检查是否有残留硬编码**
   ```bash
   grep -r "text-\[#" src/routes/slide_3.tsx
   grep -r "bg-\[#" src/routes/slide_3.tsx
   ```

---

### 11.6 常见问题 FAQ

**Q: 为什么修改 theme.config.ts 后颜色没变化？**

A: 检查以下几点：
1. 确保修改的是正确的主题（darkTheme 或 lightTheme）
2. 确保使用的是 Token Classes 而非硬编码颜色
3. 清除浏览器缓存后刷新

**Q: Per-slide 主题不生效？**

A: 检查以下几点：
1. SlideWrapper 必须有 `slideIndex` prop
2. slideThemes.ts 中对应索引必须有配置
3. 确保 SlideWrapper 组件正确导入了主题函数

**Q: 后处理器没有替换某些颜色？**

A: 可能原因：
1. 该颜色值不在映射表中（需要添加）
2. 颜色格式不匹配（大小写、空格）
3. 使用了非标准 Tailwind 语法

**Q: 如何添加新的颜色映射？**

A: 在 `color_post_processor.py` 的 `DARK_THEME_COLORS` 或 `LIGHT_THEME_COLORS` 中添加：
```python
"text": {
    "#YOUR_HEX": "text-your-token",
}
```
