import { useRef, Suspense, useState, useCallback } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Float, PresentationControls, Stage, RoundedBox, Cylinder, Sphere, Torus } from '@react-three/drei'
import { motion } from 'framer-motion'
import * as THREE from 'three'

// WebGL context lost fallback component
function WebGLFallback({ onRetry }: { onRetry: () => void }) {
  return (
    <div className="absolute inset-0 flex flex-col items-center justify-center bg-gradient-to-br from-slate-900 to-slate-800 rounded-xl">
      <div className="text-4xl mb-4">🔄</div>
      <p className="text-white/70 text-sm mb-4">3D 渲染暂时不可用</p>
      <button
        onClick={onRetry}
        className="px-4 py-2 bg-blue-500/20 hover:bg-blue-500/30 text-blue-400 text-sm rounded-lg transition-colors"
      >
        重新加载
      </button>
    </div>
  )
}

function CarModel({ color = '#3b82f6' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) groupRef.current.rotation.y = state.clock.elapsedTime * 0.3
  })
  return (
    <group ref={groupRef} scale={0.8}>
      <RoundedBox args={[3, 0.8, 1.4]} radius={0.15} position={[0, 0.5, 0]}>
        <meshStandardMaterial color={color} metalness={0.8} roughness={0.2} />
      </RoundedBox>
      <RoundedBox args={[1.8, 0.7, 1.2]} radius={0.2} position={[0.2, 1.1, 0]}>
        <meshStandardMaterial color="#1e293b" metalness={0.9} roughness={0.1} />
      </RoundedBox>
      {[[-1, 0, 0.7], [-1, 0, -0.7], [1, 0, 0.7], [1, 0, -0.7]].map((pos, i) => (
        <Cylinder key={i} args={[0.35, 0.35, 0.2, 32]} position={pos as [number, number, number]} rotation={[Math.PI / 2, 0, 0]}>
          <meshStandardMaterial color="#1a1a1a" metalness={0.3} roughness={0.8} />
        </Cylinder>
      ))}
      <Sphere args={[0.12, 16, 16]} position={[1.5, 0.5, 0.5]}>
        <meshStandardMaterial color="#fef3c7" emissive="#fef3c7" emissiveIntensity={0.5} />
      </Sphere>
      <Sphere args={[0.12, 16, 16]} position={[1.5, 0.5, -0.5]}>
        <meshStandardMaterial color="#fef3c7" emissive="#fef3c7" emissiveIntensity={0.5} />
      </Sphere>
    </group>
  )
}

function LaptopModel({ color = '#1e293b' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) groupRef.current.rotation.y = state.clock.elapsedTime * 0.3
  })
  return (
    <group ref={groupRef} scale={1.2}>
      <RoundedBox args={[2.4, 0.08, 1.6]} radius={0.02} position={[0, 0, 0]}>
        <meshStandardMaterial color={color} metalness={0.9} roughness={0.1} />
      </RoundedBox>
      <RoundedBox args={[2.2, 0.02, 1.4]} radius={0.01} position={[0, 0.05, 0]}>
        <meshStandardMaterial color="#374151" metalness={0.5} roughness={0.5} />
      </RoundedBox>
      <group position={[0, 0.8, -0.75]} rotation={[-0.3, 0, 0]}>
        <RoundedBox args={[2.4, 1.5, 0.05]} radius={0.02}>
          <meshStandardMaterial color={color} metalness={0.9} roughness={0.1} />
        </RoundedBox>
        <RoundedBox args={[2.2, 1.3, 0.01]} radius={0.01} position={[0, 0, 0.03]}>
          <meshStandardMaterial color="#0ea5e9" emissive="#0ea5e9" emissiveIntensity={0.3} />
        </RoundedBox>
      </group>
    </group>
  )
}

function PhoneModel({ color = '#1e293b' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) groupRef.current.rotation.y = state.clock.elapsedTime * 0.4
  })
  return (
    <group ref={groupRef} scale={1.5}>
      <RoundedBox args={[0.8, 1.6, 0.08]} radius={0.08}>
        <meshStandardMaterial color={color} metalness={0.9} roughness={0.1} />
      </RoundedBox>
      <RoundedBox args={[0.7, 1.45, 0.01]} radius={0.05} position={[0, 0, 0.045]}>
        <meshStandardMaterial color="#0ea5e9" emissive="#0ea5e9" emissiveIntensity={0.2} />
      </RoundedBox>
    </group>
  )
}

