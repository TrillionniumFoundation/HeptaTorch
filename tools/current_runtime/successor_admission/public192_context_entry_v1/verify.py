"""Verify complete public192 context-fix observations; no native/source33 execution."""
import argparse,ast,base64,hashlib,importlib.util,json,lzma,os,pathlib,shutil,stat,subprocess,sys,tarfile,time
def sha(b):return hashlib.sha256(b).hexdigest()
def phys(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def need(x,m):
 if not x:raise ValueError(m)
def load_json(p):return json.loads(p.read_bytes())
def save(p,v):
 with p.open('x') as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def relative(name):
 p=pathlib.PurePosixPath(name);need(not p.is_absolute() and p.parts and '..' not in p.parts and str(p)==name and '\\' not in name,'safe exact relative file');return p
def semantic(report):
 rows=[]
 for r in report['results']:
  s=r['stage'];rows.append({'version':r['version'],'case':r['case'],'events':r['events'],'status':s['status'],'result_type':s.get('result_type'),'return_value_serialized':s.get('return_value_serialized'),'error_last_line':s.get('traceback','').strip().splitlines()[-1] if s.get('traceback') else None,'interpreter_state_restored':r['interpreter_state_restored'],'legacy_stage_status_is_not_admission':r['legacy_stage_status_is_not_admission']})
 return {'status':report['status'],'executed_callbacks':report['executed_callbacks'],'cases':report['cases'],'results':rows,'original_stage_unchanged':report['original_stage_unchanged'],'original_numeric_assertions_unchanged':report['original_numeric_assertions_unchanged'],'source33_qualified':report['source33_qualified'],'original35_qualified':report['original35_qualified'],'native_executed':report['native_executed'],'Torch_executed':report['Torch_executed']}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--restore',action='store_true');p.add_argument('--replay-controls',action='store_true');a=p.parse_args()
 started=time.monotonic();root=pathlib.Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);manifest=load_json(root/'publication-manifest.json');physical={}
 for row in manifest['members']:
  path=root.joinpath(*relative(row['path']).parts);s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'one regular public input')
  raw=path.read_bytes();need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'complete public member '+row['path']);physical[row['path']]=phys(path)
 index=load_json(root/'original-index.json');compressed=out/'complete-originals.tar.xz';h=hashlib.sha256();total=0
 with compressed.open('xb') as f:
  for row in index['archive']['parts']:
   b=(root/row['path']).read_bytes();need(len(b)==row['encoded_bytes'] and sha(b)==row['encoded_sha256'],'encoded part')
   raw=base64.b64decode(b,validate=False);need(base64.b64encode(raw)+b'\n'==b,'canonical complete Base64 part')
   need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'decoded complete part');f.write(raw);h.update(raw);total+=len(raw)
 need(total==index['archive']['bytes'] and h.hexdigest()==index['archive']['sha256'],'complete archive')
 decoder=lzma.LZMADecompressor();tar=out/'complete-originals.tar';tarh=hashlib.sha256();tarsize=0
 with compressed.open('rb') as f,tar.open('xb') as g:
  while True:
   chunk=f.read(65536)
   if not chunk:break
   need(not decoder.eof,'no concatenated/trailing XZ');data=decoder.decompress(chunk);g.write(data);tarh.update(data);tarsize+=len(data)
  need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,'one complete CRC64 XZ stream')
 need(tarsize==index['tar']['bytes'] and tarh.hexdigest()==index['tar']['sha256'],'whole tar identity')
 expected={r['path']:r for r in index['members']};need(len(expected)==len(index['members']),'unique members');seen={};end=0;work=out/'work'
 if a.restore or a.replay_controls:work.mkdir()
 with tarfile.open(tar,mode='r:') as tf:
  for m in tf:
   relative(m.name);need(m.isfile() and not m.islnk() and not m.issym() and m.name in expected and m.name not in seen,'exact regular archive member')
   row=expected[m.name];need(m.size==row['bytes'] and m.mode==row['mode'],'original extent and mode')
   b=tf.extractfile(m).read();need(len(b)==m.size and sha(b)==row['sha256'],'complete member bytes');seen[m.name]=row;end=max(end,m.offset_data+((m.size+511)//512)*512)
   if a.restore or a.replay_controls:
    q=work.joinpath(*relative(m.name).parts);q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb') as f:f.write(b)
    q.chmod(row['mode']);need(q.read_bytes()==b and stat.S_IMODE(q.stat().st_mode)==row['mode'],'restored member')
 need(set(seen)==set(expected) and sum(r['bytes'] for r in seen.values())==index['logical_bytes'],'whole member set')
 with tar.open('rb') as f:f.seek(end);tail=f.read()
 need(len(tail)>=1024 and not any(tail) and tarsize%10240==0,'exact tar zero footer')
 mapped=0
 for old,row in index['observed_inputs'].items():
  member='actual-v1/'+row['cas'];need(member in seen and seen[member]['bytes']==row['bytes'] and seen[member]['sha256']==row['sha256'],'complete observed input mapping')
  need(old.startswith('/') and isinstance(row['mode'],int) and 0<=row['mode']<=511,'original absolute path and mode')
  if a.restore:
   q=out/'observed-inputs'/old.lstrip('/');relative(old.lstrip('/'));q.parent.mkdir(parents=True,exist_ok=True)
   with q.open('xb') as f:f.write((work/member).read_bytes())
   q.chmod(row['mode']);need(q.stat().st_size==row['bytes'] and sha(q.read_bytes())==row['sha256'] and stat.S_IMODE(q.stat().st_mode)==row['mode'],'restored observed input')
  mapped+=1
 before=(root/'source/before.py').read_bytes();after=(root/'source/after.py').read_bytes()
 spec=importlib.util.spec_from_file_location('public192_exact_public_applier',root/'source/apply.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 need(module.apply(before)==after and module.inverse(after)==before,'whole source forward/inverse')
 replay=None
 if a.replay_controls:
  rp=out/'control-replay';(rp/'source').mkdir(parents=True)
  for name in ['before.py','after.py','controls.py']:(rp/'source'/name).write_bytes((root/'source'/name).read_bytes())
  run=subprocess.run([sys.executable,'-I','-S','-B',str(rp/'source/controls.py')],capture_output=True,timeout=1200)
  (out/'controls.stdout').write_bytes(run.stdout);(out/'controls.stderr').write_bytes(run.stderr)
  need(run.returncode==0 and run.stderr==b'','complete new control process')
  fresh=load_json(rp/'controls-v1/report.json');original=load_json(work/'controls-v1/report.json')
  oldsemantic,newsemantic=semantic(original),semantic(fresh);need(oldsemantic==newsemantic,'whole stated semantic controls')
  save(out/'original-control-semantics.json',oldsemantic);save(out/'fresh-control-semantics.json',newsemantic)
  replay={'exit_code':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr),'semantic_equal':True,'raw_tracebacks_and_times_not_claimed_equal':True}
 for name,identity in physical.items():need(phys(root/name)==identity and sha((root/name).read_bytes())==next(r['sha256'] for r in manifest['members'] if r['path']==name),'public inputs unchanged')
 restored={}
 if a.restore or a.replay_controls:
  for q in sorted(work.rglob('*')):
   if q.is_file():restored[str(q.relative_to(work))]={'physical':phys(q),'sha256':sha(q.read_bytes()),'bytes':q.stat().st_size,'mode':stat.S_IMODE(q.stat().st_mode)}
 save(out/'restored-physical-identities.json',restored)
 report={'status':'PASS_COMPLETE_PUBLIC192_CONTEXT_OBSERVATION_READER','public_members':len(physical),'original_members':len(seen),'logical_bytes':index['logical_bytes'],'observed_inputs':mapped,'archive_sha256':h.hexdigest(),'source_inverse_exact':True,'controls_replay':replay,'original_actual_stage_status':'BLOCKED_REAL_PUBLIC192_SOURCE_CONTEXT','real_derive_completed':False,'original_and_restored_physical_identities_are_distinct':True,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False,'elapsed_seconds':time.monotonic()-started}
 save(out/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
