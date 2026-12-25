"""فصل سوم: آگوستوس، ROT13، کشف کلید از کلمه‌ی تک‌حرفی و سزار فارسی."""

import math
import string

PERSIAN_ALPHABET = "ابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"
# شکل‌های دیگر حروف که در الفبای ۳۲ حرفی نیستند
NORMALIZE = str.maketrans({"آ": "ا", "أ": "ا", "إ": "ا", "ي": "ی", "ئ": "ی",
                           "ك": "ک", "ؤ": "و", "ة": "ه"})


def shift_text(text, key, alphabet=string.ascii_uppercase):
    """سزار روی هر الفبایی؛ کلید منفی یعنی رمزگشایی."""
    n = len(alphabet)
    return "".join(alphabet[(alphabet.index(c) + key) % n] if c in alphabet else c for c in text)


def persian_encrypt(text, key):
    return shift_text(text.translate(NORMALIZE), key, PERSIAN_ALPHABET)


def persian_decrypt(text, key):
    return shift_text(text, -key, PERSIAN_ALPHABET)


def main():
    print("--- چالش ۱: رمز آگوستوس (k=1) ---")
    for cipher in ("UASB_JT_BMJWF", "UBSB_JT_BMJWF"):
        print(cipher, "->", shift_text(cipher, -1))

    print("\n--- چالش ۲: ROT13 ---")
    text = "THE KILLER IS THE GARDENER"
    once = shift_text(text, 13)
    print(text, "->", once, "->", shift_text(once, 13))
    print("شیفت‌هایی که وارون خودشان‌اند:", [k for k in range(26) if (2 * k) % 26 == 0])

    print("\n--- چالش ۳: V_DP_DOLYH ---")
    for plain in "IA":
        key = (ord("V") - ord(plain)) % 26
        print(f"اگر V={plain}: k={key:2d} ->", shift_text("V_DP_DOLYH", -key))
    print("تنها شیفتی که DOLYH را کلمه می‌کند: k= 3 ->", shift_text("V_DP_DOLYH", -3))
    print("با حرف اول L:                       k= 3 ->", shift_text("L_DP_DOLYH", -3))

    print("\n--- چالش ۴: سزار فارسی ---")
    print("تعداد حروف:", len(PERSIAN_ALPHABET), "| یکتا:", len(set(PERSIAN_ALPHABET)))
    message = "تارا زنده است"
    cipher = persian_encrypt(message, 3)
    print(message, "->", cipher, "->", persian_decrypt(cipher, 3))
    hits = [k for k in range(1, 32) if "تارا" in persian_decrypt(cipher, k)]
    print("جستجوی فراگیر با ۳۱ کلید، کلید پیداشده:", hits)

    print("\n--- چالش ۵: 26! ---")
    print(f"26! = {math.factorial(26):,} ≈ {math.factorial(26):.2e} (حدود 2^{math.log2(math.factorial(26)):.1f})")


if __name__ == "__main__":
    main()
