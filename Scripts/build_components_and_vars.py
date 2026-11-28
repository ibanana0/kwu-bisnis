from tf_core import *

# 1. Setup ThriftFit Figma Variables cleanly
vars_res = exec_cmd('variable.list')['result']
col = next((c for c in vars_res['collections'] if c['name'] == 'ThriftFit'), None)
if not col:
    col_id = exec_cmd('variable.createCollection', {'name': 'ThriftFit'})['result']['id']
else:
    col_id = col['id']

existing_vars = {v['name']: v['id'] for v in vars_res['variables'] if v['collection'] == col_id}

tokens = [
    ('tf/bg-page', 'color', '#FAFAFA'),
    ('tf/surface', 'color', '#FFFFFF'),
    ('tf/surface-muted', 'color', '#F5F5F4'),
    ('tf/ink-primary', 'color', '#0A0A0A'),
    ('tf/ink-secondary', 'color', '#52525B'),
    ('tf/ink-muted', 'color', '#71717A'),
    ('tf/border-subtle', 'color', '#E4E4E7'),
    ('tf/accent-blue', 'color', '#006AFF'),
    ('tf/fit-emerald', 'color', '#10B981'),
    ('tf/fit-emerald-bg', 'color', '#ECFDF5'),
    ('tf/bid-amber', 'color', '#D97706'),
    ('tf/bid-amber-bg', 'color', '#FFFBEB'),
    ('tf/danger-red', 'color', '#DC2626'),
    ('tf/footer-navy', 'color', '#0D1B2A'),
    ('tf/radius-card', 'number', 20),
    ('tf/radius-pill', 'number', 9999),
]

var_ids = {}
for name, vtype, val in tokens:
    if name in existing_vars:
        vid = existing_vars[name]
        exec_cmd('variable.set', {'id': vid, 'value': val})
    else:
        r = exec_cmd('variable.create', {'collection': col_id, 'name': name, 'type': vtype, 'value': val})
        vid = r['result']['id']
    var_ids[name] = vid

print(f"Synced {len(var_ids)} ThriftFit variables.")

# 2. Clear page 117256 completely so it only holds the clean Design System & Components
comp_page_id = 117256
exec_cmd('page.select', {'id': comp_page_id})
doc = figcraft_call('document.inspect')['result']
curr = next(p for p in doc['pages'] if p['id'] == comp_page_id)
for ch in curr.get('children', []):
    exec_cmd('node.delete', {'id': ch['id']})

# Create Board Header on Design System page
board = create_frame(
    name="ThriftFit Design System & Reusable Components",
    x=0, y=0, width=1440, height=1800,
    fill={'$var': var_ids['tf/bg-page']}
)
create_text("ThriftFit Design System & Reusable Components", parent=board, x=80, y=64, fontSize=36, fill={'$var': var_ids['tf/ink-primary']}, letterSpacing="-2%")
create_text("Editorial minimalist tokens, shadcn/ui primitives, and reusable domain components.", parent=board, x=80, y=114, fontSize=15, fill={'$var': var_ids['tf/ink-muted']})

# Section 1: Color & Token Swatches
create_text("Color Tokens (ThriftFit Variable Collection)", parent=board, x=80, y=180, fontSize=18, fill="#0A0A0A")
swatch_items = [
    ("bg-page", "#FAFAFA", "tf/bg-page"),
    ("surface", "#FFFFFF", "tf/surface"),
    ("surface-muted", "#F5F5F4", "tf/surface-muted"),
    ("ink-primary", "#0A0A0A", "tf/ink-primary"),
    ("ink-muted", "#71717A", "tf/ink-muted"),
    ("accent-blue", "#006AFF", "tf/accent-blue"),
    ("fit-emerald", "#10B981", "tf/fit-emerald"),
    ("bid-amber", "#D97706", "tf/bid-amber"),
    ("footer-navy", "#0D1B2A", "tf/footer-navy"),
]
for i, (sname, shex, vkey) in enumerate(swatch_items):
    sx = 80 + (i * 142)
    create_rect(f"Swatch {sname}", parent=board, x=sx, y=220, width=124, height=64, fill={'$var': var_ids[vkey]}, cornerRadius=12, stroke="#E4E4E7", strokeWeight=1)
    create_text(sname, parent=board, x=sx, y=294, fontSize=12, fill="#0A0A0A")
    create_text(shex, parent=board, x=sx, y=312, fontSize=11, fill="#71717A")

