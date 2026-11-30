"""Export frame PNG untuk verifikasi visual."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd, figcraft_call  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.shots')

targets = {
    'sb_wishlist': 121551,
    'sb_search': 121562,
    'sb_login': 121527,
    'sb_register': 121539,
}

exec_cmd('page.select', {'id': 117671})
for name, fid in targets.items():
    path = os.path.join(OUT, name + '.png')
    res = figcraft_call('engine.execute', {
        'command': 'file.export',
        'params': {'ids': [fid], 'format': 'png',
                   'size': {'by': 'scale', 'value': 0.6}, 'path': path},
    }, timeout=90)
    print(name, res.get('ok'), res.get('error') or '')
