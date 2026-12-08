"""Generate the teaching circuits in this folder (stdlib only).

    python make_circuits.py        # rewrites chsh / bv_secret / grover3 / shor15 .qasm

Every circuit:
- uses only qelib1 gates that analysis.py can simulate (h x ry t tdg cx cu1),
  with Toffoli / Fredkin decomposed by hand so nothing depends on the provider's
  gate library;
- is robust to the (undocumented) bit order of Open Quantum's output: either
  an "order marker" qubit that is always |1> and is measured into the highest
  classical bit (analysis.py detects the order from it), or, for chsh, a
  mirrored readout whose result is the same in both orders (no extra qubit).
- uses as few qubits as possible: run_real.py moves circuits off qubits that
  today's calibration does not offer, and fewer qubits means fewer ways to fail.
"""
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


class Qasm:
    def __init__(self, n_qubits, n_clbits, header):
        self.lines = [f"// {h}" if h else "//" for h in header]
        self.lines += ["OPENQASM 2.0;", 'include "qelib1.inc";', f"qreg q[{n_qubits}];", f"creg c[{n_clbits}];"]

    def comment(self, text):
        self.lines.append(f"// {text}")

    def g(self, gate, *qs, param=None):
        p = f"({param})" if param is not None else ""
        self.lines.append(f"{gate}{p} " + ",".join(f"q[{q}]" for q in qs) + ";")

    def ccz(self, a, b, c):
        """Controlled-controlled-Z = Toffoli without the H pair on the target (6 CNOT)."""
        g = self.g
        g("cx", b, c); g("tdg", c); g("cx", a, c); g("t", c)
        g("cx", b, c); g("tdg", c); g("cx", a, c); g("t", b); g("t", c)
        g("cx", a, b); g("t", a); g("tdg", b); g("cx", a, b)

    def ccx(self, a, b, c):
        self.g("h", c); self.ccz(a, b, c); self.g("h", c)

    def cswap(self, ctrl, a, b):
        """Fredkin: swap a,b when ctrl = 1 (8 CNOT)."""
        self.g("cx", b, a); self.ccx(ctrl, a, b); self.g("cx", b, a)

    def measure(self, q, c):
        self.lines.append(f"measure q[{q}] -> c[{c}];")

    def write(self, name):
        (HERE / f"{name}.qasm").write_text("\n".join(self.lines) + "\n")


def chsh():
    # 4 Bell pairs on q0..q7, each measured with a different CHSH setting. No marker:
    # pair k is read into c[k] (Alice) and c[7-k] (Bob), a mirrored layout, so
    # reversing the bit order maps every pair onto itself and only swaps Alice/Bob,
    # which leaves E = P(same) - P(different) unchanged.
    settings = [("a0", 0.0, "b0", math.pi / 4), ("a0", 0.0, "b1", -math.pi / 4),
                ("a1", math.pi / 2, "b0", math.pi / 4), ("a1", math.pi / 2, "b1", -math.pi / 4)]
    c = Qasm(8, 8, [
        "CHSH Bell test: does the device produce correlations no classical system can?",
        "Four copies of |Phi+> = (|00>+|11>)/sqrt2, one per CHSH measurement setting, all in one shot.",
        "Alice measures at angle a in {0, pi/2}, Bob at b in {pi/4, -pi/4} (X-Z plane, via ry(-angle)).",
        "E(a,b) = P(same) - P(different) = cos(a-b) ideally.",
        "S = E(a0,b0) + E(a0,b1) + E(a1,b0) - E(a1,b1).",
        "Any local hidden-variable (classical) model: |S| <= 2.  Quantum maximum: 2*sqrt2 = 2.83.",
        "Pair k = (q[2k], q[2k+1]) -> (c[k], c[7-k]): mirrored readout, so the result does not",
        "depend on the output bit order and no marker qubit is needed (8 qubits total).",
    ])
    for k, (_, a, _, b) in enumerate(settings):
        qa, qb = 2 * k, 2 * k + 1
        c.comment(f"pair {k}: setting ({settings[k][0]}, {settings[k][2]}) = ({a:.4f}, {b:.4f}) rad")
        c.g("h", qa)
        c.g("cx", qa, qb)
        if a:
            c.g("ry", qa, param=f"{-a:.12f}")
        if b:
            c.g("ry", qb, param=f"{-b:.12f}")
    for k in range(4):
        c.measure(2 * k, k)
        c.measure(2 * k + 1, 7 - k)
    c.write("chsh")


BV_SECRET = "10110"  # s4 s3 s2 s1 s0


def bv_secret():
    n = len(BV_SECRET)
    s = [int(b) for b in reversed(BV_SECRET)]  # s[i] = bit i
    anc, marker = n, n + 1
    c = Qasm(n + 2, n + 1, [
        f"Bernstein-Vazirani: recover a hidden {n}-bit secret s = {BV_SECRET} with ONE oracle query.",
        "The oracle computes f(x) = s.x mod 2 (inner product). Classically you need n queries (x = e_i).",
        "Phase kickback on the |-> ancilla writes (-1)^(s.x) into the phase; H on every input turns it into |s>.",
        "Link to LWE: learning s from (x, s.x) is easy without noise (this circuit, or Gaussian elimination).",
        "Add noise and it becomes LPN / LWE, the problem behind ML-KEM. An LWE attacker only gets classical",
        "samples, never this superposition oracle, so the one-query trick does not apply.",
        f"q[0..{n-1}] inputs -> c[0..{n-1}], q[{anc}] ancilla (not measured), q[{marker}] order marker -> c[{n}].",
    ])
    c.comment("ancilla to |->, inputs to uniform superposition")
    c.g("x", anc)
    for i in range(n + 1):
        c.g("h", i)
    c.comment(f"oracle f(x) = s.x mod 2: one CNOT per 1-bit of s = {BV_SECRET}")
    for i in range(n):
        if s[i]:
            c.g("cx", i, anc)
    c.comment("back to the computational basis: inputs now hold s")
    for i in range(n):
        c.g("h", i)
    c.comment("order marker")
    c.g("x", marker)
    for i in range(n):
        c.measure(i, i)
    c.measure(marker, n)
    c.write("bv_secret")


