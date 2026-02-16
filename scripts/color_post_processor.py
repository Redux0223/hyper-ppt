"""
Color Post-Processor
====================
自动将 Worker 生成的硬编码颜色替换为 Token Classes

工作原理：
1. 定义 hex 值到 Token Class 的映射表
2. 扫描生成的 TSX 代码
3. 将 text-[#xxx], bg-[#xxx], border-[#xxx] 替换为对应的 Token Class
4. 确保 SlideWrapper 包含 slideIndex prop

使用方式：
    from color_post_processor import process_slide_colors

    processed_code = process_slide_colors(raw_code, slide_index=3)
"""

import re
import logging
from typing import Dict, Tuple, Optional

# ============================================================
# 颜色映射配置
# ============================================================

# Dark Theme 颜色映射 (hex -> Token Class)
DARK_THEME_COLORS: Dict[str, Dict[str, str]] = {
    # Background colors
    "bg": {
        "#09090B": "bg-theme-base",
        "#09090b": "bg-theme-base",
        "#18181B": "bg-theme-raised",
        "#18181b": "bg-theme-raised",
        "#27272A": "bg-theme-elevated",
        "#27272a": "bg-theme-elevated",
        "#3F3F46": "bg-theme-surface",
        "#3f3f46": "bg-theme-surface",
        # 近似值
        "#0A0A0A": "bg-theme-base",
        "#0a0a0a": "bg-theme-base",
        "#0f0f0f": "bg-theme-base",
        "#111111": "bg-theme-base",
        "#1A1A1A": "bg-theme-raised",
        "#1a1a1a": "bg-theme-raised",
        "#0f172a": "bg-theme-base",  # slate-900 近似
        "#020617": "bg-theme-base",  # slate-950 近似
    },
    # Text colors
    "text": {
        "#FAFAFA": "text-theme-primary",
        "#fafafa": "text-theme-primary",
        "#F5F5F5": "text-theme-primary",
        "#f5f5f5": "text-theme-primary",
        "#FFFFFF": "text-theme-primary",
        "#ffffff": "text-theme-primary",
        "#fff": "text-theme-primary",
        "#A1A1AA": "text-theme-secondary",
        "#a1a1aa": "text-theme-secondary",
        "#71717A": "text-theme-muted",
        "#71717a": "text-theme-muted",
        "#52525B": "text-theme-disabled",
        "#52525b": "text-theme-disabled",
        # 近似值
        "#E4E4E7": "text-theme-primary",
        "#e4e4e7": "text-theme-primary",
        "#D4D4D8": "text-theme-primary",
        "#d4d4d8": "text-theme-primary",
        "#94a3b8": "text-theme-secondary",  # slate-400
        "#64748b": "text-theme-muted",      # slate-500
        "#cbd5e1": "text-theme-secondary",  # slate-300
        "#f8fafc": "text-theme-primary",    # slate-50
        "#e2e8f0": "text-theme-primary",    # slate-200
    },
    # Accent colors
    "accent": {
        "#3b82f6": "text-accent-primary",
        "#3B82F6": "text-accent-primary",
        "#60A5FA": "text-accent-blue",
        "#60a5fa": "text-accent-blue",
        "#34D399": "text-accent-emerald",
        "#34d399": "text-accent-emerald",
        "#D4A574": "text-accent-amber",
        "#d4a574": "text-accent-amber",
        "#FB923C": "text-accent-coral",
        "#fb923c": "text-accent-coral",
        "#A78BFA": "text-accent-violet",
        "#a78bfa": "text-accent-violet",
        "#22D3EE": "text-accent-cyan",
        "#22d3ee": "text-accent-cyan",
        "#FB7185": "text-accent-rose",
        "#fb7185": "text-accent-rose",
        # 近似/别名
        "#2563eb": "text-accent-primary",  # blue-600
        "#1d4ed8": "text-accent-primary",  # blue-700
        "#10b981": "text-accent-emerald",  # emerald-500
        "#f59e0b": "text-accent-amber",    # amber-500
        "#ef4444": "text-accent-rose",     # red-500
        "#8b5cf6": "text-accent-violet",   # violet-500
        "#06b6d4": "text-accent-cyan",     # cyan-500
    },
    # Semantic colors
    "semantic": {
        "#4ADE80": "text-semantic-success",
        "#4ade80": "text-semantic-success",
        "#FBBF24": "text-semantic-warning",
        "#fbbf24": "text-semantic-warning",
        "#F87171": "text-semantic-error",
        "#f87171": "text-semantic-error",
        "#60A5FA": "text-semantic-info",
        "#60a5fa": "text-semantic-info",
    }
}

