/**
 * HYPER-PPT 2.0 Animation Variants
 * Centralized Framer Motion Variants Library
 *
 * This file consolidates all animation variants to avoid duplication
 * across slide files and ensure consistent motion design.
 */

import type { Variants, Transition } from 'framer-motion'

// ============================================
// EASING PRESETS
// ============================================

export const easings = {
  spring: [0.22, 1, 0.36, 1],
  bounce: [0.34, 1.56, 0.64, 1],
  smooth: [0.4, 0, 0.2, 1],
  expo: [0.16, 1, 0.3, 1],
  quart: [0.25, 1, 0.5, 1],
} as const

// ============================================
// TRANSITION PRESETS
// ============================================

export const transitions = {
  fast: { duration: 0.3, ease: easings.spring } as Transition,
  normal: { duration: 0.5, ease: easings.spring } as Transition,
  slow: { duration: 0.8, ease: easings.spring } as Transition,
  slower: { duration: 1.2, ease: easings.spring } as Transition,
  bounce: { duration: 0.5, ease: easings.bounce } as Transition,
  springy: { type: 'spring', stiffness: 100, damping: 12 } as Transition,
} as const

// ============================================
// CONTAINER VARIANTS (Parent orchestration)
// ============================================

export const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.1,
      when: 'beforeChildren',
    },
  },
  exit: {
    opacity: 0,
    transition: { when: 'afterChildren' },
  },
}

export const staggerContainer = (stagger = 0.1, delay = 0.1): Variants => ({
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: stagger,
      delayChildren: delay,
      when: 'beforeChildren',
    },
  },
})

// ============================================
// FADE VARIANTS
// ============================================

export const fadeVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { duration: 0.5, ease: easings.spring },
  },
  exit: { opacity: 0 },
}

export const fadeUpVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, ease: easings.spring },
  },
  exit: { opacity: 0, y: -10 },
}

export const fadeDownVariants: Variants = {
  hidden: { opacity: 0, y: -20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, ease: easings.spring },
  },
}

export const fadeLeftVariants: Variants = {
  hidden: { opacity: 0, x: 40 },
  visible: {
    opacity: 1,
    x: 0,
    transition: { duration: 0.6, ease: easings.spring },
  },
}

export const fadeRightVariants: Variants = {
  hidden: { opacity: 0, x: -40 },
  visible: {
    opacity: 1,
    x: 0,
    transition: { duration: 0.6, ease: easings.spring },
  },
}

// ============================================
// BLUR VARIANTS (2025 Trend)
// ============================================

export const blurInVariants: Variants = {
  hidden: { opacity: 0, filter: 'blur(10px)' },
  visible: {
    opacity: 1,
    filter: 'blur(0px)',
    transition: { duration: 0.8, ease: easings.spring },
  },
}

export const blurUpVariants: Variants = {
  hidden: { opacity: 0, y: 30, filter: 'blur(10px)' },
  visible: {
    opacity: 1,
    y: 0,
    filter: 'blur(0px)',
    transition: { duration: 0.8, ease: easings.spring },
  },
}

// ============================================
// SCALE VARIANTS
// ============================================

export const scaleVariants: Variants = {
  hidden: { opacity: 0, scale: 0.9 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: { duration: 0.5, ease: easings.bounce },
  },
}

export const scaleUpVariants: Variants = {
  hidden: { opacity: 0, scale: 0.8, y: 20 },
  visible: {
    opacity: 1,
    scale: 1,
    y: 0,
    transition: { duration: 0.6, ease: easings.bounce },
  },
}

export const popVariants: Variants = {
  hidden: { opacity: 0, scale: 0 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: { type: 'spring', stiffness: 260, damping: 20 },
  },
}

// ============================================
// LINE DRAW VARIANTS
// ============================================

export const lineDrawXVariants: Variants = {
  hidden: { scaleX: 0 },
  visible: {
    scaleX: 1,
    transition: { duration: 0.8, ease: easings.spring },
  },
}

export const lineDrawYVariants: Variants = {
  hidden: { scaleY: 0 },
  visible: {
    scaleY: 1,
    transition: { duration: 0.8, ease: easings.spring },
  },
}

// Use with: style={{ originX: 0 }} or originY: 0
export const lineDrawLeftVariants: Variants = {
  hidden: { scaleX: 0, originX: 0 },
  visible: {
    scaleX: 1,
    transition: { duration: 0.8, ease: easings.spring },
  },
}

