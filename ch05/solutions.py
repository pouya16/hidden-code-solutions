"""فصل پنجم: ویژنر دستی، حمله با متن معلوم و پد یک‌بار مصرف."""

import random
import string

ABC = string.ascii_uppercase


def vigenere(text, key, sign=1):
    """متن فقط حروف بزرگ؛ sign=-1 یعنی رمزگشایی."""
    return "".join(ABC[(ABC.index(c) + sign * ABC.index(key[i % len(key)])) % 26]
                   for i, c in enumerate(text))


def recover_key(cipher, plain):
    return vigenere(cipher, plain, -1)


def main():
    print("--- چالش ۱ ---")
    print("TARA + SAFE =", vigenere("TARA", "SAFE"))

    print("\n--- چالش ۲ ---")
    text = "ATTACKATDAWN"
    print("کلید D:    ", vigenere(text, "D"))
    print("کلید DDDDD:", vigenere(text, "DDDDD"))
    print("سزار با ۳: ", "".join(ABC[(ABC.index(c) + 3) % 26] for c in text))

    print("\n--- چالش ۳ ---")
    print("KICFVL - REPORT =", recover_key("KICFVL", "REPORT"))
    print("SECRET + REPORT =", vigenere("REPORT", "SECRET"))
    print("JIRFVM - REPORT =", recover_key("JIRFVM", "REPORT"))

    print("\n--- چالش ۴ ---")
    text = "THE" + "X" * 27 + "THE"
    cipher = vigenere(text, "KEY")
    print("THE + KEY =", cipher[:3], "و در موقعیت ۳۱:", cipher[30:33])

    print("\n--- چالش ۵ ---")
    rng = random.Random(5)
    secret = "ATTACKATDAWN"
    cipher = vigenere(secret, "".join(rng.choice(ABC) for _ in secret))
    print("متن رمزشده:", cipher)
    for guess in (secret, "SUNNYWEATHER", "RETREATTODAY"):
        key = recover_key(cipher, guess)
        print(f"  با کلید {key} می‌شود {vigenere(cipher, key, -1)}")


if __name__ == "__main__":
    main()