# Light Theme 颜色映射
LIGHT_THEME_COLORS: Dict[str, Dict[str, str]] = {
    "bg": {
        "#FAFAFA": "bg-theme-base",
        "#fafafa": "bg-theme-base",
        "#FFFFFF": "bg-theme-raised",
        "#ffffff": "bg-theme-raised",
        "#F4F4F5": "bg-theme-elevated",
        "#f4f4f5": "bg-theme-elevated",
        "#E4E4E7": "bg-theme-surface",
        "#e4e4e7": "bg-theme-surface",
    },
    "text": {
        "#09090B": "text-theme-primary",
        "#09090b": "text-theme-primary",
        "#18181B": "text-theme-primary",
        "#18181b": "text-theme-primary",
        "#52525B": "text-theme-secondary",
        "#52525b": "text-theme-secondary",
        "#71717A": "text-theme-muted",
        "#71717a": "text-theme-muted",
        "#A1A1AA": "text-theme-disabled",
        "#a1a1aa": "text-theme-disabled",
    },
    "accent": DARK_THEME_COLORS["accent"],  # Accent colors are the same
    "semantic": DARK_THEME_COLORS["semantic"],
}


def get_logger():
    """获取 logger"""
    logger = logging.getLogger("color_post_processor")
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S'))
        logger.addHandler(handler)
    return logger


# ============================================================
# 核心替换逻辑
# ============================================================

def build_replacement_map(theme: str = "dark") -> Dict[str, str]:
    """
    构建完整的替换映射表

    Args:
        theme: 'dark' 或 'light'

    Returns:
        Dict[pattern, replacement] - 从 Tailwind 硬编码类到 Token Class 的映射
    """
    colors = DARK_THEME_COLORS if theme == "dark" else LIGHT_THEME_COLORS
    mapping = {}

    # Background replacements: bg-[#xxx] -> bg-theme-xxx
    for hex_val, token_class in colors["bg"].items():
        # 标准格式
        mapping[f"bg-[{hex_val}]"] = token_class
        # 处理可能的空格
        mapping[f"bg-[ {hex_val} ]"] = token_class
        mapping[f"bg-[{hex_val.upper()}]"] = token_class
        mapping[f"bg-[{hex_val.lower()}]"] = token_class

    # Text replacements: text-[#xxx] -> text-theme-xxx
    for hex_val, token_class in colors["text"].items():
        mapping[f"text-[{hex_val}]"] = token_class
        mapping[f"text-[ {hex_val} ]"] = token_class
        mapping[f"text-[{hex_val.upper()}]"] = token_class
        mapping[f"text-[{hex_val.lower()}]"] = token_class

    # Accent color replacements (both for text and bg)
    for hex_val, token_class in colors["accent"].items():
        # Text accent
        mapping[f"text-[{hex_val}]"] = token_class
        mapping[f"text-[{hex_val.upper()}]"] = token_class
        mapping[f"text-[{hex_val.lower()}]"] = token_class

        # Background accent (convert text-accent-xxx to bg-accent-xxx)
        bg_token = token_class.replace("text-", "bg-")
        mapping[f"bg-[{hex_val}]"] = bg_token
        mapping[f"bg-[{hex_val.upper()}]"] = bg_token
        mapping[f"bg-[{hex_val.lower()}]"] = bg_token

        # Border accent
        border_token = token_class.replace("text-", "border-")
        mapping[f"border-[{hex_val}]"] = border_token
        mapping[f"border-[{hex_val.upper()}]"] = border_token
        mapping[f"border-[{hex_val.lower()}]"] = border_token

    # Semantic colors
    for hex_val, token_class in colors["semantic"].items():
        mapping[f"text-[{hex_val}]"] = token_class
        mapping[f"text-[{hex_val.upper()}]"] = token_class
        mapping[f"text-[{hex_val.lower()}]"] = token_class

        bg_token = token_class.replace("text-", "bg-")
        mapping[f"bg-[{hex_val}]"] = bg_token
        mapping[f"bg-[{hex_val.upper()}]"] = bg_token
        mapping[f"bg-[{hex_val.lower()}]"] = bg_token

    return mapping


