"""Verify the complete public source chain, cold-build all 42 HIA units and link."""
import argparse,copy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c

def pin(value):
 return {key:value[key]for key in("bytes","sha256")}

def verify_files(root,expected):
 c.need(len(expected)==60,"complete sixty-file source membership")
 for name,expected_pin in expected.items():
  c.read(root/c.relative(name),expected_pin)

def layout_report(path,directory,expected,direction,counts,idx):
 raw,receipt=c.read(path);value=c.parse(raw)
 c.need(value["status"]=="PASS"and value["direction"]==direction
  and value["external_calls_before_after"]==counts and value["source_files"]==60
  and value["net_moved_functions"]==934 and value["changed_functions"]==value["added_functions"]==[]
  and value["complete_aggregate_inverse"]and value["unchanged_unrelated_bodies"]
  and value["paired_frontend_unchanged"]and value["limits"]==idx["limits"]
  and value["native_executions"]==0,"complete original capacity layout derivation")
 c.need(set(value["outputs"])=={str(directory/c.relative(name))for name in expected},
        "complete capacity output membership")
 for path,record in value["outputs"].items():
  name=str(Path(path).relative_to(directory))
  c.need(set(record)=={"bytes","sha256","physical"}and set(record["physical"])==set(c.FIELDS),
         "complete original placement output identity")
  actual=c.read(Path(path),expected[name])[1]
  c.need({key:actual[key]for key in record}==record,"unchanged capacity outputs")
 return receipt,value

def compat_report(path,directory,expected,direction):
 raw,receipt=c.read(path);value=c.parse(raw)
 c.need(value["schema"]=="heptatorch.saved-error-compat.source-transform.r40.v1"
  and value["status"]=="PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM"
  and value["direction"]==direction and value["source_files"]==60
  and value["all60_whole_byte_inverse"]is True,"complete compatibility forward and inverse")
 c.need(set(value["output_files"])==set(expected),"complete compatibility output membership")
 for name,record in value["output_files"].items():
  c.need(record["path"]==str(directory/c.relative(name))and pin(record)==expected[name],
         "exact compatibility output path and content")
  c.read(directory/c.relative(name),record)
 return receipt,value

