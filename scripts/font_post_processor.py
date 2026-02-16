"""
Font Post-Processor
====================
自动为 Worker 生成的 slides 添加字体 Token Classes

工作原理：
1. 扫描生成的 TSX 代码
2. 为标题元素 (h1, h2) 添加 font-title 或 font-display 类
3. 为正文元素添加 font-body 类
4. 将硬编码的 fontFamily 替换为 CSS 变量

Token Classes 映射：
- .font-display: 展示字体 (hero 标题, 大数字)
- .font-title: 标题字体 (h1, h2, section headers)
- .font-body: 正文字体 (p, body text)
- .font-mono: 等宽字体 (code blocks)

使用方式：
    from font_post_processor import process_slide_fonts

    processed_code = process_slide_fonts(raw_code, slide_index=3)
"""

import re
import logging
from typing import Dict, Tuple, List, Optional
from pathlib import Path

# 动态导入字体库（支持 55 个字体）
try:
    from font_library import FONT_LIBRARY
    HAS_FONT_LIBRARY = True
except ImportError:
    FONT_LIBRARY = {}
    HAS_FONT_LIBRARY = False


# ============================================================
# 动态字体映射生成
# ============================================================

def build_font_family_replacements() -> Dict[str, str]:
    """
    从 font_library 动态构建字体替换映射

    支持 55 个字体的自动映射，无需手动维护列表。

    Returns:
        字体名称/字体栈 -> CSS 变量的映射
    """
    replacements: Dict[str, str] = {}

    if not HAS_FONT_LIBRARY or not FONT_LIBRARY:
        # 回退到基本映射
        return _get_fallback_replacements()

    # 角色到 CSS 变量的映射
    role_to_var = {
        "display": "var(--font-display)",
        "title": "var(--font-title)",
        "body": "var(--font-body)",
        "chinese": "var(--font-sans)",  # 中文使用 --font-sans
        "mono": "var(--font-mono)",
    }

    # 常见 fallback 组合
    fallbacks = {
        "display": ["sans-serif", "serif"],
        "title": ["sans-serif", "serif"],
        "body": ["sans-serif"],
        "chinese": ["system-ui", "sans-serif", "serif"],
        "mono": ["monospace"],
    }

    for role, fonts in FONT_LIBRARY.items():
        css_var = role_to_var.get(role, "var(--font-body)")

        for font_name in fonts.keys():
            # 1. 纯字体名称
            replacements[font_name] = css_var

            # 2. 带引号的字体名称
            replacements[f"'{font_name}'"] = css_var
            replacements[f'"{font_name}"'] = css_var

            # 3. 带 fallback 的字体栈
            for fallback in fallbacks.get(role, ["sans-serif"]):
                replacements[f"'{font_name}', {fallback}"] = css_var
                replacements[f'"{font_name}", {fallback}'] = css_var

    # 添加通用 fallback
    replacements.update(_get_generic_fallbacks())

    return replacements


def _get_fallback_replacements() -> Dict[str, str]:
    """回退映射 - 当 font_library 不可用时使用"""
    return {
        # Display fonts
        "'Space Grotesk', sans-serif": "var(--font-display)",
        "'Playfair Display', serif": "var(--font-display)",
        "'Outfit', sans-serif": "var(--font-display)",
        "Space Grotesk": "var(--font-display)",
        "Playfair Display": "var(--font-display)",
        "Outfit": "var(--font-display)",

        # Title fonts
        "'Montserrat', sans-serif": "var(--font-title)",
        "'Cormorant Garamond', serif": "var(--font-title)",
        "Montserrat": "var(--font-title)",
        "Cormorant Garamond": "var(--font-title)",

        # Body fonts
        "'Inter', sans-serif": "var(--font-body)",
        "'Source Sans 3', sans-serif": "var(--font-body)",
        "'Nunito', sans-serif": "var(--font-body)",
        "Inter": "var(--font-body)",
        "Source Sans 3": "var(--font-body)",
        "Nunito": "var(--font-body)",

        # Mono fonts
        "'JetBrains Mono', monospace": "var(--font-mono)",
        "JetBrains Mono": "var(--font-mono)",

        # Chinese fonts
        "'Noto Sans SC', system-ui, sans-serif": "var(--font-sans)",
        "'Noto Serif SC', serif": "var(--font-sans)",
        "Noto Sans SC": "var(--font-sans)",
        "Noto Serif SC": "var(--font-sans)",
    }


