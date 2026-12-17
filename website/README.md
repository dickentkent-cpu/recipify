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

Pengaturan build sudah ada di `vercel.json` (root repo): tanpa install/build, output `website/dist`,
dan fungsi server `api/ask.js` untuk Asisten Masak AI.

1. Add New → Project → import repo `recipify`. Root Directory biarkan `./`.
2. Settings → Environment Variables: tambahkan **`GEMINI_API_KEY`** (key dari Google AI Studio)
   untuk Production dan Preview. Opsional: `GEMINI_MODEL`, daftar model dipisah koma
   (default `gemini-3.1-flash-lite, gemini-flash-lite-latest, gemini-3.5-flash-lite`).
3. Deploy. Kalau key ditambahkan setelah deploy pertama, klik **Redeploy** supaya terbaca.

## Asisten Masak AI

Di Cook Mode, chat mengirim judul resep, bahan, langkah, posisi langkah, bahanmu, bahan yang
kurang, dan perkiraan gizi ke `POST /api/ask`. Fungsi itu memanggil Gemini dengan prompt dan
aturan yang sama seperti `recipify/assistant.py`. API key hanya ada di server Vercel, tidak
pernah terkirim ke browser. Kalau satu model sedang ramai (503/429), error, atau tidak menjawab
dalam 15 detik, fungsi otomatis mencoba model berikutnya. Cek konfigurasi: buka `/api/ask`;
ukur kecepatan tiap model: `/api/ask?test=1`.

Kalau `/api/ask` tidak ada (misalnya dibuka dengan `python -m http.server`), asisten otomatis
memakai jawaban contoh dan menandainya "Demo: jawaban contoh".
