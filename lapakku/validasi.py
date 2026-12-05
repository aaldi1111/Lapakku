"""Modul validasi: pengecekan input sebelum data disimpan."""
from datetime import datetime

from .models import Transaksi  # Transaksi: objek hasil validasi

# Pilihan yang diizinkan (dipakai juga oleh menu di main.py)
DAFTAR_KATEGORI = ["Makanan", "Minuman", "Camilan"]
DAFTAR_SALURAN = ["Langsung", "Online"]


def _cocokkan(nilai, daftar, label):
    """Mengembalikan penulisan resmi dari daftar (tidak peka huruf besar/kecil).

    Raises:
        ValueError: jika nilai tidak ada di daftar.
    """
    for pilihan in daftar:
        if str(nilai).strip().lower() == pilihan.lower():
            return pilihan
    raise ValueError(f"{label} harus salah satu dari: {', '.join(daftar)}.")


def validasi_transaksi(id_transaksi, tanggal, produk, kategori,
                       modal, harga_jual, terjual, saluran):
    """Memvalidasi input lalu mengembalikan objek Transaksi.

    Raises:
        ValueError: field kosong, tanggal salah format, kategori/saluran
                    di luar pilihan, angka bukan bulat, atau nilai negatif.
    """
    # raise: field teks wajib diisi
    for label, nilai in (("ID", id_transaksi), ("Tanggal", tanggal), ("Produk", produk)):
        if not str(nilai).strip():
            raise ValueError(f"{label} wajib diisi.")

    # raise: format tanggal harus YYYY-MM-DD
    try:
        datetime.strptime(str(tanggal).strip(), "%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD, contoh 2026-11-02.")

    # raise: kategori dan saluran harus sesuai pilihan
    kategori = _cocokkan(kategori, DAFTAR_KATEGORI, "Kategori")
    saluran = _cocokkan(saluran, DAFTAR_SALURAN, "Saluran")

    # raise: angka harus bilangan bulat
    try:
        modal, harga_jual, terjual = int(modal), int(harga_jual), int(terjual)
    except (TypeError, ValueError):
        raise ValueError("Modal, harga jual, dan terjual harus berupa angka bulat.")

    # raise: batas nilai
    if modal < 0 or harga_jual < 0:
        raise ValueError("Modal dan harga jual tidak boleh negatif.")
    if terjual < 0:
        raise ValueError("Jumlah terjual tidak boleh negatif.")

    t = Transaksi(str(id_transaksi).strip().upper(), str(tanggal).strip(),
                  str(produk).strip(), kategori, modal, harga_jual, terjual, saluran)
    # assert: pengaman internal, hasil akhir harus konsisten
    assert t.modal >= 0 and t.harga_jual >= 0 and t.terjual >= 0, "Data tidak valid"
    return t
