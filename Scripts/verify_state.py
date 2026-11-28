"""
Better approach: use ui.screenshot with viewport controls
First select a node, then zoom to fit, then screenshot
"""
import sys, json, time, shutil, base64
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'

def save_screenshot(name, data=None, path=None):
    dest = f"{SCRATCH}/{name}.png"
    if data:
        with open(dest, 'wb') as f:
            f.write(base64.b64decode(data))
        print(f"✓ {name}")
        return dest
    elif path:
        shutil.copy(path, dest)
        print(f"✓ {name}")
        return dest
    return None

def select_and_screenshot(name, node_ids, zoom=True):
    """Select nodes, optionally zoom to fit, then screenshot"""
    # Select the node
    exec_cmd('select.set', {'ids': node_ids})
    time.sleep(0.3)
    
    # Zoom to fit selection
    if zoom:
        exec_cmd('view.zoomToFit', {'ids': node_ids})
        time.sleep(0.3)
    
    # Screenshot
    r = figcraft_call('ui.screenshot', {'node': node_ids[0]})
    result = r.get('result', {})
    if result.get('data'):
        return save_screenshot(name, data=result['data'])
    elif result.get('path'):
        return save_screenshot(name, path=result['path'])
    print(f"✗ {name}: {r}")
    return None

def switch_page(pid):
    exec_cmd('page.select', {'id': pid})
    time.sleep(0.5)

# ============================================================
print("=== Verifying footer is dark navy ===")
switch_page(117671)
time.sleep(0.3)

# Check fills on footer instance
footer = node_get(118974)
print(f"Footer instance fills: {footer.get('fills', [])}")

# Check fills on footer master
switch_page(117256)
time.sleep(0.2)
master = node_get(118666)
print(f"Footer master fills: {master.get('fills', [])}")

# ============================================================
print("\n=== Checking Frame 88 (CTA section) ===")
frame88 = node_get(118667)
print(f"Frame 88 fills: {frame88.get('fills', [])}")
print(f"Frame 88 name: {frame88.get('name', '?')}")
print(f"Frame 88 w×h: {frame88.get('absoluteBounds', {})}")

# ============================================================
print("\n=== P-01 Section checks ===")
switch_page(117671)
time.sleep(0.3)

# Check P-01 structure
sections = ['AppShell Top Header', 'Hero Section', 'Baru Dikurasi Minggu Ini', 
            'Lelang Pilihan Hari Ini', 'Hub Kurasi & Jaminan']
ids = [118731, 118766, 118792, 118923, 118951]
for sid, sname in zip(ids, sections):
    n = node_get(sid)
    bounds = n.get('absoluteBounds', {})
    fills = n.get('fills', [])
    fill_hex = ''
    if fills:
        c = fills[0].get('color', {})
        r = int(c.get('r', 0)*255); g = int(c.get('g', 0)*255); b = int(c.get('b', 0)*255)
        fill_hex = f"#{r:02X}{g:02X}{b:02X}"
    print(f"  [{sid}] {sname}: y={bounds.get('y',0):.0f} h={bounds.get('height',0):.0f} fill={fill_hex}")
