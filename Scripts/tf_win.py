"""ThriftFit FigCraft helper — Windows / port 7979.

Same surface as tf_core.py but:
  - talks to the control port that is actually running (7979)
  - tolerant response reader (big payloads)
  - no Mac-only assumptions
"""
import socket
import json
import time

HOST = '127.0.0.1'
PORT = 7979


def figcraft_call(method, params=None, timeout=45.0):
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
            chunk = s.recv(262144)
            if not chunk:
                break
            buf += chunk
            if b'\n' in buf:
                break
        except socket.timeout:
            break
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())


def exec_cmd(cmd, params=None, quiet=False):
    payload = {'command': cmd}
    if params is not None:
        payload['params'] = params
    res = figcraft_call('engine.execute', payload)
    if not res.get('ok') and not quiet:
        print(f"CMD WARN [{cmd}]: {res.get('error')}")
    return res


def node_get(nid):
    return figcraft_call('node.get', {'id': nid}).get('result', {}) or {}


def node_set(nid, **props):
    p = {'id': nid}
    p.update(props)
    return exec_cmd('node.set', p)


def select_page(pid):
    return exec_cmd('page.select', {'id': pid})


# ---- page / frame ids (verified against the live document) ----
PAGE_BUYER = 117671
PAGE_SELLER = 117672
PAGE_CURATOR = 117673
PAGE_DESIGN = 117256

F_P01 = 118730
F_P02 = 119038
F_P03 = 119471
F_P04 = 120790   # AI body profiling
F_P05 = 120796   # digital bidding
F_P06 = 120568   # checkout
F_P06B = 120802  # QRIS
F_P07 = 120662   # order tracking
F_A05 = 119766   # thrift album


def walk(nid, _cache=None):
    """Yield every descendant node dict (depth-first, including root)."""
    stack = [nid]
    while stack:
        cur = stack.pop()
        n = node_get(cur)
        if not n:
            continue
        yield n
        for ch in n.get('children', []):
            stack.append(ch['id'])


def walk_find(nid, predicate):
    return [n for n in walk(nid) if predicate(n)]
