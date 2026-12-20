"""Observe the unchanged predicate proof and its exact failing abstract state."""
import argparse,hashlib,json,os,stat,sys,traceback,types
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("predicate observation: "+message)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--basis",type=Path,required=True);p.add_argument("--source",type=Path,required=True)
 p.add_argument("--sha256",required=True);p.add_argument("--functions",type=int,required=True)
 p.add_argument("--canonical",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 args=p.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
 raw_inputs={};identities={}
 def physical(path):
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"complete regular input")
  return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 def bind(path,pin=None):
  path=Path(path).absolute();before=physical(path);raw=path.read_bytes()
  need(before==physical(path) and (pin is None or sha(raw)==pin),"stable whole pinned read")
  key=str(path)
  if key in raw_inputs:need(raw_inputs[key]==raw and identities[key]["physical"]==before,"full unchanged input")
  else:raw_inputs[key]=raw;identities[key]=dict(bytes=len(raw),sha256=sha(raw),physical=before)
  return raw
 def save(name,value):
  with (out/name).open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
 bind(Path(__file__).resolve())
 api=types.ModuleType("frozen_predicate_api");api.__file__=str(args.basis.resolve()/"api.py")
 exec(compile(bind(Path(api.__file__)),api.__file__,"exec",dont_inherit=True,optimize=0),api.__dict__)
 M,C,FROZEN,contents=api.load(bind)
 frozen_class=FROZEN.GuardVM
 engine_path=Path(__file__).resolve().parent/"predicate_vm.py"
 engine_raw=bind(engine_path)
 ledger=json.loads(bind(engine_path.parent/"expression-domain-derivation.json"))
 need(sha(engine_raw)==ledger["derived"]["sha256"],"complete independent engine")
 inverse=engine_raw
 for row in reversed(ledger["edits"]):
  at=row["offset"];before=row["before"].encode();after=row["after"].encode()
  need(inverse[at:at+len(after)]==after,"whole engine inverse anchor")
  inverse=inverse[:at]+before+inverse[at+len(after):]
 need(sha(inverse)==FROZEN.complete_source_inverse["derived_sha256"]
      and inverse==bind(engine_path.parent/"frozen_guard_derived.py"),"exact whole inverse to unchanged frozen evaluator")
 G=types.ModuleType("independent_scan_predicate_expression_v1");G.__file__=str(engine_path);sys.modules[G.__name__]=G
 exec(compile(engine_raw,str(engine_path),"exec",dont_inherit=True,optimize=0),G.__dict__)
 need(FROZEN.GuardVM is frozen_class,"frozen class not replaced")
 component_path=Path(__file__).resolve().parent/"typed_scan_predicates.py"
 P=types.ModuleType("independent_typed_scan_proof_v1");P.__file__=str(component_path)
 exec(compile(bind(component_path),str(component_path),"exec",dont_inherit=True,optimize=0),P.__dict__)
 source=bind(args.source,args.sha256)
 canonical=bind(args.canonical,"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 a=C.functions(source);h=C.functions(canonical)
 need(len(a)==args.functions and len(h)==800,"whole function denominators")
 def serial(v):
  if isinstance(v,(G.PredicateWord,G.PredicateBoolean)):return G.predicate_serial(v)
  if isinstance(v,G.Symbol):return dict(symbol=v.name,offset=v.offset,minimum=v.minimum,maximum=v.maximum)
  if isinstance(v,G.UndecidedBoolean):return dict(abstract_boolean=[False,True])
  if isinstance(v,(list,tuple)):return [serial(x) for x in v]
  if isinstance(v,dict):return {str(k):serial(x) for k,x in v.items()}
  if v is None or type(v) in (str,int,float,bool):return v
  return dict(python_type=type(v).__name__)
 observed=[];completed={}
 def observer(frame,event,arg):
  if event=="exception" and isinstance(arg[1],ValueError):
   local=frame.f_locals
   if frame.f_code.co_name=="run" and isinstance(local.get("self"),G.GuardVM):
    vm=local["self"]
    observed.append(dict(exception=str(arg[1]),python_line=frame.f_lineno,
     function=local.get("name"),block=local.get("block"),instruction=local.get("line"),
     operation=local.get("op"),target=local.get("target"),result_type=local.get("kind"),
     args=serial(local.get("args")),values=serial(local.get("values")),
     complete_vm_evidence=serial(vm.evidence())))
   if frame.f_code.co_name=="prove" and frame.f_code.co_filename==P.__file__:
    for key in ("root","dtype","requires","outcome","geometry","base","composed","rows"):
     if key in local:completed[key]=serial(local[key])
  return observer
 status="PASS_TYPED_SCAN_PREDICATE_COMPONENT";code=0
 sys.settrace(observer)
 try:
  proof=P.prove(a,G,M["lemmas"])
 except Exception as error:
  code=1;status="FAIL_TYPED_SCAN_PREDICATE_COMPONENT"
  proof=dict(exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 finally:sys.settrace(None)
 save("result.json",dict(status=status,source_sha256=sha(source),source_functions=len(a),result=proof,
  original_guard_unchanged=True,independent_expression_engine_executed=True,original_predicates_unchanged=True,native_executed=False,
  Torch_executed=False,source33_qualified=False,default_promoted=False))
 save("complete-exception-observations.json",dict(events=observed,completed=completed,
  observation_only=True,guard_state_or_code_modified=False))
 names=sorted({r["function"] for r in observed if r.get("function")})
 bodies=out/"observed-bodies";bodies.mkdir()
 for name in names:(bodies/(name+".hepta")).write_bytes(a[name])
 for path in list(raw_inputs):bind(Path(path))
 save("complete-input-identities.json",dict(files=identities,input_count=len(identities),
  full_bytes_modes_and_physical_identities_rechecked=True))
 report=dict(status=status,source_sha256=sha(source),functions=len(a),observed_exception_frames=len(observed),
  observed_functions=names,original_input_count=len(identities),source33_qualified=False)
 save("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
