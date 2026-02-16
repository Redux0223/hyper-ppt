/**
 * Theme Provider
 * HYPER-PPT 2.0
 *
 * React Context for theme management with runtime switching support
 */

import { createContext, useContext, useState, useCallback, useEffect, ReactNode } from 'react'
import {
  ThemeConfig,
  ThemeColors,
  ThemeMode,
  currentTheme,
  lightTheme,
  darkTheme,
  getThemeColors,
} from './theme.config'
import { injectCssVariables } from './injectCssVariables'
import { injectTypographyVariables } from './injectTypographyVariables'
import { loadGoogleFonts } from './loadGoogleFonts'
import { currentTypography } from './typography.config'

// =============================================================================
// CONTEXT TYPES
// =============================================================================
interface ThemeContextValue {
  theme: ThemeConfig
  colors: ThemeColors
  mode: ThemeMode
  isDark: boolean
  toggleTheme: () => void
  setTheme: (mode: ThemeMode) => void
  setCustomColors: (colors: Partial<ThemeColors>) => void
}

// =============================================================================
// CONTEXT
// =============================================================================
const ThemeContext = createContext<ThemeContextValue | null>(null)

// =============================================================================
// PROVIDER
// =============================================================================
interface ThemeProviderProps {
  children: ReactNode
  defaultTheme?: ThemeConfig
  enableCssSync?: boolean
}

export function ThemeProvider({
  children,
  defaultTheme = currentTheme,
  enableCssSync = true,
}: ThemeProviderProps) {
  const [theme, setThemeState] = useState<ThemeConfig>(defaultTheme)

  // Sync CSS variables when theme changes
  useEffect(() => {
    if (enableCssSync) {
      // 1. Inject color variables (immediate)
      injectCssVariables(theme.colors)

      // 2. Load Google Fonts dynamically, then inject typography variables
      // This ensures fonts are loaded from typography.config.ts.googleFontsUrl
      // allowing font changes without editing index.html
      if (currentTypography.googleFontsUrl) {
        loadGoogleFonts(currentTypography.googleFontsUrl)
          .then(() => {
            // Fonts loaded successfully, inject CSS variables
            injectTypographyVariables()
          })
          .catch((err) => {
            console.warn('[ThemeProvider] Google Fonts load failed, using fallback:', err)
            // Still inject variables even if fonts fail (uses fallback fonts)
            injectTypographyVariables()
          })
      } else {
        // No Google Fonts URL, just inject typography variables
        injectTypographyVariables()
      }

      // 3. Set data attribute for CSS selectors
      document.documentElement.setAttribute('data-theme', theme.mode)

      // 4. Update body class for legacy support
      if (theme.mode === 'dark') {
        document.body.classList.add('dark')
        document.body.classList.remove('light')
      } else {
        document.body.classList.add('light')
        document.body.classList.remove('dark')
      }
    }
  }, [theme, enableCssSync])

  // Toggle between light and dark
  const toggleTheme = useCallback(() => {
    setThemeState((prev) => ({
      mode: prev.mode === 'dark' ? 'light' : 'dark',
      colors: prev.mode === 'dark' ? lightTheme : darkTheme,
    }))
  }, [])

  // Set specific theme mode
  const setTheme = useCallback((mode: ThemeMode) => {
    setThemeState({
      mode,
      colors: getThemeColors(mode),
    })
  }, [])

  // Set custom colors (merge with current)
  const setCustomColors = useCallback((customColors: Partial<ThemeColors>) => {
    setThemeState((prev) => ({
      ...prev,
      colors: {
        ...prev.colors,
        ...customColors,
        bg: { ...prev.colors.bg, ...customColors.bg },
        text: { ...prev.colors.text, ...customColors.text },
        accent: { ...prev.colors.accent, ...customColors.accent },
        semantic: { ...prev.colors.semantic, ...customColors.semantic },
        chart: { ...prev.colors.chart, ...customColors.chart },
        glass: { ...prev.colors.glass, ...customColors.glass },
      },
    }))
  }, [])

  const value: ThemeContextValue = {
    theme,
    colors: theme.colors,
    mode: theme.mode,
    isDark: theme.mode === 'dark',
    toggleTheme,
    setTheme,
    setCustomColors,
  }

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

// =============================================================================
// HOOKS
// =============================================================================

/**
 * Access the full theme context
 */
export function useTheme(): ThemeContextValue {
  const context = useContext(ThemeContext)
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider')
  }
  return context
}

/**
 * Access just the colors (most common use case)
 */
export function useColors(): ThemeColors {
  const context = useContext(ThemeContext)
  if (!context) {
    // Fallback to currentTheme if not in provider (for Worker-generated slides)
    return currentTheme.colors
  }
  return context.colors
}

/**
 * Check if dark mode is active
 */
export function useIsDark(): boolean {
  const context = useContext(ThemeContext)
  if (!context) {
    return currentTheme.mode === 'dark'
  }
  return context.isDark
}

/**
 * Get a specific color based on current theme
 */
export function useThemeColor(lightColor: string, darkColor: string): string {
  const isDark = useIsDark()
  return isDark ? darkColor : lightColor
}

/**
 * Get accent color by name
 */
export function useAccentColor(
  name: keyof ThemeColors['accent'] = 'primary'
): string {
  const colors = useColors()
  return colors.accent[name]
}

/**
 * Get semantic color by name
 */
export function useSemanticColor(
  name: keyof ThemeColors['semantic']
): string {
  const colors = useColors()
  return colors.semantic[name]
}
