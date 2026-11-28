import socket
import json
import time

def figcraft_call(method, params=None, host='127.0.0.1', port=8765, timeout=15.0):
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
    return figcraft_call('engine.execute', payload)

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
            print(f"Warning: node.set failed on {nid} with props {props}: {sres}")
    return nid

def create_frame(name, parent=None, **props):
    return create_node('FRAME', parent=parent, name=name, **props)

def create_text(characters, parent=None, **props):
    p = {'characters': characters}
    if parent: p['parent'] = parent
    p.update(props)
    res = exec_cmd('text.create', p)
    if not res.get('ok'):
        # Fallback to node.create('TEXT')
        return create_node('TEXT', parent=parent, characters=characters, **props)
    tid = res['result']['id']
    if props:
        set_props = {'id': tid}
        set_props.update(props)
        exec_cmd('node.set', set_props)
    return tid

def create_rect(name, parent=None, **props):
    return create_node('RECTANGLE', parent=parent, name=name, **props)

print("Helper defined. Testing...")
# Test creating a test text
tid = create_text("ThriftFit Test", 117648, fontSize=24, fill="#0A0A0A")
print("Created text ID:", tid)
