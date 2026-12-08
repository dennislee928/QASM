// Shor's algorithm factoring N = 15 with a = 7 (the quantum part: order finding by phase estimation).
// Order of 7 mod 15 is r = 4 (7, 4, 13, 1). Counting register (3 qubits) ideally reads y in {0,2,4,6},
// each 25%: y/8 = s/r. Classical post-processing: continued fraction of y/8 -> r; if 7^r = 1 mod 15,
// factors = gcd(7^(r/2) +- 1, 15) = 3 and 5. y = 2 or 6 succeeds (50% of shots ideally); random noise gives 25%.
// Honesty note: controlled-U^1 is compiled for the known start state |1> (2 CNOTs instead of 3 Fredkins),
// a common shortcut in small demos; controlled-U^2 (x4 mod 15) is the general Fredkin version; U^4 = identity.
// Real RSA-2048 needs thousands of logical (millions of physical) qubits; this shows the mechanism, not a threat.
// q[0..2] counting -> c[0..2] (c = y), q[3..6] work (not measured), q[7] order marker -> c[3].
OPENQASM 2.0;
include "qelib1.inc";
qreg q[8];
creg c[4];
// work register = |1>, counting register = uniform superposition
x q[3];
h q[0];
h q[1];
h q[2];
// controlled-U^1 (x7 mod 15) on the known input |1>: |0001> -> |0111>
cx q[0],q[4];
cx q[0],q[5];
// controlled-U^2 (x4 mod 15 = rotate 4 bits left by 2): swap w0<->w2, w1<->w3
cx q[5],q[3];
h q[5];
cx q[3],q[5];
tdg q[5];
cx q[1],q[5];
t q[5];
cx q[3],q[5];
tdg q[5];
cx q[1],q[5];
t q[3];
t q[5];
cx q[1],q[3];
t q[1];
tdg q[3];
cx q[1],q[3];
h q[5];
cx q[5],q[3];
cx q[6],q[4];
h q[6];
cx q[4],q[6];
tdg q[6];
cx q[1],q[6];
t q[6];
cx q[4],q[6];
tdg q[6];
cx q[1],q[6];
t q[4];
t q[6];
cx q[1],q[4];
t q[1];
tdg q[4];
cx q[1],q[4];
h q[6];
cx q[6],q[4];
// controlled-U^4 = identity (7^4 = 1 mod 15): nothing to do
// inverse QFT on the counting register (swap q0<->q2 folded into the measurement mapping)
h q[2];
cu1(-pi/2) q[1],q[2];
h q[1];
cu1(-pi/4) q[0],q[2];
cu1(-pi/2) q[0],q[1];
h q[0];
// order marker
x q[7];
// bit-reversed readout instead of SWAP gates: y = c2 c1 c0
measure q[2] -> c[0];
measure q[1] -> c[1];
measure q[0] -> c[2];
measure q[7] -> c[3];
