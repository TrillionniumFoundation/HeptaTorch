import base64, hashlib, json, os, stat
from pathlib import Path

OUT=Path('/var/tmp/HeptaTorch-generator131-immutable-transfer-parts-v1')
SOURCES=[
 ('preparation-archive','/var/tmp/HeptaTorch-generator131-current31-and-admission-preserved-v1/complete-current31-and-admission.tar.xz',10721204,'fff6e083015e5a0aee9ec491e2e98a974ea46c6670c80c781eccb24ba9e54f0b','66306:107763409:10721204:1797732248518268903:1797732248518268903'),
 ('preparation-manifest','/var/tmp/HeptaTorch-generator131-current31-and-admission-preserved-v1/manifest.json',253644,'320fd46c5fe4125954bf19d3978a6fe0c16a1d7e6c15159fd9642accc61db31b','66306:107763410:253644:1797732249927462412:1797732249927462412'),
 ('original-cas-archive','/var/tmp/HeptaTorch-original-generator131-complete-three-attempts-cas-first-order-v2/complete-original-payloads.tar.xz',52375040,'15851efbf8b820e40f6478f360ba4533bfb5a162f3c330a9e2e59599c8b44a9c','66306:108137415:52375040:1797734105223603519:1797734105223603519'),
 ('original-member-map','/var/tmp/HeptaTorch-original-generator131-complete-three-attempts-cas-first-order-v2/original-members.json.xz',4333924,'66b5422df3ea4cf946256f400627609dd0fb2735c4c1f2fdf1091365e524c90d','66306:108137414:4333924:1797734017034762876:1797734017034762876'),
 ('cas-readback-report','/var/tmp/HeptaTorch-original-generator131-complete-three-attempts-cas-first-order-readback-v3/report.json',1361,'43d5eeb820a8956f92967e305f6cc70a38c0acbc5ec3212e14fa0c526abd970d','66306:108137892:1361:1797734454550985925:1797734454550985925'),
]
def identity(s):
 return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode),s.st_nlink)
def version(s):
 return ':'.join(map(str,(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)))
def sha(b):
 return hashlib.sha256(b).hexdigest()
def create(p,b):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o400)
 try:
  with os.fdopen(fd,'wb') as f:
   f.write(b);f.flush();os.fsync(f.fileno())
 except BaseException:
  raise
 s=p.stat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o400
 assert p.read_bytes()==b
 return {'path':str(p),'bytes':len(b),'sha256':sha(b),'version':version(s),'mode':stat.S_IMODE(s.st_mode)}
def dump(v):
 return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
OUT.mkdir(mode=0o700,parents=False,exist_ok=False)
index=[]
for name,source,size,digest,pinned_version in SOURCES:
 directory=OUT/name;directory.mkdir(mode=0o700)
 fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
 parts=[]; h=hashlib.sha256();n=0
 with os.fdopen(fd,'rb') as f:
  before=os.fstat(f.fileno())
  assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
  assert version(before)==pinned_version and before.st_size==size
  while True:
   b=f.read(48000)
   if not b:break
   t=base64.b64encode(b)
   assert len(t)<=64000 and base64.b64decode(t,validate=True)==b
   p=directory/('%06d.b64'%len(parts))
   row=create(p,t)
   row.update(index=len(parts),offset=n,raw_bytes=len(b),raw_sha256=sha(b))
   parts.append(row);h.update(b);n+=len(b)
  assert identity(before)==identity(os.fstat(f.fileno()))==identity(os.stat(source,follow_symlinks=False))
 assert n==size and h.hexdigest()==digest
 h2=hashlib.sha256();n2=0
 for row in parts:
  p=Path(row['path']);s=p.stat();t=p.read_bytes()
  assert version(s)==row['version'] and len(t)==row['bytes'] and sha(t)==row['sha256']
  b=base64.b64decode(t,validate=True)
  assert len(b)==row['raw_bytes'] and sha(b)==row['raw_sha256']
  h2.update(b);n2+=len(b)
 assert n2==size and h2.hexdigest()==digest
 source_binding={'path':source,'bytes':size,'sha256':digest,'version':pinned_version,'mode':stat.S_IMODE(before.st_mode)}
 manifest={'schema':'heptatorch.generator131.immutable-transfer-parts.v1','source':source_binding,'encoding':'base64-independent-parts-no-newline','raw_part_bytes':48000,'parts':parts,'full_source_read_and_complete_part_readback':True}
 m=create(directory/'manifest.json',dump(manifest))
 index.append({'name':name,'source':source_binding,'manifest':m,'part_count':len(parts),'complete_transfer_bytes':sum(x['bytes'] for x in parts)})
report={'schema':'heptatorch.generator131.immutable-transfer-index.v1','status':'PASS_ALL_FIXED_SOURCES_AND_ALL_TRANSFER_PARTS_FULL_READBACK','sources':index,'no_native_or_Torch_executed':True,'original_files_unchanged':True,'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
record=create(OUT/'index.json',dump(report))
print(json.dumps({'status':report['status'],'index':record,'sources':len(index),'parts':sum(x['part_count'] for x in index),'original_bytes':sum(x['source']['bytes'] for x in index)},sort_keys=True),flush=True)