def _get_generic_fallbacks() -> Dict[str, str]:
    """通用 fallback 映射"""
    return {
        "Arial": "var(--font-body)",
        "Helvetica": "var(--font-body)",
        "sans-serif": "var(--font-body)",
        "serif": "var(--font-display)",
        "monospace": "var(--font-mono)",
        "system-ui": "var(--font-body)",
    }


# 动态生成字体替换映射
FONT_FAMILY_REPLACEMENTS: Dict[str, str] = build_font_family_replacements()

# 元素类型到字体 Token Class 的映射
ELEMENT_FONT_MAPPING = {
    # Hero/Display 级别 - 使用 display 字体
    "hero": "font-display",
    "stat": "font-display",
    "metric": "font-display",

    # Title 级别 - 使用 title 字体
    "h1": "font-title",
    "h2": "font-title",
    "title": "font-title",

    # Body 级别 - 使用 body 字体
    "h3": "font-body",
    "p": "font-body",
    "span": "font-body",
    "body": "font-body",

    # Code - 使用 mono 字体
    "code": "font-mono",
    "pre": "font-mono",
}

# CSS 尺寸类到字体角色的映射
SIZE_CLASS_TO_FONT = {
    # 超大尺寸 -> display
    "text-7xl": "font-display",
    "text-8xl": "font-display",
    "text-9xl": "font-display",

    # 大尺寸 -> title
    "text-4xl": "font-title",
    "text-5xl": "font-title",
    "text-6xl": "font-title",

    # 中等尺寸 -> body (或根据上下文)
    "text-xl": "font-body",
    "text-2xl": "font-body",
    "text-3xl": "font-body",

    # 小尺寸 -> body
    "text-lg": "font-body",
    "text-base": "font-body",
    "text-sm": "font-body",
}


def get_logger():
    """获取 logger"""
    logger = logging.getLogger("font_post_processor")
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S'))
        logger.addHandler(handler)
    return logger


# ============================================================
# 核心处理逻辑
# ============================================================

def replace_hardcoded_font_families(code: str) -> Tuple[str, int]:
    """
    替换硬编码的 fontFamily 为 CSS 变量

    Args:
        code: TSX 代码

    Returns:
        (processed_code, replacement_count)
    """
    processed = code
    count = 0

    # Pattern: fontFamily: "xxx" 或 fontFamily: 'xxx'
    for hardcoded, css_var in FONT_FAMILY_REPLACEMENTS.items():
        # 双引号模式
        pattern_double = f'fontFamily:\\s*"{re.escape(hardcoded)}"'
        replacement_double = f'fontFamily: "{css_var}"'
        matches = len(re.findall(pattern_double, processed))
        if matches > 0:
            processed = re.sub(pattern_double, replacement_double, processed)
            count += matches

        # 单引号模式
        pattern_single = f"fontFamily:\\s*'{re.escape(hardcoded)}'"
        replacement_single = f"fontFamily: '{css_var}'"
        matches = len(re.findall(pattern_single, processed))
        if matches > 0:
            processed = re.sub(pattern_single, replacement_single, processed)
            count += matches

    return processed, count


def add_font_class_to_element(
    match: re.Match,
    element_tag: str,
    size_classes: List[str]
) -> str:
    """
    为匹配的元素添加字体类

    Args:
        match: 正则匹配对象
        element_tag: 元素标签 (h1, h2, p, etc.)
        size_classes: 元素上的尺寸类列表

    Returns:
        修改后的元素字符串
    """
    full_match = match.group(0)

    # 检查是否已有 font- 类
    if re.search(r'\bfont-(display|title|body|mono|sans)\b', full_match):
        return full_match  # 已存在，不修改

    # 确定应该使用的字体类
    font_class = None

    # 1. 首先根据元素标签判断
    if element_tag in ELEMENT_FONT_MAPPING:
        font_class = ELEMENT_FONT_MAPPING[element_tag]

    # 2. 然后根据尺寸类覆盖
    for size_class in size_classes:
        if size_class in SIZE_CLASS_TO_FONT:
            font_class = SIZE_CLASS_TO_FONT[size_class]
            break

    if not font_class:
        return full_match  # 无法确定字体类，不修改

    # 添加字体类到 className
    if 'className="' in full_match:
        # 在 className=" 后面添加
        processed = re.sub(
            r'className="',
            f'className="{font_class} ',
            full_match,
            count=1
        )
        return processed
    elif "className='" in full_match:
        processed = re.sub(
            r"className='",
            f"className='{font_class} ",
            full_match,
            count=1
        )
        return processed
    elif 'className={' in full_match:
        # 动态 className，跳过
        return full_match
    else:
        # 没有 className，需要添加
        # 在 > 之前添加 className="font-xxx"
        if full_match.endswith('>'):
            return full_match[:-1] + f' className="{font_class}">'
        else:
            # 多行情况
            return re.sub(
                r'(\s*)>',
                f'\\1 className="{font_class}">',
                full_match,
                count=1
            )


