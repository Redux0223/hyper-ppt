#!/usr/bin/env python3
"""
Hyper-PPT Generation Workflow (Gemini ADK Version)
===================================================
使用 Google ADK 实现 1 Architect + 10 Workers 并行生成 PPT

目标：总时间 < 3 分钟

架构：
1. Architect Agent: 生成 10 页蓝图 JSON
2. 10 个 Worker Agents: 并行生成每页 React 代码

Usage:
    python run_ppt_generation_adk.py "你的演示主题"
    python run_ppt_generation_adk.py --topic "AI 驱动的未来办公" --output ./output
"""

import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, AsyncGenerator
from dataclasses import dataclass

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

# Suppress Gemini launcher output
os.environ["GEMINI_LAUNCHER_QUIET"] = "1"

# Google ADK imports
from google.adk.agents import LlmAgent, ParallelAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.models.google_llm import Gemini
from google.genai import types, Client
from functools import cached_property

# Configure custom Gemini client with proxy base URL
_base_url = os.environ.get("GOOGLE_GENAI_BASE_URL")
_api_key = os.environ.get("GEMINI_API_KEY")

if _base_url and _api_key:
    print(f"[CONFIG] 使用代理: {_base_url}")
else:
    print(f"[CONFIG] 警告: 未配置 GOOGLE_GENAI_BASE_URL 或 GEMINI_API_KEY")


class ProxyGemini(Gemini):
    """Custom Gemini class that uses proxy base URL."""

    @cached_property
    def api_client(self) -> Client:
        """Override to use custom base_url from environment."""
        base_url = os.environ.get("GOOGLE_GENAI_BASE_URL")
        api_key = os.environ.get("GEMINI_API_KEY")

        http_opts = {
            "headers": self._tracking_headers(),
        }
        if self.retry_options:
            http_opts["retry_options"] = self.retry_options
        if base_url:
            http_opts["base_url"] = base_url

        return Client(
            api_key=api_key,
            http_options=types.HttpOptions(**http_opts)
        )


def get_model(model_name: str):
    """Get model with custom proxy support."""
    if _base_url and _api_key:
        return ProxyGemini(model=model_name)
    return model_name

# Local tools
from ppt_tools import write_blueprint_json, write_slide_tsx, read_prompt_file


def print_progress(prefix: str, message: str, color: str = ""):
    """Print progress message with optional color."""
    colors = {
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "cyan": "\033[96m",
        "red": "\033[91m",
        "reset": "\033[0m"
    }
    c = colors.get(color, "")
    r = colors["reset"] if c else ""
    print(f"{c}{prefix}{r} {message}")


# === Configuration ===
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
ROUTES_DIR = PROJECT_ROOT / "src" / "routes"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
CONTEXT_PACK_PATH = PROJECT_ROOT / "context_pack.json"

# Timing targets (seconds)
ARCHITECT_TIMEOUT = 60  # 1 minute for blueprint
WORKER_TIMEOUT = 90     # 1.5 minutes per worker (parallel)
TOTAL_TIMEOUT = 180     # 3 minutes total

# Default model (can be overridden via --model argument)
DEFAULT_MODEL = "gemini-2.0-flash"


@dataclass
class TokenUsage:
    """Token usage tracking."""
    input_tokens: int = 0
    output_tokens: int = 0
    
    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens
    
    def __add__(self, other: 'TokenUsage') -> 'TokenUsage':
        return TokenUsage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens
        )


@dataclass
class GenerationResult:
    """Result of the PPT generation workflow."""
    success: bool
    blueprint: dict | None
    slides_generated: list[int]
    total_time_seconds: float
    architect_time_seconds: float
    worker_time_seconds: float
    errors: list[str]
    token_usage: TokenUsage = None


# === Tool wrapper functions for ADK ===
# These wrap our domain tools to work with ADK's function calling

def architect_write_blueprint(blueprint_json: str) -> dict:
    """Tool for Architect to write blueprint JSON."""
    return write_blueprint_json(blueprint_json, str(PROJECT_ROOT))


def worker_write_slide(slide_index: int, tsx_code: str) -> dict:
    """Tool for Worker to write slide TSX code."""
    return write_slide_tsx(slide_index, tsx_code, str(PROJECT_ROOT))


def worker_read_prompt(file_path: str) -> dict:
    """Tool for Worker to read prompt files."""
    return read_prompt_file(file_path, str(PROJECT_ROOT))


# === Architect Agent ===

