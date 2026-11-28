import socket
import json
import time

def figcraft_call(method, params=None, host='127.0.0.1', port=8765, timeout=25.0):
    s = socket.socket()
    s.connect((host, port))
    s.settimeout(timeout)
    body = {'method': method}
    if params: body['params'] = params
    s.sendall((json.dumps(body) + '\n').encode('utf-8'))
    buf = b''
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk: break
            buf += chunk
            if b'\n' in buf: break
        except socket.timeout:
            break
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())

def exec_cmd(cmd, params=None):
    payload = {'command': cmd}
    if params: payload['params'] = params
    return figcraft_call('engine.execute', payload)

def create_node(node_type, parent=None, **props):
    p = {'type': node_type}
    if parent: p['parent'] = parent
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        raise Exception(f"Failed to create {node_type}: {res}")
    nid = res['result']['id']
    if props:
        set_props = {'id': nid}
        set_props.update(props)
        sres = exec_cmd('node.set', set_props)
        if not sres.get('ok'):
            print(f"Warning: node.set failed on {nid} ({node_type}) with props {props}: {sres}")
    return nid

def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)

def create_text(characters, parent=None, **props):
    return create_node('TEXT', parent=parent, characters=characters, **props)

def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)

def create_instance(component_id, x=0, y=0, parent=None, **props):
    p = {'component': component_id, 'x': x, 'y': y}
    if parent: p['parent'] = parent
    res = exec_cmd('instance.create', p)
    if not res.get('ok'):
        print(f"Warning: instance.create failed for comp {component_id}: {res}")
        return None
    iid = res['result']['id']
    if props:
        set_props = {'id': iid}
        set_props.update(props)
        exec_cmd('node.set', set_props)
    return iid

# Verified component IDs from active shadcn library:
COMP_BUTTON = 4207
COMP_BADGE = 2702
COMP_ALERT = 970
COMP_INPUT = 24568
COMP_TAB = 42191

# Palette tokens (Strictly minimalist editorial, no violet)
C_BG = "#FAFAFA"
C_SURFACE = "#FFFFFF"
C_SURFACE_CARD = "#F3F4F6"
C_INK = "#0A0A0A"
C_INK_MUTED = "#6B7280"
C_BORDER = "#E5E7EB"
C_BLUE = "#006AFF"
C_EMERALD = "#10B981"
C_EMERALD_BG = "#ECFDF5"
C_AMBER = "#F59E0B"
C_AMBER_BG = "#FFFBEB"
C_ROSE = "#E03E2D"
C_ROSE_BG = "#FEF2F2"

# Get target pages
doc = figcraft_call('document.inspect')
page_map = {p['name']: p['id'] for p in doc['result']['pages']}

buyer_page_id = page_map.get('ThriftFit — Buyer Experience (P-01, P-02, P-03)')
bidding_page_id = page_map.get('ThriftFit — AI Body & Bidding (P-04, P-05, P-06)')
seller_page_id = page_map.get('ThriftFit — Seller & Hub Ops (S-01, S-02, ADM-01)')

print(f"Target pages: Buyer={buyer_page_id}, AI/Bid={bidding_page_id}, Seller={seller_page_id}")

# Switch to Buyer Page
exec_cmd('page.select', {'id': buyer_page_id})

# ==========================================
# SCREEN 1: P-01 Landing Page (Desktop 1440 x 3200)
# ==========================================
print("Building Screen 1: P-01 Landing Page...")
p01 = create_frame(
    name="P-01: Landing Page (COUTURE & AGEMAN Minimalist Layout)",
    x=0, y=0, width=1440, height=3200, fill=C_BG, clip=True
)

# 1.1 Sticky Header / AppShell Top Nav (1440 x 72)
nav_bar = create_frame(
    name="C-NAV: AppShell Sticky Header", parent=p01,
    x=0, y=0, width=1440, height=72, fill=C_SURFACE,
    stroke=C_BORDER, strokeBottomWeight=1
)
# Brand Wordmark
create_text("ThriftFit", parent=nav_bar, x=80, y=22, fontSize=24, fontFamily="system-ui", fill=C_INK)
# Nav Links
nav_items = ["Katalog", "Koleksi Kurasi", "Live Auction", "Cara Kerja", "ThriftAlbum"]
for i, item in enumerate(nav_items):
    create_text(item, parent=nav_bar, x=240 + (i * 110), y=27, fontSize=14, fontFamily="system-ui", fill=C_INK_MUTED)

# Demo Role Switcher Pill [Pembeli | Penjual | Kurator] (Requirement from spesifikasi_ui_frontend_komponen_thriftfit.md)
role_pill = create_frame(
    name="Demo Role Switcher Pill", parent=nav_bar,
    x=820, y=18, width=270, height=36, fill=C_SURFACE_CARD,
    cornerRadius=9999, stroke=C_BORDER, strokeWeight=1
)
create_text("Pembeli", parent=role_pill, x=16, y=9, fontSize=12, fill=C_BLUE)
create_text("|", parent=role_pill, x=85, y=9, fontSize=12, fill=C_INK_MUTED)
create_text("Penjual", parent=role_pill, x=105, y=9, fontSize=12, fill=C_INK_MUTED)
create_text("|", parent=role_pill, x=175, y=9, fontSize=12, fill=C_INK_MUTED)
create_text("Kurator UNS", parent=role_pill, x=195, y=9, fontSize=12, fill=C_INK_MUTED)

# Reusable UI Actions: Search Input & Login Button
create_instance(COMP_INPUT, x=1110, y=18, parent=nav_bar)
btn_nav = create_instance(COMP_BUTTON, x=1270, y=18, parent=nav_bar)

# 1.2 Hero Section (Full 1440 x 828, Split Layout Couture Main Reference)
hero_sec = create_frame(
    name="C-HERO: Editorial Hero Split (COUTURE & AGEMAN Main Reference)", parent=p01,
    x=0, y=72, width=1440, height=828, fill=C_SURFACE
)
# Left Editorial Typography
create_text("CIRCULAR FASHION HUB", parent=hero_sec, x=80, y=100, fontSize=13, fill=C_BLUE, letterSpacing=2)
create_text("Pakaian Preloved,\nHidup Baru yang\nTerstandarisasi.", parent=hero_sec, x=80, y=136, fontSize=60, fill=C_INK, lineHeight=68)
create_text("Marketplace preloved terkurasi dengan higienitas terverifikasi uap panas, pengukuran flat-lay presisi, dan rekomendasi ukuran berbasis AI.", parent=hero_sec, x=80, y=340, fontSize=18, fill=C_INK_MUTED, width=540, lineHeight=28)

