/**
 * Dynamic Google Fonts Loader
 * HYPER-PPT 2.0
 *
 * Dynamically loads Google Fonts at runtime based on typography.config.ts
 * This allows font changes without editing index.html
 *
 * Flow:
 *   typography.config.ts.googleFontsUrl
 *     → loadGoogleFonts()
 *     → Dynamic <link> injection
 *     → Fonts available in browser
 */

// Track the current font link element
let currentFontLink: HTMLLinkElement | null = null

// Track loaded URLs to avoid duplicate loading
const loadedUrls = new Set<string>()

/**
 * Load Google Fonts dynamically by injecting a <link> tag
 *
 * @param url - Google Fonts URL (e.g., "https://fonts.googleapis.com/css2?family=...")
 * @returns Promise that resolves when fonts are loaded, rejects on error
 *
 * @example
 * ```ts
 * await loadGoogleFonts('https://fonts.googleapis.com/css2?family=Poppins:wght@400;700&display=swap')
 * ```
 */
export function loadGoogleFonts(url: string): Promise<void> {
  return new Promise((resolve, reject) => {
    // Skip if URL is empty
    if (!url || url.trim() === '') {
      resolve()
      return
    }

    // Skip if already loaded
    if (loadedUrls.has(url)) {
      resolve()
      return
    }

    // Remove the old font link if URL changed
    if (currentFontLink && currentFontLink.href !== url) {
      currentFontLink.remove()
      currentFontLink = null
    }

    // Create new link element
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = url
    link.id = 'dynamic-google-fonts'

    // Handle load success
    link.onload = () => {
      loadedUrls.add(url)
      resolve()
    }

    // Handle load error
    link.onerror = () => {
      console.warn('[loadGoogleFonts] Failed to load fonts from:', url)
      reject(new Error(`Failed to load Google Fonts from: ${url}`))
    }

    // Inject into head
    document.head.appendChild(link)
    currentFontLink = link
  })
}

/**
 * Get the current font link element (useful for debugging)
 */
export function getCurrentFontLink(): HTMLLinkElement | null {
  return currentFontLink
}

/**
 * Check if fonts are loaded for a given URL
 */
export function isFontLoaded(url: string): boolean {
  return loadedUrls.has(url)
}

/**
 * Preload Google Fonts (adds preload link for faster loading)
 *
 * @param url - Google Fonts URL
 */
export function preloadGoogleFonts(url: string): void {
  if (!url || url.trim() === '') return

  // Check if preload already exists
  const existingPreload = document.querySelector(`link[rel="preload"][href="${url}"]`)
  if (existingPreload) return

  const preloadLink = document.createElement('link')
  preloadLink.rel = 'preload'
  preloadLink.href = url
  preloadLink.as = 'style'
  preloadLink.crossOrigin = 'anonymous'

  document.head.appendChild(preloadLink)
}

/**
 * Remove all dynamically loaded font links
 * Useful for cleanup or font reset
 */
export function clearDynamicFonts(): void {
  if (currentFontLink) {
    currentFontLink.remove()
    currentFontLink = null
  }
  loadedUrls.clear()
}
