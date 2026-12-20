import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
R=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/page-allocation-v1')
O=Path(__file__).resolve().parent
NS='tools/current_runtime/successor_admission/page_allocation_conditions_ng3951_v1'
P=O/'repository'/NS;P.mkdir(parents=True,exist_ok=False)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p
 b=p.read_bytes();assert phys(s)==phys(p.lstat());return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
members=[];objects={}
paths=[('root/'+p.relative_to(R).as_posix(),p)for p in sorted(R.rglob('*'))if p.is_file()]
paths.extend([('tool-observations.json',O/'tool-observations.json'),('packaging/pack.py',Path(__file__).resolve())])
for name,p in paths:
 b=read(p);row=dict(path=name,original_path=str(p),mode=p.stat().st_mode&511,physical_at_capture=phys(p.lstat()),**pin(b))
 members.append(row);objects.setdefault(row['sha256'],b)
qualified=json.loads(read(R/'development-compose-v2/report.json'))
assert qualified['phase']=='full'and qualified['status']=='PASS_CONDITIONAL_PAGE_ALLOCATION_AND_COMPLETE_CALLER_RANGE'
assert pin(read(R/'development-compose-v2/proof.json'))==qualified['proof']
assert pin(read(R/'development-compose-v2/controls/report.json'))==qualified['controls']
for p in (R/'development-compose-v2/executed-sources/source').glob('*.py'):assert read(p)==read(R/'source'/p.name)
index=dict(schema='heptatorch.complete-page-allocation-originals.v1',members=members,member_count=len(members),logical_bytes=sum(x['bytes']for x in members),unique_objects=len(objects),
 original_complete_proof=qualified['proof'],original_complete_controls=qualified['controls'],native_executed=False,source33_admitted=False)
indexraw=enc(index);buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w',format=tarfile.GNU_FORMAT)as t:
 for name,b in [('index.json',indexraw)]+[('objects/'+k,v)for k,v in sorted(objects.items())]:
  m=tarfile.TarInfo(name);m.size=len(b);m.mode=420;m.uid=m.gid=0;m.uname=m.gname='';m.mtime=0;t.addfile(m,io.BytesIO(b))
rawtar=buf.getvalue();compressed=lzma.compress(rawtar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3);parts=[]
for i,k in enumerate(range(0,len(compressed),48000)):
 raw=compressed[k:k+48000];text=base64.b64encode(raw)+b'\n';name='parts/%04d.b64'%i;save(P/name,text);parts.append(dict(path=name,encoded=pin(text),decoded=pin(raw)))
config=dict(schema='heptatorch.page-allocation-complete-container.v1',archive=pin(compressed),raw_tar=pin(rawtar),index=pin(indexraw),members=len(members),logical_bytes=index['logical_bytes'],unique_objects=len(objects),parts=parts)
save(P/'container.json',enc(config));save(O/'members-index.json',indexraw)
for p in sorted((R/'source').glob('*.py')):save(P/'source'/p.name,read(p))
for n in('PROOF.md','run.py','ssa-extension-inverse.json'):save(P/n,read(R/n))
save(P/'pack.py',read(Path(__file__).resolve()))
for name,p in paths:
 row=next(x for x in members if x['path']==name);assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and phys(p.lstat())==row['physical_at_capture']
result=dict(status='PASS_COMPLETE_PAGE_ALLOCATION_PACKET_CREATED',package=str(P),members=len(members),logical_bytes=index['logical_bytes'],unique_objects=len(objects),archive=pin(compressed),parts=len(parts),proof=qualified['proof'],controls=qualified['controls'])
save(O/'pack-result.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)

