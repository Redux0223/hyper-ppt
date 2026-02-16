import { useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Float, Text3D, Center } from '@react-three/drei'
import * as THREE from 'three'

// ============ 3D Shapes ============

interface FloatingCubeProps {
  position?: [number, number, number]
  color?: string
  size?: number
  speed?: number
}

function FloatingCube({ 
  position = [0, 0, 0], 
  color = '#3b82f6', 
  size = 1,
  speed = 1 
}: FloatingCubeProps) {
  const meshRef = useRef<THREE.Mesh>(null)
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = state.clock.elapsedTime * 0.5 * speed
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.3 * speed
    }
  })

  return (
    <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
      <mesh ref={meshRef} position={position}>
        <boxGeometry args={[size, size, size]} />
        <meshStandardMaterial color={color} metalness={0.3} roughness={0.4} />
      </mesh>
    </Float>
  )
}

interface FloatingSphereProps {
  position?: [number, number, number]
  color?: string
  size?: number
}

function FloatingSphere({ 
  position = [0, 0, 0], 
  color = '#3b82f6', 
  size = 1 
}: FloatingSphereProps) {
  return (
    <Float speed={1.5} rotationIntensity={0.2} floatIntensity={0.8}>
      <mesh position={position}>
        <sphereGeometry args={[size, 32, 32]} />
        <meshStandardMaterial color={color} metalness={0.5} roughness={0.2} />
      </mesh>
    </Float>
  )
}

interface FloatingTorusProps {
  position?: [number, number, number]
  color?: string
  size?: number
  speed?: number
}

function FloatingTorus({ 
  position = [0, 0, 0], 
  color = '#3b82f6', 
  size = 1,
  speed = 1 
}: FloatingTorusProps) {
  const meshRef = useRef<THREE.Mesh>(null)
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = state.clock.elapsedTime * 0.4 * speed
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.2 * speed
    }
  })

  return (
    <Float speed={2} floatIntensity={0.6}>
      <mesh ref={meshRef} position={position}>
        <torusGeometry args={[size, size * 0.3, 16, 100]} />
        <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
      </mesh>
    </Float>
  )
}

// ============ 3D Scene Containers ============

interface Scene3DProps {
  children: React.ReactNode
  className?: string
  cameraPosition?: [number, number, number]
  enableOrbit?: boolean
  background?: string
}

export function Scene3D({ 
  children, 
  className = '',
  cameraPosition = [0, 0, 5],
  enableOrbit = false,
  background = 'transparent'
}: Scene3DProps) {
  return (
    <div className={`w-full h-full ${className}`}>
      <Canvas
        camera={{ position: cameraPosition, fov: 50 }}
        style={{ background }}
      >
        <ambientLight intensity={0.5} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
        <pointLight position={[-10, -10, -5]} intensity={0.5} />
        {enableOrbit && <OrbitControls enableZoom={false} />}
        {children}
      </Canvas>
    </div>
  )
}

// ============ Pre-built 3D Decorations ============

interface Floating3DShapesProps {
  variant?: 'cubes' | 'spheres' | 'mixed' | 'torus'
  color?: string
  count?: number
  className?: string
}

export function Floating3DShapes({ 
  variant = 'mixed',
  color = '#3b82f6',
  count = 5,
  className = ''
}: Floating3DShapesProps) {
  const shapes = []
  
  for (let i = 0; i < count; i++) {
    const position: [number, number, number] = [
      (Math.random() - 0.5) * 6,
      (Math.random() - 0.5) * 4,
      (Math.random() - 0.5) * 3
    ]
    const size = 0.3 + Math.random() * 0.5
    
    if (variant === 'cubes') {
      shapes.push(<FloatingCube key={i} position={position} color={color} size={size} />)
    } else if (variant === 'spheres') {
      shapes.push(<FloatingSphere key={i} position={position} color={color} size={size} />)
    } else if (variant === 'torus') {
      shapes.push(<FloatingTorus key={i} position={position} color={color} size={size} />)
    } else {
      // mixed
      const ShapeComponent = [FloatingCube, FloatingSphere, FloatingTorus][i % 3]
      shapes.push(<ShapeComponent key={i} position={position} color={color} size={size} />)
    }
  }

  return (
    <Scene3D className={className}>
      {shapes}
    </Scene3D>
  )
}

