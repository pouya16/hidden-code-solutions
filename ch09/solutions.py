"""فصل نهم: RSA دستی، مرد میانی و رمزنگاری ترکیبی.

این کد آموزشی است: RSA بدون padding و رمز جریانی دست‌ساز برای کار واقعی امن نیستند.
"""

import hashlib
import secrets


def is_prime(n, rounds=24):
    """آزمون میلر-رابین."""
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for _ in range(rounds):
        x = pow(secrets.randbelow(n - 3) + 2, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def random_prime(bits, e=65537):
    while True:
        p = secrets.randbits(bits) | (3 << (bits - 2)) | 1
        if p % e != 1 and is_prime(p):
            return p


def rsa_keys(bits=1024, e=65537):
    p = random_prime(bits // 2)
    q = random_prime(bits // 2)
    while q == p:
        q = random_prime(bits // 2)
    return (e, p * q), (pow(e, -1, (p - 1) * (q - 1)), p * q)


def digest(data):
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def sign(message, private):
    return pow(digest(message), *private)


def verify(message, signature, public):
    return pow(signature, *public) == digest(message)


def stream_cipher(data, key):
    """نقش AES را بازی می‌کند: XOR با دنباله‌ای که از SHA-256(کلید + شمارنده) می‌آید."""
    out = bytearray()
    for i in range(0, len(data), 32):
        pad = hashlib.sha256(key + (i // 32).to_bytes(8, "big")).digest()
        out += bytes(a ^ b for a, b in zip(data[i:i + 32], pad))
    return bytes(out)


def dh_key(shared):
    return hashlib.sha256(str(shared).encode()).digest()


def mitm_demo():
    p, g = 2 ** 127 - 1, 3
    alice, bob, eve = (secrets.randbelow(p - 3) + 2 for _ in range(3))
    public_a, public_b, public_e = (pow(g, x, p) for x in (alice, bob, eve))
    # ایو هر دو عدد عمومی را با عدد خودش عوض می‌کند
    alice_key = dh_key(pow(public_e, alice, p))
    bob_key = dh_key(pow(public_e, bob, p))
    print("کلید آلیس = کلید باب؟", alice_key == bob_key)
    print("ایو هر دو کلید را دارد؟", dh_key(pow(public_a, eve, p)) == alice_key
          and dh_key(pow(public_b, eve, p)) == bob_key)
    sent = stream_cipher("ساعت نه، کنار پل".encode(), alice_key)
    read_by_eve = stream_cipher(sent, alice_key)
    forwarded = stream_cipher(read_by_eve.replace("نه".encode(), "ده".encode()), bob_key)
    print("ایو می‌خواند:", read_by_eve.decode(), "| باب می‌گیرد:", stream_cipher(forwarded, bob_key).decode())
    # دفاع: آلیس عدد عمومی‌اش را امضا می‌کند
    public, private = rsa_keys()
    signature = sign(str(public_a).encode(), private)
    print("امضای عدد واقعی آلیس معتبر است؟", verify(str(public_a).encode(), signature, public))
    print("امضا برای عدد جعلی ایو معتبر است؟", verify(str(public_e).encode(), signature, public))


def hybrid_demo():
    public, private = rsa_keys()
    movie = secrets.token_bytes(300_000)
    session_key = secrets.token_bytes(32)
    locked_key = pow(int.from_bytes(session_key, "big"), *public)
    locked_movie = stream_cipher(movie, session_key)
    received_key = pow(locked_key, *private).to_bytes(32, "big")
    print(f"با RSA فقط {len(session_key)} بایت رمز شد و با رمز متقارن {len(movie):,} بایت")
    print("گیرنده فایل را سالم گرفت؟", stream_cipher(locked_movie, received_key) == movie)


def main():
    print("--- چالش ۲: RSA با n=33 و e=3 ---")
    p, q = next((i, 33 // i) for i in range(2, 33) if 33 % i == 0)
    phi = (p - 1) * (q - 1)
    d = pow(3, -1, phi)
    m = pow(4, d, 33)
    print(f"p={p}, q={q}, phi={phi}, d={d}, M=4^{d} mod 33={m}, بررسی: {m}^3 mod 33={pow(m, 3, 33)}")
    print("\n--- چالش ۳: مرد میانی ---")
    mitm_demo()
    print("\n--- چالش ۵: رمزنگاری ترکیبی ---")
    hybrid_demo()


if __name__ == "__main__":
    main()
