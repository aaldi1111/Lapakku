"""Modul models: definisi objek data."""
from dataclasses import dataclass, asdict

@dataclass
class Transaksi:
    """Satu baris catatan penjualan.

    Atribut:
        id_transaksi (str): kode unik, contoh "T001".
        tanggal (str): format YYYY-MM-DD.
        produk (str): nama produk.
        kategori (str): Makanan, Minuman, atau Camilan.
        modal (int): modal per unit (Rp).
        harga_jual (int): harga jual per unit (Rp).
        terjual (int): jumlah unit terjual.
        saluran (str): tempat berjualan (Langsung atau Online).
    """
    id_transaksi: str
    tanggal: str
    produk: str
    kategori: str
    modal: int
    harga_jual: int
    terjual: int
    saluran: str

    def omzet(self):
            """Omzet = harga jual x terjual."""
            return self.harga_jual * self.terjual
    
    def laba(self):
            """Laba = (harga jual - modal) x terjual. Bisa negatif jika rugi."""
            return (self.harga_jual - self.modal) * self.terjual
    
    def ke_dict(self):
        """Mengubah  objek jadi dict untuk ditulis ke CSV. """
        return asdict(self)

    

