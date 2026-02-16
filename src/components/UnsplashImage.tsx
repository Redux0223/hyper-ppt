import { useState, useMemo } from 'react'
import { motion } from 'framer-motion'

// 使用 LoremFlickr 作为免费图片源 (Unsplash Source API 已废弃)
// 格式: https://loremflickr.com/{width}/{height}/{keywords}

// 将搜索词映射为稳定的种子ID，确保同样的query返回同样的图片
function hashQuery(query: string | undefined | null): number {
  if (!query) return 12345 // 默认种子
  let hash = 0
  for (let i = 0; i < query.length; i++) {
    const char = query.charCodeAt(i)
    hash = ((hash << 5) - hash) + char
    hash = hash & hash
  }
  return Math.abs(hash)
}

interface UnsplashImageProps {
  query: string
  width?: number
  height?: number
  className?: string
  alt?: string
  overlay?: boolean
  overlayOpacity?: number
  blur?: boolean
}

export function UnsplashImage({
  query,
  width = 1920,
  height = 1080,
  className = '',
  alt = '',
  overlay = false,
  overlayOpacity = 0.3,
  blur = false,
}: UnsplashImageProps) {
  const [loaded, setLoaded] = useState(false)
  const [error, setError] = useState(false)

  // 使用 picsum.photos (更可靠) 或 loremflickr
  const imageUrl = useMemo(() => {
    const seed = hashQuery(query)
    // 使用 picsum.photos - 高质量免费图片
    return `https://picsum.photos/seed/${seed}/${width}/${height}`
  }, [query, width, height])

  return (
    <div className={`relative overflow-hidden ${className}`}>
      {/* 渐变背景 - 始终显示作为 fallback，使用更明显的颜色 */}
      <div className="absolute inset-0 bg-gradient-to-br from-indigo-900 via-purple-900 to-slate-900" />

      {/* Loading skeleton */}
      {!loaded && !error && (
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-800 via-purple-800 to-slate-800 animate-pulse" />
      )}

      {/* Error fallback */}
      {error && (
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-900 to-slate-900 flex items-center justify-center">
          <span className="text-white/50 text-sm">背景加载中...</span>
        </div>
      )}

      {/* Main image - 使用 absolute 确保填满容器 */}
      <motion.img
        src={imageUrl}
        alt={alt || query}
        className={`absolute inset-0 w-full h-full object-cover ${blur ? 'blur-sm' : ''}`}
        initial={{ opacity: 0, scale: 1.05 }}
        animate={{ opacity: loaded ? 1 : 0, scale: loaded ? 1 : 1.05 }}
        transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
      />

      {/* Overlay - 使用渐变而非纯黑，overlayOpacity 控制整体强度 */}
      {overlay && (
        <div
          className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/30 to-transparent"
          style={{ opacity: loaded ? Math.min(overlayOpacity * 1.2, 0.9) : 0 }}
        />
      )}
    </div>
  )
}

// ============ Hero Image with Text Overlay ============

interface HeroImageProps {
  query: string
  title: string
  subtitle?: string
  align?: 'left' | 'center' | 'right'
  overlayOpacity?: number
  className?: string
}

export function HeroImage({
  query,
  title,
  subtitle,
  align = 'center',
  overlayOpacity = 0.4,
  className = '',
}: HeroImageProps) {
  const alignClass = {
    left: 'items-start text-left pl-16',
    center: 'items-center text-center',
    right: 'items-end text-right pr-16',
  }[align]

  return (
    <div className={`relative w-full h-full ${className}`}>
      <UnsplashImage
        query={query}
        className="absolute inset-0"
        overlay
        overlayOpacity={overlayOpacity}
      />
      
      <div className={`relative z-10 h-full flex flex-col justify-center ${alignClass} gap-4`}>
        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.8 }}
          className="text-7xl font-black text-white leading-tight"
          style={{ textShadow: '2px 4px 8px rgba(0,0,0,0.3)' }}
        >
          {title}
        </motion.h1>
        
        {subtitle && (
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5, duration: 0.6 }}
            className="text-2xl text-white/90 font-medium"
          >
            {subtitle}
          </motion.p>
        )}
      </div>
    </div>
  )
}

