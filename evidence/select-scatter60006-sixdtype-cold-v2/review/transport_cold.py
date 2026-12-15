from pathlib import Path
import hashlib,json,base64,os
r=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2/sealed-cold-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
archive=(r/'complete-cold.tar.xz').read_bytes();expected={'bytes':5965916,'sha256':'d05cbb313e25d8cc00ea571cd8e12e65cc75584e509a485c8c9b5499f5c65144','git_blob_sha1':'72eb84f0a577a7348fe9055a295e0b3600cd5e31'}
assert pin(archive)==expected
d=r/'transport';d.mkdir();parts=[];rebuilt=bytearray()
for index,at in enumerate(range(0,len(archive),375000)):
 b=archive[at:at+375000];text=base64.b64encode(b);name=f'part-{index:03d}.txt'
 with (d/name).open('xb')as f:f.write(text);f.flush();os.fsync(f.fileno())
 assert (d/name).read_bytes()==text and base64.b64decode(text,validate=True)==b
 rebuilt.extend(base64.b64decode(text,validate=True))
 parts.append(dict(index=index,name=name,offset=at,end=at+len(b),raw=pin(b),text=pin(text)))
assert bytes(rebuilt)==archive
manifest=dict(schema='heptatorch.immutable-whole-archive-base64-parts.v1',archive=expected,parts=parts,
 complete_reassembly_equal=True,member_manifest=pin((r/'manifest.json').read_bytes()),original_summary=pin((r/'summary.json').read_bytes()))
out=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
with (r/'transport.json').open('xb')as f:f.write(out)
assert (r/'transport.json').read_bytes()==out
print(json.dumps(dict(transport=pin(out),parts=len(parts),archive=expected),sort_keys=True))
