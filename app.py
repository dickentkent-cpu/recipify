"""Recipify — UI prototype (Streamlit). Jalankan: streamlit run app.py

File ini hanya berisi tampilan; seluruh logika AI ada di package `recipify/`.
Alur: Cari -> Hasil -> Masak.
"""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from recipify import config
from recipify.assistant import ask_cooking_assistant
from recipify.dataset import load_clean_recipes
from recipify.lexicon import PANTRY_STAPLES
from recipify.preprocessing import explain_user_input
from recipify.recommender import Recommender, load_recommender
from recipify.substitutions import suggest_substitutes

st.set_page_config(
    page_title="Recipify — Rekomendasi Resep",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

QUICK_EXAMPLES = [
    ("🍳 telur, nasi, kecap", "telur, nasi, kecap, baput"),
    ("🥢 tempe, kecap, cabai", "tempe, kecap, cabe"),
    ("🍤 udang, bawang putih, mentega", "udang, bawang putih, mentega"),
]
MAX_CHIPS = 5

CSS = """
<style>
.block-container {padding-top: 4.5rem; max-width: 1200px;}
.hero {background: linear-gradient(135deg, #E8590C 0%, #F76707 45%, #FAB005 100%);
       border-radius: 20px; padding: 34px 38px 28px 38px; color: white; margin-bottom: 26px;
       box-shadow: 0 8px 24px rgba(232, 89, 12, 0.25);}
.hero-title {font-size: 3.2rem; font-weight: 800; line-height: 1.15; margin: 0;}
.hero-tagline {font-size: 1.3rem; margin: 6px 0 18px 0; opacity: 0.95;}
.hero-pill {display: inline-block; background: rgba(255, 255, 255, 0.2); border: 1px solid
            rgba(255, 255, 255, 0.35); border-radius: 999px; padding: 4px 14px; margin: 0 8px 8px 0;
            font-size: 0.95rem; font-weight: 600;}
.hero-steps {margin-top: 10px; font-size: 1rem; opacity: 0.95;}
.hero-steps b {background: white; color: #E8590C; border-radius: 999px; padding: 0 8px; margin-right: 4px;}
.brand-mini {font-size: 1.5rem; font-weight: 800; color: #E8590C; line-height: 1.3; margin-bottom: 4px;}
.brand-mini span {font-size: 1rem; font-weight: 500; color: #5C5C5C; margin-left: 8px;}
.chip {display: inline-block; padding: 3px 12px; margin: 3px 4px 3px 0; border-radius: 999px;
       font-size: 0.9rem; line-height: 1.5;}
.chip-have {background: #EBFBEE; color: #2F9E44; border: 1px solid #B2F2BB;}
.chip-miss {background: #FFF5F5; color: #E03131; border: 1px solid #FFC9C9;}
.chip-info {background: #FFF1E3; color: #B34700; border: 1px solid #FFD8A8;}
.chip-muted {background: #F1F3F5; color: #868E96; border: 1px solid #DEE2E6;}
.label {font-weight: 600; font-size: 0.95rem; margin: 6px 0 2px 0;}
.card-title {font-size: 1.25rem; font-weight: 700; margin-bottom: 2px;}
.badge {display: inline-block; padding: 1px 10px; border-radius: 6px; font-size: 0.8rem;
        background: #E8590C; color: white; margin-right: 4px;}
.rank {color: #E8590C; font-weight: 800; margin-right: 6px;}
.score {font-size: 2.2rem; font-weight: 800; color: #E8590C; line-height: 1;}
.score-caption {font-size: 0.85rem; color: #5C5C5C;}
.meta {color: #5C5C5C; font-size: 0.9rem;}
.step-counter {font-size: 1.1rem; font-weight: 700; color: #E8590C;}
.step-text {font-size: 1.45rem; line-height: 1.65; background: #FFF1E3; padding: 22px 26px;
            border-radius: 14px; border-left: 6px solid #E8590C; margin: 10px 0 16px 0;}
.step-item {padding: 10px 14px; border-radius: 10px; margin-bottom: 6px; line-height: 1.55;
            background: white; border: 1px solid #F1E3D3;}
.step-item .num {display: inline-block; min-width: 28px; font-weight: 800; color: #E8590C;}
.step-item.done {color: #868E96;}
.step-item.done .num {color: #2F9E44;}
.step-item.active {background: #FFF1E3; border: 2px solid #E8590C; font-weight: 600;}
</style>
"""


# ---------- Data & model (di-cache agar cepat) ----------
@st.cache_resource(show_spinner=False)  # DataFrame tidak pernah diubah -> tidak perlu disalin
def get_recipes() -> pd.DataFrame:
    return load_clean_recipes()


@st.cache_resource(show_spinner=False)
def get_recommender(_recipes: pd.DataFrame) -> Recommender:
    return load_recommender(_recipes)


# ---------- Helper tampilan ----------
def chips(items: list[str], kind: str, limit: int | None = MAX_CHIPS) -> str:
    shown = items if limit is None else items[:limit]
    html = "".join(f"<span class='chip chip-{kind}'>{escape(item)}</span>" for item in shown)
    if limit is not None and len(items) > limit:
        html += f"<span class='chip chip-muted'>+{len(items) - limit} lainnya</span>"
    return html


def init_state() -> None:
    defaults = {
        "stage": "search",
        "ingredients_input": "",
        "user_ingredients": [],
        "explanations": [],
        "searched": False,
        "recipe": None,
        "step": 0,
        "chat": [],
        "pending_question": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)
    # Pertahankan isi text area saat widget tidak dirender (Cook Mode).
    st.session_state.ingredients_input = st.session_state.ingredients_input


# ---------- Callback ----------
def run_search(recommender: Recommender) -> None:
    text = st.session_state.ingredients_input
    explanations = explain_user_input(text, recommender.vocab)
    st.session_state.explanations = explanations
    st.session_state.user_ingredients = [e["result"] for e in explanations if e["result"]]
    st.session_state.searched = True


def use_example(text: str, recommender: Recommender) -> None:
    st.session_state.ingredients_input = text
    run_search(recommender)


def start_cooking(recipe: dict) -> None:
    st.session_state.recipe = recipe
    st.session_state.step = 0
    st.session_state.stage = "cook"
    st.session_state.chat = [{
        "role": "assistant",
        "greeting": True,
        "content": (
            f"Halo! Aku Asisten Masak Recipify 👋 Kita akan masak **{recipe['title']}** "
            f"({len(recipe['steps'])} langkah). Kalau bingung di langkah mana pun, tanya aku ya!"
        ),
    }]


def back_to_results() -> None:
    st.session_state.stage = "search"


def change_step(delta: int) -> None:
    total = len(st.session_state.recipe["steps"])
    st.session_state.step = min(max(st.session_state.step + delta, 0), total - 1)


def ask_quick(question: str) -> None:
    st.session_state.pending_question = question


# ---------- Tahap 1 & 2: Cari + Hasil ----------
def render_header(n_recipes: int, compact: bool = False) -> None:
    if compact:  # Cook Mode: header kecil agar fokus ke langkah memasak
        st.markdown(
            "<div class='brand-mini'>🍳 Recipify<span>Punya bahan apa? Kami carikan resepnya.</span></div>",
            unsafe_allow_html=True,
        )
        return
    total = f"{n_recipes:,}".replace(",", ".")  # format ribuan Indonesia: 14.684
    st.markdown(
        f"""<div class='hero'>
<div class='hero-title'>🍳 Recipify</div>
<div class='hero-tagline'>Punya bahan apa? Kami carikan resepnya.</div>
<span class='hero-pill'>📚 {total} resep masakan Indonesia</span>
<span class='hero-pill'>🥘 8 kategori</span>
<span class='hero-pill'>🤖 Asisten masak AI</span>
<div class='hero-steps'><b>1</b> Tulis bahan &nbsp;→&nbsp; <b>2</b> Pilih resep &nbsp;→&nbsp; <b>3</b> Masak bareng asisten</div>
</div>""",
        unsafe_allow_html=True,
    )


def render_search(recommender: Recommender) -> None:
    st.text_area(
        "Bahan yang kamu punya (pisahkan dengan koma)",
        key="ingredients_input",
        placeholder="contoh: telur, nasi, kecap, baput",
        height=90,
    )
    st.button(
        "Cari Resep 🔍", type="primary", on_click=run_search, args=(recommender,),
        width="stretch",
    )
    st.caption("Atau coba contoh cepat:")
    for column, (label, text) in zip(st.columns(len(QUICK_EXAMPLES)), QUICK_EXAMPLES):
        column.button(label, on_click=use_example, args=(text, recommender), width="stretch")

    if st.session_state.searched and st.session_state.explanations:
        parts = []
        for e in st.session_state.explanations:
            if e["result"] is None:
                parts.append(f"<span class='chip chip-muted'>{escape(e['input'])} (diabaikan)</span>")
            elif e["result"] in PANTRY_STAPLES:
                parts.append(f"<span class='chip chip-muted'>{escape(e['result'])} (bumbu dapur)</span>")
            elif e["method"] in ("normalized", "fuzzy"):
                parts.append(
                    f"<span class='chip chip-info'>{escape(e['input'])} → <b>{escape(e['result'])}</b></span>"
                )
            elif e["method"] == "unknown":
                parts.append(f"<span class='chip chip-muted'>{escape(e['result'])} (jarang di dataset)</span>")
            else:
                parts.append(f"<span class='chip chip-info'>{escape(e['result'])}</span>")
        st.markdown(f"<div class='label'>Bahan terbaca:</div>{''.join(parts)}", unsafe_allow_html=True)


def render_recipe_card(rank: int, recipe: dict) -> None:
    with st.container(border=True):
        badges = "".join(
            f"<span class='badge'>{escape(cat)}</span>" for cat in recipe["category"].split("|")
        )
        st.markdown(
            f"<div class='card-title'><span class='rank'>#{rank}</span>{escape(recipe['title'])}</div>{badges}",
            unsafe_allow_html=True,
        )

        score_col, bar_col = st.columns([1, 2])
        score_col.markdown(
            f"<div class='score'>{recipe['score'] * 100:.0f}%</div>"
            "<div class='score-caption'>skor kecocokan</div>",
            unsafe_allow_html=True,
        )
        with bar_col:
            st.progress(min(recipe["score"], 1.0))
            st.caption(f"Kamu punya {len(recipe['owned'])} dari {recipe['n_main']} bahan utama")

        st.markdown(
            f"<div class='label'>✓ Kamu punya:</div>{chips(recipe['owned'], 'have')}",
            unsafe_allow_html=True,
        )
        if recipe["missing"]:
            st.markdown(
                f"<div class='label'>✗ Kurang:</div>{chips(recipe['missing'], 'miss')}",
                unsafe_allow_html=True,
            )
            substitutes = [(item, suggest_substitutes(item)) for item in recipe["missing"]]
            substitutes = [(item, subs) for item, subs in substitutes if subs]
            if substitutes:
                with st.expander("🔄 Saran pengganti"):
                    for item, subs in substitutes:
                        st.markdown(f"- **{item}** → {', '.join(subs)}")
        else:
            st.markdown("<div class='label'>🎉 Semua bahan utama sudah lengkap!</div>", unsafe_allow_html=True)

        st.markdown(f"<div class='meta'>❤️ {recipe['loves']} orang menyukai resep ini</div>",
                    unsafe_allow_html=True)
        st.button(
            "Mulai Masak 👨‍🍳", key=f"cook_{recipe['id']}", type="primary",
            on_click=start_cooking, args=(recipe,), width="stretch",
        )

        with st.expander("Detail skor"):
            st.markdown(
                f"- **Coverage** = {len(recipe['owned'])} / {recipe['n_main']} = `{recipe['coverage']:.2f}`\n"
                f"- **Cosine Similarity** (TF-IDF) = `{recipe['cosine']:.2f}`\n"
                f"- **Skor** = {config.ALPHA} × {recipe['coverage']:.2f} + {config.BETA} × "
                f"{recipe['cosine']:.2f} = `{recipe['score']:.2f}` → **{recipe['score'] * 100:.0f}%**"
            )
            st.caption("Garam, gula, air, minyak, merica, dan penyedap dianggap selalu ada.")


def render_results(recommender: Recommender) -> None:
    if not st.session_state.searched:
        return
    st.divider()
    user_main = [i for i in st.session_state.user_ingredients if i not in PANTRY_STAPLES]
    if not user_main:
        st.info("Tulis minimal satu bahan utama (contoh: telur, tahu, ayam) agar kami bisa mencarikan resep. 🙂")
        return

    results = recommender.recommend(st.session_state.user_ingredients, k=st.session_state.get("top_k", config.TOP_K))
    if not results:
        st.warning(
            "Belum ada resep yang cocok dengan bahan tersebut. 😢 Coba tambahkan bahan lain "
            "seperti telur, tahu, tempe, ayam, atau bawang."
        )
        return

    st.subheader(f"🍽️ {len(results)} resep paling cocok untukmu")
    for start in range(0, len(results), 2):
        columns = st.columns(2)
        for offset, column in enumerate(columns):
            if start + offset < len(results):
                with column:
                    render_recipe_card(start + offset + 1, results[start + offset])


# ---------- Tahap 3: Cook Mode ----------
def render_cook_mode() -> None:
    recipe = st.session_state.recipe
    steps = recipe["steps"]
    step = st.session_state.step

    st.button("← Kembali ke hasil", on_click=back_to_results)
    st.markdown(f"<div class='card-title' style='font-size:1.8rem'>👨‍🍳 {escape(recipe['title'])}</div>",
                unsafe_allow_html=True)

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown(f"<div class='step-counter'>Langkah {step + 1} dari {len(steps)}</div>",
                    unsafe_allow_html=True)
        st.progress((step + 1) / len(steps))
        st.markdown(f"<div class='step-text'>{escape(steps[step])}</div>", unsafe_allow_html=True)

        prev_col, next_col = st.columns(2)
        prev_col.button("◀ Sebelumnya", on_click=change_step, args=(-1,), disabled=step == 0,
                        width="stretch")
        if step < len(steps) - 1:
            next_col.button("Berikutnya ▶", on_click=change_step, args=(1,), type="primary",
                            width="stretch")
        else:
            next_col.success("Selesai! Selamat menikmati 🎉")

        with st.expander("📋 Daftar bahan resep"):
            st.markdown("\n".join(f"- {escape(item)}" for item in recipe["ingredients_raw"]))
        if recipe["missing"]:
            st.markdown(f"<div class='label'>✗ Bahan yang belum kamu punya:</div>"
                        f"{chips(recipe['missing'], 'miss', limit=None)}", unsafe_allow_html=True)

        st.markdown("#### 📖 Semua langkah")
        items = []
        for index, text in enumerate(steps):
            state = "active" if index == step else "done" if index < step else ""
            mark = "✓" if index < step else f"{index + 1}."
            items.append(f"<div class='step-item {state}'><span class='num'>{mark}</span>{escape(text)}</div>")
        st.markdown("".join(items), unsafe_allow_html=True)

    with right:
        render_chat(recipe, step)


def render_chat(recipe: dict, step: int) -> None:
    st.markdown("#### 🤖 Asisten Masak")
    history_box = st.container(height=380)
    with history_box:
        for message in st.session_state.chat:
            with st.chat_message(message["role"], avatar="🧑" if message["role"] == "user" else "🍳"):
                st.markdown(message["content"])

    example_item = (recipe["missing"] or recipe["owned"] or ["bahan ini"])[0]
    quick_questions = [
        "Langkah ini maksudnya gimana?",
        f"{example_item.capitalize()} bisa diganti apa?",
        "Gimana tahu sudah matang?",
    ]
    for index, question in enumerate(quick_questions):
        st.button(question, key=f"quick_{index}", on_click=ask_quick, args=(question,),
                  width="stretch")

    prompt = st.chat_input("Tanya seputar resep ini...")
    question = prompt or st.session_state.pending_question
    st.session_state.pending_question = None
    if question:
        history = list(st.session_state.chat)
        with history_box:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(question)
            with st.chat_message("assistant", avatar="🍳"):
                with st.spinner("Asisten sedang berpikir..."):
                    answer = ask_cooking_assistant(
                        recipe, step, st.session_state.user_ingredients, history, question
                    )
        st.session_state.chat += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]
        st.rerun()


