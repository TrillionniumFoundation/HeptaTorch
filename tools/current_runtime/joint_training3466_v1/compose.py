#!/usr/bin/env python3
"""Compose the exact owned rank-n optimizer, class-index losses, and I64 argument repair."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[2]
PARENT={"bytes":11188689,"sha256":"e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf"}
JOINT3444={"bytes":11250197,"sha256":"db68c77240d2d048de1ac3da3a7769144c6ca3b499af53d5888e140e0e50e3f7"}
RANKN3449={"bytes":11246732,"sha256":"c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb"}
JOINT="tools/current_runtime/joint_adam_ce3444_v1"
RANKN="tools/current_runtime/owned_rankn_adam3427_v1"
I64="tools/current_runtime/training_fma3395_int64_argument_v1"
CE="tools/current_runtime/class_index_cross_entropy_v2"
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(path))
 return raw
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec)
 sys.modules[name]=obj;spec.loader.exec_module(obj);return obj
def source_input_paths(repository=REPOSITORY):
 lock=json.loads(read(HERE/"basis-lock.json"))
 need(lock["schema"]=="heptatorch.joint-training3466.complete-basis.v1" and len(lock["files"])==29,"complete29 original inputs")
 return [HERE/"compose.py",HERE/"basis-lock.json"]+[Path(repository)/name for name in sorted(lock["files"])]
def source_inputs(repository):
 lock=json.loads(read(HERE/"basis-lock.json"));inputs={}
 for path in source_input_paths(repository):inputs[str(path.resolve())]=pin(read(path))
 for name,want in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained fixed basis")
  need(inputs[str((Path(repository)/rel).resolve())]==want,"entire fixed original basis "+name)
 return inputs
def compose(parent,repository=REPOSITORY):
 repository=Path(repository).resolve();parent=Path(parent);inputs=source_inputs(repository)
 raw=read(parent);need(pin(raw)==PARENT,"entire qualified3427 source parent")
 inputs[str(parent.resolve())]=PARENT
 J=module(repository/JOINT/"compose.py","joint3466_original_joint3444")
 R=module(repository/RANKN/"compose.py","joint3466_original_rankn3449")
 G=module(repository/I64/"graft.py","joint3466_original_i64_graft")
 joint_text,_,joint_proof=J.compose(parent,repository)
 rankn_text,_,rankn_proof,rankn_before=R.compose(parent)
 need(pin(joint_text)==JOINT3444 and joint_proof["functions"]==3444,"complete original joint3444 producer")
 need(pin(rankn_text)==RANKN3449 and rankn_proof["functions"]==3449,"complete original rankn3449 producer")
 expected_rankn=json.loads(read(repository/"reports/owned_rankn_adam3427_v1/source-and-build-v1/source-admission.json"))
 expected_before=json.loads(read(repository/"reports/owned_rankn_adam3427_v1/source-and-build-v1/complete-original-bodies.json"))
 need(rankn_proof==expected_rankn and rankn_before==expected_before,"entire actual rankn derivation and complete original bodies reproduced")
 A=R.checker();original=A.functions(raw.decode());joint=A.functions(joint_text);rankn=A.functions(rankn_text)
 rankn_changed={name for name in original if original[name]!=rankn[name]}
 joint_changed={name for name in original if original[name]!=joint[name]}
 rankn_added=set(rankn)-set(original);joint_added=set(joint)-set(original)
 need(len(original)==3427 and len(rankn_changed)==14 and len(joint_changed)==5 and len(rankn_added)==22 and len(joint_added)==17,"entire independent change populations")
 need(not rankn_changed&joint_changed and not rankn_added&set(joint) and not joint_added&set(rankn),"disjoint real HIA changes")
 need(all(joint[name]==original[name] for name in rankn_changed) and all(rankn[name]==original[name] for name in joint_changed),"each complete predecessor preserved in other component")
 candidate=joint_text
 for name in sorted(rankn_changed):
  need(candidate.count(original[name])==1,"one whole rankn predecessor "+name)
  candidate=candidate.replace(original[name],rankn[name],1)
 rankn_suffix="".join(rankn[name] for name in rankn if name in rankn_added)
 need(rankn_text.endswith(rankn_suffix),"whole rankn ordered suffix")
 candidate+=rankn_suffix
 before,after=G.bodies();target=G.NAME
 need(target not in rankn_changed|joint_changed|rankn_added|joint_added,"I64 argument change independent of optimizer/loss changes")
 need(original[target].encode()==before and candidate.count(before.decode())==1,"whole I64 predecessor in actual combined source")
 candidate=candidate.replace(before.decode(),after.decode(),1)
 current=A.functions(candidate)
 need(len(current)==3466 and set(current)==set(joint)|rankn_added,"all3466 complete declarations")
 need(current[target].encode()==after,"complete admitted I64 argument successor")
 for name in set(original)-(rankn_changed|joint_changed|{target}):
  need(current[name]==original[name],"all remaining original bodies preserved "+name)
 for name in rankn_changed|rankn_added:need(current[name]==rankn[name],"whole rankn implementation retained "+name)
 for name in joint_changed|joint_added:need(current[name]==joint[name],"whole CE implementation retained "+name)
 # Recover each complete independent source without reordering its suffix.
 restore_i64=candidate.replace(after.decode(),before.decode(),1)
 need(restore_i64.endswith(rankn_suffix),"whole rankn suffix retained")
 inverse_joint=restore_i64[:-len(rankn_suffix)]
 for name in sorted(rankn_changed,reverse=True):
  need(inverse_joint.count(rankn[name])==1,"one whole inverse rankn body "+name)
  inverse_joint=inverse_joint.replace(rankn[name],original[name],1)
 need(inverse_joint==joint_text,"every joint3444 source byte recovered")
 inverse_rankn=A.FUNCTION.sub(lambda m:"" if m[2] in joint_added else (original[m[2]] if m[2] in joint_changed else m[1]),restore_i64)
 need(inverse_rankn==rankn_text,"every rankn3449 source byte recovered")
 E=module(repository/CE/"compose.py","joint3466_original_ce_checker")
 B=E.load(repository/CE/"basis-dense-builder.py","joint3466_original_dense")
 C=E.load(repository/CE/"basis-call-checker.py","joint3466_original_calls")
 S=E.load(repository/CE/"basis-source-checker.py","joint3466_original_ssa")
 V=E.load(repository/CE/"basis-ssa-slot-checker.py","joint3466_original_slot")
 dense=B.parse_source(candidate.encode())
 need(dense["functions"]==3466 and not dense["imports"] and not dense["exports"] and {name:body.decode() for name,body in dense["definitions"].items()}==current,"original dense parser consumes every candidate byte")
 highest=0
 for name,body in current.items():
  S.check_function(name,body.encode());highest=max(highest,V.highest_slot(body.encode()))
 need(highest<=2047,"unchanged original2047 slot ceiling")
 calls=C.check_calls(original,current)
 A.verify_hia(current,rankn_changed|joint_changed|rankn_added|joint_added|{target})
 controls=[]
 at=candidate.index(current["owned_rankn_adam_counts"])
 try:B.parse_source((candidate[:at]+"\n"+candidate[at:]).encode())
 except ValueError as exc:
  need("unparsed HIA top-level bytes" in str(exc),"whole dense envelope rejection")
  controls.append({"name":"extra_top_level_separator","status":"REJECTED","error":str(exc)})
 else:raise ValueError("extra separator accepted")
 for missing in ("owned_rankn_adam_counts","classnll3410_backward"):
  damaged=dict(current);del damaged[missing]
  try:C.check_calls(original,damaged)
  except (ValueError,KeyError,AssertionError) as exc:controls.append({"name":"missing_"+missing,"status":"REJECTED","error":str(exc)})
  else:raise ValueError("missing function accepted "+missing)
 need(len(controls)==3,"all joint source corruption controls")
 for path,want in inputs.items():need(pin(read(path))==want,"complete source input unchanged "+path)
 need(not any(name=="torch" or name.startswith("torch.") for name in sys.modules),"no Torch import")
 report={"schema":"heptatorch.joint-training3466.source.v1","status":"PASS_COMPLETE_JOINT_TRAINING_SOURCE_ONLY","source":pin(candidate),"functions":3466,"parent":PARENT,
  "joint_parent":JOINT3444,"rankn_parent":RANKN3449,"whole_candidate_to_joint3444_inverse":True,"whole_candidate_to_rankn3449_inverse":True,
  "original_joint_and_rankn_producers_reexecuted":True,"complete_rankn_report_and_original_bodies_reproduced":True,
  "rankn_changed_functions":sorted(rankn_changed),"joint_changed_functions":sorted(joint_changed),"rankn_added_functions":sorted(rankn_added),"joint_added_functions":sorted(joint_added),
  "I64_argument":{"target":target,"before":pin(before),"after":pin(after),"whole_original_region_inverse":True,"candidate_changes_against_unrepaired_combination":[target]},
  "complete_call_ABI_and_DAG":calls,"all3466_original_SSA_checks":True,"highest_SSA_slot":highest,"original_SSA_ceiling":2047,
  "dense_envelope":{key:dense[key] for key in ("functions","blocks","instructions")},"original_joint_source_proof":joint_proof,
  "original_rankn_source_proof":rankn_proof,"joint_integration_corruption_controls":controls,"input_files":inputs,"all_inputs_unchanged":True,
  "native_application_executed":False,"native_compilation_executed":False,"fixed_torch_executed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
 delta="hia-asm.v1 hepta.hia.program.v8 joint_training3466_overlay\n"+"".join(current[name] for name in current if name in rankn_changed|joint_changed|rankn_added|joint_added|{target})
 return candidate,delta,report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,default=REPOSITORY);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 source,delta,proof=compose(a.parent,a.repository);a.output.mkdir(parents=True,exist_ok=False)
 for name,raw in (("aggregate.hepta",source.encode()),("overlay.hepta",delta.encode()),("source-admission.json",(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())):
  path=a.output/name
  with path.open("xb") as f:f.write(raw)
  need(read(path)==raw,"whole output readback")
 print(json.dumps({k:proof[k] for k in ("status","source","functions","highest_SSA_slot")}),flush=True)
if __name__=="__main__":main()
