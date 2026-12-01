""" Unit test (VERSI PROGRES 1): baru 4 test.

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

    """Unit test (VERSI PROGRES 3): 10 test.

TODO: test filter, total, dan storage.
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

    def test_cari_kata_kunci_semua_kolom(self):
        hasil = self.s.cari_kata_kunci("keripik")
        self.assertEqual([t.id_transaksi for t in hasil], ["T001"])

    def test_cari_kata_kunci_kolom_tertentu(self):
        # "camilan" ada di kolom kategori, bukan di produk
        self.assertEqual(len(self.s.cari_kata_kunci("camilan", "kategori")), 1)
        self.assertEqual(len(self.s.cari_kata_kunci("camilan", "produk")), 0)

    def test_cari_kata_kunci_kosong_kembalikan_semua(self):
        self.assertEqual(len(self.s.cari_kata_kunci("  ")), 1)

    def _service_tiga_data(self):
        return UsahaService([
            Transaksi("T003", "2026-11-03", "Kopi", "Minuman", 7000, 13000, 15, "Langsung"),
            Transaksi("T001", "2026-11-01", "Keripik", "Camilan", 9000, 15000, 20, "Online"),
            Transaksi("T002", "2026-11-02", "Brownies", "Camilan", 22000, 35000, 5, "Online"),
        ])

    def test_urut_harga_jual_naik(self):
        hasil = [t.harga_jual for t in self._service_tiga_data().urutkan("harga_jual")]
        self.assertEqual(hasil, [13000, 15000, 35000])

    def test_urut_terjual_turun(self):
        hasil = [t.terjual for t in self._service_tiga_data().urutkan("terjual", menurun=True)]
        self.assertEqual(hasil, [20, 15, 5])

    def test_urut_kolom_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            self._service_tiga_data().urutkan("warna")


if __name__ == "__main__":
    unittest.main()


if __name__ == "__main__":
    unittest.main()
