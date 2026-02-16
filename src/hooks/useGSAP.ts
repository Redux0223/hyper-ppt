/**
 * HYPER-PPT 2.0 useGSAP Hook
 * React hook for GSAP animations with proper cleanup
 *
 * Provides safe GSAP integration with React's lifecycle
 */

import { useRef, useLayoutEffect, useCallback } from 'react'
import gsap from 'gsap'
import { useGSAP as useGSAPCore } from '@gsap/react'

// Re-export the official hook for basic usage
export { useGSAPCore }

// Register GSAP plugins (do this once at app level ideally)
gsap.registerPlugin()

/**
 * Custom hook for GSAP timeline animations
 * Automatically cleans up on unmount
 */
export function useGSAPTimeline<T extends HTMLElement = HTMLDivElement>() {
  const containerRef = useRef<T>(null)
  const timelineRef = useRef<gsap.core.Timeline | null>(null)

  // Create timeline on mount
  useLayoutEffect(() => {
    timelineRef.current = gsap.timeline({ paused: true })

    return () => {
      timelineRef.current?.kill()
    }
  }, [])

  const play = useCallback(() => {
    timelineRef.current?.play()
  }, [])

  const pause = useCallback(() => {
    timelineRef.current?.pause()
  }, [])

  const restart = useCallback(() => {
    timelineRef.current?.restart()
  }, [])

  const reverse = useCallback(() => {
    timelineRef.current?.reverse()
  }, [])

  return {
    containerRef,
    timeline: timelineRef,
    play,
    pause,
    restart,
    reverse,
  }
}

/**
 * Hook for staggered entrance animations
 */
export function useStaggerAnimation<T extends HTMLElement = HTMLDivElement>(
  options: {
    stagger?: number
    duration?: number
    from?: gsap.TweenVars
    to?: gsap.TweenVars
    trigger?: 'mount' | 'inView' | 'manual'
  } = {}
) {
  const {
    stagger = 0.1,
    duration = 0.6,
    from = { opacity: 0, y: 20 },
    to = { opacity: 1, y: 0 },
    trigger = 'mount',
  } = options

  const containerRef = useRef<T>(null)
  const childrenRef = useRef<Element[]>([])

  useLayoutEffect(() => {
    if (!containerRef.current) return

    const children = containerRef.current.children
    childrenRef.current = Array.from(children)

    if (trigger === 'mount' && childrenRef.current.length > 0) {
      gsap.fromTo(
        childrenRef.current,
        from,
        {
          ...to,
          duration,
          stagger,
          ease: 'power2.out',
        }
      )
    }

    return () => {
      gsap.killTweensOf(childrenRef.current)
    }
  }, [from, to, duration, stagger, trigger])

  const animate = useCallback(() => {
    if (childrenRef.current.length > 0) {
      gsap.fromTo(
        childrenRef.current,
        from,
        {
          ...to,
          duration,
          stagger,
          ease: 'power2.out',
        }
      )
    }
  }, [from, to, duration, stagger])

  return { containerRef, animate }
}

/**
 * Hook for number counting animation
 */
export function useCountAnimation(
  targetValue: number,
  options: {
    duration?: number
    decimals?: number
    onComplete?: () => void
  } = {}
) {
  const { duration = 2, decimals = 0, onComplete } = options
  const valueRef = useRef({ value: 0 })
  const displayRef = useRef<HTMLElement>(null)

  const animate = useCallback(() => {
    gsap.to(valueRef.current, {
      value: targetValue,
      duration,
      ease: 'power2.out',
      onUpdate: () => {
        if (displayRef.current) {
          displayRef.current.textContent = valueRef.current.value.toFixed(decimals)
        }
      },
      onComplete,
    })
  }, [targetValue, duration, decimals, onComplete])

  useLayoutEffect(() => {
    return () => {
      gsap.killTweensOf(valueRef.current)
    }
  }, [])

  return { displayRef, animate, valueRef }
}

/**
 * Hook for text split animation (character by character)
 */
export function useSplitTextAnimation<T extends HTMLElement = HTMLDivElement>(
  options: {
    type?: 'chars' | 'words' | 'lines'
    stagger?: number
    duration?: number
    from?: gsap.TweenVars
  } = {}
) {
  const {
    type = 'chars',
    stagger = 0.03,
    duration = 0.6,
    from = { opacity: 0, y: 50, rotateX: -90 },
  } = options

  const containerRef = useRef<T>(null)
  const splitElementsRef = useRef<Element[]>([])

  const prepareSplit = useCallback(() => {
    if (!containerRef.current) return

    const text = containerRef.current.textContent || ''
    let elements: string[] = []

    switch (type) {
      case 'chars':
        elements = text.split('')
        break
      case 'words':
        elements = text.split(' ')
        break
      case 'lines':
        elements = text.split('\n')
        break
    }

    containerRef.current.innerHTML = elements
      .map((el, i) => `<span class="split-element" style="display:inline-block">${el === ' ' ? '&nbsp;' : el}</span>`)
      .join(type === 'words' ? '&nbsp;' : '')

    splitElementsRef.current = Array.from(
      containerRef.current.querySelectorAll('.split-element')
    )

    // Set initial state
    gsap.set(splitElementsRef.current, from)
  }, [type, from])

  const animate = useCallback(() => {
    if (splitElementsRef.current.length > 0) {
      gsap.to(splitElementsRef.current, {
        opacity: 1,
        y: 0,
        rotateX: 0,
        duration,
        stagger,
        ease: 'back.out(1.7)',
      })
    }
  }, [duration, stagger])

  useLayoutEffect(() => {
    return () => {
      gsap.killTweensOf(splitElementsRef.current)
    }
  }, [])

  return { containerRef, prepareSplit, animate }
}

/**
 * Hook for scroll-triggered animations
 * Note: Requires ScrollTrigger plugin to be registered
 */
export function useScrollTrigger<T extends HTMLElement = HTMLDivElement>(
  animation: gsap.TweenVars,
  triggerOptions: {
    start?: string
    end?: string
    scrub?: boolean | number
    markers?: boolean
  } = {}
) {
  const elementRef = useRef<T>(null)

  useLayoutEffect(() => {
    if (!elementRef.current) return

    // Check if ScrollTrigger is available
    const ScrollTrigger = gsap.plugins?.ScrollTrigger
    if (!ScrollTrigger) {
      console.warn('ScrollTrigger plugin not registered. Import and register it first.')
      return
    }

    const tween = gsap.to(elementRef.current, {
      ...animation,
      scrollTrigger: {
        trigger: elementRef.current,
        start: triggerOptions.start || 'top bottom',
        end: triggerOptions.end || 'bottom top',
        scrub: triggerOptions.scrub ?? false,
        markers: triggerOptions.markers ?? false,
      },
    })

    return () => {
      tween.kill()
    }
  }, [animation, triggerOptions])

  return elementRef
}