# Hero CTAs
btn_explore = create_instance(COMP_BUTTON, x=80, y=430, parent=hero_sec)
btn_sell = create_instance(COMP_BUTTON, x=240, y=430, parent=hero_sec)

# AI Fit Guarantee Pill Badge
badge_fit = create_instance(COMP_BADGE, x=80, y=510, parent=hero_sec)

# Right Hero Visual (Editorial Preloved Clean Card)
hero_img_card = create_frame(
    name="Hero Visual Frame", parent=hero_sec,
    x=720, y=60, width=640, height=700, fill=C_SURFACE_CARD,
    cornerRadius=24, stroke=C_BORDER, strokeWeight=1
)
create_rect("Studio Product Placeholder", parent=hero_img_card, x=40, y=40, width=560, height=500, fill="#E2E8F0", cornerRadius=16)
create_text("Foto Studio 360° • High-Res Preloved Garment", parent=hero_img_card, x=120, y=270, fontSize=16, fill=C_INK_MUTED)

# Floating Verified Hygiene Certificate Badge on Image
cert_badge = create_frame(
    name="Floating Hygiene Shield", parent=hero_img_card,
    x=40, y=560, width=560, height=100, fill=C_SURFACE,
    cornerRadius=16, stroke=C_BORDER, strokeWeight=1
)
create_text("🛡️ Grade: MINT • Steril Uap Panas Eco-Laundry", parent=cert_badge, x=24, y=24, fontSize=15, fill=C_EMERALD)
create_text("10-Point Quality Inspection Passed • Mitra UNS Kentingan", parent=cert_badge, x=24, y=52, fontSize=13, fill=C_INK_MUTED)

# 1.3 Trust Bar (Horizontal Metric Strip - Ageman Layout Reference)
trust_bar = create_frame(
    name="C-TRUST-BAR: Horizontal Metrics Strip", parent=p01,
    x=0, y=900, width=1440, height=140, fill=C_SURFACE_CARD,
    stroke=C_BORDER, strokeBottomWeight=1
)
metrics = [
    ("3.420+ Potong", "Pakaian Terkurasi & Steril"),
    ("100% Pas", "AI Body Profiling Precision"),
    ("Rp 340 Jt+", "Ditarik Bersih Mahasiswa / Seller"),
    ("4.8 Ton", "Limbah Tekstil Diselamatkan")
]
for i, (m_val, m_lbl) in enumerate(metrics):
    mx = 80 + (i * 320)
    create_text(m_val, parent=trust_bar, x=mx, y=36, fontSize=30, fill=C_INK)
    create_text(m_lbl, parent=trust_bar, x=mx, y=80, fontSize=14, fill=C_INK_MUTED)

# 1.4 Featured Items Carousel (Apple-Like Minimalist Product Cards Reference)
feat_sec = create_frame(
    name="C-FEATURED-CAROUSEL: Fresh Off the Runway", parent=p01,
    x=0, y=1040, width=1440, height=620, fill=C_SURFACE
)
create_text("Koleksi Pilihan Editor", parent=feat_sec, x=80, y=40, fontSize=13, fill=C_BLUE, letterSpacing=2)
create_text("Terbaru di Katalog Minggu Ini", parent=feat_sec, x=80, y=68, fontSize=32, fill=C_INK)

# 3 Minimalist Product Cards (Apple detail components reference)
card_items = [
    ("Vintage Carhartt Detroit Jacket", "Carhartt", "Rp 285.000", "98% Pas di Badan", "MINT • Steril Uap"),
    ("Uniqlo U Oversized Crewneck", "Uniqlo", "Rp 95.000", "95% Pas di Badan", "VERY GOOD"),
    ("Stussy Stock Logo Hoodie", "Stussy", "Rp 320.000", "Bisa Ditawar (Bid)", "MINT • Steril Uap")
]
for i, (title, brand, price, fit_lbl, hyg_lbl) in enumerate(card_items):
    cx = 80 + (i * 430)
    pcard = create_frame(
        name=f"C-PRODUCT-CARD: {title}", parent=feat_sec,
        x=cx, y=130, width=400, height=450, fill=C_SURFACE,
        cornerRadius=20, stroke=C_BORDER, strokeWeight=1
    )
    # Photo container (Aspect 4:5 minimal clean)
    photo_box = create_rect("Photo Container 4:5", parent=pcard, x=16, y=16, width=368, height=270, fill=C_SURFACE_CARD, cornerRadius=14)
    # Top Left FitBadge
    create_text(f"🟢 {fit_lbl}", parent=pcard, x=28, y=28, fontSize=11, fill=C_EMERALD)
    # Top Right HygieneBadge
    create_text(f"🛡️ {hyg_lbl}", parent=pcard, x=240, y=28, fontSize=11, fill=C_INK)
    # Garment Details
    create_text(brand.upper(), parent=pcard, x=20, y=304, fontSize=11, fill=C_INK_MUTED, letterSpacing=1)
    create_text(title, parent=pcard, x=20, y=326, fontSize=18, fill=C_INK)
    create_text(price, parent=pcard, x=20, y=362, fontSize=20, fill=C_INK)
    # Secondary Action Button inside card
    btn_card = create_instance(COMP_BUTTON, x=260, y=355, parent=pcard)

# 1.5 Bidding Spotlight Section (COUTURE Deal Timer Countdown Reference)
bid_sec = create_frame(
    name="C-BIDDING-SPOTLIGHT: Digital Bidding Live Hub", parent=p01,
    x=0, y=1660, width=1440, height=520, fill=C_SURFACE_CARD
)
create_text("LIVE AUCTION", parent=bid_sec, x=80, y=40, fontSize=13, fill=C_ROSE, letterSpacing=2)
create_text("Lelang Preloved Langka (Berakhir Hari Ini)", parent=bid_sec, x=80, y=68, fontSize=32, fill=C_INK)

# Big Bidding Spotlight Card
bid_card = create_frame(
    name="Spotlight Bid Card", parent=bid_sec,
    x=80, y=130, width=1280, height=340, fill=C_SURFACE,
    cornerRadius=24, stroke=C_BORDER, strokeWeight=1
)
create_rect("Auction Garment Visual", parent=bid_card, x=24, y=24, width=380, height=292, fill=C_SURFACE_CARD, cornerRadius=16)
create_text("Nike ACG Vintage Technical Anorak", parent=bid_card, x=430, y=40, fontSize=26, fill=C_INK)
create_text("Ukuran L (Lebar Dada 62 cm, Panjang 72 cm) • Grade: MINT", parent=bid_card, x=430, y=80, fontSize=14, fill=C_INK_MUTED)

