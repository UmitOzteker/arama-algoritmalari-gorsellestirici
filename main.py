"""
Arama Algoritmalari — Yapay Zekaya Giris, 3. Proje
Calistirma:  python main.py  [graf.json]
"""

import sys

from gui import App


def main():
    app = App(sys.argv[1]) if len(sys.argv) > 1 else App()
    app.mainloop()


if __name__ == "__main__":
    main()
