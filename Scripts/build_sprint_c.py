"""Sprint C - Motion & Interactions (versi 4, final).

Membersihkan interaksi duplikat/salah pada P-03, lalu menambahkan
prototype navigasi (onClick → navigate) pada semua tombol prioritas.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get, walk_find  # noqa: E402

# ---- Page / frame IDs ----
P01 = 118730   # Landing
P02 = 119038   # Catalogue
P03 = 119471   # Product Detail
P04 = 120790   # AI Body Profiling
P05 = 120796   # Digital Bidding
P06 = 120568   # Checkout
P08 = 121551   # Wishlist
P09 = 121562   # Search
A01 = 121527   # Login
A02 = 121539   # Register

C_BG = "#FAFAFA"
C_SURFACE = "#FFFFFF"
C_BORDER = "#E5E7EB"
C_INK = "#0A0A0A"
C_BLUE = "#006AFF"


def create_node(node_type, parent=None, **props):
    p = {'type': node_type}
    if parent is not None:
        p['parent'] = parent
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        print(f'  ! create {node_type} failed: {res.get("error")}')
        return None
    nid = res['result']['id']
    if props:
        set_props = {'id': nid}
        set_props.update(props)
        sres = exec_cmd('node.set', set_props)
        if not sres.get('ok'):
            print(f'  ! node.set on {nid} failed: {sres.get("error")}')
    return nid


def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)


def create_text(characters, parent=None, **props):
    return create_node('TEXT', parent=parent, characters=characters, **props)


def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)


def add_interaction(layer_id, trigger, action_type, dest_id=None,
                    transition='smartAnimate', duration_ms=300, easing='easeOut'):
    params = {
        'id': layer_id,
        'trigger': {'type': trigger},
        'action': {'type': action_type},
        'transition': {'type': transition},
        'durationMs': duration_ms,
        'easing': easing,
    }
    if dest_id is not None:
        params['action']['dest'] = dest_id
    if action_type == 'navigate':
        params['action']['preserveScroll'] = False
    res = exec_cmd('proto.interaction.add', params)
    if not res.get('ok'):
        print(f'  ! interaction failed on {layer_id} ({trigger} → {action_type}): {res.get("error")}')
    else:
        print(f'  + {layer_id} [{trigger}] → {action_type} -> {dest_id}')
    return res


def clear_interactions(layer_id):
    res = exec_cmd('proto.interaction.clear', {'ids': [layer_id]})
    if not res.get('ok'):
        print(f'  ! clear failed on {layer_id}: {res.get("error")}')
    else:
        print(f'  - cleared interactions on {layer_id}')
    return res


def button(parent, x, y, label, w=160, h=40, variant="primary", name="Button"):
    if variant == "primary":
        fill = C_INK
        text_color = C_SURFACE
        stroke = None
    elif variant == "secondary":
        fill = None
        text_color = C_INK
        stroke = C_BORDER
    else:
        fill = "#F3F4F6"
        text_color = C_INK
        stroke = None
    props = {'x': x, 'y': y, 'width': w, 'height': h, 'cornerRadius': 9999}
    if fill:
        props['fill'] = fill
    if stroke:
        props['stroke'] = stroke
        props['strokeWeight'] = 1
    btn = create_frame(name, parent=parent, **props)
    if btn:
        create_text(label, parent=btn, x=0, y=0, width=w, height=h,
                    fontSize=14, fontStyle="Medium", textAlign="center",
                    textAlignVertical="middle", fill=text_color)
    return btn


# =====================================================================
# 0. Bersihkan interaksi salah/duplikat pada P-03
# =====================================================================
print('== 0. Bersihkan interaksi P-03 ===')
clear_interactions(119537)
clear_interactions(119547)

# =====================================================================
# 1. Buat tombol kustom yang hilang di A-01 / A-02
# =====================================================================
print()
print('== 1. Buat tombol kustom yang hilang ===')

login_card = 121530   # A-01 Login Card
reg_card = 121542     # A-02 Register Card

btn_masuk = button(login_card, x=40, y=360, label='Masuk', w=480, h=44,
                   variant='primary', name='Masuk')
btn_daftar_a01 = button(login_card, x=40, y=452, label='Daftar', w=480, h=44,
                        variant='secondary', name='Daftar')
print(f'  A-01: Masuk={btn_masuk}, Daftar={btn_daftar_a01}')

btn_daftar_a02 = button(reg_card, x=40, y=524, label='Daftar', w=480, h=44,
                        variant='primary', name='Daftar')
print(f'  A-02: Daftar={btn_daftar_a02}')

# =====================================================================
# 2. PROTOTYPE NAVIGASI
# =====================================================================
print()
print('== 2. Prototype navigasi (onClick → navigate) ===')

# P-01 hero
add_interaction(118769, 'onClick', 'navigate', dest_id=P02)     # Mulai Belanja → Katalog
add_interaction(118779, 'onClick', 'navigate', dest_id=A01)     # Jual Sekarang → Login
# P-01 CTA Banner 118669 sudah punya interaksi benar (→ P-02) dari run sebelumnya
# P-01 lelang & konsinyasi
add_interaction(118925, 'onClick', 'navigate', dest_id=P03)     # Ikut Lelang → Detail
add_interaction(118964, 'onClick', 'navigate', dest_id=A01)     # Pelajari Konsinyasi → Login

# P-02 & P-09 kartu "Beli" → Detail (P-03)
# P-02: tombol INSTANCE "Button" di dalam "Catalog Card 1-6"
for card in walk_find(P02, lambda n: (n.get('name') or '').startswith('Catalog Card')):
    for ch in card.get('children', []):
        if ch.get('type') == 'INSTANCE' and (ch.get('name') or '').lower() == 'button':
            add_interaction(ch['id'], 'onClick', 'navigate', dest_id=P03)
# P-09: tambah tombol "Beli" ke setiap kartu produk (belum ada)
for card in walk_find(P09, lambda n: (n.get('name') or '').startswith('Card:')):
    card_id = card['id']
    cb = card.get('absoluteBounds', {})
    cw = cb.get('width', 0)
    beli = button(card_id, x=4, y=494, label='Beli', w=cw - 8, h=44,
                  variant='primary', name='Beli')
    if beli:
        add_interaction(beli, 'onClick', 'navigate', dest_id=P03)

# P-03: kiri → Checkout (P-06), kanan → Bidding (P-05)
add_interaction(119537, 'onClick', 'navigate', dest_id=P06)
add_interaction(119547, 'onClick', 'navigate', dest_id=P05)

# A-01
if btn_masuk:
    add_interaction(btn_masuk, 'onClick', 'navigate', dest_id=P01)   # Masuk → Landing
if btn_daftar_a01:
    add_interaction(btn_daftar_a01, 'onClick', 'navigate', dest_id=A02)  # Daftar → Register

# A-02
if btn_daftar_a02:
    add_interaction(btn_daftar_a02, 'onClick', 'navigate', dest_id=P04)  # Daftar → AI Body Profiling (onboarding)

print()
print('Sprint C selesai.')
