"""
Font Library - Complete Google Fonts Collection
HYPER-PPT 2.0

Contains 55 curated fonts from Google Fonts for Architect to choose from.
Supports English and Chinese fonts only.

Usage:
    from font_library import FONT_LIBRARY, generate_google_fonts_url, validate_font_selection
"""

from typing import Dict, List, Any, Optional


# =============================================================================
# FONT LIBRARY - 55 Fonts Total
# =============================================================================

FONT_LIBRARY: Dict[str, Dict[str, Dict[str, Any]]] = {
    # =========================================================================
    # Display 字体（Hero、大标题、大数字）- 15个
    # =========================================================================
    "display": {
        "Space Grotesk": {
            "weights": [400, 500, 600, 700],
            "style": "geometric",
            "description": "现代几何无衬线，适合科技主题"
        },
        "Playfair Display": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "elegant_serif",
            "description": "优雅衬线，适合高端奢华主题"
        },
        "Poppins": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "modern",
            "description": "现代几何，适合创业/科技主题"
        },
        "Outfit": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "rounded",
            "description": "圆润现代，适合友好活泼主题"
        },
        "DM Serif Display": {
            "weights": [400],
            "style": "display_serif",
            "description": "展示衬线，适合杂志/编辑风格"
        },
        "Oswald": {
            "weights": [400, 500, 600, 700],
            "style": "condensed",
            "description": "紧凑大胆，适合海报/标题"
        },
        "Bebas Neue": {
            "weights": [400],
            "style": "display",
            "description": "全大写展示字体，适合醒目标题"
        },
        "Anton": {
            "weights": [400],
            "style": "impact",
            "description": "冲击力强，适合广告/促销"
        },
        "Abril Fatface": {
            "weights": [400],
            "style": "display_serif",
            "description": "粗衬线展示，适合时尚/杂志"
        },
        "Righteous": {
            "weights": [400],
            "style": "display",
            "description": "复古现代，适合娱乐/游戏"
        },
        "Lobster": {
            "weights": [400],
            "style": "script",
            "description": "手写风格，适合休闲/餐饮"
        },
        "Pacifico": {
            "weights": [400],
            "style": "script",
            "description": "冲浪风格手写，适合休闲主题"
        },
        "Permanent Marker": {
            "weights": [400],
            "style": "handwritten",
            "description": "马克笔手写，适合创意/涂鸦风格"
        },
        "Titan One": {
            "weights": [400],
            "style": "display",
            "description": "圆润粗体，适合儿童/游戏"
        },
        "Bungee": {
            "weights": [400],
            "style": "display",
            "description": "都市涂鸦风格，适合街头/潮流"
        },
    },

    # =========================================================================
    # Title 字体（页面标题、章节标题）- 12个
    # =========================================================================
    "title": {
        "Montserrat": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "geometric",
            "description": "经典几何无衬线，适合各种场景"
        },
        "Raleway": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "elegant",
            "description": "优雅细腻，适合时尚/设计"
        },
        "Cormorant Garamond": {
            "weights": [400, 500, 600, 700],
            "style": "elegant_serif",
            "description": "优雅衬线，适合奢侈品/出版"
        },
        "Lora": {
            "weights": [400, 500, 600, 700],
            "style": "serif",
            "description": "现代衬线，适合阅读/出版"
        },
        "Merriweather": {
            "weights": [400, 700, 900],
            "style": "serif",
            "description": "易读衬线，适合正式/学术"
        },
        "Roboto Slab": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "slab",
            "description": "粗衬线，适合科技/工程"
        },
        "Work Sans": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "geometric",
            "description": "工作友好型，适合商务/企业"
        },
        "Josefin Sans": {
            "weights": [400, 500, 600, 700],
            "style": "elegant",
            "description": "复古优雅，适合时尚/艺术"
        },
        "Quicksand": {
            "weights": [400, 500, 600, 700],
            "style": "rounded",
            "description": "圆润友好，适合教育/儿童"
        },
        "Barlow": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "grotesk",
            "description": "现代格罗特斯克，适合科技"
        },
        "Archivo": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "grotesque",
            "description": "中性专业，适合企业/金融"
        },
        "Syne": {
            "weights": [400, 500, 600, 700, 800],
            "style": "display",
            "description": "前卫现代，适合创意/设计"
        },
    },

    # =========================================================================
    # Body 字体（正文、副标题、内容）- 15个
    # =========================================================================
    "body": {
        "Inter": {
            "weights": [300, 400, 500, 600, 700, 800, 900],
            "style": "humanist",
            "description": "UI首选字体，极高易读性"
        },
        "Source Sans 3": {
            "weights": [300, 400, 500, 600, 700],
            "style": "humanist",
            "description": "Adobe开源字体，专业清晰"
        },
        "Nunito": {
            "weights": [300, 400, 500, 600, 700, 800],
            "style": "rounded",
            "description": "圆润友好，适合界面/应用"
        },
        "DM Sans": {
            "weights": [400, 500, 700],
            "style": "geometric",
            "description": "几何低对比，适合科技/金融"
        },
        "Open Sans": {
            "weights": [300, 400, 500, 600, 700, 800],
            "style": "humanist",
            "description": "Google经典，通用性强"
        },
        "Roboto": {
            "weights": [300, 400, 500, 700, 900],
            "style": "neo_grotesk",
            "description": "Android默认字体，机械美感"
        },
        "Lato": {
            "weights": [300, 400, 700, 900],
            "style": "humanist",
            "description": "温暖专业，适合企业/商务"
        },
        "Noto Sans": {
            "weights": [300, 400, 500, 600, 700, 800, 900],
            "style": "humanist",
            "description": "Google国际化字体，覆盖全球"
        },
        "PT Sans": {
            "weights": [400, 700],
            "style": "humanist",
            "description": "俄罗斯设计，人文主义风格"
        },
        "Karla": {
            "weights": [400, 500, 600, 700, 800],
            "style": "grotesque",
            "description": "怪诞风格，适合现代设计"
        },
        "Mulish": {
            "weights": [300, 400, 500, 600, 700, 800, 900],
            "style": "geometric",
            "description": "极简几何，适合极简主义"
        },
        "Cabin": {
            "weights": [400, 500, 600, 700],
            "style": "humanist",
            "description": "人文主义，适合自然/户外"
        },
        "Rubik": {
            "weights": [400, 500, 600, 700, 800, 900],
            "style": "geometric",
            "description": "圆角几何，适合游戏/娱乐"
        },
        "Lexend": {
            "weights": [300, 400, 500, 600, 700, 800],
            "style": "humanist",
            "description": "阅读优化，适合长文本"
        },
        "Plus Jakarta Sans": {
            "weights": [400, 500, 600, 700, 800],
            "style": "geometric",
            "description": "现代几何，适合UI/产品"
        },
    },

    # =========================================================================
    # Chinese 字体（中文内容）- 8个
    # =========================================================================
    "chinese": {
        "Noto Sans SC": {
            "weights": [300, 400, 500, 700, 900],
            "style": "sans",
            "description": "Google思源黑体，最通用的中文无衬线"
        },
        "Noto Serif SC": {
            "weights": [400, 500, 600, 700, 900],
            "style": "serif",
            "description": "Google思源宋体，适合正式/出版"
        },
        "Ma Shan Zheng": {
            "weights": [400],
            "style": "calligraphy",
            "description": "马善政楷书，适合传统/文化"
        },
        "ZCOOL XiaoWei": {
            "weights": [400],
            "style": "display",
            "description": "站酷小薇体，可爱活泼"
        },
        "ZCOOL QingKe HuangYou": {
            "weights": [400],
            "style": "display",
            "description": "站酷庆科黄油体，圆润可爱"
        },
        "ZCOOL KuaiLe": {
            "weights": [400],
            "style": "rounded",
            "description": "站酷快乐体，童趣活泼"
        },
        "Liu Jian Mao Cao": {
            "weights": [400],
            "style": "cursive",
            "description": "刘建毛草，草书风格"
        },
        "Long Cang": {
            "weights": [400],
            "style": "handwritten",
            "description": "龙藏体，手写文艺风"
        },
    },

    # =========================================================================
    # Mono 字体（代码、技术数据）- 5个
    # =========================================================================
    "mono": {
        "JetBrains Mono": {
            "weights": [400, 500, 600, 700],
            "style": "coding",
            "description": "JetBrains出品，编程首选"
        },
        "Fira Code": {
            "weights": [400, 500, 600, 700],
            "style": "coding",
            "description": "连字支持，编程友好"
        },
        "Source Code Pro": {
            "weights": [400, 500, 600, 700],
            "style": "coding",
            "description": "Adobe出品，清晰易读"
        },
        "IBM Plex Mono": {
            "weights": [400, 500, 600, 700],
            "style": "coding",
            "description": "IBM设计系统，专业可靠"
        },
        "Inconsolata": {
            "weights": [400, 500, 600, 700],
            "style": "coding",
            "description": "经典等宽，轻量紧凑"
        },
    },
}


