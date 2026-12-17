# Recipify — Interactive Website Redesign Prompt

You are a senior product designer and front-end engineer. Design **and build** a single-page, interactive website for **Recipify**, an AI recipe recommender for Indonesian home cooking.

This is a ground-up redesign. Create a brand-new visual identity using the direction in §4. Do not ask for, imitate, or reference any previous Recipify interface.

The website has three jobs:

1. **Explain** what Recipify does within five seconds.
2. **Let visitors try it** with a working in-browser demo that runs on the real data in Appendix B. There is no backend.
3. **Show the AI behind it**, with honest evaluation numbers. That covers NLP normalization, TF-IDF, cosine similarity, fuzzy matching, nutrition estimation and LLM grounding.

All text on the website is in casual Indonesian (Bahasa Indonesia santai, addressing the reader as "kamu"). This brief is in English. Indonesian copy is given in quotes: you may polish it, but keep its meaning.

**If your tool works best in steps, build in this order:**

1. Design tokens and the hero.
2. The live demo and its engine (§5.3–5.6 and §6).
3. The AI explainer and the evaluation charts.
4. The remaining sections.
5. A responsive and accessibility polish pass.

---

## 1. Product facts (source of truth)

| | |
|---|---|
| Product | Recipify: rekomendasi resep masakan rumahan Indonesia berbasis AI |
| Users | Students, anak kos and young home cooks who open the fridge and don't know what to cook. They want to use what they already have (anti-mubazir) and avoid extra shopping. |
| Context | A university Artificial Intelligence course project (AOL). The full app is a Python + Streamlit prototype. This website is its showcase and live demo, and will be presented live in a ~10-minute class presentation. |
| Recipe data | **14.684 resep** (cleaned from 15.641), in **8 kategori bahan utama**: ayam, ikan, kambing, sapi, tahu, telur, tempe, udang. **10.256 bahan unik** after normalization. |
| Nutrition data | **175 bahan pangan TKPI** (Tabel Komposisi Pangan Indonesia, Kemenkes). On average **91,6%** of a recipe's ingredients are found in TKPI. Median **241 kkal per porsi**. |

These features exist in the app. Show only these as available:

1. **Cari dari bahan.** Type the ingredients you have; slang and typos are fine ("baput", "cabe", "telor"). Each result shows:
   - a match score;
   - ingredients you have vs. ingredients you're missing;
   - substitution ideas for the missing ones.
2. **Cari dari nama masakan.** Find a dish by name, tolerant of typos and slang ("nasi gorng", "nasgor").
3. **Info gizi per porsi.**
   - Estimated energy, protein, fat, carbs and fiber, each with its % of daily value (ALG BPOM).
   - Calcium, iron and sodium.
   - Adjustable number of servings.
   - A confidence level.
   - A per-ingredient breakdown.
4. **Cook Mode.** One step at a time, large text, a progress bar and the full ingredient list.
5. **Asisten Masak AI.** A chat grounded on the open recipe, powered by Google Gemini, with guardrails.

Anything not built yet appears only in the Roadmap section (§5.13).

Always format numbers in Indonesian style with `Intl.NumberFormat('id-ID')`, for example: 14.684 · 0,43 · 91,6% · 2.150 kkal.

## 2. Audience and presentation needs

**Primary audience:** a lecturer and assessors watching a live presentation on a projector. So the site needs:

- big type and high contrast;
- a clear story from top to bottom;
- nothing that breaks on weak Wi-Fi. Make no runtime network calls except web fonts, and give every font a system fallback.

**Secondary audience:** students opening the link on their phones. So the site must be mobile-first, fast and thumb-friendly.

**Nice-to-have: presentation mode.**

- Press `P`, or use a small toggle in the footer, to turn it on.
- Each section snaps to the full viewport.
- ←/→ or PageUp/PageDown jumps between sections.
- A slim progress indicator shows the position, e.g. "3 / 11".
- Esc exits.

## 3. Page structure

The site is a single page with a sticky navbar, anchor links and scrollspy. Sections, in order (anchor id, then title):

1. `#beranda`: hero with the search entry
2. `#coba`: live demo (results, recipe drawer, nutrition, Cook Mode)
3. `#kenapa`: masalah & solusi
4. `#cara-kerja`: 3 langkah
5. `#fitur`: fitur unggulan
6. `#dapur-ai`: "Intip dapur AI-nya" (interactive pipeline explainer)
7. `#evaluasi`: "Seberapa bagus hasilnya?"
8. `#data`: "Datanya dari mana?" (with limitations)
9. `#roadmap`: "Yang lagi dimasak"
10. `#tim`: "Di balik kompor" (team & credits)
11. footer

## 4. Visual direction: a new identity

**Concept: "Pasar pagi × buku catatan lab."** Combine the warmth of an Indonesian morning market and hand-lettered warung menu boards with the precision of a data notebook, because the product is AI.

- **It should feel** warm, appetizing, smart, local, and a little playful.
- **Avoid:**
  - a generic SaaS look;
  - purple or blue "AI" gradients;
  - glassmorphism and neon;
  - stock food photos;
  - emoji used as decoration.

### Color tokens

These are suggestions. You may refine them, but keep WCAG AA contrast.

| Token | Hex | Use |
|---|---|---|
| `--paper` | `#FBF6EC` | page background |
| `--paper-2` | `#F3EAD7` | alternate sections, cards |
| `--leaf` | `#2F6B4F` | primary actions, links, "punya" chips (5,8 : 1 on paper) |
| `--leaf-deep` | `#12372A` | headings, dark sections |
| `--chili` | `#C8372D` | accent, key numbers, "kurang" markers (4,8 : 1 on paper) |
| `--turmeric` | `#E9B23C` | highlighter marks and badges, only behind dark text |
| `--ink` | `#1D1B16` | body text |
| `--ink-soft` | `#5B574D` | secondary text (6,7 : 1 on paper) |

- `#dapur-ai` is a dark section: `--leaf-deep` background, `--paper` text, turmeric accents. It signals "under the hood".
- Focus ring: 3px solid with a 2px offset. Use `--leaf-deep` on light sections and `--turmeric` on dark sections.

### Typography

- **Display: Fraunces** (Google Fonts, variable). Use its soft, slightly quirky optical sizes for headlines and big numbers.
- **Body and UI: Plus Jakarta Sans.** It was made by the Indonesian type foundry Tokotype, a nice fit for a local product.
- **Data and code: JetBrains Mono** for scores, formulas, vectors and pipeline traces.
- **Projector-friendly scale:**
  - H1 `clamp(2.75rem, 6vw, 5.5rem)`
  - section titles ≈ `3rem`
  - body ≥ 18px on desktop
  - line-height 1.5–1.6

### Imagery, texture and layout

- **Illustrations.** No photos are needed. Draw simple inline-SVG Indonesian ingredients (cabai, bawang merah, bawang putih, tempe, tahu, telur, udang, kunyit, serai, daun salam) in one consistent style: 2px rounded strokes and flat fills from the palette. Reuse them as "stickers".
- **Ingredient chips** look like market price tags or hand-cut paper labels: a rounded tag shape with a punched hole, rotated randomly by up to ±1.5°.
- **Texture.** A subtle paper grain (low-opacity noise), dashed "receipt" dividers, and hand-drawn SVG underlines and circles to highlight key words.
- **Icons.** One outline set (e.g. Lucide) with a 1.75–2px stroke. Use icons, not emoji, in the UI.
- **Layout.**
  - Generous whitespace on a 12-column grid, with content at most ~1200px wide.
  - Cards have a 1px border (`--ink` at 10%).
  - Cards have a small offset shadow, like paper stacked on a table.

### Motion

- Keep it quick and purposeful (150–400 ms), springy for chips, and never in the way of reading.
- Honor `prefers-reduced-motion`:
  - replace movement with fades;
  - turn off count-ups and typing effects.

## 5. Sections in detail

### 5.1 Navbar

- **Wordmark:** "Recipify" set in Fraunces. Replace the dot of the first "i" with a tiny chili.
- **Links:** Coba · Cara kerja · Dapur AI · Evaluasi · Data · Tim
- **Primary button:** "Coba sekarang", which scrolls to `#coba`.
- **Scroll behavior:** the navbar is sticky and compact after scrolling, with a paper background and a hairline bottom border.
- **Mobile:** a menu button opens a full-height sheet.

### 5.2 Hero (`#beranda`)

**Headline.** Pick one:

- "Buka kulkas, bingung mau masak apa? Ketik aja bahannya."
- "Masak dari yang ada, bukan dari yang nggak ada."

**Subheadline:** "Recipify mencocokkan bahan di dapurmu dengan 14.684 resep masakan rumahan Indonesia. Lengkap dengan skor kecocokan, saran bahan pengganti, perkiraan gizi per porsi, dan asisten masak AI."

**Main element:** the search component, which is shared with §5.3.

- A segmented mode switch: "Dari bahan" (carrot icon) | "Dari nama masakan" (soup-bowl icon).
- A large input whose placeholder cycles through examples:
  - ingredient mode: "telur, nasi, kecap…", "tempe, cabe, bawang merah…"
  - name mode: "nasgor…", "ayam geprek…"
- Preset chips under the input:
  - ingredient mode: "telur, nasi, kecap, baput" · "tempe, kecap, cabe" · "udang, bawang putih, mentega"
  - name mode: "nasgor" · "ayam geprek" · "nasi gorng"
- Submitting, or clicking a preset, updates the demo and smooth-scrolls to `#coba`.

**Visual (desktop, right side):** an illustrated talenan (cutting board) where the current ingredient chips land as stickers, and the #1 recipe card rises out of it with its match ring. On mobile, place a simplified version below the search.

**Stats strip:** "14.684 resep · 8 kategori · 10.256 bahan unik · 175 bahan pangan TKPI". Count up once when it scrolls into view.

**Small attribution line:** "Data resep: Indonesian Food Recipes (Kaggle, sumber Cookpad) · Data gizi: TKPI Kemenkes".

### 5.3 Live demo (`#coba`)

**Layout.**

- Desktop: a sticky search panel on the left (≈ 4 columns) and results on the right (≈ 8 columns).
- Mobile: stacked.

**Default state.** Preload the ingredient preset "tempe, kecap, cabe" so results are visible immediately. The top result is "Tumis tempe pedas manis ala anak kost 😆". Show titles exactly as they appear in the data.

**Ingredient mode: chips input.**

- Placeholder: "Ketik bahan, pisahkan dengan koma…"
- Enter or comma adds a chip.
- Backspace in an empty input removes the last chip.
- Pasting "a, b, c" creates three chips.
- Autocomplete shows up to 6 suggestions from the demo vocabulary (the keys of `idf` plus pantry staples), matched by prefix first and then by fuzzy match.
- Re-run the engine (§6) 250 ms after any change.

**Recognition strip: "Bahan yang dikenali".** Show one line per input, with a method badge:

| Method | Badge | Example |
|---|---|---|
| exact | "✓ dikenali" | "tempe" |
| normalized | "✎ dinormalisasi" | "baput → bawang putih", "kecap → kecap manis" |
| fuzzy | "≈ typo dikoreksi" | "bawng putih → bawang putih" |
| pantry | "⌂ bumbu dasar" | "garam", with the tooltip "dianggap selalu ada, tidak dihitung" |
| unknown | "? belum dikenali" | still tried for partial matches |

Animate the change from raw text to the canonical name: the raw text strikes through, then the canonical name types in.

**Results: up to 5 cards.** Below them, add the note: "Demo ini mencari di 36 resep contoh langsung di browser. Aplikasi lengkap mencari di 14.684 resep."

Each result card shows:

- **Rank** as a big Fraunces numeral ("01").
- **Title, category tags and loves** ("♥ 11").
- **Score ring:** "Cocok 74%", which is score × 100, rounded.
  - Tooltip: "Coverage 60% (3 dari 5 bahan utama) · Cosine 0,95".
  - Keep "Coverage" and "Cosine" as terms; the AI section explains them.
- **"Kamu punya" chips** (leaf color, ✓ icon) and **"Kurang" chips** (chili outline, + icon).
  - Order the missing chips as in the engine output, most distinctive first.
  - A missing chip that has a rule in `substitutions` shows a swap icon. Hover or tap opens the popover "Bisa diganti: …", listing the first 2–3 options.
  - Find a rule by exact key first. Otherwise use the longest key that the ingredient starts with, followed by a space; for example, "cabai rawit merah" uses the "cabai rawit" rule.
- **Nutrition pills:** "≈ 165 kkal · 10,9 g protein / porsi", plus a confidence dot (Tinggi / Sedang / Rendah).
- **Buttons:**
  - "Lihat detail" opens the drawer (§5.4).
  - "Mulai masak" appears only for recipes in `cook_steps_demo`. Other recipes show a muted note instead: "Langkah lengkap tersedia di aplikasi".

**Name mode.**

- Input placeholder: "Contoh: nasgor, ayam geprek, opor ayam"
- When normalization changes the query, show it: "Dibaca sebagai: nasi goreng".
- Result cards keep the same anatomy, with these differences:
  - "Mirip 82%" replaces "Cocok".
  - The breakdown reads "n-gram huruf 0,74 · kata 1,00".
  - The recipe's main ingredients replace the punya/kurang chips.
- For the three name presets only, show a **"Pencarian biasa vs Recipify"** widget.
  - Left side: plain search's `total_matches` and its `top3_titles`, from `plain_substring_search`.
  - Right side: Recipify's top 3.
  - Example for "nasi gorng": "Pencarian biasa: 0 hasil" vs. "Recipify: 'Nasi goreng' di urutan #1".
  - Example for "nasgor": plain search only finds the 16 titles that literally contain "nasgor".

**Empty and edge states:**

- **Only pantry items:** "Garam, gula, minyak, dan air dianggap selalu ada. Tambahin minimal satu bahan utama, ya."
- **No results (ingredient mode):** "Belum ketemu di 36 resep contoh. Coba bahan lain atau klik salah satu contoh."
- **No results (name mode):** "Belum ketemu masakan yang mirip. Coba ejaan lain atau nama yang lebih umum."

### 5.4 Recipe drawer

**Container.** A right-side drawer on desktop and a bottom sheet on mobile.

**Header:** title, category tags, loves, and "≈ N porsi".

**Tabs:** "Bahan" · "Gizi" · "Langkah"

