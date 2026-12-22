"""Verify saved DAG cold/ELF evidence; optional local artifact revalidation."""
import argparse,contextlib,hashlib,io,json,os,stat,sys
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def norm(x):
 if isinstance(x.get('structuredContent'),dict):return x['structuredContent']
 for item in x.get('content',[]):
  if item.get('type')=='text':
   try:return json.loads(item['text'])
   except json.JSONDecodeError:pass
 raise AssertionError('missing original JSON response')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--sdk-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
 for option in('parent-native','cold1-native','cold2-native'):ap.add_argument('--'+option,type=Path)
 a=ap.parse_args();assert not a.output.exists();local=(a.parent_native,a.cold1_native,a.cold2_native);assert all(local)or not any(local)
 package=Path(__file__).resolve().parent;idx=json.loads((package/'sdk-index.json').read_bytes());seen={}
 def read(path,w=None):
  s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  ph={k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')};b=path.read_bytes();assert ph=={k:str(getattr(path.lstat(),k))for k in ph}
  if w:assert pin(b)=={k:w[k]for k in('bytes','sha256')},str(path)
  row=dict(pin(b),physical=ph)
  if str(path)in seen:assert seen[str(path)]==row
  else:seen[str(path)]=row
  return b
 def obj(rel):return json.loads(read(a.sdk_root/rel))
 for row in idx['files']:read(a.sdk_root/row['path'],row)
 def control(request,start_raw,status_raw,read_raw):
  st=norm(start_raw);s=norm(status_raw);r=norm(read_raw)
  assert request['idempotency_key']==st['job']['idempotency_key']and request['executable']==st['job']['executable']and request['args']==st['job']['args']
  assert st['job']['id']==s['job_id']==r['job_id']and s['state']=='succeeded'and s['exit_code']==0
  assert s['terminal_publication_confirmed']and s['output_complete']and s['output_durable']and not s['timed_out']and not s['automatic_retry']
  streams={}
  for label in('stdout','stderr'):
   q=r[label];b=bytes.fromhex(q['bytes_hex']);assert q['offset']==0 and q['next_offset']==len(b)and q['eof']and b.decode()==q['text']
   assert s['log_bytes'][label]['seen']==s['log_bytes'][label]['stored']==len(b)and s['log_synced'][label]and not s['log_truncated'][label]
   streams[label]=pin(b)
  assert streams['stderr']['bytes']==0
  return {'job_id':s['job_id'],'exit_code':0,'authoritative_terminal':True,'output_complete':True,'output_durable':True,'stdout_EOF':True,'stderr_EOF':True,**streams}
 controls=[]
 for row in obj('verification-v1/cold-original-sdk.json'):controls.append(control(row['request'],row['start_raw'],row['status_raw'],row['read_raw']))
 p='outer-control-receipt-v1/records/dag_r39_verify_'
 controls.append(control(obj(p+'request.json'),obj(p+'start_raw.json'),obj(p+'status_raw.json'),obj(p+'read_attempt2_raw.json')))
 error=obj(p+'read_attempt1_raw.json');assert error['isError']and any('deadline expired' in x.get('text','')for x in error['content'])
 summary=obj('verification-v1/report.json');pair=obj('verification-v1/two-cold-products.json');census=obj('verification-v1/census/actual/report.json')
 assert summary['status']=='PASS_TWO_COLD_AND_ACTUAL_ELF_ONLY'and summary['core_functions']==3878 and summary['units']==34
 assert summary['candidate_external_relocations']==32626 and summary['parent_external_relocations']==32643 and summary['remaining']==142
 assert census['status']=='PASS_EXACT_BUILD_OBJECTS'and census['external_delta']==-17
 assert census['builds']['parent']['undefined_symbol_relocations']==32643 and census['builds']['candidate']['undefined_symbol_relocations']==32626
 assert pair['status']=='PASS_TWO_COLD_EXACT'and len(pair['objects'])==34 and len(pair['limits'])==14 and pair['object_reuse']is False
 for name in('cold-v1','cold-v2'):
  b=obj(name+'/native/build.json');assert b['functions']==b['complete_core_bodies_matched']==3878 and b['limits']==pair['limits']and b['objects_reused']is False
  assert len(b['units'])==34 and len(b['processes'])==35 and all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr_bytes']==0 for x in b['processes'])
  assert b['native_sha256']==summary['native_image']['sha256']and b['source_sha256']==summary['runtime']['sha256']
 a.output.mkdir(parents=True,exist_ok=False);recomputed=None
 if all(local):
  for native in(a.cold1_native,a.cold2_native):
   for u in pair['objects']:read(native/(u['name']+'.o'),u)
   for name,w in pair['products'].items():read(native/name,w)
  assert pin(read(a.parent_native/'heptatorch'))['sha256']==census['builds']['parent']['native_sha256']
  source=read(a.sdk_root/'verification-v1/census/current.py').decode();capture=io.StringIO();previous=sys.stdin
  sys.stdin=io.StringIO(json.dumps({'root':str(a.output/'actual-elf'),'builds':{'parent':str(a.parent_native),'candidate':str(a.cold1_native)}}))
  try:
   with contextlib.redirect_stdout(capture):exec(compile(source,'saved-exact-ELF-parser','exec'),{'__name__':'__main__'})
  finally:sys.stdin=previous
  recomputed=json.loads((a.output/'actual-elf/report.json').read_bytes())
  assert recomputed['builds']['parent']['undefined_symbol_relocations']==32643 and recomputed['builds']['candidate']['undefined_symbol_relocations']==32626 and recomputed['external_delta']==-17
 for path in list(seen):read(Path(path))
 report={'status':'PASS_SAVED_SDK_AND_EXACT_COLD_ARTIFACTS'if all(local)else'PASS_SAVED_SDK_ONLY','sdk_files':len(idx['files']),'control_jobs':controls,'failed_SSH_read_original_preserved':True,'both_cold_artifacts_revalidated':bool(all(local)),'actual_ELF_recomputed':recomputed is not None,'saved_parent_external':32643,'saved_candidate_external':32626,'saved_headroom':142,'all_input_bytes_and_current9_unchanged':True,'native_executed':False,'Torch_executed':False,'native_numerical_qualification_claimed':False,'default_changed':False,'all17_global_gates':'HOLD/open'}
 for name,value in [('report.json',report),('input-identities.json',seen)]:
  b=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
  with(a.output/name).open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
