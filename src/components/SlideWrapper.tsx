import { ReactNode, CSSProperties, useRef, useEffect } from 'react'
import { useTheme, getSlideThemeColors, slideThemes } from '@/theme'
import type { ThemeColors } from '@/theme'

interface SlideWrapperProps {
  children?: ReactNode
  className?: string
  /** Slide index for per-slide theming (1-10) */
  slideIndex?: number
  /** 纹理类型: 'grid' | 'noise' | 'dots' | 'none' */
  texture?: 'grid' | 'noise' | 'dots' | 'none'
  /** 纹理透明度 (0-1)，默认 0.03 */
  textureOpacity?: number
}

// 纹理样式定义
const textureStyles: Record<'grid' | 'noise' | 'dots', CSSProperties> = {
  grid: {
    backgroundImage: `
      linear-gradient(rgba(255, 255, 255, 0.8) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.8) 1px, transparent 1px)
    `,
    backgroundSize: '60px 60px',
  },
  noise: {
    backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E")`,
  },
  dots: {
    backgroundImage: 'radial-gradient(rgba(255, 255, 255, 0.8) 1px, transparent 1px)',
    backgroundSize: '20px 20px',
  },
}

/**
 * Inject theme CSS variables on an element (for per-slide theming)
 */
function injectSlideVariables(el: HTMLElement, colors: ThemeColors): void {
  // Background
  el.style.setProperty('--bg-base', colors.bg.base)
  el.style.setProperty('--bg-raised', colors.bg.raised)
  el.style.setProperty('--bg-elevated', colors.bg.elevated)
  el.style.setProperty('--bg-surface', colors.bg.surface)

  // Text
  el.style.setProperty('--text-primary', colors.text.primary)
  el.style.setProperty('--text-secondary', colors.text.secondary)
  el.style.setProperty('--text-muted', colors.text.muted)
  el.style.setProperty('--text-disabled', colors.text.disabled)

  // Accent
  el.style.setProperty('--accent-primary', colors.accent.primary)
  el.style.setProperty('--accent-blue', colors.accent.blue)
  el.style.setProperty('--accent-emerald', colors.accent.emerald)
  el.style.setProperty('--accent-amber', colors.accent.amber)
  el.style.setProperty('--accent-coral', colors.accent.coral)
  el.style.setProperty('--accent-violet', colors.accent.violet)
  el.style.setProperty('--accent-cyan', colors.accent.cyan)
  el.style.setProperty('--accent-rose', colors.accent.rose)

  // Semantic
  el.style.setProperty('--color-success', colors.semantic.success)
  el.style.setProperty('--color-warning', colors.semantic.warning)
  el.style.setProperty('--color-error', colors.semantic.error)
  el.style.setProperty('--color-info', colors.semantic.info)
}

/**
 * SlideWrapper - 幻灯片容器组件
 *
 * 功能：
 * - 布局和背景色控制
 * - 微妙纹理（永不纯黑）
 * - Per-slide 主题支持（通过 slideIndex）
 *
 * 动画由 __root.tsx 的 AnimatePresence + motion.div 统一处理
 */
export function SlideWrapper({
  children,
  className = '',
  slideIndex,
  texture = 'grid',
  textureOpacity = 0.03,
}: SlideWrapperProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const { colors: globalColors, mode: globalMode } = useTheme()

  // Get effective colors for this slide (supports per-slide theme override)
  const effectiveColors = slideIndex
    ? getSlideThemeColors(slideIndex, globalColors, globalMode)
    : globalColors

  // Inject per-slide CSS variables if this slide has a theme override
  useEffect(() => {
    if (containerRef.current && slideIndex && slideThemes[slideIndex]) {
      injectSlideVariables(containerRef.current, effectiveColors)
    }
  }, [slideIndex, effectiveColors])

  return (
    <div
      ref={containerRef}
      className={`absolute inset-0 w-full h-full overflow-hidden bg-theme-base ${className}`}
    >
      {/* 纹理层 - 确保永不纯黑 */}
      {texture !== 'none' && (
        <div
          className="pointer-events-none absolute inset-0 z-0"
          style={{
            opacity: textureOpacity,
            ...textureStyles[texture],
          }}
        />
      )}
      {/* 内容层 */}
      <div className="relative z-10 w-full h-full">
        {children}
      </div>
    </div>
  )
}
