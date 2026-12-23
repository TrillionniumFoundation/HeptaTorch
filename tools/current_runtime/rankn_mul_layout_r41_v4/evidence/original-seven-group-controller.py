import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch');E=R/'build/v26r4-f64-compat-supervision';E.mkdir(exist_ok=False)
image=R/'build/native-v26-mul-layout-r4/heptatorch';digest='5aabb9f0d8e0de8f52a8182ccd7f6be27bb8f978110583082e75f3c7bf697a74'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert pin(image.read_bytes())['sha256']==digest
build=json.loads((image.parent/'build.json').read_bytes());assert build['functions']==3965 and build['objects_reused'] is False and build['status']=='PASS_NATIVE_BUILD_ONLY'
assert pin((image.parent/'runtime.hepta').read_bytes())['sha256']=='3e894e6ec6ddafe4cd5892ba0d4047309c282b240331d362c26a9b94f7d58c26'
assert pin((image.parent/'manifest.json').read_bytes())['sha256']=='2f764f395bde99f04db2f97696a13bf832ce14b63329c7653c195d6e49589a0a'

F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def record(p):
 a=p.stat();return {**pin(p.read_bytes()),'physical':{k:str(getattr(a,k))for k in F}}
specs=[
 ('original32-audit8','tools/current_runtime/rankn_f64_entry_r41_v1/qualify.py','build/v26r4-original32-audit8','PASS'),
 ('high-axis14','tools/current_runtime/rankn_seed_axes_r41_v1/run.py','build/v26r4-high-axis14','PASS'),
 ('independent16','tools/current_runtime/rankn_f64_regression_r41_v1/run.py','build/v26r4-r41-independent16','PASS'),
 ('reduction6','tools/current_runtime/rankn_f64_regression_r41_v1/reduce.py','build/v26r4-r41-reduction6','PASS'),
 ('selfmul16','tools/current_runtime/rankn_f64_regression_r41_v1/self_mul_controls.py','build/v26r4-r41-selfmul16','PASS'),
 ('domain-transition','tools/current_runtime/rankn_seed_axes_r41_v1/transition.py','build/v26r4-domain-transition','PASS_DOMAIN_TRANSITION'),
 ('leaf16','tools/current_runtime/rankn_leaf_selfmul_r41_v1/qualify_leaf.py','build/v26r4-original-leaf16','PASS')]
watch={str(image):record(image)}
for _,rel,_,_ in specs:watch[str(R/rel)]=record(R/rel)
for p in (R/'build/rankn-f64-complex-v19-client/heptatorch').glob('*.py'):watch[str(p)]=record(p)
phases=[]
for label,driver,out,expected in specs:
 if label=='original32-audit8':
  args=['--repository',str(R),'--client',str(R/'build/rankn-f64-complex-v19-client/heptatorch'),'--native',str(image.parent),'--capacity-evidence',str(R/'build/capacity-evidence'),'--reference-evidence',str(R/'build/reference-evidence'),'--output',str(R/out)]
 else:
  args=['--client',str(R/'build/rankn-f64-complex-v19-client'),'--binary',str(image),'--expected-image-sha256',digest,'--output',str(R/out)]
  if label in ('high-axis14','domain-transition','leaf16'):args=['--repository',str(R)]+args
 argv=[sys.executable,'-I','-S','-B',str(R/driver),*args]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (E/(label+'.stdout')).write_bytes(p.stdout);(E/(label+'.stderr')).write_bytes(p.stderr)
 rp=R/out/('qualification.json'if label=='original32-audit8'else'report.json')
 raw=rp.read_bytes()if rp.exists()else b'';summary=json.loads(raw)if raw else{}
 phase={'name':label,'argv':argv,'exit_code':p.returncode,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'report':{'path':str(rp),**pin(raw)},'status':summary.get('status'),'passed':summary.get('passed'),'failed':summary.get('failed')}
 phases.append(phase);print(json.dumps(phase,sort_keys=True),flush=True)
 if label=='selfmul16':
  expected_failed={'self-mul-rank5-strided_seed_refused','self-mul-rank64-strided_seed_refused'}
  assert p.returncode==2 and summary.get('status')=='FAILURES_PRESERVED'
  assert summary['cases']==16 and summary['passed']==14 and summary['failed']==2 and len(summary['results'])==16
  assert {r['id']for r in summary['results']if r['status']!='PASS'}==expected_failed
  for r in summary['results']:
   assert r['lifetime']['status']=='PASS'and r['lifetime']['all_public_handles_revoked']and r['wire_replay'] is True
   if r['id']in expected_failed:
    assert r['status']=='FAIL'and r['error']['type']=='AssertionError'and r['error']['native_status']is None and r['error']['message']=='strided_seed_refused: operation unexpectedly succeeded'
   else:assert r['status']=='PASS'and r['error']is None
  assert summary['runner']=={'bytes':22096,'sha256':'ca5517bc2244737868a6471d538e1518c89e4c7dcaac7247b28dd462c2e0a39e'}
  phase['explicit_historical_refusal_transition']={'ids':sorted(expected_failed),'original_observer_and_failure_results_unchanged':True,'new_positive_transition2_required_separately':True}
 elif p.returncode!=0 or summary.get('status')!=expected:raise RuntimeError('gate failed '+label)
for n,v in watch.items():assert record(Path(n))==v,n
report={'schema':'heptatorch.rankn-mul-layout-v4.f64-and-leaf-compat.r41.v1','status':'PASS_OLD_DOMAINS_WITH_EXPLICIT_SELF_SEED_TRANSITION','positive_transition2_required_separately':True,'image':record(image),'phases':phases,'inputs':watch,'all_inputs_unchanged':True}
b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(E/'report.json').write_bytes(b)
print(json.dumps({'status':'PASS_PRIOR_ACCEPTED_DOMAINS_WITH_TRANSITION2_PENDING','report':{'path':str(E/'report.json'),**pin(b)},'image':pin(image.read_bytes())},sort_keys=True))
