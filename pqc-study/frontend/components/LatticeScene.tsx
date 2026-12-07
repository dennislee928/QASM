"use client";

import { useLayoutEffect, useMemo, useRef } from "react";
import { Canvas } from "@react-three/fiber";
import { Billboard, Line, OrbitControls, Text } from "@react-three/drei";
import * as THREE from "three";
import { inverse, transpose, VECTOR_COLORS, type Basis } from "@/lib/lattice";

interface LatticeSceneProps {
  basis: Basis; // 2×2 or 3×3, rows are basis vectors
  highlightBad: boolean;
}

type V3 = [number, number, number];
const to3 = (v: number[]): V3 => [v[0], v[1], v[2] ?? 0];

function Arrow({ end, color }: { end: V3; color: string }) {
  const dir = new THREE.Vector3(...end);
  const length = dir.length();
  dir.normalize();
  const head = Math.min(0.5, length * 0.25);
  return <arrowHelper args={[dir, new THREE.Vector3(0, 0, 0), length, color, head, head * 0.6]} />;
}

/**
 * Every lattice point inside the window [-radius, radius]^n, whatever the basis.
 * For a point p = Bᵀc the coefficients are c = (Bᵀ)⁻¹p, so |c_i| ≤ radius · Σ_j |inv_ij|.
 */
function useLatticePoints(basis: Basis, radius: number): V3[] {
  return useMemo(() => {
    const n = basis.length;
    const inv = inverse(transpose(basis));
    if (!inv) return [];
    const cap = n === 3 ? 30 : 60;
    const lim = inv.map((row) =>
      Math.min(cap, Math.ceil(radius * row.reduce((s, x) => s + Math.abs(x), 0)) + 1)
    );
    const pts: V3[] = [];
    const c = lim.map((l) => -l);
    for (;;) {
      const p = basis[0].map((_, j) => basis.reduce((s, row, i) => s + c[i] * row[j], 0));
      if (p.every((x) => Math.abs(x) <= radius)) pts.push(to3(p));
      let k = 0;
      while (k < n && c[k] === lim[k]) {
        c[k] = -lim[k];
        k++;
      }
      if (k === n) break;
      c[k]++;
    }
    return pts;
  }, [basis, radius]);
}

/** Instanced spheres: cheap even for a few thousand points in 3D. */
function LatticePoints({ basis, radius, is3D }: { basis: Basis; radius: number; is3D: boolean }) {
  const points = useLatticePoints(basis, radius);
  const ref = useRef<THREE.InstancedMesh>(null);

  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    const m = new THREE.Matrix4();
    const col = new THREE.Color();
    points.forEach((p, i) => {
      m.setPosition(p[0], p[1], p[2]);
      mesh.setMatrixAt(i, m);
      // In 3D, tint by height so depth is easier to read.
      if (is3D) col.setHSL(0.55, 0.15 + 0.35 * ((p[2] + radius) / (2 * radius)), 0.8);
      else col.set("#ffffff");
      mesh.setColorAt(i, col);
    });
    mesh.count = points.length;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [points, radius, is3D]);

  return (
    <instancedMesh key={points.length} ref={ref} args={[undefined, undefined, Math.max(1, points.length)]}>
      <sphereGeometry args={[is3D ? 0.1 : 0.12, 12, 12]} />
      <meshStandardMaterial emissive="#ffffff" emissiveIntensity={0.25} />
    </instancedMesh>
  );
}

/** Fundamental parallelepiped {Σ t_i b_i : 0 ≤ t_i ≤ 1}: a parallelogram in 2D, a skewed box in 3D. */
function Parallelepiped({ basis, color }: { basis: Basis; color: string }) {
  const { geometry, edges } = useMemo(() => {
    const n = basis.length;
    const corner = (mask: number) =>
      to3(basis[0].map((_, j) => basis.reduce((s, row, i) => s + ((mask >> i) & 1) * row[j], 0)));
    const quads: number[][] =
      n === 2
        ? [[0, 1, 3, 2]]
        : [
            [0, 1, 3, 2], [4, 5, 7, 6], // b3 = 0 / 1
            [0, 1, 5, 4], [2, 3, 7, 6], // b2 = 0 / 1
            [0, 2, 6, 4], [1, 3, 7, 5], // b1 = 0 / 1
          ];
    const pos: number[] = [];
    for (const [a, b, c, d] of quads) {
      for (const k of [a, b, c, a, c, d]) pos.push(...corner(k));
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.computeVertexNormals();
    return { geometry: g, edges: new THREE.EdgesGeometry(g, 1) };
  }, [basis]);

  return (
    <group>
      <mesh geometry={geometry}>
        <meshBasicMaterial color={color} transparent opacity={basis.length === 3 ? 0.12 : 0.15} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
      <lineSegments geometry={edges}>
        <lineBasicMaterial color={color} transparent opacity={0.7} />
      </lineSegments>
    </group>
  );
}

function BasisVectors({ basis }: { basis: Basis }) {
  return (
    <group>
      {basis.map((v, i) => {
        const e = to3(v);
        const len = Math.hypot(...e) || 1;
        // Label just past the arrow tip, nudged outward.
        const pos: V3 = [e[0] * (1 + 0.6 / len), e[1] * (1 + 0.6 / len), e[2] * (1 + 0.6 / len)];
        return (
          <group key={i}>
            <Arrow end={e} color={VECTOR_COLORS[i]} />
            <Billboard position={pos}>
              <Text fontSize={0.45} color={VECTOR_COLORS[i]} outlineWidth={0.02} outlineColor="#000">
                {`b${i + 1}`}
              </Text>
            </Billboard>
          </group>
        );
      })}
    </group>
  );
}

function Axes({ is3D, size }: { is3D: boolean; size: number }) {
  const axes: [V3, V3][] = [
    [[-size, 0, 0], [size, 0, 0]],
    [[0, -size, 0], [0, size, 0]],
  ];
  if (is3D) axes.push([[0, 0, -size], [0, 0, size]]);
  return (
    <group>
      {axes.map((pts, i) => (
        <Line key={i} points={pts} color="#3a3a3a" lineWidth={1} />
      ))}
    </group>
  );
}

export default function LatticeScene({ basis, highlightBad }: LatticeSceneProps) {
  const is3D = basis.length === 3;
  const radius = is3D ? 6 : 10;

  return (
    <Canvas
      key={is3D ? "3d" : "2d"} // fresh camera when switching dimension
      camera={{ position: is3D ? [13, 9, 15] : [0, 0, 20], fov: 50, near: 0.1, far: 1000 }}
      style={{ background: "#0a0a0a" }}
    >
      <ambientLight intensity={0.6} />
      <pointLight position={[10, 10, 10]} intensity={1} />

      <Axes is3D={is3D} size={is3D ? 9 : 15} />
      <LatticePoints basis={basis} radius={radius} is3D={is3D} />
      <Parallelepiped basis={basis} color={highlightBad ? "#ff4444" : "#00d4ff"} />
      <BasisVectors basis={basis} />

      <OrbitControls
        enablePan
        enableZoom
        enableRotate
        autoRotate={is3D}
        autoRotateSpeed={0.6}
        minDistance={5}
        maxDistance={50}
      />
    </Canvas>
  );
}
