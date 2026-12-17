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

| `standalone/` | Runtime kecil + foto untuk versi mandiri |
| `dist/` | **Website siap deploy** (hasil export, termasuk data 14.684 resep) |

File `.dc.html` butuh runtime canvas dari Claude, jadi tidak bisa langsung dibuka
sebagai halaman biasa. Versi yang bisa dibuka di browser mana pun ada di `dist/`.

## Membangun ulang `dist/`

Setelah `Main.dc.html` atau dataset berubah:

```bash
python scripts/clean_data.py        # kalau data/processed/recipes_clean.csv belum ada
python scripts/export_website.py    # tulis dist/: index.html, runtime.js, img/, ds/, data/
```

`export_website.py` mengubah template canvas jadi JSON yang dirender oleh
`standalone/runtime.js` (memakai Preact dari CDN), dan menjalankan
`build_web_data.py` untuk data. Data dihitung dengan `recommender.py`, `title_search.py`,
dan `nutrition.py`, jadi skor, urutan, dan gizi di website sama dengan aplikasi Streamlit.
Pakai `--no-data` kalau hanya desainnya yang berubah.

Cek lokal: `python -m http.server 8600 --directory website/dist`, lalu buka http://localhost:8600.

## Deploy ke Vercel

1. Add New → Project → import repo `recipify`.
2. Framework Preset **Other**, Root Directory **`website/dist`**, Build Command kosong, Output Directory `.`.
3. Deploy. Setiap push ke branch production akan deploy ulang otomatis.