function WatchModel({ color = '#1e293b' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) groupRef.current.rotation.y = state.clock.elapsedTime * 0.4
  })
  return (
    <group ref={groupRef} scale={2}>
      <RoundedBox args={[0.5, 0.6, 0.12]} radius={0.1}>
        <meshStandardMaterial color={color} metalness={0.9} roughness={0.1} />
      </RoundedBox>
      <RoundedBox args={[0.4, 0.5, 0.01]} radius={0.08} position={[0, 0, 0.065]}>
        <meshStandardMaterial color="#22c55e" emissive="#22c55e" emissiveIntensity={0.3} />
      </RoundedBox>
      <Cylinder args={[0.04, 0.04, 0.08, 16]} position={[0.29, 0.1, 0]} rotation={[0, 0, Math.PI / 2]}>
        <meshStandardMaterial color="#a3a3a3" metalness={0.9} roughness={0.1} />
      </Cylinder>
    </group>
  )
}

function DroneModel({ color = '#1e293b' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = state.clock.elapsedTime * 0.2
      groupRef.current.position.y = Math.sin(state.clock.elapsedTime * 2) * 0.1
    }
  })
  return (
    <group ref={groupRef} scale={1.2}>
      <RoundedBox args={[0.6, 0.15, 0.4]} radius={0.05}>
        <meshStandardMaterial color={color} metalness={0.8} roughness={0.2} />
      </RoundedBox>
      <Sphere args={[0.1, 16, 16]} position={[0.15, -0.12, 0]}>
        <meshStandardMaterial color="#374151" metalness={0.9} roughness={0.1} />
      </Sphere>
      {[[0.8, 0, 0.8], [0.8, 0, -0.8], [-0.8, 0, 0.8], [-0.8, 0, -0.8]].map((pos, i) => (
        <group key={i}>
          <Cylinder args={[0.08, 0.1, 0.1, 16]} position={pos as [number, number, number]}>
            <meshStandardMaterial color="#374151" metalness={0.8} roughness={0.2} />
          </Cylinder>
          <Torus args={[0.25, 0.02, 8, 32]} position={[pos[0], 0.08, pos[2]]} rotation={[Math.PI / 2, 0, 0]}>
            <meshStandardMaterial color="#64748b" transparent opacity={0.6} />
          </Torus>
        </group>
      ))}
    </group>
  )
}

function RobotModel({ color = '#3b82f6' }: { color?: string }) {
  const groupRef = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (groupRef.current) groupRef.current.rotation.y = state.clock.elapsedTime * 0.3
  })
  return (
    <group ref={groupRef} scale={0.8}>
      <RoundedBox args={[0.8, 0.6, 0.6]} radius={0.1} position={[0, 1.8, 0]}>
        <meshStandardMaterial color={color} metalness={0.7} roughness={0.3} />
      </RoundedBox>
      <Sphere args={[0.1, 16, 16]} position={[-0.2, 1.85, 0.31]}>
        <meshStandardMaterial color="#22c55e" emissive="#22c55e" emissiveIntensity={0.8} />
      </Sphere>
      <Sphere args={[0.1, 16, 16]} position={[0.2, 1.85, 0.31]}>
        <meshStandardMaterial color="#22c55e" emissive="#22c55e" emissiveIntensity={0.8} />
      </Sphere>
      <Cylinder args={[0.15, 0.2, 0.3, 16]} position={[0, 1.35, 0]}>
        <meshStandardMaterial color="#64748b" metalness={0.8} roughness={0.2} />
      </Cylinder>
      <RoundedBox args={[1, 1.2, 0.6]} radius={0.1} position={[0, 0.6, 0]}>
        <meshStandardMaterial color={color} metalness={0.7} roughness={0.3} />
      </RoundedBox>
      <Torus args={[0.15, 0.05, 8, 32]} position={[0, 0.8, 0.31]} rotation={[Math.PI / 2, 0, 0]}>
        <meshStandardMaterial color="#0ea5e9" emissive="#0ea5e9" emissiveIntensity={0.5} />
      </Torus>
    </group>
  )
}

function LoadingPlaceholder() {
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
      <icosahedronGeometry args={[1, 1]} />
      <meshStandardMaterial color="#3b82f6" wireframe />
    </mesh>
  )
}

interface Model3DShowcaseProps {
  model: 'car' | 'macbook' | 'iphone' | 'watch' | 'drone' | 'robot'
  title?: string
  subtitle?: string
  color?: string
  className?: string
  showControls?: boolean
  autoRotate?: boolean
  scale?: number
  environment?: 'studio' | 'city' | 'sunset' | 'dawn' | 'night' | 'warehouse' | 'forest' | 'apartment' | 'park' | 'lobby'
}

