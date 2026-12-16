import math
import os

SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
    79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157,
    163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239,
    241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317, 331,
    337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421,
    431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509,
    521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613,
    617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701, 709,
    719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809, 811, 821,
    823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911, 919,
    929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997,
)
SMALL_LIMIT = 997 * 997
SMALL_PROD = math.prod(SMALL_PRIMES)

MR_BASES_32 = (2, 7, 61)
MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
SMALL_SET = frozenset(SMALL_PRIMES)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n < SMALL_LIMIT:
        if (n & 1) == 0:
            return n == 2
        if math.gcd(n, SMALL_PROD) != 1:
            return n in SMALL_SET
        return True
    d = n - 1
    tz = (d & -d).bit_length() - 1
    d >>= tz
    nm1 = n - 1
    bases = MR_BASES_32 if n < 4759123141 else MR_BASES_64
    for a in bases:
        a %= n
        if not a:
            continue
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(tz - 1):
            x = (x * x) % n
            if x == nm1:
                break
        else:
            return False
    return True


def pollard_brent(n: int) -> int:
    gcd = math.gcd
    if (n & 1) == 0:
        return 2
    r = math.isqrt(n)
    if r * r == n:
        return r
    c = 1
    while True:
        y = 2
        r_lim = 1
        q = 1
        g = 1
        while g == 1:
            x = y
            for _ in range(r_lim):
                y = (y * y + c) % n
            k = 0
            while k < r_lim and g == 1:
                ys = y
                step = 128 if r_lim - k > 128 else r_lim - k
                for _ in range(step):
                    y = (y * y + c) % n
                    diff = x - y if x > y else y - x
                    q = (q * diff) % n
                    if q == 0:
                        break
                g = gcd(q, n)
                k += step
            r_lim <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                diff = x - ys if x > ys else ys - x
                g = gcd(diff, n)
        if g < n:
            return g
        c += 1


def factor_odd_large(n: int, out: list[int]) -> None:
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    r = math.isqrt(n)
    if r * r == n:
        sub: list[int] = []
        factor_odd_large(r, sub)
        out.extend(sub)
        out.extend(sub)
        return
    d = pollard_brent(n)
    factor_odd_large(d, out)
    factor_odd_large(n // d, out)


def factorize(n: int, cache: dict[int, str]) -> str:
    cached = cache.get(n)
    if cached is not None:
        return cached
    orig = n
    factors: list[int] = []
    tz = (n & -n).bit_length() - 1
    if tz:
        factors.extend([2] * tz)
        n >>= tz
    if n > 1 and math.gcd(n, SMALL_PROD) > 1:
        for p in SMALL_PRIMES:
            if n % p == 0:
                while n % p == 0:
                    factors.append(p)
                    n //= p
                if n < p * p:
                    break
    if n > 1:
        factor_odd_large(n, factors)
    factors.sort()
    ans = " ".join(map(str, factors))
    cache[orig] = ans
    return ans


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, in_name), "r", encoding="ascii") as f:
        nums = list(map(int, f.read().split()))
    n_count = nums[0]
    cache: dict[int, str] = {}
    out = [factorize(nums[i], cache) for i in range(1, n_count + 1)]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, in_name[:-3] + ".out"), "w", encoding="ascii") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
