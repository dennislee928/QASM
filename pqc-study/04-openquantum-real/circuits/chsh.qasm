// CHSH Bell test: does the device produce correlations no classical system can?
// Four copies of |Phi+> = (|00>+|11>)/sqrt2, one per CHSH measurement setting, all in one shot.
// Alice measures at angle a in {0, pi/2}, Bob at b in {pi/4, -pi/4} (X-Z plane, via ry(-angle)).
// E(a,b) = P(same) - P(different) = cos(a-b) ideally.
// S = E(a0,b0) + E(a0,b1) + E(a1,b0) - E(a1,b1).
// Any local hidden-variable (classical) model: |S| <= 2.  Quantum maximum: 2*sqrt2 = 2.83.
// Pair k = (q[2k], q[2k+1]) -> (c[k], c[7-k]): mirrored readout, so the result does not
// depend on the output bit order and no marker qubit is needed (8 qubits total).
OPENQASM 2.0;
include "qelib1.inc";
qreg q[8];
creg c[8];
// pair 0: setting (a0, b0) = (0.0000, 0.7854) rad
h q[0];
cx q[0],q[1];
ry(-0.785398163397) q[1];
// pair 1: setting (a0, b1) = (0.0000, -0.7854) rad
h q[2];
cx q[2],q[3];
ry(0.785398163397) q[3];
// pair 2: setting (a1, b0) = (1.5708, 0.7854) rad
h q[4];
cx q[4],q[5];
ry(-1.570796326795) q[4];
ry(-0.785398163397) q[5];
// pair 3: setting (a1, b1) = (1.5708, -0.7854) rad
h q[6];
cx q[6],q[7];
ry(-1.570796326795) q[6];
ry(0.785398163397) q[7];
measure q[0] -> c[0];
measure q[1] -> c[7];
measure q[2] -> c[1];
measure q[3] -> c[6];
measure q[4] -> c[2];
measure q[5] -> c[5];
measure q[6] -> c[3];
measure q[7] -> c[4];
