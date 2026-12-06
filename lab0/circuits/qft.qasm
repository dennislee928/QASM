OPENQASM 3.0;
include "stdgates.inc";
// 3-qubit Quantum Fourier Transform applied to |000>.
// QFT|000> is the uniform superposition, so each of the 8
// computational-basis states has ideal probability 1/8.
// Gate order: H and controlled-phase on q[0]→q[2], then SWAP q[0], q[2].
qubit[3] q;
bit[3] c;
h q[0];
cp(pi / 2) q[1], q[0];
cp(pi / 4) q[2], q[0];
h q[1];
cp(pi / 2) q[2], q[1];
h q[2];
swap q[0], q[2];
c = measure q;
