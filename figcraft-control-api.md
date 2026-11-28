# FigCraft Control API — Panduan untuk AI Agent

> Dokumentasi ini menjelaskan cara AI agent mengakses dan mengontrol **FigCraft** melalui control port (TCP JSON-RPC socket) secara programatik.

---

## 1. Prasyarat

FigCraft harus dijalankan dengan flag `--control <PORT>`:

```bash
/Applications/FigCraft.app/Contents/MacOS/FigCraft --control 8765
```

Atau via `open`:

```bash
open -a /Applications/FigCraft.app --args --control 8765
```

Cek apakah sudah berjalan:

```bash
lsof -i :8765
# Output contoh:
# FigCraft 12929 ibanana 5u IPv4 ... TCP localhost:8765 (LISTEN)
```

---

## 2. Protokol Komunikasi

**Transport:** TCP Socket (`127.0.0.1:8765`)  
**Format:** JSON newline-delimited — satu JSON per baris, diakhiri `\n`  
**Pola request:**

```json
{"method": "<METHOD_NAME>", "params": {<PARAMS>}, "id": <optional_int>}
```

**Pola response sukses:**

```json
{"ok": true, "result": <data>, "id": null}
```

**Pola response error:**

```json
{"ok": false, "error": "<pesan error>", "id": null}
```

> [!IMPORTANT]
> `params` adalah **object satu level di atas** command-specific args, bukan langsung di root body.

---

## 3. Helper Python

```python
import socket, json

def figcraft_call(method, params=None, host='127.0.0.1', port=8765, timeout=5.0):
    """Kirim satu request ke FigCraft control server, kembalikan dict response."""
    s = socket.socket()
    s.connect((host, port))
    s.settimeout(timeout)
    
    body = {'method': method}
    if params:
        body['params'] = params
    
    s.sendall((json.dumps(body) + '\n').encode('utf-8'))
    
    buf = b''
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
            if b'\n' in buf:
                break
        except socket.timeout:
            break
    
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())
```

---

## 4. Methods yang Tersedia

### 4.1 Daftar Windows

```python
figcraft_call('window.list')
# Response:
# [{"id": 0, "title": "...", "focused": true, "main": true,
#   "active": "nama-file", "files": ["nama-file"]}]
```

### 4.2 Fokus ke Window

```python
figcraft_call('window.focus', {'id': 0})
```

### 4.3 Inspect Dokumen Aktif (termasuk daftar pages)

```python
figcraft_call('document.inspect')
# Response result:
# {
#   "id": 3,
#   "name": "nama-file",
#   "currentPage": 886,
#   "pages": [
#     {"id": 2, "name": "Cover", "type": "PAGE", "background": "#FAFAFA", "childCount": 1},
#     {"id": 886, "name": "Alert", "type": "PAGE", "childCount": 2, "children": [...]}
#   ],
#   "variables": 2053,
#   "styles": [...],
#   "dirty": false
# }
```

> [!NOTE]
> `document.inspect` mengembalikan halaman-halaman beserta `children` pada page yang aktif saja (halaman yang sedang dibuka). Halaman lain hanya menampilkan metadata.

### 4.4 Inspect UI / State Aplikasi

```python
figcraft_call('ui.inspect')
# Mengembalikan state lengkap UI: panels, tabs, zoom, selection, tool, dll.
# Gunakan ui_result['status'] untuk info singkat dokumen aktif:
# {"document": "nama", "page": 886, "zoom": 1.0, "tool": "move", "selection": [...]}
```

---

## 5. Engine Execute — Command Utama

Semua operasi desain dilakukan lewat:

```python
figcraft_call('engine.execute', {
    'command': '<NAMA_COMMAND>',
    'params': {<ARGUMEN_SPESIFIK>}  # opsional tergantung command
})
```

> [!IMPORTANT]
> Parameter command-spesifik **harus masuk ke dalam `params`** (nested), bukan langsung di root object.

---

### 5.1 Page Management

#### List Pages
Gunakan `document.inspect` — field `pages`.

#### Tambah Page Baru

