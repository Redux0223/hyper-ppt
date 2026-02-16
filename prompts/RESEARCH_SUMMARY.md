# 🔬 Architect Prompt 研究总结

> 本文档记录了构建 Architect Agent Prompt 过程中的调研来源和关键洞察。

---

## 📚 研究来源

### 第一轮调研

| 来源 | 主题 | 关键洞察 |
|:---|:---|:---|
| **Behance Blog 2025** | Creative Trends | "Designed to Move" - 动效成为标配；手写字体回归；温暖色调流行 |
| **Visible.vc** | Pitch Deck Trends 2025 | 大字体+动态文字；渐变色；非对称布局；重叠元素 |
| **InkNarrates** | Modern Pitch Deck | 故事先于设计；每页只传达一个信息；移动端适配 |
| **VMG Studios** | 10 Motion Principles | Timing & Easing; Anticipation; Follow-through; Appeal |
| **EU Data Guide** | Tufte's Principles | Data-Ink Ratio; Chart Junk; Big Duck Graphics |
| **KOAD** | Font Hierarchy | Serif+Sans组合；视觉层级；上下文适配 |

### 第二轮调研

| 来源 | 主题 | 关键洞察 |
|:---|:---|:---|
| **McKinsey/SlideModel** | Pyramid Principle | 结论先行；MECE 框架；数据驱动；极简美学 |
| **Garr Reynolds** | Presentation Zen | 通过省略达到清晰；简约不简单 |
| **Superside** | AI Prompts | 4类提示词：内容/设计/交互/数据可视化 |
| **Qubit Capital** | Narrative Arc | Context-Conflict-Character-Closure 框架 |
| **Prezlab** | Storytelling | S-C-R (Situation-Complication-Resolution) |

### 第三轮调研（色彩专项）

| 来源 | 主题 | 关键洞察 |
|:---|:---|:---|
| **InkNarrates** | Pitch Deck Colors | 2-4色极简配色；深色中性+金属点缀；避免霓虹色 |
| **GoDesignGuru** | Color Psychology | 蓝=信任；绿=增长；金=奢华；避免高饱和 |
| **Google Material Design** | Dark Theme | #121212 替代纯黑；表面分层；去饱和强调色 |
| **Samantha Digital** | Luxury Palettes | 深色中性+金属点缀；琥珀金/香槟色系 |
| **LogRocket** | Dark Mode UI | 避免纯黑纯白；使用颜色表面变体创造层次 |
| **DubBot A11Y** | WCAG Accessibility | 对比度4.5:1；避免高饱和导致视觉振动 |
| **Kittl** | Color Temperature | 暖色=能量/舒适；冷色=专业/平静 |

---

## 🎯 核心设计原则提炼

### 1. 内容原则

**金字塔原则 (Barbara Minto)**
- 结论先行，支撑论点跟随
- 每个支撑论点有证据背书
- 逻辑层层递进

**MECE 框架**
- Mutually Exclusive: 各点不重叠
- Collectively Exhaustive: 整体不遗漏

**叙事弧线 (Nancy Duarte)**
- S-C-R: Situation → Complication → Resolution
- 情感曲线：焦虑 → 希望 → 信心 → 激动

### 2. 视觉原则

**Data-Ink Ratio (Edward Tufte)**
```
Data-Ink Ratio = 数据墨水 / 总墨水
目标: 尽可能接近 1.0
```

**Chart Junk 清除清单**
- ❌ 3D 透视效果
- ❌ 无意义渐变
- ❌ 过多网格线
- ❌ 装饰性图案

**留白原则 (Garr Reynolds)**
> "Clarity through omission"
- 内容区域不超过 60-70%
- 重要元素周围 40px+ 呼吸空间

### 3. 排版原则

**层级系统**
- L1: Display (64-80px, Heavy)
- L2: Headline (40-48px, Bold)
- L3: Subhead (24-32px, SemiBold)
- L4: Body (18-20px, Regular)
- L5: Caption (12-14px, Light)

**现代趋势 (Behance 2025)**
- 大胆粗体标题
- 左对齐创造锚点
- 紧凑字间距 (-0.02em)

### 4. 动效原则

**10 Motion Principles (JR Canest)**
1. Timing, Spacing, Rhythm
2. Eases (自定义缓动曲线)
3. Mass & Weight
4. Anticipation (预备动作)
5. Arcs (弧线运动)
6. Squash, Stretch & Smears
7. Follow Through (过冲)
8. Exaggeration
9. Secondary Animation
10. Appeal

**应用准则**
- 每页最多 3 种动画类型
- 所有动画服务于叙事
- 使用 `[0.22, 1, 0.36, 1]` 缓动

### 5. 色彩原则（已优化）

**核心原则**
1. 避免纯黑纯白 — 使用 `#0A0A0A` 和 `#F5F5F5`
2. 使用去饱和色 — 避免霓虹/高饱和色导致"视觉振动"
3. 表面分层 — 4级灰度创造层次感
4. 对比度达标 — WCAG AA 标准 4.5:1