// ============================================
// SLIDE VARIANTS (Page transitions)
// ============================================

export const slideInRightVariants: Variants = {
  hidden: { x: '100%', opacity: 0 },
  visible: {
    x: 0,
    opacity: 1,
    transition: { duration: 0.5, ease: easings.spring },
  },
  exit: { x: '-100%', opacity: 0 },
}

export const slideInLeftVariants: Variants = {
  hidden: { x: '-100%', opacity: 0 },
  visible: {
    x: 0,
    opacity: 1,
    transition: { duration: 0.5, ease: easings.spring },
  },
  exit: { x: '100%', opacity: 0 },
}

// ============================================
// CARD VARIANTS (Hover effects)
// ============================================

export const cardHoverVariants = {
  rest: { y: 0, boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)' },
  hover: {
    y: -8,
    boxShadow: '0 20px 40px rgba(0, 0, 0, 0.2)',
    transition: { duration: 0.3, ease: easings.spring },
  },
  tap: { scale: 0.98 },
}

export const cardEntranceVariants: Variants = {
  hidden: { opacity: 0, y: 30, scale: 0.95 },
  visible: {
    opacity: 1,
    y: 0,
    scale: 1,
    transition: { duration: 0.5, ease: easings.spring },
  },
}

// ============================================
// BUTTON VARIANTS
// ============================================

export const buttonVariants = {
  rest: { scale: 1 },
  hover: {
    scale: 1.05,
    transition: { type: 'spring', stiffness: 400, damping: 17 },
  },
  tap: { scale: 0.98 },
}

export const glowButtonVariants = {
  rest: {
    scale: 1,
    boxShadow: '0 0 0 rgba(96, 165, 250, 0)',
  },
  hover: {
    scale: 1.05,
    boxShadow: '0 0 30px rgba(96, 165, 250, 0.3)',
    transition: { type: 'spring', stiffness: 400, damping: 17 },
  },
  tap: { scale: 0.98 },
}

// ============================================
// TEXT VARIANTS
// ============================================

export const textRevealVariants: Variants = {
  hidden: {
    clipPath: 'inset(0 100% 0 0)',
    opacity: 0,
  },
  visible: {
    clipPath: 'inset(0 0 0 0)',
    opacity: 1,
    transition: { duration: 0.8, ease: easings.expo },
  },
}

export const characterVariants: Variants = {
  hidden: { opacity: 0, y: 50, rotateX: -90 },
  visible: {
    opacity: 1,
    y: 0,
    rotateX: 0,
    transition: { duration: 0.4, ease: easings.spring },
  },
}

// ============================================
// CHART VARIANTS
// ============================================

export const chartBarVariants: Variants = {
  hidden: { scaleY: 0, originY: 1 },
  visible: (i: number) => ({
    scaleY: 1,
    transition: {
      duration: 0.5,
      delay: i * 0.1,
      ease: easings.spring,
    },
  }),
}

export const chartLineVariants: Variants = {
  hidden: { pathLength: 0, opacity: 0 },
  visible: {
    pathLength: 1,
    opacity: 1,
    transition: { duration: 1.5, ease: 'easeInOut' },
  },
}

// ============================================
// LIST ITEM VARIANTS
// ============================================

export const listItemVariants: Variants = {
  hidden: { opacity: 0, x: -20 },
  visible: {
    opacity: 1,
    x: 0,
    transition: { duration: 0.4, ease: easings.spring },
  },
}

export const bulletListVariants: Variants = {
  hidden: { opacity: 0, x: -10 },
  visible: (i: number) => ({
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.4,
      delay: i * 0.1,
      ease: easings.spring,
    },
  }),
}

// ============================================
// 3D VARIANTS
// ============================================

export const rotate3DVariants: Variants = {
  hidden: { opacity: 0, rotateY: -30, z: -100 },
  visible: {
    opacity: 1,
    rotateY: 0,
    z: 0,
    transition: { duration: 0.8, ease: easings.spring },
  },
}

export const flip3DVariants: Variants = {
  hidden: { opacity: 0, rotateY: 180 },
  visible: {
    opacity: 1,
    rotateY: 0,
    transition: { duration: 0.6, ease: easings.spring },
  },
}
