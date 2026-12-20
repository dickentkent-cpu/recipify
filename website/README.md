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

| `standalone/` | Runtime kecil, mesin asisten (`assistant.js`), dan foto untuk versi mandiri |
| `dist/` | **Website siap deploy** (hasil export, termasuk data 14.684 resep) |

File `.dc.html` butuh runtime canvas dari Claude, jadi tidak bisa langsung dibuka
sebagai halaman biasa. Versi yang bisa dibuka di browser mana pun ada di `dist/`.

## Membangun ulang `dist/`

Setelah `Main.dc.html` atau dataset berubah:

```bash
python scripts/clean_data.py        # kalau data/processed/recipes_clean.csv belum ada
python scripts/export_website.py    # tulis dist/: index.html, runtime.js, assistant.js, img/, ds/, data/
```

`export_website.py` mengubah template canvas jadi JSON yang dirender oleh
`standalone/runtime.js` (memakai Preact dari CDN), dan menjalankan
`build_web_data.py` untuk data. Data dihitung dengan `recommender.py`, `title_search.py`,
dan `nutrition.py`, jadi skor, urutan, dan gizi di website sama dengan aplikasi Streamlit.
Pakai `--no-data` kalau hanya desainnya yang berubah.

Cek lokal: `python -m http.server 8600 --directory website/dist`, lalu buka http://localhost:8600.

## Deploy ke Vercel

Pengaturan build sudah ada di `vercel.json` (root repo): tanpa install/build, output `website/dist`.
Websitenya statis, jadi tidak perlu API key atau environment variable.

1. Add New → Project → import repo `recipify`. Root Directory biarkan `./`.
2. Deploy.

## Asisten Masak

Asisten di Cook Mode berjalan di browser lewat `standalone/assistant.js`, tanpa API eksternal:

1. Kalimat dibakukan (bahasa gaul, salah ketik) dan nama bahan dikenali.
2. Kalimat dibandingkan dengan contoh pertanyaan 21 maksud memakai TF-IDF dan cosine similarity,
   dibantu beberapa aturan kata kunci.
3. Jawaban disusun dari resep aktif, data gizi, aturan bahan pengganti, dan catatan memasak.
   Kalau kemiripannya di bawah 0,42, asisten mengaku belum bisa menjawab.

Kalau ada kalimat yang belum dikenali, tambahkan contohnya ke `INTENTS`, lalu uji (butuh Node.js):

```bash
node scripts/evaluate_assistant.js               # set latihan dan percakapan lanjutan
node scripts/evaluate_assistant.js uji -v        # set uji, tampilkan semua jawaban
node scripts/evaluate_assistant.js semua-resep   # cek jawaban di 14.684 resep
```

Skor set uji saat pertama dijalankan: 51/63 (81%). Kesalahannya sudah diperbaiki setelah itu,
jadi pakai pertanyaan baru kalau mau mengukur lagi.
