import socket
import json

HOST = '127.0.0.1'
PORT = 8765

def figcraft_call(method, params=None, timeout=20.0):
    s = socket.socket()
    s.connect((HOST, PORT))
    s.settimeout(timeout)
    body = {'method': method}
    if params is not None:
        body['params'] = params
    s.sendall((json.dumps(body) + '\n').encode('utf-8'))
    buf = b''
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
            if b'\n' in buf:
                break
        except socket.timeout:
            break
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())

def exec_cmd(cmd, params=None):
    payload = {'command': cmd}
    if params is not None:
        payload['params'] = params
    res = figcraft_call('engine.execute', payload)
    if not res.get('ok'):
        print(f"CMD WARN [{cmd}]: {res.get('error')}")
    return res

def node_get(nid):
    return figcraft_call('node.get', {'id': nid}).get('result', {})

def node_set(nid, **props):
    p = {'id': nid}
    p.update(props)
    return exec_cmd('node.set', p)

def create_node(ntype, parent=None, **props):
    p = {'type': ntype}
    if parent is not None:
        p['parent'] = parent
    res = exec_cmd('node.create', p)
    nid = res['result']['id']
    if props:
        node_set(nid, **props)
    return nid

def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)

def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)

def create_ellipse(name, parent=None, **props):
    return create_node('ELLIPSE', parent=parent, name=name, **props)

def create_text(characters, parent=None, **props):
    if 'fontFamily' not in props:
        props['fontFamily'] = 'Inter'
    return create_node('TEXT', parent=parent, characters=characters, **props)

def place_image(target_id, image_path):
    return exec_cmd('image.place', {'target': target_id, 'path': image_path})

def create_instance(component_id, x=0, y=0, parent=None, props=None):
    p = {'component': component_id, 'x': x, 'y': y}
    if parent is not None:
        p['parent'] = parent
    res = exec_cmd('instance.create', p)
    if not res.get('ok'):
        return None
    iid = res['result']['id']
    if props:
        exec_cmd('instance.setProperties', {'id': iid, 'properties': props})
    return iid

def walk_find(nid, predicate):
    n = node_get(nid)
    results = []
    if predicate(n):
        results.append(n)
    for ch in n.get('children', []):
        results.extend(walk_find(ch['id'], predicate))
    return results

def find_first_text(nid):
    matches = walk_find(nid, lambda n: n.get('type') == 'TEXT' and n.get('visible', True) is not False)
    return matches[0] if matches else None

# High-level Shadcn Component Helpers (ALWAYS override default placeholder text & props!)
COMP_BUTTON = 4207
COMP_BADGE = 2702
COMP_INPUT = 24568
COMP_SWITCH = 40213
COMP_SWITCH_OFF = 40201
COMP_CHECKBOX = 11826
COMP_AVATAR = 2272
COMP_TAB_PILL_ON = 42150
COMP_TAB_PILL_OFF = 42054
COMP_TAB_LINE_ON = 42191
COMP_TAB_LINE_OFF = 42102
COMP_ALERT = 970

ICONS = {
    'search': 61327,
    'shopping-bag': 61391,
    'heart': 60479,
    'bell': 59379,
    'shield-check': 61367,
    'sparkles': 61465,
    'arrow-right': 59225,
    'arrow-up-right': 59243,
    'clock': 59797,
    'sliders-horizontal': 61437,
    'check': 59621,
    'x': 61979,
    'upload': 61851,
    'wallet': 61929,
    'chevron-down': 59627,
    'chevron-right': 59635,
    'mail': 60713,
    'scan-barcode': 61289,
    'camera': 59577,
    'ruler': 61265,
    'user': 61881,
}

def make_button(label, x=0, y=0, parent=None, variant='Default', size='lg', rounded='Rounded', left_icon=None, right_icon=None, width=None):
    props = {'Variant': variant, 'Size': size, 'Roudness': rounded}
    if left_icon:
        props['Left icon#2106:0'] = True
    if right_icon:
        props['Right icon#2106:385'] = True
    iid = create_instance(COMP_BUTTON, x=x, y=y, parent=parent, props=props)
    n = node_get(iid)
    children = n.get('children', [])
    # Child 0: left icon, Child 1: Text frame, Child 2: right icon
    for ch in children:
        if ch.get('name') == 'Text':
            txt_nodes = walk_find(ch['id'], lambda t: t.get('type') == 'TEXT')
            if txt_nodes:
                node_set(txt_nodes[0]['id'], characters=label)
    icon_color = '#FFFFFF' if variant == 'Default' else '#0A0A0A'
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
        for v in walk_find(children[0]['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke=icon_color)
    if right_icon and len(children) >= 3 and right_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[2]['id'], 'component': ICONS[right_icon]})
        for v in walk_find(children[2]['id'], lambda v: v.get('type') == 'VECTOR'):
            node_set(v['id'], stroke=icon_color)
    if width is not None:
        node_set(iid, width=width)
    return iid

