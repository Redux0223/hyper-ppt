# Font Token 全链路设计

## 概述

本文档记录了 HYPER-PPT 2.0 字体 Token 系统的完整设计与实现，实现了**通过修改 `typography.config.ts` 即可改变所有 slide 字体**的目标，无需重新运行生成脚本。

---

## 1. 问题诊断

### 1.1 颜色管道为什么能工作？

```
theme.config.ts (修改这里)
      ↓
injectCssVariables() (读取配置)
      ↓
:root { --text-primary: #FAFAFA }
      ↓
.text-theme-primary { color: var(--text-primary) }
      ↓
刷新浏览器 → 颜色立即改变 ✅
```

**关键**：颜色是纯数据值，不需要外部加载。

### 1.2 字体管道的问题

```
typography.config.ts (修改这里)
      ↓
injectTypographyVariables() (读取配置)
      ↓
:root { --font-title: 'Poppins', sans-serif }
      ↓
.font-title { font-family: var(--font-title) }
      ↓
刷新浏览器 → ❌ 字体不变！

为什么？因为 index.html 中的 Google Fonts link 没有更新：
<link href="https://fonts.googleapis.com/css2?family=Montserrat..." rel="stylesheet">
浏览器仍然加载的是旧字体（Montserrat），而不是新字体（Poppins）
```

---

## 2. 解决方案：动态 Google Fonts 加载

### 2.1 核心思路

让 `typography.config.ts` 同时包含：
1. 字体定义（fonts）
2. Google Fonts URL（googleFontsUrl）

在运行时，ThemeProvider 动态加载 Google Fonts：

```
typography.config.ts
{
  googleFontsUrl: "https://fonts.googleapis.com/css2?family=Poppins...",
  fonts: {
    title: { family: 'Poppins', ... }
  }
}
      ↓
ThemeProvider.tsx (on mount)
      ↓
1. loadGoogleFonts(googleFontsUrl)  ← 动态加载字体
2. injectTypographyVariables()      ← 注入 CSS 变量
      ↓
字体加载完成 + CSS 变量设置
      ↓
刷新浏览器 → 字体立即改变 ✅
```

---

## 3. 实现文件

### 3.1 loadGoogleFonts.ts - 动态字体加载

**文件**: `src/theme/loadGoogleFonts.ts`

```typescript
let currentFontLink: HTMLLinkElement | null = null
const loadedUrls = new Set<string>()

export function loadGoogleFonts(url: string): Promise<void> {
  return new Promise((resolve, reject) => {
    if (!url || loadedUrls.has(url)) {
      resolve()
      return
    }

    // 移除旧的字体链接
    if (currentFontLink && currentFontLink.href !== url) {
      currentFontLink.remove()
    }

    // 创建新的字体链接
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = url
    link.id = 'dynamic-google-fonts'
    link.onload = () => {
      loadedUrls.add(url)
      resolve()
    }
    link.onerror = () => reject(new Error('Failed to load fonts'))

    document.head.appendChild(link)
    currentFontLink = link
  })
}
```

### 3.2 ThemeProvider.tsx - 集成动态加载

**文件**: `src/theme/ThemeProvider.tsx`

```typescript
import { loadGoogleFonts } from './loadGoogleFonts'
import { currentTypography } from './typography.config'

useEffect(() => {
  if (enableCssSync) {
    // 1. 颜色注入（立即）
    injectCssVariables(theme.colors)

    // 2. 字体加载（动态）
    if (currentTypography.googleFontsUrl) {
      loadGoogleFonts(currentTypography.googleFontsUrl)
        .then(() => injectTypographyVariables())
        .catch(() => injectTypographyVariables()) // 失败时使用 fallback
    } else {
      injectTypographyVariables()
    }

    // 3. 主题属性设置
    document.documentElement.setAttribute('data-theme', theme.mode)
  }
}, [theme, enableCssSync])
```

### 3.3 index.html - 移除硬编码

**文件**: `index.html`

```html
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Hyper-PPT</title>

  <!-- Preconnect 保留用于性能优化 -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

  <!-- 字体现在由 ThemeProvider 动态加载 -->
</head>
```

