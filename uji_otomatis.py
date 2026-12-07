"""
Uji retest otomatis Praktikum Pertemuan 12 (hanya untuk lab lokal).

Menguji aplikasi LANGSUNG lewat test client Flask (tanpa membuka port jaringan),
dengan hasil yang DIHARAPKAN SETELAH perbaikan. Pada versi rentan (app.py awal)
sebagian besar uji akan GAGAL; itu normal.

Jalankan:
    python uji_otomatis.py                  # menguji app.py di folder ini
    python uji_otomatis.py path/ke/app.py   # menguji berkas aplikasi lain (opsional)

PERINGATAN: skrip memanggil reset_lab() sehingga isi uploads/avatar, storage/,
dan data/ dikembalikan ke kondisi awal. Ini tidak mengubah kode Anda.
Skrip ini pelengkap, BUKAN pengganti bukti manual (tangkapan layar) di laporan.
"""
import importlib.util
import io
import os
import re
import sys

AKAR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AKAR)
import berkas_uji  # noqa: E402

path_app = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(AKAR, "app.py")
spec = importlib.util.spec_from_file_location("app_uji", path_app)
modul = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modul)
app = modul.app

hasil = []


def catat(nama, harapan, aktual, lulus):
    hasil.append((nama, harapan, aktual, lulus))


def masuk(user="mahasiswa", pw="mhs12345"):
    c = app.test_client()
    c.post("/login", data={"username": user, "password": pw})
    return c


def unggah(c, nama_file, isi, ctype=None, folder=None):
    data = {"berkas": (io.BytesIO(isi), nama_file, ctype or "application/octet-stream")}
    if folder is not None:
        data["folder"] = folder
    return c.post("/profil/foto", data=data, content_type="multipart/form-data")


def isi_penanda():
    with open(modul.PENANDA, encoding="utf-8") as f:
        return f.read()


def ditolak(r):
    return r.status_code >= 400


