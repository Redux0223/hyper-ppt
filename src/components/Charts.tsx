import { motion } from 'framer-motion'
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ComposedChart,
  ScatterChart,
  Scatter,
  RadialBarChart,
  RadialBar,
  Treemap,
  FunnelChart,
  Funnel,
  LabelList,
} from 'recharts'

const CHART_COLORS: Record<string, string> = {
  blue: '#3b82f6',
  purple: '#9D00FF',
  gold: '#C9A227',
  green: '#22c55e',
  red: '#ef4444',
  orange: '#f97316',
  white: '#FFFFFF',
  gray: '#737373',
  teal: '#14b8a6',
}

// === IMPROVE_SPEC: Theme-aware chart colors ===
type ChartTheme = 'dark' | 'light'

const CHART_THEME_COLORS: Record<ChartTheme, {
  axis: string
  grid: string
  tooltipBg: string
  tooltipBorder: string
  tooltipText: string
}> = {
  dark: {
    axis: '#94a3b8',
    grid: '#334155',
    tooltipBg: '#1e293b',
    tooltipBorder: '#475569',
    tooltipText: '#f8fafc',
  },
  light: {
    axis: '#64748b',
    grid: '#e2e8f0',
    tooltipBg: '#ffffff',
    tooltipBorder: '#e2e8f0',
    tooltipText: '#1e293b',
  },
}

function getThemeColors(theme: ChartTheme = 'light') {
  return CHART_THEME_COLORS[theme]
}

// Helper to resolve color - accepts predefined key or hex color
function resolveColor(color: string): string {
  return CHART_COLORS[color] || color
}

interface ChartWrapperProps {
  children: React.ReactNode
  title?: string
  subtitle?: string
  delay?: number
  className?: string
  theme?: ChartTheme  // IMPROVE_SPEC: theme support
}

export function ChartWrapper({
  children,
  title,
  subtitle,
  delay = 0,
  className = '',
  theme = 'light',
}: ChartWrapperProps) {
  // IMPROVE_SPEC: Removed min-w-[400px] to prevent overflow in constrained layouts
  const titleColor = theme === 'dark' ? 'text-white' : 'text-slate-900'
  const subtitleColor = theme === 'dark' ? 'text-slate-400' : 'text-slate-500'
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
      className={`w-full ${className}`}
    >
      {(title || subtitle) && (
        <div className="mb-4">
          {title && <h3 className={`text-lg font-semibold ${titleColor}`}>{title}</h3>}
          {subtitle && <p className={`text-sm ${subtitleColor}`}>{subtitle}</p>}
        </div>
      )}
      {children}
    </motion.div>
  )
}

interface SimpleLineChartProps {
  data: Array<{ name: string; value: number; [key: string]: string | number }>
  dataKey?: string
  color?: string
  height?: number
  showGrid?: boolean
  showAxis?: boolean
  theme?: ChartTheme  // IMPROVE_SPEC: theme support
}

export function SimpleLineChart({
  data,
  dataKey = 'value',
  color = 'blue',
  height = 280,  // IMPROVE_SPEC: reduced default height
  showGrid = true,
  showAxis = true,
  theme = 'light',
}: SimpleLineChartProps) {
  const resolvedColor = resolveColor(color)
  const themeColors = getThemeColors(theme)
  
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data}>
        {showGrid && <CartesianGrid strokeDasharray="3 3" stroke={themeColors.grid} />}
        {showAxis && <XAxis dataKey="name" stroke={themeColors.axis} fontSize={12} />}
        {showAxis && <YAxis stroke={themeColors.axis} fontSize={12} />}
        <Tooltip
          contentStyle={{ 
            backgroundColor: themeColors.tooltipBg, 
            border: `1px solid ${themeColors.tooltipBorder}`,
            color: themeColors.tooltipText
          }}
          labelStyle={{ color: themeColors.tooltipText }}
        />
        <Line
          type="monotone"
          dataKey={dataKey}
          stroke={resolvedColor}
          strokeWidth={3}
          dot={{ fill: resolvedColor, strokeWidth: 0, r: 4 }}
          activeDot={{ r: 6, fill: resolvedColor }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}

