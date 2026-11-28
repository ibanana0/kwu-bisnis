import json, base64, os, time
from tf_core import *

SCRATCH = "/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch"

with open("tf_registry.json") as f:
    reg = json.load(f)
COMPS = reg["components"]

# 1. Inspect & fix TF/FooterApple (118666) on Design System page (117256)
exec_cmd('page.select', {'id': 117256})
ft_master = node_get(COMPS['TF/FooterApple'])
for ch in ft_master.get('children', []):
    if ch.get('name') == 'Footer CTA Banner':
        node_set(ch['id'], fill="#0D1B2A")
        for sub in node_get(ch['id']).get('children', []):
            if sub.get('type') == 'TEXT':
                node_set(sub['id'], x=260, y=48, width=744, textAlign="center", fill="#FFFFFF")
            elif sub.get('type') == 'INSTANCE':
                # White pill button on dark banner
                node_set(sub['id'], fill="#FFFFFF", stroke="#FFFFFF", x=546, y=126)
                for tn in walk_find(sub['id'], lambda t: t.get('type') == 'TEXT'):
                    node_set(tn['id'], fill="#0A0A0A")
                for v in walk_find(sub['id'], lambda v: v.get('type') == 'VECTOR'):
                    node_set(v['id'], stroke="#0A0A0A")

