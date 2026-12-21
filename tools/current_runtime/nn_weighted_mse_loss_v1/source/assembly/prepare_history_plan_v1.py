"""Prepare the exact finite history replay plan from complete immutable runs."""
import hashlib,json,os,stat,time
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-weighted-publication-v1');O=P/'history-plan-v1';O.mkdir(exist_ok=False)
W=Path('/var/tmp/HeptaTorch-root-weighted-mse-v1');K=Path('/var/tmp/HeptaTorch-mse-f64-compat-v1');C=Path('/var/tmp/HeptaTorch-weighted-core-layout-combined-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def load(p):return json.loads(p.read_bytes())
runs=[]
def add(name,n,passed,profile,native,wire,comparison,source,reference,plan):
 nr=load(native/'report.json');cr=load(comparison/'report.json')
 assert nr['cases']==nr['sessions']==n and nr['native_executed']is True and cr['cases']==n and cr['passed']==passed
 item={'name':name,'cases':n,'expected_passed':passed,'frames':nr['frames'],'profile':str(profile),'native':str(native),'wire':str(wire)if wire else None,'comparison':str(comparison),'plan':str(plan),'observer':str(source/'observer.py'),'runner':str(source/'run.py'),'comparer':str(source/'compare.py'),'reference':str(reference)}
 for path in [profile,native/'report.json',comparison/'report.json',source/'observer.py',source/'run.py',source/'compare.py',plan,reference/'case-results.json']:assert path.is_file()and not path.is_symlink()
 if wire:assert load(wire/'report.json')['frames']==nr['frames']
 item['input_pins']={str(p):pin(p.read_bytes())for p in [profile,native/'report.json',comparison/'report.json',source/'observer.py',source/'run.py',source/'compare.py',plan,reference/'case-results.json']}
 runs.append(item)
S=W/'frozen-v1/source';R=W/'frozen-v1/reference/actual-v1'
for name,stem,pname,passed in [('weighted-baseline','baseline-v1','baseline',0),('weighted-v1','candidate-v1-v1','candidate-v1',156)]:
 add(name,173,passed,W/'frozen-v1/profiles'/(pname+'.json'),W/('native173-'+stem),W/('wire173-'+stem),W/('compare173-'+stem),S,R,S/'frozen-plan.json')
for name,folder,passed in [('weighted-v2','candidate-v2',160),('weighted-v3','candidate-v3',163),('weighted-v4','candidate-v4-square-layout-native',163),('weighted-v5','candidate-v5-sum7-owned-view',167),('weighted-v6','candidate-v6-combined-layout',173),('weighted-v7','candidate-v7-joint-current12',173),('weighted-v8','candidate-v8-joint-f64-weighted',173)]:
 Q=W/folder;add(name,173,passed,Q/'profile.json',Q/'native',Q/'wire',Q/'comparison',S,R,S/'frozen-plan.json')
S=K/'source';R=K/'reference/actual-v1'
for name,folder,passed in [('f64-baseline','baseline',1),('f64-composite','candidate-v1',23)]:
 add(name,93,passed,K/'profiles'/(folder+'.json'),K/('native-'+folder),None,K/('compare-'+folder),S,R,K/'frozen-plan.json')
for name,folder,passed in [('f64-dedicated-v1','native-control-resume2-v1',84),('f64-owned-alias','native-control-resume2-v2',87),('f64-inverse-layout','native-control-resume2-v3',93),('f64-joint-old-front','combined-weighted-f64-93-v1',93),('f64-final-v8','combined-current12-f64-93-v1',93)]:
 Q=K/folder;add(name,93,passed,Q/'profile.json',Q/'native',Q/'wire',Q/'comparison',S,R,K/'frozen-plan.json')
T=W/'layout-diagnostic9-v1';S=T/'source';R=T/'reference/actual-v1'
for name,stem in [('layout9-baseline','baseline'),('layout9-square-only','square')]:
 add(name,9,7,T/'profiles'/(stem+'.json'),T/(stem+'-native'),T/(stem+'-wire'),T/(stem+'-compare'),S,R,S/'frozen-plan.json')
for name,Q in [('layout9-weighted-core',C/'regression9-v1'),('layout9-joint-old-front',Path('/var/tmp/HeptaTorch-weighted-f64-joint-diagnostic9-v1/run-v1')),('layout9-final-v8',Path('/var/tmp/HeptaTorch-weighted-f64-v8-diagnostic9-v1/run-v1'))]:
 add(name,9,9,Q/'profile.json',Q/'native',Q/'wire',Q/'comparison',S,R,S/'frozen-plan.json')
assert len(runs)==21
plan={'schema':'heptatorch.mse.frozen-history-replay-plan.v1','runs':runs,'same_original_reference_and_observer_and_comparison':True,'all_failed_histories_retained':True,'missing_historical_wire_only':['f64-baseline','f64-composite'],'missing_historical_wire_replayed_from_original_native_frames':True,'new_native_Torch_compiler_execution':False}
p=save(O/'runs.json',plan)
before=(P/'source/replay_mse_histories_v1.py').read_text();after=(P/'source/replay_mse_histories_v2.py').read_text()
save(O/'before.py',before.encode());save(O/'after.py',after.encode())
import difflib
save(O/'whole-file.patch',''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='before.py',tofile='after.py')).encode())
save(O/'derivation.json',{'before':pin(before.encode()),'after':pin(after.encode()),'purpose':'Distinguish the two original F64 captures that had no historical wire copy; replay their exact frames and preserve comparisons. Existing original runners and comparers remain byte-identical.','whole_before_after_retained':True,'only_expected_wire_metadata_normalized':['status','native_executed','elapsed_seconds']})
r={'status':'PASS_EXACT_HISTORY_PLAN','runs':len(runs),'cases':sum(x['cases']for x in runs),'frames':sum(x['frames']for x in runs),'plan':p,'history':[{'name':x['name'],'passed':x['expected_passed'],'cases':x['cases'],'frames':x['frames'],'historical_wire':x['wire']is not None}for x in runs]}
save(O/'report.json',r);print(json.dumps(r,sort_keys=True))
