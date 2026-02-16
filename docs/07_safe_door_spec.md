# Worker 质量门控规范 (Safe Door Specification)

> 参考来源: ppt-creator skill 的 RUBRIC.md 评分体系
>
> 创建日期: 2025-01-02
>
> 核心理念: **Worker 生成前自检 + 结构化评分 + 迭代限制 = 减少无效生成**

---

## 目录

1. [执行摘要](#一执行摘要)
2. [当前验证流程](#二当前验证流程)
3. [目标验证流程](#三目标验证流程)
4. [Worker 自检评分量表](#四worker-自检评分量表)
5. [输出格式规范](#五输出格式规范)
6. [集成方案](#六集成方案)
7. [指标追踪](#七指标追踪)
8. [实施路线图](#八实施路线图)

---

## 一、执行摘要

### 1.1 问题陈述

当前 Worker 验证发生在代码生成**之后**（后置验证），导致：
- 首次通过率仅 ~60%
- 平均重试次数 1.2 次
- 回退模板使用率 ~15%
- 无效 API 调用浪费资源

### 1.2 解决方案

引入 **Worker 自检机制**（前置评估）：
- Worker 生成代码后立即自检
- 自检通过后才提交
- 自检失败则内部修正，无需额外 API 调用

### 1.3 预期收益

| 指标 | 当前 | 目标 |
|:-----|:-----|:-----|
| 首次通过率 | ~60% | ~85% |
| 平均重试次数 | 1.2 | 0.5 |
| 回退模板使用率 | ~15% | <5% |

---

## 二、当前验证流程

```
Worker 生成代码
       ↓
qa_validation.py 验证 (31条规则)
       ↓
验证失败 → auto-fix 尝试
       ↓
仍失败 → 重试 (max 2次)
       ↓
仍失败 → 回退模板
```

**问题**：验证发生在生成完成后，无法阻止无效生成

---

## 三、目标验证流程

```
Worker 生成代码
       ↓
Worker 自检 (5维度评分) ← 新增
       ↓
评分 ≥ 80 → 提交
评分 < 80 → 内部修正 → 重新生成 (1次机会)
       ↓
提交后 → qa_validation.py 兜底验证
       ↓
交付
```

**改进**：Worker 内部自检，减少无效提交

---

## 四、Worker 自检评分量表

### 4.1 评分体系设计

**总分**: 100分 (5维度 × 20分)
**通过阈值**: ≥ 80分
**最大自检轮数**: 1轮

### 4.2 维度定义

| ID | 维度 | 分值 | 关键检查项 |
|:---|:-----|:-----|:-----------|
| S1 | 结构完整性 | 20 | TanStack Router 格式、无 default export |
| L1 | 布局合规 | 20 | SlideWrapper + 大边距 (px-16 lg:px-20 py-16) |
| V1 | 视觉层级 | 20 | 单一视觉锚点、标题 text-4xl+ |
| C1 | 颜色合规 | 20 | 仅 Token Classes、无硬编码颜色 |
| A1 | 动画合规 | 20 | 无循环动画、不超预算 |

### 4.3 详细检查项

#### S1 结构完整性 (20分)

| ID | 检查项 | 严重度 |
|:---|:-------|:-------|
| S1.1 | `import { createFileRoute } from '@tanstack/react-router'` | CRITICAL |
| S1.2 | `export const Route = createFileRoute('/slide_X')({...})` | CRITICAL |
| S1.3 | 无 `export default` | CRITICAL |

**评分规则**: 任一 CRITICAL 项失败 → 0分

#### L1 布局合规 (20分)

| ID | 检查项 | 严重度 |
|:---|:-------|:-------|
| L1.1 | SlideWrapper 作为根组件 | CRITICAL |
| L1.2 | `slideIndex` prop 已提供 | WARNING |
| L1.3 | 使用 `px-16 lg:px-20 py-16` 边距 | CRITICAL |

#### V1 视觉层级 (20分)

| ID | 检查项 | 严重度 |
|:---|:-------|:-------|
| V1.1 | 单一视觉锚点 (chart OR image OR 3d OR big_number) | CRITICAL |
| V1.2 | 标题使用 `text-4xl` 或更大 | WARNING |
| V1.3 | 最多 3 个字体层级 | WARNING |

#### C1 颜色合规 (20分)

| ID | 检查项 | 严重度 |
|:---|:-------|:-------|
| C1.1 | 使用 `text-theme-*` 和 `bg-theme-*` Token Classes | CRITICAL |
| C1.2 | 无硬编码 hex 颜色 (如 `#xxxx`) | CRITICAL |
| C1.3 | 无 Tailwind 默认色 (如 `bg-slate-900`) | CRITICAL |

#### A1 动画合规 (20分)

| ID | 检查项 | 严重度 |
|:---|:-------|:-------|
| A1.1 | 无 `repeat: Infinity` 或循环动画 | CRITICAL |
| A1.2 | motion 元素 ≤ `motion_budget_max` | WARNING |
| A1.3 | 装饰元素 ≤ `decor_budget_max` | WARNING |

---

## 五、输出格式规范

### 5.1 新 Worker 输出格式

Worker 必须输出以下 JSON 结构：

```json
{
  "self_evaluation": {
    "S1": { "passed": true, "evidence": "已包含 createFileRoute 导入和 Route 导出" },
    "L1": { "passed": true, "evidence": "SlideWrapper slideIndex={3}，使用 px-16 lg:px-20 py-16" },
    "V1": { "passed": true, "evidence": "单一锚点：SimpleBarChart" },
    "C1": { "passed": true, "evidence": "仅使用 text-theme-primary 等 Token Classes" },
    "A1": { "passed": true, "evidence": "无循环动画，motion 元素 3 个 ≤ 预算 6" },
    "total_score": 100,
    "ready_to_submit": true,
    "issues_if_any": []
  },
  "code": "// TSX 代码..."
}
```

### 5.2 字段说明

| 字段 | 类型 | 说明 |
|:-----|:-----|:-----|
| `self_evaluation` | object | 自检结果对象 |
| `self_evaluation.{ID}` | object | 各维度评估结果 |
| `self_evaluation.{ID}.passed` | boolean | 该维度是否通过 |
| `self_evaluation.{ID}.evidence` | string | 通过/失败的证据说明 |
| `total_score` | number | 总分 (0-100) |
| `ready_to_submit` | boolean | 是否准备好提交 |
| `issues_if_any` | array | 发现的问题列表 |
| `code` | string | 生成的 TSX 代码 |

### 5.3 自检失败处理

当 `total_score < 80` 时：
1. Worker 应内部修正代码
2. 重新执行自检
3. 最多 1 轮内部重试
4. 若仍失败，设置 `ready_to_submit: true` 并提交（让 qa_validation 兜底）

---

## 六、集成方案

### 6.1 文件变更清单

| 操作 | 文件 | 说明 |
|:-----|:-----|:-----|
| 新建 | `context/core/self_eval_schema.json` | 自检 Schema 定义 |
| 新建 | `scripts/worker_self_eval.py` | 自检结果解析器 |
| 修改 | `prompts/worker_a.md` | 添加输出格式要求 |
| 修改 | `scripts/qa_integration.py` | 集成自检解析 |
| 修改 | `scripts/context_assembly.py` | 注入 self_eval_schema |

### 6.2 worker_a.md 修改要点

在 `## OUTPUT FORMAT` 部分添加：

```markdown
## OUTPUT FORMAT (重要变更)

你的输出必须是 JSON 格式，包含 `self_evaluation` 和 `code` 两个字段。

### 自检规则

1. 对照 5 个维度逐一检查
2. 每个维度 20 分，总分 100 分
3. 任何 CRITICAL 项失败 → 该维度 0 分
4. 总分 ≥ 80 → ready_to_submit: true
5. 总分 < 80 → 内部修正后重新生成

### 维度定义

| 维度 | 关键检查项 |
|:-----|:-----------|
| S1 结构 | TanStack Router 格式、无 default export |
| L1 布局 | SlideWrapper + 大边距 (px-16 lg:px-20) |
| V1 视觉 | 单一锚点、标题 text-4xl+ |
| C1 颜色 | 仅 Token Classes，无硬编码 |
| A1 动画 | 无循环动画，不超预算 |
```

### 6.3 qa_integration.py 修改要点

```python
from worker_self_eval import SelfEvalParser

async def generate_slide(self, slide_index: int, blueprint: dict) -> str:
    # 1. Worker 生成
    response = await self.call_worker(slide_index, blueprint)

    # 2. 解析自检结果 (新增)
    self_eval, code = SelfEvalParser.parse_response(response)

    if self_eval is None:
        # 旧格式响应，直接使用原有验证流程
        code = response
        self.metrics['legacy_format_count'] += 1
    else:
        # 新格式，检查自检是否通过
        is_valid, score, issues = SelfEvalParser.validate_self_eval(self_eval)
        if SelfEvalParser.should_accept(self_eval):
            self.metrics['self_eval_passed'] += 1
        else:
            self.metrics['self_eval_rejected'] += 1

    # 3. 最终验证 (原有流程)
    report = self.validator.validate(code, slide_index)
    # ... 后续逻辑不变
```

---

## 七、指标追踪

### 7.1 新增指标

| 指标名 | 说明 |
|:-------|:-----|
| `self_eval_passed` | Worker 自检通过数 |
| `self_eval_rejected` | Worker 自检失败数 |
| `legacy_format_count` | 旧格式响应数 (未使用新 JSON 格式) |
| `self_eval_vs_qa_match` | 自检结果与 QA 验证结果一致数 |

### 7.2 成功标准

| 指标 | 阈值 | 说明 |
|:-----|:-----|:-----|
| `self_eval_passed / total` | ≥ 80% | 自检通过率 |
| `self_eval_vs_qa_match / total` | ≥ 90% | 自检准确率 |
| 首次通过率提升 | ≥ 25pp | 相比当前 60% |

---

## 八、实施路线图

### Phase 1: 基础设施 (1天)

- [ ] 创建 `context/core/self_eval_schema.json`
- [ ] 创建 `scripts/worker_self_eval.py`
- [ ] 单元测试 SelfEvalParser

### Phase 2: Prompt 集成 (1天)

- [ ] 修改 `prompts/worker_a.md` 添加输出格式
- [ ] 修改 `scripts/context_assembly.py` 注入 schema
- [ ] 在 1 个 slide 上测试新格式

### Phase 3: 验证集成 (1天)

- [ ] 修改 `scripts/qa_integration.py` 集成解析
- [ ] 添加新指标追踪
- [ ] A/B 测试对比新旧流程

### Phase 4: 全量部署 (1天)

- [ ] 10 个 Worker 全部启用新格式
- [ ] 监控指标变化
- [ ] 根据数据调整评分阈值

---

## 附录

### A. 参考来源

本规范借鉴自 Claude Code 官方技能市场的 `ppt-creator` skill：

**关键借鉴点**：
1. 10维度 × 10分 = 100分评分系统
2. 通过阈值 ≥ 75分
3. 最多 2 轮迭代改进
4. 若仍不通过，交付并附改进路线图

**适配调整**：
- 简化为 5 维度 × 20 分（适合 Worker 快速自检）
- 通过阈值调整为 ≥ 80 分
- 最大自检轮数调整为 1 轮（快速失败原则）

### B. 与现有规范关系

| 规范 | 关系 |
|:-----|:-----|
| `hard_rules.md` | 本规范是其子集，提取为评分维度 |
| `qa_validation.py` | 本规范是其前置补充，不替代 |
| `worker_a.md` | 本规范修改其输出格式 |

---

*文档版本: v1.0*
*最后更新: 2025-01-02*
