"""فصل هفتم: موقعیت crib، نقش بازتابنده، تابلوی تقسیم و گام دوگانه."""

import math
import string

ABC = string.ascii_uppercase
ROTORS = ["EKMFLGDQVZNTOWYHXUSPAIBRCJ", "AJDKSIRUXBLHWTMCQGZNPYFVOE", "BDFHJLCPRTXVZNYEIWGAKMUSQO"]
REFLECTOR = "YRUHQSLDPXNGOKMIEBFZCWVJAT"
NOTCHES = "QEV"  # حرفی که در آن هر روتور همسایه‌ی چپش را می‌چرخاند (I، II، III)


def crib_table(cipher, crib):
    """برای هر موقعیت (از ۱)، حرف‌هایی که با خودشان برخورد می‌کنند."""
    return {i + 1: [(j + 1, c) for j, c in enumerate(crib) if cipher[i + j] == c]
            for i in range(len(cipher) - len(crib) + 1)}


def forward(i, positions):
    for wiring, p in zip(reversed(ROTORS), reversed(positions)):
        i = (ABC.index(wiring[(i + p) % 26]) - p) % 26
    return i


def backward(i, positions):
    for wiring, p in zip(ROTORS, positions):
        i = (wiring.index(ABC[(i + p) % 26]) - p) % 26
    return i


def with_reflector(i, positions):
    return backward(ABC.index(REFLECTOR[forward(i, positions)]), positions)


def step(positions):
    """گام واقعی انیگما: روتور وسط وقتی روی شکاف خودش باشد هم می‌چرخد."""
    left, middle, right = positions
    middle_at_notch = ABC[middle] == NOTCHES[1]
    right_at_notch = ABC[right] == NOTCHES[2]
    return ((left + middle_at_notch) % 26,
            (middle + (middle_at_notch or right_at_notch)) % 26,
            (right + 1) % 26)


def period():
    state = (0, 0, 0)
    for _ in range(26 ** 3):  # از حالت‌های گذرا بیرون می‌آییم
        state = step(state)
    start, count = state, 0
    while True:
        state, count = step(state), count + 1
        if state == start:
            return count


def main():
    print("--- چالش ۱: WETTER زیر XBAWETKLPORTERS ---")
    for place, hits in crib_table("XBAWETKLPORTERS", "WETTER").items():
        print(f"موقعیت {place:2d}:", "رد، " + "، ".join(f"حرف {j} ({c})" for j, c in hits) if hits else "ممکن")

    print("\n--- چالش ۲: با بازتابنده و بدون آن ---")
    key = tuple(ABC.index(c) for c in "SKY")
    print("با بازتابنده، وارون خودش است:", all(with_reflector(with_reflector(i, key), key) == i for i in range(26)))
    print("با بازتابنده، حرف‌های ثابت:", sum(with_reflector(i, key) == i for i in range(26)))
    print("بدون بازتابنده، وارون خودش است:", all(forward(forward(i, key), key) == i for i in range(26)))
    fixed = [sum(forward(i, (a, b, c)) == i for i in range(26))
             for a in range(26) for b in range(26) for c in range(26)]
    print(f"بدون بازتابنده، تنظیم‌هایی که دست‌کم یک حرف ثابت دارند: {sum(f > 0 for f in fixed):,} از {len(fixed):,}")

    print("\n--- چالش ۳: تابلوی تقسیم ---")
    ways = math.factorial(26) // (math.factorial(6) * math.factorial(10) * 2 ** 10)
    print(f"۱۰ سیم: {ways:,}")
    for orders in (6, 60):
        print(f"با {orders} چیدمان روتور: {orders * 26 ** 3 * ways:,} ≈ {orders * 26 ** 3 * ways:.3e}")

    print("\n--- چالش ۴: گام دوگانه ---")
    state = tuple(ABC.index(c) for c in "ADU")
    trace = ["".join(ABC[i] for i in state)]
    for _ in range(4):
        state = step(state)
        trace.append("".join(ABC[i] for i in state))
    print(" -> ".join(trace))
    print(f"دوره‌ی تناوب شبیه‌سازی‌شده: {period():,} | کاهش: {1 - period() / 26 ** 3:.2%}")


if __name__ == "__main__":
    main()
