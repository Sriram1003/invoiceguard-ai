# Local OCR language data

Run `python setup_ocr.py` from backend to download the English model from the official `tesseract-ocr/tessdata_fast` project. This makes a model download only; documents never leave the machine. The binary is Git-ignored and SHA-256 checked by the setup script.

Source: https://github.com/tesseract-ocr/tessdata_fast
License: Apache-2.0, https://github.com/tesseract-ocr/tessdata_fast/blob/main/LICENSE

PyMuPDF's bundled OCR support uses this language data directly; a separate Tesseract command-line executable was not needed on the tested Windows installation. Set `TESSDATA_PREFIX` to use an alternative local language-data folder.
