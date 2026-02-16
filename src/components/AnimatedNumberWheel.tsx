// src/components/AnimatedNumberWheel.tsx
// 老虎机式轮盘滚动数字动画组件

import { motion, useSpring, useTransform } from 'framer-motion'
import { useEffect, useMemo, useRef } from 'react'

interface AnimatedNumberWheelProps {
  value: number
  prefix?: string
  suffix?: string
  delay?: number
  className?: string
  duration?: number
  decimals?: number
}

const DIGIT_HEIGHT = 1 // 使用 em 单位，相对于字体大小

function DigitWheel({
  digit,
  delay = 0,
}: {
  digit: number
  delay?: number
}) {
  // 创建 0-9 重复 3 次的数字列表，用于滚动效果
  // [0,1,2,3,4,5,6,7,8,9, 0,1,2,3,4,5,6,7,8,9, 0,1,2,3,4,5,6,7,8,9]
  const digits = useMemo(() => {
    const arr: number[] = []
    for (let i = 0; i < 3; i++) {
      for (let j = 0; j < 10; j++) {
        arr.push(j)
      }
    }
    return arr
  }, [])

  // 目标位置：滚动到第二组中的目标数字 (索引 10 + digit)
  // 这样可以从第一组的 0 滚动经过整组到第二组的目标
  const targetIndex = 10 + digit

  // 使用 spring 动画从 0 滚动到目标位置
  const springValue = useSpring(0, {
    stiffness: 80,
    damping: 20,
  })

  // 将 spring 值转换为 translateY
  const y = useTransform(springValue, (v) => `${-v * DIGIT_HEIGHT}em`)

  const hasStarted = useRef(false)

  useEffect(() => {
    const timer = setTimeout(() => {
      if (!hasStarted.current) {
        hasStarted.current = true
        springValue.set(targetIndex)
      }
    }, delay * 1000)
    return () => clearTimeout(timer)
  }, [targetIndex, delay, springValue])

  return (
    <div
      className="relative overflow-hidden inline-block"
      style={{ height: `${DIGIT_HEIGHT}em`, lineHeight: `${DIGIT_HEIGHT}em` }}
    >
      <motion.div style={{ y }}>
        {digits.map((n, i) => (
          <div
            key={i}
            className="text-center"
            style={{ height: `${DIGIT_HEIGHT}em`, lineHeight: `${DIGIT_HEIGHT}em` }}
          >
            {n}
          </div>
        ))}
      </motion.div>
    </div>
  )
}

export function AnimatedNumberWheel({
  value,
  prefix = '',
  suffix = '',
  delay = 0,
  className = '',
  decimals = 0,
}: AnimatedNumberWheelProps) {
  // 处理小数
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
