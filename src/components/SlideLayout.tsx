// src/components/SlideLayout.tsx
// 固定比例布局系统 - Compound Components 模式
// 布局比例: 5fr / 15fr / 65fr / 10fr / 5fr (黄金分割优化)

import { createContext, useContext, ReactNode } from 'react'

// ============ Context ============
interface SlideLayoutContextValue {
  variant: 'standard' | 'centered'
  theme: 'light' | 'dark'
}

const SlideLayoutContext = createContext<SlideLayoutContextValue | null>(null)

export function useSlideLayout() {
  const context = useContext(SlideLayoutContext)
  if (!context) {
    throw new Error('SlideLayout 子组件必须在 SlideLayout 内使用')
  }
  return context
}

// ============ 主组件 ============
interface SlideLayoutProps {
  children: ReactNode
  className?: string
  variant?: 'standard' | 'centered'
  theme?: 'light' | 'dark'
}

function SlideLayoutRoot({
  children,
  className = '',
  variant = 'standard',
  theme = 'light',
}: SlideLayoutProps) {
  const isCentered = variant === 'centered'
  const themeClass = theme === 'dark'
    ? 'bg-slate-950 text-white'
    : 'bg-white text-slate-900'

  return (
    <SlideLayoutContext.Provider value={{ variant, theme }}>
      <div className={`absolute inset-0 w-full h-full overflow-hidden ${themeClass} ${className}`}>
        <div
          className="w-full grid px-16 lg:px-20"
          style={{
            height: 'calc(100dvh + 0px)', // dvh with fallback to vh in older browsers
            gridTemplateRows: isCentered
              ? '1fr auto 1fr'              // 居中布局
              : '5fr 15fr 65fr 10fr 5fr',   // 标准布局 (优化后比例)
          }}
        >
          {children}
        </div>
      </div>
    </SlideLayoutContext.Provider>
  )
}

// ============ 子组件 ============
interface SlideRegionProps {
  children: ReactNode
  className?: string
}

function SlideHeader({ children, className = '' }: SlideRegionProps) {
  return (
    <header
      className={`flex flex-col justify-end ${className}`}
      style={{ gridRow: 2 }}
    >
      {children}
    </header>
  )
}

function SlideContent({ children, className = '' }: SlideRegionProps) {
  return (
    <main
      className={`flex flex-col justify-center overflow-hidden ${className}`}
      style={{ gridRow: 3 }}
    >
      {children}
    </main>
  )
}

function SlideFooter({ children, className = '' }: SlideRegionProps) {
  return (
    <footer
      className={`flex items-center ${className}`}
      style={{ gridRow: 4 }}
    >
      {children}
    </footer>
  )
}

// ============ Compound Components 组合 ============
export const SlideLayout = Object.assign(SlideLayoutRoot, {
  Header: SlideHeader,
  Content: SlideContent,
  Footer: SlideFooter,
})
