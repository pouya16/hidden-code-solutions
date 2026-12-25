"""فصل چهارم: بسامد فارسی، متن بدون E و رمزی که بسامد را صاف می‌کند."""

import random
from collections import Counter
from pathlib import Path

ENGLISH = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [
    8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153, 0.772, 4.025, 2.406,
    6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056, 2.758, 0.978, 2.360, 0.150, 1.974, 0.074]))
NORMALIZE = str.maketrans({"آ": "ا", "أ": "ا", "إ": "ا", "ي": "ی", "ئ": "ی", "ك": "ک", "ؤ": "و"})


def top_letters(text, count=5):
    letters = [c for c in text.translate(NORMALIZE) if c.isalpha()]
    return [(c, n, 100 * n / len(letters)) for c, n in Counter(letters).most_common(count)], len(letters)


def without_e():
    """توزیع مورد انتظار انگلیسی وقتی حرف E ممنوع باشد."""
    rest = {c: p for c, p in ENGLISH.items() if c != "E"}
    total = sum(rest.values())
    return sorted(((c, 100 * p / total) for c, p in rest.items()), key=lambda x: -x[1])


def homophonic_table(rng):
    """رمز هم‌آوا: هر حرف به اندازه‌ی بسامدش نماد عددی از 000 تا 999 می‌گیرد."""
    symbols = [f"{i:03d}" for i in range(1000)]
    rng.shuffle(symbols)
    table = {}
    for char, percent in ENGLISH.items():
        size = max(1, round(percent * 9.9))
        table[char], symbols = symbols[:size], symbols[size:]
    return table


def main():
    print("--- چالش ۲: پنج حرف پرتکرار فارسی ---")
    text = (Path(__file__).parent / "sample_fa.txt").read_text(encoding="utf-8")
    for sample in (text, "ژاله ژاکت پوشید"):
        top, total = top_letters(sample)
        print(f"{total} حرف:", "، ".join(f"{c} {n} بار ({p:.1f}٪)" for c, n, p in top))

    print("\n--- چالش ۳: انگلیسی بدون E ---")
    print("، ".join(f"{c} {p:.1f}٪" for c, p in without_e()[:6]))

    print("\n--- چالش ۵: رمز هم‌آوا ---")
    rng = random.Random(4)
    table = homophonic_table(rng)
    reverse = {s: c for c, group in table.items() for s in group}
    print("تعداد نمادهای E، T و Z:", len(table["E"]), len(table["T"]), len(table["Z"]))
    message = "MEETMEHERE"
    cipher = [rng.choice(table[c]) for c in message]
    print(message, "->", " ".join(cipher), "->", "".join(reverse[s] for s in cipher))
    long_text = rng.choices(list(ENGLISH), weights=list(ENGLISH.values()), k=20000)
    simple = Counter(long_text).most_common(1)[0][1] / 200
    flat = Counter(rng.choice(table[c]) for c in long_text).most_common(1)[0][1] / 200
    print(f"پرتکرارترین نماد در ۲۰۰۰۰ حرف: جانشینی ساده {simple:.1f}٪، هم‌آوا {flat:.2f}٪")


if __name__ == "__main__":
    main()