def make_badge(label, x=0, y=0, parent=None, state='Secondary', left_icon=None, fill=None, text_color=None, stroke=None):
    props = {'State': state}
    if left_icon:
        props['Left icon#2122:0'] = True
    iid = create_instance(COMP_BADGE, x=x, y=y, parent=parent, props=props)
    n = node_get(iid)
    children = n.get('children', [])
    for ch in children:
        if ch.get('name') == 'Text':
            txt_nodes = walk_find(ch['id'], lambda t: t.get('type') == 'TEXT')
            if txt_nodes:
                tp = {'characters': label}
                if text_color:
                    tp['fill'] = text_color
                node_set(txt_nodes[0]['id'], **tp)
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
        if text_color:
            # tint icon stroke if vector child exists
            vecs = walk_find(children[0]['id'], lambda v: v.get('type') == 'VECTOR')
            for v in vecs:
                node_set(v['id'], stroke=text_color)
    overrides = {}
    if fill:
        overrides['fill'] = fill
    if stroke:
        overrides['stroke'] = stroke
        overrides['strokeWeight'] = 1
    if overrides:
        node_set(iid, **overrides)
    return iid

def make_input(placeholder, x=0, y=0, parent=None, width=280, rounded='Default', left_icon=None, value_text=None, height=40):
    props = {
        'Input group addon': False,
        'Input group control': True,
        'Roudness': rounded,
        'Text': 'Active' if value_text else 'Placeholder',
        'Left icon#1937:0': bool(left_icon),
        'Right icon#1928:10': False,
    }
    iid = create_instance(COMP_INPUT, x=x, y=y, parent=parent, props=props)
    n = node_get(iid)
    children = n.get('children', [])
    if left_icon and len(children) >= 1 and left_icon in ICONS:
        exec_cmd('instance.swap', {'id': children[0]['id'], 'component': ICONS[left_icon]})
        vecs = walk_find(children[0]['id'], lambda v: v.get('type') == 'VECTOR')
        for v in vecs:
            node_set(v['id'], stroke='#71717A')
    # Explicitly hide Input group addon frame so it NEVER shows
    addons = walk_find(iid, lambda f: 'addon' in (f.get('name') or '').lower())
    for a in addons:
        node_set(a['id'], visible=False)
    # Find control text node and set cleanly
    txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'control' in (t.get('name') or '').lower())
    if not txt_nodes:
        txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'addon' not in (t.get('characters') or '').lower())
    for tn in txt_nodes:
        node_set(tn['id'], characters=value_text or placeholder, fill='#0A0A0A' if value_text else '#71717A')
    node_set(iid, width=width, height=height)
    return iid

def make_checkbox(label, description='', x=0, y=0, parent=None, width=230):
    iid = create_instance(COMP_CHECKBOX, x=x, y=y, parent=parent)
    n = node_get(iid)
    # Find FieldLabel and FieldDescription
    lbls = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'label' in (t.get('characters') or '').lower())
    for l in lbls:
        node_set(l['id'], characters=label)
    descs = walk_find(iid, lambda t: t.get('type') == 'TEXT' and 'description' in (t.get('characters') or '').lower())
    for d in descs:
        if description:
            node_set(d['id'], characters=description)
        else:
            node_set(d['id'], visible=False)
    # Also hide empty desc row if no description
    if not description:
        f31 = walk_find(iid, lambda f: f.get('name') == 'Frame 31')
        for f in f31:
            node_set(f['id'], visible=False)
    node_set(iid, width=width)
    return iid

def make_tab(label, x=0, y=0, parent=None, selected=False, variant='Default', icon=None):
    comp = (COMP_TAB_PILL_ON if selected else COMP_TAB_PILL_OFF) if variant == 'Default' else (COMP_TAB_LINE_ON if selected else COMP_TAB_LINE_OFF)
    iid = create_instance(comp, x=x, y=y, parent=parent)
    n = node_get(iid)
    txt_nodes = walk_find(iid, lambda t: t.get('type') == 'TEXT' and (t.get('characters') or '') == 'Tab')
    for tn in txt_nodes:
        node_set(tn['id'], characters=label)
    # Hide or swap leading icon
    icon_nodes = walk_find(iid, lambda c: c.get('type') == 'INSTANCE' and 'lucide/' in (c.get('name') or ''))
    if icon_nodes:
        if icon and icon in ICONS:
            exec_cmd('instance.swap', {'id': icon_nodes[0]['id'], 'component': ICONS[icon]})
        else:
            node_set(icon_nodes[0]['id'], visible=False)
    return iid

def make_icon(icon_name, x=0, y=0, parent=None, size=18, stroke=None):
    iid = create_instance(ICONS[icon_name], x=x, y=y, parent=parent)
    node_set(iid, width=size, height=size)
    if stroke:
        vecs = walk_find(iid, lambda v: v.get('type') == 'VECTOR')
        for v in vecs:
            node_set(v['id'], stroke=stroke)
    return iid

print("tf_core.py ready.")
