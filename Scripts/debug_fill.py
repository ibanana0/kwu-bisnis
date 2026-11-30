import sys, json
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get, walk_find

P02 = 119038
for n in walk_find(P02, lambda n: 'photo' in (n.get('name') or '').lower() or 'image' in (n.get('name') or '').lower()):
    f = n.get('fills')
    if f and any('image' in str(x.get('type', '')).lower() for x in f):
        print(n['id'], n.get('name'), n.get('type'))
        print(json.dumps(f, indent=1)[:1200])
        break
