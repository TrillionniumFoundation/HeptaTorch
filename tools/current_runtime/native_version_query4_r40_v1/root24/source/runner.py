"""Pinned native/replay collector for an independent retain-epoch diagnostic population."""
import argparse,importlib,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common,transport,observer
def main():
    common.guard()
    parser=argparse.ArgumentParser();parser.add_argument("--profile",type=Path,required=True)
    parser.add_argument("--profile-sha256",required=True);parser.add_argument("--mode",choices=("native","replay"),required=True)
    parser.add_argument("--output",type=Path,required=True);parser.add_argument("--replay",type=Path)
    a=parser.parse_args();raw,pr=common.read(a.profile);common.need(common.sha(raw)==a.profile_sha256,"exact profile")
    profile=json.loads(raw);watch={pr["path"]:pr}
    common.need(profile["schema"]=="heptatorch.retain-epoch.native-diagnostic.r40.v1","new independent diagnostic profile")
    for pin in list(profile["source"].values())+list(profile["products"].values()):
        _,r=common.read(pin["path"],pin);watch[r["path"]]=r
    b,pp=common.read(profile["plan"]["path"],profile["plan"]);watch[pp["path"]]=pp;cases=json.loads(b)
    common.need(len(cases)==24 and len({c["id"] for c in cases})==24,"fixed 24 distinct cases")
    common.need(len(profile["modules"])==13,"complete 13 module pins")
    bindings=Path(profile["bindings"])
    for name,pin in profile["modules"].items():
        common.need(Path(name).name==name and name.endswith(".py"),"direct module name")
        _,r=common.read(bindings/name,pin);watch[r["path"]]=r
    a.output.mkdir(parents=True,exist_ok=False);common.put(a.output/"inputs-before.json",common.js(watch))
    sys.path.insert(0,str(bindings.parent));api=importlib.import_module("heptatorch")
    common.need(Path(api.__file__).resolve()==bindings/"__init__.py","actual pinned package")
    if a.mode=="replay":
        common.need(a.replay is not None,"original capture path");transport.make_replay(api,a.replay)
    common.need("torch" not in sys.modules,"native collector imports no Torch")
    image=profile["products"]["image"];rows=[];metrics=[];lifetime=True
    with (a.output/"case-results.jsonl").open("xb") as f:
        for case in cases:
            trace=a.output/"traces"/case["id"]
            with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace) as session:
                row=observer.observe(api,session,case)
            f.write(common.line(row));f.flush();rows.append(row)
            metrics.append({"case_id":case["id"],**transport.protocol(trace if a.mode=="native" else a.replay/"traces"/case["id"])})
            for check in row["native_checks"]:
                lifetime=lifetime and ((check.get("status")=="REJECTED" and check.get("native_status")==1) if check["stage"]=="released_handle" else check.get("audit") is True)
            lifetime=lifetime and all(c["status"]=="RELEASED" for c in row["cleanup"])
        os.fsync(f.fileno())
    for name,module in list(sys.modules.items()):
        if name=="heptatorch" or name.startswith("heptatorch."):
            path=getattr(module,"__file__",None)
            if path is not None:
                actual=Path(path).resolve();common.need(actual.parent==bindings and actual.name in profile["modules"],"only declared modules loaded")
    common.put(a.output/"inputs-after.json",common.js(common.unchanged(watch)))
    common.put(a.output/"transport-census.json",common.js(metrics))
    same=None
    if a.mode=="replay":
        same=(a.output/"case-results.jsonl").read_bytes()==(a.replay/"case-results.jsonl").read_bytes()
        common.need(same,"complete observation bytes equal saved-wire replay")
    report={"schema":"heptatorch.retain-epoch.native-diagnostic-observation.r40.v1",
        "status":"COMPLETE_NATIVE_DIAGNOSTIC" if a.mode=="native" else "PASS_COMPLETE_SAVED_WIRE_REPLAY",
        "mode":a.mode,"cases":len(rows),"captured":sum(r["semantic"]["status"]=="CAPTURED" for r in rows),
        "raised":sum(r["semantic"]["status"]=="RAISED" for r in rows),"sessions":len(metrics),
        "frames":sum(m["frames"] for m in metrics),"commands":sum(m["commands"] for m in metrics),
        "all_native_processes_exit_zero_dual_eof":True,"all_inputs_bytes_and_nine_fields_unchanged":True,
        "lifetime_pass":lifetime,"saved_wire_complete_bytes_equal":same,
        "case_results":common.read(a.output/"case-results.jsonl")[1],"Torch_executed":False,
        "native_processes_executed":len(rows) if a.mode=="native" else 0,
        "expected_values_computed":False,"original12_modified":False,"production_oracle_qualified":False,
        "no_touch_version_unavailable_is_reported":True,"grad_fn_absence_is_reported":True,"full_pytorch_rewrite_complete":False}
    common.put(a.output/"report.json",common.js(report))
    print(json.dumps({k:report[k] for k in ("status","cases","captured","raised","frames","commands","lifetime_pass")}),flush=True)
if __name__=="__main__":main()
