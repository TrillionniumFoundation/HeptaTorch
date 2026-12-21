"""One entry: full custody restore, exact source/cold review, complete offline wire.

No compiler, tensor executable, or Torch capture is started.  The original
source materializer and complete, frozen wire readers run in subprocesses.
"""
import argparse,copy,hashlib,json,os,shutil,stat,subprocess,sys,time
from pathlib import Path
A=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restore',type=Path,required=True);ap.add_argument('--replay',action='store_true');a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 U=Path(__file__).resolve().parent;O=a.restore.resolve();O.mkdir(parents=True,exist_ok=False);started=time.monotonic();seen={};children=[]
 def read(p):
  p=p.resolve(strict=True);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();ph={k:getattr(s,k)for k in A};b=p.read_bytes();assert ph=={k:getattr(p.lstat(),k)for k in A}
  value={**pin(b),'physical':ph};assert str(p)not in seen or seen[str(p)]==value;seen[str(p)]=value;return b
 def save(name,value):
  p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:b=enc(value);assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 def run(label,script,args):
  assert str(script).endswith('.py');read(script)
  d=O/'processes'/label;d.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
  save('processes/'+label+'/request.json',{'argv':argv,'cwd':'/tmp','timeout_seconds':180});begin=time.monotonic();timed_out=False
  with (d/'stdout.bin').open('xb')as so,(d/'stderr.bin').open('xb')as se:
   child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=so,stderr=se);save('processes/'+label+'/started.json',{'pid':child.pid})
   try:rc=child.wait(timeout=180)
   except subprocess.TimeoutExpired:child.kill();rc=child.wait();timed_out=True
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  terminal={'label':label,'exit_code':rc,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-begin,'stdout':pin(read(d/'stdout.bin')),'stderr':pin(read(d/'stderr.bin')),'stdout_eof':True,'stderr_eof':True}
  save('processes/'+label+'/terminal.json',terminal);children.append(terminal);assert rc==0 and not timed_out,terminal
 manifest=json.loads(read(U/'manifest.json'));assert manifest['schema']=='heptatorch.component-constant.complete-recovery.v1'
 assert {p.relative_to(U).as_posix()for p in U.rglob('*')if p.is_file()}==set(manifest['files'])|{'manifest.json'}
 for name,expected in manifest['files'].items():assert pin(read(U/name))==expected,name
 assert shutil.disk_usage(O).free>=1100000000,'At least 1.1GB free is required for complete originals/source replay.'
 source_args=['--restore',O/'source-cold']+(['--replay']if a.replay else[])
 run('source-cold',U/'checkpoints/source-cold/verify.py',source_args)
 run('finite-records',U/'checkpoints/finite284/verify.py',['--output',O/'finite-records'])
 run('surviving-history',U/'history/verify.py',['--output',O/'surviving-history'])
 S1=O/'source-cold/originals';S2=O/'finite-records/originals';H=O/'surviving-history/originals/surviving-history'
 R=S1/'restored-source/restored';D=S2/'new-execution-records';N=S2/'new129';F=S2/'unchanged-frozen-inputs';B=S1/'reexecution/cold-v1/native';C=S1/'reexecution/materialized-v1/candidate'
 products={'image':B/'heptatorch','runtime':C/'tools/current_runtime/source/runtime.hepta','build':B/'build.json'}
 expected={'image':{'bytes':14196736,'sha256':'a35d8f5647928297b438d7c049b50dbb1c6d70ed053b98ebd54d320589c27767'},'runtime':{'bytes':12271448,'sha256':'cfad9bae14b823db1c0bc57b55b80a5729f13508f47c63c7f92b4f1f4a136cf0'}}
 for key,p in products.items():
  actual=pin(read(p))
  if key in expected:assert actual==expected[key]
 history=[]
 for label,count in [('first',1211),('second',748)]:
  root=H/label;index=json.loads(read(root/'recorded-original-index.json'));rows=index['files'];assert len(rows)==count
  assert {p.relative_to(root/'members').as_posix()for p in (root/'members').rglob('*')if p.is_file()}=={r['path']for r in rows}
  for row in rows:
   p=root/'members'/row['path'];assert pin(read(p))=={'bytes':row['physical']['size'],'sha256':row['sha256']};assert stat.S_IMODE(p.stat().st_mode)==row['physical']['mode']
  history.append({'label':label,'members':count,'all_original_bytes_and_modes_verified':True,'old_physical_ledger_kept_distinct':True})
 failures=[('first','baseline-v1/report.json','captured',0),('first','baseline-v2/report.json','captured',0),('first','candidate-v1/report.json','captured',39),('first','comparison-v1/report.json','passed',13),('second','candidate-v2/report.json','captured',40),('second','comparison-v2/report.json','passed',13)]
 for label,relative,key,value in failures:
  r=json.loads(read(H/label/'members'/relative));assert r['cases']==40 and r[key]==value
 save('historical-failure-preservation.json',{'complete_members':1959,'sets':history,'original_reports_preserved':failures,'missing_final286_records_recovered':False,'old_failures_not_reclassified':True})
 # Every stored successful child terminal is checked against its whole streams.
 controls=[D/name for name in ['capture-control-v1','compare-control-v1','replay-control-v1','regressions-control-v1']]
 controls += sorted(p for p in (D/'regressions-v1').glob('*-control')if p.is_dir())
 controls += [N/(name+'-'+stage+'-control-v1')for name in ['dag64','reduction65']for stage in ['capture','replay']]
 for control in controls:
  t=json.loads(read(control/'terminal.json'));assert t['exit_code']==0 and not t['timed_out'] and t['stdout_eof'] and t['stderr_eof'] and t['stderr_bytes']==0
  for stream in ['stdout','stderr']:assert pin(read(control/(stream+'.bin')))=={'bytes':t[stream+'_bytes'],'sha256':t[stream+'_sha256']}
 report40=json.loads(read(D/'candidate40-v1/report.json'));assert report40['captured']==40 and report40['frames']==5954
 comparison40=json.loads(read(D/'comparison40-v1/report.json'));assert comparison40['passed']==comparison40['cases']==40
 handoff129=json.loads(read(N/'handoff.json'));assert handoff129['sessions']==129 and handoff129['frames']==13393
 if a.replay:
  old_raw=read(D/'profile.json');old=json.loads(old_raw);profile=copy.deepcopy(old);profile['bindings']=str(S1/'original-client/heptatorch')
  for key,p in products.items():profile[key]={'path':str(p),**pin(read(p))}
  reverse=copy.deepcopy(profile)
  for key in ['bindings','image','runtime','build']:reverse[key]=old[key]
  assert enc(reverse)==old_raw;save('identity-adaptations/profile40.json',profile);save('identity-adaptations/profile40-inverse.json',{'before':pin(old_raw),'after':pin(enc(profile)),'replacements':{k:{'before':old[k],'after':profile[k]}for k in ['bindings','image','runtime','build']},'whole_inverse':True})
  run('wire40',R/'capture_v2.py',['--backend','native','--profile',O/'identity-adaptations/profile40.json','--plan',R/'frozen-tests-v1/cases.json','--replay',D/'candidate40-v1','--output',O/'replayed/wire40'])
  run('compare40',R/'source/compare_v2.py',['--plan',R/'frozen-tests-v1/cases.json','--torch',S1/'torch-reference/restored-originals/actual-v1','--native',D/'candidate40-v1','--output',O/'replayed/comparison40'])
  # Dispatch only the already executed OFFLINE operations. Native capture argv
  # remain preserved as historical records and are never invoked by this entry.
  mapping={
   '/workspace/HeptaTorch-component-constant-reexecution-v1/regressions-v1':D/'regressions-v1',
   '/workspace/HeptaTorch-components-dag-fusion-v1/frozen-inputs-v1/component':F/'component',
   '/workspace/HeptaTorch-components-dag-fusion-v1/frozen-inputs-v1/fill':F/'fill',
   '/workspace/HeptaTorch-components-dag-fusion-v1/frozen-inputs-v1/integrated-client':S1/'original-client',
   '/workspace/HeptaTorch-component-constant-reexecution-v1/cold-v1/native':B,
   '/workspace/HeptaTorch-component-constant-reexecution-v1/materialized-v1/candidate':C}
  for label in ['component-public50-replay','fill44-comparison','fill44-replay','fill21-replay']:
   request=json.loads(read(D/'regressions-v1'/(label+'-request-inverse.json')));original=request['new_argv'];args=list(original)
   for i,value in enumerate(args):
    for prefix,target in sorted(mapping.items(),key=lambda r:-len(r[0])):
     if value==prefix or value.startswith(prefix+'/'):args[i]=str(target)+value[len(prefix):];break
   assert args[1:4]==['-I','-S','-B'];script=Path(args[4]);output=args.index('--output')+1;args[output]=str(O/'replayed'/label);args[0]=sys.executable
   assert label=='fill44-comparison' or '--replay'in args
   edits=[{'index':i,'before':x,'after':y}for i,(x,y)in enumerate(zip(original,args,strict=True))if x!=y];inverse=list(args)
   for edit in edits:inverse[edit['index']]=edit['before']
   assert inverse==original;save('identity-adaptations/'+label+'.json',{'original_argv':original,'new_argv':args,'edits':edits,'whole_argv_inverse':True,'all_program_fixture_assertion_bytes_unchanged':True})
   run(label,script,args[5:])
  run('dag64-wire',N/'dag64/source/replay_cases_v2.py',['--root',N/'dag64','--output',O/'replayed/dag64'])
  run('reduction65-wire',N/'reduction65/source/replay_reduction_new_identity_v1.py',['--root',N/'reduction65','--output',O/'replayed/reduction65'])
  new40=json.loads(read(O/'replayed/comparison40/report.json'));assert new40==comparison40,'The exact original strict40 comparison must reproduce byte-equivalent JSON.'
 for name,row in list(seen.items()):assert pin(read(Path(name)))=={k:row[k]for k in ['bytes','sha256']} and seen[name]==row
 result={'status':'PASS_COMPLETE_SOURCE_COLD_HISTORY_AND_FINITE284_REPLAY'if a.replay else'PASS_COMPLETE_SOURCE_COLD_HISTORY_RESTORE','source_sha256':expected['runtime']['sha256'],'image_sha256':expected['image']['sha256'],'source_rebuilt':a.replay,'all_32_cold_tools_66_products_reviewed':True,'new_sessions_preserved':284,'new_frames_preserved':23844,'new_sessions_fully_replayed':284 if a.replay else 0,'surviving_old_members_verified':1959,'historical_final286_custody_gap_retained':True,'old_analytic2_new_execution_claimed':False,'new_compiler_execution':False,'new_native_execution':False,'new_Torch_capture':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'general_owner_or_general_complex_AD_qualified':False,'children':children,'elapsed_seconds':time.monotonic()-started}
 save('report.json',result);save('read-inputs.json',seen);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
