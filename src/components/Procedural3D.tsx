/**
 * Procedural3D - 模块化3D组件库
 * 
 * 设计理念：
 * 1. 原子化原语 (Primitives) - AI可直接使用的基础形状
 * 2. 预设模型模板 (Templates) - AI可复制并修改的完整模型
 * 3. 组合容器 (Containers) - 统一的3D场景包装器
 * 
 * AI使用方式：
 * - 简单场景：直接使用 <Scene3D preset="tech-product" />
 * - 自定义场景：复制模板代码，修改参数/添加原语
 */

import { useRef, Suspense, ReactNode } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { 
  OrbitControls, 
  Float, 
  PresentationControls, 
  Stage, 
  RoundedBox, 
  Cylinder, 
  Sphere, 
  Torus,
  Box,
  Cone,
  Ring,
  Dodecahedron,
  Icosahedron,
  Octahedron,
  Tetrahedron,
  TorusKnot,
  Environment,
  ContactShadows,
  Center
} from '@react-three/drei'
import { motion } from 'framer-motion'
import * as THREE from 'three'

// ============================================================
// 第一层：原子化原语 (Atomic Primitives)
// AI可以直接组合这些原语创建自定义模型
// ============================================================

interface PrimitiveProps {
  position?: [number, number, number]
  rotation?: [number, number, number]
  scale?: number | [number, number, number]
  color?: string
  metalness?: number
  roughness?: number
  emissive?: string
  emissiveIntensity?: number
  opacity?: number
  transparent?: boolean
}

/** 圆角立方体 - 最常用的基础形状 */
export function P_RoundedBox({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  emissive,
  emissiveIntensity = 0,
  opacity = 1,
  transparent = false,
  width = 1,
  height = 1,
  depth = 1,
  radius = 0.1
}: PrimitiveProps & { width?: number; height?: number; depth?: number; radius?: number }) {
  return (
    <RoundedBox 
      args={[width, height, depth]} 
      radius={radius} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial 
        color={color} 
        metalness={metalness} 
        roughness={roughness}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
        opacity={opacity}
        transparent={transparent}
      />
    </RoundedBox>
  )
}

