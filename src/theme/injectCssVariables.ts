/**
 * CSS Variable Injection
 * HYPER-PPT 2.0
 *
 * Syncs TypeScript theme colors to CSS custom properties
 * This enables Tailwind classes like bg-[var(--bg-base)] to work
 */

import { ThemeColors } from './theme.config'

/**
 * Inject all theme colors as CSS custom properties on :root
 */
export function injectCssVariables(colors: ThemeColors): void {
  const root = document.documentElement

  // Background colors
  root.style.setProperty('--bg-base', colors.bg.base)
  root.style.setProperty('--bg-raised', colors.bg.raised)
  root.style.setProperty('--bg-elevated', colors.bg.elevated)
  root.style.setProperty('--bg-surface', colors.bg.surface)

  // Text colors
  root.style.setProperty('--text-primary', colors.text.primary)
  root.style.setProperty('--text-secondary', colors.text.secondary)
  root.style.setProperty('--text-muted', colors.text.muted)
  root.style.setProperty('--text-disabled', colors.text.disabled)

  // Accent colors
  root.style.setProperty('--accent-blue', colors.accent.blue)
  root.style.setProperty('--accent-emerald', colors.accent.emerald)
  root.style.setProperty('--accent-amber', colors.accent.amber)
  root.style.setProperty('--accent-coral', colors.accent.coral)
  root.style.setProperty('--accent-violet', colors.accent.violet)
  root.style.setProperty('--accent-cyan', colors.accent.cyan)
  root.style.setProperty('--accent-rose', colors.accent.rose)
  root.style.setProperty('--accent-primary', colors.accent.primary)

  // Semantic colors
  root.style.setProperty('--color-success', colors.semantic.success)
  root.style.setProperty('--color-warning', colors.semantic.warning)
  root.style.setProperty('--color-error', colors.semantic.error)
  root.style.setProperty('--color-info', colors.semantic.info)

  // Chart colors
  root.style.setProperty('--chart-axis', colors.chart.axis)
  root.style.setProperty('--chart-grid', colors.chart.grid)
  root.style.setProperty('--chart-tooltip', colors.chart.tooltip)
  colors.chart.colors.forEach((color, i) => {
    root.style.setProperty(`--chart-${i + 1}`, color)
  })

  // Glass effects
  root.style.setProperty('--glass-bg', colors.glass.bg)
  root.style.setProperty('--glass-border', colors.glass.border)
  root.style.setProperty('--glass-shadow', colors.glass.shadow)

  // Legacy compatibility (for existing components)
  root.style.setProperty('--color-accent-blue', colors.accent.blue)
  root.style.setProperty('--color-accent-emerald', colors.accent.emerald)
  root.style.setProperty('--color-accent-amber', colors.accent.amber)
  root.style.setProperty('--color-accent-violet', colors.accent.violet)
  root.style.setProperty('--color-accent-cyan', colors.accent.cyan)
  root.style.setProperty('--color-accent-rose', colors.accent.rose)
}

/**
 * Generate CSS string for SSR or static export
 */
export function generateCssVariables(colors: ThemeColors): string {
  return `:root {
  /* Background */
  --bg-base: ${colors.bg.base};
  --bg-raised: ${colors.bg.raised};
  --bg-elevated: ${colors.bg.elevated};
  --bg-surface: ${colors.bg.surface};

  /* Text */
  --text-primary: ${colors.text.primary};
  --text-secondary: ${colors.text.secondary};
  --text-muted: ${colors.text.muted};
  --text-disabled: ${colors.text.disabled};

  /* Accent */
  --accent-blue: ${colors.accent.blue};
  --accent-emerald: ${colors.accent.emerald};
  --accent-amber: ${colors.accent.amber};
  --accent-coral: ${colors.accent.coral};
  --accent-violet: ${colors.accent.violet};
  --accent-cyan: ${colors.accent.cyan};
  --accent-rose: ${colors.accent.rose};
  --accent-primary: ${colors.accent.primary};

  /* Semantic */
  --color-success: ${colors.semantic.success};
  --color-warning: ${colors.semantic.warning};
  --color-error: ${colors.semantic.error};
  --color-info: ${colors.semantic.info};

  /* Chart */
  --chart-axis: ${colors.chart.axis};
  --chart-grid: ${colors.chart.grid};
  --chart-tooltip: ${colors.chart.tooltip};
  ${colors.chart.colors.map((c, i) => `--chart-${i + 1}: ${c};`).join('\n  ')}

  /* Glass */
  --glass-bg: ${colors.glass.bg};
  --glass-border: ${colors.glass.border};
  --glass-shadow: ${colors.glass.shadow};
}`
}
