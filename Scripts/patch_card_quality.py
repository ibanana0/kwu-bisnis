"""Kualitas kartu P-08 / P-09: foto yang benar + badge pill putih.

- Foto dipilih per nama produk (denim jacket, knit, hoodie, work pants,
  windbreaker, jeans) dari hasil pencarian Wikimedia Commons.
- Badge fit & grade diubah dari teks telanjang di atas foto menjadi pill putih
  agar terbaca di semua foto.

Idempoten.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get, walk_find  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'img')

P08 = 121551
P09 = 121562

C_SURFACE = "#FFFFFF"
C_INK_MUTED = "#71717A"
C_EMERALD = "#065F46"

PHOTOS = {
    'Vintage Carhartt Detroit Jacket': 'photo-f115494787-960.webp',
    'Uniqlo U Oversized Crewneck': 'photo-f357888-960.webp',
    'Stussy Stock Hoodie': 'photo-f113057197-960.webp',
    'Dickies 874 Work Pants': 'photo-f59495809-960.webp',
    'Patagonia Retro-X Fleece': 'photo-f10859211-crop.webp',
    "Levi's 501 Original Vintage": 'photo-f144070398-crop.webp',
}

LABELS = {
    'Vintage Carhartt Detroit Jacket': ('98% Pas', 'MINT'),
    'Uniqlo U Oversized Crewneck': ('95% Pas', 'VERY GOOD'),
    'Stussy Stock Hoodie': ('92% Agak Longgar', 'MINT'),
    'Dickies 874 Work Pants': ('99% Pas', 'MINT'),
    'Patagonia Retro-X Fleece': ('96% Pas', 'MINT'),
    "Levi's 501 Original Vintage": ('94% Pas', 'VERY GOOD'),
}


def create_node(node_type, parent=None, **props):
    p = {'type': node_type}
    if parent is not None:
        p['parent'] = parent
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        print(f'  ! create {node_type} gagal: {res.get("error")}')
        return None
    nid = res['result']['id']
    if props:
        sp = {'id': nid}
        sp.update(props)
        exec_cmd('node.set', sp, quiet=True)
    return nid


def pill(parent, x, y, label, w, color):
    b = create_node('FRAME', parent, x=x, y=y, width=w, height=28,
                    fill=C_SURFACE, cornerRadius=9999,
                    name=f'Badge: {label}')
    if b:
        create_node('TEXT', b, characters=label, x=0, y=0, width=w,
                    height=28, fontSize=11, fontStyle='Medium',
                    textAlign='center', textAlignVertical='middle',
                    fill=color)
    return b


def patch_card(card):
    name = card.get('name') or ''
    title = name.replace('Card: ', '')
    card_id = card['id']
    cb = card.get('absoluteBounds', {})
    top = cb.get('y', 0)

    # --- foto ---
    photo = PHOTOS.get(title)
    if photo:
        path = os.path.join(IMG, photo)
        if os.path.exists(path):
            for ch in card.get('children', []):
                if ch.get('name') == 'Garment Photo':
                    res = exec_cmd('image.replace', {'id': ch['id'],
                                                     'path': path}, quiet=True)
                    if not res.get('ok'):
                        exec_cmd('image.place', {'path': path,
                                                 'target': ch['id'],
                                                 'mode': 'fill'}, quiet=True)
                    print(f'  + foto {title[:34]:34} → {photo}')
                    break

    # --- badge pill ---
    top_texts = []
    has_pill = False
    for ch in card.get('children', []):
        if (ch.get('name') or '').startswith('Badge: '):
            has_pill = True
        if ch.get('type') == 'TEXT':
            cy = ch.get('absoluteBounds', {}).get('y', 0) - top
            if 8 <= cy <= 40:
                top_texts.append(ch)

    if has_pill:
        return
    if len(top_texts) == 2:
        fit_t, grade_t = sorted(
            top_texts, key=lambda n: n.get('absoluteBounds', {}).get('x', 0))
        fit_lbl = fit_t.get('characters') or ''
        grade_lbl = grade_t.get('characters') or ''
        exec_cmd('edit.delete', {'ids': [fit_t['id'], grade_t['id']]})
    else:
        fit_lbl, grade_lbl = LABELS.get(title, ('', ''))
    if not fit_lbl:
        return
    pill(card_id, 16, 16, fit_lbl, 112, C_EMERALD)
    pill(card_id, 258, 16, grade_lbl, 116, C_INK_MUTED)
    print(f'  + badge pill {fit_lbl} / {grade_lbl}')


for page, label in ((P08, 'P-08'), (P09, 'P-09')):
    cards = walk_find(page, lambda n: (n.get('name') or '').startswith('Card:'))
    print(f'== {label}: {len(cards)} kartu')
    for c in cards:
        patch_card(c)

# --- lebarkan pill yang teksnya panjang ("92% Agak Longgar") ---
for page in (P08, P09):
    for b in walk_find(page, lambda n: (n.get('name') or '').startswith('Badge: ')):
        chars = ''
        for ch in b.get('children', []):
            if ch.get('type') == 'TEXT':
                chars = ch.get('characters') or ''
        want = max(112, int(len(chars) * 7.2) + 24)
        if want > b.get('width', 0):
            exec_cmd('node.set', {'id': b['id'], 'width': want})
            for ch in b.get('children', []):
                if ch.get('type') == 'TEXT':
                    exec_cmd('node.set', {'id': ch['id'], 'width': want})
