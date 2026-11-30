"""Patch P-09 Search: foto asli pada kartu + tombol Beli di dalam kartu.

Idempoten: aman dijalankan berulang.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'img')
P09 = 121562

# card id -> (photo file, card name)
CARDS = {
    121580: 'photo-f115494787-960.webp',   # Vintage Carhartt Detroit Jacket
    121587: 'photo-f3445286-500.webp',     # Uniqlo U Oversized Crewneck
    121594: 'photo-f68400246-960.webp',    # Stussy Stock Hoodie
    121601: 'photo-f77209279-500.webp',    # Dickies 874 Work Pants
    121608: 'photo-f157873525-960.webp',   # Patagonia Retro-X Fleece
    121615: 'photo-f88203244-960.webp',    # Levi's 501 Original Vintage
}


def apply_photo(rect_id, filename):
    path = os.path.join(IMG, filename)
    if not os.path.exists(path):
        print(f'  ! file hilang: {path}')
        return
    res = exec_cmd('image.place', {'path': path, 'target': rect_id,
                                   'mode': 'fill'}, quiet=True)
    if res.get('ok'):
        print(f'  + foto {filename} → {rect_id}')
    else:
        print(f'  ! image.place gagal di {rect_id}: {res.get("error")}')


for card_id, (photo) in CARDS.items():
    card = node_get(card_id)
    if not card:
        print(f'  ! kartu {card_id} tidak ada')
        continue
    print(f'Kartu {card_id} {card.get("name")!r}')
    for ch in card.get('children', []):
        nm = ch.get('name') or ''
        if nm == 'Garment Photo':
            apply_photo(ch['id'], photo)
        elif nm == 'Beli':
            exec_cmd('node.set', {'id': ch['id'], 'x': 12, 'y': 372,
                                  'width': 366, 'height': 44}, quiet=True)
            print(f'  + tombol Beli {ch["id"]} → x12 y372 w366')
