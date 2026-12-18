#!/usr/bin/env python3
"""Compose dense CPU F32/F64 Adagrad; retain the complete fixed 3595 program."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"ordinary single-link input "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole stable input "+str(path))
 return raw
def load(name,label):
 spec=importlib.util.spec_from_file_location(label,HERE/name);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inputs():
 raw=read(HERE/"source-lock.json");lock=json.loads(raw)
 need(lock["schema"]=="heptatorch.owned-adagrad-dense.source-lock.v1" and lock["parent"]==PARENT,"complete source contract")
 expected={"emit.py","compose.py","contract.json","README.md","kernels.hepta","inherited-api.hepta","inherited-checks.hepta","wrappers.hepta","derivations.json",
           "basis-source-checker.py","basis-call-checker.py","basis-ssa-slot-checker.py","basis-dense-builder.py","basis-typed-checker.py",
           "official/adagrad.py","official/optimizer.py","official/PointwiseOpsKernel.cpp","official/source-identities.json"}
 need(set(lock["files"])==expected,"all source and checker files fixed")
 result={"source-lock.json":raw}
 for name in sorted(expected):
  result[name]=read(HERE/name);need(pin(result[name])==lock["files"][name],"whole frozen source input "+name)
 return lock,result
def compose(parent):
 lock,captured=inputs()
 E=load("emit.py","adagrad_source_emitter")
 for name,want in E.CHECKERS.items():need(pin(captured[name])==want,"unchanged original checker "+name)
 C=load("basis-call-checker.py","adagrad_source_calls")
 B=load("basis-dense-builder.py","adagrad_source_envelope")
 S=load("basis-source-checker.py","adagrad_source_ssa")
 A=load("basis-ssa-slot-checker.py","adagrad_source_slots")
 T=load("basis-typed-checker.py","adagrad_source_types")
 raw=read(parent);need(pin(raw)==PARENT,"complete fixed production parent")
 old,new,replaced,files,inverses=E.derive(raw,captured["kernels.hepta"])
 for name,text in files.items():need(captured[name]==text.encode(),"entire reproducible derived source "+name)
 need(lock["added_functions"]==list(new) and lock["changed_parent_functions"]==list(replaced),"exact declared additions and replacements")
 contract=json.loads(captured["contract.json"])
 need(contract["parent"]==PARENT and contract["optimizer_kind"]==5 and contract["new_opcodes"]==[],"fixed ordinary optimizer integration")
 before=B.parse_source(raw);need(before["functions"]==len(old)==3595 and {n:b.decode() for n,b in before["definitions"].items()}==old,"all original source bytes parsed")
 text=raw.decode()
 for name,body in replaced.items():
  need(text.count(old[name])==1,"one complete old routing body")
  text=text.replace(old[name],body,1)
 suffix="".join(new.values());text+=suffix
 now=C.functions(text);envelope=B.parse_source(text.encode())
 need(len(now)==envelope["functions"]==lock["functions"]==3633,"exact complete successor census")
 need({n:b.decode() for n,b in envelope["definitions"].items()}==now and set(now)==set(old)|set(new),"complete successor envelope and names")
 changed={n for n in old if now[n]!=old[n]}
 need(changed==set(replaced)=={"owned_optimizer_command","optimizer_audit_record"},"only two whole optimizer entry wrappers")
 for name in set(old)-changed:need(now[name]==old[name],"every other complete original function "+name)
 inverse=text[:-len(suffix)]
 for name,body in replaced.items():inverse=inverse.replace(body,old[name],1)
 need(inverse.encode()==raw,"whole 3595 parent byte inverse")
 highest=0
 for name,body in now.items():
  S.check_function(name,body.encode())
  slot=A.highest_slot(body.encode());need(slot<=2047,"original SSA slot ceiling "+name);highest=max(highest,slot)
 T.verify_hia(now,set(new)|changed)
 external=C.check_calls(old,now)
 oldmath=[n for n in old if n.startswith("rmsprop_math_")]
 need(len(oldmath)==16 and all(now[n]==old[n] for n in oldmath),"all original sixteen F32 RMSprop mathematical functions")
 need(now["command"]==old["command"] and now["state_header"]==old["state_header"],"ordinary command and default-dtype mechanism remain unchanged")
 controls=[]
 def rejects(name,check):
  try:check()
  except (ValueError,AssertionError) as error:controls.append(dict(name=name,status="REJECTED",error=str(error)))
  else:raise ValueError("source control incorrectly admitted: "+name)
 rejects("duplicate_Adagrad_function_original_dense_parser",lambda:B.parse_source((text+new["owned_adagrad_apply"]).encode()))
 missing=dict(now);del missing["owned_adagrad_apply"]
 rejects("missing_Adagrad_helper_original_call_gate",lambda:C.check_calls(old,missing))
 reverted=dict(now);reverted["owned_optimizer_command"]=old["owned_optimizer_command"]
 rejects("Adagrad_router_reverted",lambda:need(reverted["owned_optimizer_command"]==replaced["owned_optimizer_command"],"complete new router required"))
 altered=dict(now);altered["rmsprop_math_gradient"]=new["owned_adagrad_learning_rate"]
 rejects("previous_RMSprop_math_changed",lambda:need(altered["rmsprop_math_gradient"]==old["rmsprop_math_gradient"],"entire old mathematical implementation preserved"))
 need(len(controls)==4,"all four independent source controls")
 need(read(parent)==raw,"complete original source reread")
 for name,data in captured.items():need(read(HERE/name)==data,"complete implementation input reread "+name)
 report=dict(schema="heptatorch.owned-adagrad-dense.source.v1",status="PASS_COMPLETE_ADAGRAD_SOURCE_ONLY",
  parent=PARENT,source=pin(text),functions=len(now),parent_functions=3595,unchanged_parent_functions=3593,
  added_functions=list(new),changed_parent_functions=sorted(changed),complete_parent_byte_inverse=True,
  whole_parent_byte_inverse=True,all_original_SSA_checks=True,original_SSA_ceiling=2047,highest_SSA_slot=highest,
  original_max_block_arguments=16,all_new_typed_CFG_checks=True,complete_dense_envelope=True,
  dense_envelope={k:envelope[k] for k in ("functions","blocks","instructions")},original_call_ABI_and_DAG=True,
  unchanged_external_dependencies=external,complete_original_clone_inverses=inverses,
  unchanged_original_RMSprop_math_functions=16,old_optimizers_math_unchanged=True,old_public_matrix_qualification_not_transferred=True,
  new_optimizer_kinds=[5],new_opcodes=[],public_entry_opcodes=list(range(71,80)),state_mask=6,
  default_scalar_dtype_consumers_added=["Adagrad constructor step","Adagrad added-group lazy step"],
  full_torch_set_default_dtype_coverage=False,source_contract=contract,rejection_controls=controls,
  source_inputs={n:pin(v) for n,v in sorted(captured.items())},
  changed_functions={n:dict(before=pin(old[n]),after=pin(now[n])) for n in sorted(changed)},
  added_function_identities={n:pin(b) for n,b in new.items()},all_inputs_unchanged=True,
  native_compilation_executed=False,native_execution_performed=False,Torch_executed=False,numerically_qualified=False,
  inherited_numerical_qualification=False,full_PyTorch_rewrite_complete=False)
 return text.encode(),report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke checked Python -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
 with (a.output/"aggregate.hepta").open("xb") as f:f.write(raw)
 encoded=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with (a.output/"source-admission.json").open("xb") as f:f.write(encoded)
 need(read(a.output/"aggregate.hepta")==raw and read(a.output/"source-admission.json")==encoded,"whole source and report readback")
 print(json.dumps(dict(status=report["status"],source=report["source"],functions=report["functions"],source_admission=pin(encoded),
                      whole_parent_byte_inverse=True,new_functions=len(report["added_functions"]),controls=len(report["rejection_controls"]))),flush=True)
if __name__=="__main__":main()
