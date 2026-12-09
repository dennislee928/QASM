// Toy elliptic-curve discrete-log (ECDLP) on y^2 = x^3 + 7 over F_11 -- the SHAPE of
// secp256k1, shrunk so an ~108-qubit noisy device can run it. Generator G = [2, 2]
// has order 4; the public point Q = k*G = [2, 9] with secret k = 3.
// Shor's discrete-log algorithm on the order-4 group:
//   a,b in {0..3} (2 qubits each) in uniform superposition; oracle writes the group-element
//   index r = (a + k*b) mod 4 of a*G + b*Q into the result register; inverse QFT on a and b.
//   Ideal outcomes (u,v) satisfy v = k*u (mod 4): 4 of 16 states, 25% each; pure noise = 25% total.
// Classical post-processing (runner/report.py): for odd u, k = v * u^-1 (mod 4); majority vote;
// then check k_hat * G == Q on the toy curve. This recovers the toy key; see the report for why
// the same procedure does NOT scale to secp256k1 (it needs ~2330 logical qubits, ~1.3e11 Toffoli).
// q0,q1 = a -> c0,c1 (u); q2,q3 = b -> c2,c3 (v); q4,q5 = result (unmeasured); q6 marker -> c4.
OPENQASM 2.0;
include "qelib1.inc";
qreg q[7];
creg c[5];
// a and b to uniform superposition
h q[0];
h q[1];
h q[2];
h q[3];
// oracle: result = (a + k*b) mod 4 with k = 3  (a weights 1,2; b weights k*1, k*2 mod 4)
h q[5];
cx q[4],q[5];
tdg q[5];
cx q[0],q[5];
t q[5];
cx q[4],q[5];
tdg q[5];
cx q[0],q[5];
t q[4];
t q[5];
cx q[0],q[4];
t q[0];
tdg q[4];
cx q[0],q[4];
h q[5];
cx q[0],q[4];
cx q[1],q[5];
cx q[2],q[5];
h q[5];
cx q[4],q[5];
tdg q[5];
cx q[2],q[5];
t q[5];
cx q[4],q[5];
tdg q[5];
cx q[2],q[5];
t q[4];
t q[5];
cx q[2],q[4];
t q[2];
tdg q[4];
cx q[2],q[4];
h q[5];
cx q[2],q[4];
cx q[3],q[5];
// inverse QFT on a (q0,q1) and b (q2,q3); the final swap is folded into the readout
h q[1];
cu1(-pi/2) q[0],q[1];
h q[0];
h q[3];
cu1(-pi/2) q[2],q[3];
h q[2];
// order marker (always |1>): lets analysis.py detect the output bit order
x q[6];
// bit-reversed readout per register (compensates the omitted QFT swap)
measure q[1] -> c[0];
measure q[0] -> c[1];
measure q[3] -> c[2];
measure q[2] -> c[3];
measure q[6] -> c[4];
