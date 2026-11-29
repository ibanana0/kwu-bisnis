"""Baseline audit for the ThriftFit FigCraft document.

Reports, per top-level frame:
  - section heights (screen-fit: 900 / 1180)
  - left/right content edges (expect x=80, right=1360)
  - image fills vs placeholder boxes
  - text placeholders / shadcn defaults / emoji
"""
import sys, json
sys.path.insert(0, r"C:\Users\bagas\Downloads\kwu-bisnis\Scripts")
from tf_win import figcraft_call, node_get, walk, select_page, exec_cmd

PAGES = [(117671, "Buyer"), (117672, "Seller"), (117673, "Curator")]

PLACEHOLDER_HINTS = [
    "placeholder", "lorem", "studio product", "angle 1", "angle 2",
    "angle 3", "angle 4", "foto studio", "qr graphic placeholder",
]
BAD_TEXTS = {"Button", "Tab", "Input", "Field label", "Label", "Secondary",
             "Input group addon", "Text", "Heading", "Title"}


def audit_frame(fid, fname):
    root = node_get(fid)
    b = root.get("absoluteBounds", {})
    print(f"\n### {fname}  ({b.get('width'):.0f}x{b.get('height'):.0f})")

    kids = root.get("children", [])
    print("  sections:")
    for ch in kids:
        cb = ch.get("absoluteBounds", {})
        h = cb.get("height") or 0
        x = cb.get("x") or 0
        w = cb.get("width") or 0
        right = x + w
        flag = ""
        if h < 700:
            flag += " [SPARSE<700]"
        if h > 1900:
            flag += " [TALL>2screen]"
        if abs(right - 1360) > 1 and w < 1430:
            flag += f" [RIGHT={right:.0f}]"
        print(f"    {ch['id']:>7} y={cb.get('y'):>6.0f} h={h:>6.0f} x={x:>5.0f} w={w:>5.0f}  {ch.get('name')!r}{flag}")

    imgs = 0
    boxes = []
    bad_text = []
    emoji_text = []
    placeholder_text = []
    out_of_frame = []

    def has_image(n):
        return any((f.get("type") or "").lower() == "image" for f in (n.get("fills") or []))

    for ch in kids:
        cb = ch.get("absoluteBounds", {})
        bottom = (cb.get("y") or 0) + (cb.get("height") or 0)
        if bottom > b.get("height", 0) + 1:
            out_of_frame.append((ch["id"], ch.get("name"), bottom))

    for n in walk(fid):
        if has_image(n):
            imgs += 1
        nm = (n.get("name") or "")
        t = n.get("type")
        if t in ("RECTANGLE", "FRAME") and any(k in nm.lower() for k in
                ["photo", "visual", "thumb", "image", "garment", "studio"]):
            boxes.append((n["id"], nm, has_image(n)))
        if t == "TEXT":
            ch_s = (n.get("characters") or "").strip()
            if not ch_s:
                continue
            if any(ch_s.lower().startswith(p) or p in ch_s.lower() for p in PLACEHOLDER_HINTS):
                placeholder_text.append((n["id"], ch_s[:70]))
            if ch_s in BAD_TEXTS:
                bad_text.append((n["id"], ch_s))
            if any(ord(c) > 0x2500 for c in ch_s):
                emoji_text.append((n["id"], ch_s[:60]))

    print(f"  image-fills={imgs}  photo-boxes={len(boxes)}  with-image={sum(1 for b_ in boxes if b_[2])}")
    if out_of_frame:
        print(f"  OUT OF FRAME ({len(out_of_frame)}):")
        for i, s, bot in out_of_frame[:8]:
            print(f"    [{i}] {s!r} bottom={bot:.0f}")
    if placeholder_text:
        print(f"  PLACEHOLDER TEXT ({len(placeholder_text)}):")
        for i, s in placeholder_text[:12]:
            print(f"    [{i}] {s!r}")
    if bad_text:
        print(f"  DEFAULT COMPONENT TEXT ({len(bad_text)}):")
        for i, s in bad_text[:12]:
            print(f"    [{i}] {s!r}")
    if emoji_text:
        print(f"  EMOJI IN COPY ({len(emoji_text)}):")
        for i, s in emoji_text[:12]:
            print(f"    [{i}] {s!r}")


def main():
    for pid, pname in PAGES:
        select_page(pid)
        d = figcraft_call("document.inspect")["result"]
        pg = next(p for p in d["pages"] if p["id"] == pid)
        print(f"\n{'='*70}\nPAGE {pid} — {pname} ({pg.get('childCount')} frames)\n{'='*70}")
        for ch in pg.get("children", []):
            audit_frame(ch["id"], ch.get("name"))


if __name__ == "__main__":
    main()
