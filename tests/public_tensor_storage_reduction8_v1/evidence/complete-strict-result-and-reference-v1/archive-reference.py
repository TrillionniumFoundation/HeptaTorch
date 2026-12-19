#!/usr/bin/env python3
"""Read only completed Storage8 source and reference files into an immutable archive."""
import gzip,hashlib,io,json,pathlib,stat,tarfile
ROOT=pathlib.Path('/tmp/HeptaTorch-public-storage-reduction8-reference-H-v1')
OUT=pathlib.Path('/tmp/HeptaTorch-public-storage-reduction8-complete-reference-readback-H-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),'ordinary captured original')
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k)for k in ('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')),'whole stable original')
 return b,stat.S_IMODE(a.st_mode)
OUT.mkdir(parents=True,exist_ok=False);records={};data={}
for p in sorted(ROOT.rglob('*')):
 if p.is_dir():continue
 n=p.relative_to(ROOT).as_posix();b,m=read(p);records[n]=dict(pin(b),mode=m);data[n]=b
need(pin(data['reference/report.json'])=={'bytes':26727,'sha256':'a46f5128745e3341c3158d6e8fb947befd7bfee3c68191de29624414bf772018'},'original complete successful outer')
need(pin(data['reference/actual-provenance/mse-storage-report.json'])=={'bytes':36977,'sha256':'38096257aff6910e343a87d80dbbf72a31a9a57a0ddfef46c71740b1290b8088'},'original complete actual8 data')
outer=json.loads(data['reference/report.json']);actual=json.loads(data['reference/actual-provenance/mse-storage-report.json'])
need(outer['status']=='PASS_FIXED_TORCH_MSE_STORAGE_AND_FULL_CUSTODY'and outer['cases']==8 and outer['snapshots']==24,'entire capture succeeded')
need(data['reference/complete-private-before.json']==data['reference/complete-private-after.json'],'all before/after original custody bytes equal')
need(pin(data['reference/complete-private-before.json'])=={'bytes':13179663,'sha256':'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'},'whole original17467/12567 custody')
source=json.loads(data['package/source-index.json'])
need(set(n.removeprefix('package/')for n in data if n.startswith('package/'))==set(source['files'])|{'source-index.json'},'all30 reference source members')
for n,w in source['files'].items():need(pin(data['package/'+n])==w,'whole source remains original')
need(len(actual['rows'])==8 and all(x['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and x['snapshot_count']==3 for x in actual['rows']),'all actual original observations')
manifest={'schema':'heptatorch.storage8.complete-reference-originals.v1','files':records,'outer':pin(data['reference/report.json']),'data':pin(data['reference/actual-provenance/mse-storage-report.json']),'cases':8,'snapshots':24,'before_after_full_bytes_equal':True,'Torch_executed_by_archiver':False,'native_executed':False}
mb=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as t:
 for name,b,m in [('archive-manifest.json',mb,0o644)]+[(n,data[n],records[n]['mode'])for n in sorted(records)]:
  info=tarfile.TarInfo(name);info.size=len(b);info.mode=m;info.uid=info.gid=0;info.mtime=0;t.addfile(info,io.BytesIO(b))
whole=stream.getvalue();compressed=gzip.compress(whole,compresslevel=9,mtime=0)
for n,b in [('complete-reference.tar.gz',compressed),('archive-manifest.json',mb)]:
 with (OUT/n).open('xb')as f:f.write(b)
 (OUT/n).chmod(0o644);need((OUT/n).read_bytes()==b,'complete new artifact readback')
for n,w in records.items():
 b,m=read(ROOT/n);need(pin(b)=={k:w[k]for k in ('bytes','sha256')}and m==w['mode'],'every original file unchanged')
report={'status':'PASS_COMPLETE_STORAGE8_REFERENCE_ARCHIVE','files':len(records),'members':len(records)+1,'archive':pin(compressed),'tar':pin(whole),'manifest':pin(mb),'outer':manifest['outer'],'data':manifest['data'],'cases':8,'snapshots':24,'all_originals_unchanged':True,'full_before_after_equal':True,'Torch_executed':False,'native_executed':False,'Owner_capture_executed':False}
with (OUT/'report.json').open('x')as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(report),flush=True)
