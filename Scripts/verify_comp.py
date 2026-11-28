from tf_core import *
import base64

exec_cmd('page.select', {'id': 117256})
doc = figcraft_call('document.inspect')['result']
curr = next(p for p in doc['pages'] if p['id'] == 117256)
keep_names = {
    'ThriftFit Design System & Reusable Components',
    'TF/ProductCatalogCard', 'TF/SizeComparisonBar', 'TF/BidActionCard', 'TF/WalletSummaryCard'
}
del_ids = [ch['id'] for ch in curr.get('children', []) if ch.get('name') not in keep_names]
print('Deleting old test nodes on 117256:', len(del_ids))
if del_ids:
    exec_cmd('select.set', {'ids': del_ids})
    print('edit.delete res:', exec_cmd('edit.delete'))

pc = node_get(118587)
print('118587 type:', pc.get('type'), 'name:', pc.get('name'), 'size:', pc.get('width'), pc.get('height'))

board = next((ch['id'] for ch in curr.get('children', []) if ch.get('name') == 'ThriftFit Design System & Reusable Components'), None)
if board:
    exec_cmd('select.set', {'ids': [board]})
    exec_cmd('view.zoomSelection')
shot = figcraft_call('ui.screenshot')
if shot.get('ok'):
    with open('/Users/ibanana/.gemini/antigravity-cli/brain/608fdfdd-9fbb-4380-b5d6-8232faacdbdb/scratch/components_page.png', 'wb') as f:
        f.write(base64.b64decode(shot['result']['data']))
    print('Saved components_page.png')
