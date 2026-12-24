"""Baca ulang GLB dan FBX hasil ekspor. Render GLB yang dibaca ulang bila AREN_TMP berisi binary rt."""
import os, io, sys, json, struct, zlib, subprocess
import numpy as np
from PIL import Image
import uv as U

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rep = {}
for name in ('AREN_Textured_v04.glb', 'AREN_Textured_v04_1K.glb'):
    j, b = U.read_glb(os.path.join(OUT, name))
    ex = dict(tris=0, verts=0, primitives=0, materials=len(j['materials']), images=len(j['images']), errors=[])
    for m in j['meshes']:
        for p in m['primitives']:
            a = {k: U.accessor(j, b, v) for k, v in p['attributes'].items()}
            i = U.accessor(j, b, p['indices']).ravel()
            n = len(a['POSITION'])
            ex['primitives'] += 1
            ex['verts'] += n
            ex['tris'] += len(i) // 3
            if i.max() >= n: ex['errors'].append('index')
            if a['TEXCOORD_0'].min() < 0 or a['TEXCOORD_0'].max() > 1: ex['errors'].append('uv di luar 0-1')
            if not np.allclose(a['WEIGHTS_0'].sum(1), 1, atol=1e-3): ex['errors'].append('bobot')
            if a['JOINTS_0'].max() >= len(j['skins'][0]['joints']): ex['errors'].append('joint')
            if not np.allclose(np.linalg.norm(a['TANGENT'][:, :3], axis=1), 1, atol=1e-3): ex['errors'].append('tangent')
    for im in j['images']:
        v = j['bufferViews'][im['bufferView']]
        Image.open(io.BytesIO(b[v['byteOffset']:v['byteOffset'] + v['byteLength']])).load()
    ex['size_MB'] = round(os.path.getsize(os.path.join(OUT, name)) / 1e6, 1)
    rep[name] = ex

# FBX: telusuri semua node record
d = open(os.path.join(OUT, 'AREN_Textured_v04_static.fbx'), 'rb').read()
count = {}
def walk(off):
    end, np_, pl, nl = struct.unpack_from('<IIIB', d, off)
    if end == 0: return None
    nm = d[off + 13:off + 13 + nl].decode()
    count[nm] = count.get(nm, 0) + 1
    c = off + 13 + nl + pl
    while c < end - 13:
        c = walk(c)
    assert c <= end
    return end
o = 27
while o:
    o = walk(o)
rep['fbx'] = {k: count.get(k, 0) for k in ('Geometry', 'Model', 'Material', 'Texture', 'Video', 'Deformer')}

# render ulang dari isi GLB (bukan dari data bake)
tmp = os.environ.get('AREN_TMP')
if tmp and os.path.exists(os.path.join(tmp, 'rt')):
    v = os.path.join(tmp, 'verify'); os.makedirs(v, exist_ok=True)
    j, b = U.read_glb(os.path.join(OUT, 'AREN_Textured_v04.glb'))
    recs = []
    for s, m in enumerate(j['meshes']):
        p = m['primitives'][0]
        a = {k: U.accessor(j, b, x) for k, x in p['attributes'].items()}
        t = U.accessor(j, b, p['indices']).ravel().reshape(-1, 3)
        V = np.concatenate([a['POSITION'], a['NORMAL'], a['TANGENT'], a['TEXCOORD_0']], 1).astype(np.float32)
        r = np.zeros(len(t), dtype=[('v', np.float32, (3, 12)), ('s', np.int32)]); r['v'] = V[t]; r['s'] = s; recs.append(r)
        mat = j['materials'][p['material']]
        for key, ti in (('c', mat['pbrMetallicRoughness']['baseColorTexture']), ('n', mat['normalTexture']), ('o', mat['occlusionTexture'])):
            vw = j['bufferViews'][j['images'][j['textures'][ti['index']]['source']]['bufferView']]
            im = Image.open(io.BytesIO(b[vw['byteOffset']:vw['byteOffset'] + vw['byteLength']])).convert('RGB')
            np.asarray(im).tofile(os.path.join(v, '%d_%s.raw' % (s, key)))
    r = np.concatenate(recs)
    open(os.path.join(v, 'mesh.bin'), 'wb').write(struct.pack('<i', len(r)) + r.tobytes())
    open(os.path.join(v, 'sets.txt'), 'w').write(''.join('%d %d\n' % (i, x) for i, x in enumerate(U.SETS.values())))
    open(os.path.join(v, 'jobs.txt'), 'w').write('%s/g.ppm 1.720729 0.765 2.457456 0 0.765 0 0 1.62 800 1200 0\n' % v)
    subprocess.run([os.path.join(tmp, 'rt'), 'render', v + '/mesh.bin', v, v + '/jobs.txt'], check=True)
    diff = np.abs(np.asarray(Image.open(v + '/g.ppm'), float) - np.asarray(Image.open(os.path.join(OUT, 'previews', 'studio_34.png')), float))
    rep['render_glb_vs_preview_selisih_rata2_0_255'] = round(float(diff.mean()), 3)
json.dump(rep, open(os.path.join(OUT, 'verify_report.json'), 'w'), indent=1)
print(json.dumps(rep))