- **Bahan.**
  - Recipes in `cook_steps_demo`: list the `ingredients_raw` lines (capitalize the first letter only) and mark each one punya/kurang.
  - Other recipes: list the normalized `main` ingredients.
- **Gizi:** the nutrition panel (§5.5).
- **Langkah.**
  - Recipes in `cook_steps_demo`: the demo steps.
  - Other recipes: the note "Langkah lengkap tersedia di aplikasi Recipify."

**Sticky footer:** "Mulai masak", shown when steps exist.

### 5.5 Nutrition panel ("Info gizi")

**Title:** "Perkiraan gizi per porsi"

**Confidence badge** (Tinggi / Sedang / Rendah), using the value from the data. Tooltip: "Bahan ditemukan di TKPI: {found_in_tkpi}% · Takaran jelas: {clear_quantity}%".

**Servings stepper.**

- Range 1–8; the default is `nutrition.servings`.
- Changing it recomputes everything live: per serving = total ÷ servings, with tweened numbers.

**Five macro rows**, each with its value and a %ALG bar:

| Row | Daily value (ALG BPOM 2016) |
|---|---|
| Energi | 2.150 kkal |
| Protein | 60 g |
| Lemak | 67 g |
| Karbohidrat | 325 g |
| Serat | 30 g |

- Draw each bar up to 100%, but always label the real percentage.
- Rounding: kkal as integers, grams to 1 decimal, mg as integers, percentages as integers.

**Mineral row:** Kalsium, Zat besi and Natrium (mg), shown with no %.

**Per-ingredient breakdown.** Only the 4 cook recipes have `nutrition.items`.

- Columns: "Bahan" (raw line) · "Dibaca sebagai" · "≈ gram" · "kkal" · "Padanan TKPI".
- Sort by kkal, descending, with a thin bar per row for its share of the energy.
- When `tkpi` is null, show "tidak ada di TKPI".

**Footnote:** "Perkiraan dari Tabel Komposisi Pangan Indonesia (TKPI, Kemenkes) per 100 g bagian yang dapat dimakan. Takaran seperti 'secukupnya' memakai asumsi standar. Bukan pengganti saran ahli gizi."

### 5.6 Cook Mode

**Container.** A full-screen overlay built for cooking: very large step text, readable from a distance, with the paper background.

**Top bar:**

- the recipe title;
- a progress bar and the label "Langkah 2 dari 6";
- a close button (Esc also closes).

**Main area:**

- The current step in large type.
- "Sebelumnya" / "Langkah berikutnya" buttons; the ← and → keys work too.
- Desktop: a side list of all steps, with completed steps checked.
- A collapsible "Bahan" checklist of the raw lines, which the user can tick.

**Assistant panel ("Asisten Masak AI").**

- **Chat UI:**
  - quick-question chips from Appendix A, for the current recipe plus the shared `any` entries;
  - a typing indicator, then the answer typed out;
  - a free-text box.
- **Context chip.** This shows the grounding: "Konteks yang dikirim ke AI: {judul} · langkah {n}/{total} · bahanmu: {chips} · gizi ≈ {kkal} kkal/porsi".
- **Labels and fallback:**
  - Clearly label the panel: "Demo: jawaban contoh. Di aplikasi, jawaban dibuat langsung oleh Gemini berdasarkan resep, langkah aktif, bahanmu, dan perkiraan gizi."
  - When the free text doesn't fuzzily match a quick question, reply with `fallback` from Appendix A.

### 5.7 Masalah & solusi (`#kenapa`)

Three short cards with illustrations:

1. **"Bahan nganggur, ujung-ujungnya kebuang."** "Setengah papan tempe, dua butir telur, sisa cabai… sering cuma diam di kulkas sampai layu."
2. **"Resep online minta bahan yang nggak kita punya."** "Cari resep dari nama masakan itu gampang. Cari resep dari isi kulkas? Itu yang susah."
3. **"Gizinya? Nggak tahu."** "Resep rumahan jarang mencantumkan perkiraan kalori dan protein per porsi."

**Closing line:** "Recipify membalik caranya: mulai dari bahan yang kamu punya."

**Optional slot:** one food-waste statistic from an official source, with the citation shown. Leave a visible `[sumber]` placeholder; never make a number up.

### 5.8 Cara kerja (`#cara-kerja`)

Three numbered steps connected by a dashed path:

1. **"Tulis bahan atau nama masakan."** "Boleh pakai singkatan dan typo: baput, cabe, telor, nasgor."
2. **"Pilih resep yang paling cocok."** "Lihat skor kecocokan, bahan yang kurang, saran pengganti, dan perkiraan gizinya."
3. **"Masak bareng asisten AI."** "Ikuti langkah satu per satu. Bingung? Tinggal tanya."

### 5.9 Fitur unggulan (`#fitur`)

A bento grid of six tiles. Each tile has a tiny live or animated vignette.

| Tile | Vignette |
|---|---|
| "Cari dari bahan yang ada" | chips flying into a score ring |
| "Cari dari nama masakan, tahan typo" | "nasi gorng" auto-correcting into "nasi goreng" |
| "Bahan kurang? Ada penggantinya" | a real rule, e.g. "santan → susu cair · susu evaporasi · krim kental" |
| "Info gizi per porsi" | animated %ALG bars and a servings stepper |
| "Cook Mode" | a step card flipping to the next step |
| "Asisten masak AI yang tahu batas" | a chat bubble refusing an off-topic question politely |

### 5.10 Intip dapur AI-nya (`#dapur-ai`, dark section)

This is the showpiece for the lecturer. It is a horizontal pipeline with six stations, connected by a line that fills as you scroll. On mobile it becomes a vertical accordion. Each station opens an interactive panel.

**1. Normalisasi NLP.**
- A live input: "Tulis satu bahan seberantakan mungkin". Default text: "2 siung baput (cincang)".
- Show a step-by-step trace table from the §6.1 normalizer, labeled in Indonesian:
  1. "huruf kecil & buang emoji"
  2. "hapus isi kurung"
  3. "hapus takaran"
  4. "potong keterangan"
  5. "hapus angka & simbol"
  6. "buang kata satuan/keterangan"
  7. "kamus slang & sinonim"
  8. "maks. 3 kata"
  9. "cocokkan ke kosakata (persis / typo ≥ 85%)"
- Below the table, show the real examples from `normalization_examples`.

**2. TF-IDF: "Bahan yang jarang = lebih khas."**
- A horizontal bar chart of `idf_examples`, with labels such as "bawang putih · ada di 12.215 resep · bobot 1,18" and "nasi · ada di 256 resep · bobot 5,05".
- The formula, in mono: `idf = ln((1 + N) / (1 + df)) + 1`, where N = 14.684.
- Note: "Satu bahan = satu token (bukan per kata), jadi 'bawang putih' tidak tercampur dengan 'bawang merah'."

**3. Skor kecocokan.**
- The formula card: `Skor = 0,6 × Coverage + 0,4 × Cosine`.
  - Coverage = bahan utama resep yang kamu punya ÷ total bahan utama.
  - Cosine = kemiripan vektor TF-IDF bahanmu vs. bahan resep.
- Rules:
  - bumbu dasar (garam, gula, minyak, air, merica, penyedap) are ignored;
  - recipes with fewer than 3 bahan utama are skipped;
  - ties are broken by Loves.
- A worked example from the preset "udang, bawang putih, mentega": "Udang goreng mentega sederhana" → 0,6 × 0,75 + 0,4 × 0,892 ≈ 0,807 → "Cocok 81%".
- **α playground** (`alpha_playground`):
  - Query: "ayam, santan, kunyit, serai".
  - A slider for α from 0 to 1 in steps of 0,1, defaulting to 0,6 and labeled "dipakai di aplikasi".
  - The top-5 list re-sorts with a FLIP animation. Results whose title contains opor/kari/kare/gulai get a "relevan" mark.
  - A live "Relevan di 5 teratas: x/5" counter.
  - Caption: "Geser ke kiri = lebih mementingkan kemiripan bahan khas (cosine). Geser ke kanan = lebih mementingkan berapa banyak bahan yang sudah kamu punya (coverage)."

**4. Cari nama: n-gram huruf.**
- Visualize "gorng" vs. "goreng" as character n-gram tiles (3–5 characters per word, padded with spaces), highlighting the shared tiles.
- Formula: `Skor = 0,7 × cosine n-gram huruf + 0,3 × cakupan kata`. The minimum is 0,35.
- Slang dictionary examples taken from `normalizer.title_slang`: "nasgor → nasi goreng", "telor → telur", "sop → sup".

**5. Gizi: dari teks ke gram ke TKPI.**
- Animated rows from `quantity_parser.examples`: "1 1/2 sdm kecap manis → 18 g", "2 siung bawang putih → 10 g", "3 butir telur → 165 g", "1/2 kg ayam → 500 g", "1 papan tempe → 250 g", "garam secukupnya → 3 g (asumsi)".
- Then: × nilai TKPI per 100 g (`quantity_parser.tkpi_per_100g`) → total resep → ÷ porsi.
  - Porsi = makanan padat ≈ 150 g per porsi, dibatasi 1–8.
- Confidence: `0,5 × % bahan ada di TKPI + 0,5 × % takaran jelas`.
  - Tinggi ≥ 0,75; Sedang ≥ 0,5; otherwise Rendah.

**6. Asisten AI (LLM grounding).**
- A diagram: [judul & bahan resep] + [semua langkah + langkah aktif] + [bahan yang kamu punya & yang kurang] + [perkiraan gizi per porsi] + [10 pesan terakhir] → system prompt + 5 aturan → Google Gemini → jawaban singkat.
- List the five rules ("guardrails"):
  1. Hanya menjawab seputar memasak, terutama resep yang sedang dibuka.
  2. Pertanyaan di luar topik ditolak dengan sopan, lalu diajak kembali ke resep.
  3. Mengutamakan keamanan pangan: ayam, daging, dan seafood harus matang sempurna. Ingatkan risiko alergi bila relevan.
  4. Tidak mengarang isi resep. Kalau informasinya tidak ada, bilang terus terang dan beri saran umum yang aman.
  5. Jawaban singkat (maks. 4 kalimat), santai, dan ramah.

### 5.11 Evaluasi (`#evaluasi`)

Three chart cards. Use the exact numbers from `evaluation`, and put each caveat next to its number.

**1. "Rekomendasi dari bahan."**
- Setup: 10 test queries. A result counts as relevant if its title contains the expected dish name, e.g. "orek tempe" for "tempe, kecap, cabai".
- Headline numbers: **Precision@10 = 0,43** and **Hit Rate@10 = 90%**.
- Chart: horizontal bars, one per query (`evaluation.ingredient_search.cases`), labeled e.g. "7/10 relevan".
- Name the weak cases honestly. For example, "ikan, kunyit, cabai, tomat, bawang merah" scored 0/10; the expected dishes were ikan kuning, pesmol and woku.

**2. "Cari nama masakan."**
- Setup: 20 queries (10 normal, 5 slang, 5 typo), compared against plain substring search.
- Chart: grouped bars of Hit Rate@10 per group, from `name_search_vs_baseline`.
- Headline: **typo: 100% vs 20%**.
- Caveat: "Query dibuat sendiri untuk masakan populer, jadi angka di dunia nyata bisa lebih rendah."

**3. "Eksperimen bobot α."**
- A line chart of mean Precision@10 against α (`alpha_sweep_on_test_cases`), with a marker at 0,6.
- Suggested copy: "Di 10 query uji, bobot cosine yang lebih besar sedikit lebih presisi (0,47 di α = 0,1 vs 0,43 di α = 0,6). Tapi 10 query terlalu sedikit untuk menyetel bobot, dan coverage lebih mengutamakan resep yang bisa langsung dimasak dari bahan yang ada. Tuning dengan data uji yang lebih besar masuk roadmap."

### 5.12 Datanya dari mana? (`#data`)

**Dataset card.**
- "Indonesian Food Recipes" on Kaggle, by Canggih P Wibowo, collected from Cookpad. It has 8 category files.

**Cleaning funnel.**
- 15.641 → −649 URL duplikat → −46 tanpa judul → −262 terlalu tipis (< 3 bahan atau < 2 langkah) → **14.684**.
- Data: `stats.cleaning`.

**Category bar chart.**
- Eight bars of ≈ 1.900 each, from `stats.recipes_per_category_label`.
- Note: "615 resep masuk lebih dari satu kategori."

**Nutrition coverage.**
- 175 bahan pangan TKPI.
- A confidence stacked bar: Tinggi 10.079 · Sedang 4.303 · Rendah 302.
- Energy per portion: p5 102 · median 241 · p95 544 kkal.

**"Keterbatasan" (honest list).**
- Resep didominasi lauk berprotein. Sayur, sarapan, kue, dan minuman masih sedikit atau belum ada.
- Loves mencerminkan popularitas di Cookpad saat data diambil, bukan kualitas resep.
- Gizi adalah perkiraan. Takaran samar seperti "secukupnya" memakai asumsi, dan jumlah porsi diestimasi.
- Evaluasi memakai query buatan sendiri dengan label dari judul resep.
- Asisten AI bisa salah. Guardrails membatasi topik, tapi tidak menjamin jawaban selalu benar.

### 5.13 Yang lagi dimasak (`#roadmap`)

Cards labeled "Rencana". None of these exist yet; never present them as available.

- Estimasi biaya per resep dari harga pangan harian (Bapanas/PIHPS) → mode hemat.
- Kulkas virtual: simpan bahan dan prioritaskan yang hampir kedaluwarsa (anti-mubazir).
- Rencana menu mingguan otomatis (optimasi bahan dan gizi).
- Pencarian semantik (embedding) untuk permintaan seperti "yang pedas dan berkuah".
- Tuning bobot α dengan set evaluasi yang lebih besar.
- Dataset lebih luas: sayur, sarapan, menu vegetarian.

### 5.14 Di balik kompor (`#tim`) and footer

**Team cards.** Placeholders only: `[Nama anggota]` · `[Peran]`. Do not invent names.

**Project line:** "Proyek AOL mata kuliah Artificial Intelligence · `[Nama kampus]` · `[Semester/Tahun]`".

**Credits.**
- Data: Kaggle (Indonesian Food Recipes, sumber Cookpad) and TKPI Kemenkes (via panganku.org).
- Tech: Python, pandas, scikit-learn, RapidFuzz, Streamlit, Google Gemini API.

**Links (placeholders):** `[Link aplikasi]` · `[Link repo GitHub]`.

