"""
Design Templates - Pre-computed Design Tokens
==============================================

预计算设计模板，所有设计决策由 Python 预计算，Architect 仅需确认或覆盖。
这是字体 Design Token 系统的核心文件。

主要功能：
1. FONT_STACKS - 预定义字体组合（tech, luxury, editorial, minimal, creative）
2. GOOGLE_FONTS_URLS - 字体名称到 Google Fonts URL 的映射
3. TOPIC_KEYWORDS - 主题关键词到字体栈的映射
4. THEME_TEMPLATES - 预定义颜色主题模板

使用方式：
    from design_templates import get_typography_config, select_font_stack

    # 根据主题自动选择字体栈
    typography_config = get_typography_config("AI驱动的智能办公")

    # 或手动指定字体栈
    typography_config = get_typography_config("任意主题", override_stack="luxury")
"""

import copy
import re
from typing import Dict, Any, Optional, List


# ============================================================
# 1. FONT STACKS - 预定义字体组合
# ============================================================

# 默认的字体尺寸规范（所有字体栈共享）
DEFAULT_SCALE: Dict[str, Dict[str, str]] = {
    "hero": {
        "size": "text-6xl lg:text-7xl",
        "weight": "font-bold",
        "tracking": "tracking-tight",
        "leading": "leading-tight"
    },
    "title": {
        "size": "text-4xl lg:text-5xl",
        "weight": "font-bold",
        "tracking": "tracking-tight",
        "leading": "leading-snug"
    },
    "subtitle": {
        "size": "text-xl lg:text-2xl",
        "weight": "font-normal",
        "tracking": "tracking-normal",
        "leading": "leading-normal"
    },
    "body": {
        "size": "text-lg",
        "weight": "font-normal",
        "tracking": "tracking-normal",
        "leading": "leading-relaxed"
    },
    "caption": {
        "size": "text-sm",
        "weight": "font-medium",
        "tracking": "tracking-widest",
        "leading": "leading-normal"
    },
    "stat": {
        "size": "text-7xl lg:text-8xl",
        "weight": "font-black",
        "tracking": "tracking-tighter",
        "leading": "leading-none"
    }
}