/** 圆柱体 */
export function P_Cylinder({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  emissive,
  emissiveIntensity = 0,
  opacity = 1,
  transparent = false,
  radiusTop = 0.5,
  radiusBottom = 0.5,
  height = 1,
  segments = 32
}: PrimitiveProps & { radiusTop?: number; radiusBottom?: number; height?: number; segments?: number }) {
  return (
    <Cylinder 
      args={[radiusTop, radiusBottom, height, segments]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial 
        color={color} 
        metalness={metalness} 
        roughness={roughness}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
        opacity={opacity}
        transparent={transparent}
      />
    </Cylinder>
  )
}

/** 球体 */
export function P_Sphere({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  emissive,
  emissiveIntensity = 0,
  opacity = 1,
  transparent = false,
  radius = 0.5,
  segments = 32
}: PrimitiveProps & { radius?: number; segments?: number }) {
  return (
    <Sphere 
      args={[radius, segments, segments]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial 
        color={color} 
        metalness={metalness} 
        roughness={roughness}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
        opacity={opacity}
        transparent={transparent}
      />
    </Sphere>
  )
}

/** 圆环 */
export function P_Torus({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  emissive,
  emissiveIntensity = 0,
  opacity = 1,
  transparent = false,
  radius = 0.5,
  tube = 0.2,
  radialSegments = 16,
  tubularSegments = 32
}: PrimitiveProps & { radius?: number; tube?: number; radialSegments?: number; tubularSegments?: number }) {
  return (
    <Torus 
      args={[radius, tube, radialSegments, tubularSegments]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial 
        color={color} 
        metalness={metalness} 
        roughness={roughness}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
        opacity={opacity}
        transparent={transparent}
      />
    </Torus>
  )
}

/** 锥体 */
export function P_Cone({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  radius = 0.5,
  height = 1,
  segments = 32
}: PrimitiveProps & { radius?: number; height?: number; segments?: number }) {
  return (
    <Cone 
      args={[radius, height, segments]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial color={color} metalness={metalness} roughness={roughness} />
    </Cone>
  )
}

/** 立方体 */
export function P_Box({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.5,
  roughness = 0.5,
  width = 1,
  height = 1,
  depth = 1
}: PrimitiveProps & { width?: number; height?: number; depth?: number }) {
  return (
    <Box 
      args={[width, height, depth]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial color={color} metalness={metalness} roughness={roughness} />
    </Box>
  )
}

/** 二十面体 - 科技感球体 */
export function P_Icosahedron({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.8,
  roughness = 0.2,
  radius = 1,
  detail = 0,
  wireframe = false
}: PrimitiveProps & { radius?: number; detail?: number; wireframe?: boolean }) {
  return (
    <Icosahedron 
      args={[radius, detail]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial color={color} metalness={metalness} roughness={roughness} wireframe={wireframe} />
    </Icosahedron>
  )
}

/** 环面纽结 - 复杂曲面 */
export function P_TorusKnot({ 
  position = [0, 0, 0], 
  rotation = [0, 0, 0],
  scale = 1,
  color = '#3b82f6',
  metalness = 0.8,
  roughness = 0.2,
  radius = 1,
  tube = 0.3,
  tubularSegments = 64,
  radialSegments = 8,
  p = 2,
  q = 3
}: PrimitiveProps & { radius?: number; tube?: number; tubularSegments?: number; radialSegments?: number; p?: number; q?: number }) {
  return (
    <TorusKnot 
      args={[radius, tube, tubularSegments, radialSegments, p, q]} 
      position={position} 
      rotation={rotation}
      scale={scale}
    >
      <meshStandardMaterial color={color} metalness={metalness} roughness={roughness} />
    </TorusKnot>
  )
}

// ============================================================
// 第二层：动画包装器 (Animation Wrappers)
// ============================================================

interface AnimatedGroupProps {
  children: ReactNode
  autoRotate?: boolean
  rotateSpeed?: number
  float?: boolean
  floatIntensity?: number
  hover?: boolean
}

/** 自动旋转+悬浮动画包装器 */
export function AnimatedGroup({ 
  children, 
  autoRotate = true, 
  rotateSpeed = 0.3,
  float = true,
  floatIntensity = 0.4,
  hover = false
}: AnimatedGroupProps) {
  const groupRef = useRef<THREE.Group>(null)
  
  useFrame((state) => {
    if (groupRef.current && autoRotate) {
      groupRef.current.rotation.y = state.clock.elapsedTime * rotateSpeed
    }
    if (groupRef.current && hover) {
      groupRef.current.position.y = Math.sin(state.clock.elapsedTime * 2) * 0.1
    }
  })

  const content = <group ref={groupRef}>{children}</group>
  
  return float ? <Float floatIntensity={floatIntensity}>{content}</Float> : content
}

// ============================================================
// 第三层：预设模型模板 (Model Templates)
// AI可以复制这些模板并修改
// ============================================================

/** 模板：智能手机 */
export function Template_Phone({ color = '#1e293b', screenColor = '#0ea5e9' }) {
  return (
    <AnimatedGroup rotateSpeed={0.4}>
      <group scale={1.5}>
        {/* 机身 */}
        <P_RoundedBox width={0.8} height={1.6} depth={0.08} radius={0.08} color={color} metalness={0.9} roughness={0.1} />
        {/* 屏幕 */}
        <P_RoundedBox width={0.7} height={1.45} depth={0.01} radius={0.05} position={[0, 0, 0.045]} color={screenColor} emissive={screenColor} emissiveIntensity={0.2} />
        {/* 摄像头 */}
        <P_Cylinder radiusTop={0.05} radiusBottom={0.05} height={0.02} position={[0.25, 0.65, -0.05]} rotation={[Math.PI/2, 0, 0]} color="#1a1a1a" metalness={0.9} roughness={0.1} />
      </group>
    </AnimatedGroup>
  )
}

/** 模板：笔记本电脑 */
export function Template_Laptop({ color = '#1e293b', screenColor = '#0ea5e9' }) {
  return (
    <AnimatedGroup rotateSpeed={0.3}>
      <group scale={1.2}>
        {/* 底座 */}
        <P_RoundedBox width={2.4} height={0.08} depth={1.6} radius={0.02} color={color} metalness={0.9} roughness={0.1} />
        {/* 键盘区 */}
        <P_RoundedBox width={2.2} height={0.02} depth={1.4} radius={0.01} position={[0, 0.05, 0]} color="#374151" metalness={0.5} roughness={0.5} />
        {/* 屏幕 */}
        <group position={[0, 0.8, -0.75]} rotation={[-0.3, 0, 0]}>
          <P_RoundedBox width={2.4} height={1.5} depth={0.05} radius={0.02} color={color} metalness={0.9} roughness={0.1} />
          <P_RoundedBox width={2.2} height={1.3} depth={0.01} radius={0.01} position={[0, 0, 0.03]} color={screenColor} emissive={screenColor} emissiveIntensity={0.3} />
        </group>
      </group>
    </AnimatedGroup>
  )
}

/** 模板：汽车 */
export function Template_Car({ color = '#3b82f6' }) {
  return (
    <AnimatedGroup rotateSpeed={0.3}>
      <group scale={0.8}>
        {/* 车身 */}
        <P_RoundedBox width={3} height={0.8} depth={1.4} radius={0.15} position={[0, 0.5, 0]} color={color} metalness={0.8} roughness={0.2} />
        {/* 车顶 */}
        <P_RoundedBox width={1.8} height={0.7} depth={1.2} radius={0.2} position={[0.2, 1.1, 0]} color="#1e293b" metalness={0.9} roughness={0.1} />
        {/* 车轮 */}
        {[[-1, 0, 0.7], [-1, 0, -0.7], [1, 0, 0.7], [1, 0, -0.7]].map((pos, i) => (
          <P_Cylinder key={i} radiusTop={0.35} radiusBottom={0.35} height={0.2} position={pos as [number, number, number]} rotation={[Math.PI/2, 0, 0]} color="#1a1a1a" metalness={0.3} roughness={0.8} />
        ))}
        {/* 车灯 */}
        <P_Sphere radius={0.12} position={[1.5, 0.5, 0.5]} color="#fef3c7" emissive="#fef3c7" emissiveIntensity={0.5} />
        <P_Sphere radius={0.12} position={[1.5, 0.5, -0.5]} color="#fef3c7" emissive="#fef3c7" emissiveIntensity={0.5} />
      </group>
    </AnimatedGroup>
  )
}

/** 模板：无人机 */
export function Template_Drone({ color = '#1e293b' }) {
  return (
    <AnimatedGroup rotateSpeed={0.2} hover>
      <group scale={1.2}>
        {/* 机身 */}
        <P_RoundedBox width={0.6} height={0.15} depth={0.4} radius={0.05} color={color} metalness={0.8} roughness={0.2} />
        {/* 摄像头 */}
        <P_Sphere radius={0.1} position={[0.15, -0.12, 0]} color="#374151" metalness={0.9} roughness={0.1} />
        {/* 四个旋翼 */}
        {[[0.8, 0, 0.8], [0.8, 0, -0.8], [-0.8, 0, 0.8], [-0.8, 0, -0.8]].map((pos, i) => (
          <group key={i}>
            <P_Cylinder radiusTop={0.08} radiusBottom={0.1} height={0.1} position={pos as [number, number, number]} color="#374151" metalness={0.8} roughness={0.2} />
            <P_Torus radius={0.25} tube={0.02} position={[pos[0], 0.08, pos[2]]} rotation={[Math.PI/2, 0, 0]} color="#64748b" opacity={0.6} transparent />
          </group>
        ))}
      </group>
    </AnimatedGroup>
  )
}

/** 模板：机器人 */
export function Template_Robot({ color = '#3b82f6', eyeColor = '#22c55e' }) {
  return (
    <AnimatedGroup rotateSpeed={0.3}>
      <group scale={0.8}>
        {/* 头部 */}
        <P_RoundedBox width={0.8} height={0.6} depth={0.6} radius={0.1} position={[0, 1.8, 0]} color={color} metalness={0.7} roughness={0.3} />
        {/* 眼睛 */}
        <P_Sphere radius={0.1} position={[-0.2, 1.85, 0.31]} color={eyeColor} emissive={eyeColor} emissiveIntensity={0.8} />
        <P_Sphere radius={0.1} position={[0.2, 1.85, 0.31]} color={eyeColor} emissive={eyeColor} emissiveIntensity={0.8} />
        {/* 脖子 */}
        <P_Cylinder radiusTop={0.15} radiusBottom={0.2} height={0.3} position={[0, 1.35, 0]} color="#64748b" metalness={0.8} roughness={0.2} />
        {/* 身体 */}
        <P_RoundedBox width={1} height={1.2} depth={0.6} radius={0.1} position={[0, 0.6, 0]} color={color} metalness={0.7} roughness={0.3} />
        {/* 胸部指示灯 */}
        <P_Torus radius={0.15} tube={0.05} position={[0, 0.8, 0.31]} rotation={[Math.PI/2, 0, 0]} color="#0ea5e9" emissive="#0ea5e9" emissiveIntensity={0.5} />
      </group>
    </AnimatedGroup>
  )
}

/** 模板：智能手表 */
export function Template_Watch({ color = '#1e293b', screenColor = '#22c55e' }) {
  return (
    <AnimatedGroup rotateSpeed={0.4}>
      <group scale={2}>
        {/* 表身 */}
        <P_RoundedBox width={0.5} height={0.6} depth={0.12} radius={0.1} color={color} metalness={0.9} roughness={0.1} />
        {/* 屏幕 */}
        <P_RoundedBox width={0.4} height={0.5} depth={0.01} radius={0.08} position={[0, 0, 0.065]} color={screenColor} emissive={screenColor} emissiveIntensity={0.3} />
        {/* 表冠 */}
        <P_Cylinder radiusTop={0.04} radiusBottom={0.04} height={0.08} position={[0.29, 0.1, 0]} rotation={[0, 0, Math.PI/2]} color="#a3a3a3" metalness={0.9} roughness={0.1} />
      </group>
    </AnimatedGroup>
  )
}

/** 模板：数据球体 - 抽象科技感 */
export function Template_DataGlobe({ color = '#3b82f6' }) {
  return (
    <AnimatedGroup rotateSpeed={0.5}>
      <group>
        {/* 核心球 */}
        <P_Icosahedron radius={0.8} detail={1} color={color} metalness={0.9} roughness={0.1} />
        {/* 外圈 */}
        <P_Torus radius={1.2} tube={0.02} rotation={[Math.PI/2, 0, 0]} color={color} metalness={0.8} roughness={0.2} />
        <P_Torus radius={1.4} tube={0.02} rotation={[Math.PI/3, Math.PI/4, 0]} color={color} opacity={0.6} transparent metalness={0.8} roughness={0.2} />
        <P_Torus radius={1.6} tube={0.02} rotation={[Math.PI/4, -Math.PI/3, 0]} color={color} opacity={0.4} transparent metalness={0.8} roughness={0.2} />
        {/* 数据点 */}
        {[...Array(8)].map((_, i) => {
          const angle = (i / 8) * Math.PI * 2
          return (
            <P_Sphere 
              key={i} 
              radius={0.08} 
              position={[Math.cos(angle) * 1.2, Math.sin(angle) * 0.3, Math.sin(angle) * 1.2]} 
              color="#22c55e" 
              emissive="#22c55e" 
              emissiveIntensity={0.5} 
            />
          )
        })}
      </group>
    </AnimatedGroup>
  )
}

/** 模板：服务器架构 */
export function Template_ServerStack({ color = '#374151' }) {
  return (
    <AnimatedGroup rotateSpeed={0.2}>
      <group scale={0.8}>
        {/* 服务器单元 */}
        {[0, 1, 2].map((i) => (
          <group key={i} position={[0, i * 0.6 - 0.6, 0]}>
            <P_RoundedBox width={2} height={0.5} depth={1} radius={0.05} color={color} metalness={0.7} roughness={0.3} />
            {/* 指示灯 */}
            <P_Sphere radius={0.05} position={[0.8, 0, 0.51]} color="#22c55e" emissive="#22c55e" emissiveIntensity={0.8} />
            <P_Sphere radius={0.05} position={[0.6, 0, 0.51]} color="#3b82f6" emissive="#3b82f6" emissiveIntensity={0.5} />
            {/* 通风孔 */}
            {[-0.5, -0.2, 0.1].map((x, j) => (
              <P_RoundedBox key={j} width={0.2} height={0.3} depth={0.02} position={[x, 0, 0.51]} color="#1a1a1a" metalness={0.5} roughness={0.8} />
            ))}
          </group>
        ))}
      </group>
    </AnimatedGroup>
  )
}

/** 模板：抽象DNA螺旋 */
export function Template_DNA({ color1 = '#3b82f6', color2 = '#22c55e' }) {
  const points: [number, number, number, string][] = []
  for (let i = 0; i < 20; i++) {
    const t = i / 20 * Math.PI * 4
    const y = (i - 10) * 0.15
    points.push([Math.cos(t) * 0.5, y, Math.sin(t) * 0.5, color1])
    points.push([Math.cos(t + Math.PI) * 0.5, y, Math.sin(t + Math.PI) * 0.5, color2])
  }
  
  return (
    <AnimatedGroup rotateSpeed={0.4}>
      <group>
        {points.map((p, i) => (
          <P_Sphere key={i} radius={0.08} position={[p[0], p[1], p[2]]} color={p[3]} metalness={0.8} roughness={0.2} />
        ))}
        {/* 连接杆 */}
        {[...Array(10)].map((_, i) => {
          const y = (i * 2 - 10) * 0.15
          return (
            <P_Cylinder key={i} radiusTop={0.02} radiusBottom={0.02} height={1} position={[0, y, 0]} rotation={[0, 0, Math.PI/2]} color="#64748b" metalness={0.5} roughness={0.5} />
          )
        })}
      </group>
    </AnimatedGroup>
  )
}

// ============================================================
// 第四层：场景容器 (Scene Container)
// 统一的3D渲染容器，包含性能优化
// ============================================================

interface Scene3DProps {
  children?: ReactNode
  preset?: 'phone' | 'laptop' | 'car' | 'drone' | 'robot' | 'watch' | 'data-globe' | 'server' | 'dna'
  environment?: 'studio' | 'city' | 'sunset' | 'dawn' | 'night' | 'warehouse' | 'forest' | 'apartment' | 'park' | 'lobby'
  color?: string
  title?: string
  subtitle?: string
  className?: string
  showControls?: boolean
  frameloop?: 'always' | 'demand' | 'never'
}

function LoadingFallback() {
  const meshRef = useRef<THREE.Mesh>(null)
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = state.clock.elapsedTime
      const scale = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.1
      meshRef.current.scale.set(scale, scale, scale)
    }
  })
  return (
    <mesh ref={meshRef}>
      <icosahedronGeometry args={[0.5, 1]} />
      <meshStandardMaterial color="#3b82f6" wireframe />
    </mesh>
  )
}

/** 3D场景容器 - AI使用此组件包装3D内容 */
export function Scene3D({ 
  children,
  preset,
  environment = 'studio',
  color = '#3b82f6',
  title,
  subtitle,
  className = '',
  showControls = true,
  frameloop = 'always'
}: Scene3DProps) {
  // 预设模型映射
  const PresetComponent = preset ? {
    'phone': () => <Template_Phone color={color} />,
    'laptop': () => <Template_Laptop color={color} />,
    'car': () => <Template_Car color={color} />,
    'drone': () => <Template_Drone color={color} />,
    'robot': () => <Template_Robot color={color} />,
    'watch': () => <Template_Watch color={color} />,
    'data-globe': () => <Template_DataGlobe color={color} />,
    'server': () => <Template_ServerStack color={color} />,
    'dna': () => <Template_DNA color1={color} />
  }[preset] : null

  return (
    <div className={`relative w-full h-full min-h-[400px] ${className}`}>
      {(title || subtitle) && (
        <motion.div 
          className="absolute top-4 left-4 z-10" 
          initial={{ opacity: 0, x: -20 }} 
          animate={{ opacity: 1, x: 0 }} 
          transition={{ delay: 0.5 }}
        >
          {title && <h3 className="text-2xl font-bold text-slate-900">{title}</h3>}
          {subtitle && <p className="text-slate-600">{subtitle}</p>}
        </motion.div>
      )}
      <Canvas 
        camera={{ position: [0, 2, 5], fov: 45 }} 
        shadows 
        style={{ background: 'transparent' }}
        frameloop={frameloop}
      >
        <Suspense fallback={<LoadingFallback />}>
          <Stage 
            environment={environment} 
            intensity={0.5} 
            shadows={{ type: 'contact', opacity: 0.4, blur: 2 }}
          >
            <PresentationControls 
              global 
              rotation={[0, 0.3, 0]} 
              polar={[-Math.PI / 3, Math.PI / 3]} 
              azimuth={[-Math.PI / 1.4, Math.PI / 2]}
            >
              <Center>
                {PresetComponent ? <PresetComponent /> : children}
              </Center>
            </PresentationControls>
          </Stage>
        </Suspense>
        {showControls && <OrbitControls enableZoom={false} enablePan={false} />}
      </Canvas>
    </div>
  )
}

// ============================================================
// 默认导出
// ============================================================
export default Scene3D
