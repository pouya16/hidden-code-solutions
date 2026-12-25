"""فصل یازدهم: غربال دستی BB84 و محاسبه‌ی خطای ۲۵ درصدی."""

import random
from fractions import Fraction
from itertools import product


def sift(bits, bases_a, bases_b):
    places = [i + 1 for i, (a, b) in enumerate(zip(bases_a, bases_b)) if a == b]
    return places, "".join(str(bits[i - 1]) for i in places)


def exact_qber():
    """همه‌ی حالت‌های هم‌احتمال وقتی صافی آرمان و تارا یکی است."""
    error = Fraction(0)
    for eve_basis_wrong, tara_luck_wrong in product((0, 1), repeat=2):
        if eve_basis_wrong and tara_luck_wrong:
            error += Fraction(1, 4)
    return error


def simulate(photons, seed=11):
    rng = random.Random(seed)
    kept = errors = 0
    for _ in range(photons):
        bit, a, e, t = rng.getrandbits(1), rng.getrandbits(1), rng.getrandbits(1), rng.getrandbits(1)
        seen_by_eve = bit if e == a else rng.getrandbits(1)
        seen_by_tara = seen_by_eve if t == e else rng.getrandbits(1)
        if a == t:
            kept += 1
            errors += seen_by_tara != bit
    return kept, errors / kept


def main():
    print("--- چالش ۲: غربالگری ---")
    places, key = sift([1, 0, 1, 1, 0], "+x+x+", "++xx+")
    print("شماره‌های مشترک:", places, "| کلید:", key, f"({len(key)} بیت، در مبنای ده {int(key, 2)})")
    print("\n--- چالش ۳: خطای شنودگر ---")
    print("محاسبه‌ی دقیق:", exact_qber())
    kept, qber = simulate(200_000)
    print(f"شبیه‌سازی با {kept:,} بیت غربال‌شده: {qber:.2%}")
    for n in (10, 20, 50, 100):
        print(f"احتمال لو نرفتن شنود با مقایسه‌ی {n} بیت: {0.75 ** n:.2e}")


if __name__ == "__main__":
    main()
