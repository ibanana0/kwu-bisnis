import sys
sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import node_get

def find_buttons(nid, path=''):
    n = node_get(nid)
    if not n:
        return
    cb = n.get('absoluteBounds', {})
    nm = n.get('name') or ''
    t = n.get('type')
    is_btn = (t == 'BUTTON') or ('Button' in nm) or ('button' in nm.lower())
    if is_btn:
        print(f'  {nid} | {t:10} | {nm[:42]:42} | x={cb.get("x",0):.0f} y={cb.get("y",0):.0f} w={cb.get("width",0):.0f} h={cb.get("height",0):.0f} | {path}')
    for ch in n.get('children', []):
        find_buttons(ch['id'], path + '/' + nm)

for fid, nm in [(118730,'P-01'), (119038,'P-02'), (121562,'P-09'), (121527,'A-01 Login'), (121539,'A-02 Register'), (119471,'P-03')]:
    print(f'=== {nm} ({fid}) buttons ===')
    find_buttons(fid)
    print()
