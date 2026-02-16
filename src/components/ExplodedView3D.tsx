import { useRef, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Float, Environment, ContactShadows } from '@react-three/drei'
import { motion } from 'framer-motion'
import * as THREE from 'three'

interface PartProps {
  geometry: 'box' | 'cylinder' | 'sphere' | 'ring' | 'cone'
  position: [number, number, number]
  explodedPosition: [number, number, number]
  color: string
  size?: [number, number, number]
  isExploded: boolean
}

function Part({ 
  geometry, 
  position, 
  explodedPosition, 
  color, 
  size = [1, 1, 1],
  isExploded,
}: PartProps) {
  const meshRef = useRef<THREE.Mesh>(null)
  const targetPosition = isExploded ? explodedPosition : position
  
  useFrame(() => {
    if (meshRef.current) {
      meshRef.current.position.x += (targetPosition[0] - meshRef.current.position.x) * 0.08
      meshRef.current.position.y += (targetPosition[1] - meshRef.current.position.y) * 0.08
      meshRef.current.position.z += (targetPosition[2] - meshRef.current.position.z) * 0.08
    }
  })

  return (
    <mesh ref={meshRef} position={position} castShadow receiveShadow>
      {geometry === 'box' && <boxGeometry args={size} />}
      {geometry === 'cylinder' && <cylinderGeometry args={[size[0] * 0.5, size[0] * 0.5, size[1], 32]} />}
      {geometry === 'sphere' && <sphereGeometry args={[size[0] * 0.5, 32, 32]} />}
      {geometry === 'ring' && <torusGeometry args={[size[0] * 0.4, size[0] * 0.1, 16, 100]} />}
      {geometry === 'cone' && <coneGeometry args={[size[0] * 0.5, size[1], 32]} />}
      <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
    </mesh>
  )
}

interface PhoneExplodedViewProps {
  isExploded: boolean
  primaryColor?: string
  secondaryColor?: string
}

function PhoneExplodedView({ isExploded, primaryColor = '#1e293b', secondaryColor = '#3b82f6' }: PhoneExplodedViewProps) {
  return (
    <group>
      <Part geometry="box" position={[0, 0, 0.05]} explodedPosition={[0, 1.5, 0.5]} color="#0f172a" size={[1.4, 2.8, 0.05]} isExploded={isExploded} />
      <Part geometry="box" position={[0, 0, 0.08]} explodedPosition={[0, 2.2, 0.8]} color={secondaryColor} size={[1.3, 2.6, 0.02]} isExploded={isExploded} />
      <Part geometry="box" position={[0, 0, 0]} explodedPosition={[0, 0, 0]} color={primaryColor} size={[1.5, 3, 0.1]} isExploded={isExploded} />
      <Part geometry="box" position={[0, -0.2, -0.05]} explodedPosition={[0, -1.5, -0.5]} color="#4ade80" size={[1.2, 1.8, 0.08]} isExploded={isExploded} />
      <Part geometry="box" position={[0, 0.5, -0.05]} explodedPosition={[0, -2.5, -1]} color="#22c55e" size={[1, 1, 0.02]} isExploded={isExploded} />
      <Part geometry="box" position={[0, 0, -0.1]} explodedPosition={[0, -3.5, -1.5]} color={primaryColor} size={[1.5, 3, 0.05]} isExploded={isExploded} />
      <Part geometry="cylinder" position={[0.4, 1, -0.12]} explodedPosition={[1.5, 1, -0.5]} color="#64748b" size={[0.3, 0.1, 0.1]} isExploded={isExploded} />
    </group>
  )
}

interface ProductBoxExplodedViewProps {
  isExploded: boolean
  primaryColor?: string
}

function ProductBoxExplodedView({ isExploded, primaryColor = '#3b82f6' }: ProductBoxExplodedViewProps) {
  return (
    <group>
      <Part geometry="box" position={[0, 0, 0]} explodedPosition={[0, 0, 0]} color={primaryColor} size={[1.5, 1, 1]} isExploded={isExploded} />
      <Part geometry="box" position={[0, 0.55, 0]} explodedPosition={[0, 2, 0]} color="#f1f5f9" size={[1.6, 0.1, 1.1]} isExploded={isExploded} />
      <Part geometry="box" position={[0, -0.3, 0]} explodedPosition={[0, -1.5, 0]} color="#e2e8f0" size={[1.4, 0.3, 0.9]} isExploded={isExploded} />
      <Part geometry="cylinder" position={[-0.5, -0.55, 0]} explodedPosition={[-2, -2, 0]} color="#64748b" size={[0.2, 0.3, 0.2]} isExploded={isExploded} />
      <Part geometry="box" position={[0.5, -0.55, 0]} explodedPosition={[2, -2, 0]} color="#94a3b8" size={[0.4, 0.2, 0.3]} isExploded={isExploded} />
    </group>
  )
}

interface GearExplodedViewProps {
  isExploded: boolean
  primaryColor?: string
}

function GearExplodedView({ isExploded, primaryColor = '#3b82f6' }: GearExplodedViewProps) {
  const gearRef = useRef<THREE.Group>(null)
  
  useFrame((state) => {
    if (gearRef.current && !isExploded) {
      gearRef.current.rotation.z = state.clock.elapsedTime * 0.5
    }
  })

  return (
    <group ref={gearRef}>
      <Part geometry="cylinder" position={[0, 0, 0]} explodedPosition={[0, 0, 0]} color="#64748b" size={[0.3, 2, 0.3]} isExploded={isExploded} />
      <Part geometry="ring" position={[0, 0.3, 0]} explodedPosition={[0, 1.5, 1]} color={primaryColor} size={[1.2, 0.2, 1.2]} isExploded={isExploded} />
      <Part geometry="ring" position={[0, -0.3, 0]} explodedPosition={[0, -1.5, 1]} color="#22c55e" size={[0.8, 0.15, 0.8]} isExploded={isExploded} />
      <Part geometry="cylinder" position={[0, 0.8, 0]} explodedPosition={[0, 2.5, 0.5]} color="#94a3b8" size={[0.5, 0.1, 0.5]} isExploded={isExploded} />
      <Part geometry="cylinder" position={[0, -0.8, 0]} explodedPosition={[0, -2.5, 0.5]} color="#94a3b8" size={[0.5, 0.1, 0.5]} isExploded={isExploded} />
    </group>
  )
}

