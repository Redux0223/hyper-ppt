# 04 Typography Design Token System Specification

## 概述

本规范定义了 Hyper-PPT 项目的字体 Design Token 系统改造方案。核心目标是将字体配置与颜色配置统一管理，同时通过**预计算层架构**大幅减少 Claude SDK 的工作量。

---

## 1. 设计原则

### 1.1 最小化 AI 决策

| 决策类型 | 原方案 | 新方案 | Token 节省 |
|----------|--------|--------|-----------|
| 字体选择 | Architect 生成完整 typography_config | Python 关键词匹配 → 预定义 Stack | 200-400 |
| Google Fonts URL | AI 生成或硬编码 | Python 预计算字典映射 | 100-200 |
| 主题颜色 | Architect 生成完整 theme_config | Python 预定义模板 + Architect 确认 | 300-500 |
| 预算值 | Architect 每次指定 | 硬编码常量 | 50-100 |

**预计总节省：30-40% Architect tokens，10-15% 更快的管道**

### 1.2 单一数据源

- 字体 CSS 变量定义：`src/index.css`（唯一来源）
- 预计算配置：`scripts/design_templates.py`（唯一来源）
- 运行时配置：`src/theme/typography.config.ts`（自动生成）

---

## 2. 预计算层架构

### 2.1 核心文件：`scripts/design_templates.py`

这是一个**纯 Python 文件**，包含所有预定义的字体栈、主题模板和 Google Fonts URL。**无需 AI 参与**。

#### 2.1.1 字体栈定义 (FONT_STACKS)

```python
FONT_STACKS = {
    "tech": {
        "name": "科技感",
        "fonts": {
            "display": {"family": "Space Grotesk", "fallback": "sans-serif"},
            "title": {"family": "Montserrat", "fallback": "sans-serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": {
            "hero": {"size": "text-6xl lg:text-7xl", "weight": "font-bold", "tracking": "tracking-tight", "leading": "leading-tight"},
            "title": {"size": "text-4xl lg:text-5xl", "weight": "font-bold", "tracking": "tracking-tight", "leading": "leading-snug"},
            "subtitle": {"size": "text-xl lg:text-2xl", "weight": "font-normal", "tracking": "tracking-normal", "leading": "leading-normal"},
            "body": {"size": "text-lg", "weight": "font-normal", "tracking": "tracking-normal", "leading": "leading-relaxed"},
            "caption": {"size": "text-sm", "weight": "font-medium", "tracking": "tracking-widest", "leading": "leading-normal"},
            "stat": {"size": "text-7xl lg:text-8xl", "weight": "font-black", "tracking": "tracking-tighter", "leading": "leading-none"}
        }
    },
    "luxury": {
        "name": "奢华高端",
        "fonts": {
            "display": {"family": "Playfair Display", "fallback": "serif"},
            "title": {"family": "Cormorant Garamond", "fallback": "serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Serif SC", "fallback": "serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        }
    },
    "editorial": {
        "name": "编辑排版",
        "fonts": {
            "display": {"family": "Playfair Display", "fallback": "serif"},
            "title": {"family": "Montserrat", "fallback": "sans-serif"},
            "body": {"family": "Source Sans Pro", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        }
    },
    "minimal": {
        "name": "极简现代",
        "fonts": {
            "display": {"family": "Inter", "fallback": "sans-serif"},
            "title": {"family": "Inter", "fallback": "sans-serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        }
    },
    "creative": {
        "name": "创意活力",
        "fonts": {
            "display": {"family": "Outfit", "fallback": "sans-serif"},
            "title": {"family": "Outfit", "fallback": "sans-serif"},
            "body": {"family": "Nunito", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        }
    }
}
```

#### 2.1.2 Google Fonts URL 映射

```python
GOOGLE_FONTS_URLS = {
    "Inter": "family=Inter:wght@300;400;500;600;700;800;900",
    "Montserrat": "family=Montserrat:wght@400;500;600;700;800;900",
    "Playfair Display": "family=Playfair+Display:wght@400;500;600;700;800;900",
    "Space Grotesk": "family=Space+Grotesk:wght@400;500;600;700",
    "Source Sans Pro": "family=Source+Sans+3:wght@300;400;500;600;700",
    "Cormorant Garamond": "family=Cormorant+Garamond:wght@400;500;600;700",
    "Outfit": "family=Outfit:wght@300;400;500;600;700;800;900",
    "Nunito": "family=Nunito:wght@300;400;500;600;700;800;900",
    "Noto Sans SC": "family=Noto+Sans+SC:wght@300;400;500;700;900",
    "Noto Serif SC": "family=Noto+Serif+SC:wght@400;500;600;700;900",
    "JetBrains Mono": "family=JetBrains+Mono:wght@400;500;600;700"
}
```

