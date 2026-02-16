"""
Context Assembly Module
=======================
按照 IMPROVE_SPEC 实现按页裁剪的 Context 组装逻辑

核心思路：
1. 始终加载 core/ 下的 tokens.json, hard_rules.md, style_grammar_a.md
2. 注入从 Architect blueprint 获取的 visual contract
3. 按 allowed_component_families 加载对应的 component docs
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional

# ============================================================
# 日志配置
# ============================================================

def get_logger(name: str = "context_assembly") -> logging.Logger:
    """获取或创建 logger"""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)

        # 控制台 handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    return logger

# 模块级 logger
_logger = get_logger()


def _log_operation(
    operation: str,
    success: bool,
    details: Dict[str, Any],
    error: Optional[str] = None
) -> None:
    """
    统一的操作日志记录

    Args:
        operation: 操作名称
        success: 是否成功
        details: 详细信息字典
        error: 错误信息 (如果失败)
    """
    if success:
        _logger.info(f"[{operation}] ✅ 成功 | {json.dumps(details, ensure_ascii=False, default=str)[:200]}")
        _logger.debug(f"[{operation}] 详情: {json.dumps(details, ensure_ascii=False, default=str)}")
    else:
        _logger.error(f"[{operation}] ❌ 失败 | {error}")
        _logger.debug(f"[{operation}] 详情: {json.dumps(details, ensure_ascii=False, default=str)}")


# ============================================================
# 路径配置
# ============================================================

PROJECT_ROOT = Path(__file__).parent.parent.absolute()
CONTEXT_DIR = PROJECT_ROOT / "context"


def load_file(path: Path) -> str:
    """安全加载文件内容"""
    try:
        if path.exists():
            return path.read_text(encoding="utf-8")
    except Exception:
        pass
    return ""


def format_visual_contract(
    slide_blueprint: dict,
    global_style: dict,
    global_budgets: dict
) -> str:
    """
    格式化视觉合同 - 从 Architect blueprint 提取并格式化为 Worker 可读的约束
    现在包含完整的 theme_config 颜色信息
    """
    slide_index = slide_blueprint.get("index", slide_blueprint.get("slide_number", "?"))

    # 提取主题颜色
    base_theme = global_style.get("base_theme", "light_premium")
    accent_color = global_style.get("accent_color", "#60A5FA")

    # 获取 theme_config (如果存在)
    theme_config = global_style.get("theme_config", {})
    theme_colors = theme_config.get("colors", {})

    # 计算主题对应的颜色 (从 theme_config 或默认值)
    is_dark = "dark" in base_theme.lower()

    # 详细日志: 记录颜色来源
    color_source = "theme_config" if theme_colors else "default"

    if theme_colors:
        bg = theme_colors.get("bg", {})
        text = theme_colors.get("text", {})
        accent = theme_colors.get("accent", {})
        glass = theme_colors.get("glass", {})

        bg_base = bg.get("base", "#09090B" if is_dark else "#FAFAFA")
        text_primary = text.get("primary", "#FAFAFA" if is_dark else "#09090B")
        text_secondary = text.get("secondary", "#A1A1AA" if is_dark else "#52525B")
        accent_primary = accent.get("primary", accent_color)
        glass_bg = glass.get("bg", "rgba(255,255,255,0.05)" if is_dark else "rgba(0,0,0,0.03)")
    else:
        if is_dark:
            bg_base = "#09090B"
            text_primary = "#FAFAFA"
            text_secondary = "#A1A1AA"
            glass_bg = "rgba(255, 255, 255, 0.05)"
        else:
            bg_base = "#FAFAFA"
            text_primary = "#09090B"
            text_secondary = "#52525B"
            glass_bg = "rgba(0, 0, 0, 0.03)"
        accent_primary = accent_color

    # 详细日志: 记录颜色注入
    _log_operation(
        operation="COLOR_INJECTION",
        success=True,
        details={
            "slide_index": slide_index,
            "color_source": color_source,
            "base_theme": base_theme,
            "is_dark": is_dark,
            "colors": {
                "bg_base": bg_base,
                "text_primary": text_primary,
                "text_secondary": text_secondary,
                "accent_primary": accent_primary,
                "glass_bg": glass_bg
            }
        }
    )

    # 提取布局合同
    layout_contract = slide_blueprint.get("layout_contract", {})
    hero_ratio = layout_contract.get("hero_ratio", 0.5)
    density = layout_contract.get("density", 0.4)
    structure = layout_contract.get("structure", "single_hero")

    # 格式化 allowed_component_families
    families = slide_blueprint.get("allowed_component_families", ["Typography", "Charts"])
    families_str = "\n".join([f"- {f}" for f in families])

    return f"""# 📋 VISUAL CONTRACT (本页视觉合同)

