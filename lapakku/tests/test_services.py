"""Unit test (VERSI PROGRES 1): baru 4 test.

TODO: test pencarian, pengurutan, filter, total, dan storage.
Jalankan: python -m unittest -v
"""
import unittest

from lapakku.models import Transaksi
from lapakku.services import UsahaService
from lapakku.validasi import validasi_transaksi


class TestDasar(unittest.TestCase):
    def setUp(self):
        self.s = UsahaService([
            Transaksi("T001", "2026-11-01", "Keripik", "Camilan", 9000, 15000, 20, "Langsung"),
        ])

    def test_validasi_harga_negatif(self):
        with self.assertRaises(ValueError):
            validasi_transaksi("T010", "2026-11-05", "X", "Camilan", -1, 1000, 5, "Online")

    def test_validasi_kategori_di_luar_pilihan(self):
        with self.assertRaises(ValueError):
            validasi_transaksi("T010", "2026-11-05", "X", "Aksesori", 1000, 2000, 5, "Online")

    def test_id_duplikat_ditolak(self):
        with self.assertRaises(ValueError):
            self.s.tambah("T001", "2026-11-05", "X", "Camilan", 1, 2, 3, "Online")

    def test_hapus(self):
        self.s.hapus("t001")
        self.assertEqual(self.s.data, [])


if __name__ == "__main__":
    unittest.main()