```python
res = figcraft_call('engine.execute', {'command': 'page.add'})
new_page_id = res['result']['id']  # int ID halaman baru
```

#### Rename Page

```python
figcraft_call('engine.execute', {
    'command': 'page.rename',
    'params': {'id': new_page_id, 'name': 'nama-baru'}
})
```

#### Pindah/Select Page

```python
figcraft_call('engine.execute', {
    'command': 'page.select',
    'params': {'id': page_id}
})
```

#### Hapus Page

```python
figcraft_call('engine.execute', {
    'command': 'page.delete',
    'params': {'id': page_id}
})
```

#### Duplicate Page

```python
figcraft_call('engine.execute', {
    'command': 'page.duplicate',
    'params': {'id': page_id}
})
```

---

### 5.2 Node / Layer

#### Get Node (layer) by ID

```python
figcraft_call('node.get', {'id': 1038})
# Response result:
# {
#   "id": 1038, "name": "Alert", "type": "INSTANCE",
#   "absoluteBounds": {"x": 148.0, "y": 100.0, "width": 468.0, "height": 78.0},
#   "mainComponent": 970,
#   "boundVariables": {"fill": "1049:332", "cornerRadius": "1358:256", ...},
#   "children": [...]
# }
```

#### Select Layer(s)

```python
figcraft_call('engine.execute', {
    'command': 'select.set',
    'params': {'ids': [1038, 117632]}
})
```

---

### 5.3 Membuat Objek

#### Buat Teks

```python
res = figcraft_call('engine.execute', {
    'command': 'text.create',
    'params': {
        'text': 'Hello World',
        'x': 100,   # posisi X di halaman
        'y': 100,   # posisi Y di halaman
        # 'width': 200,     # opsional: lebar fixed (teks wrap)
        # 'fontSize': 24,   # opsional via props
        # 'parent': frame_id  # opsional: parent frame
    }
})
text_id = res['result']['id']
```

#### Buat Instance Komponen

```python
# component = ID dari COMPONENT node (bukan instance)
res = figcraft_call('engine.execute', {
    'command': 'instance.create',
    'params': {
        'component': 970,  # mainComponent ID
        'x': 148,          # posisi X
        'y': 100,          # posisi Y
        # 'parent': frame_id  # opsional
    }
})
instance_id = res['result']['id']
```

> [!TIP]
> Untuk mendapatkan `mainComponent` ID: gunakan `node.get` pada sebuah instance yang sudah ada, lalu lihat field `mainComponent`.

#### Place Instance (berdasar titik tengah halaman)

```python
figcraft_call('engine.execute', {
    'command': 'instance.place',
    'params': {
        'component': 970,
        'x': 300,  # titik tengah instance di halaman
        'y': 200
    }
})
```

---

### 5.4 Pindahkan Layer ke Page Lain

```python
figcraft_call('engine.execute', {
    'command': 'object.moveToPage',
    'params': {'ids': [node_id], 'page': target_page_id}
})
```

---

### 5.5 Edit & History

#### Undo

```python
figcraft_call('engine.execute', {'command': 'edit.undo'})
```

#### Redo

```python
figcraft_call('engine.execute', {'command': 'edit.redo'})
```

#### Duplicate Selection

```python
figcraft_call('engine.execute', {'command': 'edit.duplicate'})
```

---

### 5.6 App

#### Quit FigCraft

```python
figcraft_call('app.quit')
```

---

## 6. Workflow Lengkap: Contoh Praktis

### Workflow: Tambah page "hello", buat teks, tambahkan komponen Alert

