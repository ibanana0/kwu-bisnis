"""Ganti avatar ilustrasi ungu di P-03 dengan monogram netral.

Batasan brief: tidak ada ungu/lavender dan tidak ada ilustrasi dekoratif.
Avatar lama adalah instance bergambar emoji. Diganti monogram "BW" di atas
lingkaran netral - terbaca jelas, tanpa warna terlarang.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get  # noqa: E402

PARENT = 119529  # Seller Info
OLD_AVATAR = 119530
MONO_NAME = 'Avatar Monogram'

parent = node_get(PARENT)
pb = parent.get('absoluteBounds', {})
old = node_get(OLD_AVATAR)
ob = old.get('absoluteBounds', {})
if not old:
    print('avatar lama tidak ada - dilewati')
    sys.exit(0)

rel_x = ob['x'] - pb['x']
rel_y = ob['y'] - pb['y']
size = ob.get('width', 32)


def create(node_type, **props):
    res = exec_cmd('node.create', {'type': node_type, 'parent': PARENT})
    if not res.get('ok'):
        print('! create gagal:', res.get('error'))
        return None
    nid = res['result']['id']
    sp = {'id': nid}
    sp.update(props)
    exec_cmd('node.set', sp, quiet=True)
    return nid


circle = create('ELLIPSE', name=MONO_NAME, x=rel_x, y=rel_y,
                width=size, height=size, fill='#EFEDE8')
if circle:
    create('TEXT', characters='BW', x=rel_x, y=rel_y, width=size,
           height=size, fontSize=11, fontStyle='Medium', textAlign='center',
           textAlignVertical='middle', fill='#0A0A0A')
    exec_cmd('edit.delete', {'ids': [OLD_AVATAR]})
    print(f'Avatar diganti monogram di ({rel_x:.0f},{rel_y:.0f}) size {size:.0f}')