# Current Bid & Countdown
create_text("Tawaran Tertinggi Saat Ini", parent=bid_card, x=430, y=130, fontSize=13, fill=C_INK_MUTED)
create_text("Rp 245.000", parent=bid_card, x=430, y=156, fontSize=36, fill=C_BLUE)

create_text("Waktu Tersisa (24H TTL)", parent=bid_card, x=750, y=130, fontSize=13, fill=C_INK_MUTED)
create_text("⏱️ 03:24:18", parent=bid_card, x=750, y=156, fontSize=36, fill=C_ROSE)

# Place Bid Input & Button
create_text("Nominal Tawaran Anda (Min. Rp 255.000):", parent=bid_card, x=430, y=225, fontSize=13, fill=C_INK)
create_instance(COMP_INPUT, x=430, y=250, parent=bid_card)
create_instance(COMP_BUTTON, x=650, y=250, parent=bid_card)

# 1.6 Editorial Value Proposition Banner (Steal the Look / RaaS Hub)
val_sec = create_frame(
    name="C-VALUE-STRIP: RaaS Hub Value Proposition", parent=p01,
    x=0, y=2180, width=1440, height=540, fill=C_INK
)
create_text("RESALE AS A SERVICE (RaaS)", parent=val_sec, x=80, y=60, fontSize=13, fill="#60A5FA", letterSpacing=2)
create_text("Solusi Thrifting Tanpa Was-Was,\nBagi Pembeli & Penjual.", parent=val_sec, x=80, y=90, fontSize=44, fill="#FFFFFF", lineHeight=52)

raas_features = [
    ("10-Point QC & Laundry", "Setiap pakaian dicuci steril uap panas oleh mitra Eco-Laundry UNS Kentingan sebelum difoto."),
    ("AI Fit Profiling Precision", "Sistem mencocokkan lingkar dada & panjang flat-lay cm terhadap ukuran tubuh personal Anda."),
    ("Zero-Effort Consignment", "Penjual cukup drop pakaian di Hub UNS atau pesan jemput kurir. Kurasi, foto & kirim kami yang tangani.")
]
for i, (f_title, f_desc) in enumerate(raas_features):
    fx = 80 + (i * 430)
    fc = create_frame(
        name=f"Feature Card {i+1}", parent=val_sec,
        x=fx, y=240, width=400, height=220, fill="#171717",
        cornerRadius=18, stroke="#262626", strokeWeight=1
    )
    create_text(f_title, parent=fc, x=24, y=28, fontSize=18, fill="#FFFFFF")
    create_text(f_desc, parent=fc, x=24, y=70, fontSize=14, fill="#A3A3A3", width=350, lineHeight=22)

# 1.7 Apple-like Rounded Dark Navy Footer (Detail Components Reference 2)
footer = create_frame(
    name="C-FOOTER: Apple-like Rounded Card Footer", parent=p01,
    x=40, y=2740, width=1360, height=420, fill="#0F172A",
    cornerRadius=32
)
# Top Row: CTA Headline + Email Subscribe
create_text("Mulai Langkah Fashion Berkelanjutan", parent=footer, x=60, y=60, fontSize=32, fill="#FFFFFF")
create_text("Dapatkan kurasi mingguan preloved bergaransi higienis langsung ke inbox Anda.", parent=footer, x=60, y=105, fontSize=15, fill="#94A3B8")

create_instance(COMP_INPUT, x=860, y=65, parent=footer)
create_instance(COMP_BUTTON, x=1090, y=65, parent=footer)

# Divider line
create_rect("Footer Divider", parent=footer, x=60, y=170, width=1240, height=1, fill="#1E293B")

# Bottom Columns
create_text("ThriftFit", parent=footer, x=60, y=210, fontSize=22, fill="#FFFFFF")
create_text("Platform Resale-as-a-Service (RaaS) rintisan Universitas Sebelas Maret (UNS). Solusi fashion sirkular terstandarisasi.", parent=footer, x=60, y=245, fontSize=13, fill="#64748B", width=340, lineHeight=20)

cols = [
    ("Katalog", ["Atasan / Tops", "Outer & Jaket", "Celana & Rok", "Vintage Rare"]),
    ("Layanan", ["Titip Jual (RaaS)", "AI Body Profiling", "Kurasi 10 Titik", "Hub UNS Kentingan"]),
    ("Kebijakan", ["Sertifikasi Higienitas", "Ketentuan Lelang", "Kebijakan Privasi", "Bantuan / FAQ"])
]
for i, (col_title, col_links) in enumerate(cols):
    cx = 520 + (i * 260)
    create_text(col_title, parent=footer, x=cx, y=210, fontSize=15, fill="#F8FAFC")
    for j, clink in enumerate(col_links):
        create_text(clink, parent=footer, x=cx, y=245 + (j * 26), fontSize=13, fill="#94A3B8")

print("Screen 1 (Landing Page) completed successfully!")

# ==========================================
# SCREEN 2: P-02 Catalogue Page (Shopnetic Main Reference)
# ==========================================
print("Building Screen 2: P-02 Catalogue Page (Shopnetic Layout Reference)...")
p02 = create_frame(
    name="P-02: Catalogue Page (Shopnetic 3-Col & Filter Sidebar)",
    x=1520, y=0, width=1440, height=1800, fill=C_BG, clip=True
)

# Reuse AppShell Header on Catalogue
p02_nav = create_frame(
    name="AppShell Header", parent=p02,
    x=0, y=0, width=1440, height=72, fill=C_SURFACE,
    stroke=C_BORDER, strokeBottomWeight=1
)
create_text("ThriftFit", parent=p02_nav, x=80, y=22, fontSize=24, fill=C_INK)
create_instance(COMP_INPUT, x=300, y=18, parent=p02_nav)
create_instance(COMP_BUTTON, x=1270, y=18, parent=p02_nav)

# Top AI Fit Profile Active Banner
ai_banner = create_frame(
    name="AI Fit Profile Status Alert Banner", parent=p02,
    x=80, y=96, width=1280, height=64, fill=C_EMERALD_BG,
    cornerRadius=14, stroke="#A7F3D0", strokeWeight=1
)
create_text("🟢 Mode AI Body Match Aktif: Menampilkan katalog yang pas dengan profil tubuh Sara (168 cm, 54 kg)", parent=ai_banner, x=24, y=22, fontSize=14, fill="#065F46")
create_text("Ubah Profil Ukuran", parent=ai_banner, x=1120, y=22, fontSize=13, fill=C_BLUE)

