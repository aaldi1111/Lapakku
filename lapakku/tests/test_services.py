"""Unit test services (VERSI PROGRES 7): 22 test. Test storage ada di test_storage.py.

Jalankan: python -m unittest -v
"""
import unittest  

from lapakku.models import Transaksi 
from lapakku.services import UsahaService, merge_sort  
from lapakku.validasi import validasi_transaksi  


class TestDasar(unittest.TestCase):
    """Menguji logika data: validasi, ubah, hapus, cari, urut, total, filter."""
    def setUp(self):
        """Menyiapkan satu data contoh sebelum tiap test."""
        self.s = UsahaService([
            Transaksi("T001", "2026-11-01", "Keripik", "Camilan", 9000, 15000, 20, "Langsung"),
        ])

    def test_validasi_harga_negatif(self):
        """Modal negatif harus ditolak (ValueError)."""
        with self.assertRaises(ValueError):
            validasi_transaksi("T010", "2026-11-05", "X", "Camilan", -1, 1000, 5, "Online")

    def test_validasi_kategori_di_luar_pilihan(self):
        """Kategori di luar pilihan harus ditolak."""
        with self.assertRaises(ValueError):
            validasi_transaksi("T010", "2026-11-05", "X", "Aksesori", 1000, 2000, 5, "Online")

    def test_id_duplikat_ditolak(self):
        """ID yang sudah ada tidak boleh ditambahkan lagi."""
        with self.assertRaises(ValueError):
            self.s.tambah("T001", "2026-11-05", "X", "Camilan", 1, 2, 3, "Online")

    def test_hapus(self):
        """Hapus data lewat ID (huruf kecil pun dikenali)."""
        self.s.hapus("t001")
        self.assertEqual(self.s.data, [])

    def test_cari_kata_kunci_semua_kolom(self):
        """Kata kunci dicari di semua kolom teks."""
        hasil = self.s.cari_kata_kunci("keripik")
        self.assertEqual([t.id_transaksi for t in hasil], ["T001"])

    def test_cari_kata_kunci_kolom_tertentu(self):
        # "camilan" ada di kolom kategori, bukan di produk
        """Pencarian dibatasi ke satu kolom."""
        self.assertEqual(len(self.s.cari_kata_kunci("camilan", "kategori")), 1)
        self.assertEqual(len(self.s.cari_kata_kunci("camilan", "produk")), 0)

    def test_cari_kata_kunci_kosong_kembalikan_semua(self):
        """Kata kunci kosong mengembalikan semua data."""
        self.assertEqual(len(self.s.cari_kata_kunci("  ")), 1)

    def _service_tiga_data(self):
        """Membuat service berisi tiga transaksi (urutan ID sengaja acak)."""
        return UsahaService([
            Transaksi("T003", "2026-11-03", "Kopi", "Minuman", 7000, 13000, 15, "Langsung"),
            Transaksi("T001", "2026-11-01", "Keripik", "Camilan", 9000, 15000, 20, "Online"),
            Transaksi("T002", "2026-11-02", "Brownies", "Camilan", 22000, 35000, 5, "Online"),
        ])

    def test_urut_harga_jual_naik(self):
        """Urut harga jual dari kecil ke besar."""
        hasil = [t.harga_jual for t in self._service_tiga_data().urutkan("harga_jual")]
        self.assertEqual(hasil, [13000, 15000, 35000])

    def test_urut_terjual_turun(self):
        """Urut jumlah terjual dari besar ke kecil."""
        hasil = [t.terjual for t in self._service_tiga_data().urutkan("terjual", menurun=True)]
        self.assertEqual(hasil, [20, 15, 5])

    def test_urut_kolom_tidak_dikenal(self):
        """Nama kolom yang tidak dikenal menimbulkan ValueError."""
        with self.assertRaises(ValueError):
            self._service_tiga_data().urutkan("warna")

    def test_hitung_total_args(self):
        """hitung_total(*args) menjumlahkan sejumlah angka."""
        self.assertEqual(UsahaService.hitung_total(1, 2, 3, 4), 10)

    def test_total_omzet_dan_laba(self):
        """Total omzet dan laba sesuai hitungan manual."""
        s = self._service_tiga_data()
        # omzet: 13000*15 + 15000*20 + 35000*5 = 670000
        self.assertEqual(s.total_omzet(), 670000)
        # laba: 6000*15 + 6000*20 + 13000*5 = 275000
        self.assertEqual(s.total_laba(), 275000)

    def test_filter_kwargs_gabungan(self):
        """Filter dengan beberapa kriteria sekaligus (**kwargs)."""
        hasil = self._service_tiga_data().filter_data(saluran="online", laba_min=100000)
        self.assertEqual([t.id_transaksi for t in hasil], ["T001"])

    def test_filter_tanpa_kriteria_kembalikan_semua(self):
        """Tanpa kriteria, semua data dikembalikan."""
        self.assertEqual(len(self._service_tiga_data().filter_data()), 3)

    def test_ubah_field(self):
        """Mengubah satu field dan hasilnya tersimpan."""
        s = self._service_tiga_data()
        s.ubah("t001", terjual=25)
        self.assertEqual(s.cari_id("T001").terjual, 25)

    def test_ubah_nilai_negatif_ditolak_data_lama_utuh(self):
        """Ubah dengan nilai tidak valid ditolak, data lama utuh."""
        s = self._service_tiga_data()
        with self.assertRaises(ValueError):
            s.ubah("T001", modal=-5)
        self.assertEqual(s.cari_id("T001").modal, 9000)

    def test_ubah_id_tidak_ada(self):
        """Ubah ID yang tidak ada menimbulkan ValueError."""
        with self.assertRaises(ValueError):
            self._service_tiga_data().ubah("T999", terjual=1)

    def test_merge_sort_stabil(self):
        # dua data sama-sama bernilai 1: urutan aslinya ("a" sebelum "b") harus tetap
        """Merge sort stabil: urutan data bernilai sama tidak berubah."""
        data = [("a", 1), ("b", 1), ("c", 0)]
        self.assertEqual(merge_sort(data, key=lambda x: x[1]),
                         [("c", 0), ("a", 1), ("b", 1)])

    def test_merge_sort_kosong_dan_satu_elemen(self):
        """Merge sort aman untuk list kosong dan satu elemen."""
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])

    def test_merge_sort_sama_dengan_sorted_bawaan(self):
        """Hasil merge sort sama dengan sorted() bawaan Python."""
        angka = [9, 3, 7, 3, 1, 8, 2, 2, 10]
        self.assertEqual(merge_sort(angka), sorted(angka))
        self.assertEqual(merge_sort(angka, reverse=True), sorted(angka, reverse=True))

    def test_binary_search_cari_id(self):
        """Binary search menemukan ID di awal, tengah, akhir, dan menolak yang tidak ada."""
        s = self._service_tiga_data()  # urutan awal T003, T001, T002 (belum terurut)
        self.assertEqual(s.cari_id("T001").produk, "Keripik")
        self.assertEqual(s.cari_id("t003").produk, "Kopi")   # ID terbesar
        self.assertEqual(s.cari_id("T002").produk, "Brownies")
        self.assertIsNone(s.cari_id("T999"))

    def test_urut_laba_menurun(self):
        """Urut berdasarkan laba (kolom hasil hitung) dari besar ke kecil."""
        hasil = [t.id_transaksi for t in self._service_tiga_data().urutkan("laba", menurun=True)]
        self.assertEqual(hasil, ["T001", "T003", "T002"])  # 120000, 90000, 65000


if __name__ == "__main__":
    unittest.main()