FONT_STACKS: Dict[str, Dict[str, Any]] = {
    "tech": {
        "name": "科技感",
        "description": "现代、几何、适合科技/AI/软件类主题",
        "fonts": {
            "display": {"family": "Space Grotesk", "fallback": "sans-serif"},
            "title": {"family": "Montserrat", "fallback": "sans-serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui, sans-serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": DEFAULT_SCALE
    },
    "luxury": {
        "name": "奢华高端",
        "description": "优雅、衬线、适合金融/奢侈品/高端服务类主题",
        "fonts": {
            "display": {"family": "Playfair Display", "fallback": "serif"},
            "title": {"family": "Cormorant Garamond", "fallback": "serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Serif SC", "fallback": "serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": DEFAULT_SCALE
    },
    "editorial": {
        "name": "编辑排版",
        "description": "经典、专业、适合内容/媒体/出版类主题（默认）",
        "fonts": {
            "display": {"family": "Playfair Display", "fallback": "serif"},
            "title": {"family": "Montserrat", "fallback": "sans-serif"},
            "body": {"family": "Source Sans 3", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui, sans-serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": DEFAULT_SCALE
    },
    "minimal": {
        "name": "极简现代",
        "description": "简洁、统一、适合简约/现代/清新类主题",
        "fonts": {
            "display": {"family": "Inter", "fallback": "sans-serif"},
            "title": {"family": "Inter", "fallback": "sans-serif"},
            "body": {"family": "Inter", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui, sans-serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": DEFAULT_SCALE
    },
    "creative": {
        "name": "创意活力",
        "description": "活泼、圆润、适合创意/设计/营销类主题",
        "fonts": {
            "display": {"family": "Outfit", "fallback": "sans-serif"},
            "title": {"family": "Outfit", "fallback": "sans-serif"},
            "body": {"family": "Nunito", "fallback": "sans-serif"},
            "chinese": {"family": "Noto Sans SC", "fallback": "system-ui, sans-serif"},
            "mono": {"family": "JetBrains Mono", "fallback": "monospace"}
        },
        "scale": DEFAULT_SCALE
    }
}


# ============================================================
# 2. GOOGLE FONTS URL 映射 - 完全预计算
# ============================================================

GOOGLE_FONTS_URLS: Dict[str, str] = {
    # Sans-serif 字体
    "Inter": "family=Inter:wght@300;400;500;600;700;800;900",
    "Montserrat": "family=Montserrat:wght@400;500;600;700;800;900",
    "Space Grotesk": "family=Space+Grotesk:wght@400;500;600;700",
    "Source Sans 3": "family=Source+Sans+3:wght@300;400;500;600;700",
    "Outfit": "family=Outfit:wght@300;400;500;600;700;800;900",
    "Nunito": "family=Nunito:wght@300;400;500;600;700;800;900",
    "Poppins": "family=Poppins:wght@300;400;500;600;700;800;900",

    # Serif 字体
    "Playfair Display": "family=Playfair+Display:wght@400;500;600;700;800;900",
    "Cormorant Garamond": "family=Cormorant+Garamond:wght@400;500;600;700",
    "DM Serif Display": "family=DM+Serif+Display:wght@400",

    # 中文字体
    "Noto Sans SC": "family=Noto+Sans+SC:wght@300;400;500;700;900",
    "Noto Serif SC": "family=Noto+Serif+SC:wght@400;500;600;700;900",

    # 等宽字体
    "JetBrains Mono": "family=JetBrains+Mono:wght@400;500;600;700",
    "Fira Code": "family=Fira+Code:wght@400;500;600;700"
}


def generate_google_fonts_url(font_stack: Dict[str, Any]) -> str:
    """
    从字体栈生成完整的 Google Fonts URL（纯 Python，无 AI）

    Args:
        font_stack: 字体栈配置

    Returns:
        完整的 Google Fonts CSS URL
    """
    fonts = font_stack.get("fonts", {})
    unique_families = set()

    for font_def in fonts.values():
        family = font_def.get("family", "")
        if family in GOOGLE_FONTS_URLS:
            unique_families.add(GOOGLE_FONTS_URLS[family])

    if not unique_families:
        # 返回默认字体 URL
        return "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap"

    params = "&".join(sorted(unique_families))
    return f"https://fonts.googleapis.com/css2?{params}&display=swap"


# ============================================================
# 3. 主题关键词匹配 - 完全由 Python 处理
# ============================================================

TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "tech": [
        "科技", "tech", "ai", "人工智能", "软件", "software", "digital", "数字",
        "智能", "云", "cloud", "数据", "data", "互联网", "internet", "app",
        "saas", "算法", "algorithm", "机器学习", "machine learning", "区块链",
        "blockchain", "物联网", "iot", "5g", "芯片", "chip", "代码", "code",
        "编程", "programming", "开发", "development", "api", "平台", "platform"
    ],
    "luxury": [
        "奢侈", "luxury", "premium", "高端", "金融", "finance", "投资", "investment",
        "银行", "bank", "珠宝", "jewelry", "钻石", "diamond", "黄金", "gold",
        "理财", "wealth", "私人", "private", "尊贵", "vip", "会所", "club",
        "酒店", "hotel", "度假", "resort", "游艇", "yacht", "豪华", "deluxe",
        "精品", "boutique", "定制", "bespoke", "限量", "limited"
    ],
    "editorial": [
        "内容", "content", "媒体", "media", "出版", "publish", "文章", "article",
        "新闻", "news", "杂志", "magazine", "报道", "report", "编辑", "editorial",
        "故事", "story", "写作", "writing", "博客", "blog", "资讯", "information",
        "文化", "culture", "阅读", "reading", "书籍", "book", "文学", "literature"
    ],
    "minimal": [
        "简约", "minimal", "简洁", "clean", "现代", "modern", "极简", "minimalist",
        "纯净", "pure", "素雅", "elegant", "留白", "whitespace", "北欧", "nordic",
        "日式", "japanese", "禅", "zen", "自然", "natural", "有机", "organic",
        "环保", "eco", "可持续", "sustainable", "清新", "fresh"
    ],
    "creative": [
        "创意", "creative", "设计", "design", "艺术", "art", "品牌", "brand",
        "营销", "marketing", "广告", "advertising", "视觉", "visual", "图形", "graphic",
        "色彩", "color", "插画", "illustration", "动画", "animation", "摄影", "photography",
        "时尚", "fashion", "潮流", "trend", "个性", "unique", "创新", "innovation",
        "灵感", "inspiration", "工作室", "studio", "作品集", "portfolio"
    ]
}


def select_font_stack(topic: str) -> str:
    """
    根据主题关键词选择字体栈（纯 Python，无 AI）

    Args:
        topic: 用户输入的主题

    Returns:
        字体栈名称 ("tech", "luxury", "editorial", "minimal", "creative")
    """
    topic_lower = topic.lower()

    # 计算每个栈的匹配分数
    scores: Dict[str, int] = {}
    for stack_name, keywords in TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in topic_lower)
        if score > 0:
            scores[stack_name] = score

    if scores:
        # 返回得分最高的栈
        return max(scores, key=scores.get)

    # 默认使用 editorial 风格
    return "editorial"


def get_typography_config(
    topic: str,
    override_stack: Optional[str] = None,
    title_font_override: Optional[str] = None,
    display_font_override: Optional[str] = None
) -> Dict[str, Any]:
    """
    获取完整的 typography_config（纯 Python，无 AI）

    Args:
        topic: 用户输入的主题
        override_stack: Architect 可选覆盖的字体栈名称
        title_font_override: 单独覆盖标题字体
        display_font_override: 单独覆盖展示字体

    Returns:
        完整的 typography_config 字典，包含:
        - name: 字体栈名称
        - selected_stack: 选中的字体栈 ID
        - fonts: 字体定义
        - scale: 尺寸规范
        - google_fonts_url: Google Fonts URL
        - css_variables: CSS 变量定义
    """
    stack_name = override_stack or select_font_stack(topic)

    if stack_name not in FONT_STACKS:
        stack_name = "editorial"

    font_stack = copy.deepcopy(FONT_STACKS[stack_name])

    # 应用单个字体覆盖
    if title_font_override and title_font_override in GOOGLE_FONTS_URLS:
        font_stack["fonts"]["title"]["family"] = title_font_override

    if display_font_override and display_font_override in GOOGLE_FONTS_URLS:
        font_stack["fonts"]["display"]["family"] = display_font_override

    # 生成 Google Fonts URL
    font_stack["google_fonts_url"] = generate_google_fonts_url(font_stack)
    font_stack["selected_stack"] = stack_name

    # 生成 CSS 变量定义
    font_stack["css_variables"] = generate_css_variables(font_stack)

    return font_stack


def generate_css_variables(font_stack: Dict[str, Any]) -> Dict[str, str]:
    """
    生成 CSS 变量定义

    Args:
        font_stack: 字体栈配置

    Returns:
        CSS 变量名到值的映射
    """
    fonts = font_stack.get("fonts", {})

    def build_font_stack_value(font_def: Dict[str, str]) -> str:
        family = font_def.get("family", "Inter")
        fallback = font_def.get("fallback", "sans-serif")
        return f"'{family}', {fallback}"

    return {
        "--font-display": build_font_stack_value(fonts.get("display", {})),
        "--font-title": build_font_stack_value(fonts.get("title", {})),
        "--font-body": build_font_stack_value(fonts.get("body", {})),
        "--font-sans": f"'{fonts.get('chinese', {}).get('family', 'Noto Sans SC')}', {build_font_stack_value(fonts.get('body', {}))}",
        "--font-mono": build_font_stack_value(fonts.get("mono", {}))
    }


# ============================================================
# 3.5 Architect 自由选择字体支持
# ============================================================

def get_typography_config_from_selection(selection: Dict[str, str]) -> Dict[str, Any]:
    """
    从 Architect 的自由字体选择生成完整 typography_config

    这是新的字体选择模式，允许 Architect 从 font_library.py 的 55 个字体中
    为每个角色（display/title/body/chinese/mono）自由选择字体。

    Args:
        selection: Architect 的字体选择，格式为:
            {
                "display_font": "Playfair Display",
                "title_font": "Montserrat",
                "body_font": "Inter",
                "chinese_font": "Noto Sans SC",
                "mono_font": "JetBrains Mono",
                "rationale": "选择理由"
            }

    Returns:
        完整的 typography_config 字典
    """
    try:
        from font_library import (
            FONT_LIBRARY,
            generate_google_fonts_url as lib_generate_url,
            validate_font_selection,
            get_fallback
        )
    except ImportError:
        # font_library 不存在时回退到默认
        return get_typography_config("", override_stack="tech")

    # 验证选择
    if not validate_font_selection(selection):
        # 回退到默认 tech 栈
        return get_typography_config("", override_stack="tech")

    # 提取字体名称（使用默认值作为 fallback）
    fonts = {
        "display": selection.get("display_font", "Space Grotesk"),
        "title": selection.get("title_font", "Montserrat"),
        "body": selection.get("body_font", "Inter"),
        "chinese": selection.get("chinese_font", "Noto Sans SC"),
        "mono": selection.get("mono_font", "JetBrains Mono"),
    }

    # 构建字体定义
    font_definitions = {}
    for role, font_name in fonts.items():
        fallback = get_fallback(role)
        font_definitions[role] = {
            "family": font_name,
            "fallback": fallback
        }

    # 生成 Google Fonts URL
    google_fonts_url = lib_generate_url(fonts)

    # 构建完整配置
    config = {
        "name": "自定义字体组合",
        "description": selection.get("rationale", "Architect 自由选择的字体组合"),
        "selected_stack": "custom",
        "fonts": font_definitions,
        "scale": DEFAULT_SCALE,
        "google_fonts_url": google_fonts_url,
    }

    # 生成 CSS 变量
    config["css_variables"] = generate_css_variables(config)

    return config


# ============================================================
# 4. 主题模板 - 颜色预定义
# ============================================================

THEME_TEMPLATES: Dict[str, Dict[str, Any]] = {
    "dark_tech": {
        "name": "科技深色",
        "mode": "dark",
        "colors": {
            "bg": {
                "base": "#09090B",
                "raised": "#18181B",
                "elevated": "#27272A",
                "surface": "#3F3F46"
            },
            "text": {
                "primary": "#FAFAFA",
                "secondary": "#A1A1AA",
                "muted": "#71717A",
                "disabled": "#52525B"
            },
            "accent": {
                "blue": "#60A5FA",
                "emerald": "#34D399",
                "amber": "#D4A574",
                "coral": "#FB923C",
                "violet": "#A78BFA",
                "cyan": "#22D3EE",
                "rose": "#FB7185",
                "primary": "#3b82f6"
            },
            "semantic": {
                "success": "#4ADE80",
                "warning": "#FBBF24",
                "error": "#F87171",
                "info": "#60A5FA"
            },
            "chart": {
                "axis": "#71717A",
                "grid": "#3F3F46",
                "tooltip": "#27272A",
                "colors": ["#3b82f6", "#34d399", "#fbbf24", "#a78bfa", "#22d3ee", "#fb7185"]
            },
            "glass": {
                "bg": "rgba(255, 255, 255, 0.05)",
                "border": "rgba(255, 255, 255, 0.1)",
                "shadow": "rgba(0, 0, 0, 0.3)"
            }
        }
    },
    "dark_luxury": {
        "name": "奢华深色",
        "mode": "dark",
        "colors": {
            "bg": {
                "base": "#0A0A0A",
                "raised": "#1A1A1A",
                "elevated": "#262626",
                "surface": "#404040"
            },
            "text": {
                "primary": "#F5F5F5",
                "secondary": "#A3A3A3",
                "muted": "#737373",
                "disabled": "#525252"
            },
            "accent": {
                "blue": "#60A5FA",
                "emerald": "#34D399",
                "amber": "#D4A574",
                "coral": "#FB923C",
                "violet": "#A78BFA",
                "cyan": "#22D3EE",
                "rose": "#FB7185",
                "primary": "#D4A574"  # 金色作为主强调色
            },
            "semantic": {
                "success": "#4ADE80",
                "warning": "#FBBF24",
                "error": "#F87171",
                "info": "#60A5FA"
            },
            "chart": {
                "axis": "#737373",
                "grid": "#404040",
                "tooltip": "#262626",
                "colors": ["#D4A574", "#34d399", "#60a5fa", "#a78bfa", "#22d3ee", "#fb7185"]
            },
            "glass": {
                "bg": "rgba(255, 255, 255, 0.05)",
                "border": "rgba(212, 165, 116, 0.2)",
                "shadow": "rgba(0, 0, 0, 0.4)"
            }
        }
    },
    "light_professional": {
        "name": "专业浅色",
        "mode": "light",
        "colors": {
            "bg": {
                "base": "#FAFAFA",
                "raised": "#FFFFFF",
                "elevated": "#F5F5F5",
                "surface": "#E5E5E5"
            },
            "text": {
                "primary": "#09090B",
                "secondary": "#52525B",
                "muted": "#71717A",
                "disabled": "#A1A1AA"
            },
            "accent": {
                "blue": "#3b82f6",
                "emerald": "#10b981",
                "amber": "#f59e0b",
                "coral": "#f97316",
                "violet": "#8b5cf6",
                "cyan": "#06b6d4",
                "rose": "#f43f5e",
                "primary": "#3b82f6"
            },
            "semantic": {
                "success": "#22c55e",
                "warning": "#f59e0b",
                "error": "#ef4444",
                "info": "#3b82f6"
            },
            "chart": {
                "axis": "#71717A",
                "grid": "#E5E5E5",
                "tooltip": "#FFFFFF",
                "colors": ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#06b6d4", "#f43f5e"]
            },
            "glass": {
                "bg": "rgba(0, 0, 0, 0.03)",
                "border": "rgba(0, 0, 0, 0.08)",
                "shadow": "rgba(0, 0, 0, 0.1)"
            }
        }
    }
}


def select_theme_template(
    topic: str,
    is_dark: bool = True,
    accent_color: Optional[str] = None
) -> Dict[str, Any]:
    """
    根据主题选择颜色模板（纯 Python，无 AI）

    Args:
        topic: 用户输入的主题
        is_dark: 是否使用深色主题
        accent_color: 可选的自定义强调色

    Returns:
        完整的主题配置
    """
    font_stack_name = select_font_stack(topic)

    # 根据字体栈选择对应的颜色主题
    if font_stack_name == "luxury":
        template_name = "dark_luxury" if is_dark else "light_professional"
    elif is_dark:
        template_name = "dark_tech"
    else:
        template_name = "light_professional"

    template = copy.deepcopy(THEME_TEMPLATES.get(template_name, THEME_TEMPLATES["dark_tech"]))

    # 应用自定义强调色
    if accent_color:
        template["colors"]["accent"]["primary"] = accent_color

    return template


# ============================================================
# 5. 工具函数
# ============================================================

def get_available_font_stacks() -> Dict[str, str]:
    """
    获取所有可用的字体栈及其描述

    Returns:
        字体栈名称到描述的映射
    """
    return {
        name: stack["description"]
        for name, stack in FONT_STACKS.items()
    }


def get_available_fonts() -> List[str]:
    """
    获取所有可用的字体名称

    Returns:
        字体名称列表
    """
    return list(GOOGLE_FONTS_URLS.keys())


def validate_font_name(font_name: str) -> bool:
    """
    验证字体名称是否有效

    Args:
        font_name: 要验证的字体名称

    Returns:
        是否有效
    """
    return font_name in GOOGLE_FONTS_URLS


# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    # 测试主题关键词匹配
    test_topics = [
        "AI驱动的智能办公平台",
        "高端珠宝品牌发布会",
        "极简主义生活方式",
        "创意设计工作室介绍",
        "新闻媒体行业报告"
    ]

    print("=" * 60)
    print("字体栈选择测试")
    print("=" * 60)

    for topic in test_topics:
        stack = select_font_stack(topic)
        config = get_typography_config(topic)
        print(f"\n主题: {topic}")
        print(f"  选择的字体栈: {stack} ({FONT_STACKS[stack]['name']})")
        print(f"  Display 字体: {config['fonts']['display']['family']}")
        print(f"  Title 字体: {config['fonts']['title']['family']}")
        print(f"  Google Fonts URL: {config['google_fonts_url'][:80]}...")

    print("\n" + "=" * 60)
    print("可用字体栈")
    print("=" * 60)
    for name, desc in get_available_font_stacks().items():
        print(f"  {name}: {desc}")
