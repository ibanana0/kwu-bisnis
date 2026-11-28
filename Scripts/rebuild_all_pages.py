import json
from tf_core import *

with open("tf_registry.json") as f:
    reg = json.load(f)

VARS = reg["vars"]
COMPS = reg["components"]

PHOTOS = {
    "hero_portrait": "/tmp/thriftfit_photos/Woman_wearing_trench_coat.jpg",
    "hero_studio": "/tmp/thriftfit_photos/Premium_Pure_Cotton_Shirts_and_Trousers_for_Men.jpg",
    "hero_crop1": "/tmp/thriftfit_photos/Denim_jacket_details.jpg",
    "hero_crop2": "/tmp/thriftfit_photos/Teba_jacket.jpg",
    "teba": "/tmp/thriftfit_photos/Teba_jacket.jpg",
    "navy_blazer": "/tmp/thriftfit_photos/Blue_tailored_jacket.jpg",
    "teal_blazer": "/tmp/thriftfit_photos/Turquoise_vintage_Polo_Ralph_Lauren_blazer.jpg",
    "chino": "/tmp/thriftfit_photos/Chino_pants.jpg",
    "flannel": "/tmp/thriftfit_photos/Flannel_Shirt_For_Abi.jpg",
    "shirt_studio": "/tmp/thriftfit_photos/Premium_Pure_Cotton_Shirts_and_Trousers_for_Men.jpg",
    "denim_man": "/tmp/thriftfit_photos/Man_wearing_blue_denim_shirt_with_rolled_sleeves,_tan_chinos_1.jpg",
    "leather_detail": "/tmp/thriftfit_photos/Black_worn_leather_jacket_detail_1.jpg",
    "trench": "/tmp/thriftfit_photos/Woman_wearing_trench_coat.jpg",
    "store_rack": "/tmp/thriftfit_photos/Clothing_racks_in_second_hand_shop,_Prague.jpg",
}

def clear_page(pid):
    exec_cmd('page.select', {'id': pid})
    doc = figcraft_call('document.inspect')['result']
    curr = next(p for p in doc['pages'] if p['id'] == pid)
    ids = [ch['id'] for ch in curr.get('children', [])]
    if ids:
        exec_cmd('select.set', {'ids': ids})
        exec_cmd('edit.delete')

def override_product_card(inst_id, brand, title, price, fit_pct, grade_txt, photo_path, biddable=True):
    node = node_get(inst_id)
    for ch in node.get('children', []):
        cname = ch.get('name', '')
        cid = ch['id']
        if cname == 'Garment Photo':
            place_image(cid, photo_path)
        elif cname == 'Fit Badge':
            txts = walk_find(cid, lambda t: t.get('type') == 'TEXT')
            if txts:
                node_set(txts[0]['id'], characters=fit_pct)
            dots = walk_find(cid, lambda e: e.get('type') == 'ELLIPSE')
            if dots and '8' in fit_pct and not fit_pct.startswith('9'):
                node_set(dots[0]['id'], fill="#D97706")
        elif cname == 'Grade Badge':
            txts = walk_find(cid, lambda t: t.get('type') == 'TEXT')
            if txts:
                node_set(txts[0]['id'], characters=grade_txt)
        elif ch.get('type') == 'TEXT':
            full = node_get(cid)
            chars = full.get('characters', '')
            if chars == 'Massimo Dutti':
                node_set(cid, characters=brand)
            elif chars == 'Wool Tailored Teba Jacket':
                node_set(cid, characters=title)
            elif chars == 'Rp 285.000':
                node_set(cid, characters=price)
            elif chars == 'Bisa Tawar':
                node_set(cid, characters="Bisa Tawar" if biddable else "Harga Pas", fill="#006AFF" if biddable else "#71717A")

def override_ootd_card(inst_id, author, caption, likes, item_chip, photo_path):
    node = node_get(inst_id)
    for ch in node.get('children', []):
        cname = ch.get('name', '')
        cid = ch['id']
        if cname == 'OOTD Photo':
            place_image(cid, photo_path)
        elif cname == 'SKU Link Chip':
            txts = walk_find(cid, lambda t: t.get('type') == 'TEXT')
            if txts:
                node_set(txts[0]['id'], characters=item_chip)
        elif ch.get('type') == 'TEXT':
            full = node_get(cid)
            chars = full.get('characters', '')
            if chars == 'Nadia Putri':
                node_set(cid, characters=author)
            elif chars.startswith('Trench coat'):
                node_set(cid, characters=caption)
            elif chars == '42':
                node_set(cid, characters=likes)

