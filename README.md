# TokoBuku Kampus - Lab Flask Pertemuan 12 (File Upload)

Mata Kuliah Keamanan Web - Teknik Informatika.

> **PERINGATAN:** aplikasi ini **sengaja rentan** dan hanya untuk lab. Aplikasi berjalan **di komputer
> Anda sendiri** dan hanya bisa diakses dari komputer Anda (`127.0.0.1`). Setiap mahasiswa memiliki
> salinan dan datanya sendiri, sehingga tidak saling mengganggu. Jangan mengubah `host` menjadi
> `0.0.0.0`, jangan mengaktifkan `debug=True`, jangan dibuka ke jaringan, dan jangan dipakai
> menguji sistem lain.

## Persiapan (kerjakan sebelum praktikum)

Prasyarat: Python 3.9 atau lebih baru.

```bash
python -m venv .venv
# Linux/macOS:  source .venv/bin/activate
# Windows:      .venv\Scripts\activate
pip install -r requirements.txt
python cek_lab.py              # pemeriksaan lingkungan (harus "Semua siap.")
python buat_berkas_uji.py      # membuat folder uji/ berisi berkas uji
python app.py --reset          # kondisi awal lab
python app.py                  # buka http://127.0.0.1:8080  (Ctrl+C untuk berhenti)
```

Jika port 8080 dipakai program lain: `python app.py --port 8081` lalu buka `http://127.0.0.1:8081`.

Akun uji lab: `mahasiswa` / `mhs12345` dan `admin` / `admin12345`.

## Isi folder

| Berkas / folder | Keterangan |
| --- | --- |
| `app.py` | Aplikasi **rentan**. Anda memperbaiki bagian "ZONA PERBAIKAN". |
| `templates/`, `static/` | Tampilan aplikasi. |
| `uploads/avatar/` | Folder yang disajikan langsung (versi rentan). |
| `storage/` | Penyimpanan terpisah (dipakai setelah perbaikan). |
| `data/penanda.txt` | Berkas milik aplikasi yang tidak boleh berubah (bukti overwrite). |
| `cek_lab.py` | Pemeriksaan lingkungan. |
| `berkas_uji.py`, `buat_berkas_uji.py` | Pembuat berkas uji yang tidak berbahaya. |
| `uji_otomatis.py` | Uji retest otomatis (pelengkap bukti manual). |

## Perintah penting

```bash
python app.py --reset      # reset lab (hapus upload, pulihkan penanda)
python uji_otomatis.py     # uji app.py Anda (target setelah perbaikan: 15/15 lulus)
```

Setiap kali Anda mengubah `app.py`, hentikan server (Ctrl+C) dan jalankan ulang.
Ikuti **Modul Praktikum Pertemuan 12** untuk langkah kerja dan format laporan.