## 全局预算 (Global Budgets)
- **装饰预算**: {global_budgets.get("decor_budget_max", 2)} 个装饰元素上限
- **动效预算**: {global_budgets.get("motion_budget_max", 6)} 个动画元素上限
- **颜色预算**: {global_budgets.get("color_budget_total", 3)} 种颜色
- **循环动画**: {"允许" if global_budgets.get("loop_animation_allowed", False) else "禁止"}

## 颜色系统 (使用 Token Classes)

### ⚠️ 重要：使用 Token Classes，禁止硬编码颜色！

Worker 生成代码时**必须**使用 Token Classes，而非硬编码颜色值。
这样可以通过修改 design token 文件来全局或逐页改变颜色。

### 使用示例

```tsx
// ✅ 正确: 使用 Token Classes
<SlideWrapper slideIndex={{{slide_index}}}>
  <div className="bg-theme-base">
    <h1 className="text-theme-primary">标题</h1>
    <p className="text-theme-secondary">内容</p>
    <span className="text-accent-primary">强调</span>
  </div>
</SlideWrapper>

// ❌ 禁止: 硬编码颜色值
<h1 className="text-[#FAFAFA]">错误</h1>
<div className="bg-[#09090B]">错误</div>
<span className="text-[#3b82f6]">错误</span>
```

### 可用 Token Classes (必须使用)

| 用途 | Token Class | 当前值 |
|------|-------------|--------|
| 主背景 | `bg-theme-base` | {bg_base} |
| 卡片背景 | `bg-theme-raised` | (elevated) |
| 悬浮背景 | `bg-theme-elevated` | (surface) |
| 主文字 | `text-theme-primary` | {text_primary} |
| 次文字 | `text-theme-secondary` | {text_secondary} |
| 辅助文字 | `text-theme-muted` | (muted) |
| 强调色 | `text-accent-primary` | {accent_primary} |
| 强调背景 | `bg-accent-primary` | {accent_primary} |
| 强调边框 | `border-accent-primary` | {accent_primary} |

### 其他强调色 Token Classes
- `text-accent-blue`, `text-accent-emerald`, `text-accent-amber`
- `text-accent-coral`, `text-accent-violet`, `text-accent-cyan`, `text-accent-rose`

### 当前主题信息 (仅供参考，不要直接使用值)
- **主题模式**: {'dark' if is_dark else 'light'}
- **背景色**: {bg_base}
- **主文字**: {text_primary}
- **强调色**: {accent_primary}

## 布局合同
- **视觉意图**: {slide_blueprint.get("visual_intent", "editorial")}
- **Hero 比例**: {hero_ratio} (主视觉元素占 {int(hero_ratio * 100)}% 视觉权重)
- **密度**: {density} (文字密度预算 {int(density * 100)}%)
- **结构**: {structure}

## 锚点要求
- **锚点类型**: {slide_blueprint.get("anchor_type", "chart")}
- 此元素**必须**是视觉中心
- 锚点应占据 40-60% 的视觉面积

