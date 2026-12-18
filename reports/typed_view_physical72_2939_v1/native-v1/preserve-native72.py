#!/usr/bin/env python3
"""Preserve completed Half reference and two-dtype nonempty native originals without executing them."""
import gzip,hashlib,json,os,stat,sys,traceback,zipfile
from pathlib import Path
OUT=Path('/tmp/heptatorch-typed-physical72-complete-originals-c10d-v1')
NATIVE=Path('/tmp/heptatorch-typed-physical72-native-c10d-v1')
REFERENCE=Path('/tmp/heptatorch-f16-physical-div36-c10d-v1')
JOBS=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')
BINDER=Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v3/repository/tests/typed_view_public_state2939_v1/binding.py')
JOB_IDS=('1a286d7abca-774e-3e4c','1a286e65ef7-774e-3ef6','1a286e6c154-774e-3efb')
JOB_FILES=('request.json','launch.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log')
NATIVE_SHA='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'
BINDING_SHA='c4ba4a1614427d79a666483bb8ef31cf712f869966882639de96d9cc7826b5de'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 with path.open('xb')as f:f.write(raw)
def identity(path):
 need(path.resolve(strict=True)==path,'canonical input '+str(path));before=path.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'one regular nonlinked file '+str(path))
 raw=path.read_bytes();after=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 need(all(getattr(before,k)==getattr(after,k)for k in fields),'stable entire input')
 return dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical={k:getattr(before,k)for k in fields}),raw