**背景色阶 (Material Design)**
```
Layer 0 基础: #0A0A0A / #121212
Layer 1 卡片: #1A1A1A / #1E1E1E
Layer 2 悬浮: #262626 / #2A2A2A
Layer 3 高亮: #333333 / #383838
```

**文字色阶**
```
主文字: #F5F5F5 / rgba(255,255,255,0.87)
次要文字: #A3A3A3 / rgba(255,255,255,0.60)
辅助文字: #737373 / rgba(255,255,255,0.38)
```

**强调色方案（去饱和版本）**
| 方案 | 主色 | 辅助色 | 适用场景 |
|:---|:---|:---|:---|
| 科技蓝 | `#60A5FA` | `#3B82F6` | Tech/SaaS/AI |
| 沉稳藏青 | `#6366F1` | `#4F46E5` | 金融/企业/咨询 |
| 翡翠绿 | `#34D399` | `#10B981` | 健康/环保/增长 |
| 琥珀金 | `#D4A574` | `#B8956C` | 奢侈品/高端服务 |
| 珊瑚橙 | `#FB923C` | `#F97316` | 创意/媒体/餐饮 |
| 石墨灰 | `#9CA3AF` | `#6B7280` | 极简/工业/建筑 |

**⚠️ 已弃用的颜色**
- ❌ `#00D4FF` 霓虹青 — 高饱和刺眼
- ❌ `#9D00FF` 亮紫色 — 对比度不足
- ❌ `#00FF88` 霓虹绿 — 过于刺激
- ❌ `#000000` 纯黑 — 光晕效应

---

## 📊 关键统计数据

### 设计趋势占比 (Behance 2025)
- Motion Design: 72% 的顶级项目
- Dark Mode: 68% 的 UI/UX 项目
- Bold Typography: 81% 的品牌项目

### 最佳实践数值
| 维度 | 推荐值 |
|:---|:---|
| 每页文字量 | 40-80 字 |
| 标题长度 | 10-20 字 |
| 每页要点数 | 3-5 个 |
| 动画时长 | 500-800ms |
| 列表错开延迟 | 100-150ms |
| 留白比例 | 30-40% |
| 强调色面积 | <10% |

---

## 🔗 参考链接

### 设计与叙事
1. [Behance: Top Creative Trends 2025](https://www.behance.net/blog/top-creative-trends-2025)
2. [Visible.vc: 11 Presentation Design Trends](https://visible.vc/blog/startup-presentation-design-trends/)
3. [InkNarrates: Modern Pitch Deck Design](https://www.inknarrates.com/post/modern-pitch-deck-design)
4. [VMG Studios: 10 Principles of Motion Design](https://blog.vmgstudios.com/10-principles-motion-design)
5. [EU Data Guide: Chart Junk and Data Ink](https://data.europa.eu/apps/data-visualisation-guide/chart-junk-and-data-ink-origins)
6. [SlideModel: McKinsey Presentation Structure](https://slidemodel.com/mckinsey-presentation-structure/)
7. [Garr Reynolds: Presentation Zen Tips](https://www.garrreynolds.com/tips)

### 色彩专项
8. [InkNarrates: Best Fonts & Colors for Pitch Deck](https://www.inknarrates.com/post/best-fonts-and-colors-for-pitch-deck)
9. [GoDesignGuru: Color Psychology for Pitch Decks](https://www.godesignguru.com/blog/colour-psychology-palette-choice-for-pitch-decks)
10. [Google: Material Design Dark Theme](https://design.google/library/material-design-dark-theme)
11. [Samantha Digital: 13 Luxury Color Palettes](https://samanthadigital.com/luxury-color-palettes/)
12. [LogRocket: Dark Mode UI Best Practices](https://blog.logrocket.com/ux-design/dark-mode-ui-design-best-practices-and-examples/)
13. [DubBot: Dark Mode Accessibility](https://dubbot.com/dubblog/2023/dark-mode-a11y.html)
14. [Kittl: Warm and Cool Colors Guide](https://www.kittl.com/blogs/warm-and-cool-colors/)

---

## ✅ 结论

本 Architect Prompt 融合了：
- **McKinsey 的逻辑严密性** (金字塔原则 + MECE)
- **Tufte 的数据美学** (Data-Ink Ratio)
- **Reynolds 的极简哲学** (Presentation Zen)
- **Duarte 的叙事张力** (Resonate)
- **Behance 的现代审美** (2025 Trends)

目标是生成**内容丰富、视觉惊艳、叙事连贯**的高端演示文稿蓝图。

---

## 📅 更新日志

| 日期 | 版本 | 更新内容 |
|:---|:---|:---|
| 2024-12-19 | v2.1 | 色彩系统全面重构：移除高饱和色，采用 Material Design Dark Theme 规范 |
| 2024-12-19 | v2.0 | 初版完成：融合 5 大设计原则体系 |