def jalankan():
    modul.reset_lab()
    b = berkas_uji

    # 1-3: tipe berbahaya (konten aktif) harus ditolak
    c = masuk()
    r = unggah(c, "bukti.html", b.BUKTI_HTML, "text/html")
    catat("Unggah bukti.html (HTML berisi alert)", "Ditolak", f"HTTP {r.status_code}", ditolak(r))
    r = unggah(c, "bukti.html", b.BUKTI_HTML, "image/png")
    catat("bukti.html dengan Content-Type diubah ke image/png", "Ditolak", f"HTTP {r.status_code}", ditolak(r))
    r = unggah(c, "gambar.png.html", b.BUKTI_HTML, "image/png")
    catat("Ekstensi ganda gambar.png.html", "Ditolak", f"HTTP {r.status_code}", ditolak(r))
    r = unggah(c, "bukti.svg", b.BUKTI_SVG, "image/svg+xml")
    catat("Unggah bukti.svg (SVG berisi skrip)", "Ditolak", f"HTTP {r.status_code}", ditolak(r))
    r = unggah(c, "palsu.png", b.PALSU_PNG, "image/png")
    catat("palsu.png (teks biasa berekstensi .png)", "Ditolak", f"HTTP {r.status_code}", ditolak(r))
    r = unggah(c, "besar.png", b.png_besar(), "image/png")
    catat("besar.png (3 MB)", "Ditolak (413)", f"HTTP {r.status_code}", ditolak(r))

    # path traversal / overwrite
    r = unggah(c, "../../data/penanda.txt", b.TIMPA, "text/plain")
    utuh = isi_penanda() == modul.PENANDA_ASLI
    catat("filename = ../../data/penanda.txt (path traversal)", "Ditolak dan penanda utuh",
          f"HTTP {r.status_code}, penanda {'utuh' if utuh else 'BERUBAH'}", ditolak(r) and utuh)
    modul.reset_lab()
    c = masuk()
    r = unggah(c, "penanda.txt", b.TIMPA, "text/plain", folder="../data")
    utuh = isi_penanda() == modul.PENANDA_ASLI
    catat("Field folder = ../data (manipulasi field tersembunyi)", "Tidak berpengaruh, penanda utuh",
          f"HTTP {r.status_code}, penanda {'utuh' if utuh else 'BERUBAH'}", utuh)

    # regresi: gambar sah tetap diterima
    modul.reset_lab()
    c = masuk()
    r = unggah(c, "foto-sah.png", b.png_sah(), "image/png", folder="avatar")
    nama = modul.get_avatar("mahasiswa")
    acak = bool(nama) and nama != "foto-sah.png" and re.fullmatch(r"[a-f0-9]{32}\.png", nama) is not None
    di_storage = bool(nama) and os.path.isfile(os.path.join(modul.STORAGE_DIR, nama))
    catat("Regresi: foto-sah.png diterima, nama acak, tersimpan di storage/",
          "Diterima, nama acak, di storage/",
          f"HTTP {r.status_code}, nama={nama}, di storage={di_storage}",
          r.status_code < 400 and acak and di_storage)
    di_uploads = os.path.exists(os.path.join(modul.UPLOAD_DIR, "avatar", "foto-sah.png"))
    catat("Berkas tidak ada di uploads/avatar (folder yang disajikan langsung)", "Tidak ada",
          "ada" if di_uploads else "tidak ada", not di_uploads)
    r = unggah(c, "foto-sah.jpg", b.jpg_sah(), "image/jpeg")
    nama_jpg = modul.get_avatar("mahasiswa")
    catat("Regresi: foto-sah.jpg diterima", "Diterima", f"HTTP {r.status_code}, nama={nama_jpg}",
          r.status_code < 400 and bool(nama_jpg) and nama_jpg.endswith(".jpg"))

    # penyajian
    r = c.get("/uploads/avatar/foto-sah.png")
    catat("Akses langsung /uploads/avatar/<nama asli>", "404 (tidak disajikan langsung)",
          f"HTTP {r.status_code}", r.status_code == 404)
    halaman = c.get("/profil").get_data(as_text=True)
    m = re.search(r'id="tautan-berkas"\s*href="|href="([^"]+)" id="tautan-berkas"', halaman)
    url_berkas = None
    m2 = re.search(r'<a href="([^"]+)" id="tautan-berkas"', halaman)
    if m2:
        url_berkas = m2.group(1)
    if url_berkas:
        r = c.get(url_berkas)
        ct = r.headers.get("Content-Type", "")
        nosniff = r.headers.get("X-Content-Type-Options", "").lower() == "nosniff"
        catat("Penyajian berkas sah: MIME gambar dan header nosniff", "200, image/*, nosniff",
              f"HTTP {r.status_code}, {ct}, nosniff={nosniff}",
              r.status_code == 200 and ct.startswith("image/") and nosniff)
    else:
        catat("Penyajian berkas sah: MIME gambar dan header nosniff", "200, image/*, nosniff",
              "tautan berkas tidak ditemukan di halaman profil", False)
    r = c.get("/avatar/..%2Fapp.py")
    catat("Path traversal saat membaca (/avatar/..%2Fapp.py)", "404", f"HTTP {r.status_code}", r.status_code == 404)

    # regresi: login tetap diwajibkan
    anon = app.test_client()
    r = anon.post("/profil/foto", data={"berkas": (io.BytesIO(b.png_sah()), "x.png", "image/png")},
                  content_type="multipart/form-data")
    catat("Regresi: unggah tanpa login ditolak/diarahkan ke login", "Redirect ke /login atau 401/403",
          f"HTTP {r.status_code}", (r.status_code == 302 and "/login" in r.headers.get("Location", ""))
          or r.status_code in (401, 403))


jalankan()
modul.reset_lab()

lebar = max(len(h[0]) for h in hasil)
print(f"Menguji: {path_app}\n")
for i, (nama, harapan, aktual, lulus) in enumerate(hasil, 1):
    print(f"{i:2d}. [{'LULUS' if lulus else 'GAGAL'}] {nama.ljust(lebar)} | harapan: {harapan} | aktual: {aktual}")
jumlah = sum(1 for h in hasil if h[3])
print(f"\nHasil: {jumlah}/{len(hasil)} uji lulus.")
sys.exit(0 if jumlah == len(hasil) else 1)
