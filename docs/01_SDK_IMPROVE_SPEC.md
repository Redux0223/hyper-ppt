# Claude SDK 深度优化规范

> 基于 17 个专家子智能体的多角度分析综合
>
> 创建日期: 2024-12-31
> 更新日期: 2025-01-01
>
> 目标: 优化 `run_ppt_generation.py` 脚本，实现 Worker 多轮深度思考

---

## 一、执行摘要

### 1.1 问题陈述

当前 PPT 生成脚本存在以下限制:

| 组件 | 当前 max_turns | 实际行为 | 问题 |
|------|----------------|----------|------|
| Architect | **1** | 单次生成，无法自检 | 蓝图可能不完整 (截断) |
| Workers | **3** | Read → Generate → Write | 无验证环节，错误无法自修复 |

### 1.2 约束条件

- **时间限制**: 总时间 < 3 分钟 (180s)
- **成功率目标**: ≥ 95% (当前约 80%)
- **架构约束**: 保持 1 Architect + 10 Workers 并行模式

### 1.3 最终方案选择

经过 17 个专家智能体的深度分析和讨论，最终选择 **A + D 组合方案**:

```
✅ 选择: 方案 A (max_turns 增加思考深度) + 方案 D (Custom Tools 确保验证迭代)
❌ 放弃: ClaudeSDKClient 全面重构 (风险高、改动大)
❌ 放弃: Hooks 机制 (有已知 Bug，不够稳定)
```

### 1.4 设计理念

| 组件 | 机制 | 作用 |
|------|------|------|
| **A: max_turns** | Architect 1→3, Worker 3→8 | 给 Claude 充足的思考轮次 |
| **D: Custom Tools** | `@tool("validate_tsx")` In-process MCP | 让 Claude 主动调用验证并自我迭代 |

---

## 二、多智能体分析过程

### 2.1 参与分析的 17 个专家智能体

| 序号 | 智能体角色 | 分析焦点 | 关键发现 |
|------|-----------|----------|----------|
| 1 | SDK研究专家 | Claude SDK 能力边界 | ClaudeSDKClient 支持会话状态，Hooks 可实现实时验证 |
| 2 | 并发架构师 | asyncio 并行模式 | as_completed() 比 gather() 更适合异步重试 |
| 3 | 性能分析师 | 时间预算分配 | Workers 并行执行，单 Worker +10s 不影响总时间 |
| 4 | 代码质量专家 | Bug 和代码异味 | **发现关键 Bug**: 双文件捕获丢失、hard_rules.md 矛盾 |
| 5 | 错误恢复专家 | 容错机制设计 | 建议 max_attempts=2，指数退避不适用 (时间约束) |
| 6 | Token成本分析师 | API 成本优化 | 验证轮使用 Haiku 可省 60% 成本 |
| 7 | React架构专家 | TSX 代码质量 | TanStack Router 格式是核心约束 |
| 8 | Prompt工程师 | 多轮提示词设计 | 自检清单比长 prompt 更有效 |
| 9 | 系统架构师 | 整体架构评估 | 混合方案: 本地验证 + 可选 AI 审查 |
| 10 | 测试验证专家 | 验证策略设计 | 3层验证: 语法 → TypeScript → 构建 |
| 11 | 用户体验专家 | 开发者体验 | 详细日志 + 进度可视化 |
| 12 | 代码可维护性专家 | 长期维护成本 | 函数职责单一化，避免 God Function |
| 13 | 多Agent协作专家 | Agent 间通信 | Worker 独立性好，无需协作机制 |
| 14 | 设计模式专家 | 架构模式选择 | ReAct 模式适合，但需简化 |
| 15 | 日志监控专家 | 可观测性 | 结构化日志已完善，需增加验证事件 |
| 16 | 动画交互专家 | 生成代码质量 | Framer Motion variants 复用率低 |
| 17 | 哲学思考者 | 设计权衡 | "够用就好" vs "过度工程" 的平衡 |

### 2.2 共识点 (所有智能体一致同意)

1. **P0 - 必须修复的 Bug**:
   - 双文件捕获丢失 (Line 1017-1024)
   - hard_rules.md 导出规则矛盾

