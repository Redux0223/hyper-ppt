# Micro-Interactions & UI Design Research 2024-2025

> A comprehensive guide to subtle details that elevate digital experiences, focusing on modern interaction patterns, hover effects, and feedback animations.

---

## Table of Contents

1. [Button and Card Hover Effects](#1-button-and-card-hover-effects)
2. [Cursor Interactions and Custom Cursors](#2-cursor-interactions-and-custom-cursors)
3. [Loading and Transition States](#3-loading-and-transition-states)
4. [Feedback Animations](#4-feedback-animations)
5. [Magnetic Effects and Parallax](#5-magnetic-effects-and-parallax)
6. [Morphing Shapes and Icons](#6-morphing-shapes-and-icons)
7. [Sound Design in Presentations](#7-sound-design-in-presentations)
8. [Implementation Patterns for Framer Motion](#8-implementation-patterns-for-framer-motion)

---

## 1. Button and Card Hover Effects

### 1.1 Modern Button Hover Patterns

**Elevation Shift (Material Design 3.0)**
The most reliable hover pattern involves subtle elevation changes combined with shadow softening:

```css
/* Base state */
.button-modern {
  transform: translateY(0);
  box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
  transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}

/* Hover state */
.button-modern:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15), 0 2px 4px rgba(0,0,0,0.12);
}

/* Active state - compression feedback */
.button-modern:active {
  transform: translateY(0) scale(0.98);
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}
```

**Shine/Glare Effect (2025 Trend)**
A moving gradient that sweeps across the button on hover:

```css
.button-shine {
  position: relative;
  overflow: hidden;
}

.button-shine::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255,255,255,0.2),
    transparent
  );
  transition: left 0.5s ease;
}

.button-shine:hover::before {
  left: 100%;
}
```

**Border Animation (Awwwards Favorite)**
Animated border that draws itself on hover:

```css
.button-border-draw {
  position: relative;
  border: none;
  background: transparent;
}

.button-border-draw::before,
.button-border-draw::after {
  content: '';
  position: absolute;
  width: 0;
  height: 2px;
  background: currentColor;
  transition: width 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.button-border-draw::before { top: 0; left: 0; }
.button-border-draw::after { bottom: 0; right: 0; }

.button-border-draw:hover::before,
.button-border-draw:hover::after {
  width: 100%;
}
```

### 1.2 Card Hover Innovations

**Perspective Tilt (3D Card Effect)**
Cards that respond to cursor position with subtle 3D rotation:

```typescript
// Framer Motion implementation
const Card3D = ({ children }) => {
  const [rotateX, setRotateX] = useState(0);
  const [rotateY, setRotateY] = useState(0);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

    const rotateX = (e.clientY - centerY) / 20;
    const rotateY = (centerX - e.clientX) / 20;

    setRotateX(rotateX);
    setRotateY(rotateY);
  };

  return (
    <motion.div
      style={{
        transformStyle: 'preserve-3d',
        perspective: 1000,
      }}
      animate={{ rotateX, rotateY }}
      transition={{ type: 'spring', stiffness: 300, damping: 30 }}
      onMouseMove={handleMouseMove}
      onMouseLeave={() => { setRotateX(0); setRotateY(0); }}
    >
      {children}
    </motion.div>
  );
};
```

**Glow Follow Effect**
A radial gradient that follows the cursor within the card:

```typescript
const GlowCard = ({ children }) => {
  const [mousePos, setMousePos] = useState({ x: 50, y: 50 });

  return (
    <motion.div
      className="relative overflow-hidden rounded-xl"
      onMouseMove={(e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        setMousePos({
          x: ((e.clientX - rect.left) / rect.width) * 100,
          y: ((e.clientY - rect.top) / rect.height) * 100,
        });
      }}
      style={{
        background: `radial-gradient(
          circle at ${mousePos.x}% ${mousePos.y}%,
          rgba(59, 130, 246, 0.15) 0%,
          transparent 50%
        )`,
      }}
    >
      {children}
    </motion.div>
  );
};
```

**Border Gradient Animation**
Animated gradient border using conic gradient:

```css
.card-gradient-border {
  position: relative;
  background: #0f172a;
  border-radius: 16px;
}

.card-gradient-border::before {
  content: '';
  position: absolute;
  inset: -2px;
  border-radius: 18px;
  background: conic-gradient(
    from 0deg,
    #3b82f6,
    #8b5cf6,
    #ec4899,
    #f59e0b,
    #3b82f6
  );
  z-index: -1;
  animation: rotate-gradient 4s linear infinite;
}

@keyframes rotate-gradient {
  to { transform: rotate(360deg); }
}
```

### 1.3 Hover Effect Timing Guidelines

| Effect Type | Duration | Easing | Notes |
|:---|:---|:---|:---|
| Color change | 150-200ms | ease-out | Instant recognition |
| Scale transform | 200-250ms | cubic-bezier(0.22, 1, 0.36, 1) | Feels responsive |
| Elevation shift | 200-300ms | ease-out | Natural lift |
| Border animation | 300-400ms | ease-in-out | Deliberate reveal |
| Glow/gradient | 400-500ms | ease | Ambient, non-urgent |

---

## 2. Cursor Interactions and Custom Cursors

### 2.1 Cursor Morphing Patterns

**Contextual Cursor States**

The cursor should communicate affordances:

| Context | Cursor State | Visual |
|:---|:---|:---|
| Default | Small dot (8-12px) | Neutral circle |
| Hovering link | Expand + label | "View" or "Open" text |
| Hovering media | Expand + play icon | Circle with play symbol |
| Draggable | Expand + grab | Hand or arrows |
| Text selection | Shrink + line | Vertical bar |
| Loading | Pulse animation | Breathing circle |

**Implementation with Framer Motion:**

```typescript
const CustomCursor = () => {
  const cursorRef = useRef<HTMLDivElement>(null);
  const [cursorState, setCursorState] = useState<'default' | 'link' | 'media'>('default');

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (cursorRef.current) {
        cursorRef.current.style.transform = `translate(${e.clientX}px, ${e.clientY}px)`;
      }
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  const cursorVariants = {
    default: { scale: 1, width: 12, height: 12 },
    link: { scale: 1.5, width: 80, height: 80 },
    media: { scale: 1.2, width: 60, height: 60 },
  };

  return (
    <motion.div
      ref={cursorRef}
      className="fixed top-0 left-0 pointer-events-none z-[9999] mix-blend-difference"
      variants={cursorVariants}
      animate={cursorState}
      transition={{ type: 'spring', stiffness: 500, damping: 28 }}
    >
      <div className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full bg-white" />
    </motion.div>
  );
};
```

### 2.2 Cursor Trail Effects

**Dot Trail (Subtle)**
Multiple trailing dots that follow the cursor with staggered delays:

```typescript
const CursorTrail = ({ count = 8 }) => {
  const [positions, setPositions] = useState(
    Array(count).fill({ x: 0, y: 0 })
  );

  useEffect(() => {
    let animationId: number;

    const updatePositions = (e: MouseEvent) => {
      setPositions(prev => {
        const newPositions = [...prev];
        newPositions[0] = { x: e.clientX, y: e.clientY };

        for (let i = 1; i < count; i++) {
          const prev = newPositions[i - 1];
          const current = newPositions[i];
          newPositions[i] = {
            x: current.x + (prev.x - current.x) * 0.3,
            y: current.y + (prev.y - current.y) * 0.3,
          };
        }
        return newPositions;
      });
      animationId = requestAnimationFrame(() => {});
    };

    window.addEventListener('mousemove', updatePositions);
    return () => {
      window.removeEventListener('mousemove', updatePositions);
      cancelAnimationFrame(animationId);
    };
  }, [count]);

  return (
    <>
      {positions.map((pos, i) => (
        <div
          key={i}
          className="fixed pointer-events-none rounded-full bg-blue-500"
          style={{
            left: pos.x,
            top: pos.y,
            width: 8 - i * 0.8,
            height: 8 - i * 0.8,
            opacity: 1 - i * 0.1,
            transform: 'translate(-50%, -50%)',
          }}
        />
      ))}
    </>
  );
};
```

### 2.3 Magnetic Cursor Attraction

Elements that subtly pull toward the cursor when nearby:

```typescript
const MagneticElement = ({ children, strength = 0.3 }) => {
  const ref = useRef<HTMLDivElement>(null);
  const [offset, setOffset] = useState({ x: 0, y: 0 });

  const handleMouseMove = (e: React.MouseEvent) => {
    const rect = ref.current?.getBoundingClientRect();
    if (!rect) return;

    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

    const distanceX = e.clientX - centerX;
    const distanceY = e.clientY - centerY;

    setOffset({
      x: distanceX * strength,
      y: distanceY * strength,
    });
  };

  return (
    <motion.div
      ref={ref}
      animate={{ x: offset.x, y: offset.y }}
      transition={{ type: 'spring', stiffness: 150, damping: 15 }}
      onMouseMove={handleMouseMove}
      onMouseLeave={() => setOffset({ x: 0, y: 0 })}
    >
      {children}
    </motion.div>
  );
};
```

---

## 3. Loading and Transition States

### 3.1 Skeleton Loading (Content-Aware)

Modern skeleton loaders match the structure of incoming content:

```typescript
const SkeletonPulse = ({ className }: { className: string }) => (
  <motion.div
    className={`bg-gray-800 rounded ${className}`}
    animate={{
      opacity: [0.5, 0.8, 0.5],
    }}
    transition={{
      duration: 1.5,
      repeat: Infinity,
      ease: 'easeInOut',
    }}
  />
);

const CardSkeleton = () => (
  <div className="space-y-4 p-6">
    <SkeletonPulse className="h-40 w-full" />
    <SkeletonPulse className="h-6 w-3/4" />
    <SkeletonPulse className="h-4 w-1/2" />
    <div className="flex gap-2">
      <SkeletonPulse className="h-8 w-20" />
      <SkeletonPulse className="h-8 w-20" />
    </div>
  </div>
);
```

### 3.2 Progress Indicators

**Determinate Progress (Known Duration)**

```typescript
const CircularProgress = ({ progress, size = 48 }) => {
  const circumference = 2 * Math.PI * (size / 2 - 4);
  const strokeDashoffset = circumference - (progress / 100) * circumference;

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      {/* Background circle */}
      <circle
        cx={size / 2}
        cy={size / 2}
        r={size / 2 - 4}
        fill="none"
        stroke="currentColor"
        strokeWidth={3}
        className="text-gray-700"
      />
      {/* Progress circle */}
      <motion.circle
        cx={size / 2}
        cy={size / 2}
        r={size / 2 - 4}
        fill="none"
        stroke="currentColor"
        strokeWidth={3}
        strokeLinecap="round"
        className="text-blue-500"
        initial={{ strokeDashoffset: circumference }}
        animate={{ strokeDashoffset }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
        style={{ strokeDasharray: circumference }}
      />
    </svg>
  );
};
```

**Indeterminate Progress (Unknown Duration)**

```typescript
const IndeterminateLoader = () => (
  <div className="relative h-1 w-full overflow-hidden bg-gray-800 rounded-full">
    <motion.div
      className="absolute h-full w-1/3 bg-blue-500 rounded-full"
      animate={{
        x: ['-100%', '400%'],
      }}
      transition={{
        duration: 1.5,
        repeat: Infinity,
        ease: [0.65, 0, 0.35, 1],
      }}
    />
  </div>
);
```

### 3.3 Page Transition Patterns

**Shared Element Transitions**
Elements that morph between pages:

```typescript
const PageTransition = ({ children, layoutId }) => (
  <motion.div
    layoutId={layoutId}
    initial={{ opacity: 0, scale: 0.9 }}
    animate={{ opacity: 1, scale: 1 }}
    exit={{ opacity: 0, scale: 0.9 }}
    transition={{
      type: 'spring',
      stiffness: 300,
      damping: 30,
    }}
  >
    {children}
  </motion.div>
);
```

**Slide Transitions (For Presentations)**

```typescript
const slideVariants = {
  enter: (direction: number) => ({
    x: direction > 0 ? '100%' : '-100%',
    opacity: 0,
  }),
  center: {
    x: 0,
    opacity: 1,
  },
  exit: (direction: number) => ({
    x: direction < 0 ? '100%' : '-100%',
    opacity: 0,
  }),
};

const SlideTransition = ({ children, direction }) => (
  <motion.div
    custom={direction}
    variants={slideVariants}
    initial="enter"
    animate="center"
    exit="exit"
    transition={{
      x: { type: 'spring', stiffness: 300, damping: 30 },
      opacity: { duration: 0.2 },
    }}
  >
    {children}
  </motion.div>
);
```

### 3.4 Micro-Loading States

**Button Loading State**

```typescript
const LoadingButton = ({ isLoading, children, ...props }) => (
  <motion.button
    {...props}
    disabled={isLoading}
    className="relative overflow-hidden"
  >
    <motion.span
      animate={{ opacity: isLoading ? 0 : 1 }}
      transition={{ duration: 0.15 }}
    >
      {children}
    </motion.span>

    {isLoading && (
      <motion.div
        className="absolute inset-0 flex items-center justify-center"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <motion.div
          className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full"
          animate={{ rotate: 360 }}
          transition={{ duration: 0.8, repeat: Infinity, ease: 'linear' }}
        />
      </motion.div>
    )}
  </motion.button>
);
```

---

## 4. Feedback Animations

### 4.1 Success Feedback

**Checkmark Animation**

```typescript
const SuccessCheck = ({ isVisible }) => (
  <motion.svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    initial="hidden"
    animate={isVisible ? 'visible' : 'hidden'}
  >
    <motion.circle
      cx="12"
      cy="12"
      r="10"
      fill="none"
      stroke="#22c55e"
      strokeWidth="2"
      variants={{
        hidden: { pathLength: 0 },
        visible: { pathLength: 1 },
      }}
      transition={{ duration: 0.3 }}
    />
    <motion.path
      d="M7 12l3 3 7-7"
      fill="none"
      stroke="#22c55e"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      variants={{
        hidden: { pathLength: 0 },
        visible: { pathLength: 1 },
      }}
      transition={{ duration: 0.3, delay: 0.2 }}
    />
  </motion.svg>
);
```

**Confetti Burst**

```typescript
const ConfettiPiece = ({ index, total }) => {
  const angle = (index / total) * 360;
  const distance = 80 + Math.random() * 40;

  return (
    <motion.div
      className="absolute w-2 h-2 rounded-full"
      style={{
        backgroundColor: ['#3b82f6', '#22c55e', '#f59e0b', '#ec4899'][index % 4],
      }}
      initial={{ x: 0, y: 0, scale: 0, opacity: 1 }}
      animate={{
        x: Math.cos((angle * Math.PI) / 180) * distance,
        y: Math.sin((angle * Math.PI) / 180) * distance,
        scale: [0, 1, 0],
        opacity: [1, 1, 0],
      }}
      transition={{
        duration: 0.6,
        ease: [0.22, 1, 0.36, 1],
      }}
    />
  );
};

const Confetti = ({ isActive }) => (
  <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
    {isActive && Array.from({ length: 12 }).map((_, i) => (
      <ConfettiPiece key={i} index={i} total={12} />
    ))}
  </div>
);
```

### 4.2 Error Feedback

**Shake Animation**

```typescript
const ShakeOnError = ({ hasError, children }) => (
  <motion.div
    animate={hasError ? {
      x: [0, -10, 10, -10, 10, 0],
    } : {}}
    transition={{ duration: 0.4, ease: 'easeInOut' }}
  >
    {children}
  </motion.div>
);
```

**Error Pulse**

```typescript
const ErrorPulse = ({ isVisible }) => (
  <motion.div
    className="absolute inset-0 rounded-lg border-2 border-red-500"
    initial={{ opacity: 0, scale: 1 }}
    animate={isVisible ? {
      opacity: [0, 0.5, 0],
      scale: [1, 1.05, 1],
    } : {}}
    transition={{ duration: 0.4 }}
  />
);
```

### 4.3 Interaction Feedback

**Ripple Effect (Material Design)**

```typescript
const RippleEffect = ({ x, y, size }) => (
  <motion.span
    className="absolute rounded-full bg-white/30 pointer-events-none"
    style={{
      left: x - size / 2,
      top: y - size / 2,
      width: size,
      height: size,
    }}
    initial={{ scale: 0, opacity: 0.5 }}
    animate={{ scale: 2, opacity: 0 }}
    transition={{ duration: 0.6, ease: 'easeOut' }}
  />
);

const RippleButton = ({ children, ...props }) => {
  const [ripples, setRipples] = useState([]);

  const handleClick = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const newRipple = {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
      size,
      id: Date.now(),
    };

    setRipples(prev => [...prev, newRipple]);
    setTimeout(() => {
      setRipples(prev => prev.filter(r => r.id !== newRipple.id));
    }, 600);
  };

  return (
    <button {...props} onClick={handleClick} className="relative overflow-hidden">
      {children}
      {ripples.map(ripple => (
        <RippleEffect key={ripple.id} {...ripple} />
      ))}
    </button>
  );
};
```

**Haptic Visual Feedback**
Simulating physical feedback through visual motion:

```typescript
const HapticButton = ({ children }) => (
  <motion.button
    whileHover={{ scale: 1.02 }}
    whileTap={{
      scale: 0.95,
      transition: { duration: 0.1 }
    }}
    transition={{ type: 'spring', stiffness: 400, damping: 17 }}
  >
    {children}
  </motion.button>
);
```

---

## 5. Magnetic Effects and Parallax

### 5.1 Magnetic Button Effect

Elements that subtly attract toward the cursor:

```typescript
const MagneticButton = ({ children }) => {
  const ref = useRef<HTMLButtonElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const handleMouseMove = (e: React.MouseEvent) => {
    const rect = ref.current?.getBoundingClientRect();
    if (!rect) return;

    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

    x.set((e.clientX - centerX) * 0.2);
    y.set((e.clientY - centerY) * 0.2);
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  return (
    <motion.button
      ref={ref}
      style={{ x, y }}
      transition={{ type: 'spring', stiffness: 150, damping: 15 }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      className="relative"
    >
      {children}
    </motion.button>
  );
};
```

### 5.2 Multi-Layer Parallax

**Depth-Based Parallax**

```typescript
const ParallaxContainer = ({ children, layers }) => {
  const { scrollY } = useScroll();

  return (
    <div className="relative overflow-hidden">
      {layers.map((layer, index) => {
        const speed = (layers.length - index) * 0.1;
        const y = useTransform(scrollY, [0, 1000], [0, -100 * speed]);

        return (
          <motion.div
            key={index}
            style={{ y }}
            className="absolute inset-0"
          >
            {layer}
          </motion.div>
        );
      })}
      {children}
    </div>
  );
};
```

**Mouse-Based Parallax**

```typescript
const MouseParallax = ({ children, depth = 1 }) => {
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      const centerX = window.innerWidth / 2;
      const centerY = window.innerHeight / 2;

      setMousePos({
        x: (e.clientX - centerX) / centerX,
        y: (e.clientY - centerY) / centerY,
      });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  return (
    <motion.div
      animate={{
        x: mousePos.x * 20 * depth,
        y: mousePos.y * 20 * depth,
      }}
      transition={{ type: 'spring', stiffness: 100, damping: 30 }}
    >
      {children}
    </motion.div>
  );
};
```

### 5.3 Floating Elements

**Organic Float Animation**

```typescript
const FloatingElement = ({ children, delay = 0 }) => (
  <motion.div
    animate={{
      y: [0, -15, 0],
      rotate: [-1, 1, -1],
    }}
    transition={{
      duration: 6,
      delay,
      repeat: Infinity,
      ease: 'easeInOut',
    }}
  >
    {children}
  </motion.div>
);
```

**Physics-Based Float**

```typescript
const PhysicsFloat = ({ children }) => {
  const springConfig = { stiffness: 100, damping: 10, mass: 1 };

  return (
    <motion.div
      animate={{
        y: [0, -20, 0],
      }}
      transition={{
        duration: 4,
        repeat: Infinity,
        ease: 'easeInOut',
        ...springConfig,
      }}
    >
      {children}
    </motion.div>
  );
};
```

---

## 6. Morphing Shapes and Icons

### 6.1 SVG Path Morphing

**Icon Transitions (Hamburger to X)**

```typescript
const MenuIcon = ({ isOpen }) => (
  <motion.svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
  >
    <motion.path
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      animate={{
        d: isOpen
          ? 'M 6 6 L 18 18'
          : 'M 4 6 L 20 6',
      }}
      transition={{ duration: 0.3 }}
    />
    <motion.path
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      animate={{
        d: 'M 4 12 L 20 12',
        opacity: isOpen ? 0 : 1,
      }}
      transition={{ duration: 0.2 }}
    />
    <motion.path
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      animate={{
        d: isOpen
          ? 'M 6 18 L 18 6'
          : 'M 4 18 L 20 18',
      }}
      transition={{ duration: 0.3 }}
    />
  </motion.svg>
);
```

### 6.2 Shape Morphing

**Blob Morphing**

```typescript
const MorphingBlob = () => {
  const paths = [
    'M 50,20 C 80,20 100,50 100,80 C 100,110 70,130 50,130 C 30,130 0,110 0,80 C 0,50 20,20 50,20',
    'M 50,10 C 90,10 110,40 110,70 C 110,100 80,140 50,140 C 20,140 -10,100 -10,70 C -10,40 10,10 50,10',
    'M 50,30 C 70,30 90,60 90,90 C 90,120 60,120 50,120 C 40,120 10,120 10,90 C 10,60 30,30 50,30',
  ];

  return (
    <motion.svg viewBox="-20 0 140 150">
      <motion.path
        fill="url(#gradient)"
        animate={{
          d: paths,
        }}
        transition={{
          duration: 8,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
      />
      <defs>
        <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#3b82f6" />
          <stop offset="100%" stopColor="#8b5cf6" />
        </linearGradient>
      </defs>
    </motion.svg>
  );
};
```

### 6.3 Layout Morphing

**Expanding Card to Modal**

```typescript
const ExpandingCard = ({ isExpanded, children }) => (
  <motion.div
    layout
    animate={{
      width: isExpanded ? '80vw' : '300px',
      height: isExpanded ? '80vh' : '200px',
      borderRadius: isExpanded ? 24 : 16,
    }}
    transition={{
      type: 'spring',
      stiffness: 300,
      damping: 30,
    }}
    className="bg-gray-900 overflow-hidden"
  >
    <motion.div layout>{children}</motion.div>
  </motion.div>
);
```

---

## 7. Sound Design in Presentations

### 7.1 Audio Feedback Principles

**When to Use Sound:**

| Action | Sound Type | Duration | Volume |
|:---|:---|:---|:---|
| Page transition | Soft whoosh | 200-300ms | 20-30% |
| Button click | Subtle click | 50-100ms | 15-25% |
| Success | Rising chime | 300-400ms | 25-35% |
| Error | Low thud | 150-200ms | 20-30% |
| Notification | Bell/ping | 200-300ms | 30-40% |
| Hover (rare) | Soft tick | 30-50ms | 10-15% |

### 7.2 Implementation with Web Audio API

```typescript
class AudioFeedback {
  private context: AudioContext | null = null;
  private enabled = true;

  private getContext() {
    if (!this.context) {
      this.context = new AudioContext();
    }
    return this.context;
  }

  async playClick() {
    if (!this.enabled) return;

    const ctx = this.getContext();
    const oscillator = ctx.createOscillator();
    const gainNode = ctx.createGain();

    oscillator.connect(gainNode);
    gainNode.connect(ctx.destination);

    oscillator.type = 'sine';
    oscillator.frequency.value = 800;

    gainNode.gain.setValueAtTime(0.15, ctx.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.1);

    oscillator.start(ctx.currentTime);
    oscillator.stop(ctx.currentTime + 0.1);
  }

  async playSuccess() {
    if (!this.enabled) return;

    const ctx = this.getContext();
    const notes = [523, 659, 784]; // C5, E5, G5 - major chord

    notes.forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.type = 'sine';
      osc.frequency.value = freq;

      const startTime = ctx.currentTime + i * 0.1;
      gain.gain.setValueAtTime(0.1, startTime);
      gain.gain.exponentialRampToValueAtTime(0.001, startTime + 0.3);

      osc.start(startTime);
      osc.stop(startTime + 0.3);
    });
  }

  async playWhoosh() {
    if (!this.enabled) return;

    const ctx = this.getContext();
    const bufferSize = ctx.sampleRate * 0.3;
    const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const data = buffer.getChannelData(0);

    // Generate filtered noise for whoosh
    for (let i = 0; i < bufferSize; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.sin((i / bufferSize) * Math.PI);
    }

    const source = ctx.createBufferSource();
    const filter = ctx.createBiquadFilter();
    const gain = ctx.createGain();

    source.buffer = buffer;
    filter.type = 'bandpass';
    filter.frequency.value = 1000;
    filter.Q.value = 0.5;

    source.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);

    gain.gain.setValueAtTime(0.2, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.3);

    source.start();
  }

  toggle(enabled: boolean) {
    this.enabled = enabled;
  }
}

export const audio = new AudioFeedback();
```

### 7.3 Sound Design Best Practices

1. **Always provide a mute option** - Respect user preferences
2. **Keep sounds short** - Under 500ms for UI feedback
3. **Use subtle frequencies** - Avoid harsh high or low frequencies
4. **Match visual timing** - Sound should sync with animation peaks
5. **Consider context** - Presentations may be in quiet environments
6. **Preload sounds** - Avoid latency on first interaction
7. **Test on speakers** - Phone speakers distort certain frequencies

---

## 8. Implementation Patterns for Framer Motion

### 8.1 Reusable Animation Variants

```typescript
// variants.ts
export const fadeInUp = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 },
};

export const fadeInLeft = {
  hidden: { opacity: 0, x: -20 },
  visible: { opacity: 1, x: 0 },
};

export const scaleIn = {
  hidden: { opacity: 0, scale: 0.9 },
  visible: { opacity: 1, scale: 1 },
};

export const staggerContainer = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
    },
  },
};

export const slideTransition = {
  type: 'spring',
  stiffness: 300,
  damping: 30,
};

export const smoothTransition = {
  duration: 0.5,
  ease: [0.22, 1, 0.36, 1],
};
```

### 8.2 Custom Hooks for Animations

```typescript
// useAnimatedValue.ts
export const useAnimatedValue = (
  value: number,
  duration: number = 1000
) => {
  const [displayValue, setDisplayValue] = useState(0);

  useEffect(() => {
    const startTime = Date.now();
    const startValue = displayValue;

    const animate = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);

      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);

      setDisplayValue(startValue + (value - startValue) * eased);

      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };

    requestAnimationFrame(animate);
  }, [value, duration]);

  return displayValue;
};

// useInView.ts
export const useInView = (threshold = 0.1) => {
  const ref = useRef<HTMLElement>(null);
  const [isInView, setIsInView] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => setIsInView(entry.isIntersecting),
      { threshold }
    );

    if (ref.current) {
      observer.observe(ref.current);
    }

    return () => observer.disconnect();
  }, [threshold]);

  return [ref, isInView] as const;
};
```

### 8.3 Performance Optimization

**GPU-Accelerated Properties**
Only animate these for 60fps performance:
- `transform` (translate, scale, rotate)
- `opacity`

**Avoid animating:**
- `width`, `height` (use scale instead)
- `margin`, `padding` (use transform instead)
- `box-shadow` (causes repaints)
- `border-radius` (causes repaints)

**Will-Change Optimization:**

```typescript
const OptimizedMotion = ({ children }) => (
  <motion.div
    style={{ willChange: 'transform, opacity' }}
    // Only apply will-change when animating
    onAnimationStart={(e) => {
      e.target.style.willChange = 'transform, opacity';
    }}
    onAnimationComplete={(e) => {
      e.target.style.willChange = 'auto';
    }}
  >
    {children}
  </motion.div>
);
```

### 8.4 Reduced Motion Support

```typescript
const useReducedMotion = () => {
  const [reducedMotion, setReducedMotion] = useState(false);

  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    setReducedMotion(mediaQuery.matches);

    const handler = (e: MediaQueryListEvent) => setReducedMotion(e.matches);
    mediaQuery.addEventListener('change', handler);
    return () => mediaQuery.removeEventListener('change', handler);
  }, []);

  return reducedMotion;
};

// Usage
const AnimatedComponent = ({ children }) => {
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      initial={reducedMotion ? false : { opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={reducedMotion ? { duration: 0 } : { duration: 0.5 }}
    >
      {children}
    </motion.div>
  );
};
```

---

## Quick Reference: Timing Cheat Sheet

| Interaction Type | Duration | Easing |
|:---|:---|:---|
| Hover feedback | 150-200ms | ease-out |
| Click feedback | 100-150ms | ease-out |
| Page transition | 400-600ms | cubic-bezier(0.22, 1, 0.36, 1) |
| Modal open | 300-400ms | ease-out |
| Modal close | 200-300ms | ease-in |
| Toast appear | 300ms | spring |
| Toast dismiss | 200ms | ease-in |
| Skeleton pulse | 1.5-2s | ease-in-out |
| Float animation | 4-6s | ease-in-out |
| Stagger delay | 50-100ms | - |

---

## Recommended Resources

### Design Systems with Excellent Micro-Interactions
- Linear (https://linear.app) - Keyboard shortcuts, command palette
- Stripe (https://stripe.com) - Gradient animations, hover states
- Vercel (https://vercel.com) - Page transitions, loading states
- Raycast (https://raycast.com) - Speed, keyboard-first design
- Arc Browser - Tab management, spaces animation

### Animation Libraries
- Framer Motion (React)
- GSAP (Advanced timeline control)
- Lottie (After Effects animations)
- Theatre.js (Timeline-based 3D animation)
- React Spring (Physics-based)

### Learning Resources
- Motion Design School
- School of Motion
- Awwwards (Collections)
- Codrops (Tutorials)

---

*Document created for Hyper-PPT Module - Last updated: December 2024*
