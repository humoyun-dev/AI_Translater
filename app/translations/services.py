import os
import asyncio
from typing import List, Optional

import httpx
from docx import Document
from pdfminer.high_level import extract_text as pdf_extract_text

from .utils import ensure_dirs, OUTPUTS_DIR, timestamped_filename


HF_API_URL = "https://api-inference.huggingface.co/models/facebook/nllb-200-distilled-600M"
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")


def extract_text_from_docx(file_path: str) -> str:
    doc = Document(file_path)
    paras = [p.text for p in doc.paragraphs]
    return "\n".join(paras)


def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".docx":
        return extract_text_from_docx(file_path)
    if ext == ".pdf":
        return pdf_extract_text(file_path) or ""
    raise ValueError(f"Unsupported file type: {ext}. Only .docx and .pdf are supported.")


def chunk_text(text: str, max_len: int = 800) -> List[str]:
    words = text.split()
    chunks = []
    current: List[str] = []
    current_len = 0
    for w in words:
        wl = len(w) + 1
        if current_len + wl > max_len and current:
            chunks.append(" ".join(current))
            current = [w]
            current_len = wl
        else:
            current.append(w)
            current_len += wl
    if current:
        chunks.append(" ".join(current))
    return chunks


def _map_lang(lang: str) -> str:
    # Simple mapping: allow common aliases to NLLB ISO codes
    m = {
        "en": "eng_Latn",
        "english": "eng_Latn",
        "uz": "uzn_Latn",
        "uzbek": "uzn_Latn",
        "ru": "rus_Cyrl",
        "russian": "rus_Cyrl",
        "tr": "tur_Latn",
    }
    return m.get(lang.strip().lower(), lang)


async def _hf_translate_chunk(client: httpx.AsyncClient, chunk: str, src_lang: str, tgt_lang: str, genre: str) -> str:
    if not HF_API_TOKEN:
        # For local/dev without token, return original text as a no-op fallback
        return chunk

    prompt = (
        "You are a professional literary translator AI.\n"
        f"Translate the given text from {src_lang} to {tgt_lang} while keeping the original meaning, emotional tone, and writing style.\n"
        f'The book’s genre is: "{genre}".\n'
        "Preserve structure, dialogues, and cultural nuances.\n"
        "Return only the translated text, no explanations.\n\n"
        f"Text:\n{chunk}"
    )

    headers = {"Authorization": f"Bearer {HF_API_TOKEN}", "Content-Type": "application/json"}
    # For NLLB we can include hint tokens, but HF generic text-generation might just use the prompt
    payload = {"inputs": prompt}
    for attempt in range(3):
        try:
            resp = await client.post(HF_API_URL, json=payload, headers=headers, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            # HF inference returns list[{'generated_text': '...'}] or similar
            if isinstance(data, list) and data and "generated_text" in data[0]:
                return data[0]["generated_text"].strip()
            # Some pipelines return dicts
            if isinstance(data, dict) and "generated_text" in data:
                return data["generated_text"].strip()
            # Fallback: try extracting text-like content
            return str(data)
        except (httpx.HTTPError, httpx.ReadTimeout) as e:
            if attempt == 2:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))


async def translate_text(chunk: str, src_lang: str, tgt_lang: str, genre: str, client: Optional[httpx.AsyncClient] = None) -> str:
    manage = False
    if client is None:
        client = httpx.AsyncClient()
        manage = True
    try:
        return await _hf_translate_chunk(client, chunk, _map_lang(src_lang), _map_lang(tgt_lang), genre)
    finally:
        if manage:
            await client.aclose()


def create_translated_docx(text: str) -> str:
    ensure_dirs()
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    out_file = timestamped_filename("translated", "translated.docx")
    out_path = OUTPUTS_DIR / out_file
    doc.save(out_path)
    return str(out_path)


async def process_translation(file_path: str, source_lang: str, target_lang: str, genre: str) -> str:
    """End-to-end translation: read docx, chunk, translate sequentially with retries, and write output docx.

    Returns the output file path.
    """
    text = extract_text(file_path)
    chunks = chunk_text(text)

    translated_chunks: List[str] = []
    async with httpx.AsyncClient() as client:
        for ch in chunks:
            # retry per chunk
            for attempt in range(3):
                try:
                    translated = await translate_text(ch, source_lang, target_lang, genre, client)
                    translated_chunks.append(translated)
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    await asyncio.sleep(1.0 * (attempt + 1))

    final_text = "\n\n".join(translated_chunks)
    out_path = create_translated_docx(final_text)
    return out_path
