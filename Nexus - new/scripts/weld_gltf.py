"""Re-merge vertices that Blender's exporter split only through normal rounding (< ~0.1 degree).
Positions and UVs must match exactly. Usage: python weld_gltf.py FILE.glb|FILE.gltf"""
import sys,numpy as np,pygltflib as G
f=sys.argv[1];g=G.GLTF2().load(f)
binary=f.endswith('.glb')
blob=g.binary_blob() if binary else g.get_data_from_buffer_uri(g.buffers[0].uri)
DT={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(i):
    a=g.accessors[i];v=g.bufferViews[a.bufferView];assert not v.byteStride
    return np.frombuffer(blob,DT[a.componentType],a.count*NC[a.type],(v.byteOffset or 0)+(a.byteOffset or 0)).reshape(a.count,NC[a.type])
out=bytearray();views=[];accs=[]
def add(arr,typ,target,minmax=False):
    while len(out)%4: out.append(0)
    raw=np.ascontiguousarray(arr).tobytes()
    views.append(G.BufferView(buffer=0,byteOffset=len(out),byteLength=len(raw),target=target));out.extend(raw)
    a=G.Accessor(bufferView=len(views)-1,componentType={np.dtype(np.float32):5126,np.dtype(np.uint32):5125,np.dtype(np.uint16):5123}[arr.dtype],count=len(arr),type=typ)
    if minmax:a.min=arr.min(0).tolist();a.max=arr.max(0).tolist()
    accs.append(a);return len(accs)-1
for m in g.meshes:
    for p in m.primitives:
        at={k:v for k,v in vars(p.attributes).items() if v is not None}
        data={k:read(v) for k,v in at.items()};idx=read(p.indices).ravel()
        key=np.hstack([np.round(d*1000).astype(np.int64) if k=='NORMAL' else d.view(np.uint32).astype(np.int64) for k,d in data.items()])
        _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
        ni=inv.ravel()[idx]
        for k,d in data.items(): setattr(p.attributes,k,add(d[first],g.accessors[at[k]].type,34962,k=='POSITION'))
        p.indices=add(ni.astype(np.uint16 if len(first)<65535 else np.uint32).reshape(-1,1),'SCALAR',34963)
assert not g.images or all(i.bufferView is None for i in g.images) or binary
for im in g.images or []:
    if im.bufferView is not None:
        v=g.bufferViews[im.bufferView]
        while len(out)%4: out.append(0)
        views.append(G.BufferView(buffer=0,byteOffset=len(out),byteLength=v.byteLength))
        out.extend(blob[v.byteOffset:v.byteOffset+v.byteLength]);im.bufferView=len(views)-1
g.accessors=accs;g.bufferViews=views;g.buffers[0].byteLength=len(out)
if binary:g.set_binary_blob(bytes(out));g.save_binary(f)
else:
    import os;open(os.path.join(os.path.dirname(f),g.buffers[0].uri),'wb').write(out);g.save_json(f)
