"""
TokoBuku Kampus - Aplikasi Target Praktikum Pertemuan 12 (File Upload)
Mata Kuliah Keamanan Web - Teknik Informatika

PERINGATAN: VERSI INI SUDAH DIPERBAIKI UNTUK KEGIATAN 5 (REMEDIASI).
- Server hanya mengikat 127.0.0.1 (tidak dapat diakses dari jaringan lain).
- Jangan di-deploy, jangan dibuka ke jaringan, jangan dipakai menguji sistem lain.

Cara pakai:
    python app.py --reset     # kembalikan lab ke kondisi awal
    python app.py             # jalankan di http://127.0.0.1:8080

Tugas mahasiswa: perbaiki fungsi profil(), upload_foto(), dan rute penyaji file
(ditandai "ZONA PERBAIKAN") sehingga seluruh uji retest lulus.
"""
import json
import os
import re
import secrets
import shutil
import sys
from functools import wraps

from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
DATA_DIR = os.path.join(BASE_DIR, "data")
STORAGE_DIR = os.path.join(BASE_DIR, "storage")   # di luar folder yang disajikan langsung
AVATAR_DB = os.path.join(DATA_DIR, "avatar.json")
PENANDA = os.path.join(DATA_DIR, "penanda.txt")
PENANDA_ASLI = "PENANDA-ASLI: berkas ini tidak boleh berubah."

app = Flask(__name__)
app.secret_key = "kunci-lab-lokal-bukan-untuk-produksi"
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # Kontrol 3: Batas maksimal 2 MB (HTTP 413)

# Akun uji khusus lab (bukan akun nyata).
USERS = {
    "mahasiswa": {"hash": generate_password_hash("mhs12345"), "role": "mahasiswa"},
    "admin": {"hash": generate_password_hash("admin12345"), "role": "admin"},
}


# ----------------------------------------------------------------- utilitas lab
def get_avatar(username):
    try:
        with open(AVATAR_DB, encoding="utf-8") as f:
            return json.load(f).get(username)
    except (OSError, ValueError):
        return None