def ensure_slide_index(code: str, slide_index: int) -> str:
    """
    确保 SlideWrapper 包含 slideIndex prop

    Args:
        code: TSX 代码
        slide_index: slide 编号 (1-10)

    Returns:
        修改后的代码
    """
    # Pattern 1: <SlideWrapper> 或 <SlideWrapper className="...">
    # 需要添加 slideIndex={n}

    # 检查是否已有 slideIndex
    if f"slideIndex={{{slide_index}}}" in code or f"slideIndex={{ {slide_index} }}" in code:
        return code  # 已存在

    # Pattern: <SlideWrapper 后面没有 slideIndex
    # 替换为 <SlideWrapper slideIndex={n}

    # Case 1: <SlideWrapper>
    pattern1 = r'<SlideWrapper>'
    replacement1 = f'<SlideWrapper slideIndex={{{slide_index}}}>'
    code = re.sub(pattern1, replacement1, code)

    # Case 2: <SlideWrapper className="...">
    # 需要在 className 之前插入 slideIndex
    pattern2 = r'<SlideWrapper\s+className='
    replacement2 = f'<SlideWrapper slideIndex={{{slide_index}}} className='
    code = re.sub(pattern2, replacement2, code)

    # Case 3: <SlideWrapper 其他 props>
    # 在第一个 prop 之前插入 slideIndex
    pattern3 = r'<SlideWrapper\s+(?!slideIndex)(\w+)='
    replacement3 = f'<SlideWrapper slideIndex={{{slide_index}}} \\1='
    code = re.sub(pattern3, replacement3, code)

    return code


def process_slide_colors(
    code: str,
    slide_index: int,
    theme: str = "dark",
    verbose: bool = False
) -> Tuple[str, Dict[str, int]]:
    """
    处理 slide 代码，替换硬编码颜色为 Token Classes

    Args:
        code: 原始 TSX 代码
        slide_index: slide 编号 (1-10)
        theme: 主题模式 ('dark' 或 'light')
        verbose: 是否输出详细日志

    Returns:
        (processed_code, stats) - 处理后的代码和统计信息
    """
    logger = get_logger() if verbose else None
    stats = {
        "total_replacements": 0,
        "bg_replacements": 0,
        "text_replacements": 0,
        "accent_replacements": 0,
        "border_replacements": 0,
        "slide_index_added": False,
    }

    # 1. 构建替换映射
    mapping = build_replacement_map(theme)

    # 2. 执行替换
    processed = code
    for pattern, replacement in mapping.items():
        count = processed.count(pattern)
        if count > 0:
            processed = processed.replace(pattern, replacement)
            stats["total_replacements"] += count

            if pattern.startswith("bg-"):
                if "accent" in replacement or "semantic" in replacement:
                    stats["accent_replacements"] += count
                else:
                    stats["bg_replacements"] += count
            elif pattern.startswith("text-"):
                if "accent" in replacement or "semantic" in replacement:
                    stats["accent_replacements"] += count
                else:
                    stats["text_replacements"] += count
            elif pattern.startswith("border-"):
                stats["border_replacements"] += count

            if verbose and logger:
                logger.debug(f"  {pattern} -> {replacement} ({count}x)")

    # 3. 确保 slideIndex
    original_has_slideIndex = f"slideIndex={{{slide_index}}}" in code
    processed = ensure_slide_index(processed, slide_index)
    if not original_has_slideIndex and f"slideIndex={{{slide_index}}}" in processed:
        stats["slide_index_added"] = True

    # 4. 清理 className 中的 bg-[#xxx] 残留（SlideWrapper 上的冗余背景）
    # SlideWrapper 已经使用 bg-theme-base，不需要额外的 bg-[#xxx]
    # 移除 SlideWrapper 上的冗余 bg 类
    slideWrapper_bg_pattern = r'(<SlideWrapper[^>]*)\s+className="([^"]*bg-theme-base[^"]*)bg-\[[^\]]+\]([^"]*)"'
    processed = re.sub(slideWrapper_bg_pattern, r'\1 className="\2\3"', processed)

    # 也移除 SlideWrapper className 中残留的硬编码背景
    slideWrapper_cleanup_pattern = r'(<SlideWrapper[^>]*className="[^"]*)\s*bg-\[[^\]]+\]\s*'
    processed = re.sub(slideWrapper_cleanup_pattern, r'\1 ', processed)

    # 清理多余空格
    processed = re.sub(r'className="\s+', 'className="', processed)
    processed = re.sub(r'\s+"', '"', processed)
    processed = re.sub(r'  +', ' ', processed)

    if verbose and logger:
        logger.info(f"Slide {slide_index}: {stats['total_replacements']} replacements")
        logger.info(f"  bg: {stats['bg_replacements']}, text: {stats['text_replacements']}, "
                   f"accent: {stats['accent_replacements']}, border: {stats['border_replacements']}")
        if stats["slide_index_added"]:
            logger.info(f"  slideIndex={slide_index} added")

    return processed, stats


