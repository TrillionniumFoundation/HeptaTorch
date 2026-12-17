#!/usr/bin/env python3
"""Full original source inverses and exact recorded-warning controls, without Torch."""
import argparse,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
OLD=ROOT/"tests/current_f64_sgd_strided_v1"
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary complete source")
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable source")
 return raw
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def inverse(raw,new,spec,label):
 need(pin(raw)==spec["original"] and pin(new)==spec["derived"],label+" complete pins")
 forward=raw.decode()
 for a,b,n in spec["edits"]:
  need(forward.count(a)==n and b not in forward,label+" forward");forward=forward.replace(a,b)
 recovered=new.decode()
 for a,b,n in reversed(spec["edits"]):
  need(recovered.count(b)==n,label+" reverse");recovered=recovered.replace(b,a)
 need(forward.encode()==new and recovered.encode()==raw,label+" whole original inverse")
 return dict(original=pin(raw),derived=pin(new),whole_original_inverse=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source admission")
 a.output.mkdir(parents=True,exist_ok=False)
 lock=json.loads(read(HERE/"inputs-lock.json"))
 own=("cases.py","cases.json","reference.py","collect_reference.py","reference_stage.py","reference_preflight.py","reference-derivation.json","warning_admission.py","warning-lock.json","warning-derivation.json","inputs-lock.json")
 paths={ROOT/path for path in lock["inherited_sources"]}|{HERE/name for name in own}
 before={str(path):pin(read(path)) for path in sorted(paths)}
 for path,expected in lock["inherited_sources"].items():need(before[str(ROOT/path)]["sha256"]==expected,"full inherited source "+path)
 # Execute the original complete source admission without relocating its own HERE.
 previous=module(OLD/"reference_preflight.py","strided56_original_source_preflight")
 argv=sys.argv[:]
 try:
  sys.argv=[str(OLD/"reference_preflight.py"),"--output",str(a.output/"original-v1-source")]
  previous.main()
 finally:sys.argv=argv
 original_report=json.loads(read(a.output/"original-v1-source/report.json"))
 need(original_report["status"]=="PASS_COMPLETE_REFERENCE_SOURCE_ONLY","entire original numerical source check")
 origins=json.loads(read(HERE/"warning-derivation.json"));proofs={}
 for key,name in (("reference","reference.py"),("warning_admission","warning_admission.py")):
  item=origins[key];proofs[key]=inverse(read(ROOT/item["original_path"]),read(HERE/name),item,key)
 for name,item in origins["unchanged_files"].items():
  need(read(HERE/name)==read(OLD/name) and pin(read(HERE/name))==item,"whole unchanged original execution source "+name)
 raw=read(OLD/"inputs-lock.json");old=json.loads(raw);restored=copy.deepcopy(lock)
 need(set(old["inherited_sources"])<=set(restored["inherited_sources"]),"no deleted original input")
 for path,item in old["inherited_sources"].items():need(restored["inherited_sources"][path]==item,"every original inherited pin unchanged")
 for path in set(restored["inherited_sources"])-set(old["inherited_sources"]):del restored["inherited_sources"][path]
 scope=restored.pop("warning_successor_scope")
 need(scope["original_strict_stderr_unchanged"] and scope["original_TORCH_WARN_ONCE_unchanged"] and scope["full_original_population_unchanged"],"explicit additive warning scope")
 need((json.dumps(restored,indent=2)+chr(10)).encode()==raw,"entire original input lock restored")
 warning=module(HERE/"warning_admission.py","strided56_actual_warning_metadata")
 spec=warning.lock();cases=module(HERE/"cases.py","strided56_frozen_cases");rows=cases.cases()
 need(cases.digest(rows)==lock["cases_sha256"] and len(rows)==56 and sum(len(r["actions"]) for r in rows)==392,"entire original literal56/392")
 sample=next(r for r in rows if r["recipe"]["shape"]==[2,1,2,3] and r["recipe"]["strides"]==[1,0,6,2])
 expected=spec["warning"];raw=bytes.fromhex(expected["formatted_hex"])
 record=dict(case_id=sample["id"],action="backward0",message=expected["message"],message_type_module="builtins",message_type_name="UserWarning",category_module="builtins",category_qualname="UserWarning",category_name="UserWarning",filename=expected["filename"],lineno=expected["lineno"],line=None,file_is_none=True,source_is_none=True,formatted=raw.decode(),formatted_bytes=len(raw),formatted_sha256=hashlib.sha256(raw).hexdigest(),formatted_hex=raw.hex())
 warning.validate_record(record,sample,"backward0",spec)
 event=dict(action="backward0",status="success",native_status=0,warnings=[record],after={key:dict(snapshot=dict(shape=[2,1,2,3],strides=[1,0,6,2],numel=12)) for key in ("leaf","leaf_gradient")})
 warning.validate_event(event,sample,spec)
 rejected=[]
 def refuse(label,call):
  try:call()
  except ValueError as error:rejected.append(dict(name=label,rejected=True,error=str(error)))
  else:raise ValueError("warning corruption accepted: "+label)
 for label,key,value in [("message","message",expected["message"]+"x"),("category","category_qualname","RuntimeWarning"),("line-number","lineno",1114),("filename","filename",expected["filename"]+".other"),("source-object","source_is_none",False),("extra-byte","formatted",raw.decode()+"x"),("line-attribute","line",expected["source_line"])]:
  changed=dict(record);changed[key]=value;refuse(label,lambda changed=changed:warning.validate_record(changed,sample,"backward0",spec))
 changed=dict(record,unexpected="full fields required");refuse("extra-field",lambda:warning.validate_record(changed,sample,"backward0",spec))
 for key,value in [("shape",[2,2,1,3]),("strides",[6,6,3,1]),("numel",0)]:
  changed=copy.deepcopy(sample);changed["recipe"][key]=value
  refuse("wrong-"+key,lambda changed=changed:warning.validate_record(record,changed,"backward0",spec))
 changed=copy.deepcopy(event);changed["status"]="error";refuse("warning-on-error",lambda:warning.validate_event(changed,sample,spec))
 changed=copy.deepcopy(event);changed["action"]="sgd";refuse("outside-backward",lambda:warning.validate_event(changed,sample,spec))
 changed=copy.deepcopy(event);changed["after"]["leaf_gradient"]["snapshot"]["strides"]=[6,6,3,1]
 refuse("wrong-actual-gradient",lambda:warning.validate_event(changed,sample,spec))
 item=spec["Torch_sources"][0];actual=read(ROOT/item["repository_path"])
 refuse("changed-Torch-source",lambda:warning.pinned(actual[:-1],item,"reject whole source mismatch"))
 refuse("missing-complete-warning-population",warning.collector_complete)
 reference=module(HERE/"reference.py","strided56_complete_warning_reference")
 need(reference.DERIVATION["whole_original_reference_inverse"] and reference.DERIVATION["warning_admission"]["whole_previous_effective_source_inverse"] and reference.scope["DERIVATION"]["entire_original_source_inverse"],"all original complete Oracle source layers")
 need(reference.scope["source"].count("fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)")==1,"same mandatory original lock")
 stage=module(HERE/"reference_stage.py","strided56_whole_original_stage")
 need(stage.DERIVATION["whole_original_source_inverse"],"complete original three-stage process")
 for path in paths:
  if path.suffix==".py":compile(read(path),str(path),"exec",dont_inherit=True,optimize=0)
 need("torch" not in sys.modules,"no Torch source-stage execution")
 after={str(path):pin(read(path)) for path in sorted(paths)};need(before==after,"all complete source bytes unchanged")
 report=dict(schema="heptatorch.current3151.strided56.warning-source.v2",status="PASS_COMPLETE_SOURCE_AND_WARNING_CONTROLS",inputs_before=before,inputs_after=after,original_source_report=pin(read(a.output/"original-v1-source/report.json")),complete_inverses=proofs,complete_original_input_lock_inverse=True,controls=rejected,control_count=len(rejected),counts=cases.COUNTS,reference_derivation=reference.DERIVATION,all_complete_inputs_unchanged=True,metadata_fixture_only=True,actual_Torch_executed=False,actual_native_executed=False,numerical_qualification=False,first_strict_failure_reclassified=False)
 (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+chr(10))
 print(json.dumps(dict(status=report["status"],sources=len(before),controls=len(rejected),cases=56,events=392)),flush=True)
if __name__=="__main__":main()
