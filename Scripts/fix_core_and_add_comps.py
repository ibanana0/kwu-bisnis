with open("tf_core.py") as f:
    src = f.read()

# Fix make_input to explicitly hide 'Input group addon' frame and stretch control text
old_make_input = """def make_input(placeholder, x=0, y=0, parent=None, width=280, rounded='Default', left_icon=None, value_text=None):
    props = {
        'Input group addon': False,
        'Input group control': True,
        'Roudness': rounded,
        'Text': 'Active' if value_text else 'Placeholder',
        'Left icon#1937:0': bool(left_icon),
        'Right icon#1928:10': False,
    }
    iid = create_instance(COMP_INPUT, x=x, y=y, parent=parent, props=props)
    n = node_get(iid)
    children = n.get('children', [])
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
    # Find control text node
    txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'control' in (t.get('name') or '').lower())
    if not txt_nodes:
        txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and t.get('visible', True) is not False)
    for tn in txt_nodes:
        node_set(tn['id'], characters=value_text or placeholder)
    node_set(iid, width=width)
    return iid"""

new_make_input = """def make_input(placeholder, x=0, y=0, parent=None, width=280, rounded='Default', left_icon=None, value_text=None, height=40):
    props = {
        'Input group addon': False,
        'Input group control': True,
        'Roudness': rounded,
        'Text': 'Active' if value_text else 'Placeholder',
        'Left icon#1937:0': bool(left_icon),
        'Right icon#1928:10': False,
    }
    iid = create_instance(COMP_INPUT, x=x, y=y, parent=parent, props=props)
    n = node_get(iid)
    children = n.get('children', [])
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
        vecs = walk_find(children[0]['id'], lambda v: v.get('type') == 'VECTOR')
        for v in vecs:
            node_set(v['id'], stroke='#71717A')
    # Explicitly hide Input group addon frame so it NEVER shows
    addons = walk_find(iid, lambda f: 'addon' in (f.get('name') or '').lower())
    for a in addons:
        node_set(a['id'], visible=False)
    # Find control text node and set cleanly
    txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'control' in (t.get('name') or '').lower())
    if not txt_nodes:
        txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'addon' not in (t.get('characters') or '').lower())
    for tn in txt_nodes:
        node_set(tn['id'], characters=value_text or placeholder, fill='#0A0A0A' if value_text else '#71717A')
    node_set(iid, width=width, height=height)
    return iid"""

old_make_btn = """    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
    if right_icon and len(children) >= 3 and right_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[2]['id'], 'component': ICONS[right_icon]})"""

new_make_btn = """    icon_color = '#FFFFFF' if variant == 'Default' else '#0A0A0A'
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
        for v in walk_find(children[0]['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke=icon_color)
    if right_icon and len(children) >= 3 and right_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[2]['id'], 'component': ICONS[right_icon]})
        for v in walk_find(children[2]['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke=icon_color)"""

assert old_make_input in src, "old_make_input not found"
assert old_make_btn in src, "old_make_btn not found"
src = src.replace(old_make_input, new_make_input).replace(old_make_btn, new_make_btn)
with open("tf_core.py", "w") as f:
    f.write(src)

print("Updated tf_core.py successfully.")

from tf_core import *
import json

with open("tf_registry.json") as f:
    reg = json.load(f)

exec_cmd('page.select', {'id': 117256})
doc = figcraft_call('document.inspect')['result']
curr = next(p for p in doc['pages'] if p['id'] == 117256)
board = next(ch['id'] for ch in curr['children'] if ch['name'] == 'ThriftFit Design System & Reusable Components')

# Fix the two Input instances and the Button instance on the Design System board
for ch in node_get(board).get('children', []):
    if ch['type'] == 'INSTANCE':
        full = node_get(ch['id'])
        if 'Input' in ch['name']:
            for a in walk_find(ch['id'], lambda f: 'addon' in (f.get('name') or '').lower()):
                node_set(a['id'], visible=False)
            node_set(ch['id'], height=40)
        if 'Button' in ch['name'] and full.get('componentProperties', {}).get('Right icon#2106:385'):
            children = full.get('children', [])
            if len(children) >= 3:
                for v in walk_find(children[2]['id'], lambda v: v.get('type') == 'VECTOR'):
                    node_set(v['id'], stroke='#FFFFFF')

# Add TF/FooterApple and TF/OOTDPostCard reusable components to Design System page (expand board height if needed)
node_set(board, height=2400)

# TF/OOTDPostCard (300 x 430)
ootd = create_frame("TF/OOTDPostCard", x=80, y=1180, width=300, height=430, fill="#FFFFFF", cornerRadius=18, stroke="#E4E4E7", strokeWeight=1)
ootd_img = create_rect("OOTD Photo", parent=ootd, x=12, y=12, width=276, height=280, fill="#F5F5F4", cornerRadius=14)
place_image(ootd_img, "/tmp/thriftfit_photos/Woman_wearing_trench_coat.jpg")
create_instance(COMP_AVATAR, x=14, y=306, parent=ootd)
create_text("Nadia Putri", parent=ootd, x=54, y=312, fontSize=13, fill="#0A0A0A")
create_text("Trench coat fit untuk kuliah pagi.", parent=ootd, x=14, y=346, fontSize=13, fill="#52525B", width=272)
# Heart counter + linked SKU chip
make_icon("heart", x=14, y=388, parent=ootd, size=16, stroke="#DC2626")
create_text("42", parent=ootd, x=36, y=388, fontSize=12, fill="#52525B")
sku_chip = create_frame("SKU Link Chip", parent=ootd, x=96, y=382, width=190, height=30, fill="#F5F5F4", cornerRadius=9999)
create_text("Beli Serupa · Rp 240.000", parent=sku_chip, x=14, y=8, fontSize=11, fill="#0A0A0A")