def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","root","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);root=c.direct(a.root);repo=c.direct(a.repository)
 idx=c.index(pkg,a.inputs_sha256);basis=repo/c.relative(idx["basis_namespace"])
 source=root/"candidate";qual=root/"source-qualification"
 c.need(root.is_dir()and not qual.exists()and not(root/"cold-qualification-v1").exists(),"fresh qualification")
 verify_files(source,idx["source_outputs"])
 raw,parent_pin=c.read(root/"pre-layout/restore-report.json");parent=c.parse(raw)
 c.need(parent["status"]=="PASS_EXACT_60_FILE_LEAF_SELFMUL_RECONSTRUCTION"and parent["restored_files"]==60
  and parent["whole_function_changes"]==4 and parent["new_helpers"]==[]
  and parent["full_inverse_matches_published_basis"]and parent["paired_frontend_unchanged"]
  and parent["all_source_bytes_and_nine_physical_fields_unchanged"],"complete published root64 predecessor")
 c.need(set(parent["outputs"])==set(idx["pre_layout_source_outputs"]),"all predecessor source outputs")
 for name,record in parent["outputs"].items():
  c.need(pin(record)==idx["pre_layout_source_outputs"][name]
   and c.read(root/"pre-layout"/c.relative(name),record)[1]==record,"unchanged complete predecessor")
 cap_pin,cap=layout_report(root/"capacity/apply-report.json",root/"capacity",idx["capacity_source_outputs"],
                          "before->after",[32701,32257],idx)
 cap_reverse_pin,cap_reverse=layout_report(root/"restored-pre-layout/apply-report.json",root/"restored-pre-layout",
                          idx["pre_layout_source_outputs"],"after->before",[32257,32701],idx)
 c.need(cap["source_check"]==idx["capacity_source_check"],"complete capacity source census")
 forward_pin,forward=compat_report(source/"apply-report.json",source,idx["source_outputs"],"forward")
 reverse_pin,reverse=compat_report(root/"restored-capacity/apply-report.json",root/"restored-capacity",
                                  idx["capacity_source_outputs"],"reverse")
 for value in(forward,reverse):
  c.need(set(value["proof"]["changed_functions"])=={"partial_command","dtype_original_object_command"}
   and value["proof"]["changed_units"]==["scan3920v1_21"],"exact two whole-function changes in one unit")
 builder=c.module(source/"tools/current_runtime/build.py",idx["source_outputs"]["tools/current_runtime/build.py"],
                  "saved_error_public_builder")
 manifest=c.parse(c.read(source/"tools/current_runtime/source/manifest.json",idx["products"]["manifest"])[0])
 def bind(path,digest):
  raw,_=c.read(path);c.need(c.sha(raw)==digest,"manifest-bound source");return raw
 runtime,units,summary=builder.check_sources(manifest,source/"tools/current_runtime/source",bind)
 calls=sum(sum(name.decode()in parsed["imports"]for name in builder.CALL.findall(raw))for _,raw,parsed in units)
 c.need(summary==idx["source_check"]and summary["functions"]==3963 and len(units)==42
  and calls==32276 and builder.LIMITS==idx["limits"],"full source census and unchanged14 native limits")
 for key,path in(("compiler",a.compiler),("linker",a.linker)):
  c.read(c.direct(path),idx["tools"][key]);c.need(os.access(path,os.X_OK),"exact executable tool")
 d=c.parse(c.read(pkg/"cold-request-template.json",idx["files"]["cold-request-template.json"])[0])
 original=copy.deepcopy(d)
 c.need(d["limits"]==idx["limits"]and d["runtime"]["functions"]==3963
  and d["runtime"]["sha256"]==idx["products"]["runtime"]["sha256"]and d["manifest"]==idx["products"]["manifest"]
  and d["units"]==42 and d["source_external_calls"]==32276,"fixed complete cold request")
 c.unchanged();qual.mkdir(mode=0o700)
 src={"schema":"heptatorch.saved-error-compat.source-qualified.r40.v1","status":"PASS","source_only":True,
  "native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,
  "accepted_inputs_unchanged":True,"source_summary":summary,"external_calls":{"parent":32257,"union":calls,
  "delta":calls-32257,"headroom":32768-calls},"limits":idx["limits"],"wholebody_inverse":True,"new_helpers":[],
  "ownership_changes":{"whole_function_migrations_retained":934,"changed_functions":["partial_command","dtype_original_object_command"],
  "ownership_changes_from_capacity":0},"predecessor_report":parent_pin,"capacity_report":cap_pin,
  "capacity_reverse_report":cap_reverse_pin,"public_restore_report":forward_pin,"public_reverse_report":reverse_pin,
  "accepted_inputs":[{"path":name,"bytes":record["bytes"],"sha256":record["sha256"],
  "identity":[record["physical"][key]for key in c.FIELDS]}for name,record in sorted(c.WATCH.items())]}
 sr=c.put(qual/"report.json",c.encoded(src))
 d.update(root=str(root),recovery=str(basis/"cold-support"),compiler=str(a.compiler),linker=str(a.linker),
          source_report=sr,driver_files={})
 for name in("cold-plan.py","cold.py","cold-request-template.json"):
  _,record=c.read(pkg/name,idx["files"][name])
  d["driver_files"][record["path"]]={key:record[key]for key in("bytes","sha256","physical")}
 inverse=copy.deepcopy(d)
 for name in("root","recovery","compiler","linker","source_report","driver_files"):inverse[name]=original[name]
 c.need(inverse==original,"complete cold request inverse with explicit local path bindings")
 qp=c.put(qual/"request.json",c.encoded(d))
 c.put(qual/"binding-inverse.json",c.encoded({"original":original,"actual":d,"whole_inverse":True}))
 phase=c.phase(qual,"actual42-compile-and-link",[sys.executable,"-I","-S","-B",basis/"invoke_json.py",
  "--program",pkg/"cold-plan.py","--program-sha256",idx["files"]["cold-plan.py"]["sha256"],
  "--input",qual/"request.json","--input-sha256",qp["sha256"]],900)
 raw,rp=c.read(root/"cold-qualification-v1/report.json");report=c.parse(raw)
 c.need(report["status"]=="PASS_ONE_COLD_BUILD"and report["actual_elf_external_calls"]==32276
  and report["native_compiler_and_linker_processes"]==43 and report["identical_whole_products"]==46
  and not report["objects_reused"],"complete actual compiler and ELF checks")
 native=root/"cold-qualification-v1/cold1"
 for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
  c.read(native/name,idx["products"][key])
 c.need(len(idx["objects"])==42,"complete object population")
 for name,record in idx["objects"].items():c.read(native/c.relative(name),record)
 c.unchanged()
 receipt=c.put(qual/"public-cold-report.json",c.encoded({"status":"PASS_PUBLIC_SAVED_ERROR_SOURCE_AND_COLD",
  "source":sr,"cold":rp,"phase":phase,"actual_compiler_processes":42,"actual_linker_processes":1,
  "exact_all42_objects_and_image":True,"all_original14_limits_unchanged":True,
  "all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}))
 print(c.encoded({"status":"PASS_PUBLIC_SAVED_ERROR_SOURCE_AND_COLD","cold_report":rp,"receipt":receipt}).decode(),
       end="",flush=True)
if __name__=="__main__":main()