#### 2.1.3 主题关键词匹配

```python
TOPIC_KEYWORDS = {
    "tech": ["科技", "tech", "ai", "人工智能", "软件", "software", "digital", "智能", "云", "cloud", "数据", "data"],
    "luxury": ["奢侈", "luxury", "premium", "高端", "金融", "finance", "投资", "investment", "银行", "珠宝", "jewelry"],
    "editorial": ["内容", "content", "媒体", "media", "出版", "publish", "文章", "article", "新闻", "news"],
    "minimal": ["简约", "minimal", "简洁", "clean", "现代", "modern", "极简"],
    "creative": ["创意", "creative", "设计", "design", "艺术", "art", "品牌", "brand", "营销", "marketing"]
}

def select_font_stack(topic: str) -> str:
    """根据主题关键词选择字体栈（纯 Python，无 AI）"""
    topic_lower = topic.lower()
    for stack_name, keywords in TOPIC_KEYWORDS.items():
        if any(kw in topic_lower for kw in keywords):
            return stack_name
    return "editorial"  # 默认使用 editorial 风格
```

#### 2.1.4 核心函数

```python
def get_typography_config(topic: str, override_stack: str = None) -> dict:
    """
    获取完整的 typography_config（纯 Python，无 AI）

    Args:
        topic: 用户输入的主题
        override_stack: Architect 可选覆盖的字体栈名称

    Returns:
        完整的 typography_config 字典
    """
    stack_name = override_stack or select_font_stack(topic)
    font_stack = copy.deepcopy(FONT_STACKS.get(stack_name, FONT_STACKS["editorial"]))
    font_stack["google_fonts_url"] = generate_google_fonts_url(font_stack)
    font_stack["selected_stack"] = stack_name
    return font_stack

def generate_google_fonts_url(font_stack: dict) -> str:
    """从字体栈生成完整的 Google Fonts URL（纯 Python，无 AI）"""
    fonts = font_stack.get("fonts", {})
    unique_families = set()
    for font_def in fonts.values():
        family = font_def.get("family", "")
        if family in GOOGLE_FONTS_URLS:
            unique_families.add(GOOGLE_FONTS_URLS[family])
    if not unique_families:
        return ""
    params = "&".join(sorted(unique_families))
    return f"https://fonts.googleapis.com/css2?{params}&display=swap"
```

---

## 3. Architect 输出简化

### 3.1 原方案（高 Token 消耗）

Architect 需要生成完整的 `typography_config` JSON（200-400 tokens）。

### 3.2 新方案（极简输出）

Architect 仅输出确认/覆盖字段（20-50 tokens）：

```json
{
  "global_style": {
    "base_theme": "dark_premium",
    "accent_color": "#3b82f6",
    "typography_mode": "editorial"
  },
  "typography_selection": {
    "font_stack": null,
    "title_font_override": null,
    "display_font_override": null
  },
  "slides": [...]
}
```

### 3.3 typography_selection 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `font_stack` | string \| null | 覆盖自动选择的字体栈，可选值: "tech" \| "luxury" \| "editorial" \| "minimal" \| "creative" |
| `title_font_override` | string \| null | 单独覆盖标题字体（不常用）|
| `display_font_override` | string \| null | 单独覆盖展示字体（不常用）|

**大多数情况下，所有字段留空（null）即可让系统自动选择。**

---

## 4. 每页字体覆盖

### 4.1 typography_override 结构

在 `slides` 数组中，每个 slide 可添加 `typography_override`：

```json
{
  "index": 1,
  "type": "cover",
  "typography_override": {
    "title_font": "display",
    "title_weight": "font-black",
    "title_size": "text-7xl lg:text-8xl",
    "subtitle_font": "body",
    "subtitle_weight": "font-light"
  }
}
```

