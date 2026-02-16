/**
 * MeshGradientBg Component
 * HYPER-PPT 2.0
 *
 * Animated mesh gradient backgrounds
 * 2025 trend: organic, flowing color transitions
 */

import { motion } from 'framer-motion'
import { ReactNode, useMemo } from 'react'
import { useColors } from '../theme'

export type MeshPreset = 'aurora' | 'sunset' | 'ocean' | 'forest' | 'cosmic' | 'custom'

interface MeshGradientBgProps {
  /** Preset color scheme */
  preset?: MeshPreset
  /** Custom colors (for preset='custom') */
  colors?: [string, string, string]
  /** Enable animation */
  animated?: boolean
  /** Animation duration in seconds */
  duration?: number
  /** Children to render on top */
  children?: ReactNode
  /** Additional className */
  className?: string
  /** Overlay opacity for text readability */
  overlayOpacity?: number
}

// Preset color configurations
const presets: Record<MeshPreset, [string, string, string]> = {
  aurora: ['hsla(200, 80%, 60%, 0.15)', 'hsla(280, 60%, 55%, 0.12)', 'hsla(140, 70%, 50%, 0.08)'],
  sunset: ['hsla(30, 80%, 60%, 0.18)', 'hsla(350, 70%, 55%, 0.15)', 'hsla(45, 80%, 50%, 0.10)'],
  ocean: ['hsla(200, 90%, 55%, 0.18)', 'hsla(220, 70%, 50%, 0.12)', 'hsla(180, 70%, 45%, 0.08)'],
  forest: ['hsla(140, 70%, 45%, 0.15)', 'hsla(160, 60%, 40%, 0.12)', 'hsla(180, 50%, 35%, 0.08)'],
  cosmic: ['hsla(260, 80%, 60%, 0.18)', 'hsla(300, 70%, 55%, 0.12)', 'hsla(220, 60%, 50%, 0.08)'],
  custom: ['hsla(220, 80%, 60%, 0.15)', 'hsla(280, 50%, 50%, 0.10)', 'hsla(30, 70%, 50%, 0.08)'],
}

export function MeshGradientBg({
  preset = 'aurora',
  colors,
  animated = true,
  duration = 20,
  children,
  className = '',
  overlayOpacity = 0,
}: MeshGradientBgProps) {
  // Get theme colors for background
  const themeColors = useColors()
  const bgBase = themeColors.bg.base

  // Get colors based on preset or custom
  const gradientColors = useMemo(() => {
    if (preset === 'custom' && colors) {
      return colors
    }
    return presets[preset]
  }, [preset, colors])

  // Generate gradient positions for animation
  const positions = useMemo(() => [
    { x1: '40%', y1: '20%', x2: '80%', y2: '0%', x3: '0%', y3: '100%' },
    { x1: '60%', y1: '40%', x2: '20%', y2: '60%', x3: '80%', y3: '20%' },
    { x1: '40%', y1: '20%', x2: '80%', y2: '0%', x3: '0%', y3: '100%' },
  ], [])

  // Static gradient style
  const staticGradientStyle: React.CSSProperties = {
    backgroundColor: bgBase,
    backgroundImage: `
      radial-gradient(at 40% 20%, ${gradientColors[0]} 0px, transparent 50%),
      radial-gradient(at 80% 0%, ${gradientColors[1]} 0px, transparent 50%),
      radial-gradient(at 0% 100%, ${gradientColors[2]} 0px, transparent 50%)
    `,
    position: 'absolute',
    inset: 0,
    zIndex: 0,
  }

  return (
    <div className={`relative w-full h-full ${className}`} style={{ backgroundColor: bgBase }}>
      {animated ? (
        <motion.div
          style={staticGradientStyle}
          animate={{
            backgroundPosition: ['0% 0%', '100% 100%', '0% 0%'],
          }}
          transition={{
            duration,
            repeat: Infinity,
            ease: 'linear',
          }}
        />
      ) : (
        <div style={staticGradientStyle} />
      )}

      {/* Noise texture overlay */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: 0.03,
          backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E")`,
          pointerEvents: 'none',
          zIndex: 1,
        }}
      />

      {/* Darkening overlay for text readability */}
      {overlayOpacity > 0 && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundColor: `rgba(0, 0, 0, ${overlayOpacity})`,
            pointerEvents: 'none',
            zIndex: 2,
          }}
        />
      )}

      {/* Content */}
      {children && (
        <div style={{ position: 'relative', zIndex: 10, width: '100%', height: '100%' }}>
          {children}
        </div>
      )}
    </div>
  )
}

/**
 * Animated Gradient Orb
 * Floating gradient sphere for decorative purposes
 */
interface GradientOrbProps {
  /** Color of the orb */
  color?: string
  /** Size in pixels or CSS units */
  size?: number | string
  /** Blur amount */
  blur?: number
  /** Position (absolute) */
  position?: { top?: string; left?: string; right?: string; bottom?: string }
  /** Enable floating animation */
  float?: boolean
  /** Animation duration */
  floatDuration?: number
  /** Opacity */
  opacity?: number
}

export function GradientOrb({
  color = '#60A5FA',
  size = 300,
  blur = 60,
  position = { top: '20%', right: '20%' },
  float = true,
  floatDuration = 6,
  opacity = 0.3,
}: GradientOrbProps) {
  const sizeValue = typeof size === 'number' ? `${size}px` : size

  return (
    <motion.div
      style={{
        position: 'absolute',
        ...position,
        width: sizeValue,
        height: sizeValue,
        borderRadius: '50%',
        backgroundColor: color,
        filter: `blur(${blur}px)`,
        opacity,
        pointerEvents: 'none',
      }}
      animate={float ? {
        y: [0, -20, 0],
        scale: [1, 1.05, 1],
      } : undefined}
      transition={float ? {
        duration: floatDuration,
        repeat: Infinity,
        ease: 'easeInOut',
      } : undefined}
    />
  )
}

/**
 * Spotlight Effect
 * Mouse-following spotlight gradient
 */
interface SpotlightProps {
  /** Spotlight color */
  color?: string
  /** Size of spotlight */
  size?: number
  /** Opacity */
  opacity?: number
  /** Children content */
  children?: ReactNode
  className?: string
}

export function Spotlight({
  color = 'rgba(96, 165, 250, 0.15)',
  size = 400,
  opacity = 1,
  children,
  className = '',
}: SpotlightProps) {
  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    e.currentTarget.style.setProperty('--spotlight-x', `${x}px`)
    e.currentTarget.style.setProperty('--spotlight-y', `${y}px`)
  }

  return (
    <div
      className={`relative overflow-hidden ${className}`}
      onMouseMove={handleMouseMove}
      style={{
        '--spotlight-x': '50%',
        '--spotlight-y': '50%',
      } as React.CSSProperties}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(${size}px circle at var(--spotlight-x) var(--spotlight-y), ${color}, transparent 60%)`,
          opacity,
          pointerEvents: 'none',
          transition: 'opacity 0.3s ease',
        }}
      />
      {children}
    </div>
  )
}
