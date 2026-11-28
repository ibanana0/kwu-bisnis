"""
Fix footer comprehensively:
1. Set the main TF/FooterApple component background to dark navy #0D1B2A
2. The footer has 2 visual zones:
   a. Top CTA (Frame 88 with Newsletter sign-up) → dark navy bg
   b. Main links section + copyright bar → still dark navy (whole footer is dark)
3. Fix text colors to be white/light on the dark background
4. Update all text nodes inside to white (#FFFFFF) or muted (#94A3B8)
5. Take screenshot to verify
"""
import sys, json, time
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set, walk_find

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'

def switch_page(pid):
    r = exec_cmd('page.select', {'id': pid})
    time.sleep(0.4)
    return r

def screenshot(name, node_id=None):
    p = {}
    if node_id:
        p['node'] = node_id
    r = figcraft_call('ui.screenshot', p)
    if r.get('ok') and r.get('result', {}).get('path'):
        import shutil
        dest = f"{SCRATCH}/{name}.png"
        shutil.copy(r['result']['path'], dest)
        print(f"Screenshot saved: {dest}")
        return dest
    else:
        print(f"Screenshot failed: {r}")
        return None

NAVY = '#0D1B2A'
WHITE = '#FFFFFF'
MUTED = '#94A3B8'  # slate-400 for secondary text on dark bg
BORDER_DARK = '#1E3A5F'  # slightly lighter navy for borders

# ============================================================
# Step 1: Work on Design System page - fix master component
# ============================================================
print("=== Fixing TF/FooterApple master (118666) ===")
switch_page(117256)

# Set the main footer frame background to dark navy
print("Setting footer frame background to dark navy...")
r = node_set(118666, fill=NAVY)
print(f"  Footer bg: {r.get('ok')}")

# Frame 88 (top CTA area) - also dark navy (or slightly different?)
# Let's make it same navy but we need to separate it visually
# Just set fill to same navy for consistency
r = node_set(118667, fill=NAVY)
print(f"  Frame 88 (CTA section): {r.get('ok')}")

# ============================================================
# Now fix all text colors inside the footer to be white/muted
# ============================================================
print("\nFixing text colors inside footer...")

# All TEXT nodes in the footer
footer_texts = walk_find(118666, lambda n: n.get('type') == 'TEXT')
print(f"Found {len(footer_texts)} text nodes")

for t in footer_texts:
    tid = t['id']
    tname = t.get('name', '')
    chars = t.get('characters', '')[:40]
    # Copyright text: muted
    if 'copyright' in tname.lower() or '©' in chars or 'kebijakan' in chars.lower() or 'syarat' in chars.lower():
        r = node_set(tid, fill=MUTED)
        print(f"  Muted text [{tid}] '{chars[:30]}': {r.get('ok')}")
    elif 'Button' in chars:
        pass  # Will handle button separately
    else:
        # All other text: white
        r = node_set(tid, fill=WHITE)
        print(f"  White text [{tid}] '{chars[:30]}': {r.get('ok')}")

# Fix the Input (118707) placeholder color - make visible on dark bg
# Input group control text: set to dark text (input stays white bg)
input_ctrl_texts = walk_find(118707, lambda n: n.get('type') == 'TEXT' and n.get('visible', True))
for t in input_ctrl_texts:
    print(f"  Input text [{t['id']}] '{t.get('characters','')[:30]}' - keeping dark for input")

# Fix copyright bar (118727) fill
r = node_set(118727, fill=BORDER_DARK)
print(f"\nCopyright bar fill: {r.get('ok')}")

# Fix copyright texts
cp_texts = walk_find(118727, lambda n: n.get('type') == 'TEXT')
for t in cp_texts:
    r = node_set(t['id'], fill=MUTED)
    print(f"  Copyright text [{t['id']}]: {r.get('ok')}")

# ============================================================
# Step 2: Take screenshot of Design System page
# ============================================================
time.sleep(0.5)
screenshot('footer_master_fixed')

# ============================================================
# Step 3: Switch to Buyer Experience and fix P-01 footer instance
# ============================================================
print("\n=== Switching to P-01 to fix footer instance ===")
switch_page(117671)
time.sleep(0.5)

# Find the footer instance on P-01 by walking the page
# The footer instance has mainComponent = 118666
doc = figcraft_call('document.inspect')
page_data = doc.get('result', {})

def find_footer_instance(page_node_id):
    """Find instance with mainComponent=118666 on page"""
    n = node_get(page_node_id)
    matches = []
    for ch in n.get('children', []):
        if ch.get('type') == 'FRAME':
            # It's a screen frame, search inside
            frame_children = node_get(ch['id']).get('children', [])
            for fc_child in frame_children:
                if fc_child.get('type') == 'INSTANCE' and fc_child.get('mainComponent') == 118666:
                    matches.append(fc_child)
    return matches

# Actually let's just walk from P-01 frame (need to find it)
p01_children = node_get(117671).get('children', [])
print("P-01 page children:")
for ch in p01_children[:5]:
    print(f"  [{ch['id']}] {ch['name']} ({ch['type']})")

# Find P-01 Landing Page frame
p01_frame = None
for ch in p01_children:
    if 'P-01' in ch.get('name', '') or 'Landing' in ch.get('name', ''):
        p01_frame = ch
        break
    elif ch.get('type') == 'FRAME':
        p01_frame = ch  # Take first frame if no better match
        
if p01_frame:
    print(f"\nFound P-01 frame: [{p01_frame['id']}] {p01_frame['name']}")
    # Walk to find footer instance
    p01_all = node_get(p01_frame['id'])
    for ch in p01_all.get('children', []):
        if ch.get('type') == 'INSTANCE':
            mc = ch.get('mainComponent', 0)
            print(f"  Instance [{ch['id']}] mainComp={mc} name={ch.get('name')}")
            if mc == 118666:
                print(f"  >>> Found footer instance: {ch['id']} <<<")
                # Set fill on the instance too
                r = node_set(ch['id'], fill=NAVY)
                print(f"  Footer instance fill set: {r.get('ok')}")
