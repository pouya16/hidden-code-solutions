"""آزمون پاسخ‌ها:  python -m unittest discover -s tests"""

import importlib.util
import random
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(chapter):
    spec = importlib.util.spec_from_file_location(f"ch{chapter:02d}", ROOT / f"ch{chapter:02d}" / "solutions.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Solutions(unittest.TestCase):
    def test_ch01_length(self):
        m = load(1)
        stego = m.hide("متن‌ عادی", "راز a")
        self.assertEqual(len(stego), len("متن‌ عادی") + 8 * len("راز a".encode()))
        self.assertEqual(m.extract(stego), "راز a")

    def test_ch02_scytale(self):
        m = load(2)
        self.assertEqual(m.decrypt("THRE_ENAT_GETSA", 3), "TEN_TH_AGSRETEA")
        self.assertEqual(m.decrypt("ASTG_HEARNTET_E", 3), "AGENTS_AT_THREE")
        rng = random.Random(2)
        for length in range(1, 80):
            text = "".join(rng.choice("ABCDEFG") for _ in range(length))
            self.assertEqual(m.double_decrypt(m.double_encrypt(text), length), text)
            if length % 12 == 0:
                self.assertEqual(m.double_encrypt(text, 3, 4), m.double_encrypt(text, 4, 3))
                self.assertEqual(m.double_encrypt(text, 3, 4), m.encrypt(text, 12))

    def test_ch03_caesar(self):
        m = load(3)
        self.assertEqual(m.shift_text("UBSB_JT_BMJWF", -1), "TARA_IS_ALIVE")
        self.assertEqual(m.shift_text("L_DP_DOLYH", -3), "I_AM_ALIVE")
        self.assertEqual(len(set(m.PERSIAN_ALPHABET)), 32)
        text = "پیام محرمانه گژدم"
        for key in range(32):
            self.assertEqual(m.persian_decrypt(m.persian_encrypt(text, key), key), text)

    def test_ch04_frequencies(self):
        m = load(4)
        text = (ROOT / "ch04" / "sample_fa.txt").read_text(encoding="utf-8")
        self.assertEqual([c for c, _, _ in m.top_letters(text)[0]], list("اردیه"))
        table = m.homophonic_table(random.Random(1))
        used = [s for group in table.values() for s in group]
        self.assertEqual(len(used), len(set(used)))
        self.assertTrue(all(table.values()))

    def test_ch05_vigenere(self):
        m = load(5)
        self.assertEqual(m.vigenere("TARA", "SAFE"), "LAWE")
        self.assertEqual(m.recover_key("KICFVL", "REPORT"), "TENRES")
        self.assertEqual(m.recover_key("JIRFVM", "REPORT"), "SECRET")

    def test_ch06_kasiski_friedman_autokey(self):
        m = load(6)
        self.assertEqual(m.vigenere("CAT", "DOG"), m.vigenere("BOY", "EAB"))
        plain = m.letters(m.SAMPLE)
        for key in ("LIGHT", "SHADOW", "CRYPTEX"):
            scan = m.friedman_scan(m.vigenere(plain, key))
            self.assertEqual(min(size for size, ic in scan.items() if ic > 0.055), len(key))
            self.assertEqual(m.autokey_decrypt(m.autokey_encrypt(plain, key), key), plain)

    def test_ch07_enigma(self):
        m = load(7)
        table = m.crib_table("XBAWETKLPORTERS", "WETTER")
        self.assertEqual([place for place, hits in table.items() if not hits], [2, 5, 7, 8])
        self.assertEqual(table[10], [(3, "T")])
        self.assertEqual(m.period(), 16900)

    def test_ch08_blocks(self):
        m = load(8)
        rng = random.Random(8)
        data, iv = rng.randbytes(800), rng.randbytes(8)
        self.assertEqual(b"".join(m.decrypt_block(b) for b in m.blocks(m.ecb_encrypt(data))), data)
        self.assertEqual(m.cbc_decrypt(m.cbc_encrypt(data, iv), iv), data)
        white = b"\xff" * 80
        self.assertEqual(len(set(m.blocks(m.ecb_encrypt(white)))), 1)
        self.assertEqual(len(set(m.blocks(m.cbc_encrypt(white, iv)))), 10)

    def test_ch09_rsa(self):
        m = load(9)
        self.assertEqual(pow(4, 7, 33), 16)
        self.assertEqual([n for n in range(60) if m.is_prime(n)],
                         [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59])
        self.assertFalse(m.is_prime(561))  # عدد کارمایکل
        public, private = m.rsa_keys(512)
        signature = m.sign(b"1001", private)
        self.assertTrue(m.verify(b"1001", signature, public))
        self.assertFalse(m.verify(b"1002", signature, public))

    def test_ch10_hashes(self):
        m = load(10)
        for count in (1, 2, 5, 8, 33):
            documents = [f"doc {i}" for i in range(count)]
            levels = m.merkle_levels(documents)
            for i, document in enumerate(documents):
                proof = m.merkle_proof(levels, i)
                self.assertTrue(m.verify_proof(document, i, proof, levels[-1][0]))
                self.assertFalse(m.verify_proof("fake", i, proof, levels[-1][0]))
        self.assertEqual(m.mine(3), 5770)
        self.assertLess(m.birthday(22), 0.5)
        self.assertGreater(m.birthday(23), 0.5)
        a, b, _ = m.find_collision(5)
        self.assertNotEqual(a, b)
        self.assertEqual(m.sha(a)[:5], m.sha(b)[:5])

    def test_ch11_bb84(self):
        m = load(11)
        self.assertEqual(m.sift([1, 0, 1, 1, 0], "+x+x+", "++xx+"), ([1, 4, 5], "110"))
        self.assertEqual(m.exact_qber(), Fraction(1, 4))
        self.assertAlmostEqual(m.simulate(20000)[1], 0.25, delta=0.02)


if __name__ == "__main__":
    unittest.main()
