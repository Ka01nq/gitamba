# GIT Amba

Penjelajah repository Git interaktif di terminal, ditulis dengan Python.

## Fitur

- Pilih commit lewat nomor atau hash
- Telusuri dan baca file dari snapshot commit mana pun
- Lihat parent, history, dan diff
- Cari file berdasarkan nama
- Inspeksi object Git

Program ini hanya membaca repository, tidak mengubah isinya.

## Kebutuhan

- Python 3.7+
- Git
- `less` (opsional)

Di Termux:

```bash
pkg install python git less
```

## Cara pakai

```bash
python gitamba.py                  # repo di folder saat ini
python gitamba.py /path/ke/repo    # repo lain
```

Di pager: `q` untuk keluar, `/kata` untuk mencari.
