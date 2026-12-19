#!/usr/bin/env python3
"""Check the complete producer-reader derivation without touching an H runtime."""
import argparse,ast,hashlib,importlib.util,json,stat,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--expected-source-lock-sha256",required=True);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 lock_raw=(HERE/"source-lock.json").read_bytes();need(pin(lock_raw)["sha256"]==a.expected_source_lock_sha256,"full external source-lock identity");lock=json.loads(lock_raw)
 need({p.name for p in HERE.iterdir() if p.is_file()}==set(lock["files"])|{"source-lock.json"},"whole new source population")
 for name,want in lock["files"].items():
  file=HERE/name;st=file.lstat();need(file.is_file() and not file.is_symlink() and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o644 and pin(file.read_bytes())==want,"whole bound source mode and bytes")
  if name.endswith(".py"):compile(file.read_bytes(),str(file),"exec",dont_inherit=True,optimize=0)
 D=types.ModuleType("whole_derivation");exec(compile((HERE/"derive_current.py").read_bytes(),str(HERE/"derive_current.py"),"exec",dont_inherit=True),dict(D.__dict__,__file__=str(HERE/"derive_current.py")))
 spec=importlib.util.spec_from_file_location("whole_derivation_verified",HERE/"derive_current.py");D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
 policy=json.loads((HERE/"current-policy.json").read_bytes());rows=[];controls=[]
 def rejected(name,f):
  try:f()
  except (ValueError,AssertionError,KeyError) as e:controls.append(dict(name=name,status="REJECTED",error=str(e)));return
  raise AssertionError("corruption accepted: "+name)
 for kind,name in (("build","build.py"),("resource","resource_build.py")):
  original=(HERE/("basis-"+name)).read_bytes();raw,proof=D.derive(original,kind,policy["package"])
  need(raw==(HERE/("read-"+name)).read_bytes() and proof==json.loads((HERE/(kind+"-reader-inverse.json")).read_bytes()),"whole actual source derivation")
  need(D.inverse(raw,proof)==original,"whole original producer exact inverse")
  nodes=lambda b:{n.name:ast.get_source_segment(b.decode(),n) for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  before,after=nodes(original),nodes(raw)
  need(set(before)==set(after) and all(before[n]==after[n] for n in before if n not in ("save","main")),"all original primitive reader/inventory definitions remain byte exact")
  for n in ast.walk(ast.parse(raw)):
   if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name):
    need(not(n.func.value.id=="P" and n.func.attr in ("execute","observation")),"no workload or resource sampler invocation")
  if kind=="resource":
   def budget(b):
    return next(ast.literal_eval(n.value) for n in ast.parse(b).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="LIMITS" for t in n.targets))
   need(budget(original)==budget(raw) and budget(raw)["timeout_seconds"]==3600 and budget(raw)["startup_disk_bytes"]==8589934592 and budget(raw)["startup_memory_bytes"]==3221225472,"all original resource budget constants unchanged")
  rejected(kind+"_changed_original",lambda o=original,k=kind:D.derive(b"!"+o[1:],k,policy["package"]))
  rejected(kind+"_changed_derived",lambda b=raw,p=proof:D.inverse(b+b"\n",p))
  damaged=json.loads(json.dumps(proof));damaged["edits"][0]["after"]+=" "
  rejected(kind+"_damaged_full_context",lambda b=raw,p=damaged:D.inverse(b,p))
  rows.append(dict(kind=kind,original=pin(original),derived=pin(raw),edits=len(proof["edits"]),whole_original_inverse=True))
 # The public API requires explicit external pins, rather than self-admitting a changed policy.
 cp=types.ModuleType("current_pair_checked");cp.__file__=str(HERE/"current_pair.py");exec(compile((HERE/"current_pair.py").read_bytes(),cp.__file__,"exec",dont_inherit=True),cp.__dict__)
 rejected("wrong_policy_pin",lambda:cp.Inputs().read(HERE/"current-policy.json","0"*64))
 rejected("wrong_reader_source_lock",lambda:cp.source(cp.Inputs(),pin((HERE/"current-policy.json").read_bytes())["sha256"],"0"*64))
 need(len(controls)==8,"all eight real source corruptions executed")
 records=policy["original_records"];need(len(records)==32 and records["build/report.json"]==cp.PAIR and records["build/source/source-admission.json"]==cp.PROOF,"actual whole paired/source records bound")
 report=dict(schema="heptatorch.original35.common3700.current-reader.source-check.v1",status="PASS_COMPLETE_PRODUCER_READER_SOURCE_ONLY",
  source_inputs=len(lock["files"])+1,source_lock=pin(lock_raw),complete_inverses=rows,negative_controls=controls,
  actual_source_admission_executed=False,actual_pair_replayed=False,native_or_Torch_started=False,
  current_3700_source_pair_resource_gate_pending=True,canonical800_complete_inverse_still_required=True,
  same_image_F64_1124_1175_188_11_still_required=True,original_206_221_2829_and35_16365_still_required=True,
  original14_Owner_lifecycle_and_numeric_predicates_unchanged=True,original_fourteen_field_qualification=False,
  original35_numerically_qualified=False,full_PyTorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],source_inputs=report["source_inputs"],complete_inverses=len(rows),negative_controls=len(controls),original35_numerically_qualified=False),sort_keys=True))
if __name__=="__main__":main()