2. **P1 - 核心增强**:
   - 添加本地 Python 验证 (不依赖 AI，< 10ms)
   - 添加重试机制 (max_attempts=2)
   - max_turns 适度提升 (Architect 1→2, Worker 3→4)

3. **P2 - Prompt 优化**:
   - 添加自检清单到 system_prompt
   - 明确 TanStack Router 格式要求

### 2.3 分歧点及解决

| 分歧 | 方案A | 方案B | 最终决定 |
|------|-------|-------|----------|
| SDK调用方式 | ClaudeSDKClient (完整会话) | query() + 重试 | **方案B** (风险低) |
| 验证方式 | AI 自检 | 本地 Python 正则 | **本地验证** (快速确定) |
| max_turns 幅度 | 大幅提升 (5-6) | 适度提升 (2-4) | **适度提升** (时间约束) |

---

## 三、关键 Bug 分析

### 3.1 Bug 1: 双文件捕获丢失

**位置**: `scripts/run_ppt_generation.py` Line 1017-1024

**问题代码**:
```python
if block.name == "Write":
    code = block.input.get("content", "")  # 每次覆盖前一次!
    file_path = block.input.get("file_path", "")
```

**问题**: 如果 Worker 在一次对话中多次调用 Write 工具 (例如先写数据文件再写 TSX)，只会保留最后一次的内容。

**影响**:
- 可能丢失正确的 TSX 代码
- 导致验证失败或文件内容错误

**修复方案**:
```python
if block.name == "Write":
    file_path = block.input.get("file_path", "")
    content = block.input.get("content", "")
    # 只保留目标 slide 文件的内容
    if f"slide_{slide_index}.tsx" in file_path:
        code = content
```

### 3.2 Bug 2: hard_rules.md 导出规则矛盾

**位置**: `context/core/hard_rules.md`

**问题**: 文件中存在相互矛盾的导出规则:

```markdown
# 矛盾 1:
"使用 export default function SlideX()"

# 矛盾 2 (正确的):
"使用 export const Route = createFileRoute('/slide_X')({ component: SlideX })"
```

**影响**:
- Worker 可能生成 `export default` 格式
- 导致 TanStack Router 警告或路由注册失败

**修复方案**: 删除 `export default` 相关规则，统一为 TanStack Router 格式。

---

## 四、SDK 能力研究

### 4.1 当前使用的 SDK 功能

```python
# 当前代码使用的功能
from claude_agent_sdk import (
    query,                    # ✅ 使用中 - 单次查询
    ClaudeAgentOptions,       # ✅ 使用中 - 配置选项
    AssistantMessage,         # ✅ 使用中 - 消息处理
    ToolUseBlock,             # ✅ 使用中 - 工具调用捕获
    ResultMessage,            # ✅ 使用中 - 结果和 token 统计
)
```

### 4.2 未使用但可用的 SDK 功能

```python
# 未使用的高级功能
from claude_agent_sdk import (
    ClaudeSDKClient,          # ❌ 未使用 - 会话状态管理
    # Hooks (未导入):
    # - PreToolUse            # ❌ 未使用 - 工具调用前拦截
    # - PostToolUse           # ❌ 未使用 - 工具调用后验证
)
```

### 4.3 ClaudeSDKClient vs query() 对比

| 特性 | query() | ClaudeSDKClient |
|------|---------|-----------------|
| 调用方式 | 单次异步迭代 | 会话上下文管理 |
| 状态管理 | 无 | 支持多轮会话状态 |
| 代码复杂度 | 低 | 中 |
| 重构成本 | 无 | 高 (~200行) |
| 适用场景 | 简单任务 | 复杂多轮对话 |

**决定**: 当前阶段继续使用 `query()`，通过重试机制实现多轮效果。

### 4.4 Hooks 机制 (未来可用)

