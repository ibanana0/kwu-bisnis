import json, base64, os, time
from tf_core import *

SCRATCH = "/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch"
with open("tf_registry.json") as f:
    reg = json.load(f)
COMPS = reg["components"]

# Inspect Footer CTA Banner on master component 118666
exec_cmd('page.select', {'id': 117256})
ft_master = node_get(COMPS['TF/FooterApple'])
for ch in ft_master.get('children', []):
    if ch.get('name') == 'Footer CTA Banner':
        b = node_get(ch['id'])
        print("Master Footer CTA Banner fills BEFORE:", b.get('fills'))
        node_set(ch['id'], fills=[{'type': 'solid', 'color': '#0D1B2A'}])
        b2 = node_get(ch['id'])
        print("Master Footer CTA Banner fills AFTER:", b2.get('fills'))
        for sub in b2.get('children', []):
            s = node_get(sub['id'])
            print("  sub:", s.get('name'), s.get('type'), 'x/y:', s.get('x'), s.get('y'), 'fills:', s.get('fills'))

# Also explicitly set fills on Footer CTA Banner inside P-01's instance (in case instance overrode fills)
exec_cmd('page.select', {'id': 117671})
doc = figcraft_call('document.inspect')['result']
curr = next(p for p in doc['pages'] if p['id'] == 117671)
p01 = next(ch for ch in curr['children'] if ch['name'] == 'P-01: Landing Page')
ft_inst = next(c for c in node_get(p01['id']).get('children', []) if c.get('mainComponent') == COMPS['TF/FooterApple'] or c.get('name') == 'TF/FooterApple')
for sub in node_get(ft_inst['id']).get('children', []):
    if sub.get('name') == 'Footer CTA Banner':
        print("Instance Banner fills BEFORE:", node_get(sub['id']).get('fills'))
        node_set(sub['id'], fills=[{'type': 'solid', 'color': '#0D1B2A'}])
        print("Instance Banner fills AFTER:", node_get(sub['id']).get('fills'))
        for ssub in node_get(sub['id']).get('children', []):
            if ssub.get('type') == 'TEXT':
                node_set(ssub['id'], fill="#FFFFFF")
            elif ssub.get('type') == 'INSTANCE':
                node_set(ssub['id'], fill="#FFFFFF", stroke="#FFFFFF")
                for tn in walk_find(ssub['id'], lambda t: t.get('type') == 'TEXT'):
                    node_set(tn['id'], fill="#0A0A0A")
                for v in walk_find(ssub['id'], lambda v: v.get('type') == 'VECTOR'):
                    node_set(v['id'], stroke="#0A0A0A")

# Screenshot Footer and Section 2 of P-01
exec_cmd('select.set', {'ids': [ft_inst['id']]})
exec_cmd('view.zoomSelection')
time.sleep(0.3)
s1 = figcraft_call('ui.screenshot')
if s1.get('ok'):
    with open(os.path.join(SCRATCH, "fixed_p01_footer2.png"), 'wb') as f:
        f.write(base64.b64decode(s1['result']['data']))

sec2 = next(c for c in node_get(p01['id']).get('children', []) if c.get('name') == 'Baru Dikurasi Minggu Ini')
exec_cmd('select.set', {'ids': [sec2['id']]})
exec_cmd('view.zoomSelection')
time.sleep(0.3)
s2 = figcraft_call('ui.screenshot')
if s2.get('ok'):
    with open(os.path.join(SCRATCH, "fixed_p01_sec2.png"), 'wb') as f:
        f.write(base64.b64decode(s2['result']['data']))

print("Done!")