ARCHITECT_INSTRUCTION = """你是 PPT 蓝图生成器。根据用户主题生成10页PPT的完整蓝图JSON。

## ⚠️ 重要：输出要求
1. **必须生成完整的10页** - 从 slide_number 1 到 10，缺一不可
2. **JSON必须完整闭合** - 确保所有括号正确配对
3. **生成后调用 architect_write_blueprint 工具保存**

## JSON结构
```json
{
  "design_system": {
    "primary_color": "#hex",
    "secondary_color": "#hex",
    "background": "bg-white",
    "mood": "tech/professional/creative"
  },
  "slides": [
    {
      "slide_number": 1,
      "type": "cover",
      "title": "简洁有力的标题",
      "subtitle": "副标题",
      "description": "1-2句描述",
      "bullets": ["要点1", "要点2", "要点3"],
      "data_points": [{"value": "85%", "label": "效率提升"}],
      "image_query": "english keywords",
      "use_hero_image": true,
      "3d_element": null
    }
  ]
}
```

## 内容规则
1. **description**: 每页1-2句话描述（简洁！避免过长）
2. **bullets**: 每页3-4个要点（不要超过4个）
3. **data_points**: 数据页2-3个数据点
4. 内容具体有深度

## 结构规则
1. design_system 在顶层
2. 10页slide，type顺序: cover→hook→problem→insight→solution→product→proof→roadmap→team→cta
3. image_query: 每页英文关键词
4. use_hero_image: cover/hook/cta页true，其他false
5. 3d_element: 第1页或第6页选一个(car/macbook/iphone/drone)，其他页null

## 🚨 关键提醒
- 必须输出完整10页，不要省略
- JSON闭合正确: 最后是 ]}
- 生成后调用 architect_write_blueprint 工具保存"""


async def run_architect(topic: str, model: str = "gemini-2.0-flash") -> tuple[dict | None, TokenUsage]:
    """
    Phase 1: Run Architect Agent to generate blueprint JSON.
    Uses Gemini ADK with custom write tool.

    Returns: (blueprint dict or None, token_usage)
    """
    token_usage = TokenUsage()
    print("\n" + "="*60)
    print("PHASE 1: Architect Agent - 生成蓝图")
    print("="*60)

    start_time = time.time()
    print_progress("   [NET]", f"调用 Gemini ADK ({model})...", "blue")

    # Create Architect Agent (use get_model for proxy support)
    architect_agent = LlmAgent(
        name="BlueprintArchitect",
        model=get_model(model),
        instruction=ARCHITECT_INSTRUCTION,
        description="Generates a 10-slide PPT blueprint in JSON format",
        tools=[architect_write_blueprint],
    )
    
    # Create session service
    session_service = InMemorySessionService()
    session_id = f"architect_{int(time.time())}"
    
    # Create session with initial state
    await session_service.create_session(
        app_name="hyper_ppt",
        user_id="system",
        session_id=session_id,
        state={"topic": topic, "project_root": str(PROJECT_ROOT)}
    )
    
    # Create runner
    runner = Runner(
        agent=architect_agent,
        app_name="hyper_ppt",
        session_service=session_service
    )
    
    # User message
    user_message = types.Content(
        role="user",
        parts=[types.Part(text=f'为主题 "{topic}" 生成10页PPT蓝图JSON，然后调用工具保存。')]
    )
    
    blueprint_json = ""
    try:
        async for event in runner.run_async(
            user_id="system",
            session_id=session_id,
            new_message=user_message
        ):
            # Check for tool calls and final response
            if hasattr(event, 'content') and event.content:
                for part in event.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        func_name = part.function_call.name
                        if func_name == "architect_write_blueprint":
                            args = part.function_call.args
                            if "blueprint_json" in args:
                                blueprint_json = args["blueprint_json"]
                                print("W", end="", flush=True)
                    elif hasattr(part, 'text') and part.text:
                        print(".", end="", flush=True)
            
            # Track token usage from event metadata if available
            if hasattr(event, 'usage_metadata'):
                meta = event.usage_metadata
                token_usage.input_tokens += getattr(meta, 'prompt_token_count', 0)
                token_usage.output_tokens += getattr(meta, 'candidates_token_count', 0)
    
    except Exception as e:
        print(f"\nArchitect API 错误: {e}")
        return None, token_usage
    
    elapsed = time.time() - start_time
    print(f"\nArchitect 完成 ({elapsed:.1f}s)")
    
    # Try to read from file if tool call succeeded
    blueprint_file = PROJECT_ROOT / "blueprint_output.json"
    if not blueprint_json and blueprint_file.exists():
        blueprint_json = blueprint_file.read_text(encoding="utf-8")
    
    if not blueprint_json:
        print(f"   未获取到 JSON 输出")
        return None, token_usage
    
    # Parse JSON
    try:
        clean_json = blueprint_json.strip()
        if clean_json.startswith("```"):
            lines = clean_json.split("\n")
            clean_json = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
        if clean_json.startswith("json"):
            clean_json = clean_json[4:].strip()
        
        blueprint = json.loads(clean_json)
        
        # Normalize design_system field
        design_sys = (blueprint.get("design_system") or 
                     blueprint.get("design_guidelines") or 
                     blueprint.get("designGuidelines"))
        if design_sys:
            blueprint["design_system"] = design_sys
        
        # Ensure slides have required fields
        for slide in blueprint.get("slides", []):
            if "3d_element" not in slide:
                slide["3d_element"] = None
        
        # Save to file
        output_path = PROJECT_ROOT / "blueprint_output.json"
        output_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"   生成了 {len(blueprint.get('slides', []))} 页蓝图")
        print(f"   已保存: {output_path}")
        return blueprint, token_usage
        
    except json.JSONDecodeError as e:
        print(f"JSON 解析失败: {e}")
        print(f"   原始输出前500字: {blueprint_json[:500]}")
        return None, token_usage


