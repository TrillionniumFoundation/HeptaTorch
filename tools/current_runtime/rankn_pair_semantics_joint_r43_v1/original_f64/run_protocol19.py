#!/usr/bin/env python3
"""Explicit original19 outcome migration, retaining the original negative result.

This executes the frozen migrated comparison and its complete recorded replay.
It does not replace source33 admission, the original1175 result, or default gates.
"""
import argparse,ast,hashlib,importlib,json,stat,sys,traceback,types
from pathlib import Path
IMAGE="374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93"
SOURCE="372fbff2a251633be2d34751c8011e9485ceb75e794ef503aeae8060a4337751"
ORIGINAL_NATIVE="8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb"
MIGRATED_NATIVE="a7dc46b110fae32971ea6ed23d944fb17d3700b78798684da97ddc92cc313fd9"
ORIGINAL_REPORT="f3d14c1b5457de87a4c0a9bd0ef48899b2a1af25613c90467ec62fffe9ea86f0"
SOURCE33="6216d840464beb715e6bb988bacb93ceffc72774aa9d84000d161cb853c4757a"
HELPERS={
 "tests/f64_half_controls/native.py":"6076b895a3d2dda2c47cc17339db63bb05a664e65df993e26c92024706255bf9",
 "tests/f64_half_controls/owner.py":"f6b366590cea8c983a2040ebe89a4e71b4731dfe60a89a1e44e76d0d2bf17329",
 "tests/f64_half_controls/reader.py":"f9f57f3156469a97311dd391f18b440a2c7938154360b4bf47ef96623227782c",
 "tests/f64_grad_factory_control/native.py":"f5b05091a216a1d6f014f244ad72351335d15ff33c0c4a703cf07921d878c32f",
 "tests/f64_grad_factory_control/owner.py":"4befcae99745ebe0b637cd7321777f10f1948a0a8598660b2df0f80dfeaf7059",
 "tests/f64_grad_factory_control/reader.py":"6012c850fbd5c9559696606be07916865b60c20e17291f0ef556a8b5d5e84fae",
 "tests/numeric_predicates/native.py":"c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d",
 "tests/half_logical/native.py":"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def physical(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"physical ordinary single-link input")
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
class Inputs:
 def __init__(self):self.rows={}
 def bind(self,path,expected=None):
  path=Path(path).absolute();before=physical(path);b=path.read_bytes()
  need(before==physical(path),"input physical identity through read")
  need(expected is None or sha(b)==expected,"fixed SHA "+str(path))
  row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(path.stat().st_mode),physical9=before)
  if str(path)in self.rows:need(self.rows[str(path)]==row,"unchanged repeated input")
  self.rows[str(path)]=row;return b
 def recheck(self):
  for p,row in list(self.rows.items()):self.bind(Path(p),row["sha256"])
def save(p,obj):
 b=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n").encode();p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 return dict(bytes=len(b),sha256=sha(b))
