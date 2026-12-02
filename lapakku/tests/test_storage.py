"""Unit test untuk storage.py (file handling), memakai folder sementara.

Jalankan: python -m unittest -v
 """
import os
import tempfile
import unittest

from lapakku.models import Transaksi
from lapakku.storage import PenyimpananCSV, KOLOM


class TestStorage(unittest.TestCase):
    def setUp(self):
        # folder sementara, otomatis dihapus setelah tiap test
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "tes.csv")
        self.p = PenyimpananCSV(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_file_hilang_dibuat_baru_tanpa_crash(self):
        self.assertEqual(self.p.muat(), [])        # FileNotFoundError ditangani
        self.assertTrue(os.path.exists(self.path))  # file dibuat (mode 'x')

    def test_simpan_lalu_muat_data_sama(self):
        data = [Transaksi("T001", "2026-11-01", "Keripik", "Camilan", 9000, 15000, 20, "Online")]
        self.p.simpan(data)                         # mode 'w'
        self.assertEqual(self.p.muat(), data)       # mode 'r'

    def test_baris_rusak_dilewati_dan_dihitung(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(",".join(KOLOM) + "\n")
            f.write("T1,2026-11-01,A,Camilan,abc,100,2,Online\n")  # modal bukan angka
            f.write("T2,2026-11-01,B,Camilan,50,100,2,Online\n")
        hasil = self.p.muat()
        self.assertEqual(len(hasil), 1)
        self.assertEqual(self.p.jumlah_baris_rusak, 1)

    def test_catat_log_menambah_di_akhir(self):
        self.p.catat_log("TAMBAH T001")             # mode 'a'
        self.p.catat_log("HAPUS T001")
        with open(self.p.path_log, "r", encoding="utf-8") as f:
            baris = f.read().strip().splitlines()
        self.assertEqual(len(baris), 2)
        self.assertTrue(baris[1].endswith("HAPUS T001"))


if __name__ == "__main__":
    unittest.main()
