"""Modul storage: baca/tulis data tabular ke CSV secara permanen."""
import csv
from datetime import datetime # datetime: mencatat waktu pada baris log

from .models import Transaksi

KOLOM = ["id_transaksi", "tanggal", "produk", "kategori",
         "modal", "harga_jual", "terjual", "saluran"]


class PenyimpananCSV:
    """Mengelola file CSV data dan file log aktivitas."""

    def __init__(self, path_data, path_log=None):
        self.path_data = path_data
        self.path_log = path_log or path_data.replace(".csv", "_log.txt")
        self.jumlah_baris_rusak = 0

    def buat_file_kosong(self):
        """Mode 'x': membuat file baru berisi header (gagal jika sudah ada)."""
        try:
            with open(self.path_data, "x", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=KOLOM).writeheader()
        except FileExistsError:
            pass  # file sudah ada, tidak masalah

    def muat(self):
        """Mode 'r': memuat data dari CSV.

        File hilang -> dibuat baru, mengembalikan list kosong.
        Baris rusak -> dilewati dan dihitung di jumlah_baris_rusak.
        """
        hasil = []
        self.jumlah_baris_rusak = 0
        try:
            with open(self.path_data, "r", newline="", encoding="utf-8") as f:
                for b in csv.DictReader(f):
                    try:
                        hasil.append(Transaksi(
                            b["id_transaksi"], b["tanggal"], b["produk"], b["kategori"],
                            int(b["modal"]), int(b["harga_jual"]),
                            int(b["terjual"]), b["saluran"]))
                    except (ValueError, KeyError, TypeError):
                        self.jumlah_baris_rusak += 1
        except FileNotFoundError:
            self.buat_file_kosong()
        return hasil

    def simpan(self, daftar):
        """Mode 'w': menimpa file CSV dengan data terbaru."""
        with open(self.path_data, "w", newline="", encoding="utf-8") as f:
            penulis = csv.DictWriter(f, fieldnames=KOLOM)
            penulis.writeheader()
            for t in daftar:
                penulis.writerow(t.ke_dict())

    def catat_log(self, pesan):
        """Mode 'a': menambah satu baris log di akhir file."""
        with open(self.path_log, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} | {pesan}\n")