# Section 2: Customized Shadcn Primitives Showcase
create_text("Configured Shadcn Primitives", parent=board, x=80, y=370, fontSize=18, fill="#0A0A0A")
make_button("Mulai Belanja", x=80, y=410, parent=board, variant="Default", size="lg", rounded="Rounded", right_icon="arrow-right")
make_button("Titip Jual", x=270, y=410, parent=board, variant="Outline", size="lg", rounded="Rounded")
make_button("Ajukan Tawaran", x=410, y=410, parent=board, variant="Secondary", size="default", rounded="Rounded")
make_input("Cari blazer, jaket, kemeja...", x=80, y=475, parent=board, width=320, rounded="Rounded", left_icon="search")
make_input("Email address", x=420, y=475, parent=board, width=260, rounded="Rounded")

# Section 3: Reusable ThriftFit Domain Components (converted to COMPONENT nodes!)
create_text("Reusable Domain Components", parent=board, x=80, y=550, fontSize=18, fill="#0A0A0A")

def make_component_from_frame(frame_id):
    exec_cmd('select.set', {'ids': [frame_id]})
    r = exec_cmd('component.create')
    if r.get('ok'):
        return r['result']['id'] if isinstance(r.get('result'), dict) and 'id' in r['result'] else frame_id
    return frame_id

# 3.1 TF/ProductCatalogCard (390 x 540, clean Apple-like + Couture editorial card)
pc_frame = create_frame("TF/ProductCatalogCard", x=80, y=600, width=390, height=540, fill="#FFFFFF", cornerRadius=20)
pc_img = create_rect("Garment Photo", parent=pc_frame, x=0, y=0, width=390, height=440, fill="#F5F5F4", cornerRadius=20)
place_image(pc_img, "/tmp/thriftfit_photos/Teba_jacket.jpg")

# Subtle top pills (no emojis, crisp Lucide icons)
fit_pill = create_frame("Fit Badge", parent=pc_frame, x=14, y=14, width=96, height=28, fill="#FFFFFF", cornerRadius=9999)
create_ellipse("Fit Dot", parent=fit_pill, x=10, y=10, width=8, height=8, fill="#10B981")
create_text("98% Pas", parent=fit_pill, x=24, y=7, fontSize=12, fill="#0A0A0A")

grade_pill = create_frame("Grade Badge", parent=pc_frame, x=264, y=14, width=112, height=28, fill="#FFFFFF", cornerRadius=9999)
make_icon("shield-check", x=10, y=7, parent=grade_pill, size=14, stroke="#10B981")
create_text("Mint · Steril", parent=grade_pill, x=28, y=7, fontSize=12, fill="#0A0A0A")

# Meta below photo (quiet brand, clean name, price, biddable hint - matching Couture & Apple reference!)
create_text("Massimo Dutti", parent=pc_frame, x=4, y=456, fontSize=12, fill="#71717A")
create_text("Wool Tailored Teba Jacket", parent=pc_frame, x=4, y=476, fontSize=16, fill="#0A0A0A")
create_text("Rp 285.000", parent=pc_frame, x=4, y=504, fontSize=16, fill="#0A0A0A")
create_text("Bisa Tawar", parent=pc_frame, x=316, y=506, fontSize=12, fill="#006AFF")

# 3.2 TF/SizeComparisonBar (436 x 156)
sc_frame = create_frame("TF/SizeComparisonBar", x=510, y=600, width=436, height=156, fill="#F5F5F4", cornerRadius=16, stroke="#E4E4E7", strokeWeight=1)
create_ellipse("Status Dot", parent=sc_frame, x=20, y=24, width=8, height=8, fill="#10B981")
create_text("98% Pas di Badanmu · Regular Fit", parent=sc_frame, x=36, y=20, fontSize=14, fill="#0A0A0A")
create_text("Lingkar Dada Tubuh: 92 cm", parent=sc_frame, x=20, y=54, fontSize=12, fill="#52525B")
create_rect("Bar Body", parent=sc_frame, x=20, y=74, width=280, height=8, fill="#006AFF", cornerRadius=4)
create_text("Lingkar Dada Baju: 98 cm (+6 cm kelonggaran nyaman)", parent=sc_frame, x=20, y=98, fontSize=12, fill="#52525B")
create_rect("Bar Garment", parent=sc_frame, x=20, y=118, width=324, height=8, fill="#10B981", cornerRadius=4)

