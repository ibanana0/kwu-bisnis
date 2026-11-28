import socket
import json
import time

def figcraft_call(method, params=None, host='127.0.0.1', port=8765, timeout=20.0):
    s = socket.socket()
    s.connect((host, port))
    s.settimeout(timeout)
    body = {'method': method}
    if params: body['params'] = params
    s.sendall((json.dumps(body) + '\n').encode('utf-8'))
    buf = b''
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk: break
            buf += chunk
            if b'\n' in buf: break
        except socket.timeout:
            break
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())

def exec_cmd(cmd, params=None):
    payload = {'command': cmd}
    if params: payload['params'] = params
    res = figcraft_call('engine.execute', payload)
    return res

def create_node(node_type, parent=None, **props):
    p = {'type': node_type}
    if parent: p['parent'] = parent
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        raise Exception(f"Failed to create {node_type}: {res}")
    nid = res['result']['id']
    if props:
        set_props = {'id': nid}
        set_props.update(props)
        sres = exec_cmd('node.set', set_props)
        if not sres.get('ok'):
            print(f"Warning: node.set failed on {nid} ({node_type}) with props {props}: {sres}")
    return nid

def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)

def create_text(characters, parent=None, **props):
    return create_node('TEXT', parent=parent, characters=characters, **props)

def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)

# Design System Palette Constants (No violet, editorial minimalist, Apple-like precision)
BG_PAGE = "#FAFAFA"
SURFACE_WHITE = "#FFFFFF"
SURFACE_CARD = "#F3F4F6"
SURFACE_MUTED = "#F8FAFC"
INK_PRIMARY = "#0A0A0A"
INK_SECONDARY = "#4B5563"
INK_MUTED = "#9CA3AF"
BORDER_LIGHT = "#E5E7EB"
BORDER_SUBTLE = "#F1F5F9"
ACCENT_BLUE = "#006AFF"
SEMANTIC_EMERALD = "#10B981"
SEMANTIC_EMERALD_BG = "#ECFDF5"
SEMANTIC_AMBER = "#F59E0B"
SEMANTIC_AMBER_BG = "#FFFBEB"
SEMANTIC_ROSE = "#E03E2D"
SEMANTIC_ROSE_BG = "#FEF2F2"

print("1. Managing FigCraft Pages...")
doc = figcraft_call('document.inspect')
existing_pages = {p['name']: p['id'] for p in doc['result']['pages']}

# Rename page 117256 ('hello') to 'ThriftFit — Design System & Components'
if 'hello' in existing_pages:
    exec_cmd('page.rename', {'id': existing_pages['hello'], 'name': 'ThriftFit — Design System & Components'})
    comp_page_id = existing_pages['hello']
elif 'ThriftFit — Design System & Components' in existing_pages:
    comp_page_id = existing_pages['ThriftFit — Design System & Components']
else:
    r = exec_cmd('page.add')
    comp_page_id = r['result']['id']
    exec_cmd('page.rename', {'id': comp_page_id, 'name': 'ThriftFit — Design System & Components'})

# Create or select Prototype Pages
pages_to_ensure = [
    'ThriftFit — Buyer Experience (P-01, P-02, P-03)',
    'ThriftFit — AI Body & Bidding (P-04, P-05, P-06)',
    'ThriftFit — Seller & Hub Ops (S-01, S-02, ADM-01)'
]

target_page_ids = {'Components': comp_page_id}
for pname in pages_to_ensure:
    if pname in existing_pages:
        target_page_ids[pname] = existing_pages[pname]
    else:
        r = exec_cmd('page.add')
        pid = r['result']['id']
        exec_cmd('page.rename', {'id': pid, 'name': pname})
        target_page_ids[pname] = pid

print("Target Pages Ready:", target_page_ids)
