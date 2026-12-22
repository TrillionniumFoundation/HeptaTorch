#!/usr/bin/env python3
"""Read-only native counts for two existing frozen alias cases; no new qualification inputs."""
import ast, hashlib, importlib, json, pathlib, struct, sys, time
from types import SimpleNamespace
ROOT = pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
SOURCE = ROOT / 'tests/f64_scalar_binary_vjp_v2'
OUT = ROOT / 'alias-lifetime-baseline-math-v3-v1'
SHARED = pathlib.Path('/var/tmp/HeptaTorch-e822-buffer-v1/tests/view_lifetime.py')
SHARED_SHA = '93993bcd53f4a2c8891576d57ee88c8fd76dd194e6eb00a27b45207a9840eefa'
IDS = ('layout/add/left/6/transpose/transpose', 'layout/sub/right/6/transpose/transpose')
def pin(p):
 raw = p.read_bytes()
 return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def write(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 assert not OUT.exists(), 'preserve previous evidence'
 OUT.mkdir()
 freeze=json.loads((SOURCE/'freeze.json').read_text())
 for name in ('cases.py','run.py'):assert pin(SOURCE/name)==freeze['source'][name]
 assert {p.name:pin(p) for p in sorted((ROOT/'bindings/python/heptatorch').glob('*.py'))}==freeze['bindings']
 literal=SOURCE/'frozen-cases.json'
 assert pin(literal)==freeze['matrix']
 assert pin(SHARED)['sha256']==SHARED_SHA
 source=SHARED.read_text()
 node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='attach_counts')
 scope={'struct':struct}
 exec(compile(ast.Module(body=[node],type_ignores=[]),str(SHARED),'exec'),scope)
 attach=scope['attach_counts']
 (OUT/'shared-view-lifetime.py').write_text(source)
 sys.path.insert(0,str(SOURCE))
 runner=importlib.import_module('run')
 original=runner.Backend.__init__
 current={'snapshots':None}
 def observed_init(self,*args,**kwargs):
  original(self,*args,**kwargs)
  attach(self,current['snapshots'])
 runner.Backend.__init__=observed_init
 matrix=json.loads(literal.read_text())['cases']
 cases={c['id']:c for c in matrix}
 indices={c['id']:i for i,c in enumerate(matrix)}
 images=[
  ('baseline','/var/tmp/HeptaTorch-e82208-f64-broadcast-v6/cold/heptatorch','7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a','baseline-v1'),
  ('math_v3','/var/tmp/HeptaTorch-e82208-f64-binary-native-v2-attempt3b/cold/heptatorch','c6eb0ac62e54dc7f567e466f77fd1b525439c528efb0951962ef97d2e2546b10','candidate-math-v3-v1')]
 records=[]
 for label,binary,digest,capture in images:
  args=SimpleNamespace(backend='native',binary=pathlib.Path(binary),expected_binary_sha256=digest,bindings=ROOT/'bindings/python',output=OUT/label)
  for index,identifier in enumerate(IDS):
   snapshots=[];current['snapshots']=snapshots
   observed=runner.capture_case(args,cases[identifier],index)
   ordinary_path=ROOT/capture/'cases'/f'{indices[identifier]:04d}.json'
   expected=json.loads(ordinary_path.read_text())
   assert expected['id']==identifier
   diff=runner.differences(expected,observed,'float64')
   row={'image':label,'id':identifier,'observation':observed,'snapshots':snapshots,'unchanged_observer_result':not diff,'observer_differences':diff,'ordinary_case':pin(ordinary_path)}
   write(OUT/label/'cases'/f'{index:03d}.json',row);records.append(row)
   print(json.dumps({'image':label,'id':identifier,'unchanged':not diff,'final':snapshots[-1]}),flush=True)
 report={'schema':'heptatorch.f64-binary-v2.alias-lifetime.v1','matrix':pin(literal),'shared_instrumentation':pin(SHARED),'cases_reused':list(IDS),'additional_distinct_qualification_cases':0,'read_only_opcode54':True,'qualification_substitute':False,'records':records}
 write(OUT/'report.json',report)
 return 0 if all(r['unchanged_observer_result'] for r in records) else 1
if __name__=='__main__':raise SystemExit(main())