## 允许的组件族
{families_str}
"""


def format_typography_contract(
    slide_blueprint: dict,
    global_style: dict,
    typography_config: dict
) -> str:
    """
    格式化字体合同 - 类似 format_visual_contract() 的颜色注入
    将预计算的字体配置注入到 Worker prompts 中

    Args:
        slide_blueprint: 单页蓝图数据
        global_style: 全局样式
        typography_config: 预计算的字体配置 (来自 design_templates.py)

    Returns:
        格式化的字体合同字符串
    """
    slide_index = slide_blueprint.get("index", slide_blueprint.get("slide_number", "?"))
    typography_override = slide_blueprint.get("typography_override", {})

    fonts = typography_config.get("fonts", {})
    scale = typography_config.get("scale", {})
    selected_stack = typography_config.get("selected_stack", "editorial")

    def build_font_stack(font_key: str) -> str:
        font_def = fonts.get(font_key, {})
        family = font_def.get("family", "Inter")
        fallback = font_def.get("fallback", "sans-serif")
        return f"'{family}', {fallback}"

    # 应用每页覆盖
    active_title_font = typography_override.get("title_font", "title")
    active_title_weight = typography_override.get("title_weight", scale.get("title", {}).get("weight", "font-bold"))
    active_title_size = typography_override.get("title_size", scale.get("title", {}).get("size", "text-4xl lg:text-5xl"))
    active_subtitle_font = typography_override.get("subtitle_font", "body")
    active_body_font = typography_override.get("body_font", "body")

    # 构建 scale 表格
    scale_rows = []
    for level_name, level_def in scale.items():
        scale_rows.append(
            f"| {level_name} | {level_def.get('size', '')} | {level_def.get('weight', '')} | "
            f"{level_def.get('tracking', '')} | {level_def.get('leading', '')} |"
        )
    scale_table = "\n".join(scale_rows)

    _log_operation(
        operation="TYPOGRAPHY_INJECTION",
        success=True,
        details={
            "slide_index": slide_index,
            "selected_stack": selected_stack,
            "has_override": bool(typography_override),
            "title_font": active_title_font,
            "fonts": {k: v.get("family") for k, v in fonts.items()}
        }
    )

    return f"""## Typography Contract (Slide {slide_index})

### 选中的字体栈: {selected_stack}

### Font Stacks (直接在 style 属性中使用)
- **Display**: {build_font_stack('display')}
- **Title**: {build_font_stack('title')}
- **Body**: {build_font_stack('body')}
- **Chinese**: {build_font_stack('chinese')}
- **Mono**: {build_font_stack('mono')}

### 当前页字体配置
- **Title Font**: {active_title_font} → fontFamily: {build_font_stack(active_title_font)}
- **Title Weight**: {active_title_weight}
- **Title Size**: {active_title_size}
- **Subtitle Font**: {active_subtitle_font} → fontFamily: {build_font_stack(active_subtitle_font)}
- **Body Font**: {active_body_font} → fontFamily: {build_font_stack(active_body_font)}

### Scale Reference
| Role | Size | Weight | Tracking | Leading |
|------|------|--------|----------|---------|
{scale_table}

### Usage Examples

#### 方式1: CSS class + inline style (推荐)
```tsx
<h1
  className="{active_title_size} {active_title_weight} tracking-tight text-theme-primary"
  style={{{{ fontFamily: "{build_font_stack(active_title_font)}" }}}}
>
  {{title}}
</h1>
```

#### 方式2: 纯 CSS class (使用 CSS 变量)
```tsx
<h1 className="font-title {active_title_size} {active_title_weight} tracking-tight text-theme-primary">
  {{title}}
</h1>
```