# === Worker Agent ===

def build_worker_instruction(slide_index: int, slide_blueprint: dict, design_system: dict) -> str:
    """Build the instruction for a Worker Agent."""

    # Load context pack
    context_pack_data = {}
    if CONTEXT_PACK_PATH.exists():
        context_pack_data = json.loads(CONTEXT_PACK_PATH.read_text(encoding="utf-8"))

    components_api = json.dumps(context_pack_data.get("components", {}), ensure_ascii=False, indent=2)
    design_philosophy = json.dumps(context_pack_data.get("design_philosophy", {}), ensure_ascii=False, indent=2)
    visual_hierarchy = json.dumps(context_pack_data.get("visual_hierarchy", {}), ensure_ascii=False, indent=2)
    page_toolkit = json.dumps(context_pack_data.get("page_toolkit", {}), ensure_ascii=False, indent=2)
    design_system_json = json.dumps(design_system, ensure_ascii=False, indent=2)
    slide_type = slide_blueprint.get("type", "content")

    return f"""# 🎬 Slide {slide_index} 代码生成

你是一位**顶级动效设计师 + React开发者**。请根据蓝图创造精美的视觉体验。

## 📋 本页蓝图数据
{json.dumps(slide_blueprint, ensure_ascii=False, indent=2)}

---

## 🎨 设计系统
{design_system_json}

---

## 🚨🚨🚨 设计哲学 (最重要!!!) 🚨🚨🚨

{design_philosophy}

### 绝对禁止的丑陋模式:
- ❌ 给文字段落加背景容器 (bg-white/80, bg-gray-100, bg-slate-50 包裹文字)
- ❌ 给数据/统计数字加 rounded shadow border 容器
- ❌ 每个元素都有独立背景色形成"马赛克"效果
- ❌ 页面元素过于密集拥挤

### 正确的做法:
- ✅ 文字直接显示在页面背景上，无需包装
- ✅ 段落用 `border-l-4 border-blue-500 pl-6` 左侧彩条装饰
- ✅ 数据用纯字体层级: `text-6xl font-black` 数字 + `text-xs` 标签
- ✅ 列表用 `flex items-start gap-4` + 图标，无需卡片背景

---

## 🎨 页面工具箱 (自由组合，每页可以不同!)

{page_toolkit}

**重要**: 每页应该选择不同的布局和动效组合，保持视觉丰富性！
- 封面页可以用 centered_hero + blur_focus + gradient_orb
- 数据页可以用 split_left_text + count_pulse + connection_dots
- 功能页可以用 three_columns + bounce + floating_particles
- 时间线页可以用 timeline_horizontal + fade_left + geometric_lines

## 📝 字体层级
{visual_hierarchy}

---

## 🖼️ 图片规则 (非常重要!)

**检查蓝图中的 use_hero_image 和 image_query 字段：**

### 当 use_hero_image: true 时 (cover/hook/cta页)
- 必须使用 `HeroImage` 作为全屏背景。
- 标题与副标题叠加在图上（确保对比度清晰，可用轻薄暗化遮罩）。
- `image_query` 必须严格来自蓝图。

### 当 use_hero_image: false 但有 image_query 时
- 使用 `ImageContentSplit` 做左右分栏（图像与文本形成"对话"）。
- 文本区保持干净，不要给段落/要点套不透明卡片底。
- `imagePosition` 可按内容选择 left/right，但整体视觉要居中、均衡。

---

## 🎮 3D规则 (检查蓝图中的 3d_element 字段!)

**当 3d_element 不是 null 时，必须使用 `Model3DShowcase`。**
- `model` 必须严格使用蓝图给定值（例如 car/macbook/iphone/drone）。
- 3D 元素应作为"视觉锚点"，不要与主标题抢层级。
- `environment` 选择与主题一致（studio/sunset/city 等），避免花哨。

---

## 🚨🚨🚨 强制布局规则 (必须严格遵守!) 🚨🚨🚨

### 1. 间距规则 (内容不能顶格!)
- **页面边距**: 必须 `px-16 lg:px-20 py-16`，绝对禁止 px-8/px-12/py-8/py-12
- **区块间距**: 必须 `gap-12 lg:gap-16`，禁止 gap-4/gap-6/gap-8
- **安全区**: 内容只占视口85%，四周留15%呼吸空间

### 2. 内容密度限制 (宁可精简也不拥挤!)
- **最多3栏**: 一页最多3栏内容，超过必须分页
- **每栏最多4条**: 每栏最多4个条目，超过必须精简
- **图表限制**: 一页最多2个图表，单个高度180-220px，绝对禁止超过250px

### 3. 垂直分布 (不要填满100%!)
- **标题区**: 顶部20-25%
- **内容区**: 中部50-60%
- **呼吸区**: 底部15-20%留空
- **永远不要试图填满整个垂直空间**

### 4. 字体规则
- **大字体**: text-5xl 到 text-9xl
- **标签最小**: text-sm (禁止 text-xs)
- **禁止**: text-xs 用于任何可见文本

---

## 🎬 动效要求 (非常重要!)

**每个页面必须有丰富的动画效果（但要克制、统一节奏）：**

### 组合要求（每页至少）
1. 选择 1 个主 `motion_presets`（用于标题/核心视觉锚点）。
2. 选择 1 个次级 `motion_presets`（用于正文/辅助信息）。
3. 选择 1 个 `stagger_presets`（用于 bullets / 多项列表 / 多指标）。
4. 若有 KPI/图表：至少使用 1 个 `data_motion_presets`（例如 count_up / bar_grow / line_draw）。
5. 选择 1 个 `ambient_loop_presets` 或 `visual_presets`（用于背景氛围，但必须低透明、慢速）。

### 统一节奏（必须遵守）
- 动画时长与 easing 请遵循 `page_toolkit.motion_best_practices`。
- 同页内同类元素使用一致方向/时长/节奏（观感才会"高级"）。
- 禁止高频抖动、闪烁、强烈旋转；背景动效只能"若有若无"。

---

## 🧩 组件 API

{components_api}

⚠️ **Props 类型**:
- GradientOrb: color='blue'|'purple'|'gold'|'green', size=数字
- AnimatedList: items=string[] 数组
- MetricCard: color='blue'|'purple'|'gold'|'green'

## 📐 页面类型: {slide_type}

{'**封面页**: 超大标题居中 + 简短副标题 + 背景光效，不要列表' if slide_type == 'cover' else ''}
{'**钩子页**: 1个震撼大数字居中(用AnimatedNumber) + 简短说明，配合SimpleAreaChart趋势图' if slide_type == 'hook' else ''}
{'**痛点页**: 左右分栏，左侧大标题+说明，右侧SimpleBarChart展示问题数据' if slide_type == 'problem' else ''}
{'**洞察页**: 1个核心洞察大字居中，配合SimplePieChart或数据可视化' if slide_type == 'insight' else ''}
{'**方案页**: 清晰的解决路径，最多3步，可用SimpleLineChart展示效果曲线' if slide_type == 'solution' else ''}
{'**产品页**: 2-3个核心功能，大图标+AnimatedNumber展示效果数据' if slide_type == 'product' else ''}
{'**证据页**: 关键数据用大号AnimatedNumber，配合SimpleBarChart对比图' if slide_type == 'proof' else ''}
{'**路线图页**: 时间线布局，最多4个节点，简洁清晰' if slide_type == 'roadmap' else ''}
{'**团队页**: 最多2-3人，大头像/大名字，简短介绍' if slide_type == 'team' else ''}
{'**行动页**: 1个醒目的CTA按钮 + 联系方式，极简设计' if slide_type == 'cta' else ''}

---

## 🎯 输出要求

1. **完整可运行的 TSX 代码**
2. **h-full w-full 铺满全屏**
3. **强制大边距: px-16 lg:px-20 py-16，禁止px-8/px-12/py-8/py-12**
4. **只输出代码，第一行是 import**
5. **🚫 禁止给文字加背景容器！数据直接用字体层级显示！**
6. **内容精简: 最多3栏×4条=12个要点，宁可精简也不拥挤**

## 🎯 布局原则

**内容必须视觉居中、均衡分布，不要强制从顶部开始！**

### 视觉居中（必须遵守）
- 让内容落在"视觉中心"而不是顶部。
- 两栏/多栏布局也要垂直居中，避免上方拥挤下方空。

## 🧱 代码结构要求（只讲要求，不给模板）

- 必须生成 `src/routes/slide_{slide_index}.tsx`。
- 必须是 TanStack Router route 文件：使用 `createFileRoute('/slide_{slide_index}')` 导出 `Route`，并导出对应组件。
- 最外层必须是 `SlideWrapper`（不能在外面再包一层 div）。
- 页面切换转场由 `__root.tsx` 统一处理；本页只实现页面内部动效与视觉。

只输出完整 TSX 代码，第一行必须是 import。

生成完成后，调用 worker_write_slide 工具保存代码。slide_index={slide_index}。"""


