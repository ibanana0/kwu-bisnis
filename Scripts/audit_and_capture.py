import base64, os, time
from tf_core import *

SCRATCH = "/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch"
os.makedirs(SCRATCH, exist_ok=True)

BAD_STRINGS = {"Button", "Secondary", "Enable", "Input group addon", "Input group control", "Field label", "Field description", "Tab"}

def capture(page_id, frame_name, out_name):
    exec_cmd('page.select', {'id': page_id})
    doc = figcraft_call('document.inspect')['result']
    curr = next(p for p in doc['pages'] if p['id'] == page_id)
    target = next((ch for ch in curr.get('children', []) if ch.get('name') == frame_name), None)
    if not target:
        print(f"Frame not found: {frame_name} on {page_id}")
        return
    exec_cmd('select.set', {'ids': [target['id']]})
    exec_cmd('view.zoomSelection')
    time.sleep(0.3)
    shot = figcraft_call('ui.screenshot')
    if shot.get('ok'):
        p = os.path.join(SCRATCH, out_name)
        with open(p, 'wb') as f:
            f.write(base64.b64decode(shot['result']['data']))
        print(f"Captured {out_name}")

    # Audit visible texts inside this frame
    bad_hits = []
    def walk_check(nid, vis=True):
        n = node_get(nid)
        if n.get('visible') is False:
            return
        if n.get('type') == 'TEXT':
            ch = (n.get('characters') or '').strip()
            if ch in BAD_STRINGS:
                bad_hits.append((nid, ch, n.get('name')))
        for c in n.get('children', []):
            walk_check(c['id'])
    walk_check(target['id'])
    if bad_hits:
        print(f"  WARN unedited texts in {frame_name}: {bad_hits}")
    else:
        print(f"  CLEAN: 0 unedited placeholder strings in {frame_name}")

capture(117671, "P-01: Landing Page", "after_p01.png")
capture(117671, "P-02: Catalogue Page (Shopnetic Layout)", "after_p02.png")
capture(117671, "P-03: Product Detail Page", "after_p03.png")
capture(117672, "P-04, P-05, P-06: AI Body Profiling, Bid Sheet & QRIS", "after_p04_05_06.png")
capture(117672, "A-05: ThriftAlbum Community", "after_a05.png")
capture(117673, "S-01: Seller Dashboard", "after_s01.png")
capture(117673, "ADM-01: Curator Hub Workbench", "after_adm01.png")
