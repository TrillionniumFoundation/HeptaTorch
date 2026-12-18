#!/usr/bin/env python3
"""Compose only the two MSE gradient hooks and preserve the entire source parent."""
import argparse,hashlib,importlib.util,json,pathlib,stat,sys
HERE=pathlib.Path(__file__).resolve().parent
PARENT={"bytes":11670633,"sha256":"e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707"}
CHECKERS={
"basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
"basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
"basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
"basis-dense-builder.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"}}
def need(ok,why):
 if not ok:raise ValueError(why)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=pathlib.Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary file")
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 return raw
def module(name):
 spec=importlib.util.spec_from_file_location("mse_gradient_hooks_"+name.replace("-","_"),HERE/name)
 obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def compose(parent):
 lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
 expected=set(CHECKERS)|{"emit.py","compose.py","kernels.hepta","hook-inverses.json","dependencies.json","basis-gradient_direct.hepta","basis-incoming_describe.hepta"}
 need(set(lock["files"])==expected,"complete producer census")
 inputs={"source-lock.json":lock_raw}
 for name in sorted(expected):
  raw=read(HERE/name);need(pin(raw)==lock["files"][name],"complete source input "+name);inputs[name]=raw
  if name in CHECKERS:need(pin(raw)==CHECKERS[name],"original full checker "+name)
 original=read(parent);need(pin(original)==PARENT,"complete actual 3617 parent")
 C=module("basis-call-checker.py");S=module("basis-source-checker.py");A=module("basis-ssa-slot-checker.py");B=module("basis-dense-builder.py");E=module("emit.py")
 base=C.functions(original.decode());need(len(base)==3617,"complete parent census")
 strict_parent=B.parse_source(original);need(strict_parent["functions"]==3617,"strict complete parent parser")
 need(not set(E.ALIASES.values()).intersection(base),"new alias names absent")
 needed=json.loads(inputs["dependencies.json"])
 need(needed["source"]==PARENT and len(needed["functions"])>=20,"complete pinned semantic dependencies")
 for name,item in needed["functions"].items():
  need(base[name].encode()==item["body"].encode() and pin(base[name].encode())=={"bytes":item["bytes"],"sha256":item["sha256"]},"whole semantic dependency "+name)
 originals={name:base[name].encode() for name in E.ALIASES}
 for name,raw in originals.items():need(raw==inputs["basis-"+name+".hepta"],"actual complete old hook")
 kernels,inverses=E.generate(originals)
 need(kernels==inputs["kernels.hepta"] and inverses==json.loads(inputs["hook-inverses.json"]),"whole generated source and inverses")
 generated=B.parse_source(kernels)["definitions"]
 need(set(generated)==set(E.ALIASES)|set(E.ALIASES.values()),"exact four generated bodies")
 candidate=original
 for name in E.ALIASES:
  need(candidate.count(originals[name])==1,"unique whole public hook")
  candidate=candidate.replace(originals[name],generated[name],1)
 suffix=b"".join(generated[alias] for alias in E.ALIASES.values());candidate+=suffix
 recovered=candidate[:-len(suffix)]
 for name in reversed(list(E.ALIASES)):
  need(recovered.count(generated[name])==1,"unique whole changed hook inverse")
  recovered=recovered.replace(generated[name],originals[name],1)
 need(recovered==original,"entire parent byte inverse")
 for name,alias in E.ALIASES.items():
  restored=generated[alias].replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)
  need(restored==originals[name],"entire old hook alias inverse")
 current=C.functions(candidate.decode());need(len(current)==3619,"complete candidate census")
 need(all(current[n]==body for n,body in base.items() if n not in E.ALIASES),"all 3615 other parent bodies unchanged")
 calls=C.check_calls(base,current);dense=B.parse_source(candidate)
 need(dense["functions"]==3619 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"complete strict production parser")
 maximum=0
 for name,body in current.items():
  S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"original SSA ceiling");maximum=max(maximum,slot)
 controls=[]
 def reject(name,fn):
  try:fn()
  except ValueError as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
  else:raise ValueError("corruption admitted "+name)
 reject("duplicate_original_alias",lambda:B.parse_source(candidate+generated["mse3608_previous_gradient_direct"]))
 bad=dict(current);before="start_node,start_target,start_edge)";need(before in bad["incoming_describe"],"real call operand")
 bad["incoming_describe"]=bad["incoming_describe"].replace(before,"start_node,start_target)",1)
 reject("missing_original_incoming_argument",lambda:C.check_calls(base,bad))
 alias=generated["mse3608_previous_gradient_direct"].replace(b'{"value":63270}',b'{"value":63280}',1)
 need(alias!=generated["mse3608_previous_gradient_direct"],"real original alias mutation")
 reject("modified_original_fallback",lambda:need(alias.replace(b"fn mse3608_previous_gradient_direct(",b"fn gradient_direct(",1)==originals["gradient_direct"],"entire original fallback changed"))
 for label,name,old,new in [
  ("incorrect_owned_class","incoming_describe",b'{"value":3848}',b'{"value":3840}'),
  ("bypassed_original_nonoverlap","gradient_direct",b'{"function":"dview_input_maybe_overlap"}',b'{"function":"is_dense"}')]:
  corrupt=generated[name].replace(old,new,1);need(corrupt!=generated[name],"real hook corruption")
  reject(label,lambda corrupt=corrupt,name=name:need(corrupt==E.wrappers()[name],"complete generated hook changed"))
 for name,before in inputs.items():need(read(HERE/name)==before,"all source input bytes unchanged")
 need(read(parent)==original,"entire actual parent unchanged")
 proof={"schema":"heptatorch.mse-gradient-hooks.source.v1","status":"PASS_COMPLETE_SOURCE_ONLY","parent":PARENT,"source":pin(candidate),
 "kernels":pin(kernels),"functions":3619,"changed_original_functions":sorted(E.ALIASES),"original_functions_unchanged":3615,
 "new_private_aliases":sorted(E.ALIASES.values()),"whole_parent_byte_inverse":True,"whole_original_hook_inverses":inverses,
 "complete_call_ABI_and_DAG":calls,"dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},
 "maximum_SSA_slot":maximum,"original_SSA_ceiling":2047,"original_max_block_parameters":16,
 "dependencies":{n:{"bytes":v["bytes"],"sha256":v["sha256"]} for n,v in needed["functions"].items()},
 "new_direct_domain":{"kinds":[63280,63281,63282],"parent_count_equals_broadcast_count":True,"rank_max":4,"original_nonoverlap_predicate":"dview_input_maybe_overlap == 0","broadcast_reduction_keeps_addition":True},
 "new_incoming_domain":{"kind":2,"dense_layout":"exact parent non-singleton strides; singleton zero stride becomes one","nondense_layout":"complete old contiguous work layout unchanged","original_incoming_obeys_contract_unchanged":True},
 "negative_controls":controls,"inputs":{n:pin(b) for n,b in inputs.items()},"all_inputs_unchanged":True,
 "native_compilation_executed":False,"Torch_executed":False,"numerical_tests_executed":False,"numerical_qualification_transferred":False}
 return candidate,proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B required")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 candidate,proof=compose(a.parent);out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False)
 raw=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode()
 (out/"aggregate.hepta").write_bytes(candidate);(out/"source-admission.json").write_bytes(raw)
 need(read(out/"aggregate.hepta")==candidate and read(out/"source-admission.json")==raw,"complete output readback")
 print(json.dumps({k:proof[k] for k in ("status","source","functions","original_functions_unchanged","maximum_SSA_slot")}),flush=True)
if __name__=="__main__":main()

