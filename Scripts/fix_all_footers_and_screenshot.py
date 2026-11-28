"""
1. Fix footer instances on P-02 and P-03 (and any other pages)
2. Take full page screenshots of all 7 screens
"""
import sys, json, time, shutil
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set, walk_find

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'
NAVY = '#0D1B2A'
WHITE = '#FFFFFF'
MUTED = '#94A3B8'
BORDER_DARK = '#1E3A5F'

def switch_page(pid):
    r = exec_cmd('page.select', {'id': pid})
    time.sleep(0.5)
    return r

def screenshot_node(name, node_id):
    r = figcraft_call('ui.screenshot', {'node': node_id})
    if r.get('ok') and r.get('result', {}).get('path'):
        dest = f"{SCRATCH}/{name}.png"
        shutil.copy(r['result']['path'], dest)
        print(f"✓ Screenshot: {name}")
        return dest
    else:
        # Try data
        result = r.get('result', {})
        if result.get('data'):
            import base64
            dest = f"{SCRATCH}/{name}.png"
            with open(dest, 'wb') as f:
                f.write(base64.b64decode(result['data']))
            print(f"✓ Screenshot (data): {name}")
            return dest
        print(f"✗ Screenshot failed for {name}: {r.get('error')}")
        return None

def fix_footer_in_frame(frame_id, frame_name):
    """Find and fix footer instances in a frame"""
    n = node_get(frame_id)
    for ch in n.get('children', []):
        if ch.get('type') == 'INSTANCE' and ch.get('mainComponent') == 118666:
            iid = ch['id']
            r = node_set(iid, fill=NAVY)
            print(f"  Fixed footer in {frame_name}: [{iid}] → {r.get('ok')}")
            # Also fix child texts in instance to white
            inst_texts = walk_find(iid, lambda n: n.get('type') == 'TEXT')
            for t in inst_texts:
                chars = t.get('characters', '')
                if '©' in chars or 'kebijakan' in chars.lower() or 'syarat' in chars.lower():
                    node_set(t['id'], fill=MUTED)
                else:
                    node_set(t['id'], fill=WHITE)
            return iid
    return None

# ============================================================
# Fix footer on P-02 and P-03 (Page 117671)
# ============================================================
print("=== Fix footer instances on Buyer Experience page ===")
switch_page(117671)

# P-01: 118730 (already fixed - instance 118974)
# P-02: 119038, P-03: 119471
for frame_id, frame_name in [(119038, 'P-02'), (119471, 'P-03')]:
    fix_footer_in_frame(frame_id, frame_name)

# ============================================================
# Fix footer on AI Body & Bidding page (117672)
# ============================================================
print("\n=== Fix footer instances on AI Body & Bidding page ===")
switch_page(117672)
page_children = node_get(117672).get('children', [])
for ch in page_children:
    if ch.get('type') == 'FRAME':
        fix_footer_in_frame(ch['id'], ch.get('name', str(ch['id'])))

# ============================================================
# Fix footer on Seller & Hub Ops page (117673)
# ============================================================
print("\n=== Fix footer instances on Seller & Hub Ops page ===")
switch_page(117673)
page_children = node_get(117673).get('children', [])
for ch in page_children:
    if ch.get('type') == 'FRAME':
        fix_footer_in_frame(ch['id'], ch.get('name', str(ch['id'])))

# ============================================================
# Take screenshots of all pages
# ============================================================
print("\n=== Taking screenshots of all pages ===")

# P-01: Landing Page
switch_page(117671)
time.sleep(0.3)
screenshot_node('final_p01', 118730)

# P-02: Catalogue
time.sleep(0.3)
screenshot_node('final_p02', 119038)

# P-03: Product Detail
time.sleep(0.3)
screenshot_node('final_p03', 119471)

# AI Body pages
switch_page(117672)
time.sleep(0.3)
page_children = node_get(117672).get('children', [])
for ch in page_children:
    if ch.get('type') == 'FRAME':
        safe_name = ch.get('name', str(ch['id'])).replace('/', '_').replace(' ', '_').replace(':', '')[:30]
        screenshot_node(f'final_{safe_name}', ch['id'])
        time.sleep(0.3)

# Seller pages
switch_page(117673)
time.sleep(0.3)
page_children = node_get(117673).get('children', [])
for ch in page_children:
    if ch.get('type') == 'FRAME':
        safe_name = ch.get('name', str(ch['id'])).replace('/', '_').replace(' ', '_').replace(':', '')[:30]
        screenshot_node(f'final_{safe_name}', ch['id'])
        time.sleep(0.3)

print("\nDone!")
