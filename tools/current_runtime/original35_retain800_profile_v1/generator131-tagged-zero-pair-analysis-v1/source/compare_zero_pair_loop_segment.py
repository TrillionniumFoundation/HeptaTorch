"""Evaluate the original b45 loop segment, with explicit entry selection.

This is a source-segment induction control, not a whole-function qualification.
The original function body and all callees remain intact. Only the evaluator's
starting block is selected as b45 so every induction index can be checked
within the unchanged 4096-node test budget.
"""
import hashlib,json,struct,sys
from pathlib import Path
source=Path(sys.argv[1]);base=Path(sys.argv[2]);output=Path(sys.argv[3]);sys.path.insert(0,str(source))
import entry_exclusion as e
if not __debug__:raise RuntimeError('assertion-enabled source-segment controls required')
FUNCTION='retain800v1_28/ua2019_state_header'
c=e.Classifier(base/'classification/current-source',base/'transfer-parts-v1/preparation-manifest/complete-source.bin')
d=c.program['definitions'][FUNCTION];assert d['entry']=='b0' and hashlib.sha256(d['source'].encode()).hexdigest()=='2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb'
c.program=dict(c.program);c.program['definitions']=dict(c.program['definitions']);c.program['definitions'][FUNCTION]=dict(d,entry='b45')
cases=[]
def run(name,start,stop,sentinel='b',length=8192,unknown=False):
 data=bytearray(length)
 if stop<256:
  at=(4096 if sentinel=='a' else 6144)+8*stop
  if at+8<=length:struct.pack_into('<Q',data,at,1)
 raw=None if unknown else bytes(data);vm=e.Explorer(c)
 try:
  r=vm.walk(FUNCTION,(e.Ref(0),e.UNKNOWN if start is None else start),{0:(raw,None if raw is None else len(raw))},0,True)
  assert len(r)==1 and r[0][0]=='return';value=r[0][1][0];outcome=['unknown',None] if value is e.UNKNOWN else ['known',value]
 except e.Uncertain:outcome=['unadmitted',None]
 except e.Hold:outcome=['budget_hold',None]
 assert outcome[0]!='budget_hold',(name,vm.steps)
 folds=getattr(vm,'zero_pair_runs',[])
 for proof in folds:
  assert proof['nonzero_pair_skipped'] is False and proof['both_words_verified_zero'] is True
  assert proof['stop']<=stop or stop==256
 cases.append({'name':name,'start':start,'stop':stop,'sentinel':sentinel,'bytes':None if raw is None else len(raw),'sha256':None if raw is None else hashlib.sha256(raw).hexdigest(),'outcome':outcome,'steps':vm.steps,'folds':folds})
for start in range(256):run('one-step-index-'+str(start),start,min(256,start+1))
for start in [0,1,63,128,254,255]:
 for count in [0,2,7,31,64,127]:
  stop=min(256,start+count)
  for sentinel in ['a','b']:run('run-'+str(start)+'-'+str(count)+'-'+sentinel,start,stop,sentinel)
run('final-index',256,256);run('after-final-index',257,256);run('unknown-index',None,0);run('unknown-buffer',0,1,unknown=True);run('short-last-word',255,256,length=8191);run('short-but-early-refusal',0,1,length=8191)
report={'schema':'heptatorch.generator131.zero-pair-loop-segment-controls.v1','status':'PASS_COMPLETE_ORIGINAL_LOOP_SEGMENT_EVALUATIONS','scope':'b45 loop-entry selection for induction controls; original b0 whole-function qualification is not transferred','source_model':{'bytes':len(Path(e.__file__).read_bytes()),'sha256':hashlib.sha256(Path(e.__file__).read_bytes()).hexdigest()},'original_loop_source_sha256':hashlib.sha256(d['source'].encode()).hexdigest(),'cases':cases,'numeric_node_budget':4096,'numeric_depth_bound':128,'native_or_Torch_executed':False}
output.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':report['status'],'cases':len(cases),'total_steps':sum(r['steps'] for r in cases),'folded_cases':sum(bool(r['folds']) for r in cases)},sort_keys=True))
