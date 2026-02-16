/**
 * GlassChartContainer Component
 * HYPER-PPT 2.0
 *
 * Glassmorphism container for charts
 * Provides consistent styling with frosted glass effect
 */

import { motion, Variants } from 'framer-motion'
import { ReactNode } from 'react'

interface GlassChartContainerProps {
  /** Chart content */
  children: ReactNode
  /** Chart title */
  title?: string
  /** Chart subtitle or description */
  subtitle?: string
  /** Container width */
  width?: string | number
  /** Container height */
  height?: string | number
  /** Accent color for decorative elements */
  accentColor?: string
  /** Enable entrance animation */
  animated?: boolean
  /** Animation delay */
  delay?: number
  /** Additional className */
  className?: string
  /** Show decorative accent line */
  showAccentLine?: boolean
  /** Theme variant */
  variant?: 'dark' | 'light'
}

// Animation variants
const containerVariants: Variants = {
  hidden: {
    opacity: 0,
    y: 20,
    scale: 0.98,
  },
  visible: {
    opacity: 1,
    y: 0,
    scale: 1,
    transition: {
      duration: 0.6,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const lineVariants: Variants = {
  hidden: { scaleX: 0 },
  visible: {
    scaleX: 1,
    transition: {
      delay: 0.3,
      duration: 0.6,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

export function GlassChartContainer({
  children,
  title,
  subtitle,
  width = '100%',
  height = 'auto',
  accentColor = '#60A5FA',
  animated = true,
  delay = 0,
  className = '',
  showAccentLine = true,
  variant = 'dark',
}: GlassChartContainerProps) {
  const isDark = variant === 'dark'

  const containerStyle: React.CSSProperties = {
    width: typeof width === 'number' ? `${width}px` : width,
    height: typeof height === 'number' ? `${height}px` : height,
    background: isDark
      ? 'rgba(255, 255, 255, 0.05)'
      : 'rgba(0, 0, 0, 0.03)',
    backdropFilter: 'blur(12px)',
    WebkitBackdropFilter: 'blur(12px)',
    border: `1px solid ${isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.08)'}`,
    borderRadius: '1.25rem',
    padding: '1.5rem',
    position: 'relative',
    overflow: 'hidden',
  }

  const MotionContainer = animated ? motion.div : 'div' as any

  return (
    <MotionContainer
      className={`glass-chart-container ${className}`}
      style={containerStyle}
      variants={containerVariants}
      initial={animated ? 'hidden' : undefined}
      animate={animated ? 'visible' : undefined}
      transition={{ delay }}
    >
      {/* Decorative accent line */}
      {showAccentLine && (
        <motion.div
          variants={lineVariants}
          initial={animated ? 'hidden' : undefined}
          animate={animated ? 'visible' : undefined}
          style={{
            position: 'absolute',
            top: 0,
            left: '1.5rem',
            right: '1.5rem',
            height: '2px',
            background: `linear-gradient(90deg, transparent, ${accentColor}, transparent)`,
            transformOrigin: 'left',
          }}
        />
      )}

      {/* Header section */}
      {(title || subtitle) && (
        <div style={{ marginBottom: '1.25rem' }}>
          {title && (
            <h3
              style={{
                fontSize: '1rem',
                fontWeight: 600,
                color: isDark ? '#FAFAFA' : '#09090B',
                marginBottom: subtitle ? '0.25rem' : 0,
              }}
            >
              {title}
            </h3>
          )}
          {subtitle && (
            <p
              style={{
                fontSize: '0.875rem',
                color: isDark ? 'rgba(255, 255, 255, 0.6)' : 'rgba(0, 0, 0, 0.5)',
              }}
            >
              {subtitle}
            </p>
          )}
        </div>
      )}

      {/* Chart content */}
      <div style={{ width: '100%', height: title || subtitle ? 'calc(100% - 3rem)' : '100%' }}>
        {children}
      </div>

      {/* Subtle gradient overlay for depth */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(ellipse at 50% 0%, ${accentColor}05, transparent 60%)`,
          pointerEvents: 'none',
        }}
      />
    </MotionContainer>
  )
}

/**
 * MetricGlassCard
 * Glass card specifically for displaying KPIs/metrics
 */
interface MetricGlassCardProps {
  /** Metric value */
  value: string | number
  /** Metric label */
  label: string
  /** Optional change indicator */
  change?: number
  /** Unit for the value */
  unit?: string
  /** Accent color */
  accentColor?: string
  /** Size variant */
  size?: 'sm' | 'md' | 'lg'
  /** Animation delay */
  delay?: number
  className?: string
}

const metricSizes = {
  sm: { value: '1.5rem', label: '0.75rem', padding: '1rem' },
  md: { value: '2rem', label: '0.875rem', padding: '1.25rem' },
  lg: { value: '2.5rem', label: '1rem', padding: '1.5rem' },
}

export function MetricGlassCard({
  value,
  label,
  change,
  unit,
  accentColor = '#60A5FA',
  size = 'md',
  delay = 0,
  className = '',
}: MetricGlassCardProps) {
  const sizeConfig = metricSizes[size]
  const isPositive = change !== undefined && change >= 0

  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ delay, duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      whileHover={{
        y: -4,
        boxShadow: '0 15px 30px rgba(0, 0, 0, 0.15)',
      }}
      style={{
        background: 'rgba(255, 255, 255, 0.05)',
        backdropFilter: 'blur(12px)',
        WebkitBackdropFilter: 'blur(12px)',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        borderRadius: '1rem',
        padding: sizeConfig.padding,
        position: 'relative',
        overflow: 'hidden',
        cursor: 'default',
      }}
    >
      {/* Accent border glow */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: sizeConfig.padding,
          right: sizeConfig.padding,
          height: '2px',
          background: accentColor,
          boxShadow: `0 0 10px ${accentColor}`,
        }}
      />

      {/* Value */}
      <div
        style={{
          fontSize: sizeConfig.value,
          fontWeight: 700,
          color: '#FAFAFA',
          lineHeight: 1.2,
          marginBottom: '0.25rem',
          display: 'flex',
          alignItems: 'baseline',
          gap: '0.25rem',
        }}
      >
        <span>{value}</span>
        {unit && (
          <span
            style={{
              fontSize: '0.6em',
              color: 'rgba(255, 255, 255, 0.6)',
              fontWeight: 500,
            }}
          >
            {unit}
          </span>
        )}
      </div>

      {/* Label and change */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '0.5rem',
        }}
      >
        <span
          style={{
            fontSize: sizeConfig.label,
            color: 'rgba(255, 255, 255, 0.6)',
            textTransform: 'uppercase',
            letterSpacing: '0.05em',
          }}
        >
          {label}
        </span>

        {change !== undefined && (
          <span
            style={{
              fontSize: '0.75rem',
              fontWeight: 600,
              color: isPositive ? '#34D399' : '#FB7185',
              display: 'flex',
              alignItems: 'center',
              gap: '0.125rem',
            }}
          >
            <span>{isPositive ? '↑' : '↓'}</span>
            <span>{Math.abs(change)}%</span>
          </span>
        )}
      </div>
    </motion.div>
  )
}

/**
 * GlassCardGrid
 * Grid layout for glass cards
 */
interface GlassCardGridProps {
  children: ReactNode
  columns?: 2 | 3 | 4
  gap?: string
  className?: string
}

export function GlassCardGrid({
  children,
  columns = 3,
  gap = '1.5rem',
  className = '',
}: GlassCardGridProps) {
  return (
    <motion.div
      className={className}
      initial="hidden"
      animate="visible"
      variants={{
        visible: {
          transition: {
            staggerChildren: 0.1,
          },
        },
      }}
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${columns}, 1fr)`,
        gap,
      }}
    >
      {children}
    </motion.div>
  )
}