**Disclaimer:** "Recipify adalah proyek mahasiswa dan tidak berafiliasi dengan Cookpad, Kaggle, Google, atau Kementerian Kesehatan RI."

**Footer:**
- the wordmark;
- the one-liner "Masak dari bahan yang ada.";
- the section links;
- the credits again, in small text.

## 6. In-browser engine (must reproduce the real engine)

Implement these as small, testable modules that read Appendix B. Each one ports the real Python code.

### 6.1 `normalizeIngredient(raw)`

Port of `normalize_ingredient`. Also return the intermediate string after each step, for the trace table in §5.10.

1. If the input is empty, or its trimmed text ends with `:`, return null.
2. Lowercase, apply `normalize('NFKD')`, then delete every non-ASCII character. This removes emoji and "½".
3. Replace `/\([^)]*\)|\[[^\]]*\]|\([^)]*$/g` with a space.
4. Replace any whole-word phrase from `normalizer.unit_phrases` with a space.
5. Cut from the first whole word in `normalizer.clause_breakers` to the end of the string. For example, "minyak untuk menggoreng" → "minyak".
6. Replace `/\d+(?:[.,\/]\d+)?/g` with a space, then replace `/[^a-z\s]/g` with a space.
7. Split on whitespace. Drop tokens that have length ≤ 1, are in `normalizer.units`, or are in `normalizer.stopwords`. If nothing is left, return null.
8. Join the tokens with spaces. Then repeat the following up to 3 times, stopping early when the string stops changing:
   1. Replace whole-word matches of the `normalizer.slang` keys with their values. Use one regex alternation with keys sorted longest first.
   2. For each `word → prefix` in `normalizer.prefix_rules`, replace `(?<!prefix )\bword\b` with `prefix word`. For example, "bombay" → "bawang bombay" and "lele" → "ikan lele".
   3. Replace `/\bkecap\b(?!\s+(?:manis|asin|ikan|inggris|asam)\b)/` with "kecap manis".
   4. Collapse spaces and trim.
9. If the whole string is a key in `normalizer.exact_only`, replace it. For example, "sapi" → "daging sapi".
10. Remove repeated words, keeping the first occurrence, and keep at most `normalizer.max_words` (3) words.
11. If the result is empty, or is in `normalizer.drop_phrases` or `normalizer.fragment_words`, return null.

### 6.2 `recognize(text)`

Port of `explain_user_input`. It returns `{input, result, method}` for each item.

1. Split the text on `/[,;\n]/`, trim each item, and skip empty ones.
2. Set `normalized = normalizeIngredient(item)`. If it is null, the method is `unknown` and the result is null.
3. The vocabulary is `V = keys(idf) ∪ engine.pantry_staples`.
4. If `normalized ∈ V`:
   - the result is `normalized`;
   - the method is `exact` when `normalized === item.toLowerCase()`, otherwise `normalized`.
5. Otherwise run a fuzzy match against V, sorted alphabetically.
   - Score each candidate with `ratio(a, b) = 200 × LCS(a, b) / (|a| + |b|)`, where LCS is the length of the longest common character subsequence. This equals RapidFuzz `fuzz.ratio`.
   - Take the highest score; on a tie, take the first alphabetically.
   - If the score is ≥ 85, the method is `fuzzy`.
   - Otherwise the method is `unknown` and the result is `normalized`. Unknown items still take part in coverage matching.
6. Skip any item whose result has already been seen.
7. For display, show results that are in `engine.pantry_staples` with the method `pantry`.

### 6.3 `recommend(items, alpha = 0.6, k = 5)`

Port of `Recommender.recommend`.

```
userMain = unique non-null results that are not pantry staples
if userMain is empty → show the "only pantry" state
qTerms = userMain ∩ keys(idf)
normQ = sqrt(Σ idf[t]²) over qTerms

matches(u, m) = u === m || m.startsWith(u + " ") || u.startsWith(m + " ")

for each recipe r in recipes:
  main = r.main
  if main.length < 3: skip
  owned = [m in main | some u in userMain with matches(u, m)]
  if owned is empty: skip
  coverage = owned.length / main.length
  normR = sqrt(Σ idf[m]²) over main
  cosine = (normQ > 0) ? Σ idf[t]² over (qTerms ∩ main, exact string match) / (normQ × normR) : 0
  score = alpha × coverage + (1 − alpha) × cosine
  missing = main − owned, sorted by idf descending (stable)

sort: score desc
      (scores closer than 1e-9 count as equal)
      → loves desc → id asc
take the top k
```

**Self-check (dev only).**
- For each preset in `presets.ingredients`, `recognize(input)` must equal `parsed`.
- `recommend` must reproduce `expected_top5` exactly: the same ids, in the same order, with scores matching to 3 decimals.

### 6.4 `searchByName(query, k = 5)`

**Normalize the query:**
1. Lowercase, NFKD, ASCII only.
2. Keep only `a–z` and spaces, then collapse the spaces.
3. Replace whole words or phrases from `normalizer.title_slang`, longest first.

**Preset path.** If the normalized query equals a preset's `normalized`, render that preset's `expected_top5` with its exact numbers. Keep the given order: the real engine sorts by score rounded to 2 decimals, then by loves. That is why a 0,934 can appear below a 0,933.

**Otherwise, approximate over the sample titles** and label the results "perkiraan (demo)":
- Compute `s = 0.7 × cosChar + 0.3 × wordCoverage`.
  - `cosChar` is the cosine between character 3–5-gram count vectors, built per word padded with one space on each side (like scikit-learn `char_wb`).
  - `wordCoverage` is the share of query words found in the normalized title. A word counts when it matches exactly, or, for words of ≥ 4 letters, when `ratio` ≥ 85.
- Keep results with `s ≥ 0.35`. Sort by `s` rounded to 2 decimals, descending, then by loves, descending.

### 6.5 Nutrition math

- `perServing = total / servings`
- `%ALG = perServing / daily_values_alg_bpom[key] × 100`
- Do not recompute `confidence`; use the value from the data.

### 6.6 α playground

1. For each candidate in `alpha_playground.candidates`, compute `score = α × coverage + (1 − α) × cosine`.
2. Sort with the same rule as §6.3. Take loves from `recipes`.
3. Take the top 5.

Allow only α ∈ {0; 0,1; …; 1}. At each of those values, the top 5 must equal `expected_top5_by_alpha[α.toFixed(1)]`; add a dev self-check for this.

## 7. Content rules

- **Never invent data.** That means no testimonials, user counts, ratings, "dipercaya oleh" rows, awards or press logos. Every number comes from Appendix B or this brief.
- **Small test sets.** The name-search numbers come from a small, self-made test set. Always show that caveat right next to them, and never write "akurat 100%".
- **No third-party logos.** Do not use the logos of Cookpad, Kaggle, Kemenkes, Google/Gemini or any university. Mention them in text, for attribution only.
- **Recipe content.**
  - Recipe titles, ingredient lines and Loves come from the dataset. Show them as they are, including emoji and informal spelling.
  - Cooking steps come only from `cook_steps_demo`, which is original demo text written for this website. Do not write or fetch any other recipe steps.
- **Out of scope.** No login, pricing, newsletter pop-ups, cookie banners or tracking scripts, and no fake "download the app" buttons.
- **Voice.**
  - Use friendly casual Indonesian and short sentences, with a pinch of humor about anak kos life.
  - Explain technical terms the first time they appear, e.g. "TF-IDF (bobot untuk bahan yang jarang muncul)".

## 8. Interaction and motion details

- **Chips.** Adding a chip scales it from 0.8 to 1 with a spring. Removing one shrinks it and fades it out.
- **Normalization.** The morph from raw text to canonical name takes about 300 ms, then the method badge fades in.
- **Results.**
  - Cards stagger in 60 ms apart.
  - Score rings draw from 0.
  - Re-ordering uses FLIP.
  - Hovering a card lifts it 2px.
- **Nutrition.** Bars grow and numbers tween when servings change.
- **Pipeline.** A scroll-linked progress line fills the pipeline. Each station animates in once, the first time it appears.
- **Charts.** They animate once, on first view, and include direct labels; avoid legends where you can.
- **Cook Mode.** Steps slide horizontally between each other, and focus stays inside the overlay while it is open.
- **Reduced motion.** With `prefers-reduced-motion`, use simple fades only.

## 9. Responsive and accessibility

**Layout.**
- Breakpoints: 360 / 768 / 1024 / 1440. Build mobile-first.
- On mobile:
  - the demo panels stack;
  - the drawer becomes a bottom sheet;
  - the pipeline becomes an accordion.
- The page must still look good at 1280×720 with 125–150% browser zoom, for the projector.

**Accessibility, to WCAG 2.2 AA.**
- Structure:
  - `<html lang="id">`, a skip link, landmarks and a correct heading order;
  - visible focus states, as defined in §4.
- Chips input:
  - use the ARIA combobox + listbox pattern for autocomplete;
  - Enter or comma adds a chip, Backspace removes one, and the arrow keys move through suggestions;
  - each chip's remove button has an `aria-label` such as "Hapus bawang putih".
- The results region is `aria-live="polite"` and announces, e.g., "5 resep ditemukan".
- Never rely on color alone. "Punya" chips get a ✓ icon plus text, and "kurang" chips get a + icon plus text.
- Every chart has a text summary or a visually hidden data table.
- Touch targets are at least 44×44px.

## 10. Technical requirements

**Architecture.**
- A single-page app with no backend and no runtime API calls. There is no live LLM; the assistant uses Appendix A.
- Embed Appendix B as a local JSON module.
- Preferred stack: React + TypeScript + Tailwind CSS. If your environment is built around another stack, use that, but keep everything client-side.

**Libraries.**
- Charts: hand-built SVG or one lightweight chart library.
- Icons: Lucide.
- Fonts: Google Fonts with `font-display: swap`.

**Suggested structure.**
- `data/recipify-demo.json`
- `lib/normalize.ts`, `lib/engine.ts`, `lib/titleSearch.ts`, `lib/nutrition.ts`
- one component per section
- the dev self-checks from §6

**Performance.**
- LCP under 2,5 s.
- Lazy-render charts below the fold.
- No heavy 3D or video.

**Meta.**
- Title: "Recipify · Masak dari bahan yang ada"
- An Indonesian meta description.
- An Open Graph image designed in the new style.
- A favicon made from the chili-"i" glyph.

## 11. Acceptance checklist

- [ ] **Preset "udang, bawang putih, mentega"** shows:
  - #1 "Butter Garlic Prawn (Udang saus mentega) Non MSG" at "Cocok 100%";
  - then three "udang … mentega" recipes at 81%, each missing "bawang bombay".
- [ ] **Preset "telur, nasi, kecap, baput"** shows "kecap → kecap manis" and "baput → bawang putih", with #1 "Nasi Goreng Kecap & daging goreng" at 79%.
- [ ] **Name mode, "nasi gorng"** shows #1 "Nasi goreng" at "Mirip 82%". The comparison widget says plain search finds 0 results.
- [ ] **α playground:**
  - at α = 0,6, #1 is "Ayam Goreng Rumahan + tips";
  - at α = 0,1, #1 is "Ayam Opor Bumbu Kuning".
- [ ] **Ayam geprek nutrition:**
  - default 2 porsi → ≈ 447 kkal and ≈ 22 g protein per porsi;
  - 4 porsi → ≈ 224 kkal.
- [ ] **Cook Mode** works fully from the keyboard. Quick questions answer from Appendix A, and the off-topic question gets a polite refusal.
- [ ] **All dev self-checks from §6 pass.**
- [ ] **Numbers** are formatted for id-ID everywhere, and no invented statistics or logos appear.
- [ ] **Layout** works at 360px wide; Lighthouse accessibility is ≥ 95, with no console errors.

---

## Appendix A — Scripted assistant answers (demo only)

These are written in the style of the real assistant: at most 4 sentences, casual, with safety notes. Keys are recipe ids; `any` applies to every recipe.

```json
{
  "1783": [
    {"q": "Gimana tahu ayamnya udah matang?", "a": "Tusuk bagian paling tebal pakai garpu: kalau cairannya bening dan dagingnya sudah nggak merah muda, berarti matang. Kalau punya termometer masak, suhu bagian dalamnya minimal 74°C. Pakai api sedang supaya luarnya nggak gosong duluan sebelum dalamnya matang. Ayam wajib matang sempurna, ya!"},
    {"q": "Tepung serbagunanya habis, pakai apa?", "a": "Bisa pakai tepung terigu biasa yang dibumbui garam dan bawang putih halus. Tambahkan 1–2 sdm tepung beras atau maizena supaya lebih kriuk. Balur tipis dan rata, lalu langsung goreng."},
    {"q": "Berapa kalori per porsinya?", "a": "Perkiraannya sekitar 447 kkal dan 22 g protein per porsi kalau resep ini dibagi 2 porsi. Angka ini estimasi dari TKPI Kemenkes, bukan angka pasti. Minyak yang terserap saat menggoreng bisa bikin kalorinya naik."},
    {"q": "Pedesnya bisa dikurangin nggak?", "a": "Bisa banget! Kurangi cabai rawitnya jadi 2–3 buah, atau buang bijinya sebelum diulek. Mau tetap merah tapi lebih kalem? Campur dengan cabai merah besar."}
  ],
  "5312": [
    {"q": "Harus pakai nasi semalam?", "a": "Nggak wajib, tapi nasi dingin lebih pera, jadi nggak lembek dan nggak menggumpal waktu digoreng. Kalau pakai nasi baru, angin-anginkan dulu di piring lebar 10–15 menit. Nasi sisa simpan di kulkas, jangan dibiarkan seharian di suhu ruang."},
    {"q": "Daging kambingnya bisa diganti?", "a": "Bisa pakai daging sapi atau ayam dengan cara yang sama: bumbui lada dan garam, lalu goreng sampai matang. Potong kecil supaya matangnya merata. Pastikan dagingnya matang sempurna sebelum disajikan."},
    {"q": "Kok nasinya jadi lembek?", "a": "Biasanya karena apinya kurang besar atau kecapnya dituang terlalu banyak sekaligus. Pakai api besar, aduk terus, dan tuang kecap sedikit-sedikit. Jangan menggoreng terlalu banyak nasi sekaligus di wajan kecil."}
  ],
  "12714": [
    {"q": "Tempenya perlu digoreng dulu?", "a": "Sebaiknya iya: goreng sebentar sampai kuning keemasan supaya renyah dan nggak hancur waktu ditumis. Mau hemat minyak? Tempe bisa langsung ditumis, tapi potong lebih kecil dan masak sedikit lebih lama."},
    {"q": "Kecap manisnya habis, ganti apa?", "a": "Pakai kecap asin plus sedikit gula merah supaya tetap manis gurih. Nggak ada gula merah? Gula pasir juga bisa. Tambahkan sedikit-sedikit sambil dicicipi."}
  ],
  "14595": [
    {"q": "Udangnya kapan dianggap matang?", "a": "Udang matang kalau warnanya jadi oranye kemerahan, dagingnya putih dan nggak bening lagi, dan bentuknya melengkung seperti huruf C. Biasanya cukup 2–3 menit; kelamaan bikin udang alot. Ingat, udang termasuk pemicu alergi yang umum."},
    {"q": "Nggak punya mentega, gimana?", "a": "Margarin paling mirip hasilnya. Kalau nggak ada juga, pakai minyak goreng dan tambah sedikit bawang putih supaya tetap harum, walau aroma butter-nya berkurang."}
  ],
  "any": [
    {"q": "Rekomendasi film buat nemenin masak dong", "a": "Hehe, aku cuma bisa bantu urusan masak, ya 🙏 Yuk lanjut ke langkah berikutnya. Kalau ada yang bikin bingung di resep ini, tanya aja!"}
  ],
  "fallback": "Di demo ini aku cuma bisa jawab pertanyaan contoh di atas. Di aplikasi Recipify, kamu bisa tanya bebas soal resep ini dan jawabannya dibuat langsung oleh AI."
}
```