def build_navbar(parent, active_role="Pembeli", show_search=True):
    nav = create_frame("AppShell Top Header", parent=parent, x=0, y=0, width=1440, height=72, fill="#FFFFFF", stroke="#E4E4E7", strokeBottomWeight=1)
    # Left Brand + Nav Links (clean, airy, zero overlap)
    create_text("ThriftFit", parent=nav, x=80, y=22, fontSize=22, fill="#0A0A0A", letterSpacing="-2%")
    links = ["Katalog", "Lelang", "Titip Jual", "ThriftAlbum"]
    for i, lnk in enumerate(links):
        create_text(lnk, parent=nav, x=210 + i * 94, y=27, fontSize=14, fill="#0A0A0A" if i == 0 else "#71717A")
    if show_search:
        make_input("Cari blazer, kemeja...", x=600, y=16, parent=nav, width=240, rounded="Rounded", left_icon="search", height=40)
    # Demo Role Switcher Pill [Pembeli | Penjual | Kurator]
    rp = create_frame("Role Switcher", parent=nav, x=870, y=18, width=264, height=36, fill="#F5F5F4", cornerRadius=9999, stroke="#E4E4E7", strokeWeight=1)
    roles = [("Pembeli", 14, 72), ("Penjual", 96, 72), ("Kurator", 178, 72)]
    for rname, rx, rw in roles:
        if rname == active_role:
            pill = create_frame(f"Role {rname}", parent=rp, x=rx-8, y=4, width=rw, height=28, fill="#FFFFFF", cornerRadius=9999)
            create_text(rname, parent=pill, x=14, y=6, fontSize=12, fill="#0A0A0A")
        else:
            create_text(rname, parent=rp, x=rx+6, y=10, fontSize=12, fill="#71717A")
    # Right Icons (Bell, Bag, Avatar)
    make_icon("bell", x=1164, y=26, parent=nav, size=18, stroke="#52525B")
    make_icon("shopping-bag", x=1206, y=26, parent=nav, size=18, stroke="#52525B")
    make_button("Masuk", x=1248, y=18, parent=nav, variant="Default", size="default", rounded="Rounded", width=112)
    return nav

# Fix Footer CTA Banner solid navy fill on master component so instances render cleanly
exec_cmd('page.select', {'id': 117256})
ft_node = node_get(COMPS['TF/FooterApple'])
for ch in ft_node.get('children', []):
    if ch.get('name') == 'Footer CTA Banner':
        node_set(ch['id'], fill="#0D1B2A")
        for sub in node_get(ch['id']).get('children', []):
            if sub.get('type') == 'TEXT':
                node_set(sub['id'], x=300, y=52, width=664, textAlign="center", fill="#FFFFFF")
            elif sub.get('type') == 'INSTANCE':
                node_set(sub['id'], fill="#FFFFFF")

# =========================================================================
# PAGE 1: BUYER EXPERIENCE (P-01, P-02, P-03) -> ID 117671
# =========================================================================
print("Rebuilding Page 1: Buyer Experience (117671)...")
clear_page(117671)

# --- P-01: Landing Page (1440 x 3560) ---
p01 = create_frame("P-01: Landing Page", x=0, y=0, width=1440, height=3560, fill="#FAFAFA", clip=True)
build_navbar(p01, active_role="Pembeli", show_search=True)

# 1. Hero Section (y=72..900, 828px tall -> fills 1440x900 viewport cleanly!)
hero = create_frame("Hero Section", parent=p01, x=0, y=72, width=1440, height=828, fill="#FFFFFF")
create_text("Busana Preloved\nTerkurasi, Pas\ndi Ukuranmu.", parent=hero, x=80, y=96, fontSize=64, fill="#0A0A0A", lineHeight=70, letterSpacing="-3%")
create_text("Setiap helai melalui kurasi sepuluh titik, sterilisasi uap eco-laundry, dan pencocokan ukuran flat-lay berbasis AI.", parent=hero, x=80, y=336, fontSize=17, fill="#52525B", width=480, lineHeight=26)
make_button("Mulai Belanja", x=80, y=432, parent=hero, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=168)
make_button("Titip Jual", x=264, y=432, parent=hero, variant="Outline", size="lg", rounded="Rounded", width=132)

# COUTURE asymmetric small editorial thumbnails tucked at bottom of left hero
crop1 = create_rect("Hero Detail Crop 1", parent=hero, x=80, y=540, width=140, height=180, fill="#F5F5F4", cornerRadius=14)
place_image(crop1, PHOTOS["hero_crop1"])
crop2 = create_rect("Hero Detail Crop 2", parent=hero, x=236, y=576, width=176, height=196, fill="#F5F5F4", cornerRadius=14)
place_image(crop2, PHOTOS["hero_crop2"])

# Right Hero Portrait (COUTURE split editorial)
hero_photo = create_rect("Hero Portrait", parent=hero, x=680, y=48, width=680, height=732, fill="#F5F5F4", cornerRadius=24)
place_image(hero_photo, PHOTOS["hero_studio"])

# 2. Section 2: Baru Dikurasi Minggu Ini (COUTURE "Fresh Off the Runway" + Apple Filter Pills)
sec2 = create_frame("Baru Dikurasi Minggu Ini", parent=p01, x=0, y=900, width=1440, height=1220, fill="#FAFAFA")
create_text("Baru Dikurasi\nMinggu Ini", parent=sec2, x=80, y=72, fontSize=40, fill="#0A0A0A", lineHeight=46, letterSpacing="-2%")
create_text("Setiap item diukur manual dalam sentimeter dan disterilisasi uap panas sebelum masuk katalog.", parent=sec2, x=840, y=76, fontSize=15, fill="#71717A", width=520, lineHeight=22)

# Filter Pills (Apple Design Reference 3: black selected, white outline unselected)
cats = ["Semua", "Outer & Blazer", "Atasan", "Bawahan", "Lelang"]
for ci, cname in enumerate(cats):
    make_button(cname, x=840 + ci * 106, y=144, parent=sec2, variant="Default" if ci == 0 else "Outline", size="sm", rounded="Rounded")

