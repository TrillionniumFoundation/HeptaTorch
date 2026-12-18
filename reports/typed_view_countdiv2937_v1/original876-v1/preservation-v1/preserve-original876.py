#!/usr/bin/env python3
"""Freeze every completed original876 input and raw result; no numeric execution or ref writes."""
import gzip,hashlib,json,lzma,os,shutil,signal,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path as P
ROOT=P('/tmp/heptatorch-view-countdiv2937-original876-preservation-c10d-v1')
RUN=P('/tmp/heptatorch-view-countdiv2937-original876-c10d-v1')
COLD=P('/tmp/heptatorch-view-countdiv2937-cold-c10d-v1')
BASIS=P('/tmp/heptatorch-readonly2929-original876-c10d-v2')
PACKAGE=P('/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1/package_evidence_v1.py')
NAME='HeptaTorch_ViewCountDiv2937_Original876_CompleteInputsColdAndRaw_v1'
SOURCE='99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
ELF='6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 p=P(p);a=p.stat();need(p.is_file()and not p.is_symlink(),'regular whole original file')
 with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 b=p.stat();fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink');need(all(getattr(a,k)==getattr(b,k)for k in fields),'stable original inode')
 return dict(bytes=a.st_size,sha256=d)
def save(p,v):
 with P(p).open('x')as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def exact(req):
 need(set(req)=={'native_start','native_terminal','native_streams'},'all three complete raw H observations')
 launch=json.loads(req['native_start']);terminal=json.loads(req['native_terminal']);streams=json.loads(req['native_streams'])
 need(launch['job']['id']==terminal['job_id']==streams['job_id']=='1a286bbf102-774e-3ce6','one original876 unique job')
 need(terminal['state']=='succeeded'and terminal['exit_code']==0 and not terminal['timed_out']and not terminal['cancelled']and terminal['output_complete']and terminal['output_durable']and terminal['terminal_publication_confirmed'],'authoritative original success')
 for name in ['stdout','stderr']:
  row=streams[name];b=bytes.fromhex(row['bytes_hex']);need(row['offset']==0 and row['next_offset']==row['size']==len(b)and row['eof']and row['text'].encode()==b,'entire exact process bytes')
  need(terminal['log_bytes'][name]['seen']==terminal['log_bytes'][name]['stored']==len(b)and terminal['log_synced'][name]and not terminal['log_truncated'][name]and terminal['log_errors'][name]is None,'all durable stream bytes')
 need(streams['stderr']['size']==0,'original clean stderr');return json.loads(streams['stdout']['text'])
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archive')
 req=json.load(sys.stdin);summary=exact(req)
 need(pin(PACKAGE)==dict(bytes=6541,sha256='38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598'),'entire unchanged archive producer')
 need(pin(COLD/'cold-v1/aggregate.hepta')==dict(bytes=9716085,sha256=SOURCE)and pin(COLD/'cold-v1/native/heptatorch')==dict(bytes=11128832,sha256=ELF),'same exact actual cold')
 q=json.loads((RUN/'actual-v1/qualification.json').read_bytes())
 need(q['status']=='PASS_ACTUAL2937_COMPLETE_ORIGINAL4_32_24_816'and q['total_native_cases']==876 and q['frames']==35892 and q['owner_observations']==130764 and q['source_sha256']==SOURCE and q['native_sha256']==ELF,'whole completed original876 result')
 need(summary=={k:q[k]for k in ['frames','native_sha256','owner_observations','source_sha256','status','total_native_cases']},'exact original process summary')
 need(q['all_original_numerical_Version_physical_storage_held_Owner_release_assertions_preserved']and q['every_unique_Owner_length_SHA256_gzip_CRC_EOF_verified']and q['complete_source_inverses_and_all55_object_binding_before_after']and not q['prior_numeric_qualification_transferred'],'all original gates and complete Owner readback')
 need([g['name']for g in q['groups']]==['original-four-active4','original32-and24','original816']and q['objects']==55 and q['native_build_processes']==56 and q['outer_inputs']==17 and q['outer_build_processes']==3,'full original group and actual artifact scope')
 for first,last in [('complete-build-before.json','complete-build-after.json'),('source-inputs-before.json','source-inputs-after.json'),('reference-inputs-before.json','reference-inputs-after.json'),('complete-original816-source-before.json','complete-original816-source-after.json')]:
  need(json.loads((RUN/'actual-v1'/first).read_bytes())==json.loads((RUN/'actual-v1'/last).read_bytes()),'all complete before and after records')
 need(shutil.disk_usage(ROOT.parent).free>=20*(1<<30),'unchanged desktop20GiB floor')
 ROOT.mkdir(mode=0o700,exist_ok=False);tree=ROOT/'tree';tree.mkdir();copies=[]
 groups=[(RUN,'complete-run'),(COLD,'actual-cold'),(BASIS/'original2848-basis','immutable2848-basis')]
 for source,label in groups:
  dstroot=tree/label;dstroot.mkdir()
  for p in sorted(source.rglob('*')):
   need(not p.is_symlink(),'no unaccounted source link');dst=dstroot/p.relative_to(source)
   if p.is_dir():dst.mkdir();shutil.copystat(p,dst);continue
   before=pin(p);shutil.copy2(p,dst)
   need(pin(p)==before==pin(dst)and stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(dst.stat().st_mode),'complete independent original copy and mode')
   need((p.stat().st_dev,p.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),'independent inode')
   copies.append(dict(source=str(p),copy=str(dst.relative_to(tree)),identity=before,mode=stat.S_IMODE(p.stat().st_mode)))
 source=BASIS/'original-manifest.jsonl.gz';dst=tree/'immutable2848-original-manifest.jsonl.gz';before=pin(source);shutil.copy2(source,dst);need(pin(source)==before==pin(dst),'entire original158 manifest')
 copies.append(dict(source=str(source),copy=str(dst.relative_to(tree)),identity=before,mode=stat.S_IMODE(source.stat().st_mode)))
 custody=tree/'preservation-custody';custody.mkdir()
 for name,raw in req.items():(custody/(name+'.json')).write_bytes(raw.encode())
 shutil.copy2(__file__,custody/'preserve-original876.py');shutil.copy2(PACKAGE,custody/'package_evidence_v1.py')
 save(custody/'complete-copy-census.json',dict(files=copies,all_original_inputs_unchanged=True,no_original_result_excluded=True))
 output=ROOT/(NAME+'.tar.gz');logs=ROOT/'archive-process';logs.mkdir();argv=['/usr/bin/python3','-I','-S','-B',str(PACKAGE),'--root',str(tree),'--output',str(output)]
 save(logs/'request.json',dict(argv=argv,timeout_seconds=1800));start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timeout=False
 try:stdout,stderr=p.communicate(timeout=1800)
 except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=20)
 (logs/'stdout').write_bytes(stdout);(logs/'stderr').write_bytes(stderr)
 terminal=dict(argv=argv,pid=p.pid,exit_code=p.returncode,timed_out=timeout,stdout_EOF=True,stderr_EOF=True,stdout=pin(logs/'stdout'),stderr=pin(logs/'stderr'),elapsed_seconds=time.monotonic()-start);save(logs/'terminal.json',terminal)
 need(not timeout and p.returncode==0 and not stderr,'whole archive producer succeeded')
 manifest=output.with_name(output.name+'.manifest.jsonl.gz');verification=output.with_name(output.name+'.verification.json');v=json.loads(verification.read_bytes())
 need(v['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and v['exclusions']==[]and v['all_original_paths_bytes_modes_and_links_retained']and v['full_gzip_crc_read']and v['original_inputs_unchanged']and not v['numerical_qualification_added_by_packaging'],'whole original archive verified')
 compressed=ROOT/(NAME+'.tar.xz');h=hashlib.sha256();n=0;gzip_identity=pin(output)
 with gzip.open(output,'rb')as src,lzma.open(compressed,'xb',preset=6)as dst:
  while block:=src.read(1<<20):dst.write(block);h.update(block);n+=len(block)
 plain=dict(bytes=n,sha256=h.hexdigest());h=hashlib.sha256();n=0
 with lzma.open(compressed,'rb')as f:
  while block:=f.read(1<<20):h.update(block);n+=len(block)
 need(plain==dict(bytes=n,sha256=h.hexdigest())and pin(output)==gzip_identity,'entire identical PAX tar and both compression EOF')
 conversion=ROOT/'archive-reencoding.json';save(conversion,dict(status='PASS_COMPLETE_SAME_TAR_BYTES_GZIP_TO_XZ',original_gzip=gzip_identity,tar=plain,xz=pin(compressed),runtime_file_bytes_modes_or_qualifications_changed=False))
 parts=[compressed,manifest,verification,conversion];partpins={p.name:pin(p)for p in parts};archive=ROOT/(NAME+'.zip')
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as z:
  for p in parts:z.write(p,arcname=p.name)
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==4 and set(z.namelist())==set(partpins),'four exact complete archive members')
  for row in z.infolist():
   with z.open(row)as f:d=hashlib.file_digest(f,'sha256').hexdigest()
   need(partpins[row.filename]==dict(bytes=row.file_size,sha256=d),'whole ZIP CRC SHA EOF')
 need(all(pin(row['source'])==row['identity']==pin(tree/row['copy'])for row in copies),'every original and copied file still unchanged')
 result=dict(status='PASS_COMPLETE2937_ORIGINAL876_ARCHIVE_ONLY',archive=dict(path=str(archive),**pin(archive)),members=partpins,tar=plain,verification=v,copies=len(copies),original_qualification=pin(RUN/'actual-v1/qualification.json'),original_cases=876,original_frames=35892,original_owner_observations=130764,native_or_Torch_reexecuted=False,Library_saved=False)
 save(ROOT/'report.json',result);print(json.dumps({k:result[k]for k in ['status','archive','copies','original_cases','Library_saved']},sort_keys=True),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  if ROOT.exists():save(ROOT/'failure.json',dict(status='FAIL_ARCHIVE_ORIGINALS_RETAINED',traceback=traceback.format_exc()))
  raise