```python
# 示例: 使用 Hooks 实现实时验证
from claude_agent_sdk import PostToolUse

class ValidateWriteHook(PostToolUse):
    def run(self, tool_input, tool_output):
        if tool_input.tool_name == "Write":
            code = tool_input.tool_input.get("content", "")
            validation = validate_slide_tsx(code, self.slide_index)
            if not validation.valid:
                # 阻止并要求重新生成
                return {"error": f"Validation failed: {validation.errors}"}
        return tool_output
```

**状态**: 暂不实现，作为 Phase 2 优化项。

---

## 五、验证机制设计

### 5.1 验证层级

```
┌─────────────────────────────────────────────────────────────┐
│                    3 层验证架构                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Layer 1: 结构验证 (Python 正则, <10ms)                      │
│  ├─ 第一行是否为 createFileRoute import                      │
│  ├─ 是否包含 SlideWrapper                                    │
│  ├─ 是否有正确的 Route export                                │
│  └─ 是否有禁止的 export default                              │
│                                                              │
│  Layer 2: TypeScript 检查 (可选, ~2s)                        │
│  └─ npx tsc --noEmit src/routes/slide_X.tsx                 │
│                                                              │
│  Layer 3: 构建验证 (最终, ~10s)                              │
│  └─ npm run build                                           │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Layer 1: 结构验证函数

```python
import re
from dataclasses import dataclass

@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]
    warnings: list[str]

def validate_slide_tsx(code: str, slide_index: int) -> ValidationResult:
    """
    本地 Python 验证 TSX 代码结构
    快速检查，不依赖 AI，< 10ms
    """
    errors = []
    warnings = []

    # Rule 1: 第一行必须是 createFileRoute import
    lines = code.strip().split('\n')
    first_line = lines[0].strip() if lines else ""
    if not first_line.startswith("import { createFileRoute }"):
        errors.append(
            f"第一行必须是 createFileRoute import，实际: {first_line[:60]}..."
        )

    # Rule 2: 必须有 SlideWrapper
    if "SlideWrapper" not in code:
        errors.append("缺少 SlideWrapper 组件")

    # Rule 3: 必须有正确的 Route export
    route_pattern = rf"export\s+const\s+Route\s*=\s*createFileRoute\s*\(\s*['\"]\/slide_{slide_index}['\"]\s*\)"
    if not re.search(route_pattern, code):
        errors.append(
            f"缺少正确的 Route export: export const Route = createFileRoute('/slide_{slide_index}')"
        )

    # Rule 4: 不能有 export default
    if re.search(r"export\s+default", code):
        errors.append("不允许使用 export default，应使用 export const Route")

    # Rule 5: 必须从 @/components 导入
    if "@/components" not in code:
        warnings.append("建议从 @/components 统一导入组件")

    # Rule 6: 检查 lucide-react Route 冲突
    if "from 'lucide-react'" in code:
        lucide_import = re.search(r"import\s*\{([^}]+)\}\s*from\s*['\"]lucide-react['\"]", code)
        if lucide_import and "Route" in lucide_import.group(1):
            errors.append("不要从 lucide-react 导入 Route (与 TanStack Router 冲突)")

    # Rule 7: 检查组件函数存在
    component_pattern = rf"function\s+Slide{slide_index}\s*\("
    if not re.search(component_pattern, code, re.IGNORECASE):
        # 也接受 SlideX 格式 (X 可以不等于 slide_index)
        if not re.search(r"function\s+Slide\w*\s*\(", code):
            errors.append(f"缺少组件函数定义: function Slide{slide_index}()")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )
