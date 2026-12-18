import base64,hashlib,json,sys,zipfile
from pathlib import Path
r=Path(__file__).resolve().parent
m=json.loads((r/'components-manifest.json').read_bytes())
chunks=[]
for i,row in enumerate(m['files']):
    offsets=list(range(0,row['bytes'],199998)) or [0]
    for offset in offsets:
        chunks.append(dict(index=i,offset=offset,bytes=min(199998,row['bytes']-offset)))
batches=[]
for chunk in chunks:
    if not batches or sum(x['bytes'] for x in batches[-1])+chunk['bytes']>199998:
        batches.append([])
    batches[-1].append(chunk)
if len(sys.argv)==1:
    print(json.dumps(dict(batches=batches,files=len(m['files']),bytes=m['files_bytes'])))
else:
    raw=(r/'components.zip').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='89638d51001ac6ded401c8df78ad841a39b4e05d8b4b8ecfc64f480de37a9a97'
    import io
    z=zipfile.ZipFile(io.BytesIO(raw))
    result=[]
    for part in batches[int(sys.argv[1])]:
        row=m['files'][part['index']]
        data=z.read('repository/'+row['path'])
        assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
        result.append(dict(part,data_base64=base64.b64encode(data[part['offset']:part['offset']+part['bytes']]).decode()))
    print(json.dumps(result))