# 3.3 TF/BidActionCard (820 x 136)
ba_frame = create_frame("TF/BidActionCard", x=510, y=790, width=820, height=136, fill="#FFFFFF", cornerRadius=18, stroke="#E4E4E7", strokeWeight=1)
ba_thumb = create_rect("Garment Thumb", parent=ba_frame, x=16, y=16, width=104, height=104, fill="#F5F5F4", cornerRadius=12)
place_image(ba_thumb, "/tmp/thriftfit_photos/Blue_tailored_jacket.jpg")
create_text("Navy Wool Blazer · Ukuran M", parent=ba_frame, x=140, y=20, fontSize=16, fill="#0A0A0A")
create_text("Harga Katalog Rp 320.000 · Tawaran Pembeli Rp 270.000", parent=ba_frame, x=140, y=46, fontSize=13, fill="#71717A")
payout_pill = create_frame("Net Payout Pill", parent=ba_frame, x=140, y=80, width=340, height=34, fill="#ECFDF5", cornerRadius=8)
create_text("Bersih Masuk Dompet: Rp 189.000 (Tier 3 · 70%)", parent=payout_pill, x=12, y=9, fontSize=12, fill="#065F46")
make_button("Tolak", x=590, y=50, parent=ba_frame, variant="Outline", size="default", rounded="Rounded")
make_button("Terima", x=686, y=50, parent=ba_frame, variant="Default", size="default", rounded="Rounded")

# 3.4 TF/WalletSummaryCard (820 x 160)
ws_frame = create_frame("TF/WalletSummaryCard", x=510, y=960, width=820, height=160, fill="#FFFFFF", cornerRadius=20, stroke="#E4E4E7", strokeWeight=1)
create_text("Saldo Siap Tarik", parent=ws_frame, x=28, y=24, fontSize=12, fill="#71717A")
create_text("Rp 425.000", parent=ws_frame, x=28, y=46, fontSize=28, fill="#0A0A0A")
make_button("Tarik Dana", x=28, y=96, parent=ws_frame, variant="Default", size="default", rounded="Rounded", left_icon="wallet")
create_text("Tertahan Escrow", parent=ws_frame, x=250, y=24, fontSize=12, fill="#71717A")
create_text("Rp 189.000", parent=ws_frame, x=250, y=46, fontSize=28, fill="#006AFF")
create_text("Menunggu konfirmasi pembeli", parent=ws_frame, x=250, y=96, fontSize=12, fill="#71717A")
eco_pill = create_frame("Eco Impact Box", parent=ws_frame, x=520, y=24, width=272, height=112, fill="#ECFDF5", cornerRadius=14)
create_text("Dampak Sirkular", parent=eco_pill, x=20, y=20, fontSize=12, fill="#065F46")
create_text("4.2 kg Tekstil Diselamatkan", parent=eco_pill, x=20, y=44, fontSize=16, fill="#0A0A0A")
create_text("Setara 18.5 kg emisi CO2 dicegah", parent=eco_pill, x=20, y=72, fontSize=12, fill="#047857")

# Convert the 4 domain frames into real Figma COMPONENT nodes!
comp_ids = {}
for fid, cname in [
    (pc_frame, "TF/ProductCatalogCard"),
    (sc_frame, "TF/SizeComparisonBar"),
    (ba_frame, "TF/BidActionCard"),
    (ws_frame, "TF/WalletSummaryCard"),
]:
    cid = make_component_from_frame(fid)
    comp_ids[cname] = cid
    print(f"Created reusable component {cname} -> ID {cid}")

# Save variable & component IDs for the screen builders
with open("tf_registry.json", "w") as f:
    json.dump({"vars": var_ids, "components": comp_ids}, f, indent=2)

print("Design System & Components page built cleanly!")
