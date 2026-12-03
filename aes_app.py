"""AES File Encryptor - simple Tkinter GUI.  Run:  python aes_app.py"""
import tkinter as tk
from tkinter import filedialog, messagebox

from aes_core import DecryptionError, decrypt_file, encrypt_file, key_from_text


class AESApp:
    def __init__(self, root):
        self.root = root
        self.file_path = None
        root.title("AES File Encryptor")
        root.configure(bg="#1e1e1e", padx=30, pady=20)

        try:
            root.iconbitmap("app_icon.ico")
        except tk.TclError:
            pass  # icon is optional

        tk.Label(root, text="Enter key (16, 24 or 32 characters):", fg="white",
                 bg="#1e1e1e", font=("Segoe UI", 12)).pack()

        self.key_entry = tk.Entry(root, width=34, show="*", bg="#2b2b2b", fg="white",
                                  insertbackground="white", relief="flat",
                                  font=("Consolas", 12))
        self.key_entry.pack(pady=5)

        self.show_var = tk.BooleanVar(value=False)
        tk.Checkbutton(root, text="Show key", variable=self.show_var,
                       command=self.toggle_key, fg="white", bg="#1e1e1e",
                       selectcolor="#2b2b2b", activebackground="#1e1e1e",
                       activeforeground="white").pack()

        self._button("Select File", "#0078d7", self.select_file).pack(pady=10)
        self.file_label = tk.Label(root, text="No file selected", fg="#aaaaaa",
                                   bg="#1e1e1e", wraplength=350)
        self.file_label.pack()
        self._button("Encrypt", "#2e8b57", self.encrypt).pack(pady=5)
        self._button("Decrypt", "#b22222", self.decrypt).pack(pady=5)

    def _button(self, text, color, command):
        return tk.Button(self.root, text=text, bg=color, fg="white", relief="flat",
                         padx=10, pady=5, font=("Segoe UI", 11), command=command)

    def toggle_key(self):
        self.key_entry.config(show="" if self.show_var.get() else "*")

    def select_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.file_path = path
            self.file_label.config(text=path)

    def _get_inputs(self):
        try:
            key = key_from_text(self.key_entry.get())
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return None
        if not self.file_path:
            messagebox.showerror("Error", "No file selected")
            return None
        return key

    def encrypt(self):
        key = self._get_inputs()
        if key is None:
            return
        try:
            out = encrypt_file(key, self.file_path)
        except OSError as e:
            messagebox.showerror("Error", f"Could not encrypt:\n{e}")
            return
        messagebox.showinfo("Success", f"Encrypted file saved to:\n{out}")

    def decrypt(self):
        key = self._get_inputs()
        if key is None:
            return
        try:
            out = decrypt_file(key, self.file_path)
        except DecryptionError:
            messagebox.showerror("Error", "Decryption failed! Wrong key or invalid file.")
            return
        except OSError as e:
            messagebox.showerror("Error", f"Could not read/write file:\n{e}")
            return
        messagebox.showinfo("Success", f"Decrypted file saved to:\n{out}")


def main():
    root = tk.Tk()
    AESApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
