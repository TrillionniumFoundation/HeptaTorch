from pathlib import Path
import argparse,base64,hashlib,json,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
C=json.loads((a.package/'archive/reassembly.json').read_bytes());packed=bytearray()
for r in C['parts']:
    assert r['offset']==len(packed);b=base64.b64decode((a.package/r['path']).read_bytes());assert pin(b)=={k:r[k] for k in ('bytes','sha256')};packed.extend(b)
assert pin(packed)==C['compressed'];d=zlib.decompressobj(31);raw=d.decompress(packed,C['uncompressed']['bytes']+1)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==C['uncompressed'];v=json.loads(raw)
assert v['files']==C['files'] and len(v['files'])==14 and len(v['objects'])==12 and v['lossless_whole_originals'] and not v['old_physical_records_modified']
for r in v['files']:
    b=v['objects'][r['object']]['content'].encode();assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and r['object']==r['sha256'] and r['mode']==0o600 and r['nlink']==1
    q=Path(r['name']);assert not q.is_absolute() and '..' not in q.parts and len(r['identity'])==6 and all(type(x)is int for x in r['identity'])
assert not a.output.exists();a.output.mkdir(parents=True,exist_ok=False)
for r in v['files']:
    p=a.output/r['name'];p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(v['objects'][r['object']]['content'].encode())
    p.chmod(r['mode']);assert pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')} and p.lstat().st_nlink==1
print(json.dumps(dict(status='PASS_COMPLETE14_ORIGINALS_CRC_SHA_MODES_AND_ORIGINAL_IDENTITY_RECORDS',files=14,unique_objects=12)))
