"""Build all 42 HIA modules and link the exact self-multiply image from public source."""
import argparse,copy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","root","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);root=c.direct(a.root);repo=c.direct(a.repository)
 idx=c.index(pkg,a.inputs_sha256);basis=repo/c.relative(idx["regression_basis_namespace"]);source=root/"candidate";qual=root/"source-qualification"
 c.need(root.is_dir()and not qual.exists()and not(root/"cold-qualification-v1").exists(),"fresh source qualification")
 for name,pin in idx["source_outputs"].items():c.read(source/c.relative(name),pin)
 raw,restore_pin=c.read(source/"restore-report.json");restore=c.parse(raw)
 c.need(restore["status"]=="PASS_EXACT_60_FILE_SELFMUL_RECONSTRUCTION"and restore["restored_files"]==60 and restore["whole_function_changes"]==13 and restore["new_helpers"]==idx["new_helper_names"]and restore["full_inverse_matches_published_basis"]and restore["full_sixty_file_inverse"]and restore["paired_frontend_unchanged"]and restore["all_source_bytes_and_nine_physical_fields_unchanged"],"complete public source derivation")
 for name,pin in restore["outputs"].items():c.need(c.read(source/c.relative(name),pin)[1]==pin,"unchanged restored physical source")
 builder=c.module(source/"tools/current_runtime/build.py",idx["source_outputs"]["tools/current_runtime/build.py"],"selfmul_public_builder")
 manifest=c.parse(c.read(source/"tools/current_runtime/source/manifest.json",idx["products"]["manifest"])[0])
 def bind(path,digest):
  raw,_=c.read(path);c.need(c.sha(raw)==digest,"manifest-bound source unit");return raw
 runtime,units,summary=builder.check_sources(manifest,source/"tools/current_runtime/source",bind)
 calls=sum(sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(raw))for _,raw,parsed in units)
 c.need(summary["functions"]==3963 and len(units)==42 and calls==32707 and builder.LIMITS==idx["limits"],"complete bounded source")
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key]);c.need(os.access(path,os.X_OK),"exact native executable")
 d=c.parse(c.read(pkg/"cold-request-template.json",idx["files"]["cold-request-template.json"])[0]);original=copy.deepcopy(d)
 c.need(d["limits"]==idx["limits"]and d["runtime"]["functions"]==3963 and d["runtime"]["sha256"]==idx["products"]["runtime"]["sha256"]and d["manifest"]==idx["products"]["manifest"]and d["units"]==42 and d["source_external_calls"]==32707,"exact cold request census")
 c.unchanged();qual.mkdir(mode=0o700)
 src={"schema":"heptatorch.f64-selfmul-joint.source-qualified.r40.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":summary,"external_calls":{"parent":32768,"union":calls,"delta":calls-32768,"headroom":32768-calls},"limits":idx["limits"],"wholebody_inverse":True,"new_helpers":idx["new_helper_names"],"ownership_changes":restore["ownership_changes"],"public_restore_report":restore_pin,"accepted_inputs":[{"path":name,"bytes":p["bytes"],"sha256":p["sha256"],"identity":[p["physical"][k]for k in c.FIELDS]}for name,p in sorted(c.WATCH.items())]}
 sr=c.put(qual/"report.json",c.encoded(src));d.update(root=str(root),recovery=str(basis/"cold-support"),compiler=str(a.compiler),linker=str(a.linker),source_report=sr,driver_files={})
 for name in("cold-plan.py","cold.py","cold-request-template.json"):
  _,p=c.read(pkg/name,idx["files"][name]);d["driver_files"][p["path"]]={k:p[k]for k in("bytes","sha256","physical")}
 inverse=copy.deepcopy(d)
 for name in("root","recovery","compiler","linker","source_report","driver_files"):inverse[name]=original[name]
 c.need(inverse==original,"exact cold request inverse; only explicit local bindings differ")
 qp=c.put(qual/"request.json",c.encoded(d));c.put(qual/"binding-inverse.json",c.encoded({"original":original,"actual":d,"whole_inverse":True}))
 phase=c.phase(qual,"actual42-compile-and-link",[sys.executable,"-I","-S","-B",basis/"invoke_json.py","--program",pkg/"cold-plan.py","--program-sha256",idx["files"]["cold-plan.py"]["sha256"],"--input",qual/"request.json","--input-sha256",qp["sha256"]],900)
 rr,rp=c.read(root/"cold-qualification-v1/report.json");report=c.parse(rr)
 c.need(report["status"]=="PASS_ONE_COLD_BUILD"and report["actual_elf_external_calls"]==32707 and report["native_compiler_and_linker_processes"]==43 and report["identical_whole_products"]==46 and not report["objects_reused"],"complete actual compiler and ELF checks")
 native=root/"cold-qualification-v1/cold1"
 for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):c.read(native/name,idx["products"][key])
 c.need(len(idx["objects"])==42,"full object population")
 for name,pin in idx["objects"].items():c.read(native/c.relative(name),pin)
 c.unchanged();receipt=c.put(qual/"public-cold-report.json",c.encoded({"status":"PASS_PUBLIC_SELFMUL_SOURCE_AND_COLD","source":sr,"cold":rp,"phase":phase,"actual_compiler_processes":42,"actual_linker_processes":1,"exact_all42_objects_and_image":True,"all_original14_limits_unchanged":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}))
 print(c.encoded({"status":"PASS_PUBLIC_SELFMUL_SOURCE_AND_COLD","cold_report":rp,"receipt":receipt}).decode(),end="",flush=True)
if __name__=="__main__":main()
