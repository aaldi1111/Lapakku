"""Modul ui: antarmuka grafis Tkinter (class AplikasiLapakKu).

"""
import tkinter as tk
from tkinter import ttk, messagebox

from .services import UsahaService  # UsahaService: logika data (cari, urut, filter, total)
from .storage import PenyimpananCSV  # PenyimpananCSV: baca/simpan file CSV
from .validasi import DAFTAR_KATEGORI, DAFTAR_SALURAN  # daftar pilihan kategori dan saluran

# kolom tabel -> judul header. "omzet" dan "laba" dihitung program (tidak ada di CSV)
JUDUL_KOLOM = {"id_transaksi": "ID", "tanggal": "Tanggal", "produk": "Produk",
               "kategori": "Kategori", "modal": "Modal", "harga_jual": "Harga Jual",
               "terjual": "Terjual (unit)", "saluran": "Saluran",
               "omzet": "Omzet", "laba": "Laba"}
LEBAR_KOLOM = {"id_transaksi": 55, "tanggal": 90, "produk": 170, "kategori": 80,
               "modal": 85, "harga_jual": 90, "terjual": 95, "saluran": 80,
               "omzet": 100, "laba": 100}
KOLOM_ANGKA = ("modal", "harga_jual", "terjual", "omzet", "laba")
KOLOM_FORM = ["id_transaksi", "tanggal", "produk", "kategori",
              "modal", "harga_jual", "terjual", "saluran"]


def rupiah(angka):
    """Format angka menjadi 'Rp 12.500' (negatif: '-Rp 500')."""
    teks = "Rp " + f"{abs(angka):,}".replace(",", ".")
    return "-" + teks if angka < 0 else teks


