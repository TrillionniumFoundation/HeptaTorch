"""Bind complete core and rng03 HIA calls in their distinct module namespaces."""
import hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
HISTORICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
RNG_SHA="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
MANIFEST_SHA="a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85"
RNG_EXPORTS=("rng_seed","rng_restore","rng_next","rng_next64","rng_unit32","rng_unit64","round_f16","round_bf16","cg_putw")
GROUP="spatial344"
PRIMARY=["linear","reduce_axis","layernorm","cross_entropy_probs","batchnorm_eval","conv2d","pool2d"]
EXTRA_CURRENT=[]
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name,bind,expected):
 raw=bind(path,expected);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def closure(core,support,exports,roots,calls):
 modules={"core":core,"rng03":support};seen=set();edges={};pending=[("core",n)for n in roots]
 need(len(exports)==len(set(exports))and set(exports)<=set(support),"all explicit rng03 exports defined once")
 need(not(set(core)&set(exports)),"no ambiguous exported HIA definition")
 while pending:
  owner,name=pending.pop();label=owner+"/"+name
  if label in seen:continue
  need(owner in modules and name in modules[owner],"defined HIA module-local call target "+label)
  seen.add(label);targets=[]
  for target in calls(modules[owner][name]):
   if target in modules[owner]:callee=(owner,target)
   elif owner=="core"and target in exports:callee=("rng03",target)
   else:raise ValueError("unresolved HIA call "+label+" -> "+target)
   targets.append("/".join(callee));pending.append(callee)
  edges[label]=sorted(targets)
 return dict(bodies={label:sha(modules[label.split("/",1)[0]][label.split("/",1)[1]])for label in sorted(seen)},
  edges={label:edges[label]for label in sorted(edges)})
def restore(source,bind,build):
 bind(Path(__file__).resolve());need(sha(source)==SOURCE,"whole current2019 source")
 relation=module(ROOT/"tests/common2019_numeric485_v1/source_binding.py",GROUP+"_complete_source_inverse",bind,"de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd")
 original,proof=relation.restore(source,bind)
 parser=module(ROOT/"tests/common2019_sum_f32_v1/source_binding.py",GROUP+"_complete_function_parser",bind,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 _,before=parser.functions(original,800);_,after=parser.functions(source,2019)
 need(sha(original)==HISTORICAL,"complete original800 identity")
 rng_path=ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
 rng=bind(rng_path,RNG_SHA);header,support=parser.functions(rng,18)
 expected_header=b"hia-asm.v1 hepta.hia.program.v8 tensor_rng_frozen03\n"+("exports("+",".join(RNG_EXPORTS)+")\n").encode()
 need(header==expected_header,"exact complete rng03 HIA header and nine ordered exports")
 old_manifest=json.loads(bind(ROOT/"tools/current_runtime/source/manifest.json",MANIFEST_SHA))
 old_rng=[unit for unit in old_manifest["units"]if unit["name"]=="rng03"]
 need(len(old_rng)==1 and old_rng[0]["path"]=="units/rng03.hepta"and old_rng[0]["sha256"]==RNG_SHA,
  "same complete historical800 HIA rng03 source")
 actual=json.loads(bind(Path(build)/"build.json",BUILD_SHA))
 need(actual["source_sha256"]==SOURCE and actual["functions"]==2019 and actual["global_exports"]==2030,
  "fixed executing image with all2019 core exports and11 support exports")
 matches=[(path,row)for path,row in actual["inputs"].items()if Path(path).name=="rng03.hepta"]
 need(len(matches)==1,"unique rng03 source in actual native build inputs")
 actual_path,actual_row=matches[0]
 need(actual_row==dict(bytes=len(rng),sha256=RNG_SHA)and bind(Path(actual_path),RNG_SHA)==rng,
  "entire actual linked rng03 source equals the declared historical support source")
 need(actual["module_dependencies"]["rng03"]==[],"rng03 has no external module dependencies")
 old_roots=list(dict.fromkeys(["command","backward",*PRIMARY]))
 new_roots=list(dict.fromkeys([*old_roots,*EXTRA_CURRENT]))
 need(set(old_roots)<=set(before)and set(new_roots)<=set(after),"all original and current dispatcher/operator/backward roots")
 previous=closure(before,support,RNG_EXPORTS,old_roots,parser.calls)
 current=closure(after,support,RNG_EXPORTS,new_roots,parser.calls)
 old_bodies,new_bodies=previous["bodies"],current["bodies"];common=set(old_bodies)&set(new_bodies)
 selected={n:dict(original_sha256=sha(before[n]),current_sha256=sha(after[n]),unchanged=before[n]==after[n])for n in PRIMARY}
 # Every support body, including an unused local helper, must have closed local calls.
 for name,body in support.items():
  need(set(parser.calls(body))<=set(support),"every rng03 local body has only defined local calls: "+name)
 return original,dict(schema="heptatorch."+GROUP+".actual2019.complete-source-call-relation.v2",
  source_sha256=SOURCE,restored_source_sha256=HISTORICAL,whole_current_to800=proof,
  selected_operator_bodies=selected,original_execution_roots=old_roots,current_execution_roots=new_roots,
  original_call_closure=previous,current_call_closure=current,
  changed_reachable_original_bodies={n:dict(original_sha256=old_bodies[n],current_sha256=new_bodies[n])for n in sorted(common)if old_bodies[n]!=new_bodies[n]},
  newly_reachable_bodies={n:new_bodies[n]for n in sorted(set(new_bodies)-set(old_bodies))},
  no_longer_reachable_bodies={n:old_bodies[n]for n in sorted(set(old_bodies)-set(new_bodies))},
  support_hia=dict(name="rng03",sha256=RNG_SHA,bytes=len(rng),exports=list(RNG_EXPORTS),
   all18_function_bodies={n:sha(support[n])for n in sorted(support)},
   all18_local_call_edges={n:parser.calls(support[n])for n in sorted(support)},
   original_manifest_sha256=MANIFEST_SHA,actual_build_manifest_sha256=BUILD_SHA,actual_build_input_path=actual_path,
   same_entire_historical_and_current_support_source=True,all_local_calls_resolved=True),
  module_namespaces_preserved=True,undefined_or_unexported_cross_module_calls_rejected=True,
  original_profile_ancestry_predicates_apply_to_restored800_source=True,
  original_current_runtime_numerical_and_gradient_equivalence_not_inferred=True,
  source_relation_only=True,native_executed=False,Torch_executed=False,runtime_qualification_transferred=False,
  complete_runtime_numerical_and_physical_observations_required=True)
