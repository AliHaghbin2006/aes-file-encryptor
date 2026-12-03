"""Core AES logic (no GUI), so it can be tested and reused.

File format of a ``.enc`` file:
    1 byte   : length of the original extension
    N bytes  : original extension (UTF-8, e.g. ".txt")
    16 bytes : random IV
    rest     : AES-CBC ciphertext (PKCS7 padded)
"""
from pathlib import Path

from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes

BLOCK_SIZE = 16
VALID_KEY_SIZES = (16, 24, 32)  # AES-128 / AES-192 / AES-256
ENC_SUFFIX = ".enc"


class DecryptionError(Exception):
    """Raised when a file cannot be decrypted (wrong key or corrupted file)."""


def key_from_text(text: str) -> bytes:
    """Convert the key typed by the user to bytes and validate its length."""
    key = text.encode("utf-8")
    if len(key) not in VALID_KEY_SIZES:
        raise ValueError(
            "Key must be exactly 16, 24 or 32 bytes "
            f"(got {len(key)}). Use English letters/digits."
        )
    return key


# --- padding (PKCS7) ---
def pad(data: bytes) -> bytes:
    pad_len = BLOCK_SIZE - (len(data) % BLOCK_SIZE)
    return data + bytes([pad_len]) * pad_len


def unpad(data: bytes) -> bytes:
    if not data or len(data) % BLOCK_SIZE != 0:
        raise DecryptionError("Invalid data length.")
    pad_len = data[-1]
    if pad_len < 1 or pad_len > BLOCK_SIZE or data[-pad_len:] != bytes([pad_len]) * pad_len:
        raise DecryptionError("Invalid padding (wrong key or corrupted file).")
    return data[:-pad_len]


# --- AES helpers ---
def aes_encrypt_bytes(key: bytes, data: bytes) -> bytes:
    iv = get_random_bytes(BLOCK_SIZE)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return iv + cipher.encrypt(pad(data))


def aes_decrypt_bytes(key: bytes, encrypted: bytes) -> bytes:
    if len(encrypted) < 2 * BLOCK_SIZE or len(encrypted) % BLOCK_SIZE != 0:
        raise DecryptionError("File is too short or corrupted.")
    iv, ct = encrypted[:BLOCK_SIZE], encrypted[BLOCK_SIZE:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct))


# --- file operations ---
def encrypt_file(key: bytes, input_path, output_path=None) -> Path:
    """Encrypt a file. Default output: '<input>.enc' next to it."""
    input_path = Path(input_path)
    output_path = Path(output_path) if output_path else input_path.with_name(input_path.name + ENC_SUFFIX)

    ext = input_path.suffix.encode("utf-8")
    if len(ext) > 255:
        raise ValueError("File extension is too long.")

    encrypted = aes_encrypt_bytes(key, input_path.read_bytes())
    output_path.write_bytes(bytes([len(ext)]) + ext + encrypted)
    return output_path


def decrypt_file(key: bytes, input_path) -> Path:
    """Decrypt a '.enc' file. Output: '<name>_decrypted<ext>' (never overwrites the original)."""
    input_path = Path(input_path)
    raw = input_path.read_bytes()
    if not raw:
        raise DecryptionError("File is empty.")

    ext_len = raw[0]
    if len(raw) < 1 + ext_len:
        raise DecryptionError("File header is corrupted.")
    try:
        ext = raw[1:1 + ext_len].decode("utf-8")
    except UnicodeDecodeError:
        raise DecryptionError("File header is corrupted (not an encrypted file?).")

    decrypted = aes_decrypt_bytes(key, raw[1 + ext_len:])

    name = input_path.name
    if name.endswith(ENC_SUFFIX):
        name = name[: -len(ENC_SUFFIX)]
    output_path = input_path.with_name(f"{Path(name).stem}_decrypted{ext}")
    output_path.write_bytes(decrypted)
    return output_path