### 4.2 可覆盖字段

| 字段 | 说明 | 示例值 |
|------|------|--------|
| `title_font` | 标题字体角色 | "display" \| "title" \| "body" |
| `title_weight` | 标题字重 | "font-bold" \| "font-black" |
| `title_size` | 标题大小 | "text-5xl lg:text-6xl" |
| `subtitle_font` | 副标题字体角色 | "body" \| "title" |
| `subtitle_weight` | 副标题字重 | "font-normal" \| "font-light" |
| `body_font` | 正文字体角色 | "body" |

---

## 5. 数据流

```
用户输入主题 (如"AI驱动的智能办公")
      │
      ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 0: Python 预计算 (无 AI，瞬时完成)                      │
│                                                              │
│  design_templates.py                                         │
│  ├─ select_font_stack("AI驱动...") → "tech"                 │
│  ├─ get_typography_config() → 完整字体配置                   │
│  └─ generate_google_fonts_url() → fonts.googleapis.com/...   │
│                                                              │
│  输出: pre_computed_config                                    │
└─────────────────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 1: Architect Agent (简化输出，≤60s)                    │
│                                                              │
│  输入: 用户主题 + pre_computed_config                        │
│                                                              │
│  输出 (简化):                                                │
│  ├─ global_style.base_theme: "dark_premium"                 │
│  ├─ global_style.accent_color: "#3b82f6"                    │
│  ├─ typography_selection: null (使用预计算，不覆盖)           │
│  └─ slides[10] (每页内容)                                   │
│                                                              │
│  ❌ 不再生成: 完整 typography_config (节省 200-400 tokens)   │
└─────────────────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 2: Python 后处理 (无 AI，瞬时完成)                      │
│                                                              │
│  run_ppt_generation.py                                       │
│  ├─ 合并 pre_computed_config 到 blueprint                   │
│  ├─ 应用 Architect 覆盖 (如果有)                            │
│  ├─ 更新 index.html 的 Google Fonts link                    │
│  └─ 生成 typography.config.ts                               │
└─────────────────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 3: Context Assembly (无 AI)                            │
│                                                              │
│  context_assembly.py                                         │
│  ├─ format_visual_contract() → 颜色注入                     │
│  └─ format_typography_contract() → 字体注入                  │
└─────────────────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 4: 10 Worker Agents (并行, ≤90s)                       │
│                                                              │
│  Worker 1-10 收到:                                           │
│  ├─ 完整提示词 (含字体合同)                                  │
│  ├─ 字体示例: style={{ fontFamily: "'Montserrat', sans" }}   │
│  └─ 颜色示例: className="bg-[#09090B] text-[#FAFAFA]"        │
└─────────────────────────────────────────────────────────────┘
      │
      ▼
   浏览器渲染 (Google Fonts 动态加载)
```

---

## 6. 文件修改清单

### 6.1 核心新增文件

| 文件 | 类型 | 说明 |
|------|------|------|
| `scripts/design_templates.py` | **CREATE** | 预计算层：字体栈、主题模板、Google Fonts 映射 |
| `src/theme/typography.config.ts` | CREATE | 运行时生成：当前 PPT 的字体配置 |

### 6.2 脚本与提示词修改

| 文件 | 操作 | 说明 |
|------|------|------|
| `prompts/architect_a.md` | MODIFY | **简化** typography 输出为仅覆盖字段 |
| `prompts/worker_a.md` | MODIFY | 添加字体使用示例 |
| `scripts/run_ppt_generation.py` | MODIFY | 集成 design_templates.py，注入预计算配置 |
| `scripts/context_assembly.py` | MODIFY | 添加 format_typography_contract() 函数 |
| `context_pack.json` | MODIFY | 更新 fonts 文档 |

### 6.3 硬编码字体引用整合

| 文件 | 行号 | 当前内容 | 操作 |
|------|------|----------|------|
| `index.html` | 9 | 硬编码 Google Fonts link | MODIFY - Python 脚本动态更新 |
| `src/index.css` | 59-64 | 字体 CSS 变量 | KEEP - 作为 fallback 保留 |
| `src/styles/_tokens.css` | 119-123 | 重复的字体变量定义 | DELETE - 移除重复 |
| `context/core/tokens.json` | 38-41 | font weights 定义 | MODIFY - 添加 typography section |

