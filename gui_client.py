"""Simple GUI client that verifies license against the Railway server.
Put this file inside your desktop app bundle and call verify_license() before starting the main GUI.
"""
import uuid, requests, sys
from tkinter import Tk, simpledialog, messagebox

LICENSE_SERVER = "https://indotex-license.up.railway.app"

def get_device_id():
    return str(uuid.getnode())

def verify_license():
    root = Tk()
    root.withdraw()
    username = simpledialog.askstring("Login", "Masukkan Username:")
    password = simpledialog.askstring("Login", "Masukkan Password:", show="*")
    if not username or not password:
        messagebox.showerror("Error", "Username/Password kosong.")
        root.destroy()
        sys.exit(1)
    payload = {"username": username, "password": password, "device": get_device_id()}
    try:
        resp = requests.post(LICENSE_SERVER + "/login", json=payload, timeout=10)
        data = resp.json()
        if data.get("status") == "ok":
            messagebox.showinfo("Sukses", data.get("message", "Login berhasil"))
            root.destroy()
            return True
        else:
            messagebox.showerror("Lisensi Gagal", data.get("message", "Gagal"))
            root.destroy()
            sys.exit(1)
    except Exception as e:
        messagebox.showerror("Gagal", f"Tidak bisa terhubung ke server lisensi: {e}")
        root.destroy()
        sys.exit(1)

if __name__ == "__main__":
    verify_license()