### 3.4 typography.config.ts - 唯一真相源

**文件**: `src/theme/typography.config.ts`

```typescript
export const currentTypography: TypographyConfig = {
  selectedStack: 'tech',

  // 关键：这个 URL 会被动态加载
  googleFontsUrl: 'https://fonts.googleapis.com/css2?family=Inter...&display=swap',

  fonts: {
    display: { family: 'Space Grotesk', fallback: 'sans-serif', stack: "'Space Grotesk', sans-serif" },
    title: { family: 'Montserrat', fallback: 'sans-serif', stack: "'Montserrat', sans-serif" },
    body: { family: 'Inter', fallback: 'sans-serif', stack: "'Inter', sans-serif" },
    chinese: { family: 'Noto Sans SC', fallback: 'system-ui', stack: "'Noto Sans SC', system-ui" },
    mono: { family: 'JetBrains Mono', fallback: 'monospace', stack: "'JetBrains Mono', monospace" }
  },

  scale: { ... }
}
```

---

## 4. 最终数据流

```
┌─────────────────────────────────────────────────────────────────┐
│                    PPT 生成后的运行时流程                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  typography.config.ts (用户直接编辑)                              │
│  ┌─────────────────────────────────────┐                        │
│  │ googleFontsUrl: "https://fonts..."  │                        │
│  │ fonts.title.family: "Poppins"       │                        │
│  │ fonts.title.stack: "'Poppins'..."   │                        │
│  └─────────────────────────────────────┘                        │
│         ↓                                                        │
│  ThemeProvider.tsx (应用启动时)                                   │
│         ↓                                                        │
│  loadGoogleFonts(googleFontsUrl)                                 │
│  ┌─────────────────────────────────────┐                        │
│  │ 动态创建 <link href="..." />        │                        │
│  │ 浏览器开始下载字体                   │                        │
│  └─────────────────────────────────────┘                        │
│         ↓                                                        │
│  injectTypographyVariables()                                     │
│  ┌─────────────────────────────────────┐                        │
│  │ :root { --font-title: 'Poppins' }   │                        │
│  └─────────────────────────────────────┘                        │
│         ↓                                                        │
│  _tokens.css                                                     │
│  ┌─────────────────────────────────────┐                        │
│  │ .font-title { font-family: var() }  │                        │
│  └─────────────────────────────────────┘                        │
│         ↓                                                        │
│  Slides (使用 .font-title, .font-display 类)                    │
│         ↓                                                        │
│  浏览器渲染 → 使用 Poppins 字体 ✅                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. 修改字体的步骤（用户操作）

### 5.1 字体角色与 Slide 元素映射

在修改字体前，先了解每个字体角色对应的 Slide 元素：

| 字体角色 | CSS 变量 | 对应 Slide 元素 | 使用类名 |
|:---|:---|:---|:---|
| `display` | `--font-display` | Hero 大标题、超大数字 | `.font-display` |
| `title` | `--font-title` | 页面标题 (h1, h2) | `.font-title` |
| `body` | `--font-body` | 正文、副标题、bullets | `.font-body` 或默认继承 |
| `chinese` | `--font-chinese` | 中文内容 | `.font-chinese` |
| `mono` | `--font-mono` | 代码、技术数据 | `.font-mono` |

**重要**: 没有显式字体类的元素（如 `<p>`, `<span>`）会继承 `body` 字体。

### 5.2 从 Google Fonts 获取字体

1. 访问 [Google Fonts](https://fonts.google.com/)
2. 搜索并选择想要的字体
3. 点击 "Get font" → "Get embed code"
4. 复制 `<link>` 标签中的 URL

**示例**: 选择 DM Sans + Ma Shan Zheng

```html
<!-- Google Fonts 提供的代码 -->
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&family=Ma+Shan+Zheng&display=swap" rel="stylesheet">
```

提取 URL 部分：
```
https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&family=Ma+Shan+Zheng&display=swap
```

### 5.3 修改 typography.config.ts（关键步骤）

**文件路径**: `src/theme/typography.config.ts`

**必须同步修改两处**:

```typescript
export const currentTypography: TypographyConfig = {
  selectedStack: 'premium',

  // ========== 第一处：googleFontsUrl ==========
  // 将 Google Fonts URL 粘贴到这里
  // 注意：保留其他字体（如 Montserrat, Space Grotesk）以免影响其他元素
  googleFontsUrl: 'https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&family=Ma+Shan+Zheng&family=JetBrains+Mono:wght@400;500;600;700&family=Montserrat:wght@400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap',

  fonts: {
    display: {
      family: 'Space Grotesk',
      fallback: 'sans-serif',
      stack: "'Space Grotesk', sans-serif",
    },
    title: {
      family: 'Montserrat',
      fallback: 'sans-serif',
      stack: "'Montserrat', sans-serif",
    },

    // ========== 第二处：fonts.body ==========
    // 修改 family 和 stack 为新字体名称
    body: {
      family: 'DM Sans',           // ← 字体名称（必须与 URL 中一致）
      fallback: 'sans-serif',      // ← 备用字体
      stack: "'DM Sans', sans-serif",  // ← 完整字体栈（用于 CSS）
    },

    // ========== 第二处：fonts.chinese ==========
    chinese: {
      family: 'Ma Shan Zheng',     // ← 中文书法字体
      fallback: 'cursive, system-ui',
      stack: "'Ma Shan Zheng', cursive, system-ui",
    },

    mono: {
      family: 'JetBrains Mono',
      fallback: 'monospace',
      stack: "'JetBrains Mono', monospace",
    }
  },

  scale: { ... }
}
```

### 5.4 修改规则总结

| 修改位置 | 字段 | 说明 | 示例 |
|:---|:---|:---|:---|
| `googleFontsUrl` | URL | 添加新字体的 Google Fonts URL | `...family=DM+Sans...` |
| `fonts.XXX.family` | 字体名 | 字体的英文名称 | `'DM Sans'` |
| `fonts.XXX.fallback` | 备用 | 字体加载失败时使用 | `'sans-serif'` |
| `fonts.XXX.stack` | 字体栈 | CSS font-family 值 | `"'DM Sans', sans-serif"` |

### 5.5 完整示例：将正文改为高级字体

**需求**: 将正文从 Inter 改为 DM Sans，中文改为马善政书法体

**修改前**:
```typescript
googleFontsUrl: '...family=Inter:wght@300;400;500;600;700;800;900&...',
fonts: {
  body: {
    family: 'Inter',
    fallback: 'sans-serif',
    stack: "'Inter', sans-serif",
  },
  chinese: {
    family: 'Noto Sans SC',
    fallback: 'system-ui, sans-serif',
    stack: "'Noto Sans SC', system-ui, sans-serif",
  },
}
```

**修改后**:
```typescript
googleFontsUrl: '...family=DM+Sans:ital,opsz,wght@0,9..40,100..1000;1,9..40,100..1000&family=Ma+Shan+Zheng&...',
fonts: {
  body: {
    family: 'DM Sans',
    fallback: 'sans-serif',
    stack: "'DM Sans', sans-serif",
  },
  chinese: {
    family: 'Ma Shan Zheng',
    fallback: 'cursive, system-ui',
    stack: "'Ma Shan Zheng', cursive, system-ui",
  },
}
```

### 5.6 刷新浏览器验证

保存文件后，刷新浏览器即可看到效果。

**验证数据流**:
```
typography.config.ts 修改
      ↓