---

## 7. 执行顺序

### Phase 0: 创建预计算层（核心）
1. **创建 `scripts/design_templates.py`** - 包含:
   - `FONT_STACKS` 字典（5-6 个预定义字体栈）
   - `GOOGLE_FONTS_URLS` 字典（字体→URL 映射）
   - `TOPIC_KEYWORDS` 字典（主题关键词→字体栈映射）
   - `THEME_TEMPLATES` 字典（颜色模板）
   - `get_typography_config()` 函数
   - `generate_google_fonts_url()` 函数
   - `select_font_stack()` 函数

### Phase 1: 简化 Architect 输出
2. 修改 `prompts/architect_a.md` - 删除完整 typography_config 要求，改为可选的 `typography_selection` 覆盖
3. 更新示例 JSON 输出

### Phase 2: 集成预计算层到生成管道
4. 修改 `scripts/run_ppt_generation.py`:
   - 导入 design_templates
   - Architect 完成后调用 `get_typography_config()`
   - 填充 blueprint 的 typography_config
   - 添加 `update_index_html()` 更新 Google Fonts link

5. 修改 `scripts/context_assembly.py`:
   - 添加 `format_typography_contract()` 函数
   - 注入字体信息到 Worker prompts

### Phase 3: CSS Token 整合
6. 删除 `src/styles/_tokens.css` 的重复字体定义
7. 修改 `context/core/tokens.json` 添加 typography section

### Phase 4: Worker 端更新
8. 修改 `prompts/worker_a.md` - 添加字体使用示例
9. 修改 `context_pack.json` - 更新 fonts 文档

### Phase 5: 运行时文件生成
10. 创建 `src/theme/typography.config.ts` 模板
11. 实现 `index.html` 的 Google Fonts link 动态更新

### Phase 6: 测试验证
12. 测试主题关键词匹配（"AI智能" → tech stack）
13. 测试 Architect 覆盖功能
14. 测试完整 PPT 生成流程
15. 验证 Token 消耗减少

---

## 8. 边际情况处理

### 情况 1: Architect 未生成 typography_selection
→ 使用 `get_typography_config(topic)` 的默认行为

### 情况 2: 某页需要不同的标题字体
→ 在该页的 `typography_override` 中指定

### 情况 3: 用户希望全局修改字体
→ 修改 `design_templates.py` 中的 `FONT_STACKS` 字典

### 情况 4: Google Fonts 加载失败
→ CSS 变量中的 fallback 字体栈生效

### 情况 5: 新增字体需求
→ 在 `GOOGLE_FONTS_URLS` 中添加映射，在 `FONT_STACKS` 中使用

---

## 9. Worker 字体使用示例

### 9.1 通过 style 属性设置 font-family

```tsx
<h1 style={{ fontFamily: "'Montserrat', sans-serif" }}>标题</h1>
```

### 9.2 组合 Tailwind 类和 inline style

```tsx
<h1
  className="text-5xl font-bold tracking-tight text-[#FAFAFA]"
  style={{ fontFamily: "'Playfair Display', serif" }}
>
  封面标题
</h1>
```

### 9.3 使用预设的 CSS 类

```tsx
<h1 className="font-display text-5xl font-bold">使用 display 字体</h1>
<h2 className="font-title text-3xl font-semibold">使用 title 字体</h2>
<p className="font-body text-lg">使用 body 字体</p>
```

---

## 10. AI 工作量对比

| 项目 | 原方案 | 新方案 | 节省 |
|------|--------|--------|------|
| Architect 字体输出 | 200-400 tokens | 20-50 tokens | 80-90% |
| Google Fonts URL | AI 生成或硬编码 | Python 字典映射 | 100% |
| 主题匹配逻辑 | AI 推理 | Python 关键词匹配 | 100% |
| 每次运行总节省 | - | - | 约 500-750 tokens |

---

## 附录 A: 完整 typography.config.ts 模板

