"""Download the official English OCR model, verified by SHA-256. No invoice is sent."""
import hashlib
import urllib.request
from pathlib import Path

URL = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/eng.traineddata'
SHA256 = '7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2'
target = Path(__file__).resolve().parent / 'tessdata' / 'eng.traineddata'
if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == SHA256:
    print('English OCR model already installed and verified.')
else:
    data = urllib.request.urlopen(URL, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise RuntimeError('Model checksum changed; inspect upstream before updating the pinned checksum.')
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)
    print('English OCR model downloaded and verified.')