exec_cmd('select.set', {'ids': [ootd]})
r_ootd = exec_cmd('component.create')
reg['components']['TF/OOTDPostCard'] = r_ootd['result']['id'] if isinstance(r_ootd.get('result'), dict) and 'id' in r_ootd['result'] else ootd

# TF/FooterApple (1360 x 560) matching design-reference-main-2 (footer).jpeg
ft = create_frame("TF/FooterApple", x=80, y=1660, width=1360, height=560, fill="#FFFFFF", cornerRadius=32, stroke="#E4E4E7", strokeWeight=1)
# Top dark navy rounded CTA card (exact reference composition, clean deep slate-navy gradient, NO violet)
cta_card = create_frame(
    "Footer CTA Banner", parent=ft, x=48, y=44, width=1264, height=210, cornerRadius=24,
    fills=[{'type': 'linearGradient', 'stops': ['#1E3A5F', '#0B1320'], 'from': {'x': 0, 'y': 0}, 'to': {'x': 1, 'y': 1}}]
)
create_text("Pakaian bekas layak pakai, standar kualitas baru.", parent=cta_card, x=300, y=56, fontSize=32, fill="#FFFFFF", width=664, textAlign="center")
make_button("Mulai Belanja", x=552, y=124, parent=cta_card, variant="Outline", size="lg", rounded="Rounded", right_icon="chevron-right", width=160)

# Middle 4-column footer area
create_text("ThriftFit", parent=ft, x=64, y=296, fontSize=20, fill="#0A0A0A")
create_text("Resale-as-a-Service untuk pakaian preloved terkurasi dan tersterilisasi uap di Surakarta.", parent=ft, x=64, y=332, fontSize=13, fill="#71717A", width=260, lineHeight=20)
for idx, ic in enumerate(['mail', 'heart', 'shopping-bag']):
    sbox = create_frame(f"Social {idx}", parent=ft, x=64 + idx*38, y=390, width=30, height=30, fill="#FAFAFA", cornerRadius=8, stroke="#E4E4E7", strokeWeight=1)
    make_icon(ic, x=7, y=7, parent=sbox, size=15, stroke="#52525B")

cols = [
    ("Katalog", ["Atasan & Kemeja", "Outer & Blazer", "Celana Chino", "Lelang Harian"]),
    ("Layanan", ["Titip Jual RaaS", "AI Body Profiling", "Kurasi 10 Titik", "Hub UNS Kentingan"]),
    ("Perusahaan", ["Tentang ThriftFit", "Standar Eco-Laundry", "Bantuan & FAQ", "Hubungi Kami"]),
]
for ci, (ctitle, clinks) in enumerate(cols):
    cx = 410 + ci * 200
    create_text(ctitle, parent=ft, x=cx, y=296, fontSize=14, fill="#0A0A0A")
    for li, link in enumerate(clinks):
        create_text(link, parent=ft, x=cx, y=328 + li * 26, fontSize=13, fill="#71717A")

# Right column: Newsletter subscribe pill matching reference
create_text("Kurasi Mingguan", parent=ft, x=1010, y=296, fontSize=14, fill="#0A0A0A")
create_text("Dapatkan info drop terbaru dan item sesuai ukuranmu.", parent=ft, x=1010, y=326, fontSize=13, fill="#71717A", width=286, lineHeight=19)
make_input("Email address", x=1010, y=378, parent=ft, width=180, rounded="Rounded", height=40)
make_button("Daftar", x=1200, y=378, parent=ft, variant="Default", size="lg", rounded="Rounded", right_icon="chevron-right")

# Bottom soft grey copyright bar (exact reference match!)
cpy = create_frame("Copyright Bar", parent=ft, x=48, y=476, width=1264, height=48, fill="#F5F5F4", cornerRadius=12)
create_text("© 2026 ThriftFit UNS. Seluruh hak cipta dilindungi.", parent=cpy, x=20, y=16, fontSize=12, fill="#71717A")
create_text("Kebijakan Privasi   ·   Syarat & Ketentuan", parent=cpy, x=1000, y=16, fontSize=12, fill="#71717A")

exec_cmd('select.set', {'ids': [ft]})
r_ft = exec_cmd('component.create')
reg['components']['TF/FooterApple'] = r_ft['result']['id'] if isinstance(r_ft.get('result'), dict) and 'id' in r_ft['result'] else ft

with open("tf_registry.json", "w") as f:
    json.dump(reg, f, indent=2)

print("All reusable domain components created:", reg['components'])