def add_font_classes_to_titles(code: str) -> Tuple[str, int]:
    """
    为标题元素添加字体类

    扫描 h1, h2, motion.h1, motion.h2 等元素，
    根据其尺寸类或语义添加适当的 font-title 或 font-display 类

    Args:
        code: TSX 代码

    Returns:
        (processed_code, additions_count)
    """
    processed = code
    count = 0

    # 匹配标题元素
    # Pattern: <h1 ... className="..." ...> 或 <motion.h1 ...>
    title_patterns = [
        # h1 标签
        (r'<h1\s+[^>]*className="[^"]*"[^>]*>', 'h1'),
        (r'<h1\s+[^>]*>', 'h1'),
        (r'<motion\.h1\s+[^>]*className="[^"]*"[^>]*>', 'h1'),
        (r'<motion\.h1\s+[^>]*>', 'h1'),

        # h2 标签
        (r'<h2\s+[^>]*className="[^"]*"[^>]*>', 'h2'),
        (r'<h2\s+[^>]*>', 'h2'),
        (r'<motion\.h2\s+[^>]*className="[^"]*"[^>]*>', 'h2'),
        (r'<motion\.h2\s+[^>]*>', 'h2'),

        # h3 标签
        (r'<h3\s+[^>]*className="[^"]*"[^>]*>', 'h3'),
        (r'<h3\s+[^>]*>', 'h3'),
        (r'<motion\.h3\s+[^>]*className="[^"]*"[^>]*>', 'h3'),
        (r'<motion\.h3\s+[^>]*>', 'h3'),
    ]

    for pattern, tag in title_patterns:
        matches = list(re.finditer(pattern, processed))
        for match in reversed(matches):  # 从后往前替换，避免位置偏移
            original = match.group(0)

            # 检查是否已有 font- 类
            if re.search(r'\bfont-(display|title|body|mono|sans)\b', original):
                continue

            # 提取尺寸类
            size_classes = re.findall(r'text-[0-9]*xl', original)

            # 确定字体类
            font_class = None

            # 超大尺寸使用 display
            if any(s in ['text-6xl', 'text-7xl', 'text-8xl', 'text-9xl'] for s in size_classes):
                font_class = 'font-display'
            # 大尺寸使用 title
            elif any(s in ['text-4xl', 'text-5xl'] for s in size_classes):
                font_class = 'font-title'
            # 默认根据标签
            elif tag == 'h1':
                font_class = 'font-title'
            elif tag == 'h2':
                font_class = 'font-title'
            elif tag == 'h3':
                font_class = 'font-body'

            if not font_class:
                continue

            # 添加字体类
            if 'className="' in original:
                new_element = re.sub(
                    r'className="',
                    f'className="{font_class} ',
                    original,
                    count=1
                )
            else:
                # 没有 className，在 > 之前添加
                new_element = original.replace('>', f' className="{font_class}">', 1)

            # 替换
            processed = processed[:match.start()] + new_element + processed[match.end():]
            count += 1

    return processed, count


def add_font_classes_to_metrics(code: str) -> Tuple[str, int]:
    """
    为大数字/指标元素添加 font-display 类

    识别包含大数字的 span 元素（通常有 text-7xl+ 和 font-bold/font-black）

    Args:
        code: TSX 代码

    Returns:
        (processed_code, additions_count)
    """
    processed = code
    count = 0

    # 匹配大尺寸 span 元素（通常是 KPI 数字）
    # Pattern: <span className="...text-7xl..." ...>
    pattern = r'<(span|motion\.span)\s+[^>]*className="[^"]*text-[789]xl[^"]*"[^>]*>'

    matches = list(re.finditer(pattern, processed))
    for match in reversed(matches):
        original = match.group(0)

        # 检查是否已有 font-display
        if 'font-display' in original:
            continue

        # 添加 font-display
        new_element = re.sub(
            r'className="',
            'className="font-display ',
            original,
            count=1
        )

        processed = processed[:match.start()] + new_element + processed[match.end():]
        count += 1

    return processed, count