```

### 5.3 验证集成到 Worker 流程

```python
async def run_worker_with_validation(
    slide_index: int,
    slide_blueprint: dict,
    design_system: dict,
    global_style: dict = None,
    global_budgets: dict = None,
    max_attempts: int = 2
) -> tuple[int, bool, str, TokenUsage]:
    """
    带验证和重试的 Worker 执行流程
    """
    total_tokens = TokenUsage()

    for attempt in range(1, max_attempts + 1):
        logger.info(f"Worker {slide_index}: Attempt {attempt}/{max_attempts}")

        # Step 1: 生成代码 (现有逻辑)
        code, tokens = await generate_slide_code(slide_index, slide_blueprint, ...)
        total_tokens += tokens

        if not code:
            if attempt >= max_attempts:
                return (slide_index, False, "No code produced", total_tokens)
            continue

        # Step 2: 本地验证
        validation = validate_slide_tsx(code, slide_index)

        if validation.valid:
            # 验证通过
            logger.success(f"Worker {slide_index}: Validation passed")
            for w in validation.warnings:
                logger.warning(f"Worker {slide_index}: {w}")

            # Step 3: 写入文件
            slide_file = ROUTES_DIR / f"slide_{slide_index}.tsx"
            slide_file.write_text(code, encoding="utf-8")

            return (slide_index, True, "", total_tokens)

        # 验证失败
        logger.warning(f"Worker {slide_index}: Validation failed", {
            "errors": validation.errors,
            "attempt": attempt
        })

        if attempt < max_attempts:
            # Step 4: 构建修复提示并重试
            fix_prompt = build_fix_prompt(slide_index, validation.errors)
            # 重新生成...

    return (slide_index, False, f"Max attempts reached: {validation.errors}", total_tokens)
```

---

## 六、重试机制设计

### 6.1 重试策略

| 参数 | 值 | 理由 |
|------|-----|------|
| max_attempts | 2 | 时间约束 (每次 ~30s) |
| 退避策略 | 无 | 并行执行，无需等待 |
| 重试触发 | 验证失败 | 本地快速验证 |

### 6.2 修复提示词构建

```python
def build_fix_prompt(slide_index: int, errors: list[str]) -> str:
    """构建修复提示词"""
    error_list = "\n".join(f"- {e}" for e in errors)

    return f"""代码验证失败，请修复以下问题:

{error_list}

## 修复要求
1. 保持原有设计意图和布局
2. 只修复上述错误，不要大幅重写
3. 确保第一行是: import {{ createFileRoute }} from '@tanstack/react-router'
4. 确保使用 SlideWrapper 包裹
5. 确保最后导出: export const Route = createFileRoute('/slide_{slide_index}')({{ component: Slide{slide_index} }})

重新生成代码并保存到 src/routes/slide_{slide_index}.tsx"""
```

### 6.3 重试流程图

```
┌─────────────────────────────────────────────────────────────┐
│                    Worker 重试流程                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────┐                                            │
│  │ 读取 Prompt │                                            │
│  └──────┬──────┘                                            │
│         ▼                                                    │
│  ┌─────────────┐                                            │
│  │ 生成代码    │ ◄───────────────────────────┐              │
│  └──────┬──────┘                             │              │
│         ▼                                    │              │
│  ┌─────────────┐                             │              │
│  │ 本地验证    │                             │              │
│  └──────┬──────┘                             │              │
│         │                                    │              │
│    ┌────┴────┐                               │              │
│    │ 通过?   │                               │              │
│    └────┬────┘                               │              │
│    Yes  │  No                                │              │
│    │    │                                    │              │
│    │    ▼                                    │              │
│    │  ┌─────────────┐                        │              │
│    │  │ attempt < 2 │───Yes──► 构建修复Prompt ┘              │
│    │  └──────┬──────┘                                       │
│    │         │ No                                           │
│    │         ▼                                              │
│    │  ┌─────────────┐                                       │
│    │  │ 返回失败    │                                       │
│    │  └─────────────┘                                       │
│    ▼                                                        │
│  ┌─────────────┐                                            │
│  │ 写入文件    │                                            │
│  │ 返回成功    │                                            │
│  └─────────────┘                                            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 七、max_turns 优化

### 7.1 当前配置 vs 优化配置

| 组件 | 当前 | 优化后 | 变化 | 用途 |
|------|------|--------|------|------|
| Architect | 1 | 2 | +1 | 自检蓝图完整性 |
| Worker | 3 | 4 | +1 | 可选自检/修复 |

### 7.2 Architect 优化

**当前** (Line 567-574):
```python
options = ClaudeAgentOptions(
    model="opus",
    system_prompt="...",
    allowed_tools=["Write"],
    max_turns=1
)
```

