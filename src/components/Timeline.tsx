/**
 * Timeline Component
 * HYPER-PPT 2.0
 *
 * Animated timeline for roadmap slides
 * Supports horizontal and vertical layouts
 */

import { motion, Variants } from 'framer-motion'
import { ReactNode } from 'react'

export interface TimelineItem {
  /** Phase identifier (e.g., "Q1", "Phase 1", "2024") */
  phase: string
  /** Main title */
  title: string
  /** Optional description */
  description?: string
  /** Status of this phase */
  status?: 'completed' | 'current' | 'upcoming'
  /** Optional icon */
  icon?: ReactNode
}

interface TimelineProps {
  /** Timeline items */
  items: TimelineItem[]
  /** Layout direction */
  direction?: 'horizontal' | 'vertical'
  /** Accent color */
  accentColor?: string
  /** Enable entrance animation */
  animated?: boolean
  /** Stagger delay between items */
  stagger?: number
  /** Additional className */
  className?: string
}

// Animation variants
const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.15,
      delayChildren: 0.1,
    },
  },
}

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const lineVariants: Variants = {
  hidden: { scaleX: 0 },
  visible: {
    scaleX: 1,
    transition: {
      duration: 0.8,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const dotVariants: Variants = {
  hidden: { scale: 0, opacity: 0 },
  visible: {
    scale: 1,
    opacity: 1,
    transition: {
      type: 'spring',
      stiffness: 300,
      damping: 20,
    },
  },
}

export function Timeline({
  items,
  direction = 'horizontal',
  accentColor = '#60A5FA',
  animated = true,
  stagger = 0.15,
  className = '',
}: TimelineProps) {
  const isHorizontal = direction === 'horizontal'

  // Status-based colors
  const getStatusColor = (status?: TimelineItem['status']) => {
    switch (status) {
      case 'completed':
        return accentColor
      case 'current':
        return accentColor
      case 'upcoming':
        return 'rgba(255, 255, 255, 0.3)'
      default:
        return accentColor
    }
  }

  const getStatusBg = (status?: TimelineItem['status']) => {
    switch (status) {
      case 'completed':
        return accentColor
      case 'current':
        return 'transparent'
      case 'upcoming':
        return 'transparent'
      default:
        return accentColor
    }
  }

  const MotionWrapper = animated ? motion.div : 'div' as any

  return (
    <MotionWrapper
      className={`timeline ${className}`}
      variants={containerVariants}
      initial={animated ? 'hidden' : undefined}
      animate={animated ? 'visible' : undefined}
      style={{
        display: 'flex',
        flexDirection: isHorizontal ? 'row' : 'column',
        alignItems: isHorizontal ? 'flex-start' : 'stretch',
        gap: isHorizontal ? '0' : '2rem',
        width: '100%',
        position: 'relative',
      }}
    >
      {items.map((item, index) => (
        <motion.div
          key={item.phase}
          className="timeline-item"
          variants={itemVariants}
          style={{
            flex: isHorizontal ? 1 : 'none',
            display: 'flex',
            flexDirection: isHorizontal ? 'column' : 'row',
            alignItems: isHorizontal ? 'center' : 'flex-start',
            position: 'relative',
            gap: isHorizontal ? '1rem' : '1.5rem',
          }}
        >
          {/* Connector line (except for last item) */}
          {index < items.length - 1 && (
            <motion.div
              variants={lineVariants}
              style={{
                position: 'absolute',
                backgroundColor: 'rgba(255, 255, 255, 0.2)',
                ...(isHorizontal
                  ? {
                      top: '12px',
                      left: '50%',
                      right: '-50%',
                      height: '2px',
                      transformOrigin: 'left',
                    }
                  : {
                      top: '24px',
                      left: '11px',
                      width: '2px',
                      height: 'calc(100% + 2rem)',
                      transformOrigin: 'top',
                    }),
              }}
            />
          )}

          {/* Dot indicator */}
          <motion.div
            variants={dotVariants}
            style={{
              width: '24px',
              height: '24px',
              borderRadius: '50%',
              backgroundColor: getStatusBg(item.status),
              border: `3px solid ${getStatusColor(item.status)}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              zIndex: 2,
              boxShadow: item.status === 'current'
                ? `0 0 20px ${accentColor}40`
                : 'none',
            }}
          >
            {item.status === 'completed' && (
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
                <path
                  d="M2 6L5 9L10 3"
                  stroke="#09090B"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            )}
            {item.icon && item.status !== 'completed' && item.icon}
          </motion.div>

          {/* Content */}
          <div
            style={{
              textAlign: isHorizontal ? 'center' : 'left',
              flex: 1,
            }}
          >
            {/* Phase label */}
            <motion.span
              style={{
                display: 'block',
                fontSize: '0.75rem',
                fontWeight: 600,
                textTransform: 'uppercase',
                letterSpacing: '0.1em',
                color: getStatusColor(item.status),
                marginBottom: '0.25rem',
              }}
            >
              {item.phase}
            </motion.span>

            {/* Title */}
            <motion.h4
              style={{
                fontSize: '1.125rem',
                fontWeight: 600,
                color: item.status === 'upcoming' ? 'rgba(255, 255, 255, 0.5)' : '#FAFAFA',
                marginBottom: item.description ? '0.5rem' : 0,
              }}
            >
              {item.title}
            </motion.h4>

            {/* Description */}
            {item.description && (
              <motion.p
                style={{
                  fontSize: '0.875rem',
                  color: item.status === 'upcoming' ? 'rgba(255, 255, 255, 0.3)' : 'rgba(255, 255, 255, 0.6)',
                  lineHeight: 1.5,
                }}
              >
                {item.description}
              </motion.p>
            )}
          </div>
        </motion.div>
      ))}
    </MotionWrapper>
  )
}

/**
 * Simple Timeline Dots
 * Minimalist horizontal timeline with just dots and labels
 */
interface TimelineDotsProps {
  items: Array<{ label: string; active?: boolean }>
  accentColor?: string
  className?: string
}

export function TimelineDots({
  items,
  accentColor = '#60A5FA',
  className = '',
}: TimelineDotsProps) {
  return (
    <div
      className={className}
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        width: '100%',
        position: 'relative',
      }}
    >
      {/* Connector line */}
      <div
        style={{
          position: 'absolute',
          top: '50%',
          left: '5%',
          right: '5%',
          height: '2px',
          backgroundColor: 'rgba(255, 255, 255, 0.2)',
          transform: 'translateY(-50%)',
        }}
      />

      {items.map((item, index) => (
        <motion.div
          key={index}
          initial={{ scale: 0, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ delay: index * 0.1, type: 'spring', stiffness: 300 }}
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.5rem',
            zIndex: 2,
          }}
        >
          <div
            style={{
              width: item.active ? '16px' : '12px',
              height: item.active ? '16px' : '12px',
              borderRadius: '50%',
              backgroundColor: item.active ? accentColor : 'rgba(255, 255, 255, 0.3)',
              boxShadow: item.active ? `0 0 15px ${accentColor}` : 'none',
              transition: 'all 0.3s ease',
            }}
          />
          <span
            style={{
              fontSize: '0.75rem',
              color: item.active ? '#FAFAFA' : 'rgba(255, 255, 255, 0.5)',
              fontWeight: item.active ? 600 : 400,
            }}
          >
            {item.label}
          </span>
        </motion.div>
      ))}
    </div>
  )
}
