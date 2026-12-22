"""Collect or replay the frozen nograd_metadata_boundary48 observations with pinned HIA/frontend inputs."""
import argparse,importlib,json,os,sys,traceback,importlib.util
from pathlib import Path
_spec=importlib.util.spec_from_file_location("nograd_boundary_common",Path(__file__).with_name("common.py"))
common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)
need,read,put,js,line=common.need,common.read,common.put,common.js,common.line

def main():
    common.guard()
    parser=argparse.ArgumentParser();parser.add_argument("--mode",choices=("native","replay"),required=True)
    parser.add_argument("--profile",type=Path);parser.add_argument("--profile-sha256")
    parser.add_argument("--replay",type=Path);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--inputs-sha256",required=True);a=parser.parse_args()
    root=Path(__file__).parent.parent
    cases,contract,watch=common.fixture(root,a.inputs_sha256)
    need(a.profile is not None and a.profile_sha256,"explicit new profile required")
    profile_path=a.profile
    raw,profile_pin=read(profile_path)
    if a.profile:need(a.profile_sha256 and common.sha(raw)==a.profile_sha256,"external candidate profile SHA256")
    profile=json.loads(raw);watch[profile_pin["path"]]=profile_pin
    need(profile["schema"]=="heptatorch.nograd-metadata-boundary48.native-profile.r40.v1","exact metadata-boundary profile schema")
    need(set(profile["products"])=={"image","runtime","manifest","build"}and len(profile["modules"])==13,"complete four products and thirteen frontend files")
    need(profile["plan"]==contract["plan"]and profile["observer"]==contract["observer"]and profile["runner"]==contract["runner"],"new boundary48 frozen source binding")
    bindings=Path(profile["bindings"])
    for name,pin in profile["modules"].items():
        need(Path(name).name==name and name.endswith(".py"),"direct Python module path")
        _,row=read(bindings/name,pin);watch[row["path"]]=row
    for pin in profile["products"].values():
        _,row=read(pin["path"],pin);watch[row["path"]]=row
    a.output.mkdir(parents=True,exist_ok=False)
    put(a.output/"source-inputs-before.json",js(watch));put(a.output/"profile.json",raw)
    sys.path.insert(0,str(bindings.parent));api=importlib.import_module("heptatorch")
    need(Path(api.__file__).resolve()==bindings/"__init__.py","actual pinned imported namespace")
    observer=common.load(root/"source/observer.py","frozen_nograd_boundary_observer")
    transport=common.load(root/"source/transport.py","frozen_nograd_boundary_transport")
    if a.mode=="replay":
        need(a.replay is not None,"complete original replay directory required")
        transport.make_replay(api,a.replay)
    need("torch"not in sys.modules,"native collector never imports Torch")
    image=profile["products"]["image"];rows=[];metrics=[];lifetime=True
    try:
        with(a.output/"case-results.jsonl").open("xb")as stream:
            for index,case in enumerate(cases):
                trace=a.output/"traces"/case["id"]
                with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as session:
                    row=observer.observe(api,session,case)
                stream.write(line(row));stream.flush();rows.append(row)
                metric=transport.protocol(trace if a.mode=="native"else a.replay/"traces"/case["id"])
                metrics.append({"case_id":case["id"],**metric})
                for check in row["native_checks"]:
                    if check["stage"]=="released_handle":
                        lifetime=lifetime and check.get("status")=="REJECTED"and check.get("native_status")==1
                    else:lifetime=lifetime and check.get("audit")is True
                if index%64==0:print(json.dumps({"completed":index+1,"mode":a.mode,"cases":48}),flush=True)
            os.fsync(stream.fileno())
        for name,module in list(sys.modules.items()):
            if name=="heptatorch"or name.startswith("heptatorch."):
                path=getattr(module,"__file__",None)
                if path is not None:
                    actual=Path(path).resolve()
                    need(actual.parent==bindings and actual.name in profile["modules"],"only declared pinned frontend modules imported")
        put(a.output/"source-inputs-after.json",js(common.unchanged(watch)))
        put(a.output/"transport-census.json",js(metrics))
        same=None
        if a.mode=="replay":
            same=(a.output/"case-results.jsonl").read_bytes()==(a.replay/"case-results.jsonl").read_bytes()
            need(same,"complete replay observation bytes equal the complete original capture")
        report={"schema":"heptatorch.nograd-metadata-boundary48.native-observation.r40.v1",
                "status":"COMPLETE_NATIVE_OBSERVATIONS"if a.mode=="native"else"PASS_COMPLETE_SAVED_FRAME_REPLAY",
                "mode":a.mode,"cases":len(rows),"groups":contract["groups"],"sessions":len(metrics),
                "frames":sum(row["frames"]for row in metrics),"commands":sum(row["commands"]for row in metrics),
                "all_completed_processes_exit_zero_dual_eof":True,
                "source_whole_bytes_and_nine_fields_unchanged":True,
                "released_public_tensor_handles_revoked_and_audits_pass":lifetime,
                "case_results":read(a.output/"case-results.jsonl")[1],"same_complete_replay_observations":same,
                "fixture_inputs_sha256":a.inputs_sha256,"profile":profile_pin,"product":image,
                "expected_values_generated":False,"Torch_executed":False,
                "native_processes_executed":len(rows)if a.mode=="native"else 0,
                "strict_semantic_comparison_is_separate":True,"full_pytorch_parity_claimed":False}
        put(a.output/"report.json",js(report))
        print(json.dumps({key:report[key]for key in("status","cases","sessions","frames","commands","released_public_tensor_handles_revoked_and_audits_pass")}),flush=True)
    except BaseException:
        put(a.output/"failure.json",js({"status":"FAIL","completed":len(rows),"traceback":traceback.format_exc()}));raise
if __name__=="__main__":main()
