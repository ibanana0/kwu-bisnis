"""
Take zoomed screenshots of key sections for verification
"""
import sys, json, time, shutil, base64
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set, walk_find

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'

def screenshot_node(name, node_id=None, scale=2):
    p = {'scale': scale}
    if node_id:
        p['node'] = node_id
    r = figcraft_call('ui.screenshot', p)
    result = r.get('result', {})
    if result.get('data'):
        dest = f"{SCRATCH}/{name}.png"
        with open(dest, 'wb') as f:
            f.write(base64.b64decode(result['data']))
        print(f"✓ {name} ({result.get('width')}x{result.get('height')})")
        return dest
    elif result.get('path'):
        dest = f"{SCRATCH}/{name}.png"
        shutil.copy(result['path'], dest)
        print(f"✓ {name}")
        return dest
    print(f"✗ {name}: {r}")
    return None

def switch_page(pid):
    exec_cmd('page.select', {'id': pid})
    time.sleep(0.5)

# ============================================================
# Zoom into footer on P-01 (node 118974 = footer instance)
# ============================================================
print("=== Zoomed screenshots ===")
switch_page(117671)
time.sleep(0.3)

# Footer instance
screenshot_node('zoom_p01_footer', 118974)
time.sleep(0.3)

# Hero section - first child of P-01 frame
p01_children = node_get(118730).get('children', [])
print(f"\nP-01 children ({len(p01_children)} total):")
for i, ch in enumerate(p01_children):
    print(f"  [{i}] id={ch['id']} name={ch.get('name', '?')} type={ch.get('type', '?')}")
    if i >= 12:
        print("  ...")
        break

# Screenshot first few sections
if p01_children:
    # Navbar (first child usually)
    screenshot_node('zoom_p01_navbar', p01_children[0]['id'] if p01_children else None)
    time.sleep(0.2)
    # Hero section (second child)
    if len(p01_children) > 1:
        screenshot_node('zoom_p01_hero', p01_children[1]['id'])
    time.sleep(0.2)

# ============================================================
# P-02 Catalogue - close up
# ============================================================
time.sleep(0.3)
screenshot_node('zoom_p02_full', 119038)
time.sleep(0.3)

# ============================================================
# A-05 ThriftAlbum
# ============================================================
switch_page(117672)
time.sleep(0.3)
page_children = node_get(117672).get('children', [])
print(f"\nAI Body page children ({len(page_children)} total):")
for ch in page_children:
    print(f"  [{ch['id']}] {ch.get('name', '?')}")

for ch in page_children:
    name = ch.get('name', str(ch['id']))
    if 'ThriftAlbum' in name or 'A-05' in name:
        screenshot_node('zoom_a05', ch['id'])

# ============================================================
# S-01 Seller Dashboard close-up
# ============================================================
switch_page(117673)
time.sleep(0.3)
page_children = node_get(117673).get('children', [])
print(f"\nSeller page children:")
for ch in page_children:
    print(f"  [{ch['id']}] {ch.get('name', '?')}")
    
for ch in page_children:
    if 'S-01' in ch.get('name', '') or 'Seller' in ch.get('name', ''):
        screenshot_node('zoom_s01', ch['id'])
        
print("\nDone with zoomed screenshots!")
