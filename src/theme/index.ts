/**
 * Theme System - Unified Export
 * HYPER-PPT 2.0
 *
 * Import from '@/theme' to access all theme utilities
 *
 * Usage:
 *   import { useColors, useTheme, colors, lightTheme, darkTheme } from '@/theme'
 */

// Core configuration and types
export type { ThemeMode, ThemeColors, ThemeConfig } from './theme.config'
export {
  lightTheme,
  darkTheme,
  currentTheme,
  colors,
  mode,
  getThemeColors,
  createTheme,
} from './theme.config'

// Typography configuration
export type { TypographyConfig, FontDefinition, ScaleLevel } from './typography.config'
export {
  currentTypography,
  fonts,
  scale,
  getFontStack,
  getScaleStyles,
} from './typography.config'

// Per-slide theme system
export type { SlideThemeOverride } from './slideThemes'
export {
  slideThemes,
  getSlideThemeColors,
  getSlideThemeMode,
} from './slideThemes'

// React context and hooks
export {
  ThemeProvider,
  useTheme,
  useColors,
  useIsDark,
  useThemeColor,
  useAccentColor,
  useSemanticColor,
} from './ThemeProvider'

// CSS utilities
export { injectCssVariables, generateCssVariables } from './injectCssVariables'
export { injectTypographyVariables, generateTypographyCssVariables } from './injectTypographyVariables'
export { loadGoogleFonts, getCurrentFontLink, isFontLoaded, preloadGoogleFonts, clearDynamicFonts } from './loadGoogleFonts'
