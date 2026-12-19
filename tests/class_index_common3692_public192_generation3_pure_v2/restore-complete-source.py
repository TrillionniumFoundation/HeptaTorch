from pathlib import Path
import argparse,base64,hashlib,json,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
C=json.loads((a.package/'complete-source-capsule/reassembly.json').read_bytes());data=bytearray()
for r in C['parts']:
    assert r['offset']==len(data);b=base64.b64decode((a.package/r['path']).read_bytes(),validate=False);assert pin(b)=={k:r[k] for k in ('bytes','sha256')};data.extend(b)
assert pin(data)==C['compressed'];d=zlib.decompressobj(31);raw=d.decompress(data,C['uncompressed']['bytes']+1)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==C['uncompressed']
files=json.loads(raw);assert set(files)==set(C['files']) and len(files)==534 and not a.output.exists()
for n,t in files.items():
    q=Path(n);assert not q.is_absolute() and '..' not in q.parts and q.as_posix()==n and type(t) is str;b=t.encode();r=C['files'][n]
    assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'] and r['mode']=='0644'
a.output.mkdir(parents=True,exist_ok=False)
for n,t in files.items():
    q=a.output/n;q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb') as f:f.write(t.encode())
    q.chmod(0o644);assert q.read_bytes()==t.encode() and q.lstat().st_nlink==1
print(json.dumps(dict(status='PASS_COMPLETE534_SOURCE_CRC_SHA_MODE_AND_WHOLE_BYTES',files=len(files),source=518,wrapper=16)))