async def run_worker(slide_index: int, slide_blueprint: dict, design_system: dict) -> tuple[int, bool, str, TokenUsage]:
    """
    Run a single Worker Agent to generate slide code.
    Uses Gemini ADK with custom write tool.

    Args:
        slide_index: 1-10
        slide_blueprint: This slide's data from Architect
        design_system: Global design system from Architect

    Returns: (slide_index, success, error_message, token_usage)
    """
    token_usage = TokenUsage()
    slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"

    start_time = time.time()
    print_progress(f"   [W{slide_index}]", "生成中...", "yellow")

    try:
        # Build base instruction
        base_instruction = build_worker_instruction(slide_index, slide_blueprint, design_system)

        # Extended design guidelines (creative_system)
        creative_system = """

---

## 🎨 扩展设计指南

### 🚨🚨🚨 最重要的规则 - 禁止丑陋容器 🚨🚨🚨

#### ❌ 绝对禁止 (会让PPT看起来像后台管理系统):
- 给文字段落加 bg-white/80, bg-gray-100, bg-slate-100 等背景
- 给数据/统计数字加 rounded shadow border 等容器样式
- 每个元素都有独立背景色，形成"马赛克"效果
- p-4, p-6 等小内边距的密集卡片布局

#### ✅ 正确做法 (专业PPT的样子):
- 文字直接显示在页面背景上，无需任何包装
- 段落用 `border-l-4 border-blue-500 pl-6` 左侧彩条装饰
- 数据用字体层级区分: `text-6xl font-black` + `text-sm uppercase` (禁止text-xs)
- 列表用 `flex items-start gap-8` + 图标，无需卡片背景
- 强制大边距: px-16 lg:px-20 py-16，区块间距 gap-12 lg:gap-16

### 配色建议 (可根据主题调整)
- 默认推荐: bg-white 或 bg-slate-50 纯色背景
- 文字深色: text-slate-900, text-gray-800
- 强调色: 根据设计系统的 primary_color

### 🔥 大字表现力 (非常重要!)
让标题有视觉冲击力:
- **超大字号**: text-8xl 或 text-9xl，配合 font-black
- **字间距**: tracking-tight (紧凑) 或 tracking-wide (宽松)
- **轻微文字阴影**: 可用于增强冲击力，但必须克制，不要浮夸
- **分词强调**: 用 <span className="text-blue-600"> 高亮关键词
- **数字动画**: 用 AnimatedNumber 让数字跳动

### 📊 丰富的图表类型 (有数据时必须使用!)

**基础图表:**
- SimpleLineChart: 趋势数据
- SimpleBarChart: 对比数据
- SimplePieChart: 占比数据
- SimpleAreaChart: 增长数据

**高级图表:**
- SimpleRadarChart: 多维能力对比 (data: [{subject, value}])
- SimpleFunnelChart: 转化漏斗
- SimpleComposedChart: 柱线混合图
- SimpleRadialBarChart: 环形进度对比
- SimpleScatterChart: 散点相关性

**KPI组件:**
- AnimatedNumber: 数字跳动
- ProgressBar: 进度条
- GaugeChart: 仪表盘

### 🎮 3D 真实模型 (当蓝图中 3d_element 不为 null 时必须使用!)

**⭐ 使用真实3D产品模型，不要几何体！**

根据PPT主题选择对应的真实模型:

**可用模型（按蓝图字段为准）:**
- car / macbook / iphone / watch / drone

**场景建议:**
- studio: 干净产品展示
- city: 科技城市感
- sunset: 更具情绪的发布会氛围

**布局建议:**
- 3D 作为一侧主视觉锚点，另一侧承载 3-6 条要点 + 1-3 个 KPI

### 🖼️ 图片组件 (自动从Unsplash获取!)

**使用英文关键词搜索相关图片:**

**使用方式（只讲原则）:**
- `HeroImage`: 适用于封面/钩子/CTA，标题叠加在图上，确保对比度。
- `ImageContentSplit`: 适用于内容页，图像与文本分栏。
- `ImageGrid`: 适用于案例/场景拼图，但要克制（不要小碎图太多）。
- `BackgroundImage`: 适用于轻薄背景叠加，不要把正文包进不透明容器。

**常用搜索词示例:**
- 汽车: "electric car", "car factory", "autonomous driving"
- 科技: "technology", "artificial intelligence", "data center"
- 商务: "business meeting", "office teamwork", "handshake"
- 自然: "solar energy", "wind turbine", "green city"

### ⚠️ SlideWrapper 规则

**必须遵守:**
1. 每个slide必须用 `<SlideWrapper className="bg-white">` 包裹
2. SlideWrapper必须是组件的最外层容器
3. 禁止在SlideWrapper外层添加任何div
4. className传入纯色背景: bg-white / bg-gray-50 / bg-stone-50
5. 页面切换动画由__root.tsx统一处理，SlideWrapper只负责布局

**提示:**
- `SlideWrapper` 必须是最外层容器；不要在外面再包 div。
- `SlideWrapper` 只负责布局与背景；页面切换转场由 `__root.tsx` 统一处理。

### 📊 图表使用规则

**ChartWrapper & 雷达图:**
1. ChartWrapper已有min-w-[400px]，确保标签完整显示
2. 雷达图(SimpleRadarChart)需要放在宽度>=400px的容器中
3. 雷达图的subject字段(标签)尽量简短(4-6个字)
4. 图表容器太窄会导致标签被裁切

**布局要求:**
- 图表区域必须足够宽，否则标签会裁切。
- 雷达图的 subject 标签尽量简短（4-6字）。

### 布局 — 自然流动
- 文字直接铺在背景上，不要框框
- flex flex-col gap-8 简单垂直排列
- 图表和文字分区清晰

### 动画
- 动效必须从 `page_toolkit` 中选择命名的 preset（motion/stagger/data/ambient/transition/visual），并在本页自由组合。
- 不要照抄固定模板；根据内容结构"有理有据地"实现动效意图。

只输出完整 TSX 代码，第一行必须是 import。"""

        # Merge instruction with creative_system
        full_instruction = base_instruction + creative_system

        # Create Worker Agent with slide-specific write tool
        def write_this_slide(tsx_code: str) -> dict:
            return write_slide_tsx(slide_index, tsx_code, str(PROJECT_ROOT))

        worker_agent = LlmAgent(
            name=f"SlideWorker_{slide_index}",
            model=get_model(WORKER_MODEL),
            instruction=full_instruction,
            description=f"Generates React code for slide {slide_index}",
            tools=[write_this_slide],
        )

        # Create session
        session_service = InMemorySessionService()
        session_id = f"worker_{slide_index}_{int(time.time())}"

        await session_service.create_session(
            app_name="hyper_ppt",
            user_id="system",
            session_id=session_id,
            state={
                "slide_index": slide_index,
                "project_root": str(PROJECT_ROOT)
            }
        )

        # Create runner
        runner = Runner(
            agent=worker_agent,
            app_name="hyper_ppt",
            session_service=session_service
        )

        # User message
        user_message = types.Content(
            role="user",
            parts=[types.Part(text=f"根据蓝图生成 slide_{slide_index}.tsx 的完整代码，然后调用工具保存。")]
        )

        code_written = False
        async for event in runner.run_async(
            user_id="system",
            session_id=session_id,
            new_message=user_message
        ):
            if hasattr(event, 'content') and event.content:
                for part in event.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        if "write" in part.function_call.name.lower():
                            code_written = True
                            print("W", end="", flush=True)
                    elif hasattr(part, 'text') and part.text:
                        print(".", end="", flush=True)

            # Track token usage
            if hasattr(event, 'usage_metadata'):
                meta = event.usage_metadata
                token_usage.input_tokens += getattr(meta, 'prompt_token_count', 0)
                token_usage.output_tokens += getattr(meta, 'candidates_token_count', 0)

        # Verify file was written
        if not slide_file.exists():
            return (slide_index, False, "File was not created", token_usage)

        code = slide_file.read_text(encoding="utf-8")
        if not code.strip():
            return (slide_index, False, "File is empty", token_usage)

        elapsed = time.time() - start_time
        print_progress(f"   [W{slide_index}]", f"完成 ({elapsed:.1f}s) | {token_usage.total} tokens", "green")
        return (slide_index, True, "", token_usage)

    except Exception as e:
        elapsed = time.time() - start_time
        print_progress(f"   [W{slide_index}]", f"失败 ({elapsed:.1f}s): {str(e)[:50]}", "red")
        return (slide_index, False, str(e), token_usage)