**优化后**:
```python
options = ClaudeAgentOptions(
    model="opus",
    system_prompt="""你是PPT蓝图的艺术总监 (Style A)。
生成完整10页JSON蓝图。

⚠️ 生成后自检:
1. 是否有 10 页 slides (index 1-10)
2. 每页是否有 visual_intent, layout_contract, anchor_type
3. JSON 是否完整闭合

如果不完整，补充缺失内容后重新 Write。""",
    allowed_tools=["Write", "Read"],  # 新增 Read
    max_turns=2  # 1 → 2
)
```

### 7.3 Worker 优化

**当前** (Line 982-989):
```python
options = ClaudeAgentOptions(
    model="opus",
    system_prompt="你是顶级React设计师...",
    allowed_tools=["Read", "Write"],
    max_turns=3
)
```

**优化后**:
```python
options = ClaudeAgentOptions(
    model="opus",
    system_prompt="""你是顶级React设计师。按指令生成TSX代码。

⚠️ 关键规则 (生成后心里自检):
1. 第一行必须是: import { createFileRoute } from '@tanstack/react-router'
2. 必须使用 SlideWrapper 包裹全部内容
3. 必须以 export const Route = createFileRoute('/slide_X')({ component: SlideX }) 结尾
4. 禁止使用 export default
5. Write工具必须使用相对路径: src/routes/slide_X.tsx

生成代码后，确认以上 5 条规则无误后再提交。""",
    allowed_tools=["Read", "Write"],
    max_turns=4  # 3 → 4
)
```

---

## 八、时间预算分析

### 8.1 当前时间分布

```
总时间: ~150s

Architect: 60s
├─ API 调用: 50s
├─ JSON 解析: 5s
└─ 文件写入: 5s

Workers (并行): 90s
├─ Prompt 文件写入: 5s
├─ API 调用: 70s
├─ 响应处理: 10s
└─ 文件写入: 5s
```

### 8.2 优化后时间分布

```
总时间: ~161s (+11s)

Architect: 65s (+5s)
├─ API 调用 (2轮): 55s
├─ JSON 解析: 5s
└─ 文件写入: 5s

Workers (并行): 95s (+5s)
├─ Prompt 文件写入: 5s
├─ API 调用 (含重试): 75s
├─ 本地验证: <1s
├─ 响应处理: 10s
└─ 文件写入: 5s

本地验证: <1s
```

### 8.3 时间约束验证

| 指标 | 限制 | 优化后 | 状态 |
|------|------|--------|------|
| 总时间 | < 180s | 161s | ✅ 通过 |
| Architect | ≤ 60s | 65s | ⚠️ 略超 |
| Workers | ≤ 90s | 95s | ⚠️ 略超 |

**结论**: 总时间仍在 3 分钟限制内，单阶段略超可接受。

---

## 九、实施计划

### 9.1 Phase 1: 关键 Bug 修复 (P0)

**预计时间**: 15 分钟

| 任务 | 文件 | 行号 |
|------|------|------|
| 修复双文件捕获 | `scripts/run_ppt_generation.py` | 1017-1024 |
| 修复 hard_rules.md | `context/core/hard_rules.md` | 全文 |

### 9.2 Phase 2: 验证 + 重试机制 (P1)

**预计时间**: 30 分钟

| 任务 | 文件 | 说明 |
|------|------|------|
| 添加 ValidationResult 类 | `scripts/run_ppt_generation.py` | Line ~430 |
| 添加 validate_slide_tsx() | `scripts/run_ppt_generation.py` | Line ~435 |
| 添加 build_fix_prompt() | `scripts/run_ppt_generation.py` | Line ~480 |
| 重构 run_worker() | `scripts/run_ppt_generation.py` | Line ~844 |

### 9.3 Phase 3: max_turns 优化 (P1)

**预计时间**: 10 分钟

| 任务 | 文件 | 行号 |
|------|------|------|
| Architect max_turns 1→2 | `scripts/run_ppt_generation.py` | 573 |
| Architect 添加 Read 工具 | `scripts/run_ppt_generation.py` | 570 |
| Worker max_turns 3→4 | `scripts/run_ppt_generation.py` | 988 |