# 3-Column Product Grid using reusable TF/ProductCatalogCard component!
grid_items = [
    ("Massimo Dutti", "Wool Tailored Teba Jacket", "Rp 285.000", "98% Pas", "Mint · Steril", PHOTOS["teba"], True),
    ("Ralph Lauren", "Navy Structured Wool Blazer", "Rp 340.000", "96% Pas", "Mint · Steril", PHOTOS["navy_blazer"], True),
    ("Polo Vintage", "Teal Cotton Work Blazer", "Rp 210.000", "95% Pas", "Very Good", PHOTOS["teal_blazer"], True),
    ("Dockers", "Sand Pleated Chino Trousers", "Rp 145.000", "99% Pas", "Mint · Steril", PHOTOS["chino"], False),
    ("Pendleton", "Checkered Heavy Flannel Shirt", "Rp 165.000", "92% Longgar", "Very Good", PHOTOS["flannel"], True),
    ("Uniqlo U", "Washed Denim Utility Set", "Rp 195.000", "97% Pas", "Mint · Steril", PHOTOS["denim_man"], True),
]
for idx, (brand, title, price, fit, grade, photo, bid) in enumerate(grid_items):
    col = idx % 3
    row = idx // 3
    cx = 80 + col * 435
    cy = 216 + row * 570
    inst = create_instance(COMPS["TF/ProductCatalogCard"], x=cx, y=cy, parent=sec2)
    override_product_card(inst, brand, title, price, fit, grade, photo, bid)

# 3. Section 3: Lelang Pilihan Hari Ini (COUTURE "Today's Best Deal")
sec3 = create_frame("Lelang Pilihan Hari Ini", parent=p01, x=0, y=2120, width=1440, height=620, fill="#FFFFFF")
deal_photo = create_rect("Auction Feature Photo", parent=sec3, x=80, y=64, width=600, height=492, fill="#F5F5F4", cornerRadius=24)
place_image(deal_photo, PHOTOS["leather_detail"])
make_button("Ikut Lelang", x=306, y=492, parent=sec3, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=148)

create_text("Lelang Pilihan\nHari Ini", parent=sec3, x=740, y=72, fontSize=44, fill="#0A0A0A", lineHeight=50, letterSpacing="-2%")
create_text("Vintage Schott Moto Leather Jacket · Grade Mint · LD 104 cm", parent=sec3, x=740, y=188, fontSize=15, fill="#52525B")
create_text("Tawaran Tertinggi: Rp 420.000", parent=sec3, x=740, y=218, fontSize=18, fill="#006AFF")

# Tabular Countdown (COUTURE style: large clean numbers with quiet unit captions)
timer_vals = [("00", "Hari"), ("17", "Jam"), ("24", "Menit"), ("08", "Detik")]
for ti, (tval, tunit) in enumerate(timer_vals):
    tx = 740 + ti * 116
    create_text(tval, parent=sec3, x=tx, y=274, fontSize=40, fill="#0A0A0A")
    create_text(tunit, parent=sec3, x=tx+6, y=322, fontSize=12, fill="#71717A")
    if ti < 3:
        create_text(":", parent=sec3, x=tx+78, y=274, fontSize=36, fill="#D4D4D8")

# Two smaller preview items underneath timer
sub1 = create_rect("Sub Item 1", parent=sec3, x=740, y=376, width=290, height=180, fill="#F5F5F4", cornerRadius=16)
place_image(sub1, PHOTOS["navy_blazer"])
sub2 = create_rect("Sub Item 2", parent=sec3, x=1050, y=376, width=290, height=180, fill="#F5F5F4", cornerRadius=16)
place_image(sub2, PHOTOS["trench"])

# 4. Section 4: Hub Kurasi UNS & Guarantee Strip (AGEMAN "To Our Store" + Trust Line)
sec4 = create_frame("Hub Kurasi & Jaminan", parent=p01, x=0, y=2740, width=1440, height=240, fill="#FAFAFA")
# Clean single-line horizontal guarantee strip
guarantees = [
    ("shield-check", "Steril uap Eco-Laundry UNS"),
    ("ruler", "Ukur manual flat-lay cm & AI Fit"),
    ("clock", "Garansi retur 7 hari jika tak pas"),
]
for gi, (gicon, gtext) in enumerate(guarantees):
    gx = 140 + gi * 420
    make_icon(gicon, x=gx, y=42, parent=sec4, size=20, stroke="#0A0A0A")
    create_text(gtext, parent=sec4, x=gx + 32, y=43, fontSize=15, fill="#0A0A0A")

create_rect("Hairline", parent=sec4, x=80, y=104, width=1280, height=1, fill="#E4E4E7")
create_text("Hub Kurasi Kentingan, Surakarta", parent=sec4, x=80, y=136, fontSize=24, fill="#0A0A0A")
create_text("Titip jual pakaian layak pakaimu tanpa repot memotret, menawar, atau mengirim paket.", parent=sec4, x=80, y=172, fontSize=15, fill="#71717A")
make_button("Pelajari Konsinyasi", x=1160, y=144, parent=sec4, variant="Outline", size="lg", rounded="Rounded", right_icon="arrow-right", width=200)

# 5. Footer Instance (TF/FooterApple)
create_instance(COMPS["TF/FooterApple"], x=40, y=2980, parent=p01)
print("P-01 Landing Page built.")

# --- P-02: Catalogue Page (SHOPNETIC Layout Reference) ---
p02 = create_frame("P-02: Catalogue Page (Shopnetic Layout)", x=1520, y=0, width=1440, height=1440, fill="#F8FAFC", clip=True)
build_navbar(p02, active_role="Pembeli", show_search=False)

# Left Sidebar Rail (250px, clean white panel matching Shopnetic)
p02_side = create_frame("Filter Rail", parent=p02, x=0, y=72, width=264, height=1368, fill="#FFFFFF", stroke="#E4E4E7", strokeRightWeight=1)
create_text("Filter Katalog", parent=p02_side, x=24, y=28, fontSize=18, fill="#0A0A0A")