export function Model3DShowcase({ model, title, subtitle, color = '#3b82f6', className = '', showControls = true, autoRotate = true, scale = 1, environment = 'studio' }: Model3DShowcaseProps) {
  const [contextLost, setContextLost] = useState(false)
  const [canvasKey, setCanvasKey] = useState(0)
  const ModelComponent = { car: CarModel, macbook: LaptopModel, iphone: PhoneModel, watch: WatchModel, drone: DroneModel, robot: RobotModel }[model]

  const handleContextLost = useCallback(() => {
    console.warn('WebGL context lost - showing fallback')
    setContextLost(true)
  }, [])

  const handleRetry = useCallback(() => {
    setContextLost(false)
    setCanvasKey(k => k + 1) // Force re-mount Canvas
  }, [])

  return (
    <div className={`relative w-full h-full min-h-[400px] ${className}`}>
      {(title || subtitle) && (
        <motion.div className="absolute top-4 left-4 z-10" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5 }}>
          {title && <h3 className="text-2xl font-bold text-slate-900">{title}</h3>}
          {subtitle && <p className="text-slate-600">{subtitle}</p>}
        </motion.div>
      )}
      {contextLost ? (
        <WebGLFallback onRetry={handleRetry} />
      ) : (
        <Canvas
          key={canvasKey}
          camera={{ position: [0, 2, 5], fov: 45 }}
          shadows
          style={{ background: 'transparent' }}
          onCreated={({ gl }) => {
            const canvas = gl.domElement
            canvas.addEventListener('webglcontextlost', handleContextLost)
          }}
          gl={{ powerPreference: 'high-performance', antialias: true, failIfMajorPerformanceCaveat: false }}
        >
          <Suspense fallback={<LoadingPlaceholder />}>
            <Stage environment={environment} intensity={0.5} shadows={{ type: 'contact', opacity: 0.4, blur: 2 }}>
              <PresentationControls global rotation={[0, 0.3, 0]} polar={[-Math.PI / 3, Math.PI / 3]} azimuth={[-Math.PI / 1.4, Math.PI / 2]}>
                <Float floatIntensity={0.4}>
                  <ModelComponent color={color} />
                </Float>
              </PresentationControls>
            </Stage>
          </Suspense>
          {showControls && <OrbitControls enableZoom={false} enablePan={false} />}
        </Canvas>
      )}
    </div>
  )
}

interface Themed3DSceneProps {
  theme: 'ev-car' | 'tech-product' | 'smart-office' | 'industrial' | 'mobile-device'
  title?: string
  subtitle?: string
  className?: string
}

export function Themed3DScene({ theme, title, subtitle, className = '' }: Themed3DSceneProps) {
  const themeConfig = {
    'ev-car': { model: 'car' as const, color: '#3b82f6', environment: 'sunset' as const },
    'tech-product': { model: 'macbook' as const, color: '#1e293b', environment: 'studio' as const },
    'smart-office': { model: 'macbook' as const, color: '#64748b', environment: 'apartment' as const },
    'industrial': { model: 'robot' as const, color: '#f97316', environment: 'warehouse' as const },
    'mobile-device': { model: 'iphone' as const, color: '#1e293b', environment: 'studio' as const },
  }
  const config = themeConfig[theme]
  return <Model3DShowcase model={config.model} color={config.color} title={title} subtitle={subtitle} environment={config.environment} className={className} />
}

interface ProductShowcaseProps {
  model: 'car' | 'macbook' | 'iphone' | 'watch' | 'drone' | 'robot'
  productName: string
  features?: string[]
  primaryColor?: string
  className?: string
}

export function ProductShowcase({ model, productName, features = [], primaryColor = '#3b82f6', className = '' }: ProductShowcaseProps) {
  return (
    <div className={`relative w-full h-full flex ${className}`}>
      <div className="w-3/5 h-full"><Model3DShowcase model={model} color={primaryColor} /></div>
      <div className="w-2/5 flex flex-col justify-center px-8 gap-6">
        <motion.h2 initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.3 }} className="text-4xl font-black text-slate-900">{productName}</motion.h2>
        <div className="flex flex-col gap-3">
          {features.map((feature, i) => (
            <motion.div key={i} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5 + i * 0.1 }} className="flex items-center gap-3">
              <div className="w-2 h-2 rounded-full" style={{ backgroundColor: primaryColor }} />
              <span className="text-lg text-slate-700">{feature}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  )
}
