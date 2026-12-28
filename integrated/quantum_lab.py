"""Small ideal state-vector experiments for the Learning Center.

Run python3 quantum_lab.py with Python 3.9 or later. No packages or device
access are needed. The bit strings read from left to right, wire 0 first.
The arrays grow exponentially with wire count. Keep the examples small.
"""

from cmath import exp
from math import cos, isclose, pi, sin, sqrt


def zero(wires):
    """Prepare 00...0. Each spot stores an amplitude, including unused labels."""
    return [1 + 0j] + [0j] * (2**wires - 1)


def mask_for(state, wire):
    """In a three-wire array A, B, C have place values 4, 2, 1."""
    size = len(state)
    if size < 2 or size & (size - 1):
        raise ValueError("Use a power of two entries")
    if not 0 <= wire < size.bit_length() - 1:
        raise IndexError("Wire outside register")
    return size >> (wire + 1)


def probabilities(state):
    p = [abs(a)**2 for a in state]
    if not isclose(sum(p), 1, abs_tol=1e-10):
        raise ValueError("Probabilities no longer sum to one")
    return p


def gate(state, wire, matrix):
    """Apply a 2 by 2 gate to each pair differing in one bit."""
    mask = mask_for(state, wire)
    (a, b), (c, d) = matrix
    out = state.copy()
    for i in range(len(state)):
        if i & mask:
            continue  # Start only from the member with that bit set to zero.
        j = i ^ mask
        out[i] = a*state[i] + b*state[j]
        out[j] = c*state[i] + d*state[j]
    return out


r = 1 / sqrt(2)
H = ((r, r), (r, -r))
Z = ((1, 0), (0, -1))


def controlled_flip(state, control, target):
    if control == target:
        raise ValueError("Control and target must differ")
    check = mask_for(state, control)
    flip = mask_for(state, target)
    out = state.copy()
    for i, amplitude in enumerate(state):
        destination = i ^ flip if i & check else i
        out[destination] = amplitude
    return out


def bell_test(change_sign):
    """Encode, optionally flip the relative sign, then undo the encoding."""
    state = controlled_flip(gate(zero(2), 0, H), 0, 1)
    if change_sign:
        state = gate(state, 0, Z)
    return gate(controlled_flip(state, 0, 1), 0, H)


def fourier(state, inverse=False):
    """Direct reference formula. O(N squared) work for N amplitudes."""
    n = len(state)
    sign = -1 if inverse else 1
    result = []
    for k in range(n):
        total = 0j
        for x, value in enumerate(state):
            total += value * exp(sign * 2j*pi*x*k/n)
        result.append(total/sqrt(n))
    return result


def phase_pattern(turns, wires=3):
    """Assume an exact eigenstate and construct the control amplitudes directly."""
    n = 2**wires
    controls = [exp(2j*pi*k*turns)/sqrt(n) for k in range(n)]
    return fourier(controls, inverse=True)


def amplify_breaches(state, losses, threshold):
    """Mark breach rows and reflect about the uniform state (lesson 72)."""
    if len(state) != len(losses) or not losses:
        raise ValueError("Supply one loss for each address")
    marked = [-a if loss > threshold else a for a, loss in zip(state, losses)]
    mean = sum(marked)/len(marked)
    return [2*mean - a for a in marked]


def drive_all(state, angle):
    """Apply the same X rotation to the three atoms, one wire at a time."""
    c, s = cos(angle/2), -1j*sin(angle/2)
    for wire in range(3):
        state = gate(state, wire, ((c, s), (s, c)))
    return state


def phase_step(state, energies, duration):
    return [a * exp(-1j*energy*duration)
            for a, energy in zip(state, energies)]


def energy_table(reward, middle, penalty, tail):
    """List costs in 000 to 111 order. Only A and C share the tail term."""
    energies = []
    for i in range(8):
        a, b, c = i >> 2, (i >> 1) & 1, i & 1
        cost = -reward*(a+c) - middle*b + penalty*(a*b+b*c) + tail*a*c
        energies.append(cost)
    return energies


def analog(distance=5, duration=2, steps=800):
    """Illustrative schedule in micrometres, microseconds and radians per µs."""
    if distance <= 0 or duration < 0 or steps < 1:
        raise ValueError("Check distance, duration and step count")
    state = zero(3)
    penalty = 8 * (5/distance)**6
    dt = duration/steps
    for k in range(steps):
        # Freeze both controls at the midpoint of this short interval.
        fraction = (k + 0.5)/steps
        detuning = -3 + 6*fraction
        omega = 2*sin(pi*fraction)
        energies = energy_table(detuning, detuning, penalty, penalty/64)
        state = phase_step(state, energies, dt/2)
        state = drive_all(state, omega*dt)
        state = phase_step(state, energies, dt/2)
    return state


def digital(gamma=pi/8, beta=3*pi/8, middle=3):
    """One cost layer, one mixing layer. A and C have no explicit conflict."""
    state = zero(3)
    for wire in range(3):
        state = gate(state, wire, H)
    state = phase_step(state, energy_table(3, middle, 8, 0), gamma)
    return drive_all(state, 2*beta)


def report(title, state):
    width = len(state).bit_length() - 1
    print(title)
    for i, chance in enumerate(probabilities(state)):
        print(f"  {i:0{width}b}  {chance:8.3%}")


def verify():
    """Test limiting cases and compare with the course's independent examples."""
    assert mask_for(zero(3), 0) == 4
    assert isclose(probabilities(bell_test(False))[0], 1)
    assert isclose(probabilities(bell_test(True))[2], 1)
    assert isclose(probabilities(phase_pattern(3/8))[3], 1)
    example = [r, 0, r*1j, 0]
    restored = fourier(fourier(example), inverse=True)
    assert max(abs(a-b) for a, b in zip(example, restored)) < 1e-10
    assert all(isclose(p, 1/8) for p in probabilities(digital(beta=0)))
    assert isclose(probabilities(digital())[5], 0.31574, abs_tol=1e-5)
    assert isclose(probabilities(analog(duration=0))[0], 1)
    losses = [1, 2, 4, 9]
    marked = amplify_breaches([0.5]*4, losses, 6)
    assert probabilities(marked) == [0, 0, 0, 1]
    assert probabilities(amplify_breaches(marked, losses, 6)) == [0.25]*4
    coarse = probabilities(analog())
    fine = probabilities(analog(steps=1600))
    assert isclose(fine[5], 0.56326, abs_tol=1e-5)
    assert max(abs(a-b) for a, b in zip(coarse, fine)) < 1e-5


if __name__ == "__main__":
    verify()
    print("Reference checks passed. These are ideal probabilities.")
    report("Sign test", bell_test(True))
    report("Phase of 3/8 turn", phase_pattern(3/8))
    report("Analog sweep", analog())
    report("One marking and reflection", amplify_breaches([0.5]*4, [1, 2, 4, 9], 6))
    report("Digital layer", digital())