# AI Fit Toggle Row
create_text("Hanya Ukuran Pas", parent=p02_side, x=24, y=76, fontSize=14, fill="#0A0A0A")
create_text("Filter otomatis skor ≥ 85%", parent=p02_side, x=24, y=96, fontSize=12, fill="#71717A")
create_instance(COMP_SWITCH, x=204, y=82, parent=p02_side)

create_rect("Sep 1", parent=p02_side, x=24, y=132, width=216, height=1, fill="#F4F4F5")
create_text("Kategori", parent=p02_side, x=24, y=152, fontSize=13, fill="#71717A")
for ci, clbl in enumerate(["Outer & Blazer", "Atasan & Kemeja", "Celana & Rok", "Koleksi Vintage"]):
    make_checkbox(clbl, "", x=24, y=184 + ci * 36, parent=p02_side, width=216)

create_rect("Sep 2", parent=p02_side, x=24, y=340, width=216, height=1, fill="#F4F4F5")
create_text("Grade Higienitas", parent=p02_side, x=24, y=360, fontSize=13, fill="#71717A")
for gi, glbl in enumerate(["Mint (Seperti Baru)", "Very Good", "Good"]):
    make_checkbox(glbl, "", x=24, y=392 + gi * 36, parent=p02_side, width=216)

create_rect("Sep 3", parent=p02_side, x=24, y=516, width=216, height=1, fill="#F4F4F5")
create_text("Rentang Harga", parent=p02_side, x=24, y=536, fontSize=13, fill="#71717A")
make_input("Maks Rp 500.000", x=24, y=566, parent=p02_side, width=216, rounded="Default")

# Center Catalog Workspace (x=288..1110, width=822)
create_text("Katalog / Semua Item", parent=p02, x=292, y=96, fontSize=12, fill="#71717A")
create_text("Katalog Terkurasi", parent=p02, x=292, y=120, fontSize=24, fill="#0A0A0A")
make_input("Cari nama item atau brand...", x=560, y=114, parent=p02, width=320, rounded="Rounded", left_icon="search")
make_button("Urut: Paling Pas", x=896, y=114, parent=p02, variant="Outline", size="default", rounded="Rounded", right_icon="chevron-down", width=180)

# Category Tabs Row (Shopnetic horizontal strip)
tab_bar = create_frame("Category Tabs", parent=p02, x=292, y=174, width=784, height=44, fill="#FFFFFF", cornerRadius=12, stroke="#E4E4E7", strokeWeight=1)
for ti, tlbl in enumerate(["Semua", "Pria", "Wanita", "Unisex", "Outer", "Lelang"]):
    make_tab(tlbl, x=10 + ti * 96, y=9, parent=tab_bar, selected=(ti == 0), variant="Default")

# 3-Column Scaled Product Grid (using TF/ProductCatalogCard at 0.64 scale or clean dedicated cards? Wait: instance scales or we place clean 250px cards!)
# Let's check: resizing TF/ProductCatalogCard width/height or placing 3 compact cards cleanly at width=250
for idx, (brand, title, price, fit, grade, photo, bid) in enumerate(grid_items):
    col = idx % 3
    row = idx // 3
    cx = 292 + col * 268
    cy = 236 + row * 380
    cc = create_frame(f"Catalog Card {idx+1}", parent=p02, x=cx, y=cy, width=250, height=360, fill="#FFFFFF", cornerRadius=16, stroke="#E4E4E7", strokeWeight=1)
    cimg = create_rect("Photo", parent=cc, x=10, y=10, width=230, height=224, fill="#F5F5F4", cornerRadius=12)
    place_image(cimg, photo)
    fp = create_frame("Fit Pill", parent=cc, x=18, y=18, width=74, height=24, fill="#FFFFFF", cornerRadius=9999)
    create_ellipse("Dot", parent=fp, x=8, y=8, width=8, height=8, fill="#10B981")
    create_text(fit, parent=fp, x=20, y=5, fontSize=11, fill="#0A0A0A")
    create_text(brand, parent=cc, x=14, y=246, fontSize=11, fill="#71717A")
    create_text(title, parent=cc, x=14, y=264, fontSize=14, fill="#0A0A0A", width=222)
    create_text(price, parent=cc, x=14, y=314, fontSize=15, fill="#0A0A0A")
    make_button("Pilih", x=162, y=306, parent=cc, variant="Outline", size="sm", rounded="Rounded", width=74)

# Right Cart & AI Fit Rail (330px, exact Shopnetic right panel!)
p02_cart = create_frame("Cart & Fit Panel", parent=p02, x=1110, y=72, width=330, height=1368, fill="#FFFFFF", stroke="#E4E4E7", strokeLeftWeight=1)
create_text("Keranjang & Profil Fit", parent=p02_cart, x=24, y=28, fontSize=18, fill="#0A0A0A")

# Active Body Profile Summary Pill
prof_card = create_frame("Active Fit Summary", parent=p02_cart, x=24, y=70, width=282, height=76, fill="#ECFDF5", cornerRadius=14)
create_text("Profil Tubuh Sara Aktif", parent=prof_card, x=16, y=16, fontSize=13, fill="#065F46")
create_text("168 cm · 54 kg · Regular Fit", parent=prof_card, x=16, y=38, fontSize=12, fill="#047857")

