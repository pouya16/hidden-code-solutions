"""فصل دهم: اثر بهمن‌آسا، مسیر مرکل، ماینینگ، روز تولد و نمک."""

import hashlib
import hmac
import os
import time


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def merkle_levels(documents):
    levels = [[sha(d) for d in documents]]
    while len(levels[-1]) > 1:
        level = levels[-1]
        if len(level) % 2:
            level.append(level[-1])
        levels.append([sha(level[i] + level[i + 1]) for i in range(0, len(level), 2)])
    return levels


def merkle_proof(levels, index):
    """هش همسایه در هر طبقه؛ index از صفر."""
    proof = []
    for level in levels[:-1]:
        proof.append(level[index ^ 1])
        index //= 2
    return proof


def verify_proof(document, index, proof, root):
    current = sha(document)
    for neighbour in proof:
        current = sha(neighbour + current) if index % 2 else sha(current + neighbour)
        index //= 2
    return current == root


def mine(difficulty, header="1|2067-04-16|merkle-root|previous-hash|"):
    nonce, target = 0, "0" * difficulty
    while not sha(f"{header}{nonce}").startswith(target):
        nonce += 1
    return nonce


def birthday(people, days=365):
    different = 1.0
    for i in range(people):
        different *= (days - i) / days
    return 1 - different


def find_collision(hex_digits):
    """تصادم روی هش کوتاه‌شده؛ خروجی: دو ورودی و تعداد امتحان‌ها."""
    seen, i = {}, 0
    while True:
        short = sha(f"file-{i}")[:hex_digits]
        if short in seen:
            return f"file-{seen[short]}", f"file-{i}", i + 1
        seen[short] = i
        i += 1


def store_password(password):
    salt = os.urandom(16)
    return salt, hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1)


def check_password(password, salt, stored):
    attempt = hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1)
    return hmac.compare_digest(attempt, stored)


def main():
    print("--- چالش ۱: اثر بهمن‌آسا ---")
    a, b = sha("I owe Behnam 1000 Toman."), sha("I owe Behnam 9000 Toman.")
    print(a, b, sep="\n")
    print("بیت‌های متفاوت:", (int(a, 16) ^ int(b, 16)).bit_count(), "از ۲۵۶ | رقم‌های یکسان:",
          sum(x == y for x, y in zip(a, b)), "از ۶۴")

    print("\n--- چالش ۲: مسیر مرکل برای یک میلیون سند ---")
    levels = merkle_levels([f"document {i}" for i in range(1, 1_000_001)])
    root, index = levels[-1][0], 542_121 - 1
    proof = merkle_proof(levels, index)
    print(f"تعداد هش‌های لازم: {len(proof)} ({len(proof) * 32} بایت)")
    print("سند ۵۴۲۱۲۱ در بلوک هست:", verify_proof("document 542121", index, proof, root))
    print("سند جعلی پذیرفته می‌شود:", verify_proof("document X", index, proof, root))

    print("\n--- چالش ۳: ماینینگ ---")
    for difficulty in (1, 3, 4, 5):
        start = time.perf_counter()
        nonce = mine(difficulty)
        print(f"difficulty={difficulty}: nonce={nonce:>9,} | میانگین نظری {16 ** difficulty:>9,} | {time.perf_counter() - start:.2f} ثانیه")

    print("\n--- چالش ۴: روز تولد ---")
    print(f"۲۲ نفر: {birthday(22):.1%} | ۲۳ نفر: {birthday(23):.1%} | جذر ۳۶۵ = {365 ** .5:.1f}")
    x, y, tries = find_collision(8)
    print(f"تصادم روی ۳۲ بیت اول: {x} و {y} -> {sha(x)[:8]} پس از {tries:,} امتحان (2^16 = {2 ** 16:,})")
    print(f"2^32 = {2 ** 32:,} | 2^128 = {2 ** 128:.2e}")

    print("\n--- چالش ۵: نمک ---")
    rainbow = {sha(p): p for p in ("123456", "password", "qwerty")}
    print("هش بدون نمک در جدول آماده:", rainbow.get(sha("123456")))
    first, second = store_password("123456"), store_password("123456")
    print("دو کاربر با رمز یکسان، هش یکسان دارند؟", first[1] == second[1])
    print("ورود درست:", check_password("123456", *first), "| ورود غلط:", check_password("1234567", *first))


if __name__ == "__main__":
    main()