# =============================================================================
# FALLBACK FONTS
# =============================================================================

FALLBACKS: Dict[str, str] = {
    "display": "sans-serif",
    "title": "sans-serif",
    "body": "sans-serif",
    "chinese": "system-ui, sans-serif",
    "mono": "monospace",
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_all_font_names() -> Dict[str, List[str]]:
    """
    返回所有可用字体名称，按角色分组

    Returns:
        Dict with role -> list of font names
    """
    return {
        role: list(fonts.keys())
        for role, fonts in FONT_LIBRARY.items()
    }


def get_font_info(role: str, font_name: str) -> Optional[Dict[str, Any]]:
    """
    获取特定字体的详细信息

    Args:
        role: 字体角色 (display/title/body/chinese/mono)
        font_name: 字体名称

    Returns:
        字体信息字典，不存在则返回 None
    """
    if role not in FONT_LIBRARY:
        return None
    return FONT_LIBRARY[role].get(font_name)


def validate_font_selection(selection: Dict[str, str]) -> bool:
    """
    验证 Architect 的字体选择是否有效

    Args:
        selection: 字体选择字典 {role: font_name}

    Returns:
        True if all selections are valid
    """
    required_roles = ["display_font", "title_font", "body_font", "chinese_font"]

    for role_key in required_roles:
        font_name = selection.get(role_key)
        if not font_name:
            continue  # 允许空值，使用默认

        # 获取实际角色名
        role = role_key.replace("_font", "")

        if role not in FONT_LIBRARY:
            return False

        if font_name not in FONT_LIBRARY[role]:
            # 检查是否在其他角色中存在（允许跨角色使用）
            found = False
            for r, fonts in FONT_LIBRARY.items():
                if font_name in fonts:
                    found = True
                    break
            if not found:
                return False

    return True


def generate_google_fonts_url(fonts: Dict[str, str]) -> str:
    """
    根据选择的字体生成 Google Fonts URL

    Args:
        fonts: 字体选择字典 {role: font_name}

    Returns:
        完整的 Google Fonts URL
    """
    font_specs = []
    added_fonts = set()

    for role, font_name in fonts.items():
        if font_name in added_fonts:
            continue
        added_fonts.add(font_name)

        # 查找字体信息
        font_info = None
        for r, font_dict in FONT_LIBRARY.items():
            if font_name in font_dict:
                font_info = font_dict[font_name]
                break

        if not font_info:
            continue

        # 构建字体规格
        weights = font_info.get("weights", [400])
        font_family = font_name.replace(" ", "+")

        if len(weights) == 1:
            font_specs.append(f"family={font_family}:wght@{weights[0]}")
        else:
            weights_str = ";".join(str(w) for w in sorted(weights))
            font_specs.append(f"family={font_family}:wght@{weights_str}")

    if not font_specs:
        return ""

    return f"https://fonts.googleapis.com/css2?{'&'.join(font_specs)}&display=swap"


def get_fallback(role: str) -> str:
    """
    获取字体角色的 fallback 值

    Args:
        role: 字体角色

    Returns:
        fallback 字体栈
    """
    return FALLBACKS.get(role, "sans-serif")


def get_font_list_for_prompt() -> str:
    """
    生成供 Architect 提示词使用的字体列表

    Returns:
        格式化的字体列表字符串
    """
    lines = []

    lines.append("### Display 字体（Hero、大数字）")
    lines.append(", ".join(FONT_LIBRARY["display"].keys()))
    lines.append("")

    lines.append("### Title 字体（页面标题）")
    lines.append(", ".join(FONT_LIBRARY["title"].keys()))
    lines.append("")

    lines.append("### Body 字体（正文）")
    lines.append(", ".join(FONT_LIBRARY["body"].keys()))
    lines.append("")

    lines.append("### Chinese 字体（中文）")
    lines.append(", ".join(FONT_LIBRARY["chinese"].keys()))
    lines.append("")

    lines.append("### Mono 字体（代码）")
    lines.append(", ".join(FONT_LIBRARY["mono"].keys()))

    return "\n".join(lines)


# =============================================================================
# STATISTICS
# =============================================================================

def get_library_stats() -> Dict[str, int]:
    """返回字体库统计信息"""
    return {
        "total": sum(len(fonts) for fonts in FONT_LIBRARY.values()),
        "display": len(FONT_LIBRARY["display"]),
        "title": len(FONT_LIBRARY["title"]),
        "body": len(FONT_LIBRARY["body"]),
        "chinese": len(FONT_LIBRARY["chinese"]),
        "mono": len(FONT_LIBRARY["mono"]),
    }


if __name__ == "__main__":
    # 打印统计信息
    stats = get_library_stats()
    print(f"Font Library Statistics:")
    print(f"  Total: {stats['total']} fonts")
    print(f"  Display: {stats['display']}")
    print(f"  Title: {stats['title']}")
    print(f"  Body: {stats['body']}")
    print(f"  Chinese: {stats['chinese']}")
    print(f"  Mono: {stats['mono']}")
    print()
    print("Font List for Architect Prompt:")
    print(get_font_list_for_prompt())
