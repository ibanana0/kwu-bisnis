import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

n = node_get(120568)
for ch in n.get('children', []):
    b = ch.get('absoluteBounds', {})
    nm = ch.get('name') or ''
    if 'photo' in nm.lower() or 'image' in nm.lower():
        print(f'P-06: {ch["id"]} {nm} x={b.get("x",0):.0f} y={b.get("y",0):.0f} w={b.get("width",0):.0f} h={b.get("height",0):.0f}')
    if ch.get('type') == 'RECTANGLE' and 'photo' in (nm or '').lower() and len(ch.get('fills',[]))==0:
        print(f'P-06 empty rect: {ch["id"]} x={b.get("x",0):.0f} y={b.get("y",0):.0f}')

n2 = node_get(120662)
for ch in n2.get('children', []):
    b = ch.get('absoluteBounds', {})
    nm = ch.get('name') or ''
    if 'photo' in nm.lower() or 'image' in nm.lower():
        print(f'P-07: {ch["id"]} {nm} x={b.get("x",0):.0f} y={b.get("y",0):.0f} w={b.get("width",0):.0f} h={b.get("height",0):.0f}')
    if ch.get('type') == 'RECTANGLE' and 'photo' in (nm or '').lower() and len(ch.get('fills',[]))==0:
        print(f'P-07 empty rect: {ch["id"]} x={b.get("x",0):.0f} y={b.get("y",0):.0f}')
