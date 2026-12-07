// 2D lattice helpers for the teaching visualisation. Basis rows are b1 and b2.

export type Vec2 = [number, number];
export type Basis2 = [Vec2, Vec2];

export const det = (B: Basis2) => B[0][0] * B[1][1] - B[0][1] * B[1][0];
export const norm = (v: Vec2) => Math.hypot(v[0], v[1]);

/** Angle between b1 and b2 in degrees (0–180). */
export function angleDeg(B: Basis2): number {
  const d = norm(B[0]) * norm(B[1]);
  if (d === 0) return 0;
  const c = (B[0][0] * B[1][0] + B[0][1] * B[1][1]) / d;
  return (Math.acos(Math.max(-1, Math.min(1, c))) * 180) / Math.PI;
}

/** Hadamard ratio (|det| / Π|b_i|)^(1/n): 1 = orthogonal, near 0 = nearly parallel. */
export function hadamardRatio(B: Basis2): number {
  const d = norm(B[0]) * norm(B[1]);
  return d === 0 ? 0 : Math.sqrt(Math.abs(det(B)) / d);
}

/**
 * Coordinates c with c1*b1 + c2*b2 = t, i.e. solve Bᵀ c = t.
 * Returns null when the basis is degenerate.
 */
export function coords(B: Basis2, t: Vec2): Vec2 | null {
  const D = det(B);
  if (D === 0) return null;
  // [b1x b2x; b1y b2y] [c1; c2] = [tx; ty]
  const c1 = (t[0] * B[1][1] - t[1] * B[1][0]) / D;
  const c2 = (B[0][0] * t[1] - B[0][1] * t[0]) / D;
  return [c1, c2];
}

export const combine = (B: Basis2, c: Vec2): Vec2 => [
  c[0] * B[0][0] + c[1] * B[1][0],
  c[0] * B[0][1] + c[1] * B[1][1],
];

/** Babai rounding: round the coordinates of t in basis B. */
export function babai(B: Basis2, t: Vec2): Vec2 | null {
  const c = coords(B, t);
  if (!c) return null;
  return combine(B, [Math.round(c[0]), Math.round(c[1])]);
}

/** Exact CVP by brute force around Babai's answer under a reduced (good) basis. */
export function closestPoint(good: Basis2, t: Vec2, range = 6): Vec2 | null {
  const c = coords(good, t);
  if (!c) return null;
  const c0: Vec2 = [Math.round(c[0]), Math.round(c[1])];
  let best: Vec2 | null = null;
  let bestD = Infinity;
  for (let i = -range; i <= range; i++) {
    for (let j = -range; j <= range; j++) {
      const p = combine(good, [c0[0] + i, c0[1] + j]);
      const d = Math.hypot(p[0] - t[0], p[1] - t[1]);
      if (d < bestD - 1e-9) {
        bestD = d;
        best = p;
      }
    }
  }
  return best;
}

/** True when B generates the same lattice as `ref`: ref⁻¹·B is an integer matrix with det ±1. */
export function sameLattice(ref: Basis2, B: Basis2): boolean {
  const D = det(ref);
  if (D === 0 || Math.abs(det(B)) !== Math.abs(D)) return false;
  // Each vector of B must have integer coordinates in ref.
  return B.every((v) => {
    const c = coords(ref, v);
    return !!c && c.every((x) => Math.abs(x - Math.round(x)) < 1e-9);
  });
}

/** B' = U·B  (rows of B' are integer combinations of rows of B). */
export function applyUnimodular(U: Basis2, B: Basis2): Basis2 {
  return [
    [U[0][0] * B[0][0] + U[0][1] * B[1][0], U[0][0] * B[0][1] + U[0][1] * B[1][1]],
    [U[1][0] * B[0][0] + U[1][1] * B[1][0], U[1][0] * B[0][1] + U[1][1] * B[1][1]],
  ];
}

export const dist = (a: Vec2, b: Vec2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