# Cart Items List (2 selected items)
create_text("2 Item Dipilih", parent=p02_cart, x=24, y=170, fontSize=13, fill="#71717A")
cart_items = [
    ("Wool Tailored Teba Jacket", "Grade Mint · 98% Pas", "Rp 285.000", PHOTOS["teba"]),
    ("Sand Pleated Chino", "Grade Mint · 99% Pas", "Rp 145.000", PHOTOS["chino"]),
]
for ci, (ctitle, csub, cprice, cphoto) in enumerate(cart_items):
    cy = 200 + ci * 92
    crow = create_frame(f"Cart Row {ci+1}", parent=p02_cart, x=24, y=cy, width=282, height=80, fill="#FAFAFA", cornerRadius=12, stroke="#E4E4E7", strokeWeight=1)
    cth = create_rect("Thumb", parent=crow, x=10, y=10, width=60, height=60, fill="#F5F5F4", cornerRadius=8)
    place_image(cth, cphoto)
    create_text(ctitle, parent=crow, x=82, y=14, fontSize=13, fill="#0A0A0A", width=188)
    create_text(csub, parent=crow, x=82, y=34, fontSize=11, fill="#71717A")
    create_text(cprice, parent=crow, x=82, y=52, fontSize=13, fill="#0A0A0A")

# Payment Breakdown (Shopnetic bottom right)
create_rect("Cart Sep", parent=p02_cart, x=24, y=420, width=282, height=1, fill="#E4E4E7")
summary_rows = [("Subtotal", "Rp 430.000"), ("Poin Loyalty (500 pt)", "-Rp 5.000"), ("Eco-Polymailer + Kurir", "Rp 12.000")]
for si, (slbl, sval) in enumerate(summary_rows):
    sy = 440 + si * 30
    create_text(slbl, parent=p02_cart, x=24, y=sy, fontSize=13, fill="#71717A")
    create_text(sval, parent=p02_cart, x=220, y=sy, fontSize=13, fill="#0A0A0A")

create_text("Total", parent=p02_cart, x=24, y=546, fontSize=16, fill="#0A0A0A")
create_text("Rp 437.000", parent=p02_cart, x=204, y=544, fontSize=18, fill="#006AFF")
make_button("Bayar via QRIS", x=24, y=592, parent=p02_cart, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=282)
print("P-02 Catalogue Page built.")

# --- P-03: Product Detail Page (60/40 Split) ---
p03 = create_frame("P-03: Product Detail Page", x=3040, y=0, width=1440, height=1200, fill="#FFFFFF", clip=True)
build_navbar(p03, active_role="Pembeli", show_search=True)

create_text("Katalog / Outer & Blazer / Wool Tailored Teba Jacket", parent=p03, x=80, y=96, fontSize=13, fill="#71717A")

# Left 60% Gallery
main_img = create_rect("Main Studio Photo", parent=p03, x=80, y=132, width=720, height=740, fill="#F5F5F4", cornerRadius=24)
place_image(main_img, PHOTOS["teba"])

thumbs = [PHOTOS["teba"], PHOTOS["denim_man"], PHOTOS["hero_crop1"], PHOTOS["navy_blazer"]]
for ti, tphoto in enumerate(thumbs):
    th = create_rect(f"Angle {ti+1}", parent=p03, x=80 + ti * 184, y=892, width=168, height=168, fill="#F5F5F4", cornerRadius=14, stroke="#0A0A0A" if ti == 0 else "#E4E4E7", strokeWeight=2 if ti == 0 else 1)
    place_image(th, tphoto)

# Right 40% Specification & Action Panel
create_text("Massimo Dutti", parent=p03, x=856, y=136, fontSize=13, fill="#71717A")
create_text("Wool Tailored Teba Jacket", parent=p03, x=856, y=162, fontSize=32, fill="#0A0A0A", width=500, letterSpacing="-2%")
create_text("Rp 285.000", parent=p03, x=856, y=214, fontSize=28, fill="#0A0A0A")

# Reusable SizeComparisonBar instance!
create_instance(COMPS["TF/SizeComparisonBar"], x=856, y=270, parent=p03)

# Digital Hygiene Certificate Box
hyg = create_frame("Digital Hygiene Certificate", parent=p03, x=856, y=448, width=436, height=130, fill="#FFFFFF", cornerRadius=16, stroke="#E4E4E7", strokeWeight=1)
make_icon("shield-check", x=20, y=20, parent=hyg, size=20, stroke="#10B981")
create_text("Sertifikat Higienitas · Grade Mint", parent=hyg, x=50, y=21, fontSize=15, fill="#0A0A0A")
create_text("Disterilisasi uap 100°C oleh Eco-Laundry Jebres UNS", parent=hyg, x=20, y=52, fontSize=13, fill="#52525B")
create_text("10/10 titik lolos: kerah, ketiak, kancing, jahitan, tanpa noda", parent=hyg, x=20, y=80, fontSize=13, fill="#71717A")

# Seller Row
seller_row = create_frame("Seller Info", parent=p03, x=856, y=600, width=436, height=68, fill="#FAFAFA", cornerRadius=14, stroke="#E4E4E7", strokeWeight=1)
create_instance(COMP_AVATAR, x=16, y=18, parent=seller_row)
create_text("Bimo Wicaksono · Mahasiswa UNS", parent=seller_row, x=60, y=16, fontSize=14, fill="#0A0A0A")
create_text("18 pakaian terjual melalui Hub Kentingan", parent=seller_row, x=60, y=38, fontSize=12, fill="#71717A")

create_text("Material wol ringan, struktur bahu rapi, kancing tanduk asli utuh tanpa cacat.", parent=p03, x=856, y=696, fontSize=14, fill="#52525B", width=436, lineHeight=22)

