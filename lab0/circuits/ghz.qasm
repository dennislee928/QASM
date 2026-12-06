OPENQASM 3.0;
include "stdgates.inc";
// 3-qubit GHZ state (|000> + |111>)/√2.
qubit[3] q;
bit[3] c;
h q[0];
cx q[0], q[1];
cx q[0], q[2];
c = measure q;