def create_worker_agent(slide_index: int, slide_blueprint: dict, design_system: dict, model: str = "gemini-2.0-flash") -> LlmAgent:
    """
    Create a single Worker LlmAgent for a specific slide.
    Used by ParallelAgent for native parallel execution.
    """
    base_instruction = build_worker_instruction(slide_index, slide_blueprint, design_system)

    # Extended design guidelines (creative_system) - same as in run_worker
    creative_system = """

---

## 🎨 扩展设计指南

### 🚨🚨🚨 最重要的规则 - 禁止丑陋容器 🚨🚨🚨

#### ❌ 绝对禁止 (会让PPT看起来像后台管理系统):
- 给文字段落加 bg-white/80, bg-gray-100, bg-slate-100 等背景
- 给数据/统计数字加 rounded shadow border 等容器样式
- 每个元素都有独立背景色，形成"马赛克"效果
- p-4, p-6 等小内边距的密集卡片布局

#### ✅ 正确做法 (专业PPT的样子):
- 文字直接显示在页面背景上，无需任何包装
- 段落用 `border-l-4 border-blue-500 pl-6` 左侧彩条装饰
- 数据用字体层级区分: `text-6xl font-black` + `text-sm uppercase` (禁止text-xs)
- 列表用 `flex items-start gap-8` + 图标，无需卡片背景
- 强制大边距: px-16 lg:px-20 py-16，区块间距 gap-12 lg:gap-16

### 配色建议 (可根据主题调整)
- 默认推荐: bg-white 或 bg-slate-50 纯色背景
- 文字深色: text-slate-900, text-gray-800
- 强调色: 根据设计系统的 primary_color

### 🔥 大字表现力 (非常重要!)
让标题有视觉冲击力:
- **超大字号**: text-8xl 或 text-9xl，配合 font-black
- **字间距**: tracking-tight (紧凑) 或 tracking-wide (宽松)
- **分词强调**: 用 <span className="text-blue-600"> 高亮关键词
- **数字动画**: 用 AnimatedNumber 让数字跳动

### 📊 图表类型
**基础图表:** SimpleLineChart, SimpleBarChart, SimplePieChart, SimpleAreaChart
**高级图表:** SimpleRadarChart, SimpleFunnelChart, SimpleComposedChart
**KPI组件:** AnimatedNumber, ProgressBar, GaugeChart

### 🎮 3D 模型
可用模型: car / macbook / iphone / watch / drone
场景: studio / city / sunset

### 🖼️ 图片组件
- `HeroImage`: 封面/CTA页全屏背景
- `ImageContentSplit`: 图文分栏
- `BackgroundImage`: 轻薄背景

### ⚠️ SlideWrapper 规则
- 必须是最外层容器
- className传入纯色背景: bg-white / bg-gray-50

### 布局 — 自然流动
- 文字直接铺在背景上，不要框框
- flex flex-col gap-8 简单垂直排列

只输出完整 TSX 代码，第一行必须是 import。"""

    full_instruction = base_instruction + creative_system

    # Create slide-specific write tool
    def write_this_slide(tsx_code: str) -> dict:
        return write_slide_tsx(slide_index, tsx_code, str(PROJECT_ROOT))

    return LlmAgent(
        name=f"SlideWorker_{slide_index}",
        model=get_model(model),
        instruction=full_instruction,
        description=f"Generates React code for slide {slide_index}",
        tools=[write_this_slide],
        output_key=f"slide_{slide_index}_code"
    )


