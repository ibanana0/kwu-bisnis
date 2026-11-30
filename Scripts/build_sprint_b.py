"""Sprint B - Buat halaman A-01 Login, A-02 Register, P-08 Wishlist, P-09 Search.

Frame baru diletakkan berdampingan di halaman Buyer (117671), mulai dari x=13680
(setelah A-05 di x=12160, right edge = 13600).

Tidak menggunakan instance.create (ID komponen shadcn lama tidak valid di dokumen
ini). Button/input/badge dibuat sebagai frame native (rect + text) untuk
kemudahan dan konsistensi.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, select_page  # noqa: E402

BUYER = 117671

# ---- Design tokens (sama dengan build_components_and_vars.py) ----
C_BG = "#FAFAFA"
C_SURFACE = "#FFFFFF"
C_SURFACE_CARD = "#F3F4F6"
C_INK = "#0A0A0A"
C_INK_MUTED = "#71717A"
C_BORDER = "#E5E7EB"
C_BLUE = "#006AFF"
C_EMERALD = "#10B981"
C_EMERALD_BG = "#ECFDF5"
C_NAVY = "#0D1B2A"

# ---- X positions (side-by-side on Buyer page) ----
X_LOGIN = 13680   # A-01
X_REGISTER = 15200  # A-02
X_WISHLIST = 16720  # P-08
X_SEARCH = 18240    # P-09

FRAME_W = 1440
FRAME_H = 1500


def create_node(node_type, parent=None, **props):
    p = {'type': node_type}
    if parent is not None:
        p['parent'] = parent
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        print(f"  ! create {node_type} failed: {res.get('error')}")
        return None
    nid = res['result']['id']
    if props:
        set_props = {'id': nid}
        set_props.update(props)
        sres = exec_cmd('node.set', set_props)
        if not sres.get('ok'):
            print(f"  ! node.set on {nid} failed: {sres.get('error')}")
    return nid


def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)


def create_text(characters, parent=None, **props):
    return create_node('TEXT', parent=parent, characters=characters, **props)


def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)


def button(parent, x, y, label, w=160, h=40, variant="primary", name="Button"):
    """Tombol native: primary (hitam putih teks), secondary (outline)."""
    if variant == "primary":
        fill = C_INK
        text_color = C_SURFACE
        stroke = None
    elif variant == "secondary":
        fill = None  # transparan
        text_color = C_INK
        stroke = C_BORDER
    else:  # ghost
        fill = C_SURFACE_CARD
        text_color = C_INK
        stroke = None

    props = {'name': name, 'x': x, 'y': y, 'width': w, 'height': h,
             'cornerRadius': 9999}
    if fill:
        props['fill'] = fill
    if stroke:
        props['stroke'] = stroke
        props['strokeWeight'] = 1

    btn = create_frame(name, parent=parent, **{k: v for k, v in props.items() if k != 'name'})
    create_text(label, parent=btn, x=0, y=0, width=w, height=h,
                fontSize=14, fontStyle="Medium", textAlign="center",
                textAlignVertical="middle", fill=text_color)
    return btn


def input_field(parent, x, y, w=320, h=44, placeholder="", name="Input"):
    """Input native: kotak dengan border, teks di dalam."""
    frame = create_frame(name, parent=parent, x=x, y=y, width=w, height=h,
                         fill=C_SURFACE, cornerRadius=12, stroke=C_BORDER,
                         strokeWeight=1)
    create_text(placeholder or "", parent=frame, x=16, y=0, width=w - 32,
                height=h, fontSize=14, fill=C_INK, textAlignVertical="middle")
    return frame


def badge(parent, x, y, label, w=96, h=28, variant="emerald", name="Badge"):
    """Badge native: pill kecil."""
    colors = {
        "emerald": (C_EMERALD_BG, "#065F46"),
        "blue": (C_EMERALD_BG, C_BLUE),
        "muted": (C_SURFACE_CARD, C_INK_MUTED),
    }
    fill, text_color = colors.get(variant, (C_SURFACE_CARD, C_INK_MUTED))
    b = create_frame(name, parent=parent, x=x, y=y, width=w, height=h,
                     fill=fill, cornerRadius=9999)
    create_text(label, parent=b, x=0, y=0, width=w, height=h,
                fontSize=11, fontStyle="Medium", textAlign="center",
                textAlignVertical="middle", fill=text_color)
    return b


def header(nav_parent, title, x=0, y=0, w=FRAME_W):
    """AppShell header konsisten di semua halaman."""
    nav = create_frame("AppShell Header", parent=nav_parent, x=x, y=y, width=w,
                       height=72, fill=C_SURFACE, stroke=C_BORDER,
                       strokeBottomWeight=1)
    create_text("ThriftFit", parent=nav, x=80, y=22, fontSize=24,
                fontFamily="Inter", fontStyle="Regular", fill=C_INK)
    input_field(nav, x=300, y=18, w=260, h=36, placeholder="Cari blazer, jaket, kemeja...")
    button(nav, x=1270, y=18, label="Masuk", w=120, h=36, variant="primary",
           name="Masuk")
    return nav


def product_card(parent, cx, cy, title, brand, price, fit_lbl, hyg_lbl,
                 card_w=390, card_h=540, photo_w=366, photo_h=440):
    """Product card konsisten untuk Wishlist & Search (mirip TF/ProductCatalogCard)."""
    card = create_frame(f"Card: {title}", parent=parent, x=cx, y=cy,
                        width=card_w, height=card_h, fill=C_SURFACE,
                        cornerRadius=20, stroke=C_BORDER, strokeWeight=1)
    photo = create_rect("Garment Photo", parent=card, x=0, y=0,
                        width=photo_w, height=photo_h, fill=C_SURFACE_CARD,
                        cornerRadius=20)
    badge(card, 14, 14, fit_lbl, w=96, h=28, variant="emerald", name="Fit Badge")
    badge(card, card_w - 126, 14, hyg_lbl, w=112, h=28, variant="muted",
          name="Grade Badge")
    create_text(brand.upper(), parent=card, x=4, y=456, fontSize=12,
                fill=C_INK_MUTED, letterSpacing=1)
    create_text(title, parent=card, x=4, y=476, fontSize=16,
                fill=C_INK, fontStyle="Regular")
    create_text(price, parent=card, x=4, y=504, fontSize=16,
                fill=C_INK, fontStyle="Regular")
    button(card, x=4, y=534, label="Beli", w=160, h=36, variant="primary",
           name="Beli")
    return card


def main():
    select_page(BUYER)

    # =====================================================================
    # A-01 LOGIN
    # =====================================================================
    print("Building A-01 Login...")
    login = create_frame("A-01: Login", x=X_LOGIN, y=0, width=FRAME_W,
                         height=FRAME_H, fill=C_BG, clip=True)

    header(login, "Masuk")

    # Auth card centered
    card = create_frame("Login Card", parent=login, x=440, y=120, width=560,
                        height=520, fill=C_SURFACE, cornerRadius=24,
                        stroke=C_BORDER, strokeWeight=1)

    create_text("Masuk ke akun", parent=card, x=40, y=40, fontSize=32,
                fontFamily="Inter", fontStyle="Regular", fill=C_INK)
    create_text("Selamat datang kembali. Masuk untuk melanjutkan belanja preloved.",
                parent=card, x=40, y=84, fontSize=15, fill=C_INK_MUTED, width=480)

    # Divider
    create_rect("Divider", parent=card, x=40, y=132, width=480, height=1,
                fill=C_BORDER)

    # Email
    create_text("Email", parent=card, x=40, y=156, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=180, w=480, h=44, placeholder="nama@email.com")

    # Password
    create_text("Kata sandi", parent=card, x=40, y=240, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=264, w=480, h=44, placeholder="••••••••")

    # Forgot password link
    create_text("Lupa kata sandi?", parent=card, x=380, y=320, fontSize=13,
                fill=C_BLUE, fontStyle="Medium")

    # Button pair: primary + ghost
    button(card, x=40, y=360, label="Masuk", w=480, h=44, variant="primary",
           name="Masuk")
    create_text("Atau lanjut sebagai tamu", parent=card, x=40, y=418,
                fontSize=13, fill=C_INK_MUTED, width=480, textAlign="center")

    # Secondary: daftar
    button(card, x=40, y=452, label="Buat akun baru", w=480, h=44,
           variant="secondary", name="Daftar")

    create_text("Dengan masuk Anda setuju terhadap Syarat & Ketentuan dan Kebijakan Privasi.",
                parent=card, x=40, y=508, fontSize=11, fill=C_INK_MUTED, width=480)

    # =====================================================================
    # A-02 REGISTER
    # =====================================================================
    print("Building A-02 Register...")
    register = create_frame("A-02: Register", x=X_REGISTER, y=0, width=FRAME_W,
                            height=FRAME_H, fill=C_BG, clip=True)

    header(register, "Daftar")

    card = create_frame("Register Card", parent=register, x=440, y=120, width=560,
                        height=660, fill=C_SURFACE, cornerRadius=24,
                        stroke=C_BORDER, strokeWeight=1)

    create_text("Buat akun baru", parent=card, x=40, y=40, fontSize=32,
                fontFamily="Inter", fontStyle="Regular", fill=C_INK)
    create_text("Bergabung dengan komunitas ThriftFit dan mulai titip atau belanja pakaian preloved.",
                parent=card, x=40, y=84, fontSize=15, fill=C_INK_MUTED, width=480)

    # Nama
    create_text("Nama lengkap", parent=card, x=40, y=140, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=164, w=480, h=44, placeholder="Budi Santoso")

    # Email
    create_text("Email", parent=card, x=40, y=224, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=248, w=480, h=44, placeholder="nama@email.com")

    # Password
    create_text("Kata sandi", parent=card, x=40, y=308, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=332, w=480, h=44, placeholder="••••••••")

    # Konfirmasi password
    create_text("Konfirmasi kata sandi", parent=card, x=40, y=392, fontSize=13,
                fill=C_INK, fontStyle="Medium")
    input_field(card, x=40, y=416, w=480, h=44, placeholder="••••••••")

    # Checkbox setuju syarat
    cb = create_frame("Checkbox", parent=card, x=40, y=476, width=20, height=20,
                      fill=C_SURFACE, cornerRadius=6, stroke=C_BORDER,
                      strokeWeight=1)
    create_text("Saya setuju dengan Syarat & Ketentuan dan Kebijakan Privasi ThriftFit.",
                parent=card, x=70, y=480, fontSize=12, fill=C_INK_MUTED, width=440)

    # Button pair
    button(card, x=40, y=524, label="Daftar", w=480, h=44, variant="primary",
           name="Daftar")
    create_text("Sudah punya akun? Masuk", parent=card, x=40, y=582,
                fontSize=13, fill=C_BLUE, fontStyle="Medium")

    # =====================================================================
    # P-08 WISHLIST
    # =====================================================================
    print("Building P-08 Wishlist...")
    wishlist = create_frame("P-08: Wishlist / Saved", x=X_WISHLIST, y=0,
                            width=FRAME_W, height=FRAME_H, fill=C_BG, clip=True)

    header(wishlist, "Wishlist")

    create_text("Item yang Anda simpan", parent=wishlist, x=80, y=104,
                fontSize=28, fontFamily="Inter", fontStyle="Regular", fill=C_INK)
    create_text("Simpan pakaian favorit untuk dibeli nanti. Item akan muncul di sini.",
                parent=wishlist, x=80, y=140, fontSize=15, fill=C_INK_MUTED, width=400)

    # Sort bar
    sort_bar = create_frame("Sort Bar", parent=wishlist, x=80, y=190, width=1280,
                            height=52, fill=C_SURFACE, cornerRadius=14,
                            stroke=C_BORDER, strokeWeight=1)
    create_text("Urutkan: Terbaru disimpan ▾", parent=sort_bar, x=20, y=17,
                fontSize=14, fill=C_INK)
    button(sort_bar, x=1120, y=8, label="Filter", w=120, h=36, variant="secondary",
           name="Filter")

    # Empty state (belum ada item disimpan)
    empty = create_frame("Empty State", parent=wishlist, x=80, y=262, width=1280,
                         height=420, fill=C_SURFACE, cornerRadius=20,
                         stroke=C_BORDER, strokeWeight=1)
    create_rect("Illustration", parent=empty, x=40, y=40, width=320, height=260,
                fill=C_SURFACE_CARD, cornerRadius=16)
    create_text("Belum ada item tersimpan", parent=empty, x=400, y=80, fontSize=22,
                fontStyle="Regular", fill=C_INK)
    create_text("Ketik tombol „Simpan“ pada card produk di Katalog atau Search untuk menambahkannya ke Wishlist.",
                parent=empty, x=400, y=120, fontSize=15, fill=C_INK_MUTED, width=560,
                lineHeight=22)

    # =====================================================================
    # P-09 SEARCH RESULTS
    # =====================================================================
    print("Building P-09 Search Results...")
    search = create_frame("P-09: Search Results", x=X_SEARCH, y=0, width=FRAME_W,
                          height=FRAME_H, fill=C_BG, clip=True)

    header(search, "Pencarian")

    # Search bar prominent
    create_text("Cari pakaian preloved", parent=search, x=80, y=104, fontSize=28,
                fontStyle="Regular", fill=C_INK)
    search_input = create_frame("Search Input", parent=search, x=80, y=144,
                                width=560, height=44, fill=C_SURFACE,
                                cornerRadius=12, stroke=C_BORDER, strokeWeight=1)
    create_text("", parent=search_input, x=16, y=0, width=528, height=40,
                fontSize=14, fill=C_INK, textAlignVertical="middle")

    # Sort bar
    sort_bar = create_frame("Sort Bar", parent=search, x=80, y=208, width=1280,
                            height=52, fill=C_SURFACE, cornerRadius=14,
                            stroke=C_BORDER, strokeWeight=1)
    create_text("Menampilkan 128 hasil untuk “jaket”", parent=sort_bar, x=20, y=17,
                fontSize=14, fill=C_INK)
    create_text("Urutkan: Relevansi ▾", parent=sort_bar, x=980, y=17, fontSize=14,
                fill=C_BLUE, fontStyle="Medium")

    # Filter chips
    chips = ["Outerwear", "Jaket", "MINT", "Steril Uap", "Rp 100k–500k"]
    cx = 80
    for chip in chips:
        chip_frame = create_frame(f"Chip: {chip}", parent=search, x=cx, y=276,
                                  width=140, height=32, fill=C_SURFACE_CARD,
                                  cornerRadius=9999, stroke=C_BORDER, strokeWeight=1)
        create_text(chip, parent=chip_frame, x=10, y=6, fontSize=12,
                    fill=C_INK, fontStyle="Medium")
        cx += 150

    # 3-column product grid
    grid_data = [
        ("Vintage Carhartt Detroit Jacket", "Carhartt", "Rp 285.000", "98% Pas", "MINT"),
        ("Uniqlo U Oversized Crewneck", "Uniqlo", "Rp 95.000", "95% Pas", "VERY GOOD"),
        ("Stussy Stock Hoodie", "Stussy", "Rp 320.000", "92% Agak Longgar", "MINT"),
        ("Dickies 874 Work Pants", "Dickies", "Rp 175.000", "99% Pas", "MINT"),
        ("Patagonia Retro-X Fleece", "Patagonia", "Rp 450.000", "96% Pas", "MINT"),
        ("Levi's 501 Original Vintage", "Levi's", "Rp 210.000", "94% Pas", "VERY GOOD"),
    ]
    for i, (title, brand, price, fit_lbl, hyg_lbl) in enumerate(grid_data):
        row = i // 3
        col = i % 3
        gx = 80 + (col * 453)
        gy = 330 + (row * 460)
        product_card(search, gx, gy, title, brand, price, fit_lbl, hyg_lbl,
                     card_w=390, card_h=540, photo_w=366, photo_h=440)

    print("Sprint B selesai: 4 halaman baru dibuat.")
    print("  A-01 Login   -> x=%d" % X_LOGIN)
    print("  A-02 Register -> x=%d" % X_REGISTER)
    print("  P-08 Wishlist -> x=%d" % X_WISHLIST)
    print("  P-09 Search   -> x=%d" % X_SEARCH)


if __name__ == "__main__":
    main()