Vite HMR 热更新
      ↓
loadGoogleFonts() 加载新 URL
      ↓
<link href="...DM+Sans..."> 动态注入
      ↓
injectTypographyVariables() 更新 CSS 变量
      ↓
:root { --font-body: 'DM Sans', sans-serif }
      ↓
Slide 正文使用 DM Sans ✅
```

### 5.7 常见错误

| 错误 | 原因 | 解决方案 |
|:---|:---|:---|
| 字体不生效 | 只改了 `fonts.xxx.family`，没改 `googleFontsUrl` | 两处都要改 |
| 字体名称不匹配 | `family` 名称与 URL 中不一致 | 确保名称完全一致（含空格） |
| 部分字重不可用 | URL 中没包含需要的字重 | 在 Google Fonts 选择完整字重 |
| 中文不生效 | 没有修改 `fonts.chinese` | 中文单独配置 |

---

## 6. 文件清单

| 文件 | 操作 | 说明 |
|:---|:---|:---|
| `src/theme/loadGoogleFonts.ts` | CREATE | 动态加载 Google Fonts 工具 |
| `src/theme/ThemeProvider.tsx` | MODIFY | 集成 loadGoogleFonts |
| `src/theme/index.ts` | MODIFY | 导出 loadGoogleFonts |
| `index.html` | MODIFY | 移除硬编码 Google Fonts link |
| `src/styles/_tokens.css` | MODIFY | 添加 Typography Token Classes |
| `scripts/font_post_processor.py` | CREATE | Worker 生成后自动添加 font classes |

---

## 7. Font Token Classes

### 7.1 核心字体类

```css
.font-display { font-family: var(--font-display); }  /* 展示字体 */
.font-title { font-family: var(--font-title); }      /* 标题字体 */
.font-body { font-family: var(--font-body); }        /* 正文字体 */
.font-sans { font-family: var(--font-sans); }        /* 无衬线 */
.font-mono { font-family: var(--font-mono); }        /* 等宽字体 */
```

### 7.2 语义化字体角色

```css
.text-hero { font-family: var(--font-display); font-weight: 700; ... }
.text-headline { font-family: var(--font-title); font-weight: 700; ... }
.text-subheadline { font-family: var(--font-body); font-weight: 400; ... }
.text-metric { font-family: var(--font-display); font-weight: 900; ... }
```

### 7.3 组合类

```css
.slide-hero-text { font-family: var(--font-display); font-size: var(--text-display-lg); ... }
.slide-title-text { font-family: var(--font-title); font-size: var(--text-h1); ... }
.slide-subtitle-text { font-family: var(--font-body); font-size: var(--text-h3); ... }
.slide-metric-text { font-family: var(--font-display); font-size: var(--text-display-xl); ... }
```

---

## 8. Font Post-Processor

### 8.1 功能

Worker 生成的 slide 代码会被自动处理：

```tsx
// 处理前
<h1 className="text-4xl font-bold">标题</h1>

