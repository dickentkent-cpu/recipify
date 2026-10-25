"""AI Cooking Assistant: prompt builder (grounding), pemanggilan LLM, dan guardrails."""

from __future__ import annotations

import logging
import time

from recipify import config

logger = logging.getLogger(__name__)

UNAVAILABLE_MESSAGE = (
    "Maaf, Asisten AI sedang tidak tersedia. {reason} "
    "Kamu tetap bisa lanjut memasak dengan mengikuti langkah di sebelah kiri. 🙏"
)

GUARDRAILS = """ATURAN:
1. Hanya jawab pertanyaan seputar memasak, terutama resep di atas (langkah, bahan, substitusi, teknik, waktu, kematangan, penyajian).
2. Jika pertanyaan di luar topik memasak, tolak dengan sopan dan ajak kembali ke resep.
3. Utamakan keamanan pangan: ingatkan ayam/daging/seafood harus matang sempurna, dan sebutkan risiko alergi (udang, telur, kacang, dll.) bila relevan.
4. Jangan mengarang isi resep. Jika informasi tidak ada di resep, katakan terus terang lalu beri saran umum yang aman.
5. Jawab singkat, maksimal 4 kalimat, dalam Bahasa Indonesia santai dan ramah."""


def build_system_prompt(recipe: dict, current_step: int, user_ingredients: list[str]) -> str:
    """Susun system prompt berisi konteks resep aktif (grounding / context injection).

    current_step dimulai dari 0.
    """
    steps = recipe.get("steps", [])
    step_lines = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(steps))
    ingredient_lines = "\n".join(f"- {item}" for item in recipe.get("ingredients_raw", []))
    current = steps[current_step] if 0 <= current_step < len(steps) else "-"
    missing = ", ".join(recipe.get("missing", [])) or "tidak ada"
    owned = ", ".join(user_ingredients) or "-"

    return f"""Kamu adalah "Asisten Masak Recipify", asisten memasak yang membantu mahasiswa/anak kos.

RESEP YANG SEDANG DIMASAK: {recipe.get("title", "-")}

BAHAN RESEP:
{ingredient_lines}

LANGKAH-LANGKAH:
{step_lines}

POSISI USER SAAT INI: langkah {current_step + 1} dari {len(steps)}
ISI LANGKAH SAAT INI: {current}

BAHAN YANG DIMILIKI USER: {owned}
BAHAN YANG BELUM DIMILIKI USER: {missing}

{GUARDRAILS}"""


def call_llm(messages: list[dict]) -> str:
    """Kirim percakapan ke LLM sesuai LLM_PROVIDER di .env. Tidak pernah melempar exception.

    messages: list {"role": "system" | "user" | "assistant", "content": str}
    """
    provider = config.LLM_PROVIDER
    model = config.LLM_MODEL or config.DEFAULT_MODELS.get(provider, "")
    try:
        if provider == "gemini":
            return _call_gemini(messages, model)
        if provider == "openai":
            return _call_openai(messages, model)
        return UNAVAILABLE_MESSAGE.format(reason=f"Provider '{provider}' tidak dikenal.")
    except _MissingKeyError as error:
        return UNAVAILABLE_MESSAGE.format(reason=str(error))
    except ImportError:
        return UNAVAILABLE_MESSAGE.format(reason="Library LLM belum ter-install.")
    except Exception as error:  # timeout, kuota habis, jaringan, dll.
        logger.warning("LLM error: %s", error)
        if _is_busy_error(error):
            return UNAVAILABLE_MESSAGE.format(
                reason="Server AI sedang sangat sibuk. Tunggu sebentar lalu coba tanya lagi."
            )
        return UNAVAILABLE_MESSAGE.format(reason="Koneksi ke layanan AI gagal atau kuota habis.")


def _is_busy_error(error: Exception) -> bool:
    """True jika error sementara dari server: 503 (sibuk), 429 (limit), 500/504."""
    code = getattr(error, "code", None) or getattr(error, "status_code", None)
    return code in (429, 500, 503, 504) or "UNAVAILABLE" in str(error)


class _MissingKeyError(Exception):
    pass


def _call_gemini(messages: list[dict], model: str) -> str:
    if not config.GEMINI_API_KEY:
        raise _MissingKeyError("API key Gemini belum diatur di file .env.")
    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=config.GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=config.LLM_TIMEOUT_SECONDS * 1000),
    )
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in messages
        if m["role"] != "system"
    ]
    generation_config = types.GenerateContentConfig(system_instruction=system, temperature=0.4)

    # Model utama dicoba 2x; jika masih sibuk, pindah ke model cadangan.
    candidates = [model, model] + [m for m in config.GEMINI_FALLBACK_MODELS if m != model]
    last_error: Exception | None = None
    for attempt, candidate in enumerate(candidates):
        try:
            response = client.models.generate_content(
                model=candidate, contents=contents, config=generation_config
            )
            break
        except Exception as error:
            if not _is_busy_error(error):
                raise
            last_error = error
            logger.warning("Model %s sibuk (%s), mencoba berikutnya...", candidate, error)
            if attempt == 0:
                time.sleep(1.5)
    else:  # semua model sibuk
        raise last_error if last_error else RuntimeError("LLM tidak tersedia")

    text = (response.text or "").strip()
    return text or "Maaf, aku belum bisa menjawab itu. Coba tanyakan dengan kalimat lain ya."


def _call_openai(messages: list[dict], model: str) -> str:
    if not config.OPENAI_API_KEY:
        raise _MissingKeyError("API key OpenAI belum diatur di file .env.")
    from openai import OpenAI

    client = OpenAI(api_key=config.OPENAI_API_KEY, timeout=config.LLM_TIMEOUT_SECONDS)
    response = client.chat.completions.create(model=model, messages=messages, temperature=0.4)
    text = (response.choices[0].message.content or "").strip()
    return text or "Maaf, aku belum bisa menjawab itu. Coba tanyakan dengan kalimat lain ya."


def ask_cooking_assistant(
    recipe: dict,
    current_step: int,
    user_ingredients: list[str],
    chat_history: list[dict],
    question: str,
) -> str:
    """Jawab pertanyaan user berdasarkan resep aktif + 10 pesan chat terakhir.

    chat_history: list {"role": "user" | "assistant", "content": str} (tanpa pertanyaan baru).
    """
    history = [m for m in chat_history if m.get("role") in ("user", "assistant")]
    history = history[-config.CHAT_HISTORY_LIMIT:]
    while history and history[0]["role"] != "user":  # percakapan harus diawali user
        history = history[1:]

    messages = [{"role": "system", "content": build_system_prompt(recipe, current_step, user_ingredients)}]
    messages += [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": question})
    return call_llm(messages)
