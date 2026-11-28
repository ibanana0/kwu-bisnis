"""
Final audit: check all screens for remaining default/placeholder text
Also check for any remaining issues
"""
import sys, json, time, shutil, base64
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, walk_find

SCRATCH = '/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch'

# Shadcn default strings to check for
BAD_STRINGS = [
    'Button', 'Secondary', 'Tab', 'Input', 'Field label',
    'Input group addon', 'Email address',  # Actually "Email address" is correct placeholder
    'placeholder', 'Label', 'Enable',
]

# Acceptable strings (some default-looking but actually correct)
ACCEPTABLE = {
    'Email address',  # correct placeholder for email input
    'Input group addon',  # hidden, so OK
    'ThriftFit',  # brand name
}

def switch_page(pid):
    exec_cmd('page.select', {'id': pid})
    time.sleep(0.5)

def audit_frame(frame_id, frame_name):
    """Check a frame for bad default text"""
    issues = []
    
    def check_node(nid, depth=0):
        n = node_get(nid)
        if not n:
            return
        
        ntype = n.get('type', '')
        nname = n.get('name', '')
        chars = n.get('characters', '') if ntype == 'TEXT' else ''
        visible = n.get('visible', True)
        
        if not visible:
            return  # Skip hidden nodes
        
        if ntype == 'TEXT' and chars:
            for bad in BAD_STRINGS:
                if chars.strip() == bad and chars not in ACCEPTABLE:
                    issues.append({
                        'id': nid,
                        'name': nname,
                        'text': chars,
                        'depth': depth
                    })
        
        for ch in n.get('children', []):
            check_node(ch['id'], depth+1)
    
    check_node(frame_id)
    
    if issues:
        print(f"\n⚠️  {frame_name} — {len(issues)} issues:")
        for issue in issues:
            print(f"    [{issue['id']}] '{issue['text']}'")
    else:
        print(f"✓ {frame_name} — clean")
    
    return issues

all_issues = []

# Check all pages
pages = [
    (117671, 'Buyer Experience', [118730, 119038, 119471]),  # P-01, P-02, P-03
    (117672, 'AI Body & Bidding', [119557, 119766]),         # P-04-06, A-05
    (117673, 'Seller & Hub Ops', [119866, 119978]),          # S-01, ADM-01
]

for pid, pname, frame_ids in pages:
    switch_page(pid)
    print(f"\n=== Auditing {pname} ===")
    for fid in frame_ids:
        n = node_get(fid)
        fname = n.get('name', str(fid))
        issues = audit_frame(fid, fname)
        all_issues.extend(issues)

print(f"\n{'='*50}")
print(f"TOTAL ISSUES FOUND: {len(all_issues)}")
if not all_issues:
    print("✅ ALL SCREENS CLEAN — 0 unedited placeholder strings")
