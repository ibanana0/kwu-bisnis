"""Sprint 1a - P-01 structural fixes.

Fixes against the live document on port 7979:
  1. "Hub Kurasi & Jaminan" (118951): 240px strip -> 380px trust section
     (eyebrow + H2 + body + CTA on the left, 3 real numbers on the right,
     guarantee strip along the bottom).
  2. Orphan CTA banner "Frame 88" (118975) living at y=4810 inside the footer
     instance: reparent to the page, restyle as the spec's item 8 banner
     ("Pakaian lama, hidup baru.") between the hub and the footer.
  3. Move the footer down, grow the landing frame to match.

Everything is idempotent-ish: it sets absolute values, so re-running is safe.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tf_win import node_set, exec_cmd, node_get, F_P01  # noqa: E402

HUB = 118951
FOOTER = 118974
BANNER = 118667  # master inside TF/FooterApple

INK = "#0A0A0A"
MUTED = "#71717A"
NAVY = "#0D1B2A"
HAIR = "#E4E4E7"

HUB_Y = 2910
HUB_H = 380

BANNER_Y = HUB_Y + HUB_H          # 3290
BANNER_H = 340
FOOTER_Y = BANNER_Y + BANNER_H + 40   # 3670
FOOTER_H = 560
PAGE_H = FOOTER_Y + FOOTER_H      # 4230


def set_(nid, **kw):
    r = node_set(nid, **kw)
    if not r.get('ok'):
        print('  ! set failed', nid, r.get('error'))
    return r


def text(parent, name, characters, x, y, width, props=None, height=None):
    p = {'type': 'text', 'parent': parent, 'x': x, 'y': y,
         'characters': characters, 'name': name}
    if width is not None:
        p['width'] = width
    if height is not None:
        p['height'] = height
    base = {'fontFamily': 'Inter', 'textAutoResize': 'height'}
    if props:
        base.update(props)
    p['props'] = base
    res = exec_cmd('node.create', p)
    if not res.get('ok'):
        print('  ! create failed', name, res.get('error'))
        return None
    return res['result']['id']


def main():
    print('== 0. purge helper nodes from an earlier run')
    for parent, pred in (
        (HUB, lambda c: c.get('name') == 'Eyebrow'
         or (c.get('name') or '').startswith('Stat')),
        (BANNER, lambda c: c.get('name') == 'CTA sub'),
    ):
        for c in node_get(parent).get('children', []):
            if pred(c):
                exec_cmd('select.remove', {'ids': [c['id']]})

    print('== 1. hub section -> trust section')
    set_(HUB, height=HUB_H, name='Hub Kurasi & Jaminan (Trust)')

    # --- left column
    eyebrow = text(HUB, 'Eyebrow', 'THRIFTFIT HUB  ·  KENTINGAN, SURAKARTA',
                   80, 64, 460,
                   {'fontSize': 12, 'fontStyle': 'Semi Bold',
                    'letterSpacing': '10%', 'lineHeight': '16',
                    'fills': [{'type': 'solid', 'color': MUTED}]})

    set_(118962, x=80, y=88, width=520, height=46,
         characters='Hub Kurasi & Jaminan',
         fontSize=40, fontStyle='Regular', lineHeight='46', letterSpacing='-2%')
    set_(118963, x=80, y=148, width=470, height=44,
         characters='Titip jual pakaian layak pakaimu tanpa repot memotret, '
                    'menawar, atau mengirim paket.')
    set_(118964, x=80, y=216, width=210, height=40,
         name='Button / Pelajari Konsinyasi')

    # --- right column: three real numbers
    stats = [
        ('1.248', 'item tersedia hari ini'),
        ('176', 'seller aktif di Solo Raya'),
        ('3.900', 'transaksi selesai tanpa sengketa'),
    ]
    for i, (num, label) in enumerate(stats):
        x = 700 + i * 230
        text(HUB, f'Stat {num}', num, x, 96, 210,
             {'fontSize': 44, 'fontStyle': 'Regular', 'lineHeight': '48',
              'letterSpacing': '-3%', 'fills': [{'type': 'solid', 'color': INK}]})
        text(HUB, f'Stat label {i + 1}', label, x, 148, 200,
             {'fontSize': 14, 'lineHeight': '20',
              'fills': [{'type': 'solid', 'color': MUTED}]})

    # --- guarantee strip along the bottom
    set_(118961, x=80, y=284, width=1280, height=1)
    strip_y = 308
    for icon, label in ((118952, 118954), (118955, 118957), (118958, 118960)):
        set_(icon, y=strip_y)
    set_(118952, x=80)
    set_(118954, x=112, y=strip_y, width=220)
    set_(118957, x=592, y=strip_y, width=240)
    set_(118960, x=1012, y=strip_y, width=240)

    print('== 2. CTA banner out of the footer, into the page')
    # The banner lives in the FOOTER COMPONENT (TF/FooterApple), which is why
    # every footer instance also carried a stray banner far below itself.
    # Pull the master out of the component and turn it into a real section.
    set_(BANNER, name='CTA Banner / Pakaian Lama', x=40, y=BANNER_Y,
         width=1360, height=BANNER_H, cornerRadius=32, fill=NAVY)

    # headline + subline + centred button (relative to the banner)
    set_(118668, x=0, y=104, width=1360, height=56,
         characters='Pakaian lama, hidup baru.',
         fontSize=46, fontStyle='Regular', lineHeight='52',
         letterSpacing='-2%', textAlign='center',
         fills=[{'type': 'solid', 'color': '#FFFFFF'}])
    set_(118669, x=590, y=238, width=180, height=44,
         name='Button / Mulai Belanja',
         fills=[{'type': 'solid', 'color': '#FFFFFF'}])
    set_(118673, fills=[{'type': 'solid', 'color': INK}])

    sub = text(BANNER, 'CTA sub',
               'Setiap potong yang masuk hub kami dicuci uap, diukur, dan '
               'difoto ulang — siap kamu pakai tanpa drama.',
               0, 176, 1360,
               {'fontSize': 16, 'lineHeight': '24', 'textAlign': 'center',
                'fills': [{'type': 'solid', 'color': '#94A3B8'}]})

    r = exec_cmd('node.reparent', {'ids': [BANNER], 'parent': F_P01,
                                   'index': 0})  # bottom of the page stack
    if not r.get('ok'):
        print('  ! reparent failed:', r.get('error'))
    # reparenting keeps the old offset, so set the position again
    set_(BANNER, x=40, y=BANNER_Y, width=1360, height=BANNER_H)

    print('== 3. footer down, page taller')
    set_(FOOTER, y=FOOTER_Y)
    set_(F_P01, height=PAGE_H)

    print('== 4. auction spotlight: contrast + lot captions')
    # dark pill on a dark leather photo -> white pill, dark label
    set_(118925, fills=[{'type': 'solid', 'color': '#FFFFFF'}])
    set_(118929, fills=[{'type': 'solid', 'color': INK}])
    for parent in (118923,):
        for c in node_get(parent).get('children', []):
            if (c.get('name') or '').startswith('Lot caption'):
                exec_cmd('select.remove', {'ids': [c['id']]})
    text(118923, 'Lot caption 2', 'Lot 2  ·  Navy Wool Blazer',
         740, 568, 290,
         {'fontSize': 14, 'lineHeight': '20', 'fills': [{'type': 'solid', 'color': MUTED}]})
    text(118923, 'Lot caption 3', 'Lot 3  ·  Trench Coat  ·  3 jam lagi',
         1050, 568, 290,
         {'fontSize': 14, 'lineHeight': '20', 'fills': [{'type': 'solid', 'color': MUTED}]})

    n = node_get(F_P01)
    print('page height ->', n.get('absoluteBounds', {}).get('height'))
    for sid in (HUB, BANNER, FOOTER):
        print(' ', sid, node_get(sid).get('absoluteBounds'))


if __name__ == '__main__':
    main()
