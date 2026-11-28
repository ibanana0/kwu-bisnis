"""
Fix footer layout comprehensively:
1. Resize Frame 88 (CTA top section) to proper dimensions
2. Fix button text "Button" → "Mulai Belanja" in Frame 88 button (118673)  
3. Fix "Mulai Belanja" button icon color (should be white on dark)
4. Ensure proper visual hierarchy
5. Take screenshot to verify
"""
import sys, json, time, shutil, base64
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set, walk_find

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'
NAVY = '#0D1B2A'
WHITE = '#FFFFFF'
MUTED = '#94A3B8'

def switch_page(pid):
    exec_cmd('page.select', {'id': pid})
    time.sleep(0.4)

def save_ss(name):
    r = figcraft_call('ui.screenshot', {})
    result = r.get('result', {})
    dest = f"{SCRATCH}/{name}.png"
    if result.get('data'):
        with open(dest, 'wb') as f:
            f.write(base64.b64decode(result['data']))
        print(f"✓ {name}")
    elif result.get('path'):
        shutil.copy(result['path'], dest)
        print(f"✓ {name}")
    return dest

switch_page(117256)

# ============================================================
# Fix Frame 88: Resize to full width, proper height
# The footer is 1360×560, starts at x=80, y=1660
# CTA section should be: 1360px wide, ~128px tall
# It should span the top of the footer
# ============================================================
print("=== Fix Frame 88 (CTA section) dimensions ===")

# Frame 88 at x=80, y=1660 → resize to 1360×128
r = node_set(118667, 
    x=80, y=1660,       # same position as footer start
    width=1360, height=128  # full width, decent height
)
print(f"Frame 88 resize: {r.get('ok')}")

# The CTA content inside Frame 88:
# - Heading (118668): "Pakaian bekas layak pakai, standar UNS." → center or left-aligned
# - Button (118669): needs text fix
# 
# Current positions (absolute): heading at y=1716, button at y=1784
# But with Frame 88 at y=1660, those absolute positions become:
# heading relative y = 1716-1660 = 56 (centered in 128px height ≈ good)
# button relative y = 1784-1660 = 124 → too far, needs to move up

# Reposition heading in CTA section
# CTA heading should be at center of frame (y = 1660+40 = 1700, x centered)
# Footer is at x=80, full width 1360, so heading x = 80+348=428
print("\nRepositioning CTA heading...")
# Move heading to be in center-left of CTA bar
# heading is 664px wide, center at 80+(1360/2)=760, so x=760-332=428
r = node_set(118668, 
    x=428, y=1690,       # vertically centered in 128px: 1660+40=1700, minus half of 78px height ≈ 1690
    fontSize=22,
    fontWeight=600
)
print(f"Heading reposition: {r.get('ok')}")

# Fix button text "Button" → "Mulai Belanja" (child text node 118673)
print("\nFixing CTA button text...")
r = node_set(118673, characters='Mulai Belanja')
print(f"Button text fix: {r.get('ok')}")

# Move CTA button to be next to heading
# Button at x=632 currently, move to right of heading or below
# Let's put it to the right: heading ends at ~428+664=1092, button at ~1100
r = node_set(118669, 
    x=1120, y=1694       # right-aligned within CTA bar
)
print(f"CTA button reposition: {r.get('ok')}")

# Fix icon color in CTA button (outline/secondary variant on dark bg → need white icon)
# Button 118669 chevron-right icon 118674 → set stroke to white
chevron = node_get(118674)
for ch in chevron.get('children', []):
    r = node_set(ch['id'], stroke=WHITE)
    print(f"CTA button icon: {r.get('ok')}")

# ============================================================
# Fix social icon backgrounds (currently #FAFAFA - too light on dark bg)
# Should be subtle dark for social icon circles
# ============================================================
print("\nFixing social icon backgrounds...")
SOCIAL_DARK = '#1E3A5F'  # slightly lighter than navy
for social_id in [118681, 118684, 118687]:
    r = node_set(social_id, fill=SOCIAL_DARK)
    print(f"  Social [{social_id}]: {r.get('ok')}")

# Fix icon colors inside social frames to be white
for icon_id, vec_id in [(118682, 118683), (118685, 118686), (118688, 118689)]:
    r = node_set(vec_id, fill=WHITE, stroke=WHITE)
    print(f"  Social icon vec [{vec_id}]: {r.get('ok')}")

# ============================================================
# Take screenshot of Design System page to see footer master
# ============================================================
time.sleep(0.5)
exec_cmd('select.set', {'ids': [118666]})
time.sleep(0.3)
save_ss('footer_master_v2')

# ============================================================
# Now also verify/fix the footer instance text on P-01
# ============================================================
print("\n=== Switching to P-01 to verify footer instance ===")
switch_page(117671)
time.sleep(0.3)

# The footer instance (118974) on P-01 inherits from master
# but instance children may still have old text
# Check the button text in instance
inst = node_get(118974)
print(f"Footer instance: {len(inst.get('children', []))} children")

# Walk instance for any text that says "Button" (shadcn default)
bad_texts = walk_find(118974, lambda n: n.get('type') == 'TEXT' and n.get('characters', '') == 'Button')
print(f"Found {len(bad_texts)} 'Button' texts in footer instance")
for t in bad_texts:
    print(f"  [{t['id']}] '{t.get('characters', '')}'")
    r = node_set(t['id'], characters='Mulai Belanja')
    print(f"  Fixed: {r.get('ok')}")

# Screenshot P-01 footer area
save_ss('p01_with_navy_footer_v2')

print("\nDone!")
