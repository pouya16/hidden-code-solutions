"""فصل دوم: اسکیتل دستی، اسکیتل دولایه و یک نکته‌ی پنهان."""

import math
from collections import Counter


def encrypt(text, d):
    cols = math.ceil(len(text) / d)
    text = text.ljust(cols * d, "_")
    return "".join(text[row * cols + col] for col in range(cols) for row in range(d))


def decrypt(text, d):
    if len(text) % d:
        raise ValueError(f"طول {len(text)} بر قطر {d} بخش‌پذیر نیست")
    return "".join(text[row::d] for row in range(d))


def double_encrypt(text, d1=3, d2=4):
    return encrypt(encrypt(text, d1), d2)


def double_decrypt(text, length, d1=3, d2=4):
    """آخرین قفل باید اول باز شود: ابتدا d2 و بعد d1.

    length طول پیام اصلی است تا «_»هایی که در هر مرحله اضافه شده‌اند کنار گذاشته شوند.
    """
    after_first = math.ceil(length / d1) * d1
    return decrypt(decrypt(text, d2)[:after_first], d1)[:length]


def main():
    print("--- چالش ۱: رمزگشایی دستی با قطر ۳ ---")
    printed = "THRE_ENAT_GETSA"
    for row in range(3):
        print("  سطر", row + 1, ":", " ".join(printed[row::3]))
    print("رشته‌ی چاپی:", printed, "->", decrypt(printed, 3))
    fixed = encrypt("AGENTS_AT_THREE", 3)
    print("همان حروف:", sorted(printed) == sorted("AGENTS_AT_THREE"))
    print("رشته‌ی پیشنهادی:", fixed, "->", decrypt(fixed, 3))

    print("\n--- چالش ۲: جایگشت آمار حروف را عوض نمی‌کند ---")
    text = "ا" * 120 + "ب" * 880
    cipher = encrypt(text, 8)
    print("درصد «الف» پیش و پس از رمز:",
          Counter(text)["ا"] / 10, Counter(cipher)["ا"] / 10)

    print("\n--- چالش ۳: اسکیتل دولایه ---")
    message = "MEET_AT_DAWN_NOW"                # ۱۶ حرف
    cipher = double_encrypt(message)
    print(message, "->", cipher, f"(طول {len(cipher)})")
    print("اول ۴، بعد ۳:", double_decrypt(cipher, len(message)))
    try:
        print("اول ۳، بعد ۴:", decrypt(decrypt(cipher, 3), 4))
    except ValueError as error:
        print("اول ۳، بعد ۴:", error)

    print("\nوقتی طول پیام مضرب ۱۲ باشد:")
    message = "I_ALWAYS_LOVED_HER_MORE_"
    print("  ۳ و بعد ۴ :", double_encrypt(message, 3, 4))
    print("  ۴ و بعد ۳ :", double_encrypt(message, 4, 3))
    print("  فقط ۱۲    :", encrypt(message, 12))
    print("  بازکردن با ۱۲:", decrypt(double_encrypt(message), 12))


if __name__ == "__main__":
    main()
