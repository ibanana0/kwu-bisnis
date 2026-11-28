"""
Inspect footer structure using engine.execute
"""
import sys, json
sys.path.insert(0, '/Users/ibanana/Documents/kwu')
from tf_core import figcraft_call, exec_cmd

def fc(cmd, params=None):
    return figcraft_call(cmd, params or {})

def ee(js):
    result = figcraft_call("engine.execute", {"code": js})
    return result

# Switch to buyer experience page
print("=== Switching to Buyer Experience page ===")
r = ee("""
const page = figma.root.children.find(p => p.id === '117671');
figma.currentPage = page;
return 'switched to ' + page.name;
""")
print(r)

import time; time.sleep(0.5)

# Walk the footer master component
print("\n=== Walking footer master component (118666) ===")
r = ee("""
function walk(node, depth) {
    const prefix = '  '.repeat(depth);
    let fillStr = '';
    if (node.fills && node.fills.length > 0) {
        const f = node.fills[0];
        if (f.type === 'SOLID') {
            const r = Math.round(f.color.r * 255);
            const g = Math.round(f.color.g * 255);
            const b = Math.round(f.color.b * 255);
            fillStr = ` fill=#${r.toString(16).padStart(2,'0')}${g.toString(16).padStart(2,'0')}${b.toString(16).padStart(2,'0')}`;
        }
    }
    const result = prefix + '[' + node.id + '] ' + node.name + ' (' + node.type + ')' + fillStr;
    let lines = [result];
    if (depth < 6 && node.children) {
        for (const ch of node.children) {
            lines = lines.concat(walk(ch, depth+1));
        }
    }
    return lines;
}

// Find footer component by ID
function findById(node, id) {
    if (node.id === id) return node;
    if (node.children) {
        for (const ch of node.children) {
            const found = findById(ch, id);
            if (found) return found;
        }
    }
    return null;
}

// Search all pages
let footer = null;
for (const page of figma.root.children) {
    footer = findById(page, '118666');
    if (footer) break;
}

if (!footer) return 'Footer 118666 not found!';

const lines = walk(footer, 0);
return lines.join('\\n');
""")
print(r)