interface ExplodedView3DProps {
  preset: 'phone' | 'product' | 'gear'
  primaryColor?: string
  secondaryColor?: string
  title?: string
  subtitle?: string
  labels?: string[]
  className?: string
  autoExplode?: boolean
  showControls?: boolean
}

export function ExplodedView3D({
  preset = 'phone',
  primaryColor = '#1e293b',
  secondaryColor = '#3b82f6',
  title,
  subtitle,
  labels = [],
  className = '',
  autoExplode = true,
  showControls = true,
}: ExplodedView3DProps) {
  const [isExploded, setIsExploded] = useState(false)

  useEffect(() => {
    if (autoExplode) {
      const timer = setTimeout(() => setIsExploded(true), 1000)
      return () => clearTimeout(timer)
    }
  }, [autoExplode])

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

      {showControls && (
        <motion.button
          className="absolute bottom-4 left-1/2 -translate-x-1/2 z-10 px-6 py-2 bg-blue-600 text-white rounded-full font-medium shadow-lg hover:bg-blue-700 transition-colors"
          onClick={() => setIsExploded(!isExploded)}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1 }}
        >
          {isExploded ? '组装' : '拆解'}
        </motion.button>
      )}

      {labels.length > 0 && isExploded && (
        <motion.div 
          className="absolute right-4 top-1/2 -translate-y-1/2 z-10 flex flex-col gap-2"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 1.5 }}
        >
          {labels.map((label, index) => (
            <div key={index} className="px-3 py-1 bg-white/90 rounded-lg shadow text-sm text-slate-700">
              {label}
            </div>
          ))}
        </motion.div>
      )}

      <Canvas camera={{ position: [4, 3, 4], fov: 45 }} shadows style={{ background: 'transparent' }}>
        <ambientLight intensity={0.4} />
        <directionalLight position={[5, 5, 5]} intensity={1} castShadow shadow-mapSize={[1024, 1024]} />
        <pointLight position={[-5, 5, -5]} intensity={0.5} />
        
        <Float speed={1} rotationIntensity={0.1} floatIntensity={0.3}>
          {preset === 'phone' && <PhoneExplodedView isExploded={isExploded} primaryColor={primaryColor} secondaryColor={secondaryColor} />}
          {preset === 'product' && <ProductBoxExplodedView isExploded={isExploded} primaryColor={primaryColor} />}
          {preset === 'gear' && <GearExplodedView isExploded={isExploded} primaryColor={primaryColor} />}
        </Float>

        <ContactShadows position={[0, -2, 0]} opacity={0.3} scale={10} blur={2} />
        <Environment preset="studio" />
        <OrbitControls enableZoom={false} enablePan={false} autoRotate={!isExploded} autoRotateSpeed={1} />
      </Canvas>
    </div>
  )
}

interface Scene3DDecoProps {
  variant: 'floating-cubes' | 'rotating-ring' | 'pulse-sphere'
  color?: string
  className?: string
}

export function Scene3DDeco({ variant = 'floating-cubes', color = '#3b82f6', className = '' }: Scene3DDecoProps) {
  return (
    <div className={`w-full h-full min-h-[200px] ${className}`}>
      <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
        {variant === 'floating-cubes' && <FloatingCubesScene color={color} />}
        {variant === 'rotating-ring' && <RotatingRingScene color={color} />}
        {variant === 'pulse-sphere' && <PulseSphereScene color={color} />}
      </Canvas>
    </div>
  )
}

function FloatingCubesScene({ color }: { color: string }) {
  return (
    <group>
      {[...Array(5)].map((_, i) => (
        <Float key={i} speed={2 + i * 0.3} rotationIntensity={0.5} floatIntensity={0.8}>
          <mesh position={[(i - 2) * 1.5, Math.sin(i) * 0.5, 0]}>
            <boxGeometry args={[0.5, 0.5, 0.5]} />
            <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
          </mesh>
        </Float>
      ))}
    </group>
  )
}

function RotatingRingScene({ color }: { color: string }) {
  const ringRef = useRef<THREE.Mesh>(null)
  useFrame((state) => {
    if (ringRef.current) {
      ringRef.current.rotation.x = state.clock.elapsedTime * 0.5
      ringRef.current.rotation.y = state.clock.elapsedTime * 0.3
    }
  })
  return (
    <mesh ref={ringRef}>
      <torusGeometry args={[1.5, 0.3, 16, 100]} />
      <meshStandardMaterial color={color} metalness={0.5} roughness={0.2} />
    </mesh>
  )
}

function PulseSphereScene({ color }: { color: string }) {
  const sphereRef = useRef<THREE.Mesh>(null)
  useFrame((state) => {
    if (sphereRef.current) {
      const scale = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.1
      sphereRef.current.scale.set(scale, scale, scale)
    }
  })
  return (
    <Float speed={1.5} floatIntensity={0.5}>
      <mesh ref={sphereRef}>
        <sphereGeometry args={[1, 32, 32]} />
        <meshStandardMaterial color={color} metalness={0.5} roughness={0.2} />
      </mesh>
    </Float>
  )
}
