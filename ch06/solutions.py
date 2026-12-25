"""فصل ششم: کازیسکی دستی، تفکیک ستونی، تصادف، فریدمن و کلید خودکار."""

import math
import string
from collections import Counter

ABC = string.ascii_uppercase
SAMPLE = """
The old lighthouse stood at the end of the northern road, and nobody in the village could
remember a time when its lamp had not been burning. Every evening the keeper climbed the narrow
stairs, cleaned the glass, and wrote a few words in the heavy book that lay beside the window.
Most of the notes were about the weather or the passing ships, but some of them were letters to
a sister who had moved across the sea many years before. He never sent them. When he grew too
old to climb the stairs, a young teacher from the school offered to take his place for the
winter. She found the book on her first night, read it until the morning, and then carried the
letters one by one to the post office. In the spring an answer arrived, written in a small and
careful hand, asking whether the lamp was still burning.
"""


def letters(text):
    return "".join(c for c in text.upper() if c in ABC)


def vigenere(text, key, sign=1):
    return "".join(ABC[(ABC.index(c) + sign * ABC.index(key[i % len(key)])) % 26]
                   for i, c in enumerate(text))


def coincidence(text):
    """شاخص انطباق: احتمال این‌که دو حرف تصادفی از متن یکی باشند."""
    n = len(text)
    return sum(c * (c - 1) for c in Counter(text).values()) / (n * (n - 1))


def friedman_scan(cipher, longest=12):
    """میانگین شاخص انطباق ستون‌ها برای هر طول کلید."""
    return {size: sum(coincidence(cipher[i::size]) for i in range(size)) / size
            for size in range(1, longest + 1)}


def autokey_encrypt(text, key):
    return vigenere(text, (key + text)[:len(text)])


def autokey_decrypt(cipher, key):
    stream, plain = list(key), ""
    for i, c in enumerate(cipher):
        plain += ABC[(ABC.index(c) - ABC.index(stream[i])) % 26]
        stream.append(plain[-1])
    return plain


def main():
    print("--- چالش ۱ ---")
    d1, d2 = 45 - 10, 129 - 45
    print(f"d1={d1}, d2={d2}, gcd={math.gcd(d1, d2)}")

    print("\n--- چالش ۲ ---")
    cipher = "DVWKHOORZ"
    print("ستون‌ها:", [cipher[i::3] for i in range(3)])
    print("هر سه ستون با شیفت ۳:", vigenere(cipher, "DDD", -1))

    print("\n--- چالش ۳ ---")
    print("CAT زیر DOG:", vigenere("CAT", "DOG"))
    print("BED زیر ECA:", vigenere("BED", "ECA"))
    print("BOY زیر EAB:", vigenere("BOY", "EAB"))
    n = 1000
    print(f"تکرار تصادفی مورد انتظار در {n} حرف: {math.comb(n - 2, 2) / 26 ** 3:.1f} جفت")

    print("\n--- چالش ۴: فریدمن ---")
    plain = letters(SAMPLE)
    cipher = vigenere(plain, "LIGHT")
    print(f"{len(plain)} حرف | متن اصلی: {coincidence(plain):.4f} | کاملاً تصادفی: {1 / 26:.4f}")
    for size, value in friedman_scan(cipher).items():
        print(f"  L={size:2d}: {value:.4f}", "<--" if value > 0.055 else "")

    print("\n--- چالش ۵: کلید خودکار ---")
    text = "ATTACKATDAWNATTACKATDAWN"
    print("ویژنر معمولی:", vigenere(text, "LIGHT"))
    cipher = autokey_encrypt(text, "LIGHT")
    print("کلید خودکار: ", cipher, "->", autokey_decrypt(cipher, "LIGHT"))
    broken = cipher[:2] + ("A" if cipher[2] != "A" else "B") + cipher[3:]
    print("یک حرف خراب: ", autokey_decrypt(broken, "LIGHT"))
    scan = friedman_scan(autokey_encrypt(plain, "LIGHT"))
    print("بیشترین شاخص فریدمن برای کلید خودکار:", f"{max(scan.values()):.4f}")


if __name__ == "__main__":
    main()
