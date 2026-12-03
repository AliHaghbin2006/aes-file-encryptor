# AES File Encryptor

A small desktop app (Python + Tkinter) that encrypts and decrypts any file with **AES-CBC**.
Made as a practical companion to the presentation *"Application of Matrices in Cryptography"*
(see [`docs/`](docs/)), where AES processes data as a 4×4 state matrix.

## Features
- Encrypts any file type (text, images, PDFs, ...); the original extension is stored inside the `.enc` file
- Key sizes: AES-128 / AES-192 / AES-256 (16 / 24 / 32 character key)
- Random IV for every encryption, PKCS7 padding
- Never overwrites your original file when decrypting

## Install & run
```bash
git clone https://github.com/<your-username>/aes-file-encryptor.git
cd aes-file-encryptor
pip install -r requirements.txt
python aes_app.py
```
Requires Python 3.8+ (Tkinter is included with the official Windows/macOS installers;
on Linux: `sudo apt install python3-tk`).

## Usage
1. Type a key (16, 24 or 32 characters).
2. Click **Select File** and choose a file.
3. **Encrypt** -> creates `file.txt.enc` next to the original.
   **Decrypt** -> select the `.enc` file; creates `file_decrypted.txt`.

Try it with the files in [`examples/`](examples/) (the key there is for demo only).

## Project structure
```
aes_core.py        encryption/decryption logic (no GUI)
aes_app.py         Tkinter GUI
tests/             unit tests   ->  python -m unittest discover -s tests
docs/              presentation (PDF + PPTX)
examples/          sample text and demo key
```

## Security note
This is an educational project. CBC mode gives confidentiality but **no integrity check**
(a modified file may still decrypt to garbage). For real-world use prefer an authenticated mode such as AES-GCM,
and never commit real keys to a repository.
