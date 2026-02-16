/**
 * GlowButton Component
 * HYPER-PPT 2.0
 *
 * Animated button with glowing hover effects
 * For CTA pages and interactive elements
 */

import { motion, HTMLMotionProps } from 'framer-motion'
import { ReactNode, forwardRef } from 'react'

export type GlowColor = 'blue' | 'emerald' | 'violet' | 'amber' | 'rose' | 'cyan'
export type ButtonSize = 'sm' | 'md' | 'lg' | 'xl'
export type ButtonVariant = 'solid' | 'outline' | 'ghost'

interface GlowButtonProps extends Omit<HTMLMotionProps<'button'>, 'children'> {
  children: ReactNode
  /** Glow color theme */
  glowColor?: GlowColor
  /** Button size */
  size?: ButtonSize
  /** Button variant style */
  variant?: ButtonVariant
  /** Enable pulse animation */
  pulse?: boolean
  /** Custom glow intensity (0-1) */
  glowIntensity?: number
  /** Icon to display before text */
  icon?: ReactNode
  /** Icon to display after text */
  iconAfter?: ReactNode
}

// Color configuration for glow effects
const glowColors: Record<GlowColor, { main: string; glow: string; hover: string }> = {
  blue: {
    main: '#60A5FA',
    glow: 'rgba(96, 165, 250, 0.4)',
    hover: 'rgba(96, 165, 250, 0.25)',
  },
  emerald: {
    main: '#34D399',
    glow: 'rgba(52, 211, 153, 0.4)',
    hover: 'rgba(52, 211, 153, 0.25)',
  },
  violet: {
    main: '#A78BFA',
    glow: 'rgba(167, 139, 250, 0.4)',
    hover: 'rgba(167, 139, 250, 0.25)',
  },
  amber: {
    main: '#FBBF24',
    glow: 'rgba(251, 191, 36, 0.4)',
    hover: 'rgba(251, 191, 36, 0.25)',
  },
  rose: {
    main: '#FB7185',
    glow: 'rgba(251, 113, 133, 0.4)',
    hover: 'rgba(251, 113, 133, 0.25)',
  },
  cyan: {
    main: '#22D3EE',
    glow: 'rgba(34, 211, 238, 0.4)',
    hover: 'rgba(34, 211, 238, 0.25)',
  },
}

// Size configuration
const sizes: Record<ButtonSize, { padding: string; fontSize: string; height: string }> = {
  sm: { padding: '0.5rem 1rem', fontSize: '0.875rem', height: '2rem' },
  md: { padding: '0.75rem 1.5rem', fontSize: '1rem', height: '2.5rem' },
  lg: { padding: '1rem 2rem', fontSize: '1.125rem', height: '3rem' },
  xl: { padding: '1.25rem 2.5rem', fontSize: '1.25rem', height: '3.5rem' },
}

export const GlowButton = forwardRef<HTMLButtonElement, GlowButtonProps>(
  (
    {
      children,
      glowColor = 'blue',
      size = 'md',
      variant = 'solid',
      pulse = false,
      glowIntensity = 0.4,
      icon,
      iconAfter,
      className = '',
      style,
      ...props
    },
    ref
  ) => {
    const colors = glowColors[glowColor]
    const sizeConfig = sizes[size]

    // Base styles
    const baseStyles: React.CSSProperties = {
      padding: sizeConfig.padding,
      fontSize: sizeConfig.fontSize,
      minHeight: sizeConfig.height,
      borderRadius: '0.75rem',
      fontWeight: 600,
      cursor: 'pointer',
      display: 'inline-flex',
      alignItems: 'center',
      justifyContent: 'center',
      gap: '0.5rem',
      transition: 'all 0.2s ease',
      border: 'none',
      outline: 'none',
      ...style,
    }

    // Variant-specific styles
    const variantStyles: Record<ButtonVariant, React.CSSProperties> = {
      solid: {
        backgroundColor: colors.main,
        color: '#09090B',
      },
      outline: {
        backgroundColor: 'transparent',
        color: colors.main,
        border: `2px solid ${colors.main}`,
      },
      ghost: {
        backgroundColor: 'transparent',
        color: colors.main,
      },
    }

    // Animation variants
    const buttonVariants = {
      rest: {
        scale: 1,
        boxShadow: variant === 'solid'
          ? `0 0 0 rgba(0, 0, 0, 0)`
          : 'none',
      },
      hover: {
        scale: 1.02,
        boxShadow: `0 0 30px ${colors.hover}, 0 0 60px ${colors.glow.replace('0.4', String(glowIntensity * 0.5))}`,
      },
      tap: {
        scale: 0.98,
      },
    }

    // Pulse animation for the glow ring
    const pulseVariants = {
      animate: pulse
        ? {
            boxShadow: [
              `0 0 20px ${colors.glow.replace('0.4', '0.2')}`,
              `0 0 40px ${colors.glow.replace('0.4', '0.4')}`,
              `0 0 20px ${colors.glow.replace('0.4', '0.2')}`,
            ],
          }
        : {},
    }

    return (
      <motion.button
        ref={ref}
        className={`glow-button ${className}`}
        style={{ ...baseStyles, ...variantStyles[variant] }}
        variants={buttonVariants}
        initial="rest"
        whileHover="hover"
        whileTap="tap"
        animate={pulse ? 'animate' : 'rest'}
        transition={{
          type: 'spring',
          stiffness: 400,
          damping: 17,
          ...(pulse && {
            boxShadow: {
              duration: 2,
              repeat: Infinity,
              ease: 'easeInOut',
            },
          }),
        }}
        {...pulseVariants}
        {...props}
      >
        {icon && <span className="button-icon">{icon}</span>}
        <span>{children}</span>
        {iconAfter && <span className="button-icon-after">{iconAfter}</span>}
      </motion.button>
    )
  }
)

GlowButton.displayName = 'GlowButton'

/**
 * Magnetic Button - follows cursor on hover
 */
interface MagneticButtonProps extends GlowButtonProps {
  magnetStrength?: number
}

export function MagneticButton({
  magnetStrength = 0.3,
  ...props
}: MagneticButtonProps) {
  const handleMouseMove = (e: React.MouseEvent<HTMLButtonElement>) => {
    const button = e.currentTarget
    const rect = button.getBoundingClientRect()
    const x = (e.clientX - rect.left - rect.width / 2) * magnetStrength
    const y = (e.clientY - rect.top - rect.height / 2) * magnetStrength
    button.style.transform = `translate(${x}px, ${y}px)`
  }

  const handleMouseLeave = (e: React.MouseEvent<HTMLButtonElement>) => {
    e.currentTarget.style.transform = 'translate(0, 0)'
  }

  return (
    <GlowButton
      {...props}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      style={{
        ...props.style,
        transition: 'transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease',
      }}
    />
  )
}
