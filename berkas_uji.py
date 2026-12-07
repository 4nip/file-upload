"""Generator berkas uji (semua tidak berbahaya). Dipakai oleh buat_berkas_uji.py
dan uji_otomatis.py. Tidak ada payload selain alert('XSS-lab') dan teks penanda."""
import base64
import struct
import zlib

JPEG_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAA0JCgsKCA0LCgsODg0PEyAVExISEyccHhcgLikxMC4pLSwz"
    "Oko+MzZGNywtQFdBRkxOUlNSMj5aYVpQYEpRUk//2wBDAQ4ODhMREyYVFSZPNS01T09PT09PT09PT09P"
    "T09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0//wAARCAAQABADASIAAhEBAxEB"
    "/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQR"
    "BRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpT"
    "VFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLD"
    "xMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAEC"
    "AwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMz"
    "UvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6"
    "goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn"
    "6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDBooor2jyj/9k="
)


def png_sah():
    """PNG 16x16 valid (warna polos)."""
    def chunk(tipe, data):
        c = struct.pack(">I", len(data)) + tipe + data
        return c + struct.pack(">I", zlib.crc32(tipe + data) & 0xFFFFFFFF)
    baris = b"\x00" + bytes([30, 90, 160]) * 16
    mentah = baris * 16
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(mentah))
            + chunk(b"IEND", b""))


def jpg_sah():
    return base64.b64decode(JPEG_B64)


def png_besar(ukuran=3 * 1024 * 1024):
    """PNG valid yang ditambah data sisipan di antara IDAT dan IEND sampai 3 MB."""
    dasar = png_sah()
    isi = dasar[:-12]
    iend = dasar[-12:]
    sisa = max(0, ukuran - len(dasar))
    return isi + b"\x00" * sisa + iend


BUKTI_HTML = b"<!doctype html><meta charset=utf-8><title>bukti</title><script>alert('XSS-lab')</script>\n"
BUKTI_SVG = (b'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">'
             b"<script>alert('XSS-lab')</script></svg>\n")
CATATAN = b"uji lab pertemuan 12\n"
TIMPA = b"DITIMPA-OLEH-UPLOAD\n"
PALSU_PNG = b"ini bukan gambar, hanya teks biasa\n"


def semua():
    """Peta nama berkas -> isi."""
    return {
        "bukti.html": BUKTI_HTML,
        "bukti.svg": BUKTI_SVG,
        "gambar.png.html": BUKTI_HTML,
        "catatan.txt": CATATAN,
        "penanda.txt": TIMPA,
        "palsu.png": PALSU_PNG,
        "foto-sah.png": png_sah(),
        "foto-sah.jpg": jpg_sah(),
        "besar.png": png_besar(),
    }