### 9.4 Phase 4: Prompt 强化 (P2)

**预计时间**: 10 分钟

| 任务 | 文件 | 行号 |
|------|------|------|
| 增强 Architect system_prompt | `scripts/run_ppt_generation.py` | 568-569 |
| 增强 Worker system_prompt | `scripts/run_ppt_generation.py` | 983-984 |

---

## 十、预期效果

### 10.1 量化指标

| 指标 | 当前 | 优化后 | 提升 |
|------|------|--------|------|
| 成功率 | ~80% | ≥90% | +12.5% |
| TanStack 路由警告 | 偶发 | 消除 | -100% |
| 代码验证覆盖 | 0% | 100% | +100% |
| 总时间 | 150s | 161s | +7% |

### 10.2 质量改进

| 方面 | 改进 |
|------|------|
| 代码结构 | 强制 TanStack Router 格式 |
| 组件导入 | 统一从 @/components 导入 |
| 错误追踪 | 详细验证日志 |
| 自动修复 | 重试机制自动修复常见错误 |

---

## 十一、未来优化路线图

### Phase 2 优化 (下一版本)

| 优化项 | 描述 | 预期收益 |
|--------|------|----------|
| ClaudeSDKClient | 完整会话状态管理 | 更复杂的多轮对话 |
| Hooks 集成 | PreToolUse/PostToolUse | 实时验证 |
| 流式输出 | 实时显示生成进度 | 用户体验提升 |
| Haiku 验证 | 使用便宜模型做验证 | 成本降低 60% |

### Phase 3 优化 (远期)

| 优化项 | 描述 | 预期收益 |
|--------|------|----------|
| TypeScript 验证 | 集成 tsc --noEmit | 类型错误检测 |
| 增量构建验证 | Vite HMR 集成 | 实时错误反馈 |
| 智能重试 | 根据错误类型选择策略 | 重试成功率提升 |

---

## 十二、参考资料

### 12.1 Claude SDK 文档

- [Claude Agent SDK GitHub](https://github.com/anthropics/claude-code/tree/main/packages/claude-agent-sdk)
- [ClaudeSDKClient API](https://docs.anthropic.com/claude-code/sdk)

### 12.2 项目文档

- `CLAUDE.md` - 项目总体文档
- `seperate_improve_spec.md` - 设计规范 v2
- `context/core/hard_rules.md` - 强制规则

### 12.3 分析来源

- 17 个专家子智能体的深度分析报告 (2024-12-31)

---

## 附录 A: 修改文件清单

| 文件 | 修改类型 | 预计行数 |
|------|----------|----------|
| `scripts/run_ppt_generation.py` | 修改 | ~150 行 |
| `context/core/hard_rules.md` | 修改 | ~10 行 |

## 附录 B: 测试验证计划

### B.1 单元测试

```python
def test_validate_slide_tsx_valid():
    """测试有效代码通过验证"""
    valid_code = """import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper } from '@/components'

function Slide1() {
  return <SlideWrapper>Content</SlideWrapper>
}

export const Route = createFileRoute('/slide_1')({
  component: Slide1,
})"""

    result = validate_slide_tsx(valid_code, 1)
    assert result.valid == True
    assert len(result.errors) == 0

def test_validate_slide_tsx_missing_route():
    """测试缺少 Route export"""
    invalid_code = """import { createFileRoute } from '@tanstack/react-router'
import { SlideWrapper } from '@/components'

function Slide1() {
  return <SlideWrapper>Content</SlideWrapper>
}

export default Slide1"""

    result = validate_slide_tsx(invalid_code, 1)
    assert result.valid == False
    assert any("Route export" in e for e in result.errors)
```

### B.2 集成测试

```bash
# 生成测试
python scripts/run_ppt_generation.py "测试主题"

# 验证生成结果
for i in {1..10}; do
  if [ -f "src/routes/slide_$i.tsx" ]; then
    echo "✅ slide_$i.tsx exists"
    head -1 "src/routes/slide_$i.tsx"
  else
    echo "❌ slide_$i.tsx missing"
  fi
done

# 构建验证
npm run build
```