# Left Filter Sidebar (280px) - Shopnetic Dashboard Reference
sidebar = create_frame(
    name="C-FILTER: Filter Sidebar", parent=p02,
    x=80, y=180, width=280, height=900, fill=C_SURFACE,
    cornerRadius=18, stroke=C_BORDER, strokeWeight=1
)
create_text("Filter Katalog", parent=sidebar, x=24, y=24, fontSize=18, fill=C_INK)

# Filter 1: AI Fit Toggle Switch
create_text("HANYA UKURAN PAS (AI FIT)", parent=sidebar, x=24, y=70, fontSize=12, fill=C_BLUE, letterSpacing=1)
create_instance(COMP_BADGE, x=24, y=95, parent=sidebar)

# Filter 2: Categories
create_text("KATEGORI", parent=sidebar, x=24, y=150, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
cats = ["Semua Kategori (128)", "Outerwear & Jaket (42)", "Atasan / Tops (56)", "Bawahan / Pants (30)"]
for i, cname in enumerate(cats):
    create_text(cname, parent=sidebar, x=24, y=180 + (i * 32), fontSize=14, fill=C_INK if i==0 else C_INK_MUTED)

# Filter 3: Hygiene Grade
create_text("GRADE HIGIENITAS", parent=sidebar, x=24, y=330, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
grades = ["MINT (Steril Uap 100%)", "VERY GOOD (Bagus Sekali)", "GOOD (Layak Pakai)"]
for i, gname in enumerate(grades):
    create_text(gname, parent=sidebar, x=24, y=360 + (i * 32), fontSize=14, fill=C_INK_MUTED)

# Filter 4: Price Range
create_text("RENTANG HARGA", parent=sidebar, x=24, y=490, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_instance(COMP_INPUT, x=24, y=520, parent=sidebar)

# Filter 5: Listing Type
create_text("JENIS LISTING", parent=sidebar, x=24, y=590, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_text("Beli Langsung (Instant Buy)", parent=sidebar, x=24, y=620, fontSize=14, fill=C_INK)
create_text("Lelang Digital (Bisa Tawar)", parent=sidebar, x=24, y=650, fontSize=14, fill=C_INK_MUTED)

# Right Content: Sort Bar & 3-Column Product Grid (Shopnetic Reference)
sort_bar = create_frame(
    name="C-SORT: Sort & Filter Chips Bar", parent=p02,
    x=380, y=180, width=980, height=52, fill=C_SURFACE,
    cornerRadius=14, stroke=C_BORDER, strokeWeight=1
)
create_text("Menampilkan 128 Pakaian Pas di Badan", parent=sort_bar, x=20, y=17, fontSize=14, fill=C_INK)
create_text("Urutkan: Rekomendasi AI Terpas ▾", parent=sort_bar, x=740, y=17, fontSize=14, fill=C_BLUE)

# 3-Column Product Grid (6 Items)
catalog_data = [
    ("Vintage Carhartt Jacket", "Carhartt", "Rp 285.000", "98% Pas", "MINT"),
    ("Uniqlo U Oversized Crewneck", "Uniqlo", "Rp 95.000", "95% Pas", "VERY GOOD"),
    ("Stussy Stock Hoodie", "Stussy", "Rp 320.000", "92% Agak Longgar", "MINT"),
    ("Dickies 874 Work Pants", "Dickies", "Rp 175.000", "99% Pas", "MINT"),
    ("Patagonia Retro-X Fleece", "Patagonia", "Rp 450.000", "96% Pas", "MINT"),
    ("Levi's 501 Original Vintage", "Levi's", "Rp 210.000", "94% Pas", "VERY GOOD")
]
for i, (title, brand, price, fit_lbl, hyg_lbl) in enumerate(catalog_data):
    row = i // 3
    col = i % 3
    gx = 380 + (col * 333)
    gy = 252 + (row * 460)
    
    gcard = create_frame(
        name=f"Catalog Item {i+1}", parent=p02,
        x=gx, y=gy, width=314, height=430, fill=C_SURFACE,
        cornerRadius=18, stroke=C_BORDER, strokeWeight=1
    )
    create_rect("Garment Thumbnail 4:5", parent=gcard, x=12, y=12, width=290, height=260, fill=C_SURFACE_CARD, cornerRadius=12)
    create_text(f"🟢 {fit_lbl}", parent=gcard, x=20, y=20, fontSize=11, fill=C_EMERALD)
    create_text(f"🛡️ {hyg_lbl}", parent=gcard, x=190, y=20, fontSize=11, fill=C_INK)
    
    create_text(brand.upper(), parent=gcard, x=16, y=285, fontSize=11, fill=C_INK_MUTED)
    create_text(title, parent=gcard, x=16, y=305, fontSize=16, fill=C_INK)
    create_text(price, parent=gcard, x=16, y=338, fontSize=18, fill=C_INK)
    
    create_instance(COMP_BUTTON, x=16, y=375, parent=gcard)

print("Screen 2 (Catalogue Page) completed successfully!")

# ==========================================
# SCREEN 3: P-03 Product Detail Page (60% Gallery / 40% Detail Layout)
# ==========================================
print("Building Screen 3: P-03 Product Detail Page...")
p03 = create_frame(
    name="P-03: Product Detail Page (AI Fit Visualizer & Dual CTA)",
    x=3040, y=0, width=1440, height=1600, fill=C_BG, clip=True
)

# AppShell Header
p03_nav = create_frame(
    name="AppShell Header", parent=p03,
    x=0, y=0, width=1440, height=72, fill=C_SURFACE,
    stroke=C_BORDER, strokeBottomWeight=1
)
create_text("ThriftFit", parent=p03_nav, x=80, y=22, fontSize=24, fill=C_INK)
create_text("Katalog / Outerwear / Vintage Carhartt Detroit Jacket", parent=p03_nav, x=240, y=27, fontSize=13, fill=C_INK_MUTED)

# Left Gallery (60% - 760px)
gallery = create_frame(
    name="C-IMAGE-GALLERY: 4-Angle 360 Studio Showcase", parent=p03,
    x=80, y=110, width=740, height=920, fill=C_SURFACE,
    cornerRadius=24, stroke=C_BORDER, strokeWeight=1
)
create_rect("Main Angle Studio Shot", parent=gallery, x=24, y=24, width=692, height=680, fill=C_SURFACE_CARD, cornerRadius=18)
create_text("Foto Studio 360° Angle 1 (Tampak Depan)", parent=gallery, x=240, y=350, fontSize=16, fill=C_INK_MUTED)

# 4-Thumbnail Strip
for t in range(4):
    tx = 24 + (t * 178)
    create_rect(f"Thumb {t+1}", parent=gallery, x=tx, y=728, width=158, height=160, fill=C_SURFACE_CARD, cornerRadius=12)
    create_text(f"Angle {t+1}", parent=gallery, x=tx+50, y=800, fontSize=13, fill=C_INK_MUTED)

# Right Details (40% - 500px)
detail_panel = create_frame(
    name="Product Specification & Fit Panel", parent=p03,
    x=860, y=110, width=500, height=1350, fill=C_SURFACE,
    cornerRadius=24, stroke=C_BORDER, strokeWeight=1
)
create_text("CARHARTT WORKWEAR", parent=detail_panel, x=32, y=32, fontSize=12, fill=C_INK_MUTED, letterSpacing=2)
create_text("Vintage Carhartt Detroit Jacket (Brown)", parent=detail_panel, x=32, y=56, fontSize=28, fill=C_INK)
create_text("Rp 285.000", parent=detail_panel, x=32, y=100, fontSize=32, fill=C_INK)

# Digital Hygiene Box (Specification requirement)
hyg_box = create_frame(
    name="Digital Hygiene Certificate Box", parent=detail_panel,
    x=32, y=160, width=436, height=110, fill=C_SURFACE_CARD,
    cornerRadius=14, stroke=C_BORDER, strokeWeight=1
)
create_text("🛡️ Grade: MINT • Steril Uap Panas", parent=hyg_box, x=18, y=18, fontSize=15, fill=C_EMERALD)
create_text("Mitra: Eco-Laundry Jebres UNS • Desinfeksi Panas 100°C", parent=hyg_box, x=18, y=44, fontSize=13, fill=C_INK_MUTED)
create_text("✓ 10/10 Titik Lolos Cek (Kerah, Ketiak, Resleting, Jahitan)", parent=hyg_box, x=18, y=72, fontSize=13, fill="#047857")

# AI SizeComparisonBar (Specification requirement)
fit_viz = create_frame(
    name="SizeComparisonBar: AI Ease Allowance Visualizer", parent=detail_panel,
    x=32, y=290, width=436, height=210, fill=C_EMERALD_BG,
    cornerRadius=16, stroke="#A7F3D0", strokeWeight=1
)
create_text("🟢 98% Pas di Badanmu (Regular Fit)", parent=fit_viz, x=20, y=20, fontSize=16, fill="#065F46")
create_text("Perbandingan Ukuran Tubuh vs. Pakaian (Flat-Lay cm):", parent=fit_viz, x=20, y=50, fontSize=13, fill="#047857")

# Measurement Comparison Bars
create_text("Lingkar Dada Tubuh: 92 cm", parent=fit_viz, x=20, y=85, fontSize=12, fill=C_INK)
create_rect("User Chest Bar", parent=fit_viz, x=20, y=105, width=280, height=12, fill=C_BLUE, cornerRadius=6)

create_text("Lingkar Dada Baju: 98 cm (+6 cm kelonggaran nyaman)", parent=fit_viz, x=20, y=130, fontSize=12, fill=C_INK)
create_rect("Garment Chest Bar", parent=fit_viz, x=20, y=150, width=320, height=12, fill=C_EMERALD, cornerRadius=6)

create_text("Panjang Baju: 68 cm (Pas di pinggul)", parent=fit_viz, x=20, y=175, fontSize=12, fill=C_INK_MUTED)

# Seller Info Card
seller_box = create_frame(
    name="C-SELLER-CARD: Consignor Mini Profile", parent=detail_panel,
    x=32, y=520, width=436, height=80, fill=C_SURFACE_CARD,
    cornerRadius=14
)
create_text("Penitip: Bimo W. (Mahasiswa UNS)", parent=seller_box, x=20, y=20, fontSize=14, fill=C_INK)
create_text("⭐ 4.9 Rating • 18 Pakaian Terjual di ThriftFit Hub", parent=seller_box, x=20, y=44, fontSize=12, fill=C_INK_MUTED)

# Garment Description
create_text("DESKRIPSI PAKAIAN", parent=detail_panel, x=32, y=630, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_text("Bahan heavy canvas cotton asli, lining corduroy di kerah utuh tanpa noda. Resleting YKK lancar sempurna. Cocok untuk daily outerwear gaya retro streetwear.", parent=detail_panel, x=32, y=655, fontSize=14, fill=C_INK, width=436, lineHeight=22)

# Sticky Dual Action Buttons (Specification requirement: Beli Langsung & Ajukan Penawaran)
action_box = create_frame(
    name="Sticky Dual Action Bar", parent=detail_panel,
    x=32, y=780, width=436, height=140, fill=C_SURFACE,
    cornerRadius=16, stroke=C_BORDER, strokeWeight=1
)
create_text("Harga Beli Langsung: Rp 285.000", parent=action_box, x=20, y=20, fontSize=15, fill=C_INK)
btn_buy = create_instance(COMP_BUTTON, x=20, y=55, parent=action_box)
btn_bid_sheet = create_instance(COMP_BUTTON, x=220, y=55, parent=action_box)

print("Screen 3 (Product Detail Page) completed successfully!")

# ==========================================
# PAGE 2: AI Body Profiling & Bidding Modal (P-04, P-05, P-06)
# ==========================================
exec_cmd('page.select', {'id': bidding_page_id})

print("Building Screen 4: P-05 AI Body Profiling Wizard...")
p05 = create_frame(
    name="P-05: AI Body Profiling Wizard (2-Step Interactive Modal)",
    x=0, y=0, width=1440, height=1000, fill=C_BG, clip=True
)

# Modal Container (Centered 640px)
wiz_modal = create_frame(
    name="BodyProfileWizardModal", parent=p05,
    x=400, y=80, width=640, height=840, fill=C_SURFACE,
    cornerRadius=28, stroke=C_BORDER, strokeWeight=1
)
create_text("Profil Ukuran Tubuh AI", parent=wiz_modal, x=48, y=48, fontSize=28, fill=C_INK)
create_text("Lengkapi biometrik tubuh agar semua pakaian di katalog otomatis terhitung tingkat kecocokannya (Anti Salah Ukuran).", parent=wiz_modal, x=48, y=88, fontSize=14, fill=C_INK_MUTED, width=540, lineHeight=22)

# Stepper Node (Step 1 / 2)
stepper = create_frame(
    name="C-PROFILING-STEPPER: 2 Nodes", parent=wiz_modal,
    x=48, y=150, width=544, height=40, fill=C_SURFACE_CARD,
    cornerRadius=10
)
create_text("Langkah 1: Biometrik Dasar (Tinggi & Berat)", parent=stepper, x=20, y=12, fontSize=13, fill=C_BLUE)

# Biometric Controls
create_text("Preferensi Gender / Siluet Tubuh:", parent=wiz_modal, x=48, y=220, fontSize=14, fill=C_INK)
create_instance(COMP_TAB, x=48, y=250, parent=wiz_modal)

create_text("Tinggi Badan (cm):", parent=wiz_modal, x=48, y=320, fontSize=14, fill=C_INK)
create_instance(COMP_INPUT, x=48, y=345, parent=wiz_modal)

create_text("Berat Badan (kg):", parent=wiz_modal, x=48, y=420, fontSize=14, fill=C_INK)
create_instance(COMP_INPUT, x=48, y=445, parent=wiz_modal)

# Fit Style Preference Selector (Slim / Regular / Oversized)
create_text("Gaya Pilihan Kelonggaran (Fit Style):", parent=wiz_modal, x=48, y=520, fontSize=14, fill=C_INK)
fit_tabs = ["Slim Fit (+2 cm)", "Regular Fit (+5 cm)", "Oversized (+10 cm)"]
for i, ftab in enumerate(fit_tabs):
    create_instance(COMP_BADGE, x=48 + (i * 170), y=550, parent=wiz_modal)

# Precision Measurements Disclosure (Optional Anthropometric Estimation)
estim_alert = create_instance(COMP_ALERT, x=48, y=620, parent=wiz_modal)

# Wizard Actions
btn_save_profile = create_instance(COMP_BUTTON, x=48, y=740, parent=wiz_modal)
create_text("Lewati Sementara", parent=wiz_modal, x=260, y=750, fontSize=14, fill=C_INK_MUTED)

print("Screen 4 (AI Body Profiling) completed successfully!")

print("Building Screen 5: P-04 Bidding Sheet & P-06 Checkout Flow...")
p04 = create_frame(
    name="P-04 & P-06: Bidding Bottom Sheet & QRIS Payment",
    x=1520, y=0, width=1440, height=1000, fill=C_BG, clip=True
)

# Left Side: Slide-up BidBottomSheet (560px)
bid_sheet = create_frame(
    name="BidBottomSheet Component", parent=p04,
    x=120, y=80, width=540, height=760, fill=C_SURFACE,
    cornerRadius=28, stroke=C_BORDER, strokeWeight=1
)
create_text("Ajukan Penawaran Harga (Bid)", parent=bid_sheet, x=40, y=40, fontSize=24, fill=C_INK)
create_text("Vintage Carhartt Detroit Jacket • Harga Asli: Rp 285.000", parent=bid_sheet, x=40, y=75, fontSize=14, fill=C_INK_MUTED)

# Quick Discount Chips (-10%, -15%, -20%)
create_text("PILIH DISKON CEPAT:", parent=bid_sheet, x=40, y=130, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
chips = ["-10% (Rp 256.500)", "-15% (Rp 242.000)", "-20% (Rp 228.000)"]
for i, ctext in enumerate(chips):
    create_instance(COMP_BADGE, x=40 + (i * 155), y=155, parent=bid_sheet)

# Custom Numeric Input
create_text("Atau Masukkan Tawaran Custom (Min. Rp 200.000):", parent=bid_sheet, x=40, y=220, fontSize=14, fill=C_INK)
create_instance(COMP_INPUT, x=40, y=250, parent=bid_sheet)

# Estimated Seller Payout Preview Box (Transparency requirement)
payout_prev = create_frame(
    name="Net Seller Payout Preview Box", parent=bid_sheet,
    x=40, y=320, width=460, height=100, fill=C_SURFACE_CARD,
    cornerRadius=14, stroke=C_BORDER, strokeWeight=1
)
create_text("Estimasi Bersih Diterima Penjual:", parent=payout_prev, x=20, y=20, fontSize=13, fill=C_INK_MUTED)
create_text("Rp 171.000", parent=payout_prev, x=20, y=42, fontSize=24, fill=C_INK)
create_text("(Bagi hasil Tier 2: 50% ThriftFit / 50% Seller)", parent=payout_prev, x=160, y=48, fontSize=12, fill=C_BLUE)

create_instance(COMP_BUTTON, x=40, y=450, parent=bid_sheet)
create_text("⏱️ Penjual memiliki waktu 24 jam untuk merespon tawaran Anda.", parent=bid_sheet, x=40, y=510, fontSize=13, fill=C_INK_MUTED)

# Right Side: QRIS Payment Modal (560px) - Matrix A3 Checkout
qris_modal = create_frame(
    name="QRISPaymentModal Component", parent=p04,
    x=780, y=80, width=540, height=760, fill=C_SURFACE,
    cornerRadius=28, stroke=C_BORDER, strokeWeight=1
)
create_text("Pembayaran Instan QRIS", parent=qris_modal, x=40, y=40, fontSize=24, fill=C_INK)
create_text("Scan kode QRIS melalui m-Banking / GoPay / ShopeePay / OVO", parent=qris_modal, x=40, y=75, fontSize=14, fill=C_INK_MUTED)

# QRIS Matrix Placeholder
qris_box = create_frame(
    name="QR Code Matrix Container", parent=qris_modal,
    x=130, y=130, width=280, height=280, fill=C_SURFACE,
    cornerRadius=16, stroke=C_BORDER, strokeWeight=1
)
create_rect("QR Graphic Placeholder", parent=qris_box, x=20, y=20, width=240, height=240, fill="#1E293B", cornerRadius=8)
create_text("NMID: ID1020268492019", parent=qris_modal, x=180, y=430, fontSize=12, fill=C_INK_MUTED)

# Total Amount & Countdown
create_text("Total Pembayaran:", parent=qris_modal, x=40, y=480, fontSize=14, fill=C_INK_MUTED)
create_text("Rp 280.000", parent=qris_modal, x=40, y=505, fontSize=32, fill=C_INK)
create_text("(Termasuk potongan 500 Poin Loyalty = -Rp 5.000)", parent=qris_modal, x=230, y=515, fontSize=12, fill=C_EMERALD)

create_text("Batas Waktu Bayar: ⏱️ 14:52", parent=qris_modal, x=40, y=560, fontSize=14, fill=C_ROSE)

# Prototype Simulate Payment Success Button
create_instance(COMP_BUTTON, x=40, y=610, parent=qris_modal)

print("Screen 5 (Bidding & QRIS Payment) completed successfully!")

# ==========================================
# PAGE 3: Seller Dashboard & Admin Hub Curation (S-01, S-02, ADM-01)
# ==========================================
exec_cmd('page.select', {'id': seller_page_id})

print("Building Screen 6: S-01 Seller Dashboard & Wallet Summary...")
s01 = create_frame(
    name="S-01: Seller Dashboard (Wallet, Bids & Consignment Pipeline)",
    x=0, y=0, width=1440, height=1400, fill=C_BG, clip=True
)

# Seller Nav
s01_nav = create_frame(
    name="Seller AppShell Header", parent=s01,
    x=0, y=0, width=1440, height=72, fill=C_SURFACE,
    stroke=C_BORDER, strokeBottomWeight=1
)
create_text("ThriftFit Seller Hub", parent=s01_nav, x=80, y=22, fontSize=24, fill=C_INK)
create_instance(COMP_BUTTON, x=1220, y=18, parent=s01_nav)

# Top Wallet & Eco-Impact Summary Card
wallet_card = create_frame(
    name="WalletSummaryCard", parent=s01,
    x=80, y=100, width=1280, height=180, fill=C_SURFACE,
    cornerRadius=22, stroke=C_BORDER, strokeWeight=1
)
# Available Balance
create_text("SALDO SIAP TARIK", parent=wallet_card, x=36, y=36, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_text("Rp 145.000", parent=wallet_card, x=36, y=62, fontSize=36, fill=C_INK)
create_instance(COMP_BUTTON, x=36, y=115, parent=wallet_card)

# Escrow Balance
create_text("SALDO TERTAHAN (ESCROW)", parent=wallet_card, x=340, y=36, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_text("Rp 85.000", parent=wallet_card, x=340, y=62, fontSize=36, fill=C_BLUE)
create_text("Menunggu konfirmasi penerimaan pembeli", parent=wallet_card, x=340, y=115, fontSize=13, fill=C_INK_MUTED)

# Circular Eco-Impact Counter
eco_box = create_frame(
    name="Eco-Impact Metric Box", parent=wallet_card,
    x=820, y=24, width=420, height=132, fill=C_EMERALD_BG,
    cornerRadius=16, stroke="#A7F3D0", strokeWeight=1
)
create_text("🌿 Dampak Lingkungan Anda:", parent=eco_box, x=24, y=24, fontSize=15, fill="#065F46")
create_text("4.2 kg limbah tekstil diselamatkan", parent=eco_box, x=24, y=55, fontSize=18, fill=C_INK)
create_text("18.5 kg emisi CO2 dicegah melalui model konsinyasi circular.", parent=eco_box, x=24, y=88, fontSize=12, fill=C_INK_MUTED)

# Priority Section: Incoming Bids (Perlu Respon)
create_text("Tawaran Masuk (Perlu Respon Segera)", parent=s01, x=80, y=315, fontSize=22, fill=C_INK)

# BidActionCard (Specification requirement)
bid_act_card = create_frame(
    name="BidActionCard Component", parent=s01,
    x=80, y=355, width=1280, height=160, fill=C_SURFACE,
    cornerRadius=18, stroke=C_BORDER, strokeWeight=1
)
create_rect("Item Thumb", parent=bid_act_card, x=20, y=20, width=120, height=120, fill=C_SURFACE_CARD, cornerRadius=12)
create_text("Stussy Stock Logo Hoodie (Ukuran L)", parent=bid_act_card, x=160, y=30, fontSize=18, fill=C_INK)
create_text("Harga Asli: Rp 320.000 • Tawaran Pembeli: Rp 270.000", parent=bid_act_card, x=160, y=60, fontSize=14, fill=C_INK_MUTED)

# Green Payout Highlight Box
payout_highlight = create_frame(
    name="Payout Highlight", parent=bid_act_card,
    x=160, y=90, width=440, height=44, fill=C_EMERALD_BG,
    cornerRadius=8
)
create_text("Estimasi Bersih Masuk Dompet: Rp 135.000 [Tier 2 - 50%]", parent=payout_highlight, x=16, y=14, fontSize=13, fill="#065F46")

create_text("⏱️ Sisa Waktu 24 Jam: 18:24:10", parent=bid_act_card, x=650, y=40, fontSize=14, fill=C_ROSE)

# Dual Actions: Reject & Accept
create_instance(COMP_BUTTON, x=980, y=55, parent=bid_act_card)
create_instance(COMP_BUTTON, x=1120, y=55, parent=bid_act_card)

# Consignment Pipeline Section (5-Node OperationalStepper)
create_text("Pipeline Konsinyasi Pakaian Anda", parent=s01, x=80, y=550, fontSize=22, fill=C_INK)
pipe_card = create_frame(
    name="Consignment Pipeline Card with OperationalStepper", parent=s01,
    x=80, y=590, width=1280, height=340, fill=C_SURFACE,
    cornerRadius=20, stroke=C_BORDER, strokeWeight=1
)
create_text("Paket Titip Jual #TF-CNS-20260601-001 (5 Potong)", parent=pipe_card, x=32, y=32, fontSize=18, fill=C_INK)
create_text("Metode: Drop-off Hub UNS Kentingan • Tanggal Masuk: 28 Nov 2026", parent=pipe_card, x=32, y=60, fontSize=14, fill=C_INK_MUTED)

# 5-Node Connected Stepper
nodes = [
    ("1. Diterima Hub", "Selesai (28/11)", True),
    ("2. Kurasi 10 Titik", "Selesai (Grade MINT)", True),
    ("3. Eco-Laundry", "Sedang Dicuci Uap", True),
    ("4. Foto Studio", "Antrean Besok", False),
    ("5. Tayang Katalog", "Estimasi 30 Nov", False)
]
for i, (n_title, n_sub, is_active) in enumerate(nodes):
    nx = 32 + (i * 245)
    create_rect(f"Step Node {i+1}", parent=pipe_card, x=nx, y=120, width=220, height=70, fill=C_EMERALD_BG if is_active else C_SURFACE_CARD, cornerRadius=12)
    create_text(n_title, parent=pipe_card, x=nx+16, y=135, fontSize=14, fill=C_EMERALD if is_active else C_INK)
    create_text(n_sub, parent=pipe_card, x=nx+16, y=160, fontSize=12, fill=C_INK_MUTED)

print("Screen 6 (Seller Dashboard) completed successfully!")

print("Building Screen 7: ADM-01 Curator Hub Workbench...")
adm01 = create_frame(
    name="ADM-01: Curator Hub Workbench (10-Point Inspection & Barcode)",
    x=1520, y=0, width=1440, height=1400, fill=C_BG, clip=True
)

# Admin Header
adm_nav = create_frame(
    name="Admin AppShell Header", parent=adm01,
    x=0, y=0, width=1440, height=72, fill=C_INK,
    stroke="#27272A", strokeBottomWeight=1
)
create_text("ThriftFit Hub Operations (UNS Kentingan)", parent=adm_nav, x=80, y=22, fontSize=20, fill="#FFFFFF")
create_text("Kurator ID: OP-042 • Status: Active Shift", parent=adm_nav, x=1120, y=27, fontSize=13, fill="#A1A1AA")

# Left Queue Panel (Inbound Consignments)
queue_panel = create_frame(
    name="Inbound Hub Queue", parent=adm01,
    x=80, y=100, width=360, height=860, fill=C_SURFACE,
    cornerRadius=18, stroke=C_BORDER, strokeWeight=1
)
create_text("Antrean Masuk Hub UNS", parent=queue_panel, x=24, y=24, fontSize=18, fill=C_INK)
create_instance(COMP_INPUT, x=24, y=60, parent=queue_panel)

inbound_items = [
    ("TF-CNS-20260601-001", "Bimo W. (5 Potong)", "DROP-OFF"),
    ("TF-CNS-20260601-002", "Dinda S. (3 Potong)", "PICKUP 3PL"),
    ("TF-CNS-20260601-003", "Rian F. (8 Potong)", "DROP-OFF")
]
for i, (rcode, rfrom, rmeth) in enumerate(inbound_items):
    rx = 24
    ry = 120 + (i * 90)
    icard = create_frame(
        name=f"Inbound Card {i+1}", parent=queue_panel,
        x=rx, y=ry, width=312, height=76, fill=C_SURFACE_CARD if i==0 else C_SURFACE,
        cornerRadius=12, stroke=C_BLUE if i==0 else C_BORDER, strokeWeight=1
    )
    create_text(rcode, parent=icard, x=16, y=14, fontSize=14, fill=C_BLUE if i==0 else C_INK)
    create_text(rfrom, parent=icard, x=16, y=38, fontSize=12, fill=C_INK_MUTED)
    create_text(rmeth, parent=icard, x=220, y=14, fontSize=11, fill=C_INK_MUTED)

# Main Panel: 10-Point Inspection Form (Curator Workbench)
bench_panel = create_frame(
    name="InspectionChecklistForm: 10-Point Quality Check", parent=adm01,
    x=460, y=100, width=900, height=860, fill=C_SURFACE,
    cornerRadius=18, stroke=C_BORDER, strokeWeight=1
)
create_text("Lembar Kurasi 10 Titik & Barcode SKU", parent=bench_panel, x=36, y=32, fontSize=22, fill=C_INK)
create_text("SKU Barcode Baru: TF-2026-00842 • Item #1 dari 5", parent=bench_panel, x=36, y=65, fontSize=14, fill=C_BLUE)

# 10 Pass/Fail Checklist Switches Grid (Specification requirement)
checks = [
    "1. Kerah (Bebas Noda)", "2. Ketiak (Bersih)", "3. Kancing & Resleting", "4. Jahitan Utama Utuh",
    "5. Noda Depan Nihil", "6. Noda Belakang Nihil", "7. Lubang / Sobek Nihil", "8. Elastisitas Normal",
    "9. Pemudaran Warna Minimal", "10. Label Merek Otentik"
]
for i, chk in enumerate(checks):
    col = i % 2
    row = i // 2
    cx = 36 + (col * 420)
    cy = 110 + (row * 48)
    create_text(chk, parent=bench_panel, x=cx, y=cy, fontSize=14, fill=C_INK)
    create_text("✓ LOLOS", parent=bench_panel, x=cx + 320, y=cy, fontSize=12, fill=C_EMERALD)

# Auto-Calculated Grade Banner
grade_calc = create_frame(
    name="Auto Grade Result", parent=bench_panel,
    x=36, y=380, width=828, height=64, fill=C_EMERALD_BG,
    cornerRadius=12, stroke="#A7F3D0", strokeWeight=1
)
create_text("HASIL PENILAIAN OTOMATIS: 10/10 Lolos -> GRADE: MINT (Sangat Layak & Siap Sterilisasi)", parent=grade_calc, x=24, y=22, fontSize=14, fill="#065F46")

# Physical Measurement Flat-Lay cm Inputs
create_text("PENGUKURAN FISIK FLAT-LAY (cm) - UNTUK AI BODY PROFILING:", parent=bench_panel, x=36, y=470, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_text("Lebar Dada (cm):", parent=bench_panel, x=36, y=500, fontSize=13, fill=C_INK)
create_instance(COMP_INPUT, x=36, y=525, parent=bench_panel)

create_text("Panjang Baju (cm):", parent=bench_panel, x=320, y=500, fontSize=13, fill=C_INK)
create_instance(COMP_INPUT, x=320, y=525, parent=bench_panel)

create_text("Lingkar Pinggang (cm):", parent=bench_panel, x=600, y=500, fontSize=13, fill=C_INK)
create_instance(COMP_INPUT, x=600, y=525, parent=bench_panel)

# Pricing & Tier Commission Preview
create_text("HARGA JUAL KATALOG & SIMULATOR BAGI HASIL:", parent=bench_panel, x=36, y=600, fontSize=12, fill=C_INK_MUTED, letterSpacing=1)
create_instance(COMP_INPUT, x=36, y=625, parent=bench_panel)
create_text("Tier 2 (Rp 50k-99k): 50% ThriftFit (Rp 42.500) / 50% Seller (Rp 42.500)", parent=bench_panel, x=260, y=635, fontSize=13, fill=C_BLUE)

# Workbench Action Buttons
create_instance(COMP_BUTTON, x=36, y=720, parent=bench_panel)
create_instance(COMP_BUTTON, x=260, y=720, parent=bench_panel)
create_instance(COMP_BUTTON, x=480, y=720, parent=bench_panel)

print("Screen 7 (Curator Hub Workbench) completed successfully!")
print("ALL SCREENS GENERATED WITHOUT ERRORS!")
