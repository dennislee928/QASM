OPENQASM 3.0;
include "stdgates.inc";
// Bell state |Φ+> = (|00> + |11>)/√2 on 2 qubits.
qubit[2] q;
bit[2] c;
h q[0];
cx q[0], q[1];
c = measure q;
