"""
Pemeriksaan lingkungan lab Pertemuan 12 (jalankan SEBELUM praktikum).

    python cek_lab.py            # memeriksa port 8080
    python cek_lab.py 8081       # memeriksa port lain

Memeriksa: versi Python, Flask terpasang, folder lab dapat ditulis, port bebas,
dan bahwa server lab hanya terikat ke 127.0.0.1 (terisolasi di komputer ini).
Skrip tidak mengirim data ke mana pun.
"""
import os
import socket
import sys

AKAR = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
masalah = 0


def hasil(ok, pesan, saran=""):
    global masalah
    print(("[OK]    " if ok else "[MASALAH] ") + pesan)
    if not ok:
        masalah += 1
        if saran:
            print("          -> " + saran)


hasil(sys.version_info >= (3, 9), f"Python {sys.version.split()[0]} (butuh 3.9+)",
      "Pasang Python 3.9 atau lebih baru.")

try:
    import flask  # noqa: F401
    from importlib.metadata import version
    hasil(True, f"Flask terpasang (versi {version('flask')})")
except ImportError:
    hasil(False, "Flask belum terpasang", "Aktifkan .venv lalu: pip install -r requirements.txt")

for sub in ("uploads/avatar", "data", "storage"):
    d = os.path.join(AKAR, *sub.split("/"))
    os.makedirs(d, exist_ok=True)
    hasil(os.access(d, os.W_OK), f"Folder {sub}/ dapat ditulis", "Periksa izin folder lab.")

s = socket.socket()
try:
    s.bind(("127.0.0.1", port))
    hasil(True, f"Port {port} bebas di 127.0.0.1")
except OSError:
    hasil(False, f"Port {port} sudah dipakai",
          f"Hentikan program lain, atau pakai port lain: python cek_lab.py 8081 lalu python app.py --port 8081")
finally:
    s.close()

import re
kode = open(os.path.join(AKAR, "app.py"), encoding="utf-8").read()
host = re.findall(r"app\.run\([^)]*host\s*=\s*[\"']([^\"']+)[\"']", kode)
hasil(host == ["127.0.0.1"],
      "app.py hanya mengikat server ke 127.0.0.1 (terisolasi di komputer ini)",
      "Kembalikan app.run(host=\"127.0.0.1\", ...). Jangan memakai 0.0.0.0 atau alamat lain.")

print()
print("Semua siap." if masalah == 0 else f"{masalah} masalah perlu diperbaiki sebelum praktikum.")
sys.exit(0 if masalah == 0 else 1)
