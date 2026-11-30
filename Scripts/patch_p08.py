"""Patch P-08 Wishlist: ganti empty-state dengan grid 3 item tersimpan.

Brief: P-08 = koleksi item yang di-save buyer, memakai C-PRODUCT-GRID.
Idempoten: kalau frame 'Saved Grid' sudah ada, skrip tidak membuat ulang.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get, walk_find  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'img')
P08 = 121551
P03 = 119471

C_BG = "#FAFAFA"
C_SURFACE = "#FFFFFF"
C_SURFACE_CARD = "#F3F4F6"
C_INK = "#0A0A0A"
C_INK_MUTED = "#71717A"
C_BORDER = "#E5E7EB"
C_EMERALD = "#065F46"
C_EMERALD_BG = "#ECFDF5"

ITEMS = [
    ("Vintage Carhartt Detroit Jacket", "Carhartt", "Rp 285.000",
     "98% Pas", "MINT", "photo-f115494787-960.webp"),
    ("Patagonia Retro-X Fleece", "Patagonia", "Rp 450.000",
     "96% Pas", "MINT", "photo-f157873525-960.webp"),
    ("Uniqlo U Oversized Crewneck", "Uniqlo", "Rp 95.000",
     "95% Pas", "VERY GOOD", "photo-f3445286-500.webp"),
]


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


def frame(name, parent, **props):
    return create_node('FRAME', parent, name=name, **props)


def text(chars, parent, **props):
    return create_node('TEXT', parent, characters=chars, **props)


def rect(name, parent, **props):
    return create_node('RECTANGLE', parent, name=name, **props)


def button(parent, x, y, label, w=160, h=40, name="Button"):
    b = frame(name, parent, x=x, y=y, width=w, height=h, cornerRadius=9999,
              fill=C_INK)
    if b:
        text(label, b, x=0, y=0, width=w, height=h, fontSize=14,
             fontStyle="Medium", textAlign="center",
             textAlignVertical="middle", fill=C_SURFACE)
    return b


def badge(parent, x, y, label, w=96, h=28, fill=C_EMERALD_BG, color=C_EMERALD):
    b = frame(f'Badge: {label}', parent, x=x, y=y, width=w, height=h,
              fill=fill, cornerRadius=9999)
    if b:
        text(label, b, x=0, y=0, width=w, height=h, fontSize=11,
             fontStyle="Medium", textAlign="center",
             textAlignVertical="middle", fill=color)
    return b


def card(parent, x, y, title, brand, price, fit_lbl, grade, photo):
    c = frame(f'Card: {title}', parent, x=x, y=y, width=390, height=430,
              fill=C_SURFACE, cornerRadius=20, stroke=C_BORDER, strokeWeight=1)
    if not c:
        return None
    ph = rect('Garment Photo', c, x=12, y=12, width=366, height=260,
              fill=C_SURFACE_CARD, cornerRadius=16)
    path = os.path.join(IMG, photo)
    if ph and os.path.exists(path):
        exec_cmd('image.place', {'path': path, 'target': ph, 'mode': 'fill'},
                 quiet=True)
    text(fit_lbl, c, x=20, y=20, fontSize=11, fontStyle="Medium",
         fill=C_EMERALD)
    text(grade, c, x=190, y=20, fontSize=11, fontStyle="Medium",
         fill=C_INK_MUTED)
    text(brand.upper(), c, x=16, y=285, fontSize=11, letterSpacing=1,
         fill=C_INK_MUTED)
    text(title, c, x=16, y=305, fontSize=16, fill=C_INK)
    text(price, c, x=16, y=338, fontSize=18, fill=C_INK)
    btn = button(c, 12, 372, 'Beli', w=366, h=44, name='Beli')
    if btn:
        exec_cmd('proto.interaction.add', {
            'id': btn,
            'trigger': {'type': 'onClick'},
            'action': {'type': 'navigate', 'dest': P03, 'preserveScroll': False},
            'transition': {'type': 'smartAnimate'},
            'durationMs': 300, 'easing': 'easeOut',
        })
    return c


# --- 1. sudah pernah dijalankan? ---
existing = walk_find(P08, lambda n: n.get('name') == 'Saved Grid')
if existing:
    print('P-08 sudah punya "Saved Grid" - patch dilewati.')
    sys.exit(0)

# --- 2. hapus empty state ---
for n in walk_find(P08, lambda n: n.get('name') == 'Empty State'):
    exec_cmd('edit.delete', {'ids': [n['id']]})
    print(f"- Empty State {n['id']} dihapus")

# --- 3. rapikan sort bar ---
for n in walk_find(P08, lambda n: n.get('type') == 'TEXT'
                   and 'Urutkan' in (n.get('characters') or '')):
    exec_cmd('node.set', {'id': n['id'], 'characters':
                          '3 item tersimpan · 1 turun harga'})
    sortbar = node_get(n['id'])
    parent = None
    for p in walk_find(P08, lambda p: any(
            (ch.get('id') == n['id']) for ch in p.get('children', []))):
        parent = p
        break
    if parent:
        text('Urutkan: Terbaru disimpan ▾', parent['id'], x=980, y=17,
             fontSize=14, fill='#006AFF', fontStyle='Medium')
    break

# --- 4. grid 3 kartu ---
grid = frame('Saved Grid', P08, x=80, y=262, width=1280, height=430, clip=False)
for i, item in enumerate(ITEMS):
    card(grid, i * 445, 0, *item)

# --- 5. catatan kecil di bawah grid ---
note = frame('Saved Note', P08, x=80, y=716, width=1280, height=56,
             fill=C_SURFACE, cornerRadius=14, stroke=C_BORDER, strokeWeight=1)
text('Item tersimpan tidak dijamin stoknya. Checkout cepat sebelum diambil pembeli lain.',
     note, x=20, y=18, fontSize=14, fill=C_INK_MUTED)

exec_cmd('node.set', {'id': P08, 'height': 820})
print('P-08 Wishlist: grid 3 item + catatan bawah dibuat.')