def create_worker_swarm(blueprint: dict, model: str = "gemini-2.0-flash") -> ParallelAgent:
    """
    Create a ParallelAgent containing all 10 worker agents.
    Uses ADK native ParallelAgent for true parallel execution.
    """
    slides = blueprint.get("slides", [])
    design_system = blueprint.get("design_system", {})

    # Create all worker agents
    worker_agents = []
    for i in range(1, 11):
        slide_blueprint = slides[i-1] if i <= len(slides) else {"slide_number": i, "type": "placeholder"}
        worker = create_worker_agent(i, slide_blueprint, design_system, model=model)
        worker_agents.append(worker)
    
    # Return native ParallelAgent
    return ParallelAgent(
        name="WorkerSwarm",
        sub_agents=worker_agents,
        description="Executes all 10 slide workers in parallel"
    )


async def run_workers_parallel(blueprint: dict, model: str = "gemini-2.0-flash") -> tuple[list[int], list[str], float, TokenUsage]:
    """
    Phase 2: Run 10 Worker Agents in parallel using native ADK ParallelAgent.

    Returns: (successful_slides, errors, elapsed_time, total_token_usage)
    """
    total_tokens = TokenUsage()
    print("\n" + "="*60)
    print("PHASE 2: Worker Agents - 原生并行生成 10 页幻灯片")
    print("="*60)

    slides = blueprint.get("slides", [])
    design_system = blueprint.get("design_system", {})

    if len(slides) != 10:
        print(f"[WARN] 蓝图中只有 {len(slides)} 页，将补齐到 10 页")

    if design_system:
        print(f"   使用 Architect 定义的设计系统")
    else:
        print(f"   [WARN] 未找到设计系统，使用默认值")
        design_system = {
            "colors": {"background": "bg-white", "text_primary": "text-slate-900"},
            "typography": {"title_size": "text-7xl"},
            "animation": {"easing": "[0.22, 1, 0.36, 1]", "duration": 0.6}
        }

    start_time = time.time()

    # Create ParallelAgent with all workers (native ADK parallel execution)
    print("   创建 ParallelAgent (原生并行)...")
    worker_swarm = create_worker_swarm(blueprint, model=model)
    
    # Create shared session for all workers
    session_service = InMemorySessionService()
    session_id = f"workers_{int(time.time())}"
    
    await session_service.create_session(
        app_name="hyper_ppt",
        user_id="system",
        session_id=session_id,
        state={
            "project_root": str(PROJECT_ROOT),
            "blueprint": json.dumps(blueprint, ensure_ascii=False)
        }
    )
    
    # Create runner for ParallelAgent
    runner = Runner(
        agent=worker_swarm,
        app_name="hyper_ppt",
        session_service=session_service
    )
    
    # Single message triggers all parallel workers
    user_message = types.Content(
        role="user",
        parts=[types.Part(text="根据蓝图并行生成所有 10 页幻灯片代码。")]
    )
    
    print("   启动所有 10 个 Workers (并行)...")
    
    # Execute parallel agent
    try:
        async for event in runner.run_async(
            user_id="system",
            session_id=session_id,
            new_message=user_message
        ):
            # Track progress
            if hasattr(event, 'author') and event.author:
                if "SlideWorker" in event.author:
                    print(".", end="", flush=True)
            
            # Track token usage
            if hasattr(event, 'usage_metadata'):
                meta = event.usage_metadata
                total_tokens.input_tokens += getattr(meta, 'prompt_token_count', 0)
                total_tokens.output_tokens += getattr(meta, 'candidates_token_count', 0)
    except Exception as e:
        print(f"\n   ParallelAgent 错误: {e}")
    
    elapsed = time.time() - start_time
    
    # Check which files were created
    successful = []
    errors = []
    for i in range(1, 11):
        slide_file = ROUTES_DIR / f"slide_{i}.tsx"
        if slide_file.exists() and slide_file.read_text(encoding="utf-8").strip():
            successful.append(i)
            print_progress(f"   [W{i}]", "完成", "green")
        else:
            errors.append(f"Slide {i}: File not created")
            print_progress(f"   [W{i}]", "失败", "red")
    
    print(f"\n   结果: {len(successful)}/10 成功 ({elapsed:.1f}s)")
    print(f"   Workers Tokens: {total_tokens.input_tokens} in + {total_tokens.output_tokens} out = {total_tokens.total}")
    
    return successful, errors, elapsed, total_tokens


