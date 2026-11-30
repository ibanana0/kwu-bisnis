"""Ganti avatar ilustrasi ungu di kartu OOTD (A-05) dengan monogram netral."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, node_get  # noqa: E402

PAGE = 117671
A05 = 119766

CARD_PHOTO = 119815  # penanda kartu OOTD pertama


def create(node_type, parent, **props):
    res = exec_cmd('node.create', {'type': node_type, 'parent': parent})
    if not res.get('ok'):
        print('! create gagal:', res.get('error'))
        return None
    nid = res['result']['id']
    sp = {'id': nid}
    sp.update(props)
    exec_cmd('node.set', sp, quiet=True)
    return nid


def initials(name):
    words = [w for w in name.split() if w]
    if not words:
        return '?'
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[1][0]).upper()


def walk(node_id):
    n = node_get(node_id)
    if not n:
        return
    yield n
    for ch in n.get('children', []):
        yield from walk(ch['id'])


# kartu OOTD: frame bernama 'TF/OOTDPostCard' yang berisi instance 'Avatar'
cards = [n for n in walk(A05) if n.get('name') == 'TF/OOTDPostCard']
print('kartu OOTD:', len(cards))

for card in cards:
    cb = card.get('absoluteBounds', {})
    kids = card.get('children', [])
    avatar = next((k for k in kids if k.get('name') == 'Avatar'), None)
    if not avatar:
        continue
    ab = avatar.get('absoluteBounds', {})
    rel_x = ab['x'] - cb['x']
    rel_y = ab['y'] - cb['y']
    size = ab.get('width', 32)

    name = ''
    for k in kids:
        if k.get('type') == 'TEXT':
            b = k.get('absoluteBounds', {})
            if abs((b.get('y', 0) - cb['y']) - rel_y) < 12 and b.get('x', 0) > ab['x']:
                name = k.get('characters') or ''
                break

    circle = create('ELLIPSE', card['id'], name='Avatar Monogram', x=rel_x,
                    y=rel_y, width=size, height=size, fill='#EFEDE8')
    if circle:
        create('TEXT', card['id'], characters=initials(name), x=rel_x, y=rel_y,
               width=size, height=size, fontSize=11, fontStyle='Medium',
               textAlign='center', textAlignVertical='middle',
               fill='#0A0A0A')
        exec_cmd('edit.delete', {'ids': [avatar['id']]})
        print(f'  {initials(name)} ← {name!r}')
