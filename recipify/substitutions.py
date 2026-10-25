"""Knowledge base substitusi bahan (rule-based)."""

from __future__ import annotations

# Kunci = nama bahan hasil normalisasi; nilai = daftar pengganti (paling disarankan dulu).
SUBSTITUTIONS: dict[str, list[str]] = {
    "jeruk nipis": ["cuka", "jeruk lemon", "asam jawa"],
    "jeruk lemon": ["jeruk nipis", "cuka"],
    "lemon": ["jeruk nipis", "cuka"],
    "cuka": ["jeruk nipis", "jeruk lemon"],
    "asam jawa": ["jeruk nipis", "tomat"],
    "santan": ["susu cair", "susu evaporasi", "krim kental"],
    "susu cair": ["santan", "susu bubuk + air", "susu kental manis + air"],
    "kecap manis": ["kecap asin + gula merah", "kecap asin + gula"],
    "kecap asin": ["kecap manis + sedikit garam", "kecap ikan"],
    "kecap ikan": ["kecap asin", "garam + sedikit terasi"],
    "saus tiram": ["kecap asin + sedikit gula", "kecap manis + kecap asin"],
    "saus tomat": ["tomat segar dihaluskan + gula", "saus sambal"],
    "saus sambal": ["cabai dihaluskan + saus tomat", "sambal botolan"],
    "bawang bombay": ["bawang merah", "daun bawang"],
    "bawang merah": ["bawang bombay", "bawang merah goreng"],
    "bawang putih": ["bawang putih bubuk"],
    "daun bawang": ["bawang bombay", "seledri"],
    "seledri": ["daun bawang", "peterseli"],
    "mentega": ["margarin", "minyak goreng"],
    "margarin": ["mentega", "minyak goreng"],
    "tepung maizena": ["tepung tapioka", "tepung terigu"],
    "tepung tapioka": ["tepung maizena", "tepung sagu"],
    "tepung terigu": ["tepung beras", "tepung bumbu serbaguna"],
    "tepung beras": ["tepung terigu", "tepung tapioka"],
    "tepung roti": ["remahan biskuit tawar", "tepung terigu"],
    "gula merah": ["gula + sedikit kecap manis", "gula aren"],
    "cabai rawit": ["cabai merah", "cabai bubuk", "saus sambal"],
    "cabai merah": ["cabai rawit (lebih pedas)", "paprika merah", "cabai bubuk"],
    "cabai": ["cabai bubuk", "saus sambal"],
    "tomat": ["saus tomat", "asam jawa"],
    "keju": ["susu bubuk", "mayones"],
    "mayones": ["kuning telur + minyak + cuka", "yogurt tawar"],
    "susu kental manis": ["susu cair + gula"],
    "serai": ["kulit jeruk nipis", "daun jeruk"],
    "lengkuas": ["jahe (sedikit)"],
    "jahe": ["lengkuas", "jahe bubuk"],
    "kunyit": ["kunyit bubuk"],
    "kemiri": ["kacang mete", "kacang tanah sangrai"],
    "daun salam": ["daun jeruk"],
    "daun jeruk": ["daun salam", "kulit jeruk nipis"],
    "kemangi": ["daun mint", "daun jeruk"],
    "terasi": ["kecap ikan", "petis udang"],
    "minyak wijen": ["minyak goreng + wijen sangrai"],
    "ayam": ["tahu", "tempe", "jamur"],
    "daging sapi": ["daging ayam", "jamur", "tempe"],
    "daging kambing": ["daging sapi"],
    "udang": ["ayam", "cumi", "tahu"],
    "tahu": ["tempe", "telur"],
    "tempe": ["tahu", "jamur"],
    "telur": ["tahu sutra (untuk tumisan)", "tepung + air (untuk adonan)"],
}


def suggest_substitutes(ingredient: str) -> list[str]:
    """Kembalikan saran pengganti untuk satu bahan (list kosong jika tidak ada aturan).

    Jika tidak ada aturan persis, dipakai aturan dengan nama paling panjang yang menjadi
    awalan bahan tersebut (contoh: "cabai rawit merah" -> aturan "cabai rawit").
    """
    name = ingredient.strip().lower()
    if name in SUBSTITUTIONS:
        return SUBSTITUTIONS[name]
    candidates = [key for key in SUBSTITUTIONS if name.startswith(key + " ")]
    if candidates:
        return SUBSTITUTIONS[max(candidates, key=len)]
    return []
