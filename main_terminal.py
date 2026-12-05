"""Versi terminal LapakKu (menu teks). Jalankan: python main_terminal.py

Versi grafis (Tkinter) ada di main.py.
"""

import os

from lapakku.services import UsahaService
from lapakku.storage import PenyimpananCSV
from lapakku.validasi import DAFTAR_KATEGORI, DAFTAR_SALURAN


def rupiah(angka):
    """Format angka menjadi 'Rp 12.500'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


def tampilkan(daftar):
    """Mencetak tabel transaksi ke terminal."""
    if not daftar:
        print("\nBelum ada data.")
        return
    print(f"\n{'ID':<6}{'Tanggal':<12}{'Produk':<24}{'Kategori':<10}"
          f"{'Modal':>10}{'Harga':>10}{'Terjual':>9}{'Saluran':>14}")
    print("-" * 95)
    for t in daftar:
        print(f"{t.id_transaksi:<6}{t.tanggal:<12}{t.produk:<24}{t.kategori:<10}"
              f"{rupiah(t.modal):>10}{rupiah(t.harga_jual):>10}{t.terjual:>9}{t.saluran:>14}")
    print("-" * 95)


def pilih_opsi(label, daftar):
    """Menampilkan pilihan bernomor dan mengembalikan pilihan yang dipilih."""
    while True:
        print(f"{label}:")
        for i, item in enumerate(daftar, start=1):
            print(f"  {i}. {item}")
        jawab = input("Pilih nomor: ").strip()
        if jawab.isdigit() and 1 <= int(jawab) <= len(daftar):
            return daftar[int(jawab) - 1]
        print("Nomor tidak valid, coba lagi.")


def menu_tambah(service, penyimpanan):
    """Meminta input satu transaksi, validasi, lalu simpan ke CSV."""
    print("\nTambah transaksi baru (tanggal format YYYY-MM-DD)")
    id_ = input("ID          : ")
    tanggal = input("Tanggal     : ")
    produk = input("Produk      : ")
    kategori = pilih_opsi("Kategori", DAFTAR_KATEGORI)
    modal = input("Modal/unit  : ")
    harga = input("Harga jual  : ")
    terjual = input("Terjual     : ")
    saluran = pilih_opsi("Saluran", DAFTAR_SALURAN)
    try:
        t = service.tambah(id_, tanggal, produk, kategori, modal, harga, terjual, saluran)
    except ValueError as err:
        print("Gagal:", err)
        return
    penyimpanan.simpan(service.data)
    penyimpanan.catat_log(f"TAMBAH {t.id_transaksi}")
    print("Berhasil ditambahkan.")


def menu_hapus(service, penyimpanan):
    """Menghapus transaksi berdasarkan ID."""
    id_ = input("ID yang dihapus: ")
    try:
        service.hapus(id_)
    except ValueError as err:
        print("Gagal:", err)
        return
    penyimpanan.simpan(service.data)
    penyimpanan.catat_log(f"HAPUS {id_.strip().upper()}")
    print("Berhasil dihapus.")


def menu_cari(service):
    """Meminta kata kunci dan kolom, lalu menampilkan hasil pencarian."""
    kata = input("\nKata kunci: ")
    kolom_menu = ["Semua kolom", "produk", "kategori", "saluran"]
    pilihan = pilih_opsi("Cari di kolom", kolom_menu)
    kolom = None if pilihan == "Semua kolom" else pilihan
    hasil = service.cari_kata_kunci(kata, kolom)
    print(f"\nDitemukan {len(hasil)} data.")
    if hasil:
        tampilkan(hasil)


def menu_urut(service):
    """Memilih kolom dan arah, lalu menampilkan data terurut (tidak mengubah file)."""
    kolom = pilih_opsi("Urutkan berdasarkan",
                       ["tanggal", "produk", "modal", "harga_jual", "terjual"])
    arah = pilih_opsi("Arah", ["Naik (kecil ke besar / A-Z)", "Turun (besar ke kecil / Z-A)"])
    hasil = service.urutkan(kolom, menurun=arah.startswith("Turun"))
    tampilkan(hasil)


def cetak_total(service, data=None):
    """Mencetak total terjual, omzet, dan laba dari data (default: semua)."""
    print(f"Total terjual: {service.total_terjual(data)} unit")
    print(f"Total omzet  : {rupiah(service.total_omzet(data))}")
    print(f"Total laba   : {rupiah(service.total_laba(data))}")


def menu_filter(service):
    """Menyaring data berdasarkan kategori, saluran, dan laba minimum."""
    kategori = pilih_opsi("Kategori", ["Semua"] + DAFTAR_KATEGORI)
    saluran = pilih_opsi("Saluran", ["Semua"] + DAFTAR_SALURAN)
    laba_min = input("Laba minimum per transaksi (Enter = lewati): ").strip()

    kriteria = {}
    if kategori != "Semua":
        kriteria["kategori"] = kategori
    if saluran != "Semua":
        kriteria["saluran"] = saluran
    if laba_min:
        try:
            kriteria["laba_min"] = int(laba_min)
        except ValueError:
            print("Gagal: laba minimum harus berupa angka bulat.")
            return

    hasil = service.filter_data(**kriteria)  # **kwargs: hanya kriteria yang diisi
    print(f"\nDitemukan {len(hasil)} data.")
    if hasil:
        tampilkan(hasil)
        cetak_total(service, hasil)


def menu_ubah(service, penyimpanan):
    """Mengubah satu field dari transaksi yang sudah ada."""
    id_ = input("ID yang diubah: ")
    t = service.cari_id(id_)
    if t is None:
        print(f"Gagal: ID {id_.strip().upper()} tidak ditemukan.")
        return
    tampilkan([t])
    field = pilih_opsi("Field yang diubah", ["tanggal", "produk", "kategori", "modal",
                                             "harga_jual", "terjual", "saluran"])
    if field == "kategori":
        nilai = pilih_opsi("Kategori baru", DAFTAR_KATEGORI)
    elif field == "saluran":
        nilai = pilih_opsi("Saluran baru", DAFTAR_SALURAN)
    else:
        nilai = input(f"{field} baru: ")
    try:
        service.ubah(id_, **{field: nilai})
    except ValueError as err:
        print("Gagal:", err)
        return
    penyimpanan.simpan(service.data)
    penyimpanan.catat_log(f"UBAH {t.id_transaksi} ({field})")
    print("Berhasil diubah.")


def main():
    """Menjalankan menu teks sampai pengguna memilih keluar."""
    folder = os.path.dirname(os.path.abspath(__file__))
    penyimpanan = PenyimpananCSV(os.path.join(folder, "data", "transaksi.csv"))
    service = UsahaService(penyimpanan.muat())
    print(f"Memuat {len(service.data)} transaksi "
          f"(baris rusak: {penyimpanan.jumlah_baris_rusak})")

    while True:
        print("\n=== LapakKu - Rekap Jualan Usaha Kecil ===")
        print("1. Lihat semua data")
        print("2. Tambah transaksi")
        print("3. Hapus transaksi")
        print("4. Cari data")
        print("5. Urutkan data")
        print("6. Lihat total omzet dan laba")
        print("7. Filter data")
        print("8. Ubah transaksi")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tampilkan(service.data)
        elif pilihan == "2":
            menu_tambah(service, penyimpanan)
        elif pilihan == "3":
            menu_hapus(service, penyimpanan)
        elif pilihan == "4":
            menu_cari(service)
        elif pilihan == "5":
            menu_urut(service)
        elif pilihan == "6":
            print()
            cetak_total(service)
        elif pilihan == "7":
            menu_filter(service)
        elif pilihan == "8":
            menu_ubah(service, penyimpanan)
        elif pilihan == "0":
            print("Sampai jumpa.")
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