# Dual Action CTAs
make_button("Ajukan Penawaran", x=856, y=780, parent=p03, variant="Outline", size="lg", rounded="Rounded", width=208)
make_button("Beli Langsung", x=1080, y=780, parent=p03, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=212)
print("P-03 Product Detail Page built.")


# =========================================================================
# PAGE 2: AI BODY PROFILING, BIDDING, CHECKOUT & THRIFTALBUM -> ID 117672
# =========================================================================
print("Rebuilding Page 2: AI Body, Bidding & Community (117672)...")
clear_page(117672)

# Frame 1: P-05 AI Body Profiling & P-04 BidBottomSheet & P-06 QRIS Modal (1440 x 960)
p05_board = create_frame("P-04, P-05, P-06: AI Body Profiling, Bid Sheet & QRIS", x=0, y=0, width=1440, height=960, fill="#F4F4F5", clip=True)

# 1. BodyProfileWizardModal (Left, 440 x 780)
wiz = create_frame("BodyProfileWizardModal", parent=p05_board, x=48, y=72, width=432, height=816, fill="#FFFFFF", cornerRadius=24, stroke="#E4E4E7", strokeWeight=1)
create_text("Profil Ukuran Tubuh AI", parent=wiz, x=32, y=32, fontSize=22, fill="#0A0A0A")
create_text("Data biometrik menghitung kecocokan ukuran baju otomatis di katalog.", parent=wiz, x=32, y=66, fontSize=13, fill="#71717A", width=368, lineHeight=19)

# Gender Tabs
create_text("Siluet Fit", parent=wiz, x=32, y=126, fontSize=13, fill="#0A0A0A")
for gi, glbl in enumerate(["Wanita", "Pria", "Unisex"]):
    make_button(glbl, x=32 + gi * 124, y=154, parent=wiz, variant="Default" if gi == 0 else "Outline", size="default", rounded="Rounded", width=116)

create_text("Tinggi Badan (cm)", parent=wiz, x=32, y=220, fontSize=13, fill="#0A0A0A")
make_input("168", x=32, y=246, parent=wiz, width=368, value_text="168 cm")

create_text("Berat Badan (kg)", parent=wiz, x=32, y=312, fontSize=13, fill="#0A0A0A")
make_input("54", x=32, y=338, parent=wiz, width=368, value_text="54 kg")

create_text("Preferensi Kelonggaran", parent=wiz, x=32, y=406, fontSize=13, fill="#0A0A0A")
for fi, flbl in enumerate(["Slim", "Regular", "Oversized"]):
    make_button(flbl, x=32 + fi * 124, y=434, parent=wiz, variant="Default" if fi == 1 else "Outline", size="default", rounded="Rounded", width=116)

# Anthropometric estimation callout (clean, no border-left slop, flat muted)
est = create_frame("Auto Estimation Note", parent=wiz, x=32, y=506, width=368, height=112, fill="#F5F5F4", cornerRadius=14)
create_text("Estimasi Antropometrik Otomatis", parent=est, x=18, y=18, fontSize=13, fill="#0A0A0A")
create_text("Lingkar dada ~88 cm · Lingkar pinggang ~68 cm. Dapat disesuaikan manual di langkah berikutnya.", parent=est, x=18, y=42, fontSize=12, fill="#52525B", width=332, lineHeight=18)

make_button("Simpan Profil Ukuran", x=32, y=732, parent=wiz, variant="Default", size="lg", rounded="Rounded", right_icon="check", width=368)

# 2. BidBottomSheet (Center, 432 x 816)
bs = create_frame("BidBottomSheet", parent=p05_board, x=504, y=72, width=432, height=816, fill="#FFFFFF", cornerRadius=24, stroke="#E4E4E7", strokeWeight=1)
create_text("Ajukan Penawaran", parent=bs, x=32, y=32, fontSize=22, fill="#0A0A0A")
create_text("Wool Tailored Teba Jacket · Rp 285.000", parent=bs, x=32, y=64, fontSize=13, fill="#71717A")

create_text("Potongan Cepat", parent=bs, x=32, y=116, fontSize=13, fill="#0A0A0A")
for di, dlbl in enumerate(["-10%", "-15%", "-20%"]):
    make_button(dlbl, x=32 + di * 124, y=144, parent=bs, variant="Default" if di == 1 else "Outline", size="default", rounded="Rounded", width=116)

create_text("Nominal Penawaran (Min Rp 200.000)", parent=bs, x=32, y=212, fontSize=13, fill="#0A0A0A")
make_input("Rp 242.000", x=32, y=238, parent=bs, width=368, value_text="Rp 242.000")

# Payout transparency box
pt = create_frame("Payout Breakdown", parent=bs, x=32, y=312, width=368, height=112, fill="#ECFDF5", cornerRadius=14)
create_text("Estimasi Diterima Penjual", parent=pt, x=18, y=18, fontSize=12, fill="#065F46")
create_text("Rp 169.400", parent=pt, x=18, y=40, fontSize=24, fill="#0A0A0A")
create_text("Komisi Tier 3 (70% Penjual / 30% ThriftFit)", parent=pt, x=18, y=76, fontSize=12, fill="#047857")

create_text("Berlaku 24 jam setelah dikirim ke penjual.", parent=bs, x=32, y=452, fontSize=12, fill="#71717A")
make_button("Kirim Penawaran", x=32, y=732, parent=bs, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=368)

# 3. QRISPaymentModal (Right, 432 x 816)
qm = create_frame("QRISPaymentModal", parent=p05_board, x=960, y=72, width=432, height=816, fill="#FFFFFF", cornerRadius=24, stroke="#E4E4E7", strokeWeight=1)
create_text("Pembayaran QRIS", parent=qm, x=32, y=32, fontSize=22, fill="#0A0A0A")
create_text("Selesaikan sebelum batas waktu 14:48", parent=qm, x=32, y=64, fontSize=13, fill="#DC2626")

