import { motion, useSpring, useTransform } from 'framer-motion'
import { ReactNode, useEffect, useMemo } from 'react'

interface AnimatedTextProps {
  children: ReactNode
  delay?: number
  className?: string
  direction?: 'up' | 'down' | 'left' | 'right' | 'fade'
  duration?: number
}

const directions = {
  up: { y: 40, x: 0 },
  down: { y: -40, x: 0 },
  left: { y: 0, x: 40 },
  right: { y: 0, x: -40 },
  fade: { y: 0, x: 0 },
}

export function AnimatedText({ 
  children, 
  delay = 0, 
  className = '',
  direction = 'up',
  duration = 0.8,
}: AnimatedTextProps) {
  return (
    <motion.div
      initial={{ 
        opacity: 0, 
        ...directions[direction],
        filter: 'blur(10px)',
      }}
      animate={{ 
        opacity: 1, 
        y: 0, 
        x: 0,
        filter: 'blur(0px)',
      }}
      transition={{ 
        duration, 
        delay,
        ease: [0.22, 1, 0.36, 1],
      }}
      className={className}
    >
      {children}
    </motion.div>
  )
}

interface AnimatedNumberProps {
  value: number
  suffix?: string
  prefix?: string
  delay?: number
  className?: string
  duration?: number
  decimals?: number
}

// 数字轮盘配置
const DIGIT_HEIGHT = 1.2 // em 单位，适应字体大小

// 单个数字轮盘组件
function DigitWheel({
  digit,
  delay = 0,
}: {
  digit: number
  delay?: number
  duration?: number
}) {
  // 创建 0-9 重复多次的数字列表，用于滚动效果
  const digits = useMemo(() => {
    const arr: number[] = []
    for (let i = 0; i < 4; i++) {
      for (let j = 0; j < 10; j++) {
        arr.push(j)
      }
    }
    return arr
  }, [])

  // 目标位置：滚动到第三组中的目标数字 (索引 20 + digit)
  const targetIndex = 20 + digit

  const springValue = useSpring(0, {
    stiffness: 60,
    damping: 18,
  })

  const wheelY = useTransform(springValue, (v) => `${-v * DIGIT_HEIGHT}em`)

  useEffect(() => {
    const timer = setTimeout(() => {
      springValue.set(targetIndex)
    }, delay * 1000)
    return () => clearTimeout(timer)
  }, [targetIndex, delay, springValue])

  return (
    <span
      className="inline-block overflow-hidden align-bottom"
      style={{ height: `${DIGIT_HEIGHT}em`, lineHeight: `${DIGIT_HEIGHT}em` }}
    >
      <motion.span
        className="inline-flex flex-col"
        style={{ y: wheelY }}
      >
        {digits.map((n, i) => (
          <span
            key={i}
            className="flex items-center justify-center"
            style={{ height: `${DIGIT_HEIGHT}em`, lineHeight: `${DIGIT_HEIGHT}em` }}
          >
            {n}
          </span>
        ))}
      </motion.span>
    </span>
  )
}

export function AnimatedNumber({
  value,
  suffix = '',
  prefix = '',
  delay = 0,
  className = '',
  decimals = 0,
}: AnimatedNumberProps) {
  // 处理数值显示
  const displayValue = decimals > 0
    ? value.toFixed(decimals)
    : Math.floor(value).toString()

  // 分解为字符数组
  const chars = useMemo(() => {
    return displayValue.split('').map((char, index) => ({
      char,
      isDigit: /\d/.test(char),
      key: `${index}-${char}`,
    }))
  }, [displayValue])

  return (
    <span className={`inline-flex items-baseline ${className}`}>
      {prefix && <span>{prefix}</span>}

      {chars.map(({ char, isDigit, key }, index) =>
        isDigit ? (
          <DigitWheel
            key={key}
            digit={parseInt(char)}
            delay={delay + index * 0.08}
          />
        ) : (
          <span key={key}>{char}</span>
        )
      )}

      {suffix && <span>{suffix}</span>}
    </span>
  )
}

interface AnimatedListProps {
  items: string[]
  delay?: number
  stagger?: number
  className?: string
  itemClassName?: string
  bullet?: ReactNode
  bulletClassName?: string  // NEW: customizable bullet color
}

export function AnimatedList({
  items,
  delay = 0,
  stagger = 0.1,
  className = '',
  itemClassName = '',
  bullet = '•',
  bulletClassName = 'text-slate-400',  // Changed from hardcoded cyan to neutral
}: AnimatedListProps) {
  return (
    <ul className={className}>
      {items.map((item, index) => (
        <motion.li
          key={index}
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{
            delay: delay + index * stagger,
            duration: 0.5,
            ease: [0.22, 1, 0.36, 1],
          }}
          className={`flex items-start gap-3 ${itemClassName}`}
        >
          <span className={`mt-1 ${bulletClassName}`}>{bullet}</span>
          <span>{item}</span>
        </motion.li>
      ))}
    </ul>
  )
}