def body(raw,name):
 n=next(n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
 return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def imported_inputs(C,inputs):
 for m in list(sys.modules.values()):
  name=getattr(m,"__file__",None)
  if name:
   p=Path(name).absolute()
   if p.is_relative_to(C)and p.is_file()and p.suffix==".py":inputs.bind(p)
def factory_owner_inverse(C,H,inputs,original,migrated):
 P=C/"tests/f64_grad_factory_control"
 proof=json.loads(inputs.bind(P/"owner-derivation.json"))
 basis=inputs.bind(P/"basis-native.py",proof["original_file_sha256"])
 inverse=json.loads(inputs.bind(P/"derived-native-inverse.json"))
 need(sha(migrated)==inverse["derived_sha256"],"complete frozen migration observer")
 restored=migrated
 for e in reversed(inverse["replacements"]):
  a,b=e["before"].encode(),e["after"].encode()
  need(restored.count(b)==e["count"],"entire migrated observer inverse count")
  restored=restored.replace(b,a,e["count"])
 need(restored==basis,"whole historical migration inverse")
 before=body(basis,"OwnerModel");actual=body(inputs.bind(P/"owner.py"),"OwnerModel")
 need(body(original,"OwnerModel")==body(migrated,"OwnerModel")==before,"current and frozen complete original owner class")
 need(sha(before)==proof["original_class_sha256"]and sha(actual)==proof["derived_class_sha256"],"fixed whole owner classes")
 recovered=actual
 for e in reversed(proof["replacements"]):
  a,b=e["before"].encode(),e["after"].encode()
  need(recovered.count(b)==e["count"],"declared owner derivation replacement")
  recovered=recovered.replace(b,a,e["count"])
 need(recovered==before,"entire owner inverse retains all84 fields/all8 inventories")
 return dict(proof=proof,whole_historical_observer_inverse=inverse,current_original_class_unchanged=True,
             source_runtime_admission=False,owner_assertions_reapplied_to_complete_native_bytes=True)
def companion(C,D,name,folder,inputs,output):
 reader=importlib.import_module(folder+".reader")
 ref=reader.read_reference(D/name/"reference",D/name/"reference-execution",inputs)
 locator=dict(schema="heptatorch.root64.strict-companion-locator.v1",reference_directory=str(D/name/"reference"),
              reference_execution=str(D/name/"reference-execution"),reference_sha256=ref["report_sha256"],
              process_sha256=sha(inputs.bind(D/name/"reference-execution"/"process.json")),
              reader_sha256=sha(inputs.bind(C/"tests"/folder/"reader.py")),
              source_namespace=str(C),strict_original_eleven_provenance_checks=True,native_executed=False)
 pin=save(output/(name+"-reference-locator.json"),locator)
 ref["locator_sha256"]=pin["sha256"];ref["locator"]=locator
 return ref
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for arg in ("consumer","historical-consumer","native","original-f64-output","companion-reference","source33-report","output"):ap.add_argument("--"+arg,type=Path,required=True)
 A=ap.parse_args();C=A.consumer.resolve(strict=True);H=A.historical_consumer.resolve(strict=True);N=A.native.resolve(strict=True);D=A.output.absolute();D.mkdir(parents=True,exist_ok=False)
 inputs=Inputs();report=dict(schema="heptatorch.root64.protocol19.explicit-domain-migration.v1",status="FAIL",
  original_control_positions=19,original_negative_result_unchanged=True,source33_admitted=False,default_admitted=False,
  original35_qualified=False,full_project_status="HOLD",full_pytorch_rewrite_complete=False,failures=[])
 try:
  inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve(strict=True))
  inputs.bind(N/"heptatorch",IMAGE);inputs.bind(N.parent/"source/runtime.hepta",SOURCE)
  original=inputs.bind(C/"tests/f64_view/native.py",ORIGINAL_NATIVE)
  migrated=inputs.bind(H/"tests/f64_view/native.py",MIGRATED_NATIVE)
  old,new=body(original,"packet_controls"),body(migrated,"packet_controls")
  need(original.count(old)==migrated.count(new)==1 and migrated.replace(new,old,1)==original,"one full function inverse recovers every original observer byte")
  binding=dict(original_file=dict(bytes=len(original),sha256=sha(original)),migrated_file=dict(bytes=len(migrated),sha256=sha(migrated)),
    replacements=[dict(count=1,before=old.decode(),after=new.decode())],whole_original_inverse=True,
    original_inputs_and_remaining_observer_bytes_unchanged=True)
  save(D/"packet-function-binding.json",binding);(D/"original-native.py").write_bytes(original);(D/"migrated-native.py").write_bytes(migrated)
  for rel,want in HELPERS.items():inputs.bind(C/rel,want)
  sys.path.insert(0,str(C/"tests"))
  native=importlib.import_module("f64_view.native");run=importlib.import_module("f64_view.run")
  half=importlib.import_module("f64_half_controls.native");factory=importlib.import_module("f64_grad_factory_control.native")
  owner=importlib.import_module("f64_half_controls.owner")
  runraw=inputs.bind(C/"tests/f64_view/run.py")
  for name,want in {"references":"40f1eb731232fb1daef1da7396fa4b8ef7f3c853745a629d9c5149508a6f81cf","execute_plan":"89d7393f2fb4dbbcdc976d15b9969102333de9ffc161ccf0a72b2f6e97a631a3"}.items():
   need(sha(body(runraw,name))==want,"entire original reference/execution algorithm unchanged")
  report["owner_proofs"]=dict(half=owner.admit(inputs),factory=factory_owner_inverse(C,H,inputs,original,migrated))
  oldreport=json.loads(inputs.bind(A.original_f64_output/"report.json",ORIGINAL_REPORT))
  need(len(oldreport["results"])==1175 and sum(r["status"]=="PASS"for r in oldreport["results"])==1174,"old complete1175 still has its original one failure")
  oldfail=[r for r in oldreport["results"]if r["status"]!="PASS"];need(len(oldfail)==1 and oldfail[0]["name"]=="packet-controls","unchanged historical negative failure")
  report["old_original_negative_result"]=oldfail[0]
  S=json.loads(inputs.bind(A.source33_report,SOURCE33))
  report["source33_original_report"]=dict(sha256=SOURCE33,status=S.get("status"),source33_admitted=False)
  original_ref,families,plans=run.references(Path(oldreport["reference_directory"]),Path(oldreport["reference_process_directory"]),inputs)
  plan=next(p for p in plans if p[0]=="packet-controls")
  need(plan[1] is native.packet_controls and len(plan[2])==1,"one exact original control recipe")
  recovery=json.loads(inputs.bind(A.companion_reference/"report.json"))
  need(recovery["status"]=="PASS_STRICT_REFERENCE_CAPSULES_WITH_ORIGINAL_LOCATOR_COLLISIONS_PRESERVED" and recovery["old_locators_modified"]is False,"complete pre-spawn intent/readback and explicit original locator collision evidence")
  report["original_reference_runner_recovery"]=recovery
  ref=dict(plan[3]);ref["f64_half_controls_reference"]=companion(C,A.companion_reference,"half2","f64_half_controls",inputs,D)
  ref["f64_grad_factory_reference"]=companion(C,A.companion_reference,"factory1","f64_grad_factory_control",inputs,D)
  ref["f64_half_controls_helper"]=half;ref["f64_grad_factory_helper"]=factory
  admission=dict(status="HOLD_SOURCE33",source_sha256=SOURCE,source33_report_sha256=SOURCE33,source33_admitted=False,default_admitted=False,
    owner_class_inverses_verified=True,numerical_comparison_independently_executed=True)
  ref["f64_half_controls_source_admission"]=dict(admission);ref["f64_grad_factory_source_admission"]=dict(admission)
  space=dict(native.__dict__);exec(compile(new,str(H/"tests/f64_view/native.py")+"::packet_controls","exec"),space)
  migrated_plan=("protocol19-migration",space["packet_controls"],plan[2],ref)
  imported_inputs(C,inputs)
  wire=native.load_wire(C,inputs.bind)
  saved=run.execute_plan(N,D,migrated_plan,wire,inputs,False)
  replay=run.execute_plan(N,D,migrated_plan,wire,inputs,True)
  report.update(observation=saved,replay=replay,exact_dictionary_replay=saved==replay,native_executed=True,
   Torch_executed_by_this_controller=False,original1124_tensor_population_modified=False,
   strict_reference_qualified=bool(original_ref["strict_reference_qualified"] and families["strict_reference_qualified"]),
   companion_references={k:dict(report_sha256=ref[k]["report_sha256"],locator_sha256=ref[k]["locator_sha256"],strict_custody=ref[k]["custody"])for k in ("f64_half_controls_reference","f64_grad_factory_reference")})
  need(saved==replay,"all numerical/owner/lifetime/mapping/EOF predicates reproduce complete dictionary")
  need(saved["status"]=="PASS","complete migrated comparison failed; original failure retained")
  res=saved["result"];proof=res["half_control_successors"]
  need(res["controls"]==19 and res["retained_original_refusals"]==14 and res["registered_conv_bias_dtype_refusals"]==2
       and res["actual_successful_Half_views"]==2 and res["explicit_successful_F64_requires_grad_factory"]==1
       and res["original_nineteen_refusals_all_passed"]is False and proof["explicit_changed_outcomes"]==5,"explicit full19 partition")
  need(proof["census"]==dict(frames=102,owner_reads=87,mapping_reads=4),"unchanged predeclared complete physical census")
  inputs.recheck();report.update(status="PASS_PROTOCOL19_PHYSICAL_DOMAIN_MIGRATION_SOURCE_HOLD",all_inputs_unchanged=True,
   retained_original_refusals=14,registered_dtype_refusals=2,successful_Half_BF16_views=2,successful_F64_grad_factory=1,
   explicit_changed_outcomes=5,original_nineteen_refusals_all_passed=False)
 except BaseException as e:report["failures"].append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 report["inputs"]=inputs.rows;report["image_sha256"]=IMAGE;report["source_sha256"]=SOURCE
 pin=save(D/"report.json",report);print(json.dumps(dict(status=report["status"],report=pin,failures=report["failures"])),flush=True)
 return 0 if report["status"]=="PASS_PROTOCOL19_PHYSICAL_DOMAIN_MIGRATION_SOURCE_HOLD"else 2
if __name__=="__main__":raise SystemExit(main())