### ⚠️ 重要：禁止硬编码字体名称
```tsx
// ❌ 错误: 硬编码字体
<h1 style={{{{ fontFamily: "Arial" }}}}>标题</h1>

// ✅ 正确: 使用 Typography Contract 中的字体栈
<h1 style={{{{ fontFamily: "{build_font_stack('title')}" }}}}>标题</h1>
```
"""


def assemble_worker_context(
    slide_blueprint: dict,
    global_style: Optional[dict] = None,
    global_budgets: Optional[dict] = None
) -> str:
    """
    为特定 slide 组装裁剪后的 context
    
    Args:
        slide_blueprint: 单页蓝图数据
        global_style: 全局样式 (base_theme, accent_color, typography_mode)
        global_budgets: 全局预算 (color, decor, motion limits)
    
    Returns:
        组装好的 context 字符串
    """
    context_parts = []
    
    # 默认值
    if global_style is None:
        global_style = {
            "base_theme": "dark_premium",
            "accent_color": "#3b82f6",
            "typography_mode": "editorial"
        }
    
    if global_budgets is None:
        global_budgets = {
            "color_budget_total": 3,
            "decor_budget_max": 2,
            "motion_budget_max": 6,
            "loop_animation_allowed": False
        }
    
    # 1. 始终加载 core 文件
    tokens = load_file(CONTEXT_DIR / "core" / "tokens.json")
    if tokens:
        context_parts.append(f"# 🎨 设计 Tokens\n```json\n{tokens}\n```")
    
    hard_rules = load_file(CONTEXT_DIR / "core" / "hard_rules.md")
    if hard_rules:
        context_parts.append(hard_rules)
    
    style_grammar = load_file(CONTEXT_DIR / "core" / "style_grammar_a.md")
    if style_grammar:
        context_parts.append(style_grammar)
    
    # 2. 注入视觉合同
    visual_contract = format_visual_contract(slide_blueprint, global_style, global_budgets)
    context_parts.append(visual_contract)
    
    # 3. 按 allowed_component_families 加载组件文档
    allowed_families = slide_blueprint.get("allowed_component_families", [])
    
    family_to_file = {
        "Charts": "charts.md",
        "Images": "images.md",
        "3D": "3d.md",
        "Typography": "typography.md",
        "Decorations": "decorations.md",
        "Animation": "typography.md",  # Animation 与 Typography 合并
    }
    
    loaded_files = set()
    for family in allowed_families:
        filename = family_to_file.get(family)
        if filename and filename not in loaded_files:
            content = load_file(CONTEXT_DIR / "components" / filename)
            if content:
                context_parts.append(f"\n---\n\n{content}")
                loaded_files.add(filename)
    
    return "\n\n---\n\n".join(context_parts)


def build_worker_prompt_a(
    slide_index: int,
    slide_blueprint: dict,
    global_style: dict,
    global_budgets: dict,
    typography_config: Optional[dict] = None
) -> str:
    """
    构建 Style A 的 Worker 完整提示词

    包含 6 层约束:
    1. Hard Rules
    2. Visual Contract (颜色)
    3. Typography Contract (字体) - 新增
    4. Design Grammar
    5. Component Toolkit (裁剪后)
    6. Pre-flight Self-check
    """
    _logger.info(f"[BUILD_PROMPT] Slide {slide_index} 开始构建提示词")

    # 组装裁剪后的 context
    tailored_context = assemble_worker_context(
        slide_blueprint=slide_blueprint,
        global_style=global_style,
        global_budgets=global_budgets
    )

    # 添加 Typography Contract (如果有)
    typography_contract = ""
    if typography_config:
        typography_contract = format_typography_contract(
            slide_blueprint=slide_blueprint,
            global_style=global_style,
            typography_config=typography_config
        )
        _logger.debug(f"[BUILD_PROMPT] Typography contract generated ({len(typography_contract)} 字符)")

    _log_operation(
        operation="CONTEXT_ASSEMBLY",
        success=True,
        details={
            "slide_index": slide_index,
            "slide_type": slide_blueprint.get("type"),
            "anchor_type": slide_blueprint.get("anchor_type"),
            "families": slide_blueprint.get("allowed_component_families", []),
            "context_length": len(tailored_context),
            "has_typography_config": typography_config is not None
        }
    )

    # 读取 worker_a.md 模板
    worker_template_path = PROJECT_ROOT / "prompts" / "worker_a.md"
    worker_template = load_file(worker_template_path)

    if worker_template:
        _logger.debug(f"[BUILD_PROMPT] 加载 worker_a.md ({len(worker_template)} 字符)")
    else:
        _logger.warning("[BUILD_PROMPT] worker_a.md 未找到，使用空模板")
    
    # 替换模板中的占位符
    slide_type = slide_blueprint.get("type", "content")
    layout_contract = slide_blueprint.get("layout_contract") or {}
    
    # 安全获取数值字段，处理 None 和非数值情况
    def safe_float(val, default=0.5):
        if val is None:
            return default
        try:
            return float(val)
        except (ValueError, TypeError):
            return default
    
    hero_ratio = safe_float(layout_contract.get("hero_ratio"), 0.5)
    density = safe_float(layout_contract.get("density"), 0.4)
    
    # 安全处理可能为 None 的字段
    image_query = slide_blueprint.get("image_query") or ""
    data_viz_spec = slide_blueprint.get("data_viz_spec") or {}
    bullets = slide_blueprint.get("bullets") or []
    data_points = slide_blueprint.get("data_points") or []
    allowed_families = slide_blueprint.get("allowed_component_families") or []
    
    replacements = {
        "{index}": str(slide_index),
        "{type}": slide_type,
        "{title}": slide_blueprint.get("title") or "",
        "{subtitle}": slide_blueprint.get("subtitle") or "",
        "{bullets}": "\n".join([f"- {b}" for b in bullets]),
        "{data_points}": json.dumps(data_points, ensure_ascii=False),
        "{image_query}": image_query,
        "{data_viz_spec}": json.dumps(data_viz_spec, ensure_ascii=False),
        "{visual_intent}": slide_blueprint.get("visual_intent") or "editorial",
        "{hero_ratio}": str(hero_ratio),
        "{density}": str(density),
        "{structure}": layout_contract.get("structure") or "single_hero",
        "{anchor_type}": slide_blueprint.get("anchor_type") or "chart",
        "{decor_budget_max}": str(global_budgets.get("decor_budget_max", 2)),
        "{motion_budget_max}": str(global_budgets.get("motion_budget_max", 6)),
        "{color_budget_total}": str(global_budgets.get("color_budget_total", 3)),
        "{allowed_component_families}": "\n".join([f"- {f}" for f in allowed_families]),
        "{base_theme}": global_style.get("base_theme") or "dark_premium",
        "{hero_ratio_percent}": str(int(hero_ratio * 100)),
    }
    
    prompt = worker_template
    for key, value in replacements.items():
        prompt = prompt.replace(key, value)

    # 组合完整 prompt (包含 Typography Contract)
    typography_section = ""
    if typography_contract:
        typography_section = f"""
