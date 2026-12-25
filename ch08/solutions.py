"""فصل هشتم: XOR، طول کلید، وارون فیستل و پنگوئن ECB."""

import struct
import zlib
from pathlib import Path

KEYS = [(0x1A2B3C4D + i * 0x11111111) & 0xFFFFFFFF for i in range(16)]


def f_function(half, key):
    """تابع F کتاب؛ لازم نیست معکوس‌پذیر باشد."""
    s = []
    for i in range(4):
        b = half[i] ^ ((key >> (8 * i)) & 0xFF)
        s.append(((b * 167 + 89) ^ (b >> 3)) & 0xFF)
    return bytes(s[(i - 1) % 4] ^ s[i] for i in range(4))


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def one_round(left, right, key, f=f_function):
    return right, xor(left, f(right, key))


def undo_round(left1, right1, key, f=f_function):
    """R0 = L1  و  L0 = R1 xor F(L1, K)؛ تابع F وارون نمی‌شود."""
    return xor(right1, f(left1, key)), left1


def encrypt_block(block):
    left, right = block[:4], block[4:]
    for key in KEYS:
        left, right = one_round(left, right, key)
    return right + left


def decrypt_block(block):
    right, left = block[:4], block[4:]
    for key in reversed(KEYS):
        left, right = undo_round(left, right, key)
    return left + right


def blocks(data):
    if len(data) % 8:
        raise ValueError("طول داده باید مضرب ۸ بایت باشد")
    return [data[i:i + 8] for i in range(0, len(data), 8)]


def ecb_encrypt(data):
    return b"".join(encrypt_block(b) for b in blocks(data))


def cbc_encrypt(data, iv):
    out, previous = [], iv
    for block in blocks(data):
        previous = encrypt_block(xor(block, previous))
        out.append(previous)
    return b"".join(out)


def cbc_decrypt(data, iv):
    out, previous = [], iv
    for block in blocks(data):
        out.append(xor(decrypt_block(block), previous))
        previous = block
    return b"".join(out)


def draw_penguin(size=160):
    """یک پنگوئن ساده‌ی خاکستری؛ هر پیکسل یک بایت."""
    shapes = [  # (مرکز x، مرکز y، شعاع x، شعاع y، روشنی)
        (.40, .92, .11, .04, 150), (.60, .92, .11, .04, 150),
        (.50, .58, .27, .34, 20), (.50, .25, .17, .17, 20),
        (.50, .64, .18, .25, 235), (.44, .22, .045, .05, 255), (.56, .22, .045, .05, 255),
        (.45, .23, .018, .022, 0), (.55, .23, .018, .022, 0), (.50, .31, .06, .03, 150)]
    image = bytearray(b"\xff" * size * size)
    for cx, cy, rx, ry, shade in shapes:
        for y in range(size):
            for x in range(size):
                if ((x / size - cx) / rx) ** 2 + ((y / size - cy) / ry) ** 2 <= 1:
                    image[y * size + x] = shade
    return bytes(image)


def write_gray_png(path, width, pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    height = len(pixels) // width
    raw = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    Path(path).write_bytes(
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def side_by_side(images, size, gap=10):
    spacer = b"\x80" * gap
    return b"".join(spacer.join(im[y * size:(y + 1) * size] for im in images) for y in range(size))


def main():
    print("--- چالش ۱: XOR ---")
    p, k = 0b10110010, 0b11010110
    print(f"P = {p:08b}\nK = {k:08b}\nC = {p ^ k:08b}\nC xor K = {p ^ k ^ k:08b}")

    print("\n--- چالش ۲: عمر کلید ---")
    print(f"2^72 = {2 ** 72:,}")
    years = 2 ** 72 / (365.25 * 86400)
    print(f"زمان: {years:.3e} سال = {years / 1e9:,.0f} میلیارد سال")
    print(f"نسبت به عمر جهان (۱۳٫۸ میلیارد سال): {years / 13.8e9:,.0f} برابر")

    print("\n--- چالش ۳: وارون کردن یک دور ---")
    l0, r0 = b"TARA", b"_001"
    l1, r1 = one_round(l0, r0, KEYS[0])
    print("L1, R1 =", l1, r1.hex(), "->", undo_round(l1, r1, KEYS[0]))

    def constant(half, key):  # تابعی که هرگز وارون ندارد
        return b"\x07\x07\x07\x07"
    print("با F ثابت و وارون‌ناپذیر ->", undo_round(*one_round(l0, r0, 0, constant), 0, constant))

    print("\n--- چالش ۴: پنگوئن ---")
    size, iv = 160, bytes.fromhex("0f1e2d3c4b5a6978")  # در عمل IV باید هر بار تصادفی باشد
    penguin = draw_penguin(size)
    ecb, cbc = ecb_encrypt(penguin), cbc_encrypt(penguin, iv)
    for name, data in (("اصلی", penguin), ("ECB", ecb), ("CBC", cbc)):
        print(f"{name}: {len(set(blocks(data)))} بلوک متفاوت از {len(blocks(data))}")
    print("بازگشایی CBC درست است:", cbc_decrypt(cbc, iv) == penguin)
    target = Path(__file__).parent / "penguin.png"
    write_gray_png(target, 3 * size + 20, side_by_side([penguin, ecb, cbc], size))
    print("تصویر:", target.name, "(از چپ: اصلی، ECB، CBC)")


if __name__ == "__main__":
    main()