qr_box = create_frame("QR Matrix", parent=qm, x=96, y=128, width=240, height=240, fill="#FAFAFA", cornerRadius=18, stroke="#E4E4E7", strokeWeight=1)
# Minimal geometric QR matrix visual
for r in range(7):
    for c in range(7):
        if (r + c) % 2 == 0 or (r < 2 and c < 2) or (r < 2 and c > 4) or (r > 4 and c < 2):
            create_rect("Cell", parent=qr_box, x=36 + c * 24, y=36 + r * 24, width=20, height=20, fill="#0A0A0A", cornerRadius=3)

create_text("Total Pembayaran", parent=qm, x=32, y=410, fontSize=13, fill="#71717A")
create_text("Rp 280.000", parent=qm, x=32, y=434, fontSize=28, fill="#0A0A0A")
create_text("Potongan 500 Poin Loyalty (-Rp 5.000)", parent=qm, x=32, y=476, fontSize=12, fill="#10B981")

make_button("Simulasi Bayar Sukses", x=32, y=732, parent=qm, variant="Default", size="lg", rounded="Rounded", right_icon="check", width=368)

# Frame 2 on Page 2: A-05 ThriftAlbum Community (1440 x 960)
a05 = create_frame("A-05: ThriftAlbum Community", x=1520, y=0, width=1440, height=960, fill="#FAFAFA", clip=True)
build_navbar(a05, active_role="Pembeli", show_search=True)
create_text("ThriftAlbum Komunitas", parent=a05, x=80, y=104, fontSize=32, fill="#0A0A0A", letterSpacing="-2%")
create_text("Bagikan gaya pakaian prelovedmu dan dapatkan 500 poin diskon belanja.", parent=a05, x=80, y=148, fontSize=15, fill="#71717A")
make_button("Unggah OOTD (+500 Poin)", x=1140, y=112, parent=a05, variant="Default", size="lg", rounded="Rounded", left_icon="camera", width=220)

ootd_data = [
    ("Nadia Putri", "Trench coat fit untuk kuliah pagi di UNS.", "42", "Trench Coat · Rp 240.000", PHOTOS["trench"]),
    ("Bagas Pratama", "Denim shirt + chino nyaman dipakai seharian.", "38", "Denim Shirt · Rp 165.000", PHOTOS["denim_man"]),
    ("Dina Kusuma", "Cotton shirt oversize untuk kerja kelompok.", "64", "Cotton Shirt · Rp 145.000", PHOTOS["hero_studio"]),
    ("Raka Aditya", "Blazer wool ringan, kondisi masih mulus.", "29", "Teba Jacket · Rp 285.000", PHOTOS["teba"]),
]
for oi, (author, cap, likes, chip, ophoto) in enumerate(ootd_data):
    ox = 80 + oi * 326
    inst = create_instance(COMPS["TF/OOTDPostCard"], x=ox, y=216, parent=a05)
    override_ootd_card(inst, author, cap, likes, chip, ophoto)

print("Page 2 (AI Body, Bidding, QRIS, ThriftAlbum) built.")


# =========================================================================
# PAGE 3: SELLER DASHBOARD & CURATOR HUB WORKBENCH -> ID 117673
# =========================================================================
print("Rebuilding Page 3: Seller & Curator Hub (117673)...")
clear_page(117673)

# --- S-01: Seller Dashboard (1440 x 1100) ---
s01 = create_frame("S-01: Seller Dashboard", x=0, y=0, width=1440, height=1100, fill="#F8FAFC", clip=True)
build_navbar(s01, active_role="Penjual", show_search=False)

create_text("Dashboard Penjual", parent=s01, x=80, y=104, fontSize=28, fill="#0A0A0A", letterSpacing="-2%")
make_button("Titip Jual Baru", x=1180, y=104, parent=s01, variant="Default", size="lg", rounded="Rounded", left_icon="upload", width=180)

# Reusable WalletSummaryCard instance!
create_instance(COMPS["TF/WalletSummaryCard"], x=80, y=170, parent=s01)

# Incoming Bids Section using Reusable TF/BidActionCard!
create_text("Tawaran Masuk (Perlu Respon)", parent=s01, x=80, y=370, fontSize=20, fill="#0A0A0A")
create_instance(COMPS["TF/BidActionCard"], x=80, y=410, parent=s01)

# 5-Node Consignment Pipeline (OperationalStepper)
create_text("Progres Konsinyasi Aktif", parent=s01, x=80, y=586, fontSize=20, fill="#0A0A0A")
pipe = create_frame("OperationalStepper Card", parent=s01, x=80, y=626, width=1280, height=280, fill="#FFFFFF", cornerRadius=20, stroke="#E4E4E7", strokeWeight=1)
create_text("Batch TF-CNS-20261128-001 · 5 Potong Pakaian · Drop-off Hub Kentingan", parent=pipe, x=28, y=28, fontSize=16, fill="#0A0A0A")

