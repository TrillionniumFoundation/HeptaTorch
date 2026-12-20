import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial_common as C
import semantic_error_propagation as P
import whole_units as U

def reach(starts,g):
 seen=set();todo=list(starts)
 while todo:
  key=todo.pop()
  if key not in seen:seen.add(key);todo.extend(g[key]-seen)
 return seen
def main():
 root,out,paths,before=C.begin();runtime=C.read(root/'inputs/basis/runtime.hepta');bodies=C.parse(runtime);result=P.prove(bodies)
 # This is the complete previously executed call ledger, retained in the
 # same full-original archive. Its whole bytes and current unit identities
 # are checked here; no subset or similarly named local symbol is substituted.
 dep=root/'actual-census-v1/result/proof.json';extra_before=C.snap([dep]);C.put(out/'census-input-before.json',C.enc(extra_before));raw=C.read(dep);assert C.pin(raw)==dict(bytes=24157621,sha256='eba6a6f180f158594dee47639c9db03cf4cd09168b3167d3cf474b37b0da4e9a');census=json.loads(raw);manifest=json.loads(C.read(root/'inputs/basis/manifest.json'));old={r['name']:r for r in census['units']};assert len(old)==len(manifest['units'])==31
 for r in manifest['units']:assert C.pin(C.read(root/'inputs/basis'/r['path']))=={k:old[r['name']][k]for k in('bytes','sha256')}
 g=collections.defaultdict(set);rev=collections.defaultdict(set)
 for e in census['all_call_edges']:
  a=(e['unit'],e['caller']);b=(e['target_unit'],e['target_function']);g[a].add(b);rev[b].add(a)
 roots=[k for k in g if k[1]=='native_targeted_grad_command'];assert len(roots)==1
 names={'retained_publish_original','tb220_retained_publish','typed_autograd217_retained_publish','tosgd_retained_publish','strided60015_retained_publish','ranknmmad3128_retained_publish','scanad3845_retained_publish'};targets={k for k in g if k[1]in names};assert len(targets)==7
 live=reach(roots,g);scope=live&reach(targets,rev);actual_publishers=live&targets;assert{n for _,n in actual_publishers}=={'retained_publish_original'}
 expected={'native_targeted_grad_command','native_targeted_grad_execute','native_targeted_grad_apply','native_targeted_grad_capture','native_targeted_grad_materialize','publish_tensor','retained_publish_original'};assert{n for _,n in scope}==expected
 edges=[e for e in census['all_call_edges']if(e['unit'],e['caller'])in scope and(e['target_unit'],e['target_function'])in scope];assert len(edges)==6
 bound_names=expected|set(result['complete_readonly_helper_closure']['functions'])|names|{'storage_capacity'};bindings={}
 for r in manifest['units']:
  u=U.unit(C.read(root/'inputs/basis'/r['path']),r['name'])
  for n in set(u['exports'])&bound_names:
   assert n not in bindings and u['definitions'][n]['raw']==bodies[n];bindings[n]=dict(unit=r['name'],unit_sha256=r['sha256'],function=C.pin(bodies[n]))
 assert set(bindings)==bound_names
 proof=dict(schema='heptatorch.actual-native-publisher-failure-source.v1',current_projected_runtime=C.pin(runtime),compiled_unit_bindings=bindings,complete_functions={n:dict(source=bodies[n].decode(),**C.pin(bodies[n]))for n in sorted(bound_names)},complete_call_ledger=C.pin(raw),actual_native_command_closure=dict(root=roots[0],functions=[list(x)for x in sorted(live)],scope=[list(x)for x in sorted(scope)],all_six_connecting_call_sites=edges,reachable_publishers=[list(x)for x in sorted(actual_publishers)],absent_named_publishers=[list(x)for x in sorted(targets-live)],no_claim_other_writers_are_safe=True),proof=result)
 extra_after=C.snap([dep]);C.put(out/'census-input-after.json',C.enc(extra_after));assert extra_after==extra_before;b=C.enc(proof);C.put(out/'proof.json',b);C.finish(out,paths,before,dict(status=result['status'],proof=C.pin(b),native_command_reachable_functions=len(live),actual_publisher_route_functions=len(scope),actual_publisher_route_calls=len(edges),conditional_failure_suffixes=len(result['failure_suffixes']),whole_functions=len(bound_names),stale_descriptor_absence_proved=False,source33_admitted=False))
if __name__=='__main__':main()
