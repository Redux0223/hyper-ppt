// ============================================================
// Hyper-PPT 数据类型定义
// 用于 AI 生成的 .data.ts 文件和布局文件之间的类型契约
// ============================================================

// ========== 基础类型 ==========

/**
 * 图表数据点
 * @example { name: '信号效率损失', value: 35, unit: '%' }
 */
export interface ChartDataPoint {
  name: string
  value: number
  unit?: string
}

/**
 * 指标/KPI 数据
 * @example { label: '效率提升', value: 85, unit: '%', change: 12, highlight: true }
 */
export interface MetricData {
  label: string
  value: number | string
  unit?: string
  /** 变化率，正数表示增长，负数表示下降 */
  change?: number
  /** 是否高亮显示 */
  highlight?: boolean
}

/**
 * 团队成员信息
 */
export interface TeamMember {
  name: string
  role: string
  description?: string
  /** Unsplash 头像搜索词 (必须英文) */
  avatarQuery?: string
}

/**
 * 路线图/时间线节点
 */
export interface RoadmapItem {
  /** 阶段标识，如 "Q1", "Phase 1", "2024" */
  phase: string
  title: string
  description?: string
  status?: 'completed' | 'current' | 'upcoming'
}

// ========== 图表配置 ==========

export type ChartType = 'bar' | 'line' | 'pie' | 'area' | 'radar' | 'funnel' | 'gauge' | 'progress' | 'composed'

/**
 * 图表渲染配置
 */
export interface ChartConfig {
  type: ChartType
  /** 单色图表的颜色 */
  color?: string
  /** 多色图表的颜色数组 */
  colors?: string[]
  /** 图表高度，默认 220 */
  height?: number
  /** 柱状图是否横向显示 */
  horizontal?: boolean
  /** 是否显示网格线 */
  showGrid?: boolean
  /** 是否显示坐标轴 */
  showAxis?: boolean
  /** 饼图内圆半径（用于环形图） */
  innerRadius?: number
}

// ========== 3D 模型配置 ==========

export type Model3DVariant = 'showcase' | 'exploded' | 'themed' | 'deco'
export type Model3DType = 'car' | 'macbook' | 'iphone' | 'watch' | 'drone' | 'robot'
export type Model3DTheme = 'ev-car' | 'tech-product' | 'smart-office' | 'industrial' | 'mobile-device'

/**
 * 3D 模型配置
 */
export interface Model3DConfig {
  variant: Model3DVariant
  model?: Model3DType
  theme?: Model3DTheme
  preset?: 'phone' | 'product' | 'gear'
  decoVariant?: 'floating-cubes' | 'rotating-ring' | 'pulse-sphere'
  color?: string
  autoRotate?: boolean
  autoExplode?: boolean
}

// ========== 图片配置 ==========

export type ImageVariant = 'background' | 'hero' | 'split' | 'card' | 'grid'

/**
 * 图片配置
 */
export interface ImageConfig {
  /** Unsplash 搜索词 (必须英文) */
  query: string
  variant?: ImageVariant
  /** 是否添加暗色遮罩 */
  overlay?: boolean
  /** 遮罩透明度 0-1 */
  overlayOpacity?: number
  /** split 布局时的图片位置 */
  position?: 'left' | 'right'
  /** hero 布局时的对齐方式 */
  align?: 'left' | 'center' | 'right'
}

// ========== 各类型幻灯片数据接口 ==========

/**
 * 封面页数据 (Slide 1)
 *
 * ## 编辑指南
 * - title: 主标题，建议 15 字以内，要有冲击力
 * - subtitle: 副标题，建议 25 字以内
 * - imageQuery: 背景图搜索词，必须英文
 */
export interface CoverSlideData {
  title: string
  subtitle: string
  /** Unsplash 背景图搜索词 */
  imageQuery?: string
  /** 遮罩透明度 0-1，默认 0.55 */
  overlayOpacity?: number
}

/**
 * 钩子页数据 (Slide 2)
 *
 * ## 编辑指南
 * - title: 主标题，表达核心观点
 * - mainMetric: 震撼性大数字，吸引注意力
 * - bullets: 支撑观点，最多 3 条
 */
export interface HookSlideData {
  title: string
  subtitle?: string
  /** 核心震撼数字 */
  mainMetric: MetricData
  bullets?: string[]
}

/**
 * 痛点分析页数据 (Slide 3)
 *
 * ## 编辑指南
 * - title: 结论性标题，不是问句
 * - chartData: 2-6 个数据点，用于柱状图
 * - bullets: 3-4 条痛点描述
 */
export interface ProblemSlideData {
  title: string
  subtitle?: string
  /** 图表数据，建议 2-6 个数据点 */
  chartData: ChartDataPoint[]
  /** 痛点要点列表，建议 3-4 条 */
  bullets: string[]
  chartConfig?: ChartConfig
}

