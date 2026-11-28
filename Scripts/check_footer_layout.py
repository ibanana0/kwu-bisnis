"""
Frame 88 (118667) is only 100x100px - too small to be the CTA section.
Let's understand the full footer layout and fix it:
1. See what Frame 88 contains and what's around it
2. The footer master (118666) needs proper layout with:
   - A top CTA strip: "Pakaian bekas layak pakai..." heading + "Mulai Belanja" button
   - Main link columns
   - Email newsletter input + Daftar button
   - Copyright bar
"""
import sys, json, time
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set

def switch_page(pid):
    exec_cmd('page.select', {'id': pid})
    time.sleep(0.4)

switch_page(117256)

# Get full footer structure with positions
def print_node(nid, depth=0):
    n = node_get(nid)
    prefix = '  ' * depth
    bounds = n.get('absoluteBounds', {})
    fills = n.get('fills', [])
    fill_str = ''
    if fills:
        c = fills[0].get('color', '')
        fill_str = f" fill={c}"
    vis = '' if n.get('visible', True) else ' [HIDDEN]'
    chars = ''
    if n.get('type') == 'TEXT':
        chars = f" '{n.get('characters', '')[:25]}'"
    print(f"{prefix}[{nid}] {n.get('name','?')} ({n.get('type','?')}) x={bounds.get('x',0):.0f} y={bounds.get('y',0):.0f} w={bounds.get('width',0):.0f} h={bounds.get('height',0):.0f}{fill_str}{vis}{chars}")
    if depth < 3:
        for ch in n.get('children', []):
            print_node(ch['id'], depth+1)

print("=== Footer master layout ===")
print_node(118666)

print("\n=== Checking footer component bounds ===")
master = node_get(118666)
bounds = master.get('absoluteBounds', {})
print(f"Footer overall: w={bounds.get('width',0):.0f} h={bounds.get('height',0):.0f}")

# Check if the footer needs layout mode
print(f"Layout mode: {master.get('layoutMode', 'NONE')}")
print(f"itemSpacing: {master.get('itemSpacing', 0)}")
print(f"paddingTop: {master.get('paddingTop', 0)}")