---

# 🔤 Typography Contract (字体合同)

{typography_contract}
"""

    full_prompt = f"""{prompt}

---

# 🧰 裁剪后的组件上下文

{tailored_context}
{typography_section}
---

# 📄 完整蓝图数据

```json
{json.dumps(slide_blueprint, ensure_ascii=False, indent=2)}
```

---

## 🎯 最终输出

使用 Write 工具将完整 TSX 代码写入: src/routes/slide_{slide_index}.tsx

代码第一行必须是 import 语句。
"""

    return full_prompt


def build_architect_prompt_a(topic: str) -> str:
    """
    构建 Style A 的 Architect 提示词
    
    包含新的 blueprint schema 要求:
    - global_style
    - global_budgets  
    - 每页 visual_intent, layout_contract, anchor_type
    """
    architect_template_path = PROJECT_ROOT / "prompts" / "architect_a.md"
    architect_template = load_file(architect_template_path)
    
    if not architect_template:
        # 回退到内联模板
        architect_template = """# Architect Agent — Style A (Premium Business)

你是 PPT 蓝图的艺术总监。请为主题生成完整的 10 页蓝图 JSON。

## 输出格式

必须输出完整 JSON，包含 global_style, global_budgets 和 10 页 slides。
"""
    
    prompt = f"""{architect_template}

---

# 当前任务

主题: {topic}

请使用 Write 工具将完整 JSON 蓝图保存到 blueprint_output.json
"""
    
    return prompt


# 测试函数
if __name__ == "__main__":
    # 测试用例
    test_blueprint = {
        "index": 4,
        "type": "insight",
        "title": "Market Growth",
        "visual_intent": "data_heavy",
        "layout_contract": {
            "hero_ratio": 0.55,
            "density": 0.35,
            "structure": "two_column"
        },
        "anchor_type": "chart",
        "allowed_component_families": ["Charts", "Typography"],
        "data_points": [{"label": "2024", "value": 28}]
    }
    
    test_style = {
        "base_theme": "dark_premium",
        "accent_color": "#3b82f6",
        "typography_mode": "editorial"
    }
    
    test_budgets = {
        "color_budget_total": 3,
        "decor_budget_max": 2,
        "motion_budget_max": 6,
        "loop_animation_allowed": False
    }
    
    context = assemble_worker_context(test_blueprint, test_style, test_budgets)
    print("=== Assembled Context ===")
    print(context[:2000])
