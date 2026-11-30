"""Sprint C (lanjutan): flow starting points untuk prototype.

Tiga alur utama yang diminta brief:
  1. Belanja  : Landing → Katalog → Detail → Lelang/Bidding
  2. Masuk    : Login → Register → AI Body Profiling (onboarding)
  3. Jual     : Seller Dashboard → Form Konsinyasi
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import exec_cmd  # noqa: E402

FLOWS = [
    (118730, '01 · Belanja: Landing → Katalog → Detail → Lelang'),
    (121527, '02 · Masuk & Onboarding'),
    (119864, '03 · Jual: Konsinyasi'),
]

for fid, name in FLOWS:
    res = exec_cmd('proto.flow.add', {'start': fid, 'name': name}, quiet=True)
    print(('+ ' if res.get('ok') else '! ') + name, '' if res.get('ok') else res.get('error'))
