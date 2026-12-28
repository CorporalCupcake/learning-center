"""Lesson 30. Run Deutsch's algorithm on the four one-bit functions.

Use Qiskit 2.2 or later in the 2.x series. No hardware account is required.
The circuit reads only the input qubit. Its result is 0 for matching answers
and 1 for different answers. Building a test oracle is separate from querying it.
"""

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def make_oracle(f0, f1):
    """Make a reversible gate that flips the work qubit when f(input) is 1."""
    box = QuantumCircuit(2, name=f"f{f0}{f1}")
    if f0 == 1:
        box.x(1)       # Set the action for input 0, initially for both inputs.
    if f0 != f1:
        box.cx(0, 1)   # Reverse that action only for input 1.
    return box.to_gate()


def deutsch(oracle):
    """Build the same circuit for any supplied oracle."""
    circuit = QuantumCircuit(2, 1)  # Two qubits and one classical result bit.
    circuit.x(1)
    circuit.h(0)       # Input qubit in plus.
    circuit.h(1)       # Work qubit in minus.
    circuit.append(oracle, [0, 1])
    circuit.h(0)       # Compare the signs on the two input alternatives.
    circuit.measure(0, 0)
    return circuit


if __name__ == "__main__":
    sampler = StatevectorSampler()
    for f0, f1 in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        circuit = deutsch(make_oracle(f0, f1))
        job = sampler.run([circuit], shots=32)
        counts = job.result()[0].data.c.get_counts()
        print(f"f(0)={f0}  f(1)={f1}  measured {counts}")
        assert counts == {str(f0 ^ f1): 32}
