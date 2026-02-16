// Slide Layout
export { SlideWrapper } from './SlideWrapper'
export { SlideLayout, useSlideLayout } from './SlideLayout'

// Text & Animation
export { AnimatedText, AnimatedNumber, AnimatedList } from './AnimatedText'
export { AnimatedNumberWheel } from './AnimatedNumberWheel'


// 3D Elements (React Three Fiber)
export {
  Scene3D,
  Floating3DShapes,
  Icon3D,
  Bar3D,
  Rotating3DText,
} from './ThreeElements'

// 3D Exploded Views (R3F + Theatre.js style animations)
export {
  ExplodedView3D,
  Scene3DDeco,
} from './ExplodedView3D'

// 3D Real Models - uses built-in primitives, no external CDN
export {
  Model3DShowcase,
  Themed3DScene,
  ProductShowcase,
} from './Model3DBuiltIn'

// Unsplash Images (auto-fetch from Unsplash)
export {
  UnsplashImage,
  HeroImage,
  ImageContentSplit,
  ImageGrid,
  BackgroundImage,
  ImageCard,
} from './UnsplashImage'

// Charts
export {
  ChartWrapper,
  SimpleLineChart,
  SimpleBarChart,
  SimplePieChart,
  SimpleAreaChart,
  MetricCard,
  // New chart types
  SimpleRadarChart,
  SimpleFunnelChart,
  SimpleRadialBarChart,
  SimpleScatterChart,
  SimpleComposedChart,
  SimpleTreemap,
  ProgressBar,
  GaugeChart,
} from './Charts'

// 3D Procedural Primitives (for custom 3D scenes)
export {
  // Primitives
  P_RoundedBox,
  P_Cylinder,
  P_Sphere,
  P_Torus,
  P_Box,
  P_Cone,
  P_Icosahedron,
  P_TorusKnot,
  // Animation wrapper
  AnimatedGroup,
  // Templates
  Template_Phone,
  Template_Laptop,
  Template_Car,
  Template_Drone,
  Template_Robot,
  Template_Watch,
  Template_DataGlobe,
  Template_ServerStack,
} from './Procedural3D'

// Phase 3: New 2025 Components

// Kinetic Typography
export { KineticText, TypewriterText } from './KineticText'

// Glow Buttons
export { GlowButton, MagneticButton } from './GlowButton'

// Mesh Gradient Backgrounds
export { MeshGradientBg, GradientOrb, Spotlight } from './MeshGradientBg'

// Timeline Components
export { Timeline, TimelineDots } from './Timeline'
export type { TimelineItem } from './Timeline'

// Team Cards
export { TeamCard, TeamGrid } from './TeamCard'
export type { TeamMember } from './TeamCard'

// Glass Chart Containers
export { GlassChartContainer, MetricGlassCard, GlassCardGrid } from './GlassChartContainer'