// 处理后
<h1 className="font-title text-4xl font-bold">标题</h1>
```

### 8.2 使用

```bash
# 自动集成到 run_ppt_generation.py
# 无需手动调用

# 手动处理单个文件
python scripts/font_post_processor.py --slide 3 --routes src/routes
```

---

## 9. 优势

1. **单一真相源** - 只需修改 `typography.config.ts`
2. **即时生效** - 刷新浏览器即可看到变化
3. **无需运行脚本** - 不需要 `run_ppt_generation.py`
4. **与颜色管道一致** - 修改方式与 `theme.config.ts` 完全相同
5. **字体初次展现即美观** - 动态加载确保字体正确加载

---

## 10. 与颜色管道对比

| 特性 | 颜色管道 | 字体管道 |
|:---|:---|:---|
| 配置文件 | `theme.config.ts` | `typography.config.ts` |
| 注入函数 | `injectCssVariables()` | `injectTypographyVariables()` |
| CSS 变量 | `--text-primary`, `--bg-base` | `--font-title`, `--font-display` |
| Token Classes | `.text-theme-primary` | `.font-title`, `.font-display` |
| 后处理器 | `color_post_processor.py` | `font_post_processor.py` |
| 外部加载 | 无需 | `loadGoogleFonts()` |

---

## 11. 注意事项

1. **首次加载延迟** - 字体从 Google Fonts CDN 加载需要时间，可能有短暂的 FOUT（无样式文本闪烁）
2. **中文字体较大** - Noto Sans SC 等中文字体文件较大，建议保留 preconnect 优化
3. **离线支持** - 如需离线使用，需要额外的字体缓存策略
4. **同步更新** - 修改字体时，同时更新 `googleFontsUrl` 和 `fonts.xxx.family`
