#!/usr/bin/env python3
"""Görseldeki satranç notasyonunu OCR ile okuyup chess.com için PGN üretir."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def extract_text_from_image(image_path: Path, lang: str = "eng") -> str:
    """OCR ile ham metin çıkarır.

    Gereksinimler:
      - pytesseract
      - opencv-python
      - sistemde tesseract binary
    """
    import cv2
    import pytesseract

    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(f"Görsel açılamadı: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=15)
    thresholded = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        15,
    )

    config = "--oem 3 --psm 6"
    return pytesseract.image_to_string(thresholded, lang=lang, config=config)


def normalize_notation(raw_text: str) -> str:
    """OCR çıktısını PGN uyumlu hamle metnine yaklaştırır."""
    text = raw_text.replace("\n", " ")

    replacements = {
        "—": "-",
        "–": "-",
        "…": "...",
        "0-0-0": "O-O-O",
        "0-0": "O-O",
        "o-o-o": "O-O-O",
        "o-o": "O-O",
        "+ +": "++",
        "ﬁ": "fi",
        "ﬂ": "fl",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    # OCR kaynaklı sık hatalar
    text = re.sub(r"\b([KQRBN])l\b", r"\1", text)  # örn. Nl -> N
    text = re.sub(r"\b([a-h])([0-9])([a-h])([0-9])\b", r"\1\2 \3\4", text)

    # Geçerli karakterler dışını temizle
    text = re.sub(r"[^a-zA-Z0-9\s\.\+\#=\-xO?!:/]", " ", text)

    # Hareket numarası biçimlerini normalize et (1 ) veya 1: -> 1.
    text = re.sub(r"\b(\d+)\s*[\):]\s*", r"\1. ", text)
    text = re.sub(r"\b(\d+)\.(\.?)\s*", lambda m: f"{m.group(1)}... " if m.group(2) else f"{m.group(1)}. ", text)

    # Çoklu boşlukları tekilleştir
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_pgn(moves_text: str, event: str = "OCR Import") -> str:
    """Hamle metninden chess.com'a yapıştırılabilir PGN üretir."""
    headers = [
        f'[Event "{event}"]',
        '[Site "?"]',
        '[Date "????.??.??"]',
        '[Round "?"]',
        '[White "?"]',
        '[Black "?"]',
        '[Result "*"]',
        "",
    ]

    moves = moves_text.strip()
    if not moves:
        raise ValueError("Hamle metni boş.")

    if not re.search(r"(?:1-0|0-1|1/2-1/2|\*)\s*$", moves):
        moves = f"{moves} *"

    return "\n".join(headers) + moves


def copy_to_clipboard(text: str) -> bool:
    try:
        import pyperclip

        pyperclip.copy(text)
        return True
    except Exception:
        return False


def convert_image_to_pgn(image_path: Path, lang: str = "eng", event: str = "OCR Import") -> str:
    raw = extract_text_from_image(image_path, lang=lang)
    normalized = normalize_notation(raw)
    return build_pgn(normalized, event=event)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Satranç notasyonunu görselden algılayıp chess.com için PGN üretir."
    )
    parser.add_argument("image", type=Path, help="Notasyon görseli")
    parser.add_argument("-o", "--output", type=Path, help="PGN dosya çıktısı")
    parser.add_argument("--lang", default="eng", help="Tesseract dil kodu (varsayılan: eng)")
    parser.add_argument("--event", default="OCR Import", help="PGN Event başlığı")
    parser.add_argument("--copy", action="store_true", help="PGN çıktısını panoya kopyalar")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pgn = convert_image_to_pgn(args.image, lang=args.lang, event=args.event)

    if args.output:
        args.output.write_text(pgn, encoding="utf-8")
        print(f"PGN dosyası yazıldı: {args.output}")
    else:
        print(pgn)

    if args.copy:
        copied = copy_to_clipboard(pgn)
        if copied:
            print("PGN panoya kopyalandı.")
        else:
            print("Panoya kopyalanamadı (pyperclip veya sistem panosu eksik olabilir).")


if __name__ == "__main__":
    main()
