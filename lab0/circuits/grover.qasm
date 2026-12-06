OPENQASM 3.0;
include "stdgates.inc";
// 2-qubit Grover search, one iteration, marked state |11>.
// For N=4 with one marked item, a single Grover iteration
// yields the marked state with ideal probability 1.
qubit[2] q;
bit[2] c;
// Uniform superposition.
h q[0];
h q[1];
// Oracle: phase-flip |11>.
cz q[0], q[1];
// Diffusion operator: H^n (2|00><00| - I) H^n
// (X^n CZ X^n implements the |00> phase flip).
h q[0];
h q[1];
x q[0];
x q[1];
cz q[0], q[1];
x q[0];
x q[1];
h q[0];
h q[1];
c = measure q;