interface SimpleBarChartProps {
  data: Array<{ name: string; value: number; [key: string]: string | number }>
  dataKey?: string
  color?: string
  height?: number
  horizontal?: boolean
  theme?: ChartTheme  // IMPROVE_SPEC: theme support
}

export function SimpleBarChart({
  data,
  dataKey = 'value',
  color = 'blue',
  height = 260,  // IMPROVE_SPEC: reduced default height
  horizontal = false,
  theme = 'light',
}: SimpleBarChartProps) {
  const resolvedColor = resolveColor(color)
  const themeColors = getThemeColors(theme)
  
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout={horizontal ? 'vertical' : 'horizontal'}>
        <CartesianGrid strokeDasharray="3 3" stroke={themeColors.grid} />
        {horizontal ? (
          <>
            <XAxis type="number" stroke={themeColors.axis} fontSize={12} />
            <YAxis dataKey="name" type="category" stroke={themeColors.axis} fontSize={12} width={100} />
          </>
        ) : (
          <>
            <XAxis dataKey="name" stroke={themeColors.axis} fontSize={12} />
            <YAxis stroke={themeColors.axis} fontSize={12} />
          </>
        )}
        <Tooltip
          contentStyle={{ 
            backgroundColor: themeColors.tooltipBg, 
            border: `1px solid ${themeColors.tooltipBorder}`,
            color: themeColors.tooltipText
          }}
          labelStyle={{ color: themeColors.tooltipText }}
        />
        <Bar dataKey={dataKey} fill={resolvedColor} radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

interface SimplePieChartProps {
  data: Array<{ name: string; value: number }>
  colors?: Array<string>
  height?: number
  innerRadius?: number
  showLabels?: boolean
}

export function SimplePieChart({
  data,
  colors = ['blue', 'green', 'gold', 'teal', 'orange'],
  height = 300,
  innerRadius = 0,
  showLabels = true,
}: SimplePieChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={innerRadius}
          outerRadius={height / 3}
          paddingAngle={2}
          dataKey="value"
          label={showLabels ? ({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%` : undefined}
          labelLine={showLabels}
        >
          {data.map((_, index) => (
            <Cell 
              key={`cell-${index}`} 
              fill={resolveColor(colors[index % colors.length])} 
            />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  )
}

interface SimpleAreaChartProps {
  data: Array<{ name: string; value: number; [key: string]: string | number }>
  dataKey?: string
  color?: string
  height?: number
  gradient?: boolean
  theme?: ChartTheme  // IMPROVE_SPEC: theme support
}

export function SimpleAreaChart({
  data,
  dataKey = 'value',
  color = 'blue',
  height = 280,  // IMPROVE_SPEC: reduced default height
  gradient = true,
  theme = 'light',
}: SimpleAreaChartProps) {
  const resolvedColor = resolveColor(color)
  const themeColors = getThemeColors(theme)
  const gradientId = `gradient-${color.replace('#', '')}`
  
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data}>
        {gradient && (
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={resolvedColor} stopOpacity={0.3} />
              <stop offset="95%" stopColor={resolvedColor} stopOpacity={0} />
            </linearGradient>
          </defs>
        )}
        <CartesianGrid strokeDasharray="3 3" stroke={themeColors.grid} />
        <XAxis dataKey="name" stroke={themeColors.axis} fontSize={12} />
        <YAxis stroke={themeColors.axis} fontSize={12} />
        <Tooltip
          contentStyle={{ 
            backgroundColor: themeColors.tooltipBg, 
            border: `1px solid ${themeColors.tooltipBorder}`,
            color: themeColors.tooltipText
          }}
          labelStyle={{ color: themeColors.tooltipText }}
        />
        <Area
          type="monotone"
          dataKey={dataKey}
          stroke={resolvedColor}
          strokeWidth={2}
          fill={gradient ? `url(#${gradientId})` : resolvedColor}
          fillOpacity={gradient ? 1 : 0.2}
        />
      </AreaChart>
    </ResponsiveContainer>
  )
}

interface MetricCardProps {
  label: string
  value: string | number
  change?: number
  icon?: React.ReactNode
  color?: string
  delay?: number
}

export function MetricCard({
  label,
  value,
  change,
  icon,
  color = 'blue',
  delay = 0,
}: MetricCardProps) {
  const resolvedColor = resolveColor(color)
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm"
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-slate-500 text-sm">{label}</span>
        {icon && <span style={{ color: resolvedColor }}>{icon}</span>}
      </div>
      <div className="text-3xl font-bold text-slate-900 mb-1">{value}</div>
      {change !== undefined && (
        <div className={`text-sm ${change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
          {change >= 0 ? '↑' : '↓'} {Math.abs(change)}%
        </div>
      )}
    </motion.div>
  )
}

// ============ NEW CHART TYPES ============

interface SimpleRadarChartProps {
  data: Array<{ subject: string; value: number; fullMark?: number }>
  color?: string
  height?: number
}

export function SimpleRadarChart({
  data,
  color = 'blue',
  height = 300,
}: SimpleRadarChartProps) {
  const resolvedColor = resolveColor(color)
  return (
    <div style={{ width: '100%', minWidth: 350, height }}>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="60%" data={data}>
          <PolarGrid stroke="#e2e8f0" />
          <PolarAngleAxis dataKey="subject" tick={{ fill: '#374151', fontSize: 13 }} />
          <PolarRadiusAxis tick={{ fill: '#94a3b8', fontSize: 10 }} angle={90} />
        <Radar
          name="Value"
          dataKey="value"
          stroke={resolvedColor}
          fill={resolvedColor}
          fillOpacity={0.3}
          strokeWidth={2}
        />
        <Tooltip
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  )
}

interface SimpleFunnelChartProps {
  data: Array<{ name: string; value: number }>
  colors?: Array<string>
  height?: number
}

export function SimpleFunnelChart({
  data,
  colors = ['blue', 'green', 'gold', 'orange', 'teal'],
  height = 300,
}: SimpleFunnelChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <FunnelChart>
        <Tooltip
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
        <Funnel
          dataKey="value"
          data={data}
          isAnimationActive
        >
          {data.map((_, index) => (
            <Cell key={`cell-${index}`} fill={resolveColor(colors[index % colors.length])} />
          ))}
          <LabelList position="center" fill="#fff" fontSize={14} fontWeight="bold" />
        </Funnel>
      </FunnelChart>
    </ResponsiveContainer>
  )
}

interface SimpleRadialBarChartProps {
  data: Array<{ name: string; value: number; fill?: string }>
  colors?: Array<string>
  height?: number
  innerRadius?: string
  outerRadius?: string
}

export function SimpleRadialBarChart({
  data,
  colors = ['blue', 'green', 'gold', 'orange'],
  height = 300,
  innerRadius = '30%',
  outerRadius = '100%',
}: SimpleRadialBarChartProps) {
  const coloredData = data.map((item, index) => ({
    ...item,
    fill: resolveColor(colors[index % colors.length]),
  }))

  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadialBarChart
        cx="50%"
        cy="50%"
        innerRadius={innerRadius}
        outerRadius={outerRadius}
        data={coloredData}
        startAngle={180}
        endAngle={0}
      >
        <RadialBar
          background
          dataKey="value"
          cornerRadius={10}
        />
        <Legend
          iconSize={10}
          layout="horizontal"
          verticalAlign="bottom"
        />
        <Tooltip
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
      </RadialBarChart>
    </ResponsiveContainer>
  )
}

interface SimpleScatterChartProps {
  data: Array<{ x: number; y: number; z?: number }>
  color?: string
  height?: number
  xLabel?: string
  yLabel?: string
}

export function SimpleScatterChart({
  data,
  color = 'blue',
  height = 300,
  xLabel = 'X',
  yLabel = 'Y',
}: SimpleScatterChartProps) {
  const resolvedColor = resolveColor(color)
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ScatterChart>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="x" name={xLabel} stroke="#64748b" fontSize={12} />
        <YAxis dataKey="y" name={yLabel} stroke="#64748b" fontSize={12} />
        <Tooltip
          cursor={{ strokeDasharray: '3 3' }}
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
        <Scatter name="Data" data={data} fill={resolvedColor} />
      </ScatterChart>
    </ResponsiveContainer>
  )
}

interface SimpleComposedChartProps {
  data: Array<{ name: string; bar: number; line: number }>
  barColor?: string
  lineColor?: string
  height?: number
}

export function SimpleComposedChart({
  data,
  barColor = 'blue',
  lineColor = 'gold',
  height = 300,
}: SimpleComposedChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ComposedChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
        <YAxis stroke="#64748b" fontSize={12} />
        <Tooltip
          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0' }}
        />
        <Legend />
        <Bar dataKey="bar" fill={resolveColor(barColor)} radius={[4, 4, 0, 0]} />
        <Line type="monotone" dataKey="line" stroke={resolveColor(lineColor)} strokeWidth={2} />
      </ComposedChart>
    </ResponsiveContainer>
  )
}

interface SimpleTreemapProps {
  data: Array<{ name: string; size: number; children?: Array<{ name: string; size: number }> }>
  colors?: Array<string>
  height?: number
}

export function SimpleTreemap({
  data,
  colors = ['blue', 'green', 'gold', 'orange', 'teal'],
  height = 300,
}: SimpleTreemapProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <Treemap
        data={data}
        dataKey="size"
        aspectRatio={4 / 3}
        stroke="#fff"
        fill={resolveColor(colors[0])}
      >
        {data.map((_, index) => (
          <Cell key={`cell-${index}`} fill={resolveColor(colors[index % colors.length])} />
        ))}
      </Treemap>
    </ResponsiveContainer>
  )
}

interface ProgressBarProps {
  value: number
  max?: number
  color?: string
  height?: number
  showLabel?: boolean
  label?: string
}

export function ProgressBar({
  value,
  max = 100,
  color = 'blue',
  height = 12,
  showLabel = true,
  label,
}: ProgressBarProps) {
  const percentage = Math.min((value / max) * 100, 100)
  const resolvedColor = resolveColor(color)
  
  return (
    <div className="w-full">
      {(showLabel || label) && (
        <div className="flex justify-between mb-2 text-sm">
          <span className="text-slate-600">{label}</span>
          <span className="text-slate-900 font-semibold">{percentage.toFixed(0)}%</span>
        </div>
      )}
      <div 
        className="w-full rounded-full bg-gray-200 overflow-hidden"
        style={{ height }}
      >
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 1, ease: [0.22, 1, 0.36, 1] }}
          className="h-full rounded-full"
          style={{ backgroundColor: resolvedColor }}
        />
      </div>
    </div>
  )
}

interface GaugeChartProps {
  value: number
  max?: number
  color?: string
  size?: number
  label?: string
}

export function GaugeChart({
  value,
  max = 100,
  color = 'blue',
  size = 200,
  label,
}: GaugeChartProps) {
  const resolvedColor = resolveColor(color)
  const percentage = Math.min((value / max) * 100, 100)
  const strokeWidth = size * 0.1
  const radius = (size - strokeWidth) / 2
  const circumference = radius * Math.PI
  const strokeDashoffset = circumference - (percentage / 100) * circumference

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size / 2 + 20} viewBox={`0 0 ${size} ${size / 2 + 20}`}>
        <path
          d={`M ${strokeWidth / 2} ${size / 2} A ${radius} ${radius} 0 0 1 ${size - strokeWidth / 2} ${size / 2}`}
          fill="none"
          stroke="#e2e8f0"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
        />
        <motion.path
          d={`M ${strokeWidth / 2} ${size / 2} A ${radius} ${radius} 0 0 1 ${size - strokeWidth / 2} ${size / 2}`}
          fill="none"
          stroke={resolvedColor}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset }}
          transition={{ duration: 1.5, ease: [0.22, 1, 0.36, 1] }}
        />
        <text
          x={size / 2}
          y={size / 2}
          textAnchor="middle"
          className="text-3xl font-bold fill-slate-900"
        >
          {value}
        </text>
      </svg>
      {label && <span className="text-slate-600 mt-2">{label}</span>}
    </div>
  )
}