```python
import socket, json

def call(method, params=None):
    s = socket.socket()
    s.connect(('127.0.0.1', 8765))
    s.settimeout(5.0)
    body = {'method': method}
    if params:
        body['params'] = params
    s.sendall((json.dumps(body) + '\n').encode('utf-8'))
    buf = b''
    while True:
        try:
            c = s.recv(65536)
            if not c: break
            buf += c
            if b'\n' in buf: break
        except: break
    s.close()
    return json.loads(buf.decode('utf-8', errors='replace').strip())

# 1. Lihat dokumen & pages yang ada
doc = call('document.inspect')
print('File aktif:', doc['result']['name'])
pages = {p['id']: p['name'] for p in doc['result']['pages']}
print('Pages:', pages)

# 2. Buat halaman baru
res = call('engine.execute', {'command': 'page.add'})
new_page_id = res['result']['id']

# 3. Rename ke "hello"
call('engine.execute', {
    'command': 'page.rename',
    'params': {'id': new_page_id, 'name': 'hello'}
})

# 4. Pindah ke halaman "hello"
call('engine.execute', {
    'command': 'page.select',
    'params': {'id': new_page_id}
})

# 5. Buat teks "hello" di x=100, y=100
res = call('engine.execute', {
    'command': 'text.create',
    'params': {'text': 'hello', 'x': 100, 'y': 100}
})
text_id = res['result']['id']

# 6. Ambil posisi teks untuk menaruh Alert di sebelahnya
text_node = call('node.get', {'id': text_id})
bounds = text_node['result']['absoluteBounds']
alert_x = bounds['x'] + bounds['width'] + 20  # 20px jarak

# 7. Buat instance Alert (component ID 970 = Alert default variant)
res = call('engine.execute', {
    'command': 'instance.create',
    'params': {'component': 970, 'x': alert_x, 'y': bounds['y']}
})
alert_instance_id = res['result']['id']

# 8. Verifikasi
alert_node = call('node.get', {'id': alert_instance_id})
print('Alert berhasil dibuat:')
print('  Nama:', alert_node['result']['name'])
print('  Posisi:', alert_node['result']['absoluteBounds'])
print('  Variables:', list(alert_node['result']['boundVariables'].keys()))
```

---

## 7. Referensi Component ID (file shadcn/ui)

> Component ID di bawah ini berlaku untuk file  
> `shadcn_ui components with variables & Tailwind classes - Updated October 2026 (Community).fig`

| Component | Page ID | Node COMPONENT ID | Keterangan |
|-----------|---------|-------------------|------------|
| Alert (default) | 886 | **970** | State=Default, Dir=LTR, 468×78 |

Untuk mencari component ID lainnya:
1. Buka page yang dimaksud: `page.select` → `id: <page_id>`
2. Cari node INSTANCE di `document.inspect` → field `children`
3. Gunakan `node.get` pada instance tersebut → lihat `mainComponent`

---

## 8. Tips & Catatan Penting

> [!WARNING]
> `component.list` mengembalikan **ribuan komponen** dan menyebabkan FigCraft freeze sementara (CPU 100%). Hindari pemanggilan ini. Gunakan cara alternatif di Bagian 7.

> [!TIP]
> Untuk operasi yang memerlukan response besar (mis. `document.inspect` pada file besar), gunakan `timeout` yang lebih panjang dan baca sampai JSON valid terbentuk.

> [!NOTE]
> Semua command design (`page.add`, `text.create`, `instance.create`, dll.) mengembalikan `{"ok": true, "result": {"id": <int>}}` jika berhasil, atau `{"ok": false, "error": "..."}` jika gagal.

> [!CAUTION]
> `app.quit` **langsung menutup FigCraft** tanpa konfirmasi. Pastikan dokumen sudah disimpan sebelumnya jika diperlukan.

---

## 9. Error Umum

| Error | Penyebab | Solusi |
|-------|----------|--------|
| `unknown method` | Nama method salah atau tidak ada | Gunakan method yang terdaftar di dokumen ini |
| `no open document` | `params.document` salah atau file belum dibuka | Gunakan path file yang benar atau biarkan tanpa `document` param |
| `\`id\` required` | Parameter wajib tidak disertakan | Tambahkan `id` di dalam `params` |
| `invalid parameters` | Tipe data salah (mis. `name` bukan string) | Pastikan tipe data sesuai |
| Empty response | FigCraft busy (CPU tinggi) | Tunggu beberapa detik, coba ulang |
| Connection refused | FigCraft tidak berjalan / port salah | Jalankan FigCraft dengan `--control 8765` |
