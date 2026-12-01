# LapakKu

Aplikasi terminal untuk merekap penjualan usaha kecil, dibuat dengan Python
sebagai proyek akhir mata kuliah Pemrograman Terstruktur.

## Deskripsi
LapakKu mencatat setiap penjualan sebagai satu transaksi: produk, kategori,
modal, harga jual, jumlah terjual, dan saluran penjualan (langsung atau
online). Data disimpan di file CSV sehingga tidak hilang saat aplikasi ditutup.

## Data
- File: `data/transaksi.csv`
- Kolom: `id_transaksi`, `tanggal`, `produk`, `kategori`, `modal`,
  `harga_jual`, `terjual`, `saluran`
- Kategori: Makanan, Minuman, Camilan
- Saluran: Langsung, Online

## Fitur
- Melihat semua data transaksi
- Menambah transaksi dengan validasi input
- Menghapus transaksi berdasarkan ID
- Mencari data berdasarkan kata kunci
- Penyimpanan ke CSV dan pencatatan log aktivitas

## Struktur
```
main.py              menu terminal
data/transaksi.csv   data penjualan
lapakku/
  models.py          class Transaksi
  validasi.py        validasi input
  storage.py         baca/tulis CSV dan log
  services.py        logika data
  tests/             unit test
```

## Cara Menjalankan
```
python main.py
python -m unittest -v
```
Membutuhkan Python 3.9 atau lebih baru.
