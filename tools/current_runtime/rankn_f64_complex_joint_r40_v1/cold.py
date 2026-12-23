"""Admit the complete restored source and run the unchanged original joint-v6 cold controller."""
import argparse,copy,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("root","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);root=c.direct(a.root);idx=c.index(pkg,a.inputs_sha256)
    source=root/"candidate";qual=root/"source-qualification";c.need(root.is_dir()and not qual.exists()and not(root/"cold-qualification-v1").exists(),"fresh actual source qualification")
    for name,pin in idx["source_outputs"].items():c.read(source/c.relative(name),pin)
    raw,restore_pin=c.read(source/"restore-report.json");restore=c.parse(raw)
    c.need(restore["status"]=="PASS_EXACT_60_FILE_JOINT_RECONSTRUCTION"and restore["restored_files"]==60 and restore["whole_function_changes"]==6 and restore["full_inverse_matches_published_basis"]and restore["complete_frontend_inverse"]and restore["all_source_bytes_and_nine_physical_fields_unchanged"],"complete public source derivation")
    for name,pin in restore["outputs"].items():c.need(c.read(source/c.relative(name),pin)[1]==pin,"same restored output identity")
    builder=c.module(source/"tools/current_runtime/build.py",idx["source_outputs"]["tools/current_runtime/build.py"],"joint_public_fixed_builder")
    manifest=c.parse(c.read(source/"tools/current_runtime/source/manifest.json",idx["products"]["manifest"])[0])
    def bind(path,digest):
        raw,_=c.read(path);c.need(c.sha(raw)==digest,"complete source unit");return raw
    runtime,units,summary=builder.check_sources(manifest,source/"tools/current_runtime/source",bind)
    calls=sum(sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(raw))for _,raw,parsed in units)
    c.need(summary["functions"]==3950 and len(units)==42 and calls==32767 and builder.LIMITS==idx["limits"],"original bounded complete source")
    for name,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][name]);c.need(os.access(path,os.X_OK),"native executable")
    d=c.parse(c.read(pkg/"cold-request-template.json",idx["files"]["cold-request-template.json"])[0]);original=copy.deepcopy(d)
    c.need(d["limits"]==idx["limits"]and d["runtime"]["functions"]==3950 and d["runtime"]["sha256"]==idx["products"]["runtime"]["sha256"]and d["units"]==42 and d["source_external_calls"]==32767,"complete original cold census")
    c.unchanged();qual.mkdir(mode=0o700)
    src={"schema":"heptatorch.f64-numeric-complex-v6.source-qualified.r40.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":summary,"external_calls":{"parent":32751,"union":calls,"delta":calls-32751,"headroom":32768-calls},"limits":idx["limits"],"full_numeric_wholebody_inverse":True,"complex_functions":6,"ownership_changes":restore["ownership_changes"],"new_helpers":[],"public_restore_report":restore_pin,"accepted_inputs":[{"path":name,"bytes":p["bytes"],"sha256":p["sha256"],"identity":[p["physical"][k]for k in c.FIELDS]}for name,p in sorted(c.WATCH.items())]}
    sr=c.put(qual/"report.json",c.encoded(src));d.update(root=str(root),recovery=str(pkg/"cold-support"),compiler=str(a.compiler),linker=str(a.linker),source_report=sr,driver_files={})
    for name in("cold-plan.py","cold.py","cold-request-template.json"):
        _,p=c.read(pkg/name,idx["files"][name]);d["driver_files"][p["path"]]={k:p[k]for k in("bytes","sha256","physical")}
    inverse=copy.deepcopy(d)
    for name in("root","recovery","compiler","linker","source_report","driver_files"):inverse[name]=original[name]
    c.need(inverse==original,"whole original cold request inverse; only source/dependency/output bindings changed")
    qp=c.put(qual/"request.json",c.encoded(d));c.put(qual/"binding-inverse.json",c.encoded({"original":original,"actual":d,"whole_inverse":True}))
    phase=c.phase(qual,"actual-original-cold-plan",[sys.executable,"-I","-S","-B",pkg/"invoke_json.py","--program",pkg/"cold-plan.py","--program-sha256",idx["files"]["cold-plan.py"]["sha256"],"--input",qual/"request.json","--input-sha256",qp["sha256"]],900)
    rr,rp=c.read(root/"cold-qualification-v1/report.json");report=c.parse(rr)
    c.need(report["status"]=="PASS_ONE_COLD_BUILD"and report["actual_elf_external_calls"]==32767 and report["native_compiler_and_linker_processes"]==43 and report["identical_whole_products"]==46,"actual original cold qualification")
    native=root/"cold-qualification-v1/cold1"
    for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):c.read(native/name,idx["products"][key])
    c.need(len(idx["objects"])==42,"full object population")
    for name,pin in idx["objects"].items():c.read(native/c.relative(name),pin)
    c.unchanged();receipt=c.put(qual/"public-cold-report.json",c.encoded({"status":"PASS_PUBLIC_SOURCE_AND_ORIGINAL_COLD","source":sr,"cold":rp,"phase":phase,"complete_original_cold_controller_unchanged":True,"complete_source_and_output_inverse":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}))
    print(c.encoded({"status":"PASS_PUBLIC_SOURCE_AND_ORIGINAL_COLD","cold_report":rp,"receipt":receipt}).decode(),end="",flush=True)
if __name__=="__main__":main()