steps = [
    ("1. Diterima Hub", "28 Nov · Selesai", True),
    ("2. Kurasi 10 Titik", "Grade Mint · Lolos", True),
    ("3. Eco-Laundry", "Proses Steril Uap", True),
    ("4. Foto Studio", "Menunggu Giliran", False),
    ("5. Tayang Katalog", "Estimasi 30 Nov", False),
]
for si, (stitle, ssub, done) in enumerate(steps):
    sx = 28 + si * 248
    sbox = create_frame(f"Step {si+1}", parent=pipe, x=sx, y=90, width=230, height=90, fill="#ECFDF5" if done else "#FAFAFA", cornerRadius=14, stroke="#A7F3D0" if done else "#E4E4E7", strokeWeight=1)
    make_icon("check" if done else "clock", x=16, y=18, parent=sbox, size=16, stroke="#10B981" if done else "#71717A")
    create_text(stitle, parent=sbox, x=40, y=18, fontSize=14, fill="#0A0A0A")
    create_text(ssub, parent=sbox, x=16, y=50, fontSize=12, fill="#047857" if done else "#71717A")

# --- ADM-01: Curator Hub Workbench (1440 x 1100) ---
adm = create_frame("ADM-01: Curator Hub Workbench", x=1520, y=0, width=1440, height=1100, fill="#F8FAFC", clip=True)
build_navbar(adm, active_role="Kurator", show_search=False)

# Left Inbound Queue Panel (340px)
qpanel = create_frame("Inbound Queue", parent=adm, x=80, y=104, width=340, height=920, fill="#FFFFFF", cornerRadius=20, stroke="#E4E4E7", strokeWeight=1)
create_text("Antrean Hub UNS", parent=qpanel, x=24, y=24, fontSize=18, fill="#0A0A0A")
make_input("Scan resi TF-CNS...", x=24, y=64, parent=qpanel, width=292, left_icon="scan-barcode")

batches = [
    ("TF-CNS-20261128-001", "Bimo W. · 5 potong", "Drop-off Hub"),
    ("TF-CNS-20261128-002", "Nadia P. · 3 potong", "Kurir SiCepat"),
    ("TF-CNS-20261128-003", "Rian F. · 7 potong", "Drop-off Hub"),
]
for bi, (bcode, bmeta, bmeth) in enumerate(batches):
    bc = create_frame(f"Batch {bi+1}", parent=qpanel, x=24, y=128 + bi * 88, width=292, height=74, fill="#F8FAFC" if bi == 0 else "#FFFFFF", cornerRadius=14, stroke="#006AFF" if bi == 0 else "#E4E4E7", strokeWeight=1)
    create_text(bcode, parent=bc, x=16, y=14, fontSize=13, fill="#006AFF" if bi == 0 else "#0A0A0A")
    create_text(bmeta, parent=bc, x=16, y=38, fontSize=12, fill="#71717A")
    create_text(bmeth, parent=bc, x=204, y=14, fontSize=11, fill="#71717A")

# Main Curation Workbench Panel (916px)
wb = create_frame("InspectionChecklistForm", parent=adm, x=444, y=104, width=916, height=920, fill="#FFFFFF", cornerRadius=20, stroke="#E4E4E7", strokeWeight=1)
create_text("Lembar Inspeksi 10 Titik", parent=wb, x=32, y=28, fontSize=22, fill="#0A0A0A")
create_text("SKU: TF-2026-00842 · Item 1 dari 5", parent=wb, x=32, y=62, fontSize=13, fill="#006AFF")

# 10-Point Inspection Switches (2 columns x 5 rows)
pts = [
    "1. Kerah bersih", "2. Area ketiak bersih", "3. Kancing & resleting", "4. Jahitan utama utuh", "5. Noda depan nihil",
    "6. Noda belakang nihil", "7. Bebas lubang/sobek", "8. Elastisitas karet", "9. Pemudaran warna", "10. Label merek asli"
]
for pi, ptxt in enumerate(pts):
    col = pi % 2
    row = pi // 2
    px = 32 + col * 430
    py = 112 + row * 48
    create_text(ptxt, parent=wb, x=px, y=py, fontSize=14, fill="#0A0A0A")
    create_instance(COMP_SWITCH, x=px + 340, y=py - 2, parent=wb)

# Auto-Grade Output
gbox = create_frame("Auto Grade Box", parent=wb, x=32, y=376, width=852, height=56, fill="#ECFDF5", cornerRadius=12)
create_text("Penilaian Otomatis: 10/10 Lolos · Grade: Mint (Siap Eco-Laundry & Foto Studio)", parent=gbox, x=20, y=18, fontSize=14, fill="#065F46")

# Flat-lay cm measurements
create_text("Pengukuran Fisik Flat-Lay (cm)", parent=wb, x=32, y=460, fontSize=15, fill="#0A0A0A")
make_input("Lebar Dada (cm)", x=32, y=492, parent=wb, width=264, value_text="54 cm")
make_input("Panjang Baju (cm)", x=320, y=492, parent=wb, width=264, value_text="69 cm")
make_input("Lingkar Pinggang (cm)", x=608, y=492, parent=wb, width=276, value_text="—")

# Price & Commission Tier Simulator
create_text("Harga Jual & Simulasi Komisi", parent=wb, x=32, y=566, fontSize=15, fill="#0A0A0A")
make_input("Harga Katalog (IDR)", x=32, y=598, parent=wb, width=264, value_text="Rp 285.000")
create_text("Tier 3 (≥ Rp 100k): 70% Penjual (Rp 199.500) · 30% ThriftFit (Rp 85.500)", parent=wb, x=320, y=608, fontSize=14, fill="#006AFF")

make_button("Cetak Barcode Thermal", x=32, y=836, parent=wb, variant="Outline", size="lg", rounded="Rounded", left_icon="scan-barcode", width=230)
make_button("Simpan & Lanjut Laundry", x=280, y=836, parent=wb, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right", width=240)

print("ALL PAGES REBUILT CLEANLY!")
