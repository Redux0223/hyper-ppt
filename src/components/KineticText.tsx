/**
 * KineticText Component
 * HYPER-PPT 2.0
 *
 * Animated text with character-by-character or word-by-word entrance effects
 * Inspired by 2025 design trends: SplitText, kinetic typography
 */

import { motion, Variants } from 'framer-motion'
import { useMemo } from 'react'

export type KineticEffect = 'slide' | 'fade' | 'blur' | 'rotate' | 'scale' | 'wave'
export type SplitType = 'characters' | 'words' | 'lines'

interface KineticTextProps {
  /** The text content to animate */
  text: string
  /** How to split the text */
  splitType?: SplitType
  /** Animation effect to apply */
  effect?: KineticEffect
  /** Delay between each element in seconds */
  stagger?: number
  /** Initial delay before animation starts */
  delay?: number
  /** Duration for each element */
  duration?: number
  /** Additional className for the container */
  className?: string
  /** Text tag to use */
  as?: 'h1' | 'h2' | 'h3' | 'h4' | 'p' | 'span' | 'div'
}

// Effect variants for different animation styles
const effectVariants: Record<KineticEffect, { hidden: object; visible: object }> = {
  slide: {
    hidden: { opacity: 0, y: 50 },
    visible: { opacity: 1, y: 0 },
  },
  fade: {
    hidden: { opacity: 0 },
    visible: { opacity: 1 },
  },
  blur: {
    hidden: { opacity: 0, filter: 'blur(10px)' },
    visible: { opacity: 1, filter: 'blur(0px)' },
  },
  rotate: {
    hidden: { opacity: 0, rotateX: -90, y: 20 },
    visible: { opacity: 1, rotateX: 0, y: 0 },
  },
  scale: {
    hidden: { opacity: 0, scale: 0 },
    visible: { opacity: 1, scale: 1 },
  },
  wave: {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0 },
  },
}

export function KineticText({
  text,
  splitType = 'characters',
  effect = 'slide',
  stagger = 0.03,
  delay = 0,
  duration = 0.5,
  className = '',
  as: Tag = 'div',
}: KineticTextProps) {
  // Split text into elements based on splitType
  const elements = useMemo(() => {
    switch (splitType) {
      case 'characters':
        return text.split('').map((char, i) => ({
          key: `char-${i}`,
          content: char === ' ' ? '\u00A0' : char,
        }))
      case 'words':
        return text.split(' ').map((word, i) => ({
          key: `word-${i}`,
          content: word,
        }))
      case 'lines':
        return text.split('\n').map((line, i) => ({
          key: `line-${i}`,
          content: line,
        }))
      default:
        return [{ key: 'text', content: text }]
    }
  }, [text, splitType])

  // Container variants for orchestrating children
  const containerVariants: Variants = {
    hidden: {},
    visible: {
      transition: {
        staggerChildren: stagger,
        delayChildren: delay,
      },
    },
  }

  // Element variants with the chosen effect
  const elementVariants: Variants = {
    hidden: effectVariants[effect].hidden,
    visible: {
      ...effectVariants[effect].visible,
      transition: {
        duration,
        ease: [0.22, 1, 0.36, 1], // Custom spring-like ease
      },
    },
  }

  // For wave effect, add custom y animation
  const getWaveVariants = (index: number): Variants => ({
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration,
        delay: delay + index * stagger,
        ease: [0.34, 1.56, 0.64, 1], // Bounce ease
      },
    },
  })

  return (
    <Tag className={className}>
      <motion.span
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        style={{
          display: splitType === 'lines' ? 'block' : 'inline-flex',
          flexWrap: 'wrap',
        }}
      >
        {elements.map((element, index) => (
          <motion.span
            key={element.key}
            variants={effect === 'wave' ? getWaveVariants(index) : elementVariants}
            style={{
              display: 'inline-block',
              transformOrigin: 'center bottom',
              whiteSpace: splitType === 'characters' ? 'pre' : 'normal',
            }}
          >
            {element.content}
            {splitType === 'words' && index < elements.length - 1 && '\u00A0'}
          </motion.span>
        ))}
      </motion.span>
    </Tag>
  )
}

/**
 * Typewriter effect variant - reveals text character by character
 */
interface TypewriterTextProps {
  text: string
  speed?: number
  delay?: number
  className?: string
  cursor?: boolean
}

export function TypewriterText({
  text,
  speed = 0.05,
  delay = 0,
  className = '',
  cursor = true,
}: TypewriterTextProps) {
  const characters = text.split('')

  return (
    <motion.span
      className={className}
      initial={{ opacity: 1 }}
      animate={{ opacity: 1 }}
    >
      {characters.map((char, index) => (
        <motion.span
          key={index}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{
            duration: 0,
            delay: delay + index * speed,
          }}
        >
          {char === ' ' ? '\u00A0' : char}
        </motion.span>
      ))}
      {cursor && (
        <motion.span
          initial={{ opacity: 0 }}
          animate={{ opacity: [0, 1, 0] }}
          transition={{
            duration: 0.8,
            repeat: Infinity,
            delay: delay + characters.length * speed,
          }}
          className="inline-block ml-0.5"
        >
          |
        </motion.span>
      )}
    </motion.span>
  )
}