/**
 * 洞察页数据 (Slide 4)
 *
 * ## 编辑指南
 * - title: 核心洞察结论
 * - metrics: 2-4 个关键指标
 * - bullets: 可选的补充说明
 */
export interface InsightSlideData {
  title: string
  subtitle?: string
  /** 关键指标，建议 2-4 个 */
  metrics: MetricData[]
  bullets?: string[]
  chartConfig?: ChartConfig
}

/**
 * 解决方案页数据 (Slide 5)
 *
 * ## 编辑指南
 * - title: 方案名称或核心价值主张
 * - bullets: 3-4 个解决方案要点
 * - imageQuery: 配图搜索词
 */
export interface SolutionSlideData {
  title: string
  subtitle?: string
  /** 解决方案要点，建议 3-4 条 */
  bullets: string[]
  /** Unsplash 配图搜索词 */
  imageQuery?: string
  /** 图片位置 */
  imagePosition?: 'left' | 'right'
}

/**
 * 产品展示页数据 (Slide 6)
 *
 * ## 编辑指南
 * - title: 产品名称
 * - features: 3-4 个核心功能/特性
 * - metrics: 可选的产品数据
 */
export interface ProductSlideData {
  title: string
  subtitle?: string
  /** 产品功能/特性列表 */
  features: string[]
  /** 产品相关数据 */
  metrics?: MetricData[]
  /** 3D 模型配置 */
  model3d?: Model3DConfig
  /** 产品图片 (如果不用 3D) */
  imageQuery?: string
}

/**
 * 数据证明页数据 (Slide 7)
 *
 * ## 编辑指南
 * - title: 成效/案例标题
 * - metrics: 3-4 个成效指标
 * - bullets: 可选的补充说明
 */
export interface ProofSlideData {
  title: string
  subtitle?: string
  /** 成效指标，建议 3-4 个 */
  metrics: MetricData[]
  bullets?: string[]
  chartConfig?: ChartConfig
}

/**
 * 路线图页数据 (Slide 8)
 *
 * ## 编辑指南
 * - title: 路线图标题
 * - items: 3-4 个阶段/里程碑
 */
export interface RoadmapSlideData {
  title: string
  subtitle?: string
  /** 路线图节点，建议 3-4 个 */
  items: RoadmapItem[]
}

/**
 * 团队介绍页数据 (Slide 9)
 *
 * ## 编辑指南
 * - title: 团队标题
 * - members: 2-4 个核心成员
 * - stats: 可选的团队数据
 */
export interface TeamSlideData {
  title: string
  subtitle?: string
  /** 团队成员，建议 2-4 人 */
  members: TeamMember[]
  /** 团队相关数据 */
  stats?: MetricData[]
}

/**
 * 行动号召页数据 (Slide 10)
 *
 * ## 编辑指南
 * - title: 号召性标题
 * - subtitle: 补充说明
 * - primaryButton: 主按钮文案
 * - mainMetric: 可选的强调数字
 */
export interface CTASlideData {
  title: string
  subtitle: string
  /** 主按钮文案 */
  primaryButton: string
  /** 次按钮文案 */
  secondaryButton?: string
  /** 强调数字 */
  mainMetric?: MetricData
  bullets?: string[]
  /** 联系方式 */
  contact?: {
    email?: string
    phone?: string
    wechatQr?: string
  }
}

// ========== 联合类型 ==========

/**
 * 所有幻灯片数据类型的联合
 */
export type SlideData =
  | CoverSlideData
  | HookSlideData
  | ProblemSlideData
  | InsightSlideData
  | SolutionSlideData
  | ProductSlideData
  | ProofSlideData
  | RoadmapSlideData
  | TeamSlideData
  | CTASlideData

// ========== 幻灯片类型枚举 ==========

export type SlideType =
  | 'cover'
  | 'hook'
  | 'problem'
  | 'insight'
  | 'solution'
  | 'product'
  | 'proof'
  | 'roadmap'
  | 'team'
  | 'cta'

// ========== 创意自由度 ==========

/**
 * AI 创意自由度等级
 * - high: 完全自由的布局创意，可突破常规
 * - medium: 从预设中选择，但可调整参数
 * - constrained: 严格遵循 layout_contract
 */
export type FreedomLevel = 'high' | 'medium' | 'constrained'

// ========== 类型映射工具 ==========

/**
 * 根据幻灯片类型获取对应的数据类型
 */
export interface SlideDataTypeMap {
  cover: CoverSlideData
  hook: HookSlideData
  problem: ProblemSlideData
  insight: InsightSlideData
  solution: SolutionSlideData
  product: ProductSlideData
  proof: ProofSlideData
  roadmap: RoadmapSlideData
  team: TeamSlideData
  cta: CTASlideData
}

/**
 * 获取指定幻灯片类型的数据类型
 * @example type Slide3Data = SlideDataFor<'problem'> // ProblemSlideData
 */
export type SlideDataFor<T extends SlideType> = SlideDataTypeMap[T]
