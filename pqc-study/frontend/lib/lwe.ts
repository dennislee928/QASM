// Toy LWE: a TypeScript port of pqc-study/01-lattice-lwe-lab/lwe.go.
// Educational only. The parameters are tiny and the PRNG is NOT cryptographic.

export interface LweParams {
  n: number; // dimension
  q: number; // modulus
  E: number; // noise bound: e ∈ [-E, E]
  m: number; // number of public samples
}

export interface LweRun {
  params: LweParams;
  bit: 0 | 1;
  s: number[];
  A: number[][];
  e: number[];
  b: number[];
  selected: boolean[];
  u: number[];
  v: number;
  us: number; // u·s mod q
  w: number; // v - u·s mod q
  decrypted: 0 | 1;
  correct: boolean;
  noiseSum: number; // Σ_{i∈S} e_i  (signed, not reduced)
  ideal: number; // bit·⌊q/2⌋
  threshold: number; // ⌊q/4⌋
  centeredW: number; // w mapped to (-q/2, q/2]
  worstCase: number; // m·E, the largest |Σe| possible
}

export function mod(a: number, q: number): number {
  const r = a % q;
  return r < 0 ? r + q : r;
}

/** mulberry32: small seeded PRNG, so a given seed always gives the same result. */
export function makeRng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const randInt = (rng: () => number, max: number) => Math.floor(rng() * max);

export function runLwe(params: LweParams, bit: 0 | 1, seed: number): LweRun {
  const { n, q, E, m } = params;
  const rng = makeRng(seed);

  const s = Array.from({ length: n }, () => randInt(rng, q));
  const A = Array.from({ length: m }, () =>
    Array.from({ length: n }, () => randInt(rng, q))
  );
  const e = Array.from({ length: m }, () => randInt(rng, 2 * E + 1) - E);
  const b = A.map((row, i) =>
    mod(row.reduce((acc, a, j) => acc + a * s[j], 0) + e[i], q)
  );

  // Encrypt: pick a random subset S of the samples (at least one).
  const selected = Array.from({ length: m }, () => randInt(rng, 2) === 1);
  if (!selected.some(Boolean)) selected[0] = true;

  const u = new Array(n).fill(0);
  let v = 0;
  let noiseSum = 0;
  for (let i = 0; i < m; i++) {
    if (!selected[i]) continue;
    for (let j = 0; j < n; j++) u[j] = mod(u[j] + A[i][j], q);
    v = mod(v + b[i], q);
    noiseSum += e[i];
  }
  const half = Math.floor(q / 2);
  if (bit === 1) v = mod(v + half, q);

  // Decrypt
  const us = mod(
    u.reduce((acc, x, j) => acc + x * s[j], 0),
    q
  );
  const w = mod(v - us, q);
  const threshold = Math.floor(q / 4);
  const decrypted: 0 | 1 = w <= threshold || w >= q - threshold ? 0 : 1;
  const centeredW = w > q / 2 ? w - q : w;

  return {
    params,
    bit,
    s,
    A,
    e,
    b,
    selected,
    u,
    v,
    us,
    w,
    decrypted,
    correct: decrypted === bit,
    noiseSum,
    ideal: bit * half,
    threshold,
    centeredW,
    worstCase: m * E,
  };
}

/** Monte Carlo: fraction of (random bit, random seed) trials that decrypt wrongly. */
export function failureRate(
  params: LweParams,
  trials: number,
  baseSeed: number
): { failures: number; trials: number } {
  const rng = makeRng(baseSeed ^ 0x9e3779b9);
  let failures = 0;
  for (let t = 0; t < trials; t++) {
    const bit = (randInt(rng, 2) as 0 | 1);
    const seed = randInt(rng, 2 ** 31);
    if (!runLwe(params, bit, seed).correct) failures++;
  }
  return { failures, trials };
}

export const LWE_LIMITS = {
  n: [2, 16],
  q: [17, 3329],
  m: [2, 64],
} as const;

export function clampParams(p: LweParams): LweParams {
  const clamp = (x: number, lo: number, hi: number) =>
    Math.min(hi, Math.max(lo, Math.round(Number.isFinite(x) ? x : lo)));
  const n = clamp(p.n, LWE_LIMITS.n[0], LWE_LIMITS.n[1]);
  const q = clamp(p.q, LWE_LIMITS.q[0], LWE_LIMITS.q[1]);
  const E = clamp(p.E, 0, Math.floor(q / 4));
  const m = clamp(p.m, LWE_LIMITS.m[0], LWE_LIMITS.m[1]);
  return { n, q, E, m };
}
