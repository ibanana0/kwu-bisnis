"""
Fix the TF/FooterApple footer:
1. Find the CTA banner frame inside the master component (118666) and all instances
2. Set fill to dark navy #0D1B2A
3. Also fix footer background to be white #FFFFFF with a top border
4. Screenshot to verify
"""
import sys
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd, node_get, node_set, walk_find
import json

def inspect_footer():
    """Deeply inspect the footer master component structure"""
    print("=== Inspecting Footer Master (118666) ===")
    result = figcraft_call("document.inspect", {"node": 118666, "depth": 5})
    print(json.dumps(result, indent=2)[:8000])

def fix_footer_instance_on_p01():
    """
    Strategy: Instead of trying to modify the internal fill of TF/FooterApple,
    we'll:
    1. Find the footer instance on P-01
    2. Look for the CTA banner frame inside it
    3. Set fill on that specific frame
    """
    print("\n=== Finding footer instance on P-01 ===")
    
    # Switch to Buyer Experience page
    exec_cmd("page.switch", {"page": 117671})
    import time; time.sleep(0.5)
    
    # Get P-01 frame structure  
    p01 = node_get(117671)  # This is the page, let me find P-01 frame
    # Actually let's walk page children to find P-01
    result = figcraft_call("document.inspect", {"node": 117671, "depth": 2})
    if result:
        print("Page children:")
        for ch in result.get("children", []):
            print(f"  id={ch.get('id')} name={ch.get('name')} type={ch.get('type')}")
    
    return result

def deep_walk_footer(footer_id):
    """Walk the footer frame looking for the CTA section"""
    result = figcraft_call("document.inspect", {"node": footer_id, "depth": 8})
    if not result:
        print(f"Could not inspect {footer_id}")
        return
    
    def walk_print(node, depth=0):
        prefix = "  " * depth
        nid = node.get("id", "?")
        name = node.get("name", "?")
        typ = node.get("type", "?")
        fill = ""
        fills = node.get("fills", [])
        if fills:
            f = fills[0]
            if f.get("type") == "SOLID":
                c = f.get("color", {})
                r = int(c.get("r", 0) * 255)
                g = int(c.get("g", 0) * 255)
                b = int(c.get("b", 0) * 255)
                fill = f" fill=#{r:02X}{g:02X}{b:02X}"
        print(f"{prefix}[{nid}] {name} ({typ}){fill}")
        for ch in node.get("children", []):
            walk_print(ch, depth + 1)
    
    walk_print(result)

def find_cta_banner_frames(footer_id):
    """Find the CTA banner frame(s) inside footer"""
    result = figcraft_call("document.inspect", {"node": footer_id, "depth": 10})
    if not result:
        return []
    
    found = []
    def walk(node):
        name = node.get("name", "").lower()
        typ = node.get("type", "")
        if "cta" in name or "banner" in name or "dark" in name or "navy" in name:
            found.append({"id": node.get("id"), "name": node.get("name"), "type": typ})
        # Also look for frames with dark fills
        fills = node.get("fills", [])
        for f in fills:
            if f.get("type") == "SOLID":
                c = f.get("color", {})
                r = c.get("r", 1) * 255
                g = c.get("g", 1) * 255
                b = c.get("b", 1) * 255
                # Dark fill check (all channels < 100)
                if r < 100 and g < 100 and b < 100:
                    found.append({"id": node.get("id"), "name": node.get("name"), "type": typ, "dark_fill": True})
        for ch in node.get("children", []):
            walk(ch)
    
    walk(result)
    return found

def fix_navy_by_rebuild_cta():
    """
    Alternative approach: 
    - Find footer instance on P-01
    - Find the CTA banner section by name/position
    - If can't set fill, try creating a new RECT on top with navy fill
    """
    exec_cmd("page.switch", {"page": 117671})
    import time; time.sleep(0.3)
    
    # Inspect master component
    print("\n=== Master footer (118666) deep walk ===")
    deep_walk_footer(118666)

if __name__ == "__main__":
    fix_navy_by_rebuild_cta()