class AplikasiLapakKu(tk.Tk):
    """Jendela utama: pencarian, filter, tabel, form CRUD, dan ringkasan."""

    def __init__(self, penyimpanan: PenyimpananCSV):
        """Membuat jendela, memuat data dari CSV, lalu menampilkan tabel."""
        super().__init__()
        self.title("LapakKu - Rekap Jualan Usaha Kecil")
        self.geometry("1100x660")
        self.minsize(960, 600)
        ttk.Style(self).theme_use("clam")

        self.penyimpanan = penyimpanan
        self.service = UsahaService(penyimpanan.muat())
        self.kolom_urut, self.menurun = None, False

        self._bangun_pencarian()
        self._bangun_tabel()
        self._bangun_form()
        self._bangun_status()
        self.refresh()

        if penyimpanan.jumlah_baris_rusak:
            messagebox.showwarning(
                "Data rusak",
                f"{penyimpanan.jumlah_baris_rusak} baris rusak dilewati saat memuat file.")

    # ---------- Susunan tampilan ----------
    def _bangun_pencarian(self):
        """Membuat bar kata kunci, filter kategori/saluran/laba min, dan tombol."""
        bar = ttk.LabelFrame(self, text="Cari dan Filter", padding=8)
        bar.pack(fill="x", padx=8, pady=(8, 4))

        ttk.Label(bar, text="Kata kunci:").pack(side="left")
        self.var_cari = tk.StringVar()
        entri = ttk.Entry(bar, textvariable=self.var_cari, width=20)
        entri.pack(side="left", padx=4)
        entri.bind("<Return>", lambda e: self.refresh())

        self.var_kolom = tk.StringVar(value="Semua kolom")
        ttk.Combobox(bar, textvariable=self.var_kolom, state="readonly", width=12,
                     values=["Semua kolom", "produk", "kategori", "saluran"]
                     ).pack(side="left")

        ttk.Label(bar, text="Kategori:").pack(side="left", padx=(14, 2))
        self.var_kat = tk.StringVar(value="Semua")
        ttk.Combobox(bar, textvariable=self.var_kat, state="readonly", width=10,
                     values=["Semua"] + DAFTAR_KATEGORI).pack(side="left")

        ttk.Label(bar, text="Saluran:").pack(side="left", padx=(14, 2))
        self.var_sal = tk.StringVar(value="Semua")
        ttk.Combobox(bar, textvariable=self.var_sal, state="readonly", width=10,
                     values=["Semua"] + DAFTAR_SALURAN).pack(side="left")

        ttk.Label(bar, text="Laba min:").pack(side="left", padx=(14, 2))
        self.var_laba_min = tk.StringVar()
        ttk.Entry(bar, textvariable=self.var_laba_min, width=10).pack(side="left")

        ttk.Button(bar, text="Terapkan", command=self.refresh).pack(side="left", padx=(14, 4))
        ttk.Button(bar, text="Reset", command=self.reset).pack(side="left")

    def _bangun_tabel(self):
        """Membuat tabel (Treeview) dengan header yang bisa diklik untuk mengurutkan."""
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        kolom = list(JUDUL_KOLOM)
        self.tabel = ttk.Treeview(frame, columns=kolom, show="headings", selectmode="browse")
        for k in kolom:
            self.tabel.heading(k, text=JUDUL_KOLOM[k], command=lambda c=k: self.klik_header(c))
            self.tabel.column(k, width=LEBAR_KOLOM[k],
                              anchor="e" if k in KOLOM_ANGKA else "w")
        self.tabel.tag_configure("ganjil", background="#f3f6fa")
        self.tabel.tag_configure("rugi", foreground="#c0392b")
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=sb.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tabel.bind("<<TreeviewSelect>>", self.isi_form_dari_pilihan)

    def _bangun_form(self):
        """Membuat form isian dan tombol Catat, Ubah, Hapus, Kosongkan."""
        form = ttk.LabelFrame(self, text="Catat Penjualan (tanggal: YYYY-MM-DD)", padding=8)
        form.pack(fill="x", padx=8, pady=4)
        self.entri = {}
        for i, k in enumerate(KOLOM_FORM):
            ttk.Label(form, text=JUDUL_KOLOM[k]).grid(row=0, column=i, sticky="w", padx=4)
            if k == "kategori":
                e = ttk.Combobox(form, state="readonly", width=11, values=DAFTAR_KATEGORI)
            elif k == "saluran":
                e = ttk.Combobox(form, state="readonly", width=11, values=DAFTAR_SALURAN)
            else:
                e = ttk.Entry(form, width=18 if k == "produk" else 11)
            e.grid(row=1, column=i, padx=4, pady=2)
            self.entri[k] = e

        tombol = ttk.Frame(form)
        tombol.grid(row=2, column=0, columnspan=len(KOLOM_FORM), sticky="w", pady=(8, 0))
        ttk.Button(tombol, text="Catat", command=self.aksi_tambah).pack(side="left", padx=4)
        ttk.Button(tombol, text="Ubah", command=self.aksi_ubah).pack(side="left", padx=4)
        ttk.Button(tombol, text="Hapus", command=self.aksi_hapus).pack(side="left", padx=4)
        ttk.Button(tombol, text="Kosongkan Form", command=self.kosongkan_form).pack(side="left", padx=4)

    def _bangun_status(self):
        """Membuat status bar untuk ringkasan jumlah, omzet, dan laba."""
        self.var_status = tk.StringVar()
        ttk.Label(self, textvariable=self.var_status, relief="sunken", anchor="w",
                  padding=6).pack(fill="x", side="bottom")

    # ---------- Pengolahan data tampilan ----------
    def kriteria_filter(self):
        """Membaca kontrol filter menjadi dict untuk filter_data(**kwargs).

        Raises:
            ValueError: jika laba minimum bukan angka bulat.
        """
        kriteria = {}
        if self.var_kat.get() != "Semua":
            kriteria["kategori"] = self.var_kat.get()
        if self.var_sal.get() != "Semua":
            kriteria["saluran"] = self.var_sal.get()
        teks = self.var_laba_min.get().strip()
        if teks:
            try:
                kriteria["laba_min"] = int(teks)
            except ValueError:
                raise ValueError("Laba minimum harus berupa angka bulat.")
        return kriteria

    def data_tampil(self):
        """Menggabungkan filter, pencarian, dan pengurutan menjadi satu daftar."""
        lolos_filter = {t.id_transaksi for t in self.service.filter_data(**self.kriteria_filter())}
        kolom = None if self.var_kolom.get() == "Semua kolom" else self.var_kolom.get()
        lolos_cari = {t.id_transaksi for t in
                      self.service.cari_kata_kunci(self.var_cari.get(), kolom)}
        if self.kolom_urut:
            urut = self.service.urutkan(self.kolom_urut, self.menurun)
        else:
            urut = self.service.data
        return [t for t in urut if t.id_transaksi in lolos_filter & lolos_cari]

    def refresh(self):
        """Mengisi ulang tabel, header, dan ringkasan di status bar."""
        try:
            data = self.data_tampil()
        except ValueError as err:
            messagebox.showerror("Filter tidak valid", str(err))
            return
        self.tabel.delete(*self.tabel.get_children())
        for i, t in enumerate(data):
            tag = ("ganjil",) if i % 2 else ()
            if t.laba() < 0:
                tag += ("rugi",)
            self.tabel.insert("", "end", iid=t.id_transaksi, tags=tag, values=(
                t.id_transaksi, t.tanggal, t.produk, t.kategori, rupiah(t.modal),
                rupiah(t.harga_jual), t.terjual, t.saluran,
                rupiah(t.omzet()), rupiah(t.laba())))
        self._perbarui_header()
        self.var_status.set(
            f"Tampil {len(data)} dari {len(self.service.data)} catatan penjualan   |   "
            f"Terjual: {self.service.total_terjual(data)} unit   |   "
            f"Omzet: {rupiah(self.service.total_omzet(data))}   |   "
            f"Laba: {rupiah(self.service.total_laba(data))}")

    def _perbarui_header(self):
        """Memberi tanda panah pada kolom yang sedang diurutkan."""
        for k, judul in JUDUL_KOLOM.items():
            tanda = ""
            if k == self.kolom_urut:
                tanda = " ▼" if self.menurun else " ▲"
            self.tabel.heading(k, text=judul + tanda)

    def reset(self):
        """Mengosongkan pencarian, filter, dan pengurutan."""
        self.var_cari.set("")
        self.var_kolom.set("Semua kolom")
        self.var_kat.set("Semua")
        self.var_sal.set("Semua")
        self.var_laba_min.set("")
        self.kolom_urut, self.menurun = None, False
        self.refresh()

    def klik_header(self, kolom):
        """Klik header: urut naik; klik lagi pada kolom yang sama: urut turun."""
        self.menurun = (not self.menurun) if self.kolom_urut == kolom else False
        self.kolom_urut = kolom
        self.refresh()

    # ---------- Form dan aksi ----------
    def _ambil_form(self):
        """Mengambil isi semua kolom form sebagai dict."""
        return {k: e.get() for k, e in self.entri.items()}

    def kosongkan_form(self):
        """Mengosongkan semua kolom form."""
        for k, e in self.entri.items():
            if isinstance(e, ttk.Combobox):
                e.set("")
            else:
                e.delete(0, "end")

    def isi_form_dari_pilihan(self, _event=None):
        """Mengisi form dari baris tabel yang diklik."""
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        t = self.service.cari_id(pilihan[0])
        if t is None:
            return
        self.kosongkan_form()
        for k, e in self.entri.items():
            nilai = str(getattr(t, k))
            if isinstance(e, ttk.Combobox):
                e.set(nilai)
            else:
                e.insert(0, nilai)

    def _simpan_dan_refresh(self, pesan_log):
        """Menyimpan ke CSV, mencatat log, lalu memuat ulang tabel."""
        self.penyimpanan.simpan(self.service.data)
        self.penyimpanan.catat_log(pesan_log)
        self.refresh()

    def aksi_tambah(self):
        """Tombol Catat: validasi, tambah data, simpan ke CSV."""
        try:
            t = self.service.tambah(**self._ambil_form())
        except ValueError as err:
            messagebox.showerror("Input tidak valid", str(err))
            return
        self._simpan_dan_refresh(f"TAMBAH {t.id_transaksi}")
        self.kosongkan_form()

    def aksi_ubah(self):
        """Tombol Ubah: ubah data berdasarkan ID di form, lalu simpan."""
        isi = self._ambil_form()
        id_ = isi.pop("id_transaksi")
        try:
            self.service.ubah(id_, **isi)
        except ValueError as err:
            messagebox.showerror("Input tidak valid", str(err))
            return
        self._simpan_dan_refresh(f"UBAH {id_.strip().upper()}")

    def aksi_hapus(self):
        """Tombol Hapus: hapus baris terpilih setelah konfirmasi."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Hapus", "Pilih dulu baris yang akan dihapus.")
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus catatan penjualan {pilihan[0]}?"):
            self.service.hapus(pilihan[0])
            self._simpan_dan_refresh(f"HAPUS {pilihan[0]}")
            self.kosongkan_form()
