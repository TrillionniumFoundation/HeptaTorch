import base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
R=Path('/tmp/heptatorch_combined_scatter2393_source_cold_ci_v1')
OUT=R/'source-only-archive-v1'
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p);a=p.lstat()
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,'canonical regular single-link source '+str(p))
 with p.open('rb') as f:
  need(sig(os.fstat(f.fileno()))==sig(a),'exact source descriptor')
  raw=f.read()
  need(sig(os.fstat(f.fileno()))==sig(a),'stable source descriptor')
 need(sig(p.lstat())==sig(a) and len(raw)==a.st_size,'stable whole source')
 return raw,dict(pin=pin(raw),physical=sig(a),mode=stat.S_IMODE(a.st_mode))
def save(p,raw):
 with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==raw,'whole saved readback')
 return pin(raw)
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
OUT.mkdir()
actual=R/'source-only-preflight-v1'
report=json.loads(read(actual/'report.json')[0])
need(report['status']=='PASS_COMBINED_SCATTER2393_CI_SOURCE_ONLY' and report['source_only'] is True and report['all_inputs_unchanged'],'original actual SOURCE-only pass')
need(not (actual/'task/own-cold-v1').exists() and not (actual/'tool-recovery').exists(),'no cold or tool recovery')
for category,root in [('inputs_before',R/'repository'),('materialized_before',actual/'task')]:
 for name,expected in report[category].items():
  _,got=read(root/name)
  need({k:got[k]for k in ('pin','physical')}==expected,'original complete '+category+' '+name)
need(report['inputs_before']==report['inputs_after'] and report['materialized_before']==report['materialized_after'],'unchanged original input observations')
source=actual/'task/source-actual-v1'
source_raw,source_record=read(source/'report.json')
need(source_record['pin']==report['new_SOURCE_report']['pin'] and source_record['physical']==report['new_SOURCE_report']['physical'],'exact original fresh SOURCE report')
source_report=json.loads(source_raw)
need(source_report['status']=='PASS_SOURCE_ONLY' and len(source_report['inputs'])==26 and len(source_report['outputs'])==53,'original26/53 SOURCE census')
found=set()
for p in source.rglob('*'):
 info=p.lstat()
 if stat.S_ISDIR(info.st_mode):continue
 need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,'ordinary SOURCE output census')
 found.add(str(p.relative_to(source)))
need(found==set(source_report['outputs'])|{'report.json'},'complete54 original SOURCE outputs')
for name,expected in source_report['outputs'].items():
 _,got=read(source/name)
 need(got['pin']=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')} and got['physical']==expected['physical'],'all SOURCE output bytes and physical identity '+name)
selections={}
def one(label,p):
 label=str(PurePosixPath(label))
 need(not label.startswith('/') and '..' not in PurePosixPath(label).parts and label not in selections,'exact unique relative archive member')
 selections[label]=p
def subtree(label,p):
 for f in sorted(p.rglob('*')):
  s=f.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'only regular archived originals')
  one(label+'/'+str(f.relative_to(p)),f)
for rel in ['source-only-preflight-v1/task/source-actual-v1','source-only-preflight-v1/processes','source-only-supervision-v1','static-preflight-v1','template']:
 subtree(rel,R/rel)
for rel in ['source-only-preflight-v1/report.json','source-only-preflight-v1/materialization.json','controller-whole-inverse.json','workflow-whole-inverse.json','authored/run-source-only-preflight.py']:
 one(rel,R/rel)
for rel in ['tools/ci/combined_scatter2393_source_cold_v1/run.py','tools/ci/combined_scatter2393_source_cold_v1/README.md','tools/ci/combined_scatter2393_source_cold_v1/source-lock.json','.github/workflows/combined-scatter2393-source-cold.yml']:
 one('repository/'+rel,R/'repository'/rel)
members={}
raws={}
for name,p in sorted(selections.items()):
 raw,row=read(p);raws[name]=raw
 members[name]=dict(source_path=str(p),**row)
membermap=dict(schema='heptatorch.combined-scatter2393.ci-preflight-original-membermap.v1',
 members=members,files=len(members),bytes=sum(r['pin']['bytes']for r in members.values()),
 only_fresh_SOURCE_outputs_and_original_preflight_observations=True,
 materialized_static_source_inputs_are_complete_in_fixed_dependency_pins=True,
 physical_observations_preserved_without_rewriting=True,
 newSOURCE_outputs=54,original_processes_replayed=False)
map_pin=save(OUT/'membermap.json',encode(membermap))
tar_path=OUT/'original-source-preflight.tar'
with tarfile.open(tar_path,'w',format=tarfile.PAX_FORMAT) as tar:
 for name,row in members.items():
  info=tarfile.TarInfo(name);info.size=len(raws[name]);info.mode=row['mode'];info.mtime=0
  tar.addfile(info,io.BytesIO(raws[name]))
tar_raw,tar_row=read(tar_path)
with tarfile.open(fileobj=io.BytesIO(tar_raw),mode='r:') as tar:
 rows=tar.getmembers()
 need(len(rows)==len(members) and {r.name for r in rows}==set(members),'whole tar census')
 for row in rows:
  need(row.isfile() and row.mode==members[row.name]['mode'],'exact ordinary tar mode')
  need(pin(tar.extractfile(row).read())==members[row.name]['pin'],'every whole tar member')
buffer=io.BytesIO()
with gzip.GzipFile(fileobj=buffer,mode='wb',filename='',mtime=0,compresslevel=9) as stream:stream.write(tar_raw)
gzip_raw=buffer.getvalue()
gzip_pin=save(OUT/'original-source-preflight.tar.gz',gzip_raw)
need(gzip.decompress(gzip_raw)==tar_raw,'full gzip inverse')
carriers=[]
for i,start in enumerate(range(0,len(gzip_raw),900000),1):
 raw=base64.b64encode(gzip_raw[start:start+900000])+b'\n'
 name='carrier-%03d.b64'%i
 carriers.append(dict(name=name,pin=save(OUT/name,raw),decoded_bytes=len(gzip_raw[start:start+900000])))
rebuilt=b''.join(base64.b64decode(read(OUT/c['name'])[0],validate=False)for c in carriers)
need(rebuilt==gzip_raw,'all complete carrier inverses')
for name,p in selections.items():
 raw,row=read(p)
 need(row=={k:members[name][k]for k in ('pin','physical','mode')} and raw==raws[name],'all original source bytes and physical observations unchanged')
manifest=dict(schema='heptatorch.combined-scatter2393.ci-source-preflight-archive.v1',
 status='PASS_ALL_ORIGINAL_SOURCE_PREFLIGHT_BYTES_AND_INVERSES',
 files=len(members),bytes=membermap['bytes'],membermap=map_pin,tar=pin(tar_raw),gzip=gzip_pin,carriers=carriers,
 source_only_report=pin(read(actual/'report.json')[0]),actual_SOURCE_report=pin(source_raw),
 all54_SOURCE_outputs_preserved=True,all33_materialized_inputs_rechecked=True,all44_checkout_inputs_rechecked=True,
 all_original_bytes_unchanged=True,all_original_physical_observations_unchanged=True,
 all_carriers_inverse=True,all_tar_members_checked=True,
 cold_executed=False,native_executed=False,Torch_executed=False,full_CI_execution=None)
manifest_pin=save(OUT/'manifest.json',encode(manifest))
print(json.dumps(dict(status=manifest['status'],files=manifest['files'],bytes=manifest['bytes'],manifest=manifest_pin,membermap=map_pin,tar=manifest['tar'],gzip=gzip_pin,carriers=len(carriers)),sort_keys=True))
