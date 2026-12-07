"""Membuat folder uji/ berisi berkas uji untuk Praktikum Pertemuan 12.
Jalankan:  python buat_berkas_uji.py"""
import os

import berkas_uji

TUJUAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uji")
os.makedirs(TUJUAN, exist_ok=True)
for nama, isi in berkas_uji.semua().items():
    with open(os.path.join(TUJUAN, nama), "wb") as f:
        f.write(isi)
    print(f"dibuat: uji/{nama} ({len(isi)} byte)")
