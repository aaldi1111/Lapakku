"""Titik masuk aplikasi LapakKu (tampilan grafis Tkinter).

Jalankan: python main.py
(Versi terminal tetap tersedia: python main_terminal.py)
"""
import os

from lapakku.storage import PenyimpananCSV
from lapakku.ui import AplikasiLapakKu


def main():
    """Membuat penyimpanan CSV lalu menjalankan jendela utama."""
    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, "data", "transaksi.csv")
    AplikasiLapakKu(PenyimpananCSV(path)).mainloop()


if __name__ == "__main__":
    main()