## Appendix B — Demo data (real outputs of the Recipify engine)

These are exact outputs of the real Python engine, which runs over all 14.684 recipes. Do not change any value. Keys:

| Key | Contents |
|---|---|
| `engine` | weights and rules |
| `stats` | dataset and nutrition statistics, for hero, data section and charts |
| `evaluation` | all metrics for §5.11 |
| `presets.ingredients` | each preset's input, how each item was recognized (`parsed`), and the true top 5 with score/coverage/cosine/owned/missing |
| `presets.name` | each preset's query, its normalized form, the true top 5, and plain substring search results over all 14.684 titles |
| `alpha_playground` | candidates with exact coverage/cosine, plus the true top 5 at every α step |
| `cook_mode_recipe_ids`, `cook_steps_demo` | the 4 recipes that have Cook Mode, with original demo steps |
| `recipes` | 36 sample recipes: `id`, `title`, `category[]`, `loves`, `main[]`, `n_steps`, `nutrition {servings, confidence, found_in_tkpi, clear_quantity, total{…}}` |
| `substitutions` | missing ingredient → substitutes, most recommended first |
| `normalization_examples`, `idf_examples` | real examples for the AI section |
| `idf` | ingredient → IDF weight; also the demo vocabulary |
| `normalizer` | every dictionary needed by §6.1–6.4 |
| `nutrition_reference`, `quantity_parser` | daily values, unit and piece weights, TKPI values per 100 g, parser examples |

More detail on some fields:

- In `recipes`, `main[]` holds the normalized main ingredients (pantry staples excluded), and `n_steps` is the number of steps in the full app.
- The cook recipes also have `ingredients_raw` and `nutrition.items` (per-ingredient grams, kkal and the matched TKPI food).

