"""فصل اول، چالش عملی: چرا طول رشته با چیزی که می‌بینیم فرق دارد؟"""

ZERO, ONE = "\u200b", "\u200c"


def hide(cover, secret):
    bits = "".join(f"{b:08b}" for b in secret.encode("utf-8"))
    return "".join(ONE if b == "1" else ZERO for b in bits) + cover


def extract(stego):
    bits = ""
    for char in stego:
        if char not in (ZERO, ONE):
            break
        bits += "1" if char == ONE else "0"
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)).decode("utf-8")


def main():
    cover, secret = "هوا امروز آفتابی است.", "قرار ساعت نه"
    stego = hide(cover, secret)
    print(f"نویسه‌های دیدنی متن عادی:        {len(cover)}")
    print(f"نویسه‌های پیام پنهان:            {len(secret)}")
    print(f"بایت‌های پیام در UTF-8:          {len(secret.encode('utf-8'))}")
    print(f"نویسه‌های نامرئی (بایت × ۸):     {len(stego) - len(cover)}")
    print(f"len(stego_result):               {len(stego)}")
    print(f"حجم فایل با UTF-8 (بایت):        {len(cover.encode())} -> {len(stego.encode())}")
    print(f"پیام استخراج‌شده:                {extract(stego)}")


if __name__ == "__main__":
    main()
