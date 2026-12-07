"use client";

import { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Line, Text } from "@react-three/drei";
import * as THREE from "three";

interface LatticeSceneProps {
  basis: number[][];
  highlightBad: boolean;
}

function Arrow({
  start,
  end,
  color,
}: {
  start: [number, number, number];
  end: [number, number, number];
  color: string;
}) {
  const direction = new THREE.Vector3(
    end[0] - start[0],
    end[1] - start[1],
    end[2] - start[2]
  );
  const length = direction.length();
  direction.normalize();

  const arrowRef = useRef<THREE.ArrowHelper>(null);

  return (
    <arrowHelper
      ref={arrowRef}
      args={[direction, new THREE.Vector3(...start), length, color, 0.3, 0.2]}
    />
  );
}

function LatticePoints({
  basis,
  radius = 10,
}: {
  basis: number[][];
  radius?: number;
}) {
  // Enumerate every lattice point inside the square window [-radius, radius]²,
  // whatever the basis looks like. Coefficients c = B⁻ᵀ·p are bounded by the
  // inverse's row sums times the window radius.
  const points = useMemo(() => {
    const [[a, b], [c, d]] = basis;
    const D = a * d - b * c;
    const pts: [number, number, number][] = [];
    if (D === 0) return pts;
    const lim1 = Math.min(60, Math.ceil(((Math.abs(d) + Math.abs(c)) * radius) / Math.abs(D)) + 1);
    const lim2 = Math.min(60, Math.ceil(((Math.abs(b) + Math.abs(a)) * radius) / Math.abs(D)) + 1);
    for (let i = -lim1; i <= lim1; i++) {
      for (let j = -lim2; j <= lim2; j++) {
        const x = i * a + j * c;
        const y = i * b + j * d;
        if (Math.abs(x) <= radius && Math.abs(y) <= radius) pts.push([x, y, 0]);
      }
    }
    return pts;
  }, [basis, radius]);

  return (
    <group>
      {points.map((pt, idx) => (
        <mesh key={idx} position={pt}>
          <sphereGeometry args={[0.12, 16, 16]} />
          <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.3} />
        </mesh>
      ))}
    </group>
  );
}

function Parallelepiped({ basis, color }: { basis: number[][]; color: string }) {
  const vertices = useMemo(() => {
    const o = [0, 0, 0];
    const b1 = [basis[0][0], basis[0][1], 0];
    const b2 = [basis[1][0], basis[1][1], 0];
    const b1b2 = [b1[0] + b2[0], b1[1] + b2[1], 0];
    return [o, b1, b1b2, b2];
  }, [basis]);

  const shape = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(vertices[0][0], vertices[0][1]);
    s.lineTo(vertices[1][0], vertices[1][1]);
    s.lineTo(vertices[2][0], vertices[2][1]);
    s.lineTo(vertices[3][0], vertices[3][1]);
    s.closePath();
    return s;
  }, [vertices]);

  return (
    <mesh rotation={[0, 0, 0]}>
      <shapeGeometry args={[shape]} />
      <meshBasicMaterial color={color} transparent opacity={0.15} side={THREE.DoubleSide} />
    </mesh>
  );
}

function BasisVectors({ basis }: { basis: number[][] }) {
  const b1 = basis[0];
  const b2 = basis[1];

  return (
    <group>
      <Arrow
        start={[0, 0, 0]}
        end={[b1[0], b1[1], 0]}
        color="#00ff88"
      />
      <Arrow
        start={[0, 0, 0]}
        end={[b2[0], b2[1], 0]}
        color="#ff6600"
      />
      <Text
        position={[b1[0] / 2 + 0.3, b1[1] / 2 + 0.3, 0]}
        fontSize={0.4}
        color="#00ff88"
      >
        b1
      </Text>
      <Text
        position={[b2[0] / 2 - 0.3, b2[1] / 2 + 0.3, 0]}
        fontSize={0.4}
        color="#ff6600"
      >
        b2
      </Text>
    </group>
  );
}

function AxisHelper() {
  return (
    <group>
      <Line
        points={[
          [-15, 0, 0],
          [15, 0, 0],
        ]}
        color="#333333"
        lineWidth={1}
      />
      <Line
        points={[
          [0, -15, 0],
          [0, 15, 0],
        ]}
        color="#333333"
        lineWidth={1}
      />
    </group>
  );
}

function RotatingGroup({
  children,
  autoRotate,
}: {
  children: React.ReactNode;
  autoRotate?: boolean;
}) {
  const groupRef = useRef<THREE.Group>(null);

  useFrame(() => {
    if (autoRotate && groupRef.current) {
      groupRef.current.rotation.z += 0.001;
    }
  });

  return <group ref={groupRef}>{children}</group>;
}

function Scene({
  basis,
  showBadBasis,
}: {
  basis: number[][];
  showBadBasis: boolean;
}) {
  return (
    <>
      <ambientLight intensity={0.6} />
      <pointLight position={[10, 10, 10]} intensity={1} />

      <RotatingGroup autoRotate={false}>
        <AxisHelper />
        <LatticePoints basis={basis} radius={10} />
        <Parallelepiped
          basis={basis}
          color={showBadBasis ? "#ff4444" : "#00d4ff"}
        />
        <BasisVectors basis={basis} />
      </RotatingGroup>

      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minDistance={5}
        maxDistance={50}
      />
    </>
  );
}

export default function LatticeScene({ basis, highlightBad }: LatticeSceneProps) {

  return (
    <Canvas
      camera={{
        position: [0, 0, 20],
        fov: 50,
        near: 0.1,
        far: 1000,
      }}
      style={{ background: "#0a0a0a" }}
    >
      <Scene basis={basis} showBadBasis={highlightBad} />
    </Canvas>
  );
}
