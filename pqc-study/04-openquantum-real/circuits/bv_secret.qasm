// Bernstein-Vazirani: recover a hidden 5-bit secret s = 10110 with ONE oracle query.
// The oracle computes f(x) = s.x mod 2 (inner product). Classically you need n queries (x = e_i).
// Phase kickback on the |-> ancilla writes (-1)^(s.x) into the phase; H on every input turns it into |s>.
// Link to LWE: learning s from (x, s.x) is easy without noise (this circuit, or Gaussian elimination).
// Add noise and it becomes LPN / LWE, the problem behind ML-KEM. An LWE attacker only gets classical
// samples, never this superposition oracle, so the one-query trick does not apply.
// q[0..4] inputs -> c[0..4], q[5] ancilla (not measured), q[6] order marker -> c[5].
OPENQASM 2.0;
include "qelib1.inc";
qreg q[7];
creg c[6];
// ancilla to |->, inputs to uniform superposition
x q[5];
h q[0];
h q[1];
h q[2];
h q[3];
h q[4];
h q[5];
// oracle f(x) = s.x mod 2: one CNOT per 1-bit of s = 10110
cx q[1],q[5];
cx q[2],q[5];
cx q[4],q[5];
// back to the computational basis: inputs now hold s
h q[0];
h q[1];
h q[2];
h q[3];
h q[4];
// order marker
x q[6];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
measure q[3] -> c[3];
measure q[4] -> c[4];
measure q[6] -> c[5];
