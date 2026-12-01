"""Modul services: logika data 

Sudah ada : tambah, hapus, cari ID.
Belum ada : ubah data, pengurutan, pencarian kata kunci, filter, total omzet/laba.
"""
from .validasi import validasi_transaksi


class UsahaService:
    """Mengelola kumpulan Transaksi."""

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
        """Menghapus transaksi berdasarkan ID."""
        t = self.cari_id(id_transaksi)
        if t is None:
            raise ValueError(f"ID {id_transaksi} tidak ditemukan.")
        self.data.remove(t)

    def cari_id(self, id_transaksi):
        """Mencari transaksi berdasarkan ID dengan loop biasa (linear)."""
        target = str(id_transaksi).strip().upper()
        for t in self.data:
            if t.id_transaksi == target:
                return t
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
    
