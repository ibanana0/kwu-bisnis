"""Export frame PNG untuk verifikasi visual."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, figcraft_call  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.shots')

targets = [
    ('p03_detail', 119471, 0.55, 117671),
    ('a05_album', 119766, 0.55, 117671),
    ('sb_wishlist', 121551, 0.6, 117671),
    ('sb_search', 121562, 0.6, 117671),
]

for name, fid, scale, page in targets:
    exec_cmd('page.select', {'id': page})
    path = os.path.join(OUT, name + '.png')
    res = figcraft_call('engine.execute', {
        'command': 'file.export',
        'params': {'ids': [fid], 'format': 'png',
                   'size': {'by': 'scale', 'value': scale}, 'path': path},
    }, timeout=120)
    print(name, res.get('ok'), res.get('error') or '')
