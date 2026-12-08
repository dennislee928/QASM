// Grover search over N = 8 items for the marked item |110>, with the optimal 2 iterations.
// Ideal success: 1 iteration 78.1%, 2 iterations 94.5%, 3 iterations 33.0% (over-rotation).
// Random guessing: 1/8 = 12.5%.  Optimal iterations ~ (pi/4)*sqrt(N): a quadratic, not exponential, speedup.
// Each iteration = oracle (CCZ) + diffusion (CCZ): 12 CNOTs, 24 in total, so hardware noise shows clearly.
// Scale: a Grover preimage search on SHA-256 needs ~2^128 iterations, each a full SHA-256 circuit.
// q[0..2] search register -> c[0..2], q[3] order marker -> c[3].
OPENQASM 2.0;
include "qelib1.inc";
qreg q[4];
creg c[4];
h q[0];
h q[1];
h q[2];
// iteration 1: oracle flips the phase of |110>
x q[0];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[1];
t q[2];
cx q[0],q[1];
t q[0];
tdg q[1];
cx q[0],q[1];
x q[0];
// iteration 1: diffusion (inversion about the mean)
h q[0];
x q[0];
h q[1];
x q[1];
h q[2];
x q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[1];
t q[2];
cx q[0],q[1];
t q[0];
tdg q[1];
cx q[0],q[1];
x q[0];
h q[0];
x q[1];
h q[1];
x q[2];
h q[2];
// iteration 2: oracle flips the phase of |110>
x q[0];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[1];
t q[2];
cx q[0],q[1];
t q[0];
tdg q[1];
cx q[0],q[1];
x q[0];
// iteration 2: diffusion (inversion about the mean)
h q[0];
x q[0];
h q[1];
x q[1];
h q[2];
x q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[2];
cx q[1],q[2];
tdg q[2];
cx q[0],q[2];
t q[1];
t q[2];
cx q[0],q[1];
t q[0];
tdg q[1];
cx q[0],q[1];
x q[0];
h q[0];
x q[1];
h q[1];
x q[2];
h q[2];
// order marker
x q[3];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
measure q[3] -> c[3];
