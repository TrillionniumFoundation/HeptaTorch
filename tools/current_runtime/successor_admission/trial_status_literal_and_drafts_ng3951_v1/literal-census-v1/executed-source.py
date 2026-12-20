"""Conservative exact-literal census, not a whole error-state theorem."""
import collections,hashlib,json,os,sys
from pathlib import Path
BASE=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-release-callers-recovery-v2/trial-callers-source-v1');sys.path[:0]=[str(BASE),str(BASE/'prior'),str(BASE/'prior/basis')]
import prove_callers as C
import owner_flow as O
import address_word_derivation as E
R=Path('/run/heptatorch-release-callers-recovery-v2/trial-callers-v1');OUT=Path('/run/heptatorch-trial-status-followup-v1/literal-census-v1');OUT.mkdir(exist_ok=False)
paths=[R/'actual-census-v1/result/proof.json',R/'inputs/basis/runtime.hepta',Path(__file__).resolve(),BASE/'prior/prove_callers.py',BASE/'prior/owner_flow.py',BASE/'prior/basis/address_word_derivation.py'];before=C.snap(paths);C.put(OUT/'inputs-before.json',C.enc(before));C.put(OUT/'executed-source.py',Path(__file__).read_bytes());raw=C.read(paths[0]);assert C.pin(raw)==dict(bytes=24157621,sha256='eba6a6f180f158594dee47639c9db03cf4cd09168b3167d3cf474b37b0da4e9a');census=json.loads(raw);bodies=C.parse(C.read(paths[1]));g=collections.defaultdict(set)
for row in census['all_call_edges']:g[(row['unit'],row['caller'])].add((row['target_unit'],row['target_function']))
def reach(name):
 roots=[x for x in g if x[1]==name];assert len(roots)==1;seen=set();todo=list(roots)
 while todo:
  x=todo.pop()
  if x not in seen:seen.add(x);todo.extend(g[x]-seen)
 return seen
results={}
for name in ['native_targeted_grad_materialize','native_targeted_grad_capture','native_targeted_grad_apply','native_targeted_grad_command']:
 closure=reach(name);sites=[]
 for row in census['all_call_edges']:
  if (row['unit'],row['caller'])not in closure or row['target_function']!='terror':continue
  body=bodies[row['caller']];params,lines=O.parse(body)[4][row['block']];assert lines[row['position']]==row['source'];values={n:None for n,_ in params};origins={n:None for n,_ in params}
  for line in lines[:row['position']]:
   m=O.ASSIGN.fullmatch(line);assert m is not None
   for n,tp in O.outputs(m[1]):values[n]=json.loads(m[4])['value']if m[2]=='const'and tp=='u64'else None;origins[n]=line
  argument=row['arguments'][1];sites.append(dict(call=row,actual_function=C.pin(body),literal=values[argument],definition=origins[argument],unknown_if_nonliteral=values[argument]is None))
 histogram=collections.Counter(str(x['literal'])for x in sites);results[name]=dict(closure_functions=len(closure),terror_calls=len(sites),literal_histogram=dict(sorted(histogram.items())),semantic_codes=[x for x in sites if x['literal']in(6,10)],unknown=[x for x in sites if x['unknown_if_nonliteral']],complete_sites=sites)
report=dict(schema='heptatorch.actual-call-error-literal-census.v1',status='COMPLETE_LITERAL_INSPECTION_ONLY',complete_call_ledger=C.pin(raw),results=results,nonliteral_is_unknown=True,unknown_callee_effects_ignored=False,all_status_word_writers_proved=False,caller_zero_status_proved=False,source33_admitted=False);C.put(OUT/'report.json',C.enc(report));after=C.snap(paths);C.put(OUT/'inputs-after.json',C.enc(after));assert after==before;print(json.dumps({n:{k:v for k,v in r.items()if k not in('complete_sites','semantic_codes','unknown')}|dict(semantic_sites=len(r['semantic_codes']),unknown_sites=len(r['unknown']))for n,r in results.items()},sort_keys=True))
