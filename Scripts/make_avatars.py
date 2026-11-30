"""Avatar monogram untuk kartu OOTD (A-05).

Instance kartu tidak bisa ditambah layer, tetapi paint gambar di dalamnya bisa
diganti. Skrip ini menggambar monogram (inisial) dengan PIL lalu
menggantinya lewat image.replace.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd  # noqa: E402

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.shots', 'avatars')
BG = (239, 237, 232)
INK = (10, 10, 10)

AVATARS = {
    119817: ('Nadia Putri', 'NP'),
    119830: ('Bagas Pratama', 'BP'),
    119843: ('Dina Kusuma', 'DK'),
    119856: ('Raka Adhiya', 'RA'),
}


def draw(initials, path):
    size = 128
    im = Image.new('RGB', (size, size), BG)
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 48)
    except Exception:
        font = ImageFont.load_default()
    w = d.textlength(initials, font=font)
    d.text(((size - w) / 2, size / 2 - 30), initials, font=font, fill=INK)
    im.save(path)


os.makedirs(OUT, exist_ok=True)
for nid, (name, ini) in AVATARS.items():
    path = os.path.join(OUT, f'avatar-{nid}.png')
    draw(ini, path)
    res = exec_cmd('image.replace', {'id': nid, 'path': path}, quiet=True)
    print(f"{'ok ' if res.get('ok') else 'ERR'} {ini} ({name})")