# ---------- Sidebar ----------
def render_sidebar(n_recipes: int) -> None:
    with st.sidebar:
        st.header("⚙️ Pengaturan")
        st.slider("Jumlah rekomendasi (Top-K)", 5, 20, config.TOP_K, key="top_k")
        st.divider()
        st.subheader("🧠 Cara kerja Recipify")
        st.markdown(
            "1. **NLP** — normalisasi bahan (hapus satuan, kamus slang, fuzzy matching typo)\n"
            "2. **TF-IDF** — bahan diubah menjadi vektor; bahan khas berbobot lebih tinggi\n"
            "3. **Cosine + Coverage** — "
            f"`Skor = {config.ALPHA}×Coverage + {config.BETA}×Cosine`\n"
            "4. **LLM** — asisten masak dengan konteks resep aktif (grounding)"
        )
        st.caption(f"Dataset: {n_recipes:,} resep Cookpad (Kaggle: Indonesian Food Recipes)")


# ---------- Main ----------
def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()

    try:
        with st.spinner("Menyiapkan data resep (hanya lama saat pertama kali)..."):
            recipes = get_recipes()
            recommender = get_recommender(recipes)
    except FileNotFoundError as error:
        st.error(f"Dataset belum ditemukan. {error}")
        st.stop()

    render_sidebar(len(recipes))
    cooking = st.session_state.stage == "cook" and st.session_state.recipe is not None
    render_header(len(recipes), compact=cooking)

    if cooking:
        render_cook_mode()
    else:
        render_search(recommender)
        render_results(recommender)


main()
