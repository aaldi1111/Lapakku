"""Modul services: logika data 

Sudah ada : tambah, hapus, cari ID.
Belum ada : ubah data, pengurutan, pencarian kata kunci, filter, total omzet/laba.
"""
from .validasi import validasi_transaksi

def merge_sort(items, key=lambda x: x, reverse=False):
    """Merge sort (O(n log n)), stabil, tanpa mengubah list asli.

    Args:
        items: list yang diurutkan.
        key: fungsi (lambda) pengambil nilai pembanding.
        reverse: True untuk urutan menurun.

    Returns:
        list baru yang sudah terurut.
    """
    if len(items) <= 1:
        return list(items)
    tengah = len(items) // 2
    kiri = merge_sort(items[:tengah], key, reverse)    # urutkan separuh kiri
    kanan = merge_sort(items[tengah:], key, reverse)   # urutkan separuh kanan
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):            # gabungkan dua bagian
        a, b = key(kiri[i]), key(kanan[j])
        ambil_kiri = a >= b if reverse else a <= b     # <= / >= menjaga urutan stabil
        if ambil_kiri:
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


class UsahaService:
    """Mengelola kumpulan Transaksi."""

     # kolom -> fungsi pengambil nilai untuk sorting (lambda)
    KOLOM_URUT = {
            "id_transaksi": lambda t: t.id_transaksi,
            "tanggal": lambda t: t.tanggal,  # YYYY-MM-DD aman diurutkan sebagai teks
            "produk": lambda t: t.produk.lower(),
            "kategori": lambda t: t.kategori.lower(),
            "modal": lambda t: t.modal,
            "harga_jual": lambda t: t.harga_jual,
            "terjual": lambda t: t.terjual,
            "saluran": lambda t: t.saluran.lower(),
        }

    def __init__(self, data=None):
        self.data = list(data or [])

    def tambah(self, id_transaksi, tanggal, produk, kategori,
               modal, harga_jual, terjual, saluran):
        """Menambah transaksi baru; ID harus unik."""
        t = validasi_transaksi(id_transaksi, tanggal, produk, kategori,
                               modal, harga_jual, terjual, saluran)
        if self.cari_id(t.id_transaksi) is not None:
            raise ValueError(f"ID {t.id_transaksi} sudah dipakai.")
        self.data.append(t)
        return t

    def hapus(self, id_transaksi):
        """Menghapus transaksi berdasarkan ID. """
        t = self.cari_id(id_transaksi)
        if t is None:
            raise ValueError(f"ID {id_transaksi} tidak ditemukan.")
        self.data.remove(t)

    def cari_id(self, id_transaksi):
           """Mencari transaksi berdasarkan ID dengan binary search (O(log n)).
   
           Data diurutkan dulu berdasarkan ID, lalu dicari dengan membagi dua.
           """
           target = str(id_transaksi).strip().upper()
           terurut = merge_sort(self.data, key=lambda t: t.id_transaksi)
           kiri, kanan = 0, len(terurut) - 1
           while kiri <= kanan:
               tengah = (kiri + kanan) // 2
               if terurut[tengah].id_transaksi == target:
                   return terurut[tengah]
               if terurut[tengah].id_transaksi < target:
                   kiri = tengah + 1
               else:
                   kanan = tengah - 1
           return None
   
    
    def cari_kata_kunci(self, kata, kolom=None):
            """Mencari kata kunci (substring, tidak peka huruf besar/kecil).
    
            Args:
                kata: kata kunci yang dicari. Kosong -> semua data dikembalikan.
                kolom: nama kolom tertentu (mis. "produk"). None -> cari di
                       id_transaksi, produk, kategori, dan saluran.
    
            Returns:
                list Transaksi yang cocok.
            """
            kata = kata.strip().lower()
            if not kata:
                return list(self.data)
            kolom_cari = [kolom] if kolom else ["id_transaksi", "produk", "kategori", "saluran"]
            hasil = []
            for t in self.data:  # linear search: cek satu per satu
                for k in kolom_cari:
                    if kata in str(getattr(t, k)).lower():
                        hasil.append(t)
                        break  # sudah cocok, tidak perlu cek kolom lain
            return hasil
    
    def urutkan(self, kolom, menurun=False):
            """Mengurutkan data dengan bubble sort (sederhana, tapi lambat O(n^2)).
    
            Args:
                kolom: nama kolom yang diurutkan (harus ada di KOLOM_URUT).
                menurun: True untuk urutan besar ke kecil / Z ke A.
    
            Returns:
                list baru yang sudah terurut (data asli tidak berubah).
    
            Raises:
                ValueError: jika nama kolom tidak dikenal.
            """
            if kolom not in self.KOLOM_URUT:
                raise ValueError(f"Kolom '{kolom}' tidak dikenal.")
            key = self.KOLOM_URUT[kolom]
            hasil = list(self.data)
            n = len(hasil)
            for i in range(n):
                for j in range(n - i - 1):
                    a, b = key(hasil[j]), key(hasil[j + 1])
                    tukar = a < b if menurun else a > b
                    if tukar:
                        hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
            return hasil
    
    def urutkan(self, kolom, menurun=False):
            """Mengurutkan data dengan merge sort.
    
            Returns:
                list baru yang sudah terurut (data asli tidak berubah).
    
            Raises:
                ValueError: jika nama kolom tidak dikenal.
            """
            if kolom not in self.KOLOM_URUT:
                raise ValueError(f"Kolom '{kolom}' tidak dikenal.")
            return merge_sort(self.data, key=self.KOLOM_URUT[kolom], reverse=menurun)
    
    # ---------- Agregasi (*args) ----------
    @staticmethod
    def hitung_total(*args):
            """Menjumlahkan sejumlah angka. Contoh: hitung_total(1, 2, 3) -> 6."""
            return sum(args)
    
    def _jumlahkan(self, ambil_nilai, data=None):
            """Helper: menjumlahkan ambil_nilai(t) untuk semua t di data (default: semua)."""
            data = self.data if data is None else data
            return self.hitung_total(*(ambil_nilai(t) for t in data))
    
    def total_omzet(self, data=None):
            """Total omzet dari data (default: semua data)."""
            return self._jumlahkan(lambda t: t.omzet(), data)
    
    def total_laba(self, data=None):
            """Total laba dari data (default: semua data)."""
            return self._jumlahkan(lambda t: t.laba(), data)
    
    def total_terjual(self, data=None):
            """Total unit terjual dari data (default: semua data)."""
            return self._jumlahkan(lambda t: t.terjual, data)
    
    
        # ---------- Filter (**kwargs) ----------
    def filter_data(self, **kriteria):
            """Menyaring data. Semua kriteria opsional (boleh sebagian saja):
            kategori, saluran, laba_min.
    
            Contoh: filter_data(kategori="Camilan", laba_min=100000)
            """
            hasil = self.data
            for atribut in ("kategori", "saluran"):  # satu loop untuk kriteria teks
                if kriteria.get(atribut):
                    hasil = [t for t in hasil
                             if getattr(t, atribut).lower() == kriteria[atribut].lower()]
            if kriteria.get("laba_min") is not None:
                hasil = list(filter(lambda t: t.laba() >= kriteria["laba_min"], hasil))
            return list(hasil)
    
    def ubah(self, id_transaksi, **perubahan):
            """Mengubah field transaksi yang sudah ada (ID tidak bisa diubah).
    
            Contoh: ubah("T001", terjual=25, harga_jual=16000)
    
            Raises:
                ValueError: jika ID tidak ditemukan atau nilai baru tidak valid.
                            Data lama tetap utuh kalau validasi gagal.
            """
            lama = self.cari_id(id_transaksi)
            if lama is None:
                raise ValueError(f"ID {id_transaksi} tidak ditemukan.")
            nilai = lama.ke_dict()
            nilai.update(perubahan)
            nilai["id_transaksi"] = lama.id_transaksi  # ID dikunci
            baru = validasi_transaksi(**nilai)          # validasi dulu sebelum mengganti
            self.data[self.data.index(lama)] = baru
            return baru
    
    