// ============ 3D Icons ============

interface Icon3DProps {
  icon: 'chart' | 'cube' | 'sphere' | 'ring' | 'pyramid'
  color?: string
  size?: number
  className?: string
}

export function Icon3D({ 
  icon, 
  color = '#3b82f6', 
  size = 1,
  className = '' 
}: Icon3DProps) {
  return (
    <div className={`w-24 h-24 ${className}`}>
      <Scene3D cameraPosition={[0, 0, 3]}>
        <Float speed={2} rotationIntensity={0.8} floatIntensity={0.5}>
          {icon === 'cube' && (
            <mesh>
              <boxGeometry args={[size, size, size]} />
              <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
            </mesh>
          )}
          {icon === 'sphere' && (
            <mesh>
              <sphereGeometry args={[size * 0.6, 32, 32]} />
              <meshStandardMaterial color={color} metalness={0.5} roughness={0.2} />
            </mesh>
          )}
          {icon === 'ring' && (
            <mesh rotation={[Math.PI / 4, 0, 0]}>
              <torusGeometry args={[size * 0.5, size * 0.15, 16, 100]} />
              <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
            </mesh>
          )}
          {icon === 'pyramid' && (
            <mesh rotation={[0, Math.PI / 4, 0]}>
              <coneGeometry args={[size * 0.6, size, 4]} />
              <meshStandardMaterial color={color} metalness={0.3} roughness={0.4} />
            </mesh>
          )}
          {icon === 'chart' && (
            <group>
              <mesh position={[-0.4, -0.2, 0]}>
                <boxGeometry args={[0.25, 0.6, 0.25]} />
                <meshStandardMaterial color={color} />
              </mesh>
              <mesh position={[0, 0, 0]}>
                <boxGeometry args={[0.25, 1, 0.25]} />
                <meshStandardMaterial color={color} />
              </mesh>
              <mesh position={[0.4, 0.1, 0]}>
                <boxGeometry args={[0.25, 0.8, 0.25]} />
                <meshStandardMaterial color={color} />
              </mesh>
            </group>
          )}
        </Float>
      </Scene3D>
    </div>
  )
}

// ============ 3D Data Visualization ============

interface Bar3DProps {
  data: Array<{ name: string; value: number }>
  color?: string
  maxValue?: number
  className?: string
}

export function Bar3D({ 
  data, 
  color = '#3b82f6',
  maxValue,
  className = '' 
}: Bar3DProps) {
  const max = maxValue || Math.max(...data.map(d => d.value))
  const barWidth = 0.6
  const spacing = 1.2
  const totalWidth = data.length * spacing

  return (
    <div className={`w-full h-64 ${className}`}>
      <Scene3D cameraPosition={[0, 2, totalWidth]}>
        <group position={[-(totalWidth - spacing) / 2, 0, 0]}>
          {data.map((item, index) => {
            const height = (item.value / max) * 2
            return (
              <Float key={index} speed={1} floatIntensity={0.2}>
                <mesh position={[index * spacing, height / 2, 0]}>
                  <boxGeometry args={[barWidth, height, barWidth]} />
                  <meshStandardMaterial 
                    color={color} 
                    metalness={0.3} 
                    roughness={0.4}
                  />
                </mesh>
              </Float>
            )
          })}
        </group>
      </Scene3D>
    </div>
  )
}

// ============ Animated 3D Logo/Text Placeholder ============

interface Rotating3DTextProps {
  text: string
  color?: string
  className?: string
}

export function Rotating3DText({ 
  text,
  color = '#3b82f6',
  className = ''
}: Rotating3DTextProps) {
  return (
    <div className={`w-full h-48 ${className}`}>
      <Scene3D cameraPosition={[0, 0, 5]}>
        <Float speed={1.5} rotationIntensity={0.3} floatIntensity={0.5}>
          <Center>
            <Text3D
              font="/fonts/helvetiker_regular.typeface.json"
              size={0.8}
              height={0.2}
              curveSegments={12}
            >
              {text}
              <meshStandardMaterial color={color} metalness={0.4} roughness={0.3} />
            </Text3D>
          </Center>
        </Float>
      </Scene3D>
    </div>
  )
}
