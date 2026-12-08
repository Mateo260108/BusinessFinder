import json
import os
import sqlite3
import threading
import time
from deep_translator import MyMemoryTranslator

universal_terms_file = "storage/universal_terms.json"
db_file = "storage/translation_cache.db"

_db_lock = threading.Lock()

LANG_LOCALE_MAP = {
    "en": "en-GB",
    "es": "es-ES",
    "ca": "ca-ES",
    "eu": "eu-ES",
    "gl": "gl-ES",
    "fr": "fr-FR",
    "de": "de-DE",
    "it": "it-IT",
    "pt": "pt-PT",
    "is": "is-IS",
    "nl": "nl-NL",
    "no": "nb-NO",
    "sv": "sv-SE",
    "da": "da-DK",
    "fi": "fi-FI",
    "ga": "ga-IE",
    "cy": "cy-GB",
    "lb": "lb-LU",
    "fo": "fo-FO",
}


def load_json_dict(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


universal_terms = load_json_dict(universal_terms_file)


def _get_connection(db_path=db_file):
    parent_dir = os.path.dirname(db_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS translation_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_lang TEXT NOT NULL,
            target_lang TEXT NOT NULL,
            term TEXT NOT NULL,
            translated_term TEXT NOT NULL,
            UNIQUE(source_lang, target_lang, term)
        )
        """
    )
    conn.commit()
    return conn


def get_cached_translation(src, dst, term, db_path=db_file):
    """Verifica si la traducción ya existe en el .db y la devuelve; si no, None."""
    with _db_lock:
        try:
            with _get_connection(db_path) as conn:
                row = conn.execute(
                    """
                    SELECT translated_term
                    FROM translation_cache
                    WHERE source_lang = ? AND target_lang = ? AND term = ?
                    """,
                    (src, dst, term),
                ).fetchone()
                return row[0] if row else None
        except Exception:
            return None


def save_cached_translation(src, dst, term, translated_term, db_path=db_file):
    """Guarda o actualiza una traducción válida en el .db."""
    with _db_lock:
        try:
            with _get_connection(db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO translation_cache (source_lang, target_lang, term, translated_term)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(source_lang, target_lang, term)
                    DO UPDATE SET translated_term = excluded.translated_term
                    """,
                    (src, dst, term, translated_term),
                )
                conn.commit()
        except Exception:
            pass


def _to_mymemory_lang(lang_code, fallback="en-GB"):
    clean = str(lang_code or "").strip().lower()
    if not clean or clean == "auto":
        return fallback
    return LANG_LOCALE_MAP.get(clean, clean)


def _call_translation_engine(text, src, dst):
    src_locale = _to_mymemory_lang(src, fallback="en-GB")
    dst_locale = _to_mymemory_lang(dst, fallback="en-GB")
    translator = MyMemoryTranslator(source=src_locale, target=dst_locale)
    return translator.translate(text)


def normalize_langs(langs):
    if isinstance(langs, str):
        raw = [langs]
    elif isinstance(langs, (list, tuple, set)):
        raw = list(langs)
    else:
        raw = []

    normalized = []
    for item in raw:
        code = str(item or "").strip().lower()
        if code and code not in normalized:
            normalized.append(code)
    return normalized


def get_universal_terms(group_name, langs=None, ordered_keys=None):
    group_data = universal_terms.get(group_name, {})
    if not isinstance(group_data, dict):
        return []

    target_langs = normalize_langs(langs) or ["en"]
    keys = [str(k).strip().lower() for k in (ordered_keys or []) if str(k).strip()]
    if not keys:
        keys = list(group_data.keys())

    terms = []
    seen = set()

    def _add(val):
        clean = str(val or "").strip().lower()
        if clean and clean not in seen:
            seen.add(clean)
            terms.append(clean)

    for key in keys:
        entry = group_data.get(key)
        if isinstance(entry, dict):
            for lang in target_langs:
                if lang in entry:
                    _add(entry[lang])
        elif key in group_data:
            _add(key)

    return terms


def email_terms_translated(langs):
    discard = get_universal_terms("discard_terms", langs=langs)
    priority = get_universal_terms("max_priority_terms", langs=langs)
    return discard, priority


def translate_term(term, source_lang, target_lang):
    clean_term = str(term or "").strip().lower()
    src = str(source_lang or "").strip().lower()
    dst = str(target_lang or "").strip().lower()

    if not clean_term or not dst or src == dst:
        return clean_term

    cache_src = src or "auto"
    cached = get_cached_translation(cache_src, dst, clean_term)
    if cached is not None:
        return cached

    result = None
    for attempt in range(2):
        try:
            translated = _call_translation_engine(clean_term, src, dst)
            candidate = str(translated or "").strip().lower()
            if candidate and not candidate.startswith("mymemory warning"):
                result = candidate
                break
        except Exception as e:
            if attempt == 0:
                time.sleep(1.5)
            else:
                print(f"[Translate warning] '{clean_term}' ({src}->{dst}): {e}")

    if not result:
        return clean_term

    save_cached_translation(cache_src, dst, clean_term, result)
    time.sleep(0.2)
    return result


def expand_keywords(raw_keywords, input_lang="en", local_langs=None):
    if not raw_keywords:
        return []

    source = str(input_lang or "en").strip().lower() or "en"
    territory_langs = normalize_langs(local_langs)

    target_langs = []
    for lang in ([source] + territory_langs):
        if lang and lang not in target_langs:
            target_langs.append(lang)

    expanded = []
    seen = set()

    def _add(val):
        clean = str(val or "").strip().lower()
        if clean and clean not in seen:
            seen.add(clean)
            expanded.append(clean)

    for raw_kw in raw_keywords:
        term = str(raw_kw or "").strip().lower()
        if not term:
            continue

        _add(term)
        for lang in target_langs:
            if lang == source:
                continue
            tr = translate_term(term, source, lang)
            _add(tr)

    return expanded