def process_all_slides(
    routes_dir: str,
    theme: str = "dark",
    verbose: bool = True
) -> Dict[int, Dict[str, int]]:
    """
    批量处理所有 slide 文件

    Args:
        routes_dir: src/routes 目录路径
        theme: 主题模式
        verbose: 是否输出详细日志

    Returns:
        各 slide 的处理统计
    """
    from pathlib import Path

    logger = get_logger()
    routes_path = Path(routes_dir)
    all_stats = {}

    logger.info(f"开始批量处理 slides (theme={theme})")
    logger.info(f"目录: {routes_path}")

    for i in range(1, 11):
        slide_file = routes_path / f"slide_{i}.tsx"

        if not slide_file.exists():
            logger.warning(f"slide_{i}.tsx 不存在，跳过")
            continue

        try:
            # 读取
            code = slide_file.read_text(encoding="utf-8")

            # 处理
            processed, stats = process_slide_colors(code, i, theme, verbose)

            # 写回
            if stats["total_replacements"] > 0 or stats["slide_index_added"]:
                slide_file.write_text(processed, encoding="utf-8")
                logger.info(f"✅ slide_{i}.tsx: {stats['total_replacements']} 替换, slideIndex={'添加' if stats['slide_index_added'] else '已存在'}")
            else:
                logger.info(f"⏭️  slide_{i}.tsx: 无需修改")

            all_stats[i] = stats

        except Exception as e:
            logger.error(f"❌ slide_{i}.tsx 处理失败: {e}")
            all_stats[i] = {"error": str(e)}

    # 汇总
    total = sum(s.get("total_replacements", 0) for s in all_stats.values())
    logger.info(f"\n总计: {total} 个颜色替换")

    return all_stats


# ============================================================
# CLI 入口
# ============================================================

if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Color Post-Processor for Hyper-PPT")
    parser.add_argument("--routes", "-r", type=str,
                       default=str(Path(__file__).parent.parent / "src" / "routes"),
                       help="src/routes 目录路径")
    parser.add_argument("--theme", "-t", type=str, default="dark",
                       choices=["dark", "light"],
                       help="主题模式")
    parser.add_argument("--slide", "-s", type=int,
                       help="只处理指定的 slide (1-10)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="详细输出")

    args = parser.parse_args()

    if args.slide:
        # 处理单个 slide
        slide_file = Path(args.routes) / f"slide_{args.slide}.tsx"
        if slide_file.exists():
            code = slide_file.read_text(encoding="utf-8")
            processed, stats = process_slide_colors(code, args.slide, args.theme, args.verbose)
            slide_file.write_text(processed, encoding="utf-8")
            print(f"Processed slide_{args.slide}.tsx: {stats}")
        else:
            print(f"File not found: {slide_file}")
    else:
        # 批量处理
        process_all_slides(args.routes, args.theme, args.verbose)