```json
{
  "about": "Real outputs of the Recipify Python engine (14,684 recipes). Numbers are exact; do not change them.",
  "engine": {
    "alpha": 0.6,
    "beta": 0.4,
    "top_k": 10,
    "min_main_ingredients": 3,
    "fuzzy_threshold": 85,
    "title_char_weight": 0.7,
    "title_word_weight": 0.3,
    "title_min_score": 0.35,
    "pantry_staples": ["air", "es batu", "garam", "gula", "lada", "merica", "minyak", "minyak goreng", "penyedap"]
  },
  "stats": {
    "cleaning": {
      "rows_initial": 15641, "duplicates_removed": 649, "notitle_removed": 46, "thin_removed": 262, "rows_final": 14684
    },
    "cleaning_rules": {"thin_means": "fewer than 3 valid ingredients or fewer than 2 steps"},
    "unique_ingredients_after_normalization": 10256,
    "tfidf_features": 10248,
    "recipes_per_category_label": {
      "tempe": 1953, "tahu": 1952, "udang": 1949, "sapi": 1920, "ikan": 1909, "telur": 1902,
      "ayam": 1878, "kambing": 1857
    },
    "multi_category_recipes": 615,
    "nutrition": {
      "tkpi_foods_used": 175,
      "mean_share_of_ingredients_found_in_tkpi": 0.916,
      "mean_share_with_clear_quantity": 0.649,
      "confidence_counts": {"tinggi": 10079, "sedang": 4303, "rendah": 302},
      "kcal_per_serving_median": 241,
      "kcal_per_serving_p5": 102,
      "kcal_per_serving_p95": 544
    }
  },
  "evaluation": {
    "ingredient_search": {
      "k": 10,
      "alpha": 0.6,
      "cases": [
        {"input": "telur, nasi, kecap, bawang putih", "relevant_keywords": ["nasi goreng", "nasgor", "nas gor", "fried rice"], "hits_at_10": 7, "precision_at_10": 0.7, "recall_at_10": 0.036, "top1": "Nasi Goreng Kecap & daging goreng"},
        {"input": "tempe, kecap, cabai", "relevant_keywords": ["orek tempe", "tempe kecap", "oseng tempe", "tumis tempe"], "hits_at_10": 8, "precision_at_10": 0.8, "recall_at_10": 0.014, "top1": "Tumis tempe pedas manis ala anak kost 😆"},
        {"input": "udang, bawang putih, mentega", "relevant_keywords": ["udang mentega", "butter prawn", "garlic prawn", "udang bawang putih"], "hits_at_10": 7, "precision_at_10": 0.7, "recall_at_10": 0.086, "top1": "Butter Garlic Prawn (Udang saus mentega) Non MSG"},
        {"input": "tahu, telur, daun bawang", "relevant_keywords": ["tahu telur"], "hits_at_10": 3, "precision_at_10": 0.3, "recall_at_10": 0.01, "top1": "Perkedel Tahu Praktis"},
        {"input": "ayam, kecap, bawang putih, bawang merah", "relevant_keywords": ["ayam kecap", "semur ayam"], "hits_at_10": 5, "precision_at_10": 0.5, "recall_at_10": 0.031, "top1": "Ayam kecap"},
        {"input": "daging sapi, kecap, bawang merah, pala", "relevant_keywords": ["semur"], "hits_at_10": 2, "precision_at_10": 0.2, "recall_at_10": 0.009, "top1": "Semur Daging Sapi a la Ibu"},
        {"input": "ayam, santan, kunyit, serai", "relevant_keywords": ["opor", "kari", "kare", "gulai"], "hits_at_10": 3, "precision_at_10": 0.3, "recall_at_10": 0.006, "top1": "Ayam Goreng Rumahan + tips"},
        {"input": "daging kambing, kecap, bawang merah, merica", "relevant_keywords": ["sate", "tongseng"], "hits_at_10": 5, "precision_at_10": 0.5, "recall_at_10": 0.006, "top1": "Sate kambing teflon"},
        {"input": "ikan, kunyit, cabai, tomat, bawang merah", "relevant_keywords": ["kuning", "pesmol", "woku"], "hits_at_10": 0, "precision_at_10": 0.0, "recall_at_10": 0.0, "top1": "Ikan tahu cabe hijau"},
        {"input": "tahu, tepung terigu, bawang putih", "relevant_keywords": ["tahu crispy", "tahu krispi", "tahu goreng tepung", "tahu tepung", "tahu walik"], "hits_at_10": 3, "precision_at_10": 0.3, "recall_at_10": 0.033, "top1": "Bola Bola Tahu"}
      ],
      "mean_precision_at_10": 0.43,
      "mean_recall_at_10": 0.023,
      "hit_rate_at_10": 0.9
    },
    "alpha_sweep_on_test_cases": [
      {"alpha": 0.0, "mean_precision_at_10": 0.46, "hit_rate_at_10": 0.9},
      {"alpha": 0.1, "mean_precision_at_10": 0.47, "hit_rate_at_10": 0.9},
      {"alpha": 0.2, "mean_precision_at_10": 0.46, "hit_rate_at_10": 0.9},
      {"alpha": 0.3, "mean_precision_at_10": 0.46, "hit_rate_at_10": 0.9},
      {"alpha": 0.4, "mean_precision_at_10": 0.46, "hit_rate_at_10": 0.9},
      {"alpha": 0.5, "mean_precision_at_10": 0.44, "hit_rate_at_10": 0.9},
      {"alpha": 0.6, "mean_precision_at_10": 0.43, "hit_rate_at_10": 0.9},
      {"alpha": 0.7, "mean_precision_at_10": 0.43, "hit_rate_at_10": 0.9},
      {"alpha": 0.8, "mean_precision_at_10": 0.35, "hit_rate_at_10": 0.9},
      {"alpha": 0.9, "mean_precision_at_10": 0.33, "hit_rate_at_10": 0.9},
      {"alpha": 1.0, "mean_precision_at_10": 0.29, "hit_rate_at_10": 0.8}
    ],
    "name_search_vs_baseline": {
      "normal": {
        "recipify": {"n": 10, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0},
        "baseline": {"n": 10, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0}
      },
      "slang": {
        "recipify": {"n": 5, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0},
        "baseline": {"n": 5, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0}
      },
      "typo": {
        "recipify": {"n": 5, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0},
        "baseline": {"n": 5, "precision_at_10": 0.2, "mrr": 0.2, "hit_rate_at_10": 0.2}
      },
      "all": {
        "recipify": {"n": 20, "precision_at_10": 1.0, "mrr": 1.0, "hit_rate_at_10": 1.0},
        "baseline": {"n": 20, "precision_at_10": 0.8, "mrr": 0.8, "hit_rate_at_10": 0.8}
      }
    }
  },
  "presets": {
    "ingredients": [
      {"label": "telur, nasi, kecap", "input": "telur, nasi, kecap, baput", "parsed": [{"input": "telur", "result": "telur", "method": "exact"}, {"input": "nasi", "result": "nasi", "method": "exact"}, {"input": "kecap", "result": "kecap manis", "method": "normalized"}, {"input": "baput", "result": "bawang putih", "method": "normalized"}], "expected_top5": [{"id": 5312, "score": 0.791, "coverage": 0.75, "cosine": 0.852, "owned": ["nasi", "telur", "kecap manis"], "missing": ["daging kambing"]}, {"id": 10680, "score": 0.732, "coverage": 0.667, "cosine": 0.83, "owned": ["telur", "nasi"], "missing": ["daun bawang"]}, {"id": 4659, "score": 0.664, "coverage": 0.6, "cosine": 0.761, "owned": ["nasi", "bawang putih", "kecap manis"], "missing": ["daging kambing", "bawang merah"]}, {"id": 10477, "score": 0.64, "coverage": 0.75, "cosine": 0.474, "owned": ["telur", "bawang putih", "kecap manis"], "missing": ["cabai merah"]}, {"id": 9736, "score": 0.619, "coverage": 0.6, "cosine": 0.648, "owned": ["bawang putih", "nasi", "telur"], "missing": ["keju", "bawang bombay"]}]},
      {"label": "tempe, kecap, cabai", "input": "tempe, kecap, cabe", "parsed": [{"input": "tempe", "result": "tempe", "method": "exact"}, {"input": "kecap", "result": "kecap manis", "method": "normalized"}, {"input": "cabe", "result": "cabai", "method": "normalized"}], "expected_top5": [{"id": 12714, "score": 0.738, "coverage": 0.6, "cosine": 0.945, "owned": ["tempe", "cabai", "kecap manis"], "missing": ["bawang merah", "bawang putih"]}, {"id": 11808, "score": 0.738, "coverage": 0.6, "cosine": 0.945, "owned": ["tempe", "cabai", "kecap manis"], "missing": ["bawang merah", "bawang putih"]}, {"id": 12569, "score": 0.676, "coverage": 0.75, "cosine": 0.564, "owned": ["tempe", "cabai merah", "kecap manis"], "missing": ["bawang merah"]}, {"id": 12500, "score": 0.667, "coverage": 0.8, "cosine": 0.467, "owned": ["tempe", "cabai", "cabai aida", "kecap manis"], "missing": ["tahu"]}, {"id": 11526, "score": 0.646, "coverage": 0.5, "cosine": 0.864, "owned": ["tempe", "kecap manis", "cabai"], "missing": ["daun salam", "bawang merah", "bawang putih"]}]},
      {"label": "udang, bawang putih, mentega", "input": "udang, bawang putih, mentega", "parsed": [{"input": "udang", "result": "udang", "method": "exact"}, {"input": "bawang putih", "result": "bawang putih", "method": "exact"}, {"input": "mentega", "result": "mentega", "method": "exact"}], "expected_top5": [{"id": 14595, "score": 1.0, "coverage": 1.0, "cosine": 1.0, "owned": ["udang", "bawang putih", "mentega"], "missing": []}, {"id": 13908, "score": 0.807, "coverage": 0.75, "cosine": 0.892, "owned": ["udang", "bawang putih", "mentega"], "missing": ["bawang bombay"]}, {"id": 13440, "score": 0.807, "coverage": 0.75, "cosine": 0.892, "owned": ["udang", "bawang putih", "mentega"], "missing": ["bawang bombay"]}, {"id": 13546, "score": 0.807, "coverage": 0.75, "cosine": 0.892, "owned": ["udang", "mentega", "bawang putih"], "missing": ["bawang bombay"]}, {"id": 14587, "score": 0.755, "coverage": 0.667, "cosine": 0.887, "owned": ["udang", "mentega"], "missing": ["jahe"]}]}
    ],
    "name": [
      {"query": "nasgor", "normalized": "nasi goreng", "expected_top5": [{"id": 5614, "score": 1.0, "cosine": 1.0, "coverage": 1.0}, {"id": 6348, "score": 0.933, "cosine": 0.904, "coverage": 1.0}, {"id": 6988, "score": 0.933, "cosine": 0.904, "coverage": 1.0}, {"id": 8171, "score": 0.934, "cosine": 0.905, "coverage": 1.0}, {"id": 6457, "score": 0.933, "cosine": 0.904, "coverage": 1.0}], "plain_substring_search": {"total_matches": 16, "top3_titles": ["Nasgor Telur ala restoran.", "Nasgor Kambing sisa Gulai", "Nasgor Batori (Bayam,Telor,Teri)"]}},
      {"query": "ayam geprek", "normalized": "ayam geprek", "expected_top5": [{"id": 1783, "score": 1.0, "cosine": 1.0, "coverage": 1.0}, {"id": 1363, "score": 1.0, "cosine": 1.0, "coverage": 1.0}, {"id": 766, "score": 1.0, "cosine": 1.0, "coverage": 1.0}, {"id": 1560, "score": 1.0, "cosine": 1.0, "coverage": 1.0}, {"id": 3, "score": 1.0, "cosine": 1.0, "coverage": 1.0}], "plain_substring_search": {"total_matches": 85, "top3_titles": ["Ayam geprek bensu kw endess", "Ayam Geprek Sambal Korek", "Ayam geprek super pedas ala bensu"]}},
      {"query": "nasi gorng", "normalized": "nasi gorng", "expected_top5": [{"id": 5614, "score": 0.82, "cosine": 0.743, "coverage": 1.0}, {"id": 6348, "score": 0.77, "cosine": 0.672, "coverage": 1.0}, {"id": 6988, "score": 0.77, "cosine": 0.672, "coverage": 1.0}, {"id": 8171, "score": 0.771, "cosine": 0.673, "coverage": 1.0}, {"id": 6457, "score": 0.77, "cosine": 0.672, "coverage": 1.0}], "plain_substring_search": {"total_matches": 0, "top3_titles": []}}
    ]
  },
  "alpha_playground": {
    "query": "ayam, santan, kunyit, serai",
    "user_main": ["ayam", "santan", "kunyit", "serai"],
    "relevant_if_title_has": ["opor", "kari", "kare", "gulai"],
    "default_alpha": 0.6,
    "candidates": [
      {"id": 65, "coverage": 0.5, "cosine": 0.092532697, "owned": ["ayam broiler", "kunyit"], "relevant": false},
      {"id": 129, "coverage": 0.4, "cosine": 0.727292254, "owned": ["ayam", "santan", "serai", "kunyit"], "relevant": true},
      {"id": 241, "coverage": 0.363636364, "cosine": 0.698466684, "owned": ["ayam", "santan", "serai", "kunyit"], "relevant": true},
      {"id": 581, "coverage": 0.4, "cosine": 0.731860486, "owned": ["ayam", "kunyit", "serai", "santan"], "relevant": true},
      {"id": 656, "coverage": 0.666666667, "cosine": 0.648982963, "owned": ["ayam", "kunyit"], "relevant": false},
      {"id": 874, "coverage": 0.333333333, "cosine": 0.682976582, "owned": ["ayam", "santan", "serai", "kunyit"], "relevant": false},
      {"id": 1054, "coverage": 0.428571429, "cosine": 0.621125787, "owned": ["ayam", "kunyit", "serai"], "relevant": false},
      {"id": 1236, "coverage": 0.5, "cosine": 0.636225727, "owned": ["ayam", "serai", "kunyit"], "relevant": false},
      {"id": 1675, "coverage": 0.666666667, "cosine": 0.648982963, "owned": ["ayam", "kunyit"], "relevant": false},
      {"id": 4459, "coverage": 0.5, "cosine": 0.296412186, "owned": ["santan", "serai"], "relevant": false},
      {"id": 10361, "coverage": 0.333333333, "cosine": 0.670883973, "owned": ["ayam", "kunyit", "serai", "santan"], "relevant": true}
    ],
    "expected_top5_by_alpha": {
      "0.0": [581, 129, 241, 874, 10361],
      "0.1": [581, 129, 241, 1675, 656],
      "0.2": [581, 129, 1675, 656, 241],
      "0.3": [1675, 656, 581, 129, 241],
      "0.4": [1675, 656, 581, 129, 1236],
      "0.5": [1675, 656, 1236, 581, 129],
      "0.6": [1675, 656, 1236, 581, 129],
      "0.7": [1675, 656, 1236, 581, 129],
      "0.8": [1675, 656, 1236, 1054, 581],
      "0.9": [1675, 656, 1236, 4459, 65],
      "1.0": [1675, 656, 1236, 4459, 65]
    }
  },
  "cook_mode_recipe_ids": [5312, 12714, 14595, 1783],
  "cook_steps_demo": {
    "1783": [
      "Haluskan bawang putih, kunyit, dan sedikit garam. Lumuri ayam dengan bumbu ini, diamkan 15 menit, lalu balur dengan tepung serbaguna sampai rata.", "Panaskan minyak yang cukup banyak dengan api sedang. Goreng ayam sampai kuning keemasan dan matang sampai ke dalam, kira-kira 12-15 menit. Angkat dan tiriskan.", "Ulek kasar cabai rawit dengan sejumput garam dan sedikit minyak panas. Letakkan ayam di atas sambal, tekan dengan ulekan sampai sambal menempel, lalu sajikan dengan nasi hangat."
    ],
    "5312": [
      "Potong kecil daging kambing, bumbui dengan lada dan garam, lalu goreng dalam minyak panas sampai kecokelatan dan matang. Angkat dan tiriskan.", "Lelehkan margarin di wajan. Masukkan telur, orak-arik sebentar, lalu masukkan nasi bersama garam dan lada putih. Aduk rata dengan api besar.", "Tuang kecap manis, aduk sampai warnanya rata dan nasi sedikit kering. Sajikan nasi goreng dengan daging goreng di atasnya."
    ],
    "12714": [
      "Potong tempe bentuk dadu kecil, lalu goreng sebentar sampai kuning keemasan. Tiriskan.", "Iris tipis bawang merah, bawang putih, dan cabai.", "Tumis bawang merah dan bawang putih dengan sedikit minyak sampai harum.", "Masukkan irisan cabai, aduk sampai layu.", "Masukkan tempe, tambahkan kecap manis dan sedikit garam, lalu aduk rata.", "Masak sebentar sampai bumbu meresap, cicipi, lalu sajikan."
    ],
    "14595": [
      "Bersihkan udang, buang kepala dan kotoran di punggungnya, lalu tiriskan.", "Cincang halus bawang putih.", "Lelehkan mentega di wajan dengan api sedang.", "Tumis bawang putih sampai harum, jangan sampai gosong.", "Masukkan udang dan sedikit garam. Masak 2-3 menit sampai udang berubah oranye dan melengkung.", "Angkat dan sajikan selagi hangat."
    ]
  },
  "recipes": [
    {
      "id": 3,
      "title": "Ayam Geprek",
      "category": ["ayam"],
      "loves": 10,
      "main": [
        "ayam", "tepung ayam serbaguna", "lalapan", "minyak panas", "sambal korek", "cabai rawit merah", "bawang putih"
      ],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "sedang",
        "found_in_tkpi": 0.89,
        "clear_quantity": 0.22,
        "total": {
          "energi_kkal": 1096.2, "protein_g": 50.5, "lemak_g": 78.2, "karbohidrat_g": 49.3, "serat_g": 1.7, "kalsium_mg": 61.5,
          "besi_mg": 5.3, "natrium_mg": 1578.3
        }
      }
    },
    {
      "id": 65,
      "title": "Ayam ukep bumbu sederhana",
      "category": ["ayam"],
      "loves": 0,
      "main": ["ayam broiler", "bawang putih", "peres ketumbar", "kunyit"],
      "n_steps": 6,
      "nutrition": {
        "servings": 7,
        "confidence": "sedang",
        "found_in_tkpi": 0.83,
        "clear_quantity": 0.5,
        "total": {
          "energi_kkal": 3047.9, "protein_g": 181.7, "lemak_g": 250.1, "karbohidrat_g": 14.4, "serat_g": 0.0, "kalsium_mg": 162.8,
          "besi_mg": 10.6, "natrium_mg": 2271.5
        }
      }
    },
    {
      "id": 129,
      "title": "Kare ayam 🐔",
      "category": ["ayam"],
      "loves": 6,
      "main": [
        "ayam", "santan", "daun jeruk", "serai", "bawang merah", "bawang putih", "kemiri", "ketumbar",
        "kunyit", "jahe"
      ],
      "n_steps": 5,
      "nutrition": {
        "servings": 5,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 1.0,
        "total": {
          "energi_kkal": 2585.6, "protein_g": 122.8, "lemak_g": 207.2, "karbohidrat_g": 58.9, "serat_g": 7.4, "kalsium_mg": 299.8,
          "besi_mg": 8.7, "natrium_mg": 1695.4
        }
      }
    },
    {
      "id": 241,
      "title": "Gulai Ayam",
      "category": ["ayam"],
      "loves": 6,
      "main": [
        "ayam", "santan", "daun jeruk", "serai", "lengkuas", "bawang merah", "bawang putih", "cabai merah",
        "jahe", "kunyit", "ketumbar"
      ],
      "n_steps": 4,
      "nutrition": {
        "servings": 8,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.93,
        "total": {
          "energi_kkal": 6513.9, "protein_g": 366.9, "lemak_g": 542.6, "karbohidrat_g": 36.1, "serat_g": 5.5, "kalsium_mg": 412.2,
          "besi_mg": 22.9, "natrium_mg": 3390.0
        }
      }
    },
    {
      "id": 581,
      "title": "Ayam Opor Bumbu Kuning",
      "category": ["ayam"],
      "loves": 11,
      "main": [
        "ayam", "bawang merah", "bawang putih", "jahe", "kunyit", "lengkuas", "serai", "kemiri",
        "daun jeruk", "santan"
      ],
      "n_steps": 4,
      "nutrition": {
        "servings": 6,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.77,
        "total": {
          "energi_kkal": 3775.3, "protein_g": 167.8, "lemak_g": 308.9, "karbohidrat_g": 87.4, "serat_g": 12.1, "kalsium_mg": 422.1,
          "besi_mg": 9.4, "natrium_mg": 2144.1
        }
      }
    },
    {
      "id": 656,
      "title": "Ayam goreng tanpa ungkep",
      "category": ["ayam"],
      "loves": 1,
      "main": ["ayam", "bawang putih", "kunyit"],
      "n_steps": 3,
      "nutrition": {
        "servings": 7,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.25,
        "total": {
          "energi_kkal": 2994.7, "protein_g": 180.5, "lemak_g": 250.1, "karbohidrat_g": 2.8, "serat_g": 0.0, "kalsium_mg": 149.9,
          "besi_mg": 10.2, "natrium_mg": 2257.6
        }
      }
    },
    {
      "id": 766,
      "title": "Ayam Geprek",
      "category": ["ayam"],
      "loves": 16,
      "main": [
        "ayam", "telur", "tepung terigu", "tepung maizena", "ketumbar", "bawang putih", "kunyit", "bumbu ayam",
        "sambal bawang", "cabai", "minyak panas"
      ],
      "n_steps": 6,
      "nutrition": {
        "servings": 6,
        "confidence": "sedang",
        "found_in_tkpi": 0.92,
        "clear_quantity": 0.46,
        "total": {
          "energi_kkal": 2106.1, "protein_g": 109.7, "lemak_g": 151.9, "karbohidrat_g": 69.9, "serat_g": 3.7, "kalsium_mg": 255.8,
          "besi_mg": 11.3, "natrium_mg": 2046.0
        }
      }
    },
    {
      "id": 874,
      "title": "Rendang Ayam",
      "category": ["ayam"],
      "loves": 2,
      "main": [
        "ayam", "kecap manis", "santan", "serai", "jahe", "lengkuas", "kunyit", "bawang merah",
        "bawang putih", "cabai rawit", "daun salam", "daun jeruk"
      ],
      "n_steps": 7,
      "nutrition": {
        "servings": 4,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.73,
        "total": {
          "energi_kkal": 1885.3, "protein_g": 96.6, "lemak_g": 147.1, "karbohidrat_g": 42.5, "serat_g": 8.1, "kalsium_mg": 179.5,
          "besi_mg": 7.2, "natrium_mg": 2109.0
        }
      }
    },
    {
      "id": 1054,
      "title": "Ayam Goreng Kremes",
      "category": ["ayam"],
      "loves": 12,
      "main": ["ayam", "bawang merah", "bawang putih", "lengkuas", "kunyit", "daun salam", "serai"],
      "n_steps": 6,
      "nutrition": {
        "servings": 4,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.5,
        "total": {
          "energi_kkal": 1108.3, "protein_g": 49.6, "lemak_g": 85.3, "karbohidrat_g": 28.9, "serat_g": 3.2, "kalsium_mg": 237.7,
          "besi_mg": 8.4, "natrium_mg": 1530.2
        }
      }
    },
    {
      "id": 1236,
      "title": "AYAM ungkep",
      "category": ["ayam"],
      "loves": 41,
      "main": ["ayam", "serai", "bawang putih", "ketumbar", "kunyit", "jahe"],
      "n_steps": 4,
      "nutrition": {
        "servings": 4,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 1.0,
        "total": {
          "energi_kkal": 1841.2, "protein_g": 109.5, "lemak_g": 151.0, "karbohidrat_g": 9.0, "serat_g": 1.7, "kalsium_mg": 132.4,
          "besi_mg": 7.4, "natrium_mg": 2993.0
        }
      }
    },
    {
      "id": 1363,
      "title": "Ayam Geprek",
      "category": ["ayam"],
      "loves": 16,
      "main": [
        "ayam", "tepung terigu", "air es", "cabai rawit merah", "bawang putih", "bawang merah", "kacang tanah", "sdth gula",
        "sdth merica", "sdth bawang putih", "sdth ketumbar", "sdth paprika", "sdth kunyit", "sdth cabai", "sdth kaldu"
      ],
      "n_steps": 9,
      "nutrition": {
        "servings": 5,
        "confidence": "sedang",
        "found_in_tkpi": 0.5,
        "clear_quantity": 0.5,
        "total": {
          "energi_kkal": 2400.9, "protein_g": 121.0, "lemak_g": 176.8, "karbohidrat_g": 83.4, "serat_g": 5.4, "kalsium_mg": 145.8,
          "besi_mg": 11.8, "natrium_mg": 5319.0
        }
      }
    },
    {
      "id": 1560,
      "title": "Ayam geprek",
      "category": ["ayam"],
      "loves": 11,
      "main": [
        "ayam", "tepung friedchicken", "bawang merah", "bawang putih", "cabai merah", "cabai rawit merah", "gula garam"
      ],
      "n_steps": 3,
      "nutrition": {
        "servings": 3,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.75,
        "total": {
          "energi_kkal": 1108.4, "protein_g": 50.8, "lemak_g": 78.2, "karbohidrat_g": 51.4, "serat_g": 2.4, "kalsium_mg": 73.2,
          "besi_mg": 5.3, "natrium_mg": 288.9
        }
      }
    },
    {
      "id": 1675,
      "title": "Ayam Goreng Rumahan + tips",
      "category": ["ayam"],
      "loves": 2,
      "main": ["ayam", "bawang putih", "kunyit"],
      "n_steps": 5,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.83,
        "total": {
          "energi_kkal": 895.9, "protein_g": 45.6, "lemak_g": 77.7, "karbohidrat_g": 3.4, "serat_g": 0.0, "kalsium_mg": 52.5,
          "besi_mg": 2.9, "natrium_mg": 2215.3
        }
      }
    },
    {
      "id": 1783,
      "title": "Ayam geprek",
      "category": ["ayam"],
      "loves": 36,
      "main": ["ayam", "bawang putih", "kunyit", "cabai rawit merah", "tepung serbaguna"],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.83,
        "total": {
          "energi_kkal": 894.9, "protein_g": 44.3, "lemak_g": 51.2, "karbohidrat_g": 67.1, "serat_g": 1.8, "kalsium_mg": 62.1,
          "besi_mg": 6.6, "natrium_mg": 1391.6
        },
        "items": [
          {"raw": "2 potong ayam", "name": "ayam", "grams": 200.0, "kcal": 596, "tkpi": "Ayam, daging, segar"},
          {"raw": "2 siung bawang putih", "name": "bawang putih", "grams": 10.0, "kcal": 11, "tkpi": "Bawang putih"},
          {"raw": "1 ruas jari kunyit", "name": "kunyit", "grams": 10.0, "kcal": 7, "tkpi": "Kunyit, segar"},
          {"raw": "6 cabe rawit merah", "name": "cabai rawit merah", "grams": 12.0, "kcal": 14, "tkpi": "Cabai rawit, segar"},
          {"raw": "1 bks tepung serbaguna", "name": "tepung serbaguna", "grams": 80.0, "kcal": 266, "tkpi": "Tepung terigu"},
          {"raw": "secukupnya garam", "name": "garam", "grams": 3.0, "kcal": 0, "tkpi": "Garam"}
        ]
      },
      "ingredients_raw": [
        "2 potong ayam", "2 siung bawang putih", "1 ruas jari kunyit", "6 cabe rawit merah", "1 bks tepung serbaguna", "secukupnya Garam"
      ]
    },
    {
      "id": 4459,
      "title": "Gule Kambing instan",
      "category": ["kambing"],
      "loves": 3,
      "main": ["daging kambing", "bumbu gule bamboe", "santan", "serai"],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 0.83,
        "clear_quantity": 0.67,
        "total": {
          "energi_kkal": 479.2, "protein_g": 41.3, "lemak_g": 29.1, "karbohidrat_g": 10.8, "serat_g": 0.7, "kalsium_mg": 51.9,
          "besi_mg": 2.7, "natrium_mg": 1409.8
        }
      }
    },
    {
      "id": 4659,
      "title": "Nas gor bing (nasi goreng kambing)",
      "category": ["kambing"],
      "loves": 1,
      "main": ["nasi", "daging kambing", "bawang merah", "bawang putih", "kecap manis"],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.43,
        "total": {
          "energi_kkal": 725.4, "protein_g": 9.3, "lemak_g": 20.9, "karbohidrat_g": 119.3, "serat_g": 0.1, "kalsium_mg": 72.3,
          "besi_mg": 0.2, "natrium_mg": 2382.3
        }
      }
    },
    {
      "id": 5312,
      "title": "Nasi Goreng Kecap & daging goreng",
      "category": ["kambing"],
      "loves": 11,
      "main": ["daging kambing", "nasi", "telur", "kecap manis"],
      "n_steps": 3,
      "nutrition": {
        "servings": 5,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.86,
        "total": {
          "energi_kkal": 1432.4, "protein_g": 59.8, "lemak_g": 43.2, "karbohidrat_g": 184.8, "serat_g": 0.0, "kalsium_mg": 215.6,
          "besi_mg": 4.8, "natrium_mg": 6031.0
        },
        "items": [
          {"raw": "250 gram daging kambing", "name": "daging kambing", "grams": 250.0, "kcal": 372, "tkpi": "Kambing, daging, segar"},
          {"raw": "1 sdt lada", "name": "merica", "grams": 4.0, "kcal": 15, "tkpi": "Merica/rica jawa/leudue pedih/meriyos/marico/sahang/lada/pedes/sakang/sang/ngguru/sahang masi/marisa, bubuk"},
          {"raw": "2.5 sdt garam", "name": "garam", "grams": 12.5, "kcal": 0, "tkpi": "Garam"},
          {"raw": "minyak u", "name": "minyak", "grams": 15.0, "kcal": 133, "tkpi": "Minyak kelapa sawit"},
          {"raw": "2 piring nasi putih hangat", "name": "nasi", "grams": 400.0, "kcal": 720, "tkpi": "Nasi"},
          {"raw": "1 butir telur", "name": "telur", "grams": 55.0, "kcal": 85, "tkpi": "Telur ayam ras, segar"},
          {"raw": "3 sdm kecap manis", "name": "kecap manis", "grams": 36.0, "kcal": 108, "tkpi": "Kecap manis pedas"}
        ]
      },
      "ingredients_raw": [
        "Daging Goreng ::", "250 gram daging kambing", "1 sdt lada", "2.5 sdt garam", "secukupnya Air", "Minyak u/ menggoreng", "Nasi Goreng Kecap ::", "2 piring nasi putih hangat",
        "1 sdt garam", "1/2 sdt lada putih bubuk", "1 butir telur", "3 sdm kecap manis", "1 sdm blueband"
      ]
    },
    {
      "id": 5614,
      "title": "Nasi goreng",
      "category": ["kambing"],
      "loves": 0,
      "main": [
        "bawang putih", "bawang merah", "telur", "sosis", "cabai giling", "nasi", "kecap manis", "saus tiram",
        "seledri", "bumbu kambing"
      ],
      "n_steps": 8,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 0.91,
        "clear_quantity": 0.64,
        "total": {
          "energi_kkal": 629.6, "protein_g": 26.4, "lemak_g": 7.9, "karbohidrat_g": 103.3, "serat_g": 0.5, "kalsium_mg": 124.6,
          "besi_mg": 2.5, "natrium_mg": 2212.4
        }
      }
    },
    {
      "id": 6348,
      "title": "Nasi Goreng Sapi",
      "category": ["sapi"],
      "loves": 7,
      "main": [
        "nasi", "daging sapi", "cabai hijau", "bawang bombay", "bawang merah", "bawang putih", "cabai rawit", "curry"
      ],
      "n_steps": 2,
      "nutrition": {
        "servings": 4,
        "confidence": "tinggi",
        "found_in_tkpi": 0.91,
        "clear_quantity": 0.64,
        "total": {
          "energi_kkal": 969.2, "protein_g": 15.7, "lemak_g": 16.6, "karbohidrat_g": 176.0, "serat_g": 3.3, "kalsium_mg": 149.8,
          "besi_mg": 0.5, "natrium_mg": 1198.7
        }
      }
    },
    {
      "id": 6457,
      "title": "Nasi Goreng Sapi",
      "category": ["sapi"],
      "loves": 3,
      "main": ["nasi", "bakso sapi", "bawang merah", "bawang putih", "cabai merah", "terasi"],
      "n_steps": 4,
      "nutrition": {
        "servings": 2,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.33,
        "total": {
          "energi_kkal": 432.2, "protein_g": 9.1, "lemak_g": 0.8, "karbohidrat_g": 89.9, "serat_g": 0.5, "kalsium_mg": 192.9,
          "besi_mg": 2.8, "natrium_mg": 1294.5
        }
      }
    },
    {
      "id": 6988,
      "title": "Nasi goreng sapi",
      "category": ["sapi"],
      "loves": 5,
      "main": [
        "nasi", "daging sapi", "daun bawang", "telur", "kecap asin", "kecap manis", "bawang merah", "bawang putih",
        "kemiri", "cabai merah", "cabai rawit"
      ],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.77,
        "total": {
          "energi_kkal": 604.4, "protein_g": 31.0, "lemak_g": 23.6, "karbohidrat_g": 59.9, "serat_g": 2.6, "kalsium_mg": 131.1,
          "besi_mg": 4.5, "natrium_mg": 2018.3
        }
      }
    },
    {
      "id": 8171,
      "title": "Nasi Goreng Tahu",
      "category": ["tahu"],
      "loves": 3,
      "main": ["nasi", "tahu", "kecap manis", "bawang putih", "nugget", "ayam wings"],
      "n_steps": 3,
      "nutrition": {
        "servings": 2,
        "confidence": "rendah",
        "found_in_tkpi": 0.86,
        "clear_quantity": 0.0,
        "total": {
          "energi_kkal": 454.9, "protein_g": 9.5, "lemak_g": 2.9, "karbohidrat_g": 91.2, "serat_g": 0.0, "kalsium_mg": 83.9,
          "besi_mg": 0.5, "natrium_mg": 1540.4
        }
      }
    },
    {
      "id": 9736,
      "title": "Bubur telur",
      "category": ["telur"],
      "loves": 2,
      "main": ["bawang putih", "bawang bombay", "nasi", "telur", "keju"],
      "n_steps": 9,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.67,
        "total": {
          "energi_kkal": 488.9, "protein_g": 15.1, "lemak_g": 7.5, "karbohidrat_g": 81.7, "serat_g": 0.2, "kalsium_mg": 185.6,
          "besi_mg": 1.8, "natrium_mg": 1387.6
        }
      }
    },
    {
      "id": 10361,
      "title": "Opor ayam telur",
      "category": ["telur"],
      "loves": 1,
      "main": [
        "ayam", "telur", "bawang putih", "bawang merah", "kemiri", "tomat", "kunyit", "lengkuas",
        "daun salam", "daun jeruk", "serai", "santan"
      ],
      "n_steps": 4,
      "nutrition": {
        "servings": 8,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.86,
        "total": {
          "energi_kkal": 3901.1, "protein_g": 229.0, "lemak_g": 305.0, "karbohidrat_g": 40.4, "serat_g": 5.5, "kalsium_mg": 537.8,
          "besi_mg": 21.8, "natrium_mg": 2805.8
        }
      }
    },
    {
      "id": 10477,
      "title": "Telur orak arik",
      "category": ["telur"],
      "loves": 4,
      "main": ["telur", "bawang putih", "cabai merah", "kecap manis"],
      "n_steps": 5,
      "nutrition": {
        "servings": 1,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.57,
        "total": {
          "energi_kkal": 353.6, "protein_g": 14.3, "lemak_g": 26.1, "karbohidrat_g": 11.3, "serat_g": 0.2, "kalsium_mg": 116.6,
          "besi_mg": 3.6, "natrium_mg": 1522.5
        }
      }
    },
    {
      "id": 10680,
      "title": "Thai Sun Egg (inspired from Webtoon Lazy Cooking)",
      "category": ["telur"],
      "loves": 12,
      "main": ["telur", "nasi", "daun bawang"],
      "n_steps": 5,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.67,
        "total": {
          "energi_kkal": 711.3, "protein_g": 19.5, "lemak_g": 31.0, "karbohidrat_g": 78.8, "serat_g": 0.4, "kalsium_mg": 149.9,
          "besi_mg": 3.4, "natrium_mg": 356.4
        }
      }
    },
    {
      "id": 11526,
      "title": "Orek tempe ala rumahan",
      "category": ["tempe"],
      "loves": 27,
      "main": ["tempe", "bawang merah", "bawang putih", "daun salam", "kecap manis", "cabai"],
      "n_steps": 6,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.71,
        "total": {
          "energi_kkal": 679.1, "protein_g": 41.4, "lemak_g": 31.0, "karbohidrat_g": 60.0, "serat_g": 2.5, "kalsium_mg": 126.9,
          "besi_mg": 8.2, "natrium_mg": 984.8
        }
      }
    },
    {
      "id": 11808,
      "title": "Orek tempe kuah sederhana",
      "category": ["tempe"],
      "loves": 6,
      "main": ["tempe", "bawang putih", "bawang merah", "cabai", "kecap manis"],
      "n_steps": 5,
      "nutrition": {
        "servings": 2,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.33,
        "total": {
          "energi_kkal": 561.3, "protein_g": 50.7, "lemak_g": 20.0, "karbohidrat_g": 46.2, "serat_g": 2.7, "kalsium_mg": 144.6,
          "besi_mg": 10.1, "natrium_mg": 1550.5
        }
      }
    },
    {
      "id": 12500,
      "title": "Oseng Tempe Tahu untuk Diet",
      "category": ["tempe"],
      "loves": 37,
      "main": ["tempe", "tahu", "cabai", "cabai aida", "kecap manis"],
      "n_steps": 8,
      "nutrition": {
        "servings": 1,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.6,
        "total": {
          "energi_kkal": 158.0, "protein_g": 11.6, "lemak_g": 4.4, "karbohidrat_g": 16.0, "serat_g": 0.5, "kalsium_mg": 155.8,
          "besi_mg": 2.8, "natrium_mg": 369.4
        }
      }
    },
    {
      "id": 12569,
      "title": "Orek tempe basah",
      "category": ["tempe"],
      "loves": 6,
      "main": ["tempe", "bawang merah", "cabai merah", "kecap manis"],
      "n_steps": 4,
      "nutrition": {
        "servings": 1,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.5,
        "total": {
          "energi_kkal": 330.1, "protein_g": 25.6, "lemak_g": 10.0, "karbohidrat_g": 34.6, "serat_g": 1.6, "kalsium_mg": 82.5,
          "besi_mg": 5.0, "natrium_mg": 1539.7
        }
      }
    },
    {
      "id": 12714,
      "title": "Tumis tempe pedas manis ala anak kost 😆",
      "category": ["tempe"],
      "loves": 11,
      "main": ["tempe", "cabai", "kecap manis", "bawang putih", "bawang merah"],
      "n_steps": 6,
      "nutrition": {
        "servings": 1,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.0,
        "total": {
          "energi_kkal": 164.9, "protein_g": 10.9, "lemak_g": 4.0, "karbohidrat_g": 21.4, "serat_g": 0.7, "kalsium_mg": 42.7,
          "besi_mg": 2.1, "natrium_mg": 1534.8
        },
        "items": [
          {"raw": "potong dadu tempe", "name": "tempe", "grams": 50.0, "kcal": 100, "tkpi": "Tempe kedelai murni, mentah"},
          {"raw": "cabai dipotong tipis tipis", "name": "cabai", "grams": 10.0, "kcal": 4, "tkpi": "Cabai merah segar"},
          {"raw": "kecap", "name": "kecap manis", "grams": 15.0, "kcal": 45, "tkpi": "Kecap manis pedas"},
          {"raw": "garam", "name": "garam", "grams": 3.0, "kcal": 0, "tkpi": "Garam"},
          {"raw": "bawang putih dipotong tipis tipis", "name": "bawang putih", "grams": 10.0, "kcal": 11, "tkpi": "Bawang putih"},
          {"raw": "bawang merah dipotong tipis tipis", "name": "bawang merah", "grams": 10.0, "kcal": 5, "tkpi": "Bawang merah"}
        ]
      },
      "ingredients_raw": [
        "potong dadu Tempe", "Cabai dipotong tipis tipis", "Kecap", "Garam", "Bawang putih dipotong tipis tipis", "Bawang merah dipotong tipis tipis"
      ]
    },
    {
      "id": 13440,
      "title": "Udang goreng mentega",
      "category": ["udang"],
      "loves": 2,
      "main": ["udang", "bawang putih", "bawang bombay", "mentega"],
      "n_steps": 6,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.6,
        "total": {
          "energi_kkal": 326.5, "protein_g": 53.4, "lemak_g": 8.1, "karbohidrat_g": 5.2, "serat_g": 0.1, "kalsium_mg": 356.0,
          "besi_mg": 20.3, "natrium_mg": 1682.8
        }
      }
    },
    {
      "id": 13546,
      "title": "Udang Masak Mentega",
      "category": ["udang"],
      "loves": 2,
      "main": ["udang", "bawang bombay", "mentega", "bawang putih"],
      "n_steps": 8,
      "nutrition": {
        "servings": 5,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.5,
        "total": {
          "energi_kkal": 750.6, "protein_g": 107.1, "lemak_g": 23.1, "karbohidrat_g": 18.6, "serat_g": 3.0, "kalsium_mg": 740.3,
          "besi_mg": 40.2, "natrium_mg": 2142.9
        }
      }
    },
    {
      "id": 13908,
      "title": "Udang goreng mentega sederhana",
      "category": ["udang"],
      "loves": 29,
      "main": ["udang", "bawang putih", "bawang bombay", "mentega"],
      "n_steps": 4,
      "nutrition": {
        "servings": 3,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.8,
        "total": {
          "energi_kkal": 627.9, "protein_g": 54.6, "lemak_g": 34.0, "karbohidrat_g": 18.9, "serat_g": 3.0, "kalsium_mg": 405.1,
          "besi_mg": 20.6, "natrium_mg": 1906.9
        }
      }
    },
    {
      "id": 14587,
      "title": "Udang Goreng Mentega Ala Ibun",
      "category": ["udang"],
      "loves": 8,
      "main": ["udang", "mentega", "jahe"],
      "n_steps": 3,
      "nutrition": {
        "servings": 3,
        "confidence": "sedang",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.4,
        "total": {
          "energi_kkal": 2000.2, "protein_g": 31.7, "lemak_g": 202.7, "karbohidrat_g": 4.1, "serat_g": 1.2, "kalsium_mg": 252.7,
          "besi_mg": 14.8, "natrium_mg": 3063.5
        }
      }
    },
    {
      "id": 14595,
      "title": "Butter Garlic Prawn (Udang saus mentega) Non MSG",
      "category": ["udang"],
      "loves": 13,
      "main": ["udang", "bawang putih", "mentega"],
      "n_steps": 6,
      "nutrition": {
        "servings": 2,
        "confidence": "tinggi",
        "found_in_tkpi": 1.0,
        "clear_quantity": 0.75,
        "total": {
          "energi_kkal": 550.3, "protein_g": 52.9, "lemak_g": 34.0, "karbohidrat_g": 2.7, "serat_g": 0.0, "kalsium_mg": 355.0,
          "besi_mg": 20.5, "natrium_mg": 1886.6
        },
        "items": [
          {"raw": "250 gr udang segar", "name": "udang", "grams": 250.0, "kcal": 228, "tkpi": "Udang, segar"},
          {"raw": "2 siung bawang putih", "name": "bawang putih", "grams": 10.0, "kcal": 11, "tkpi": "Bawang putih"},
          {"raw": "3 sdm mentega", "name": "mentega", "grams": 42.0, "kcal": 312, "tkpi": "Mentega"},
          {"raw": "secukupnya garam", "name": "garam", "grams": 3.0, "kcal": 0, "tkpi": "Garam"}
        ]
      },
      "ingredients_raw": ["250 gr udang segar", "2 siung bawang putih", "3 sdm mentega/butter (sy pakai blueband)", "Secukupnya garam"]
    }
  ],
  "substitutions": {
    "santan": ["susu cair", "susu evaporasi", "krim kental"],
    "kecap manis": ["kecap asin + gula merah", "kecap asin + gula"],
    "kecap asin": ["kecap manis + sedikit garam", "kecap ikan"],
    "saus tiram": ["kecap asin + sedikit gula", "kecap manis + kecap asin"],
    "bawang bombay": ["bawang merah", "daun bawang"],
    "bawang merah": ["bawang bombay", "bawang merah goreng"],
    "bawang putih": ["bawang putih bubuk"],
    "daun bawang": ["bawang bombay", "seledri"],
    "seledri": ["daun bawang", "peterseli"],
    "mentega": ["margarin", "minyak goreng"],
    "tepung maizena": ["tepung tapioka", "tepung terigu"],
    "tepung terigu": ["tepung beras", "tepung bumbu serbaguna"],
    "cabai rawit": ["cabai merah", "cabai bubuk", "saus sambal"],
    "cabai merah": ["cabai rawit (lebih pedas)", "paprika merah", "cabai bubuk"],
    "cabai": ["cabai bubuk", "saus sambal"],
    "tomat": ["saus tomat", "asam jawa"],
    "keju": ["susu bubuk", "mayones"],
    "serai": ["kulit jeruk nipis", "daun jeruk"],
    "lengkuas": ["jahe (sedikit)"],
    "jahe": ["lengkuas", "jahe bubuk"],
    "kunyit": ["kunyit bubuk"],
    "kemiri": ["kacang mete", "kacang tanah sangrai"],
    "daun salam": ["daun jeruk"],
    "daun jeruk": ["daun salam", "kulit jeruk nipis"],
    "terasi": ["kecap ikan", "petis udang"],
    "ayam": ["tahu", "tempe", "jamur"],
    "daging sapi": ["daging ayam", "jamur", "tempe"],
    "daging kambing": ["daging sapi"],
    "udang": ["ayam", "cumi", "tahu"],
    "tahu": ["tempe", "telur"],
    "tempe": ["tahu", "jamur"],
    "telur": ["tahu sutra (untuk tumisan)", "tepung + air (untuk adonan)"]
  },
  "normalization_examples": [
    {"input": "2 siung baput (cincang)", "output": "bawang putih"},
    {"input": "1/2 kg ayam potong 12", "output": "ayam"},
    {"input": "Cabe rawit merah secukupnya", "output": "cabai rawit merah"},
    {"input": "telor 3 butir", "output": "telur"},
    {"input": "Bombay 1/2 buah", "output": "bawang bombay"},
    {"input": "bawng putih", "output": "bawang putih", "method": "fuzzy"}
  ],
  "idf_examples": [
    {"ingredient": "bawang putih", "recipes_containing": 12215, "idf": 1.184},
    {"ingredient": "bawang merah", "recipes_containing": 9142, "idf": 1.474},
    {"ingredient": "telur", "recipes_containing": 3271, "idf": 2.501},
    {"ingredient": "kecap manis", "recipes_containing": 3969, "idf": 2.308},
    {"ingredient": "tempe", "recipes_containing": 1759, "idf": 3.122},
    {"ingredient": "udang", "recipes_containing": 1704, "idf": 3.153},
    {"ingredient": "santan", "recipes_containing": 1188, "idf": 3.514},
    {"ingredient": "mentega", "recipes_containing": 555, "idf": 4.274},
    {"ingredient": "nasi", "recipes_containing": 256, "idf": 5.046},
    {"ingredient": "kemangi", "recipes_containing": 468, "idf": 4.444}
  ],
  "idf": {
    "bawang putih": 1.18408, "bawang merah": 1.473838, "kecap manis": 2.30806, "cabai rawit": 2.412302, "jahe": 2.443249, "tomat": 2.455141,
    "daun bawang": 2.500509, "telur": 2.501425, "cabai merah": 2.556393, "daun salam": 2.564823, "lengkuas": 2.630078, "kunyit": 2.711512,
    "daun jeruk": 2.716806, "serai": 2.719463, "bawang bombay": 2.753482, "kemiri": 2.768538, "ketumbar": 2.787885, "ayam": 3.040771,
    "saus tiram": 3.116412, "tempe": 3.121513, "tahu": 3.121513, "udang": 3.153261, "wortel": 3.233842, "gula merah": 3.342528,
    "tepung terigu": 3.370557, "daging sapi": 3.374208, "cabai rawit merah": 3.466086, "daging kambing": 3.48552, "santan": 3.513714, "jeruk nipis": 3.704991,
    "cabai hijau": 3.821501, "cabai merah keriting": 3.839978, "cabai": 3.862371, "kentang": 3.877987, "seledri": 3.930173, "pala": 3.993352,
    "tepung maizena": 4.062248, "saus tomat": 4.073961, "kecap asin": 4.17296, "bawang goreng": 4.214459, "kol": 4.254223, "mentega": 4.273814,
    "margarin": 4.277417, "kayu manis": 4.281034, "cengkeh": 4.338832, "minyak wijen": 4.402219, "kemangi": 4.443979, "buncis": 4.496508,
    "saus sambal": 4.521537, "merica hitam": 4.530797, "terasi": 4.573558, "cabai keriting": 4.593167, "kapulaga": 4.59813, "tepung tapioka": 4.664993,
    "kencur": 4.716846, "jinten": 4.798524, "tepung beras": 4.897488, "asam jawa": 4.914409, "kacang": 4.914409, "cabai rawit hijau": 4.99987,
    "nasi": 5.045506, "saus teriyaki": 5.196419, "gula garam": 5.20551, "ikan tongkol": 5.214684, "tomat hijau": 5.219303, "brokoli": 5.223944,
    "keju": 5.228606, "gula putih": 5.296264, "air asam jawa": 5.311378, "cabai merah kriting": 5.316467, "pete": 5.331892, "tepung bumbu": 5.352835,
    "tepung roti": 5.396085, "telur rebus": 5.401625, "kemiri sangrai": 5.407196, "tepung panir": 5.407196, "kelapa": 5.412798, "sosis": 5.429796,
    "daun pisang": 5.452918, "jintan": 5.519408, "bunga lawang": 5.519408, "kubis": 5.525678, "bawang merah goreng": 5.531987, "daun kunyit": 5.544726,
    "nanas": 5.557629, "putih telur": 5.570701, "toge": 5.590636, "kecap ikan": 5.590636, "kecap inggris": 5.624769, "tepung kanji": 5.624769,
    "ladaku": 5.638755, "salam": 5.660108, "saus cabai": 5.696742, "air jeruk nipis": 5.71178, "kacang tanah": 5.71178, "tusuk sate": 5.719385,
    "tauge": 5.719385, "cabai rawit setan": 5.742552, "madu": 5.7583, "iga sapi": 5.782397, "telur puyuh": 5.790561, "timun": 5.790561,
    "ikan patin": 5.798791, "garam gula": 5.80709, "air es": 5.815458, "mayones": 5.823897, "cabai kriting": 5.823897, "daging": 5.832408,
    "air panas": 5.840992, "olive minyak goreng": 5.84965, "cabai setan": 5.867194, "baking": 5.885052, "ikan tuna": 5.903234, "tepung sagu": 5.931143,
    "beras": 5.950191, "tepung bumbu serbaguna": 5.959853, "tapioka": 5.959853, "lemon": 5.969609, "sawi hijau": 5.969609, "ikan lele": 5.979461,
    "cabai keriting merah": 5.979461, "cuka": 5.989412, "tepung serbaguna": 6.009614, "susu cair": 6.019871, "ikan nila": 6.019871, "tahu goreng": 6.030234,
    "paprika hijau": 6.030234, "ikan gurame": 6.030234, "paprika": 6.040705, "sangrai": 6.061982, "ikan kembung": 6.061982, "tepung": 6.083722,
    "sawi putih": 6.083722, "oregano": 6.094772, "paprika merah": 6.117245, "ketumbar sangrai": 6.140235, "sambal": 6.140235, "bakso": 6.175741,
    "jagung manis": 6.175741, "ikan bandeng": 6.187863, "kulit lumpia": 6.200133, "daging sapi giling": 6.212555, "ayam kampung": 6.212555, "mie": 6.225134,
    "asam kandis": 6.225134, "kulit pangsit": 6.225134, "ikan teri": 6.237873, "sawi": 6.263849, "iga kambing": 6.277094, "petai": 6.290517,
    "bakso sapi": 6.451447, "cabai giling": 7.193384, "bumbu kambing": 7.459088, "minyak panas": 7.503539, "lalapan": 8.291997, "sambal bawang": 8.51514,
    "ayam broiler": 8.648672, "curry": 8.802822, "bumbu ayam": 8.802822, "nugget": 8.985144, "ayam wings": 9.208287, "sambal korek": 9.208287,
    "bumbu gule bamboe": 9.49597, "peres ketumbar": 9.49597, "tepung friedchicken": 9.901435, "cabai aida": 9.901435, "sdth paprika": 9.901435, "sdth kaldu": 9.901435,
    "sdth bawang putih": 9.901435, "tepung ayam serbaguna": 9.901435, "sdth merica": 9.901435, "sdth kunyit": 9.901435, "sdth ketumbar": 9.901435, "sdth gula": 9.901435,
    "sdth cabai": 9.901435
  },
  "normalizer": {
    "max_words": 3,
    "unit_phrases": [
      "sendok makan", "sendok teh", "sendok sayur", "sesuai selera", "sesuai rasa", "secukup nya", "secukupnya", "kurang lebih",
      "kira kira", "ukuran sedang", "ukuran besar", "ukuran kecil"
    ],
    "clause_breakers": [
      "untuk", "utk", "buat", "yg", "yang", "sampai", "hingga", "merk",
      "merek", "bisa", "agar", "supaya", "biar", "banyaknya", "tergantung", "sesuai",
      "kalau", "jika", "bila"
    ],
    "units": [
      "batang", "bgks", "bh", "biji", "bj", "bks", "bngks", "bonggol",
      "botol", "btg", "btng", "btr", "buah", "bungkus", "butir", "cangkir",
      "cc", "centong", "cm", "cubit", "cup", "ekor", "gelas", "genggam",
      "gls", "gr", "gram", "grm", "helai", "ibu", "ikat", "jari",
      "jempol", "jumput", "kaleng", "kantong", "keping", "kg", "kilo", "kotak",
      "kuntum", "lbr", "lembar", "liter", "lmbr", "lonjor", "lt", "ltr",
      "mangkok", "mangkuk", "ml", "mm", "munjung", "ons", "pack", "pak",
      "papan", "pcs", "penuh", "piring", "plastik", "porsi", "potong", "ptg",
      "ruas", "sachet", "saset", "sct", "sdikit", "sdm", "sdmk", "sdt",
      "sdtk", "sebuah", "sebungkus", "secangkir", "secubit", "segelas", "seiris", "sejempol",
      "sejumput", "semangkuk", "sendok", "sepiring", "sepotong", "seruas", "seujung", "sisir",
      "siuang", "siung", "slice", "sm", "tangkai", "tetes"
    ],
    "stopwords": [
      "abc", "agak", "airnya", "aja", "ajinomoto", "aku", "ambil", "atau",
      "bagian", "bagus", "bango", "banyak", "beku", "belah", "bersih", "bersihkan",
      "besar", "bijinya", "bila", "blueband", "boleh", "buang", "bubuk", "bulat",
      "butiran", "cincang", "cuci", "dadu", "dan", "daunnya", "dengan", "dgn",
      "di", "dibelah", "dibersihkan", "dibuang", "dicincang", "digeprek", "digoreng", "dihaluskan",
      "diiris", "dikeprek", "dikocok", "dikupas", "dilarutkan", "dimemarkan", "dingin", "diparut",
      "dipotong", "dirajang", "direbus", "direndam", "disisir", "disuwir", "ditumbuk", "diulek",
      "dll", "dsb", "fresh", "geprak", "geprek", "halus", "haluskan", "hangat",
      "indofood", "instan", "iris", "irisan", "iriskan", "isi", "isinya", "jika",
      "juga", "kalau", "kalo", "kasar", "kecil", "kemarin", "kemasan", "kepalanya",
      "keprek", "kira", "kobe", "kocok", "kualitas", "kulitnya", "kupas", "kurang",
      "kurleb", "lagi", "larutkan", "lebih", "lembek", "lepas", "maggi", "masako",
      "matang", "me", "melintang", "memanjang", "memar", "memarkan", "mendidih", "menggoreng",
      "menjadi", "mentah", "menumis", "merebus", "merek", "merk", "of", "opsional",
      "optional", "pakai", "pake", "panjang", "parut", "parutan", "potongan", "powder",
      "pulen", "rajang", "rasa", "rendam", "royco", "saja", "sajiku", "saori",
      "sasa", "saya", "sckp", "sckpnya", "scukupnya", "sdikit", "sebentar", "seckpnya",
      "secuil", "secukupny", "secukupnya", "sedang", "sedikit", "segar", "segenggam", "segitiga",
      "seikat", "sekitar", "selera", "serong", "serut", "sesuai", "sesuaikan", "setengah",
      "siap", "sisa", "skip", "suka", "suwir", "tanpa", "tipis", "tumbuk",
      "uk", "ukuran", "ulek", "unsalted", "utuh", "ya"
    ],
    "slang": {
      "baput": "bawang putih", "bawput": "bawang putih", "bwg putih": "bawang putih", "bwang putih": "bawang putih", "bawang pth": "bawang putih", "b putih": "bawang putih",
      "bamer": "bawang merah", "bawmer": "bawang merah", "bwg merah": "bawang merah", "bwang merah": "bawang merah", "bawang mrh": "bawang merah", "b merah": "bawang merah",
      "bawang daun": "daun bawang", "bawang prei": "daun bawang", "prei": "daun bawang", "bawang pre": "daun bawang", "bawang bombai": "bawang bombay", "bombai": "bombay",
      "onion": "bawang bombay", "garlic": "bawang putih", "cabe": "cabai", "cabay": "cabai", "lombok": "cabai", "chili": "cabai",
      "ijo": "hijau", "telor": "telur", "telur ayam": "telur", "egg": "telur", "eggs": "telur", "nasi putih": "nasi",
      "indomie": "mie", "mie instan": "mie", "mi": "mie", "mie telur": "mie", "dada ayam": "ayam", "paha ayam": "ayam",
      "sayap ayam": "ayam", "ayam fillet": "ayam", "fillet ayam": "ayam", "ayam filet": "ayam", "ayam dada": "ayam", "filet ayam": "ayam",
      "daging ayam": "ayam", "chicken": "ayam", "ayam potong": "ayam", "beef": "daging sapi", "shrimp": "udang", "tahu putih": "tahu",
      "tahu kuning": "tahu", "tahu coklat": "tahu", "sereh": "serai", "sere": "serai", "kunir": "kunyit", "laos": "lengkuas",
      "saos": "saus", "sauce": "saus", "merica bubuk": "merica", "lada": "merica", "lada putih": "merica", "lada hitam": "merica hitam",
      "pepper": "merica", "penyedap rasa": "penyedap", "kaldu bubuk": "penyedap", "kaldu ayam bubuk": "penyedap", "micin": "penyedap", "royko": "penyedap",
      "penyedap ayam": "penyedap", "kaldu jamur": "penyedap", "sambel": "sambal", "tomat merah": "tomat", "daun seledri": "seledri", "msg": "penyedap",
      "vetsin": "penyedap", "gula pasir": "gula", "garam dapur": "garam", "garam halus": "garam", "salt": "garam", "sugar": "gula",
      "gula jawa": "gula merah", "gula aren": "gula merah", "minyak sayur": "minyak goreng", "minyak makan": "minyak goreng", "oil": "minyak goreng", "air putih": "air",
      "air matang": "air", "water": "air", "santan kental": "santan", "santan cair": "santan", "santan kara": "santan", "kara": "santan",
      "butter": "mentega", "margarine": "margarin", "blue band": "margarin", "daun jeruk purut": "daun jeruk", "daun kemangi": "kemangi", "jeruk limau": "jeruk nipis",
      "meizena": "maizena", "mayonaise": "mayones", "mayonnaise": "mayones", "mayo": "mayones", "tomato": "tomat", "keju cheddar": "keju",
      "cheese": "keju"
    },
    "prefix_rules": {
      "bombay": "bawang", "rawit": "cabai", "maizena": "tepung", "terigu": "tepung", "lele": "ikan", "nila": "ikan",
      "tongkol": "ikan", "bandeng": "ikan", "gurame": "ikan", "gurami": "ikan", "patin": "ikan", "kakap": "ikan",
      "tuna": "ikan", "salmon": "ikan", "kembung": "ikan", "mujair": "ikan", "teri": "ikan", "tenggiri": "ikan",
      "cakalang": "ikan", "dori": "ikan", "bawal": "ikan", "selar": "ikan", "layang": "ikan", "baronang": "ikan"
    },
    "kecap_types": ["asam", "asin", "ikan", "inggris", "manis"],
    "exact_only": {
      "sapi": "daging sapi", "kambing": "daging kambing", "cabai cabai": "cabai", "kaldu": "penyedap", "kaldu ayam": "penyedap", "kaldu sapi": "penyedap"
    },
    "drop_phrases": [
      "air secukupnya untuk", "bahan", "bahan bahan", "bahan pelengkap", "bahan sambal", "bahan saus", "bahan utama", "bumbu",
      "bumbu bumbu", "bumbu halus", "bumbu iris", "bumbu lainnya", "bumbu marinasi", "bumbu pelengkap", "bumbu tumis", "isian",
      "marinasi", "pelengkap", "secukupnya", "taburan", "topping"
    ],
    "fragment_words": [
      "asin", "besar", "goreng", "hijau", "kecil", "kering", "keriting", "kuning",
      "manis", "merah", "pedas", "putih", "rebus", "sedang", "segar"
    ],
    "title_slang": {
      "nasgor": "nasi goreng", "nasi gr": "nasi goreng", "migor": "mie goreng", "mi": "mie", "bakmi": "bakmie", "telor": "telur",
      "cabe": "cabai", "sereh": "serai", "krispy": "krispi", "crispy": "krispi", "kriuk": "krispi", "kare": "kari",
      "curry": "kari", "sambel": "sambal", "rica rica": "rica", "ricarica": "rica", "bombai": "bombay", "tumis": "oseng",
      "osengan": "oseng", "tumisan": "oseng", "sop": "sup", "soup": "sup", "egg": "telur", "chicken": "ayam",
      "beef": "sapi", "shrimp": "udang", "prawn": "udang", "fried rice": "nasi goreng", "gule": "gulai", "bergedel": "perkedel",
      "pergedel": "perkedel"
    }
  },
  "nutrition_reference": {
    "daily_values_alg_bpom": {"energi_kkal": 2150, "protein_g": 60, "lemak_g": 67, "karbohidrat_g": 325, "serat_g": 30},
    "grams_per_serving": 150
  },
  "quantity_parser": {
    "unit_grams": {
      "gr": 1, "kg": 1000, "ons": 100, "ml": 1, "liter": 1000, "sdm": 12,
      "sdt": 4, "gelas": 200, "mangkok": 250, "piring": 250, "bungkus": 50, "sachet": 20,
      "ikat": 150, "papan": 250, "ruas": 10, "siung": 5, "lembar": 0.5, "batang": 10,
      "potong": 50, "jumput": 0.5
    },
    "piece_grams": {
      "telur": 55, "bawang putih": 5, "bawang merah": 6, "cabai rawit": 2, "tomat": 80, "kentang": 150,
      "tahu": 60, "tempe": 200, "ayam": 600, "udang": 15, "kemiri": 3
    },
    "tkpi_per_100g": {
      "bawang putih": {"tkpi": "Bawang putih", "kcal": 112.0, "protein_g": 4.0, "fat_g": 0.0, "carb_g": 23.0},
      "bawang merah": {"tkpi": "Bawang merah", "kcal": 46.0, "protein_g": 1.0, "fat_g": 0.0, "carb_g": 9.0},
      "telur": {"tkpi": "Telur ayam ras, segar", "kcal": 154.0, "protein_g": 12.0, "fat_g": 10.0, "carb_g": 0.0},
      "ayam": {"tkpi": "Ayam, daging, segar", "kcal": 298.0, "protein_g": 18.0, "fat_g": 25.0, "carb_g": 0.0},
      "daging sapi": {"tkpi": "Sapi, daging, lemak sedang, segar", "kcal": 201.0, "protein_g": 18.0, "fat_g": 14.0, "carb_g": 0.0},
      "tempe": {"tkpi": "Tempe kedelai murni, mentah", "kcal": 201.0, "protein_g": 20.0, "fat_g": 8.0, "carb_g": 13.0},
      "tahu": {"tkpi": "Tahu, mentah", "kcal": 89.0, "protein_g": 10.0, "fat_g": 4.0, "carb_g": 0.0},
      "udang": {"tkpi": "Udang, segar", "kcal": 91.0, "protein_g": 21.0, "fat_g": 0.0, "carb_g": 0.0},
      "nasi": {"tkpi": "Nasi", "kcal": 180.0, "protein_g": 3.0, "fat_g": 0.0, "carb_g": 39.0},
      "kecap manis": {"tkpi": "Kecap manis pedas", "kcal": 300.0, "protein_g": 2.0, "fat_g": 0.0, "carb_g": 73.0},
      "minyak goreng": {"tkpi": "Minyak kelapa sawit", "kcal": 884.0, "protein_g": 0.0, "fat_g": 100.0, "carb_g": 0.0},
      "gula": {"tkpi": "Gula putih", "kcal": 394.0, "protein_g": 0.0, "fat_g": 0.0, "carb_g": 94.0},
      "santan": {"tkpi": "Santan (dengan air)", "kcal": 122.0, "protein_g": 2.0, "fat_g": 10.0, "carb_g": 7.0},
      "cabai rawit": {"tkpi": "Cabai rawit, segar", "kcal": 120.0, "protein_g": 4.0, "fat_g": 2.0, "carb_g": 19.0},
      "tomat": {"tkpi": "Tomat merah, segar", "kcal": 28.0, "protein_g": 1.0, "fat_g": 0.0, "carb_g": 4.0},
      "mentega": {"tkpi": "Mentega", "kcal": 742.0, "protein_g": 0.0, "fat_g": 81.0, "carb_g": 1.0},
      "kentang": {"tkpi": "Kentang, segar", "kcal": 67.0, "protein_g": 2.0, "fat_g": 0.0, "carb_g": 12.0},
      "wortel": {"tkpi": "Wortel, segar", "kcal": 41.0, "protein_g": 1.0, "fat_g": 0.0, "carb_g": 7.0},
      "tepung terigu": {"tkpi": "Tepung terigu", "kcal": 333.0, "protein_g": 9.0, "fat_g": 1.0, "carb_g": 77.0},
      "kemiri": {"tkpi": "Kemiri", "kcal": 675.0, "protein_g": 19.0, "fat_g": 63.0, "carb_g": 8.0}
    },
    "examples": [
      {"input": "1 1/2 sdm kecap manis", "grams": 18.0},
      {"input": "2 siung bawang putih", "grams": 10.0},
      {"input": "3 butir telur", "grams": 165.0},
      {"input": "1/2 kg ayam", "grams": 500.0},
      {"input": "1 papan tempe", "grams": 250.0},
      {"input": "garam secukupnya", "grams": 3},
      {"input": "minyak untuk menggoreng", "grams": 15}
    ]
  }
}
```