def set_avatar(username, nilai):
    try:
        with open(AVATAR_DB, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    data[username] = nilai
    with open(AVATAR_DB, "w", encoding="utf-8") as f:
        json.dump(data, f)


def pagar_lab(path_tujuan):
    """PAGAR PENGAMAN LAB (bukan kontrol keamanan aplikasi!).
    Mencegah percobaan mahasiswa menulis keluar dari folder uploads/ dan data/,
    supaya kode lab dan file komputer Anda tidak ikut tertimpa."""
    p = os.path.abspath(path_tujuan)
    for akar in (UPLOAD_DIR, DATA_DIR):
        if p == akar or p.startswith(akar + os.sep):
            return
    abort(400, "Pagar lab: penulisan hanya diizinkan di uploads/ dan data/")


def reset_lab():
    for sub in ("avatar",):
        d = os.path.join(UPLOAD_DIR, sub)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)
    shutil.rmtree(STORAGE_DIR, ignore_errors=True)
    os.makedirs(STORAGE_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(PENANDA, "w", encoding="utf-8") as f:
        f.write(PENANDA_ASLI)
    with open(AVATAR_DB, "w", encoding="utf-8") as f:
        f.write("{}")
    print("Lab dikembalikan ke kondisi awal.")


def login_required(fn):
    @wraps(fn)
    def dibungkus(*a, **kw):
        if "user" not in session:
            return redirect(url_for("login"))
        return fn(*a, **kw)
    return dibungkus


# ------------------------------------------------------------------ halaman umum
@app.route("/")
def index():
    return redirect(url_for("profil") if "user" in session else url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "")
        pw = request.form.get("password", "")
        akun = USERS.get(u)
        if akun and check_password_hash(akun["hash"], pw):
            session["user"] = u
            session["role"] = akun["role"]
            return redirect(url_for("profil"))
        flash("Username atau password salah.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/lab/penanda")
@login_required
def lihat_penanda():
    """Menampilkan isi data/penanda.txt sebagai bukti bila file tertimpa."""
    with open(PENANDA, encoding="utf-8") as f:
        return render_template("penanda.html", isi=f.read(), asli=PENANDA_ASLI)


# =====================================================================
#  ZONA PERBAIKAN  (versi AMAN - 10 kontrol berlapis diterapkan)
# =====================================================================
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def deteksi_tipe_gambar(data: bytes):
    """Memeriksa magic bytes (header dan footer) berkas PNG dan JPEG."""
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"):
        return ".jpg"
    return None


@app.route("/profil")
@login_required
def profil():
    avatar = get_avatar(session["user"])
    avatar_url = url_for("sajikan_avatar", nama=avatar) if avatar else None
    return render_template("profil.html", user=session["user"],
                           avatar=avatar, avatar_url=avatar_url)


@app.route("/profil/foto", methods=["POST"])
@login_required
def upload_foto():
    # Kontrol 1: Validasi keberadaan berkas dan nama tidak kosong (HTTP 400)
    f = request.files.get("berkas")
    if f is None or not f.filename or f.filename.strip() == "":
        abort(400, "Berkas tidak ditemukan atau nama kosong.")

    # Kontrol 2: Sanitasi nama file & allowlist ekstensi (HTTP 415)
    nama_aman = secure_filename(f.filename)
    _, ext = os.path.splitext(nama_aman.lower())
    if ext not in ALLOWED_EXTENSIONS:
        abort(415, "Ekstensi berkas tidak diizinkan. Hanya JPG, JPEG, atau PNG.")

    # Kontrol 3: Baca isi berkas dan pastikan tidak kosong / tidak melebihi 2 MB (HTTP 413)
    isi = f.read()
    if not isi:
        abort(400, "Berkas kosong.")
    if len(isi) > 2 * 1024 * 1024:
        abort(413, "Ukuran berkas melebihi batas maksimal 2 MB.")

    # Kontrol 4 & 5: Validasi tipe dari isi biner (signature) dan cocokkan dengan ekstensi
    ext_asli = deteksi_tipe_gambar(isi)
    if ext_asli is None:
        abort(415, "Isi berkas bukan gambar PNG atau JPEG yang valid.")

    ext_normal = ".jpg" if ext == ".jpeg" else ext
    if ext_normal != ext_asli:
        abort(415, "Ekstensi berkas tidak sesuai dengan isi sebenarnya.")

    # Kontrol 6, 7, & 8: Abaikan field folder, pakai nama acak, simpan ke STORAGE_DIR
    nama_acak = f"{secrets.token_hex(16)}{ext_asli}"
    os.makedirs(STORAGE_DIR, exist_ok=True)
    tujuan = os.path.join(STORAGE_DIR, nama_acak)
    with open(tujuan, "wb") as out:
        out.write(isi)

    # Kontrol 10: Simpan nama acak ke database lab
    set_avatar(session["user"], nama_acak)
    flash("Upload berhasil.")
    return redirect(url_for("profil"))


@app.route("/avatar/<nama>")
@login_required
def sajikan_avatar(nama):
    # Kontrol 9: Validasi format nama file dengan regex ketat
    if not re.fullmatch(r"[a-f0-9]{32}\.(png|jpg)", nama):
        abort(404)

    # Kontrol 9: Otorisasi — hanya pemilik avatar atau admin yang boleh mengakses
    user_aktif = session.get("user")
    role_aktif = session.get("role")
    if role_aktif != "admin" and get_avatar(user_aktif) != nama:
        abort(403)

    # Kontrol 9: Sajikan dengan MIME tetap dan header keamanan ketat
    mime = "image/png" if nama.endswith(".png") else "image/jpeg"
    resp = send_from_directory(STORAGE_DIR, nama, mimetype=mime)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
    return resp
# =====================================================================
#  AKHIR ZONA PERBAIKAN
# =====================================================================


if __name__ == "__main__":
    if "--reset" in sys.argv:
        reset_lab()
        sys.exit(0)
    for d in (os.path.join(UPLOAD_DIR, "avatar"), DATA_DIR, STORAGE_DIR):
        os.makedirs(d, exist_ok=True)
    if not os.path.exists(PENANDA):
        reset_lab()
    port = 8080
    if "--port" in sys.argv:                      # opsional: python app.py --port 8081
        try:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        except (IndexError, ValueError):
            sys.exit("Pemakaian: python app.py --port 8081")
    # Host dikunci ke 127.0.0.1: aplikasi hanya dapat diakses dari komputer ini, sehingga
    # setiap mahasiswa memiliki lab terisolasi sendiri. Debug dimatikan (debugger Werkzeug
    # berbahaya bila terbuka). JANGAN mengubah host menjadi 0.0.0.0.
    print(f"TokoBuku Kampus (LAB RENTAN) aktif di http://127.0.0.1:{port}  -  hanya dari komputer ini.")
    app.run(host="127.0.0.1", port=port, debug=False)