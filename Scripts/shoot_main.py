"""Export frame PNG untuk verifikasi visual."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, figcraft_call  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.shots')

targets = [
    ('p01_landing', 118730, 0.34, 117671),
    ('p02_catalogue', 119038, 0.55, 117671),
    ('p03_detail', 119471, 0.55, 117671),
    ('s01_seller', 119866, 0.55, 117672),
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
