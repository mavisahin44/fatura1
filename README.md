# Satranç Notasyonu Görselden PGN'e

Bu araç, görseldeki satranç hamle notasyonunu OCR ile okuyup chess.com'a doğrudan yapıştırılabilir **PGN** formatına dönüştürür.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Not: Sisteminizde ayrıca `tesseract` kurulu olmalı.

## Kullanım

```bash
python chess_ocr_to_chesscom.py notasyon.png --copy
```

Ek seçenekler:

- `-o oyun.pgn`: PGN çıktısını dosyaya yazar.
- `--lang tur`: OCR dili (`eng`, `tur` vb).
- `--event "Turnuva Adı"`: PGN başlığında event alanını değiştirir.

Örnek:

```bash
python chess_ocr_to_chesscom.py ornek.jpg -o oyun.pgn --event "Kulüp Maçı" --copy
```

Üretilen çıktı chess.com'da **Import PGN** alanına yapıştırılabilir.
