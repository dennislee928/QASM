// Small-dimension (n = 2 or 3) lattice helpers for the teaching visualisation.
// A basis is an n×n array whose ROWS are the basis vectors b1..bn.

export type Vec = number[];

/** Colours for b1, b2, b3 (shared by the 3D scene, legend and inputs). */
export const VECTOR_COLORS = ["#00ff88", "#ff6600", "#c084fc"];
export type Basis = number[][];

/** Determinant by cofactor expansion (fine for n ≤ 3). */
export function det(M: Basis): number {
  const n = M.length;
  if (n === 1) return M[0][0];
  if (n === 2) return M[0][0] * M[1][1] - M[0][1] * M[1][0];
  let d = 0;
  for (let j = 0; j < n; j++) {
    const minor = M.slice(1).map((row) => row.filter((_, k) => k !== j));
    d += (j % 2 === 0 ? 1 : -1) * M[0][j] * det(minor);
  }
  return d;
}

export const norm = (v: Vec) => Math.hypot(...v);
export const dot = (a: Vec, b: Vec) => a.reduce((s, x, i) => s + x * b[i], 0);
export const dist = (a: Vec, b: Vec) => Math.hypot(...a.map((x, i) => x - b[i]));
export const transpose = (M: Basis): Basis => M[0].map((_, j) => M.map((r) => r[j]));

/** Angle between two vectors in degrees (0–180). */
export function angleBetween(a: Vec, b: Vec): number {
  const d = norm(a) * norm(b);
  if (d === 0) return 0;
  const c = dot(a, b) / d;
  return (Math.acos(Math.max(-1, Math.min(1, c))) * 180) / Math.PI;
}

/** Every pairwise angle: [[i, j, degrees], ...]. */
export function pairAngles(B: Basis): [number, number, number][] {
  const out: [number, number, number][] = [];
  for (let i = 0; i < B.length; i++)
    for (let j = i + 1; j < B.length; j++) out.push([i, j, angleBetween(B[i], B[j])]);
  return out;
}

/** Hadamard ratio (|det| / Π|b_i|)^(1/n): 1 = orthogonal, near 0 = nearly parallel. */
export function hadamardRatio(B: Basis): number {
  const p = B.reduce((acc, v) => acc * norm(v), 1);
  return p === 0 ? 0 : Math.pow(Math.abs(det(B)) / p, 1 / B.length);
}

/** Inverse via the adjugate (n ≤ 3). Returns null when singular. */
export function inverse(M: Basis): Basis | null {
  const n = M.length;
  const D = det(M);
  if (D === 0) return null;
  if (n === 1) return [[1 / D]];
  const cof = M.map((_, i) =>
    M.map((__, j) => {
      const minor = M.filter((_, r) => r !== i).map((row) => row.filter((_, c) => c !== j));
      return ((i + j) % 2 === 0 ? 1 : -1) * det(minor);
    })
  );
  // inverse = adj / D, adj = cofᵀ
  return cof[0].map((_, i) => cof.map((row) => row[i] / D));
}

const matVec = (M: Basis, v: Vec): Vec => M.map((row) => dot(row, v));

/** Coordinates c with Σ c_i·b_i = t, i.e. c = (Bᵀ)⁻¹ t. */
export function coords(B: Basis, t: Vec): Vec | null {
  const inv = inverse(transpose(B));
  return inv ? matVec(inv, t) : null;
}

/** Σ c_i·b_i */
export const combine = (B: Basis, c: Vec): Vec =>
  B[0].map((_, j) => B.reduce((s, row, i) => s + c[i] * row[j], 0));

/** Babai rounding: round the coordinates of t in basis B. */
export function babai(B: Basis, t: Vec): Vec | null {
  const c = coords(B, t);
  return c ? combine(B, c.map(Math.round)) : null;
}

/** Exact CVP by brute force around the rounded coordinates in a reduced (good) basis. */
export function closestPoint(good: Basis, t: Vec, range = good.length === 3 ? 3 : 6): Vec | null {
  const c = coords(good, t);
  if (!c) return null;
  const c0 = c.map(Math.round);
  const n = good.length;
  let best: Vec | null = null;
  let bestD = Infinity;
  const off = new Array(n).fill(-range);
  for (;;) {
    const p = combine(good, c0.map((x, i) => x + off[i]));
    const d = dist(p, t);
    if (d < bestD - 1e-9) {
      bestD = d;
      best = p;
    }
    // odometer increment over {-range..range}^n
    let k = 0;
    while (k < n && off[k] === range) off[k++] = -range;
    if (k === n) break;
    off[k]++;
  }
  return best;
}

/** True when B generates the same lattice as `ref`: |det| matches and every b_i is an integer combination of ref. */
export function sameLattice(ref: Basis, B: Basis): boolean {
  const D = det(ref);
  if (D === 0 || Math.abs(det(B)) !== Math.abs(D)) return false;
  return B.every((v) => {
    const c = coords(ref, v);
    return !!c && c.every((x) => Math.abs(x - Math.round(x)) < 1e-9);
  });
}

/** B' = U·B (rows of B' are integer combinations of rows of B). */
export const applyUnimodular = (U: Basis, B: Basis): Basis => U.map((row) => combine(B, row));

// 3D teaching pair. G3 is short and near-orthogonal (|det| = 12, Hadamard ≈ 0.99);
// BAD3 = U3·G3 with det U3 = −1, so it spans the same lattice (Hadamard ≈ 0.35).
export const GOOD3: Basis = [
  [2, 1, 0],
  [-1, 2, 1],
  [0, -1, 2],
];
export const U3: Basis = [
  [3, 2, 2],
  [2, 1, 1],
  [2, 1, 2],
];
export const BAD3: Basis = applyUnimodular(U3, GOOD3);
export const U2: Basis = [
  [5, 3],
  [3, 2],
];
