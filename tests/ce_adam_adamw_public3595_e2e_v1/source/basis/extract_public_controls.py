#!/usr/bin/env python3
"""Extract only normal public state responses from an unchanged historical archive."""
import base64,gzip,hashlib,json,lzma,struct
from pathlib import Path
ROOT=Path('/tmp/heptatorch-adam-e2e12-public3595-v1')
SRC=Path('/run/heptatorch-root-old-e2e-source-recovery-v1/observations.xz')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=SRC.read_bytes()
assert pin(raw)==dict(bytes=1294804,sha256='09d1802615200c6d5cf09aed30c478da2bd8132da8089af0aa16ba95cfbf2abd')
packed_pin=pin(raw);x=json.loads(lzma.decompress(raw))
def get(name):
    want=x['files'][name];raw=base64.b64decode(x['blobs'][want['sha256']],validate=True)
    assert pin(raw)=={k:want[k] for k in ('bytes','sha256')};return raw
def frames(raw,magic):
    at=0;result=[]
    while at<len(raw):
        got,size=struct.unpack_from('<8sQ',raw,at);assert got==magic and 32<=size<=1<<20
        result.append(raw[at:at+16+size]);at+=16+size
    assert at==len(raw);return result
cases=json.loads((ROOT/'original-source/cases.json').read_bytes())['cases'];rows=[]
for i,case in enumerate(cases):
    directory='native-observed-v1/%02d/raw/'%i
    request=get(directory+'requests.frames.bin');response=get(directory+'responses.frames.bin')
    metadata=json.loads(get(directory+'transport.json'));pid=metadata['pid'];records=[]
    a=frames(request,b'HTOWNR01');b=frames(response,b'HTOWNS01');assert len(a)==len(b)
    for j,(req,res) in enumerate(zip(a,b,strict=True)):
        body=req[16:];reply=res[16:]
        assert body[:8]==b'HTORCH03' and reply[:8]==b'HTORSP03'
        count=struct.unpack_from('<Q',body,8)[0]
        if count!=1:continue
        command=struct.unpack_from('<8Q',body,32)
        if command[0]!=76:continue
        assert command[2:]==(0,0,0,0,0,0)
        records.append(dict(original_frame=j+1,pid=pid,request_hex=req.hex(),response_hex=res.hex()))
    assert len(records)==16
    rows.append(dict(name=case['name'],algorithm=case['algorithm'],amsgrad=case['options']['amsgrad'],
        requests=pin(request),responses=pin(response),original_frames=len(a),records=records))
result=dict(schema='heptatorch.historical-public-adam-state-source-controls.v1',origin_archive_xz=packed_pin,
    origin='Original qualified joint3471 E2E12 normal public request/response bytes only.',cases=12,records=192,
    rows=rows,source_controls_only=True,current_image_qualification_granted=False,
    new_native_executed=False,new_Torch_executed=False,physical_Owner_archives_decoded=False)
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();packed=gzip.compress(raw,mtime=0);encoded=base64.b64encode(packed)
out=ROOT/'public-source-v1/basis';out.mkdir(exist_ok=True)
(out/'historical-public-state-controls.gz.base64').write_bytes(encoded)
(out/'historical-public-state-controls-manifest.json').write_text(json.dumps(dict(decoded=pin(raw),gzip=pin(packed),base64=pin(encoded),cases=12,records=192,
    source_controls_only=True,current_image_qualification_granted=False),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(decoded=pin(raw),gzip=pin(packed),base64=pin(encoded),cases=12,records=192)))