```typescript
/**
 * Typography Configuration
 * HYPER-PPT 2.0 Font Token System
 *
 * AUTO-GENERATED BY run_ppt_generation.py
 * This file is regenerated on each PPT generation run.
 */

export interface FontDefinition {
  family: string
  fallback: string
  stack: string
}

export interface ScaleLevel {
  size: string
  weight: string
  tracking: string
  leading: string
}

export interface TypographyConfig {
  selectedStack: string
  googleFontsUrl: string
  fonts: Record<string, FontDefinition>
  scale: Record<string, ScaleLevel>
}

export const currentTypography: TypographyConfig = {
  selectedStack: 'tech',
  googleFontsUrl: 'https://fonts.googleapis.com/css2?family=...',
  fonts: {
    display: { family: 'Space Grotesk', fallback: 'sans-serif', stack: "'Space Grotesk', sans-serif" },
    title: { family: 'Montserrat', fallback: 'sans-serif', stack: "'Montserrat', sans-serif" },
    body: { family: 'Inter', fallback: 'sans-serif', stack: "'Inter', sans-serif" },
    chinese: { family: 'Noto Sans SC', fallback: 'system-ui', stack: "'Noto Sans SC', system-ui" },
    mono: { family: 'JetBrains Mono', fallback: 'monospace', stack: "'JetBrains Mono', monospace" },
  },
  scale: {
    hero: { size: 'text-6xl lg:text-7xl', weight: 'font-bold', tracking: 'tracking-tight', leading: 'leading-tight' },
    title: { size: 'text-4xl lg:text-5xl', weight: 'font-bold', tracking: 'tracking-tight', leading: 'leading-snug' },
    subtitle: { size: 'text-xl lg:text-2xl', weight: 'font-normal', tracking: 'tracking-normal', leading: 'leading-normal' },
    body: { size: 'text-lg', weight: 'font-normal', tracking: 'tracking-normal', leading: 'leading-relaxed' },
    caption: { size: 'text-sm', weight: 'font-medium', tracking: 'tracking-widest', leading: 'leading-normal' },
    stat: { size: 'text-7xl lg:text-8xl', weight: 'font-black', tracking: 'tracking-tighter', leading: 'leading-none' },
  },
}

// Convenience exports
export const fonts = currentTypography.fonts
export const scale = currentTypography.scale

/**
 * Get font stack for a role
 */
export function getFontStack(role: keyof typeof currentTypography.fonts): string {
  return currentTypography.fonts[role]?.stack || currentTypography.fonts.body.stack
}

/**
 * Get scale styles for a level
 */
export function getScaleStyles(level: keyof typeof currentTypography.scale): ScaleLevel {
  return currentTypography.scale[level] || currentTypography.scale.body
}
```

---

## 附录 B: format_typography_contract() 函数

```python
def format_typography_contract(
    slide_blueprint: dict,
    global_style: dict,
    typography_config: dict
) -> str:
    """
    格式化字体合同 - 类似 format_visual_contract() 的颜色注入
    """
    slide_index = slide_blueprint.get("index", "?")
    typography_override = slide_blueprint.get("typography_override", {})

    fonts = typography_config.get("fonts", {})
    scale = typography_config.get("scale", {})

    def build_font_stack(font_key: str) -> str:
        font_def = fonts.get(font_key, {})
        family = font_def.get("family", "Inter")
        fallback = font_def.get("fallback", "sans-serif")
        return f"'{family}', {fallback}"

    # 应用覆盖
    active_title_font = typography_override.get("title_font", "title")
    active_title_weight = typography_override.get("title_weight", scale.get("title", {}).get("weight", "font-bold"))
    active_title_size = typography_override.get("title_size", scale.get("title", {}).get("size", "text-4xl lg:text-5xl"))

    return f"""## Typography Contract (Slide {slide_index})

### Font Stacks (直接在 style 属性中使用)
- **Display**: {build_font_stack('display')}
- **Title**: {build_font_stack('title')}
- **Body**: {build_font_stack('body')}
- **Chinese**: {build_font_stack('chinese')}

### 当前页字体配置
- **Title Font**: {active_title_font} → fontFamily: {build_font_stack(active_title_font)}
- **Title Weight**: {active_title_weight}
- **Title Size**: {active_title_size}

### Usage Example
```tsx
<h1
  className="{active_title_size} {active_title_weight} tracking-tight text-[#FAFAFA]"
  style={{{{ fontFamily: "{build_font_stack(active_title_font)}" }}}}
>
  {{title}}
</h1>
```
"""
```

---

*文档版本: 1.0*
*创建日期: 2026-01-01*
*最后更新: 2026-01-01*