// ============ Split Layout: Image + Content ============

interface ImageContentSplitProps {
  query: string
  imagePosition?: 'left' | 'right'
  children: React.ReactNode
  imageWidth?: string
  className?: string
}

export function ImageContentSplit({
  query,
  imagePosition = 'left',
  children,
  imageWidth = 'w-1/2',
  className = '',
}: ImageContentSplitProps) {
  const imageComponent = (
    <motion.div
      initial={{ opacity: 0, x: imagePosition === 'left' ? -50 : 50 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.8 }}
      className={`${imageWidth} h-full`}
    >
      <UnsplashImage query={query} className="h-full" />
    </motion.div>
  )

  const contentComponent = (
    <div className="flex-1 h-full flex items-center justify-center px-12">
      {children}
    </div>
  )

  return (
    <div className={`flex h-full ${className}`}>
      {imagePosition === 'left' ? (
        <>
          {imageComponent}
          {contentComponent}
        </>
      ) : (
        <>
          {contentComponent}
          {imageComponent}
        </>
      )}
    </div>
  )
}

// ============ Image Grid ============

interface ImageGridProps {
  queries: string[]
  columns?: 2 | 3 | 4
  gap?: number
  className?: string
  captions?: string[]
}

export function ImageGrid({
  queries,
  columns = 3,
  gap = 4,
  className = '',
  captions = [],
}: ImageGridProps) {
  const colClass = {
    2: 'grid-cols-2',
    3: 'grid-cols-3',
    4: 'grid-cols-4',
  }[columns]

  return (
    <div className={`grid ${colClass} gap-${gap} ${className}`}>
      {queries.map((query, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.1, duration: 0.5 }}
          className="relative aspect-[4/3] rounded-xl overflow-hidden group"
        >
          <UnsplashImage query={query} className="h-full" />
          
          {captions[i] && (
            <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/70 to-transparent p-4">
              <p className="text-white text-sm font-medium">{captions[i]}</p>
            </div>
          )}
          
          {/* Hover effect */}
          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-colors duration-300" />
        </motion.div>
      ))}
    </div>
  )
}

// ============ Background Image Wrapper ============

interface BackgroundImageProps {
  query: string
  children: React.ReactNode
  overlayOpacity?: number
  blur?: boolean
  className?: string
}

export function BackgroundImage({
  query,
  children,
  overlayOpacity = 0.5,
  blur = false,
  className = '',
}: BackgroundImageProps) {
  return (
    <div className={`relative w-full h-full ${className}`}>
      {/* 背景图片层 - z-0 */}
      <div className="absolute inset-0 z-0">
        <UnsplashImage
          query={query}
          className="w-full h-full"
          overlay
          overlayOpacity={overlayOpacity}
          blur={blur}
        />
      </div>
      {/* 内容层 - z-10，确保在图片之上 */}
      <div className="relative z-10 w-full h-full">
        {children}
      </div>
    </div>
  )
}

// ============ Image Card ============

interface ImageCardProps {
  query: string
  title: string
  description?: string
  className?: string
}

export function ImageCard({
  query,
  title,
  description,
  className = '',
}: ImageCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -5, transition: { duration: 0.2 } }}
      className={`rounded-2xl overflow-hidden shadow-lg bg-white ${className}`}
    >
      <div className="aspect-[16/9]">
        <UnsplashImage query={query} className="h-full" />
      </div>
      <div className="p-5">
        <h3 className="text-xl font-bold text-slate-900 mb-2">{title}</h3>
        {description && (
          <p className="text-slate-600 text-sm">{description}</p>
        )}
      </div>
    </motion.div>
  )
}
