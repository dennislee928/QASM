"""A toy elliptic curve of the SAME SHAPE as secp256k1 — y^2 = x^3 + 7 — but over a
tiny prime field, used only so the quantum circuit has something concrete to point at.

secp256k1 uses p ~ 2^256 and has a prime group order ~ 2^256. Here p = 11 and the chosen
generator G has order 4, so the whole discrete-log problem fits in a 7-qubit toy circuit.
Nothing in this file touches a real key; the "secret" k is a public constant of the demo.

Standard library only.
"""

P = 11            # field prime (secp256k1 shape, |p| = 256 bits there; 4 bits here)
B = 7             # curve constant b in y^2 = x^3 + b (same b as secp256k1)
G = (2, 2)        # generator; on this curve it has order 4
SECRET_K = 3      # the discrete log we pretend not to know; Q = k*G
SUBGROUP_ORDER = 4

O = None          # point at infinity (identity)


def is_on_curve(point):
    if point is O:
        return True
    x, y = point
    return (y * y - (x * x * x + B)) % P == 0


def add(point_a, point_b):
    if point_a is O:
        return point_b
    if point_b is O:
        return point_a
    x1, y1 = point_a
    x2, y2 = point_b
    if x1 == x2 and (y1 + y2) % P == 0:
        return O
    if point_a == point_b:
        m = (3 * x1 * x1) * pow(2 * y1, -1, P) % P
    else:
        m = (y2 - y1) * pow((x2 - x1) % P, -1, P) % P
    x3 = (m * m - x1 - x2) % P
    y3 = (m * (x1 - x3) - y1) % P
    return (x3, y3)


def mul(k, point=G):
    """Scalar multiple k*point by repeated addition (fine for an order-4 group)."""
    result = O
    for _ in range(k % SUBGROUP_ORDER):
        result = add(result, point)
    return result


def order(point):
    n, cur = 1, point
    while cur is not O:
        cur = add(cur, point)
        n += 1
        if n > 1000:
            raise RuntimeError("point order not found (not in a small subgroup)")
    return n


def public_point():
    """Q = k*G, the only 'public key' in this demo."""
    return mul(SECRET_K, G)


def recover_check(k_hat):
    """True iff k_hat*G == Q, i.e. the recovered scalar really is the discrete log."""
    if k_hat is None:
        return False
    return mul(k_hat % SUBGROUP_ORDER, G) == public_point()


def summary():
    return {
        "curve": f"y^2 = x^3 + {B} over F_{P} (same shape as secp256k1: y^2 = x^3 + 7)",
        "field_prime_p": P,
        "generator_G": list(G),
        "generator_order": order(G),
        "public_point_Q": list(public_point()),
        "secret_k": SECRET_K,
        "note": (
            "Toy parameters only. secp256k1 uses p ~ 2^256 and a prime group order ~ 2^256; "
            "its discrete log has never been solved classically or on quantum hardware."
        ),
    }


if __name__ == "__main__":
    import json
    assert is_on_curve(G) and order(G) == SUBGROUP_ORDER
    assert recover_check(SECRET_K) and not recover_check((SECRET_K + 1) % 4)
    print(json.dumps(summary(), indent=2))
