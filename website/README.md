# Website Recipify

Desain website satu halaman Recipify, dibuat sebagai Design canvas di Claude.
Ini salinan file desainnya, supaya tersimpan bersama kode.

| File | Isi |
| --- | --- |
| `Main.dc.html` | Halaman utama: hero, demo pencarian, Cook Mode, gizi, cara kerja, evaluasi |
| `OG-image.dc.html` | Gambar Open Graph 1200 × 630 |
| `Favicon.dc.html` | Favicon 256 × 256 |
| `canvas.json` | Daftar artboard di canvas |
| `ds/recipify/` | Token dan CSS komponen dari design system Recipify |

File `.dc.html` butuh runtime canvas dari Claude, jadi tidak bisa langsung dibuka
sebagai halaman biasa. Foto makanan dan logo juga masih disimpan sebagai aset di artifact
(`/_blob/...`).

## Data demo

Demo pencarian di website memuat semua 14.684 resep dari `website/data/`. Folder itu
tidak di-commit (±24 MB) karena bisa dibangun ulang dari dataset:

```bash
python scripts/clean_data.py       # kalau data/processed/recipes_clean.csv belum ada
python scripts/build_web_data.py   # menulis website/data/index.json + 8 file detail-<kategori>.json
```

Script ini memakai `recommender.py`, `title_search.py`, dan `nutrition.py`, jadi skor,
urutan, dan perkiraan gizi di website sama dengan aplikasi Streamlit.