def inventory():
 files={}
 for label,root in (('native',NATIVE),('reference',REFERENCE)):
  need(root.resolve(strict=True)==root and root.is_dir()and not root.is_symlink(),'one canonical complete root')
  for path in sorted(root.rglob('*')):
   need(not path.is_symlink(),'no linked archive entry')
   if path.is_dir():continue
   files[label+'/'+path.relative_to(root).as_posix()]=path
 for job in JOB_IDS:
  for name in JOB_FILES:files['jobs/'+job+'/'+name]=JOBS/job/name
 for name,path in (
  ('external/reference-producer.py',Path('/tmp/heptatorch-f16-physical-div36-c10d-v1.py')),
  ('external/deployment.py',Path('/tmp/heptatorch-typed-physical72-deploy-c10d-v1.py')),
  ('external/source-capsule.zip',Path('/tmp/heptatorch-typed-physical72-capsule-c10d-v1.zip')),
  ('external/complete-cold-binder.py',BINDER),('preserver.py',Path(__file__).resolve())):files[name]=path
 return files
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated flags')
 need(not OUT.exists(),'fresh preservation root');OUT.mkdir()
 result=dict(schema='heptatorch.typed-physical72-complete-originals.v1',status='FAIL',numerical_reexecution=False,full_pytorch_rewrite_complete=False,includes_complete_cold_build=False)
 try:
  records={};files=inventory()
  for name,path in sorted(files.items()):records[name],_=identity(path)
  need(records['external/complete-cold-binder.py']['bytes']==9886 and records['external/complete-cold-binder.py']['sha256']=='5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90','exact complete original cold binder')
  for job in JOB_IDS:
   get=lambda name:json.loads(files['jobs/'+job+'/'+name].read_bytes())
   terminal=get('exit.json');witness=get('exit.witness.json');request=get('request.json');started=get('started.json')
   need(terminal['exit_code']==0 and not terminal['timed_out'] and not terminal['cancelled'] and terminal['output_complete']and terminal['output_durable'],'completed original job '+job)
   need(terminal['job_id']==witness['job_id']==request['job_id']==started['job_id']==job,'same complete original job identity')
   need(terminal['launch_nonce']==witness['launch_nonce']==request['launch_nonce']==started['launch_nonce'],'original terminal publication nonce')
   need(witness['exit_sha256']==records['jobs/'+job+'/exit.json']['sha256'],'whole original exit witness')
   for stream in ('stdout','stderr'):
    size=records['jobs/'+job+'/'+stream+'.log']['bytes'];need(terminal['log_synced'][stream]and not terminal['log_truncated'][stream]and terminal['log_errors'][stream]is None and terminal['log_bytes'][stream]['seen']==terminal['log_bytes'][stream]['stored']==size,'complete original stream EOF '+job)
   need(records['jobs/'+job+'/stderr.log']['bytes']==0,'original worker stderr empty')
  counts={};owner_count=0;owner_bytes=0
  for population,expected,frames,snapshots,report_sha in (
   ('full72',72,1584,4032,'2937d56ec3c40cc0d7bbb8a720938fbeb9b6bf784b2f970fa6f609d3c010fcb9'),):
   prefix='native/'+population+'/';wrapper=json.loads(files[prefix+'report.json'].read_bytes())
   actual=json.loads(files[prefix+'actual/report.json'].read_bytes());terminal=json.loads(files[prefix+'terminal.json'].read_bytes())
   need(wrapper['status']=='PASS_BOUND_'+population.upper()+'_NATIVE_REFERENCE_GATE'and wrapper['cases']==expected,'actual bound native verdict')
   need(actual['status']=='PASS_'+population.upper()+'_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE'and actual['cases']==actual['planned_cases']==len(actual['results'])==expected and actual['frames']==frames and actual['owner_snapshots']==snapshots and not actual['failures'],'complete actual finite population')
   need(records[prefix+'actual/report.json']['sha256']==report_sha,'whole actual report prior identity')
   need(wrapper['report']=={k:records[prefix+'actual/report.json'][k]for k in ('bytes','sha256')},'wrapper binds complete numerical report')
   need(wrapper['native']==actual['native']==dict(bytes=11128832,sha256=NATIVE_SHA),'same actual2939 ELF')
   need(terminal['exit_code']==0 and not terminal['timed_out']and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr']['bytes']==0,'actual observer EOF')
   for stream in ('stdout','stderr'):need(terminal[stream]=={k:records[prefix+stream][k]for k in ('bytes','sha256')},'full child streams bound')
   for phase in ('before','after'):
    need(records[prefix+'binding-'+phase+'.json']['sha256']==BINDING_SHA and records[prefix+'binding-'+phase+'.json']['bytes']==1051636,'complete actual cold binding unchanged')
   rows=json.loads(files[prefix+'actual/owner-snapshots.json'].read_bytes());need(len(rows)==snapshots,'every actual Owner observation retained')
   unique={}
   for row in rows:
    value={k:row[k]for k in ('bytes','sha256')};need(row['sha256']not in unique or unique[row['sha256']]==value,'one complete Owner identity');unique[row['sha256']]=value
   paths={name for name in files if name.startswith(prefix+'actual/owners/')}
   need(paths=={prefix+'actual/owners/'+key+'.bin.gz'for key in unique},'complete original Owner CAS population')
   for key,value in unique.items():
    raw=gzip.decompress(files[prefix+'actual/owners/'+key+'.bin.gz'].read_bytes());need(pin(raw)==value,'complete actual Owner CRC/EOF/payload');owner_bytes+=len(raw);owner_count+=1
   counts[population]=dict(cases=expected,backward_calls=expected,frames=frames,owner_snapshots=snapshots,unique_owner_payloads=len(unique),report=wrapper['report'])
  manifest=dict(schema='heptatorch.complete-original-files.v1',files=records,roots=dict(native=str(NATIVE),reference=str(REFERENCE),jobs=str(JOBS)),job_ids=list(JOB_IDS),finite_native=counts,cold_build=dict(path='/tmp/heptatorch-typed-view-public2939-cold-c10d-v3/cold-v1',native_sha256=NATIVE_SHA,source_sha256='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44',complete_originals_separately_preserved=True,archive_bytes=10698776,archive_sha256='30900297d49a16a7cdc0d5ae42742b9ec80474ea593acdbb518155fff75422d0'),scope='All completed Half36 reference and two-dtype72 native source-deployment/full files and eight original durable files for each of three jobs. The original BF16 failed36 report is copied intact into source/fixture/references and is still FAIL; only its actual observations are used. Cold-build originals are a separate archive; no numerical execution or wider qualification occurs here.')
  manifest_raw=enc(manifest);save(OUT/'manifest.json',manifest_raw)
  archive=OUT/'complete.zip'
  with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True)as z:
   z.writestr('manifest.json',manifest_raw)
   for name,path in sorted(files.items()):
    current,raw=identity(path);need(current==records[name],'whole original unchanged before archive write');info=zipfile.ZipInfo('files/'+name);info.external_attr=(stat.S_IFREG|records[name]['mode'])<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  with zipfile.ZipFile(archive)as z:
   need(set(z.namelist())=={'manifest.json',*('files/'+name for name in files)} and len(z.namelist())==len(files)+1,'complete ZIP member population without duplicates')
   need(z.read('manifest.json')==manifest_raw,'whole archived manifest')
   for name,record in records.items():
    info=z.getinfo('files/'+name);raw=z.read(info);need(pin(raw)=={k:record[k]for k in ('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==record['mode'],'complete archived member CRC, EOF, SHA, mode')
  need(inventory()==files,'complete original file population unchanged')
  for name,path in files.items():need(identity(path)[0]==records[name],'all original bytes and physical identities unchanged after preservation')
  report_raw=files['native/full72/actual/report.json'].read_bytes()
  save(OUT/'native-report.json.gz',gzip.compress(report_raw,compresslevel=9,mtime=0))
  save(OUT/'manifest.json.gz',gzip.compress(manifest_raw,compresslevel=9,mtime=0))
  archive_identity,_=identity(archive)
  result.update(status='PASS_COMPLETE_ORIGINAL_TYPED_PHYSICAL72_ARCHIVE_AND_MEMBER_READBACK',archive=archive_identity,archive_path=str(archive),manifest=pin(manifest_raw),files=len(files),total_original_bytes=sum(r['bytes']for r in records.values()),finite_native=counts,complete_owner_payloads_decoded=owner_count,complete_owner_payload_bytes=owner_bytes,original_inputs_unchanged=True,all_original_member_crc_eof_sha_mode_verified=True)
 except BaseException:result['error']=traceback.format_exc()
 save(OUT/'report.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if result['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