GROVER_MARKED = "110"  # q2 q1 q0


def grover3():
    marked = [int(b) for b in reversed(GROVER_MARKED)]
    c = Qasm(4, 4, [
        f"Grover search over N = 8 items for the marked item |{GROVER_MARKED}>, with the optimal 2 iterations.",
        "Ideal success: 1 iteration 78.1%, 2 iterations 94.5%, 3 iterations 33.0% (over-rotation).",
        "Random guessing: 1/8 = 12.5%.  Optimal iterations ~ (pi/4)*sqrt(N): a quadratic, not exponential, speedup.",
        "Each iteration = oracle (CCZ) + diffusion (CCZ): 12 CNOTs, 24 in total, so hardware noise shows clearly.",
        "Scale: a Grover preimage search on SHA-256 needs ~2^128 iterations, each a full SHA-256 circuit.",
        "q[0..2] search register -> c[0..2], q[3] order marker -> c[3].",
    ])
    for i in range(3):
        c.g("h", i)
    for it in range(2):
        c.comment(f"iteration {it + 1}: oracle flips the phase of |{GROVER_MARKED}>")
        for i in range(3):
            if not marked[i]:
                c.g("x", i)
        c.ccz(0, 1, 2)
        for i in range(3):
            if not marked[i]:
                c.g("x", i)
        c.comment(f"iteration {it + 1}: diffusion (inversion about the mean)")
        for i in range(3):
            c.g("h", i)
            c.g("x", i)
        c.ccz(0, 1, 2)
        for i in range(3):
            c.g("x", i)
            c.g("h", i)
    c.comment("order marker")
    c.g("x", 3)
    for i in range(4):
        c.measure(i, i)
    c.write("grover3")


def shor15():
    # counting q0..q2 (q0 = least significant), work q3..q6 (w0..w3), marker q7
    cnt, w, marker = [0, 1, 2], [3, 4, 5, 6], 7
    c = Qasm(8, 4, [
        "Shor's algorithm factoring N = 15 with a = 7 (the quantum part: order finding by phase estimation).",
        "Order of 7 mod 15 is r = 4 (7, 4, 13, 1). Counting register (3 qubits) ideally reads y in {0,2,4,6},",
        "each 25%: y/8 = s/r. Classical post-processing: continued fraction of y/8 -> r; if 7^r = 1 mod 15,",
        "factors = gcd(7^(r/2) +- 1, 15) = 3 and 5. y = 2 or 6 succeeds (50% of shots ideally); random noise gives 25%.",
        "Honesty note: controlled-U^1 is compiled for the known start state |1> (2 CNOTs instead of 3 Fredkins),",
        "a common shortcut in small demos; controlled-U^2 (x4 mod 15) is the general Fredkin version; U^4 = identity.",
        "Real RSA-2048 needs thousands of logical (millions of physical) qubits; this shows the mechanism, not a threat.",
        "q[0..2] counting -> c[0..2] (c = y), q[3..6] work (not measured), q[7] order marker -> c[3].",
    ])
    c.comment("work register = |1>, counting register = uniform superposition")
    c.g("x", w[0])
    for q in cnt:
        c.g("h", q)
    c.comment("controlled-U^1 (x7 mod 15) on the known input |1>: |0001> -> |0111>")
    c.g("cx", cnt[0], w[1])
    c.g("cx", cnt[0], w[2])
    c.comment("controlled-U^2 (x4 mod 15 = rotate 4 bits left by 2): swap w0<->w2, w1<->w3")
    c.cswap(cnt[1], w[0], w[2])
    c.cswap(cnt[1], w[1], w[3])
    c.comment("controlled-U^4 = identity (7^4 = 1 mod 15): nothing to do")
    c.comment("inverse QFT on the counting register (swap q0<->q2 folded into the measurement mapping)")
    c.g("h", cnt[2])
    c.g("cu1", cnt[1], cnt[2], param="-pi/2")
    c.g("h", cnt[1])
    c.g("cu1", cnt[0], cnt[2], param="-pi/4")
    c.g("cu1", cnt[0], cnt[1], param="-pi/2")
    c.g("h", cnt[0])
    c.comment("order marker")
    c.g("x", marker)
    c.comment("bit-reversed readout instead of SWAP gates: y = c2 c1 c0")
    c.measure(cnt[2], 0)
    c.measure(cnt[1], 1)
    c.measure(cnt[0], 2)
    c.measure(marker, 3)
    c.write("shor15")


if __name__ == "__main__":
    chsh(); bv_secret(); grover3(); shor15()
    print("wrote chsh.qasm bv_secret.qasm grover3.qasm shor15.qasm")
