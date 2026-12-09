"""Generate ecdlp_toy_z4.qasm (stdlib only): the quantum core of a discrete-log attack
on the toy curve in runner/toy_curve.py, shrunk to something an ~108-qubit noisy device
can actually run.

    python make_circuit.py        # rewrites ecdlp_toy_z4.qasm

This is Shor's discrete-log algorithm on the order-4 group <G>:
  two 2-qubit registers a, b in uniform superposition; an oracle writes the group element
  index r = (a + k*b) mod 4 of a*G + b*Q into a 2-qubit result register; inverse QFT on a
  and b; measure a -> (u) and b -> (v). Ideally v = k*u (mod 4) (4 of 16 outcomes, 25%),
  from which classical post-processing recovers k = v * u^-1 (mod 4) for odd u.

Gate set is restricted to what analysis.py simulates (h x t tdg cx cu1); Toffoli is
decomposed by hand (ccz + H). An "order marker" qubit, always |1> and measured into the
top classical bit, lets analysis.py detect the provider's (undocumented) output bit order.

Qubit layout: q0,q1 = a (u-register), q2,q3 = b (v-register), q4,q5 = result (not measured),
q6 = order marker. Classical: c0,c1 = u, c2,c3 = v, c4 = marker.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "runner"))
import toy_curve

K = toy_curve.SECRET_K
A0, A1, B0, B1, R0, R1, MARKER = 0, 1, 2, 3, 4, 5, 6


class Qasm:
    def __init__(self, n_qubits, n_clbits, header):
        self.lines = [f"// {h}" for h in header]
        self.lines += ["OPENQASM 2.0;", 'include "qelib1.inc";',
                       f"qreg q[{n_qubits}];", f"creg c[{n_clbits}];"]

    def comment(self, text):
        self.lines.append(f"// {text}")

    def g(self, gate, *qs, param=None):
        p = f"({param})" if param is not None else ""
        self.lines.append(f"{gate}{p} " + ",".join(f"q[{q}]" for q in qs) + ";")

    def ccz(self, a, b, c):
        """Controlled-controlled-Z (Toffoli minus the H pair), 6 CNOT."""
        g = self.g
        g("cx", b, c); g("tdg", c); g("cx", a, c); g("t", c)
        g("cx", b, c); g("tdg", c); g("cx", a, c); g("t", b); g("t", c)
        g("cx", a, b); g("t", a); g("tdg", b); g("cx", a, b)

    def ccx(self, a, b, c):
        self.g("h", c); self.ccz(a, b, c); self.g("h", c)

    def measure(self, q, c):
        self.lines.append(f"measure q[{q}] -> c[{c}];")

    def add_const_mod4(self, ctrl, const):
        """Controlled add of a constant into the 2-bit result register (R0 low, R1 high)."""
        const %= 4
        if const == 1:                       # increment: carry then low bit
            self.ccx(ctrl, R0, R1); self.g("cx", ctrl, R0)
        elif const == 2:                      # flip the high bit
            self.g("cx", ctrl, R1)
        elif const == 3:                      # +2 then +1
            self.g("cx", ctrl, R1); self.ccx(ctrl, R0, R1); self.g("cx", ctrl, R0)

    def write(self, name):
        (HERE / f"{name}.qasm").write_text("\n".join(self.lines) + "\n")


def build():
    q = public_q = toy_curve.public_point()
    c = Qasm(7, 5, [
        "Toy elliptic-curve discrete-log (ECDLP) on y^2 = x^3 + 7 over F_11 -- the SHAPE of",
        f"secp256k1, shrunk so an ~108-qubit noisy device can run it. Generator G = {list(toy_curve.G)}",
        f"has order 4; the public point Q = k*G = {list(public_q)} with secret k = {K}.",
        "Shor's discrete-log algorithm on the order-4 group:",
        "  a,b in {0..3} (2 qubits each) in uniform superposition; oracle writes the group-element",
        "  index r = (a + k*b) mod 4 of a*G + b*Q into the result register; inverse QFT on a and b.",
        "  Ideal outcomes (u,v) satisfy v = k*u (mod 4): 4 of 16 states, 25% each; pure noise = 25% total.",
        "Classical post-processing (runner/report.py): for odd u, k = v * u^-1 (mod 4); majority vote;",
        "then check k_hat * G == Q on the toy curve. This recovers the toy key; see the report for why",
        "the same procedure does NOT scale to secp256k1 (it needs ~2330 logical qubits, ~1.3e11 Toffoli).",
        "q0,q1 = a -> c0,c1 (u); q2,q3 = b -> c2,c3 (v); q4,q5 = result (unmeasured); q6 marker -> c4.",
    ])
    c.comment("a and b to uniform superposition")
    for i in (A0, A1, B0, B1):
        c.g("h", i)
    c.comment(f"oracle: result = (a + k*b) mod 4 with k = {K}  (a weights 1,2; b weights k*1, k*2 mod 4)")
    c.add_const_mod4(A0, 1)
    c.add_const_mod4(A1, 2)
    c.add_const_mod4(B0, (K * 1) % 4)
    c.add_const_mod4(B1, (K * 2) % 4)
    c.comment("inverse QFT on a (q0,q1) and b (q2,q3); the final swap is folded into the readout")
    for lo, hi in ((A0, A1), (B0, B1)):
        c.g("h", hi)
        c.g("cu1", lo, hi, param="-pi/2")
        c.g("h", lo)
    c.comment("order marker (always |1>): lets analysis.py detect the output bit order")
    c.g("x", MARKER)
    c.comment("bit-reversed readout per register (compensates the omitted QFT swap)")
    c.measure(A1, 0)
    c.measure(A0, 1)
    c.measure(B1, 2)
    c.measure(B0, 3)
    c.measure(MARKER, 4)
    return c


if __name__ == "__main__":
    build().write("ecdlp_toy_z4")
    print("wrote ecdlp_toy_z4.qasm")
