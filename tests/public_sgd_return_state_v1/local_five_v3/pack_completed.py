#!/usr/bin/env python3
"""Preserve completed public-state migration records; never run product code."""
import base64,hashlib,json,lzma,os,stat,tarfile,time
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch_native_public_state_migration_v2')
OUT=ROOT/'delivery-v3'
DIRS=['repository','case5-bounded-native-v1','case5-bounded-receipt-v1','pure-case1-v1','pure-case2-v1','pure-case3-v1','pure-case4-v1','pure-case5-v1','pure-batch2-to5-v1','actual-torch-isclose-v1','actual-torch-supervisor-v1','default-derived-v1','default-v2','stream-validation-v1','original-official-five']
EXTRA=['execution-sdk-capsule.json','restoration-report.json','restored-source-pins.json']
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
def meta(s):return {'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode),'nlink':s.st_nlink,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns}
def file_info(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1,p
 h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(a.st_size).encode()+b'\0');n=0
 with p.open('rb') as f:
  assert meta(os.fstat(f.fileno()))==meta(a)
  while True:
   b=f.read(1048576)
   if not b:break
   n+=len(b);h.update(b);g.update(b)
  assert meta(os.fstat(f.fileno()))==meta(a)
 assert n==a.st_size and meta(p.lstat())==meta(a)
 return dict(meta(a),sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
def put(p,raw):
 with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw
def main():
 started=time.monotonic();assert ROOT.resolve(strict=True)==ROOT
 OUT.mkdir(exist_ok=False);paths=[]
 for name in DIRS:
  d=ROOT/name;assert d.is_dir() and not d.is_symlink()
  for p in sorted(d.rglob('*')):
   s=p.lstat()
   if stat.S_ISDIR(s.st_mode):continue
   assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,p
   paths.append(p)
 paths += [ROOT/x for x in EXTRA]
 paths += sorted(ROOT.glob('*.py'))
 assert len(paths)==len(set(paths));paths=sorted(paths,key=lambda p:p.relative_to(ROOT).as_posix())
 rows=[dict(path=p.relative_to(ROOT).as_posix(),**file_info(p)) for p in paths]
 refs=[]
 for i in range(1,6):
  q=json.loads((ROOT/f'pure-case{i}-v1/report.json').read_text())
  assert q['status']=='PASS_BOUNDED_COMPLETE_MIGRATION_PURE_ONE_ORIGINAL_SCHEDULE'
  assert q['Version_exceptions_allowed']==0 and q['final_eight_tables_reclaimed']
  refs.append({k:q[k] for k in ('index','case','steps','frames','full_Owner_captures','rollback_bytes','case_report')})
 numeric=json.loads((ROOT/'actual-torch-isclose-v1/report.json').read_text())
 assert (numeric['cases'],numeric['steps'],numeric['numeric_queries'],numeric['numeric_values'],numeric['failed_queries'])==(5,288,3736,10632,0)
 assert numeric['Version_exceptions_allowed']==0 and not numeric['qualification']
 manifest={'schema':'heptatorch.public-state-migration.completed-local-records-v3','files':rows,
  'counts':{'files':len(rows),'bytes':sum(x['bytes'] for x in rows),'steps':sum(x['steps'] for x in refs),'frames':sum(x['frames'] for x in refs),'whole_Owner':sum(x['full_Owner_captures'] for x in refs)},
  'original_first_four_and_fifth_failure_master':'9efd54e751e2f593e2aba4fdeff5f8174140dbf9',
  'original2032_manifest':'eb4c54b4fc963f9200370f1e065d9fc71d234ea5','five_pure_rows':refs,
  'actual_Torch_numeric_report':file_info(ROOT/'actual-torch-isclose-v1/report.json'),
  'boundaries':{'four64_native_reexecuted':False,'new32_native_executed':True,'five_complete_pure_executed':True,
   'fixed_wheel_Torch_isclose_executed':True,'reference_schedules_reexecuted':False,'original_private_eleven_qualified':False,
   'default_three_consumer_status':'SOURCE_DERIVATION_ONLY_NOT_FORMAL_ADAPTER_INTEGRATED_OR_EXECUTED',
   'historical_wire25_283_gap':'PRESERVED_DIFFERENT_API','Version_exceptions':0,
   'metadata':'Recorded physical original input identity, not a claim that an eventual extraction recreates inode/time.'}}
 put(OUT/'manifest.json',enc(manifest))
 archive=OUT/'completed-migration.tar.xz'
 with archive.open('xb') as raw:
  with lzma.LZMAFile(raw,'w',preset=3) as compressed:
   with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as tar:
    for p,r in zip(paths,rows):
     assert meta(p.lstat())=={k:r[k] for k in meta(p.lstat())}
     t=tarfile.TarInfo(r['path']);t.size=r['bytes'];t.mode=r['mode'];t.mtime=r['mtime_ns']//1000000000;t.uid=t.gid=0
     t.pax_headers={'hepta.mtime_ns':str(r['mtime_ns']),'hepta.ctime_ns':str(r['ctime_ns'])}
     with p.open('rb') as f:tar.addfile(t,f)
  raw.flush();os.fsync(raw.fileno())
 # Independently consume every member body from the finished compressed archive.
 got=[];want={r['path']:r for r in rows}
 with lzma.open(archive,'rb') as compressed:
  with tarfile.open(fileobj=compressed,mode='r|') as tar:
   for t in tar:
    assert t.isfile() and t.name in want and t.name not in got
    r=want[t.name];assert (t.size,t.mode)==(r['bytes'],r['mode'])
    assert t.pax_headers.get('hepta.mtime_ns')==str(r['mtime_ns'])
    assert t.pax_headers.get('hepta.ctime_ns')==str(r['ctime_ns'])
    f=tar.extractfile(t);h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(t.size).encode()+b'\0');n=0
    while True:
     b=f.read(1048576)
     if not b:break
     h.update(b);g.update(b);n+=len(b)
    assert (n,h.hexdigest(),g.hexdigest())==(r['bytes'],r['sha256'],r['git_blob_sha1'])
    got.append(t.name)
 assert got==[r['path'] for r in rows]
 for p,r in zip(paths,rows):assert file_info(p)=={k:r[k] for k in r if k!='path'},p
 archive_info=file_info(archive);carriers=OUT/'carriers';carriers.mkdir();parts=[];offset=0
 with archive.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   entry={'schema':'heptatorch.lossless-archive-carrier.v1','archive':archive_info,'offset':offset,'part':pin(b),'base64':base64.b64encode(b).decode()}
   p=carriers/f'{len(parts):03}.json';body=enc(entry);put(p,body);parts.append({'path':str(p),'offset':offset,'part':pin(b),'carrier':pin(body)});offset+=len(b)
 assert offset==archive_info['bytes']
 plan={'schema':'heptatorch.public-state-migration.local-archive-plan.v3','manifest':file_info(OUT/'manifest.json'),'archive':archive_info,'parts':parts,'full_tar_members_verified':len(got),'all_original_files_rechecked':len(rows),'counts':manifest['counts'],'elapsed_seconds':time.monotonic()-started,'products_executed':False}
 put(OUT/'plan.json',enc(plan));print(json.dumps(plan,sort_keys=True))
if __name__=='__main__':main()