def process_slide_fonts(
    code: str,
    slide_index: int,
    verbose: bool = False
) -> Tuple[str, Dict[str, int]]:
    """
    处理 slide 代码，添加字体 Token Classes

    Args:
        code: 原始 TSX 代码
        slide_index: slide 编号 (1-10)
        verbose: 是否输出详细日志

    Returns:
        (processed_code, stats) - 处理后的代码和统计信息
    """
    logger = get_logger() if verbose else None
    stats = {
        "font_family_replacements": 0,
        "title_font_additions": 0,
        "metric_font_additions": 0,
        "total_modifications": 0,
    }

    processed = code

    # 1. 替换硬编码的 fontFamily
    processed, fontfamily_count = replace_hardcoded_font_families(processed)
    stats["font_family_replacements"] = fontfamily_count

    # 2. 为标题元素添加字体类
    processed, title_count = add_font_classes_to_titles(processed)
    stats["title_font_additions"] = title_count

    # 3. 为大数字/指标添加字体类
    processed, metric_count = add_font_classes_to_metrics(processed)
    stats["metric_font_additions"] = metric_count

    # 计算总数
    stats["total_modifications"] = (
        stats["font_family_replacements"] +
        stats["title_font_additions"] +
        stats["metric_font_additions"]
    )

    if verbose and logger:
        logger.info(f"Slide {slide_index}: {stats['total_modifications']} font modifications")
        logger.info(f"  fontFamily replacements: {stats['font_family_replacements']}")
        logger.info(f"  title font additions: {stats['title_font_additions']}")
        logger.info(f"  metric font additions: {stats['metric_font_additions']}")

    return processed, stats


def process_all_slides(
    routes_dir: str,
    verbose: bool = True
) -> Dict[int, Dict[str, int]]:
    """
    批量处理所有 slide 文件

    Args:
        routes_dir: src/routes 目录路径
        verbose: 是否输出详细日志

    Returns:
        各 slide 的处理统计
    """
    logger = get_logger()
    routes_path = Path(routes_dir)
    all_stats = {}

    logger.info(f"开始批量处理 slides 字体")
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
            processed, stats = process_slide_fonts(code, i, verbose)

            # 写回
            if stats["total_modifications"] > 0:
                slide_file.write_text(processed, encoding="utf-8")
                logger.info(f"✅ slide_{i}.tsx: {stats['total_modifications']} 个字体修改")
            else:
                logger.info(f"⏭️  slide_{i}.tsx: 无需修改")

            all_stats[i] = stats

        except Exception as e:
            logger.error(f"❌ slide_{i}.tsx 处理失败: {e}")
            all_stats[i] = {"error": str(e)}

    # 汇总
    total = sum(s.get("total_modifications", 0) for s in all_stats.values())
    logger.info(f"\n总计: {total} 个字体修改")

    return all_stats


# ============================================================
# CLI 入口
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Font Post-Processor for Hyper-PPT")
    parser.add_argument("--routes", "-r", type=str,
                       default=str(Path(__file__).parent.parent / "src" / "routes"),
                       help="src/routes 目录路径")
    parser.add_argument("--slide", "-s", type=int,
                       help="只处理指定的 slide (1-10)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="详细输出")
    parser.add_argument("--dry-run", "-d", action="store_true",
                       help="只检查不写入")

    args = parser.parse_args()

    if args.slide:
        # 处理单个 slide
        slide_file = Path(args.routes) / f"slide_{args.slide}.tsx"
        if slide_file.exists():
            code = slide_file.read_text(encoding="utf-8")
            processed, stats = process_slide_fonts(code, args.slide, args.verbose)

            if not args.dry_run and stats["total_modifications"] > 0:
                slide_file.write_text(processed, encoding="utf-8")

            print(f"Processed slide_{args.slide}.tsx: {stats}")

            if args.verbose:
                print("\n--- Preview of changes ---")
                # 显示前500字符
                print(processed[:500] + "...")
        else:
            print(f"File not found: {slide_file}")
    else:
        # 批量处理
        if args.dry_run:
            print("Dry run mode - no files will be modified")
        process_all_slides(args.routes, args.verbose)