# Fix wallet icon color inside TF/WalletSummaryCard (118633)
ws_master = node_get(COMPS['TF/WalletSummaryCard'])
for ch in ws_master.get('children', []):
    if ch.get('type') == 'INSTANCE':
        for v in walk_find(ch['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke="#FFFFFF")

# 2. Fix P-01 Landing Page (117671):
#    - Dynamic button spacing for category pills (no overlap!)
#    - Expand sec2 height to 1390 so Row 2 cards never clip
#    - Shift sec3, sec4, Footer down by +170px
#    - Ensure Footer CTA Banner inside instance renders dark navy #0D1B2A
exec_cmd('page.select', {'id': 117671})
doc = figcraft_call('document.inspect')['result']
curr = next(p for p in doc['pages'] if p['id'] == 117671)
p01 = next(ch for ch in curr['children'] if ch['name'] == 'P-01: Landing Page')
node_set(p01['id'], height=3740)

p01_children = node_get(p01['id']).get('children', [])
for ch in p01_children:
    cname = ch.get('name')
    cid = ch['id']
    if cname == 'Baru Dikurasi Minggu Ini':
        node_set(cid, height=1390)
        # Re-space the 5 category filter buttons cleanly without overlap
        sec2_ch = node_get(cid).get('children', [])
        cat_btns = [c for c in sec2_ch if c.get('type') == 'INSTANCE' and c.get('name') == 'Button']
        cur_x = 800
        for b in cat_btns:
            b_full = node_get(b['id'])
            bw = b_full.get('width', 80)
            node_set(b['id'], x=cur_x, y=144)
            cur_x += bw + 10
    elif cname == 'Lelang Pilihan Hari Ini':
        node_set(cid, y=2290)
    elif cname == 'Hub Kurasi & Jaminan':
        node_set(cid, y=2910)
    elif cname == 'TF/FooterApple' or ch.get('mainComponent') == COMPS['TF/FooterApple']:
        node_set(cid, y=3150)
        # Ensure Footer CTA Banner inside this instance inherits/receives #0D1B2A fill
        for sub in node_get(cid).get('children', []):
            if sub.get('name') == 'Footer CTA Banner':
                node_set(sub['id'], fill="#0D1B2A")

# 3. Fix P-04/05/06 QRISPaymentModal merchant label
exec_cmd('page.select', {'id': 117672})
doc2 = figcraft_call('document.inspect')['result']
curr2 = next(p for p in doc2['pages'] if p['id'] == 117672)
p05_b = next(ch for ch in curr2['children'] if ch['name'].startswith('P-04, P-05'))
for ch in node_get(p05_b['id']).get('children', []):
    if ch.get('name') == 'QRISPaymentModal':
        create_text("ThriftFit Hub Surakarta · NMID ID1020268492019", parent=ch['id'], x=68, y=384, fontSize=12, fill="#71717A")

# 4. Fix S-01 Seller Dashboard (117673):
#    - Fix white icon on 'Titip Jual Baru' button
#    - Add balanced right-hand column card ('Skema Komisi & Jadwal Cair') at x=924..1360 so left/right margins are symmetrical (80px)
exec_cmd('page.select', {'id': 117673})
doc3 = figcraft_call('document.inspect')['result']
curr3 = next(p for p in doc3['pages'] if p['id'] == 117673)
s01 = next(ch for ch in curr3['children'] if ch['name'] == 'S-01: Seller Dashboard')
for ch in node_get(s01['id']).get('children', []):
    if ch.get('type') == 'INSTANCE' and ch.get('name') == 'Button':
        for v in walk_find(ch['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke="#FFFFFF")
    if ch.get('mainComponent') == COMPS['TF/WalletSummaryCard']:
        for sub in node_get(ch['id']).get('children', []):
            if sub.get('type') == 'INSTANCE':
                for v in walk_find(sub['id'], lambda v: v.get('type') == 'VECTOR'):
                    node_set(v['id'], stroke="#FFFFFF")

# Right column card in S-01 aligning neatly to x=924, width=436 (right edge = 1360, matching OperationalStepper!)
tier_card = create_frame("Skema Komisi & Pencairan", parent=s01['id'], x=924, y=170, width=436, height=376, fill="#FFFFFF", cornerRadius=20, stroke="#E4E4E7", strokeWeight=1)
create_text("Skema Bagi Hasil Transparan", parent=tier_card, x=28, y=28, fontSize=18, fill="#0A0A0A")
create_text("Dihitung otomatis dari harga transaksi final.", parent=tier_card, x=28, y=56, fontSize=13, fill="#71717A")

tiers = [
    ("Tier 1 (Rp 30k – 49k)", "30% Penjual / 70% ThriftFit"),
    ("Tier 2 (Rp 50k – 99k)", "50% Penjual / 50% ThriftFit"),
    ("Tier 3 (Rp 100k ke atas)", "70% Penjual / 30% ThriftFit"),
]
for ti, (tname, tsplit) in enumerate(tiers):
    ty = 104 + ti * 64
    trow = create_frame(f"Tier {ti+1}", parent=tier_card, x=28, y=ty, width=380, height=52, fill="#FAFAFA", cornerRadius=12, stroke="#E4E4E7", strokeWeight=1)
    create_text(tname, parent=trow, x=16, y=17, fontSize=13, fill="#0A0A0A")
    create_text(tsplit, parent=trow, x=190, y=17, fontSize=12, fill="#006AFF")

create_text("Rekening Tujuan: BCA · 7830****12 (Terverifikasi)", parent=tier_card, x=28, y=320, fontSize=13, fill="#52525B")

# Capture updated screenshots of P-01 (full + footer zoom) and S-01
exec_cmd('page.select', {'id': 117671})
exec_cmd('select.set', {'ids': [p01['id']]})
exec_cmd('view.zoomSelection')
time.sleep(0.3)
shot1 = figcraft_call('ui.screenshot')
if shot1.get('ok'):
    with open(os.path.join(SCRATCH, "fixed_p01.png"), 'wb') as f:
        f.write(base64.b64decode(shot1['result']['data']))

# Zoom specifically to Footer on P-01 to verify dark navy CTA banner
ft_inst = next(c for c in node_get(p01['id']).get('children', []) if c.get('mainComponent') == COMPS['TF/FooterApple'] or c.get('name') == 'TF/FooterApple')
exec_cmd('select.set', {'ids': [ft_inst['id']]})
exec_cmd('view.zoomSelection')
time.sleep(0.3)
shot_ft = figcraft_call('ui.screenshot')
if shot_ft.get('ok'):
    with open(os.path.join(SCRATCH, "fixed_p01_footer.png"), 'wb') as f:
        f.write(base64.b64decode(shot_ft['result']['data']))

exec_cmd('page.select', {'id': 117673})
exec_cmd('select.set', {'ids': [s01['id']]})
exec_cmd('view.zoomSelection')
time.sleep(0.3)
shot_s01 = figcraft_call('ui.screenshot')
if shot_s01.get('ok'):
    with open(os.path.join(SCRATCH, "fixed_s01.png"), 'wb') as f:
        f.write(base64.b64decode(shot_s01['result']['data']))

print("Polish fixes and re-captures complete!")
