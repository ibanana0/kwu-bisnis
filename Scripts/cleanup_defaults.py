"""Bersihkan sisa teks default komponen shadcn ("Input group addon").

Node-node ini tidak terlihat (visible=false) tetapi masih ada di dokumen dan
muncul di audit. Dihapus supaya dokumen bersih.
"""
import sys

sys.path.insert(0, r'C:\Users\bagas\Downloads\kwu-bisnis\Scripts')
from tf_win import exec_cmd, walk_find  # noqa: E402

PAGES = {117671: 'Buyer', 117672: 'Seller', 117673: 'Curator'}
total = 0
for pid, pname in PAGES.items():
    found = walk_find(pid, lambda n: (n.get('name') or '') == 'Input group addon')
    if found:
        exec_cmd('edit.delete', {'ids': [n['id'] for n in found]})
        print(f'{pname}: hapus {len(found)} node -> {[n["id"] for n in found]}')
        total += len(found)
print('total dihapus:', total)
