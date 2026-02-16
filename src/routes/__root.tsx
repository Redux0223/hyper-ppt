import { createRootRoute, Outlet, useLocation, useNavigate } from '@tanstack/react-router'
import { AnimatePresence, motion } from 'framer-motion'
import { useEffect, useCallback } from 'react'
import { useSwipeable } from 'react-swipeable'
import { currentTheme } from '@/theme/theme.config'

// 幻灯片顺序
const SLIDE_ORDER = [
  '/slide_1', '/slide_2', '/slide_3', '/slide_4', '/slide_5',
  '/slide_6', '/slide_7', '/slide_8', '/slide_9', '/slide_10',
]

// 从主题获取背景色
const bgColor = currentTheme.colors.bg.base

function RootComponent() {
  const location = useLocation()
  const navigate = useNavigate()

  // 获取当前幻灯片索引
  const currentIndex = SLIDE_ORDER.indexOf(location.pathname)

  // 导航到指定幻灯片
  const goToSlide = useCallback((index: number) => {
    if (index >= 0 && index < SLIDE_ORDER.length) {
      navigate({ to: SLIDE_ORDER[index] })
    }
  }, [navigate])

  // 下一页
  const nextSlide = useCallback(() => {
    if (currentIndex < SLIDE_ORDER.length - 1) {
      goToSlide(currentIndex + 1)
    }
  }, [currentIndex, goToSlide])

  // 上一页
  const prevSlide = useCallback(() => {
    if (currentIndex > 0) {
      goToSlide(currentIndex - 1)
    }
  }, [currentIndex, goToSlide])

  // 键盘导航
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      switch (e.key) {
        case 'ArrowRight':
        case 'ArrowDown':
        case ' ':
          e.preventDefault()
          nextSlide()
          break
        case 'ArrowLeft':
        case 'ArrowUp':
          e.preventDefault()
          prevSlide()
          break
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [nextSlide, prevSlide])

  // 触摸滑动
  const swipeHandlers = useSwipeable({
    onSwipedLeft: nextSlide,
    onSwipedRight: prevSlide,
    trackMouse: false,
  })

  // 首页重定向
  useEffect(() => {
    if (location.pathname === '/' || location.pathname === '') {
      navigate({ to: '/slide_1' })
    }
  }, [location.pathname, navigate])

  return (
    <div
      {...swipeHandlers}
      className="h-screen w-screen overflow-hidden"
      style={{ backgroundColor: bgColor }}
    >
      {/* 主内容区 */}
      <AnimatePresence mode="wait">
        <motion.div
          key={location.pathname}
          initial={{ opacity: 0, x: 50 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -50 }}
          transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
          className="h-full w-full"
        >
          <Outlet />
        </motion.div>
      </AnimatePresence>

      {/* 底部导航点 */}
      {currentIndex >= 0 && (
        <div className="fixed bottom-6 left-1/2 -translate-x-1/2 flex gap-2 z-50">
          {SLIDE_ORDER.map((_, index) => (
            <button
              key={index}
              onClick={() => goToSlide(index)}
              className="w-2 h-2 rounded-full transition-all duration-300"
              style={{
                backgroundColor: index === currentIndex
                  ? currentTheme.colors.text.primary
                  : `${currentTheme.colors.text.primary}4D`, // 30% opacity
                transform: index === currentIndex ? 'scale(1.25)' : 'scale(1)',
              }}
              aria-label={`Go to slide ${index + 1}`}
            />
          ))}
        </div>
      )}

      {/* 页码显示 */}
      {currentIndex >= 0 && (
        <div
          className="fixed bottom-6 right-6 text-sm font-mono z-50"
          style={{ color: `${currentTheme.colors.text.secondary}80` }}
        >
          {currentIndex + 1} / {SLIDE_ORDER.length}
        </div>
      )}
    </div>
  )
}

export const Route = createRootRoute({
  component: RootComponent,
})