async def main(topic: str, model: str = "gemini-2.0-flash") -> GenerationResult:
    """
    Main workflow: Architect + 10 Parallel Workers
    """
    print("\n" + "="*60)
    print("Hyper-PPT Generation Workflow (Gemini ADK)")
    print(f"主题: {topic}")
    print(f"模型: {model}")
    print(f"目标时间: < {TOTAL_TIMEOUT}s")
    print("="*60)

    total_start = time.time()
    errors = []

    # Phase 1: Architect
    architect_start = time.time()
    blueprint, architect_tokens = await run_architect(topic, model=model)
    architect_time = time.time() - architect_start
    total_tokens = architect_tokens

    if not blueprint:
        return GenerationResult(
            success=False,
            blueprint=None,
            slides_generated=[],
            total_time_seconds=time.time() - total_start,
            architect_time_seconds=architect_time,
            worker_time_seconds=0,
            errors=["Architect failed to generate blueprint"],
            token_usage=total_tokens
        )

    # Save blueprint for debugging
    blueprint_path = PROJECT_ROOT / "blueprint_output.json"
    blueprint_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"   蓝图已保存: {blueprint_path}")

    # Phase 2: Workers
    successful_slides, worker_errors, worker_time, worker_tokens = await run_workers_parallel(blueprint, model=model)
    errors.extend(worker_errors)
    total_tokens = total_tokens + worker_tokens

    total_time = time.time() - total_start

    # Final report
    print("\n" + "="*60)
    print("Generation Complete!")
    print("="*60)
    print(f"   总时间: {total_time:.1f}s")
    print(f"   Architect: {architect_time:.1f}s")
    print(f"   Workers: {worker_time:.1f}s")
    print(f"   成功: {len(successful_slides)}/10 页")

    if total_time < TOTAL_TIMEOUT:
        print(f"   目标达成! (< {TOTAL_TIMEOUT}s)")
    else:
        print(f"   [WARN] 超时 (>{TOTAL_TIMEOUT}s)")
    
    # Token usage summary
    print("\n" + "-"*60)
    print("Token Usage Summary")
    print("-"*60)
    print(f"   Architect: {architect_tokens.input_tokens:,} in + {architect_tokens.output_tokens:,} out = {architect_tokens.total:,}")
    print(f"   Workers:   {worker_tokens.input_tokens:,} in + {worker_tokens.output_tokens:,} out = {worker_tokens.total:,}")
    print(f"   总计:      {total_tokens.input_tokens:,} in + {total_tokens.output_tokens:,} out = {total_tokens.total:,}")
    print("="*60)
    
    return GenerationResult(
        success=len(successful_slides) >= 8,  # At least 80% success
        blueprint=blueprint,
        slides_generated=successful_slides,
        total_time_seconds=total_time,
        architect_time_seconds=architect_time,
        worker_time_seconds=worker_time,
        errors=errors,
        token_usage=total_tokens
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hyper-PPT Generation Workflow (Gemini ADK)")
    parser.add_argument("topic", nargs="?", default="AI 驱动的智能办公平台", help="演示主题")
    parser.add_argument("--model", "-m", type=str, default=DEFAULT_MODEL, help=f"Gemini 模型名称 (默认: {DEFAULT_MODEL})")
    parser.add_argument("--output", "-o", type=str, help="输出目录")

    args = parser.parse_args()

    result = asyncio.run(main(args.topic, model=args.model))

    # Exit with appropriate code
    sys.exit(0 if result.success else 1)
