# Hyper-PPT Generation Workflow

> **1 Architect + 10 Workers 并行** 生成 PPT 幻灯片
> 
> 🎯 **目标时间: < 3 分钟**

## SDK 版本

| 版本 | 脚本文件 | SDK | 状态 |
|:---|:---|:---|:---|
| **Gemini ADK** | `run_ppt_generation_adk.py` | Google ADK | ✅ 推荐 |
| Claude SDK | `run_ppt_generation.py` | Claude Code SDK | 📦 Legacy |

## 架构

```
┌─────────────────────────────────────────────────────────────┐
│                    run_ppt_generation.py                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Phase 1: Architect Agent (60s)                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  输入: 用户主题                                       │    │
│  │  输出: 10 页蓝图 JSON (blueprint_output.json)        │    │
│  │  Prompt: ARCHITECT_PROMPT_FINAL.md                   │    │
│  └─────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│  Phase 2: 10 Worker Agents (并行, 90s)                      │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                   │
│  │ W1  │ │ W2  │ │ W3  │ │ W4  │ │ W5  │                   │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                   │
│     │       │       │       │       │                        │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                   │
│  │ W6  │ │ W7  │ │ W8  │ │ W9  │ │ W10 │                   │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                   │
│     │       │       │       │       │                        │
│     ▼       ▼       ▼       ▼       ▼                        │
│  slide_1  slide_2  ...  slide_9  slide_10.tsx               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 安装

### Gemini ADK (推荐)

```bash
cd scripts

# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 GOOGLE_API_KEY
```

### Claude SDK (Legacy)

```bash
cd scripts

# 1. 取消注释 requirements.txt 中的 Claude SDK 依赖
# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY
```

## 使用

### Gemini ADK (推荐)

```bash
# 基本用法
python run_ppt_generation_adk.py "你的演示主题"

# 示例
python run_ppt_generation_adk.py "AI 驱动的智能办公平台"
python run_ppt_generation_adk.py "2025 年度季度业务回顾"
python run_ppt_generation_adk.py "新产品发布：MeetingAI"

# 查看帮助
python run_ppt_generation_adk.py --help
```

### Claude SDK (Legacy)

```bash
# 基本用法
python run_ppt_generation.py "你的演示主题"

# 示例
python run_ppt_generation.py "AI 驱动的智能办公平台"
python run_ppt_generation.py "2025 年度季度业务回顾"
python run_ppt_generation.py "新产品发布：MeetingAI"

# 查看帮助
python run_ppt_generation.py --help
```

## 输出

| 文件 | 说明 |
|:---|:---|
| `blueprint_output.json` | Architect 生成的蓝图 JSON |
| `src/routes/slide_1.tsx` ~ `slide_10.tsx` | Worker 生成的幻灯片代码 |

## 时间目标

| 阶段 | 目标时间 | 说明 |
|:---|:---|:---|
| Architect | < 60s | 生成 10 页蓝图 |
| Workers (并行) | < 90s | 10 个 Worker 同时生成 |
| **总计** | **< 180s (3分钟)** | - |

## 配置

### Gemini ADK

在 `run_ppt_generation_adk.py` 中可以调整：

```python
# Timing targets (seconds)
ARCHITECT_TIMEOUT = 60   # Architect 超时
WORKER_TIMEOUT = 90      # Worker 超时
TOTAL_TIMEOUT = 180      # 总超时

# Model selection
ARCHITECT_MODEL = "gemini-2.5-flash"  # 或 gemini-2.5-pro
WORKER_MODEL = "gemini-2.5-flash"
```

### Claude SDK (Legacy)

在 `run_ppt_generation.py` 中可以调整：

```python
# Model selection
model="opus"             # 可选: sonnet, opus, haiku
```

## 故障排除

### 1. Claude Code CLI 未安装

```
CLINotFoundError: Claude Code not found
```

解决: 安装 Claude Code CLI

### 2. 权限错误

```
PermissionError: ...
```

解决: 确保对 `src/routes/` 目录有写权限

### 3. 超时

```
TimeoutError: ...
```

解决: 
- 检查网络连接
- 增加超时时间
- 使用更快的模型 (haiku)

## 开发

### Gemini ADK

```bash
# 只运行 Architect (测试蓝图生成)
python -c "
import asyncio
from run_ppt_generation_adk import run_architect
blueprint, tokens = asyncio.run(run_architect('测试主题'))
print(blueprint)
"

# 只运行单个 Worker (测试代码生成)
python -c "
import asyncio
from run_ppt_generation_adk import run_worker
result = asyncio.run(run_worker(1, {'slide_number': 1, 'type': 'cover'}, {}))
print(result)
"
```

### Claude SDK (Legacy)

```bash
# 只运行 Architect (测试蓝图生成)
python -c "
import asyncio
from run_ppt_generation import run_architect
blueprint, tokens = asyncio.run(run_architect('测试主题'))
print(blueprint)
"
```

## 相关文件

### 核心脚本
- `run_ppt_generation_adk.py` - **Gemini ADK 版本 (推荐)**
- `run_ppt_generation.py` - Claude SDK 版本 (Legacy)
- `ppt_tools.py` - Gemini ADK 工具定义

### 配置文件
- `.env.example` - 环境变量模板
- `requirements.txt` - Python 依赖

### 资源文件
- `prompts/ARCHITECT_PROMPT_FINAL.md` - Architect 提示词
- `prompts/RESEARCH_SUMMARY.md` - 设计研究总结
- `context_pack.json` - 项目上下文包
