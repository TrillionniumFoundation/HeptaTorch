import base64,gzip,hashlib,json,stat
from pathlib import Path
root=Path('/tmp/HeptaTorch-class-index-nd3618-public192-pure-H-v3/observed/pure')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
files={}
for name in ['report.json','actual-public-field-comparison.json','replayed-public-field-comparison.json']:
 p=root/name;a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 files[name]=dict(**pin(b),mode=stat.S_IMODE(z.st_mode),content=b.decode())
r=json.loads(files['report.json']['content'])
assert pin(files['report.json']['content'].encode())==dict(bytes=690027,sha256='f1ddfb988032725ed8c1be57f5b698e6607f4d6d52fcf504b52c2e59d3750522')
assert files['actual-public-field-comparison.json']['content']==files['replayed-public-field-comparison.json']['content']
for name,key in [('actual-public-field-comparison.json','actual_public_field_comparison'),('replayed-public-field-comparison.json','replayed_public_field_comparison')]:
 assert {k:files[name][k] for k in ('bytes','sha256')}==r[key]
raw=(json.dumps(dict(original_job='1a28b298033-774e-6676',source_root=str(root),files=files,native_executed=False,Torch_executed=False,process_memory_accessed=False),sort_keys=True,indent=2)+'\n').encode()
packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw
for name,row in files.items():assert (root/name).read_bytes()==row['content'].encode()
print(json.dumps(dict(payload=pin(raw),gzip=pin(packed),files=len(files),data_base64=base64.b64encode(packed).decode()),sort_keys=True),flush=True)
