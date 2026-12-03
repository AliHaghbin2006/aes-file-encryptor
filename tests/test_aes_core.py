import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from aes_core import DecryptionError, decrypt_file, encrypt_file, key_from_text  # noqa: E402


class AesCoreTest(unittest.TestCase):
    def test_roundtrip(self):
        key = key_from_text("1234567890123456")
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "hello.txt"
            src.write_bytes(b"hello world" * 100)
            enc = encrypt_file(key, src)
            self.assertEqual(enc.name, "hello.txt.enc")
            out = decrypt_file(key, enc)
            self.assertEqual(out.name, "hello_decrypted.txt")
            self.assertEqual(out.read_bytes(), src.read_bytes())

    def test_empty_file(self):
        key = key_from_text("1234567890123456")
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "e.bin"
            src.write_bytes(b"")
            self.assertEqual(decrypt_file(key, encrypt_file(key, src)).read_bytes(), b"")

    def test_wrong_key(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.txt"
            src.write_bytes(b"secret data that is long enough")
            enc = encrypt_file(key_from_text("1234567890123456"), src)
            wrong = key_from_text("6543210987654321")
            try:
                out = decrypt_file(wrong, enc)
                self.assertNotEqual(out.read_bytes(), src.read_bytes())
            except DecryptionError:
                pass

    def test_bad_key_length(self):
        with self.assertRaises(ValueError):
            key_from_text("short")


if __name__ == "__main__":
    unittest.main()
