"""Compare all fresh alias64 observations against the preserved actual Torch capture."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard()
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs-sha256",required=True)
    ap.add_argument("--native",type=Path,required=True)
    ap.add_argument("--build",type=Path,required=True)
    ap.add_argument("--evidence",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent)
    idx=c.index(pkg,a.inputs_sha256)
    out=c.direct(a.output);native_root=c.direct(a.native);build_root=c.direct(a.build);evidence=c.direct(a.evidence)
    c.need(not out.exists()and out.parent.is_dir(),"new comparison output")
    def obj(path,pin=None):return c.parse(c.read(path,pin)[0])
    def recorded(pin):
        raw,state=c.read(Path(pin["path"]),pin)
        if"physical"in pin:c.need(state["physical"]==pin["physical"],"fresh recorded identity")
        return raw
    plan=obj(pkg/"fixture/plan.json")
    contract=obj(pkg/"fixture/contract.json")
    c.need(len(plan)==64 and contract["cases"]==64 and contract["groups"]=={"positive":32,"packet":32},"fixed original case population")
    qual=obj(native_root/"report.json");nr=obj(native_root/"native/report.json");rr=obj(native_root/"replay/report.json")
    c.need(qual["status"]=="PASS_NATIVE_ALIAS64"and qual["fixture_sha256"]==idx["fixture_sha256"]and qual["captured"]==64 and qual["raised"]==0 and qual["lifetime_pass"],"all original native contracts")
    c.need(nr["captured"]==rr["captured"]==64 and nr["native_processes_executed"]==64 and rr["native_processes_executed"]==0,"complete native and replay coverage")
    c.need(rr["saved_wire_complete_bytes_equal"]and nr["all_native_processes_exit_zero_dual_eof"]and qual["full_saved_wire_bytes_equal"],"native framing and complete replay")
    ar=obj(evidence/c.relative(idx["reference"]["report"]["member"]),idx["reference"]["report"])
    ap_record=obj(evidence/c.relative(idx["reference"]["process"]["member"]),idx["reference"]["process"])
    actual_raw=c.read(evidence/c.relative(idx["reference"]["rows"]["member"]),idx["reference"]["rows"])[0]
    c.need(ar["status"]=="PASS_ACTUAL_TORCH_REFERENCE"and ar["cases"]==32 and ar["reference"]["bytes"]==len(actual_raw)and ar["reference"]["sha256"]==c.sha(actual_raw),"preserved complete actual Torch reference")
    c.need(ap_record["exit_code"]==0 and ap_record["timed_out"]is False and ap_record["process_exited"]is True,"preserved actual Torch process")
    build=obj(build_root/"build.json")
    c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"fresh forty-three native processes")
    for key,basename in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
        c.read(build_root/basename,idx["products"][key])
    for pin in qual["products"].values():recorded(pin)
    native_raw=recorded(nr["case_results"]);replay_raw=recorded(rr["case_results"])
    c.need(native_raw==replay_raw,"complete replay observation bytes")
    native=[json.loads(x)for x in native_raw.splitlines()]
    actual=[json.loads(x)for x in actual_raw.splitlines()]
    c.need([x["case_id"]for x in native]==[x["id"]for x in plan],"ordered native cases")
    c.need([x["case_id"]for x in actual]==[x["id"]for x in plan if x["kind"]=="positive"],"ordered preserved actual cases")
    core=c.read(pkg/"comparison_core.py",idx["files"]["comparison_core.py"])[0]
    context={"c":c,"plan":plan,"native":native,"actual":actual}
    exec(compile(core,str(pkg/"comparison_core.py"),"exec"),context)
    results=context["results"];differences=context["differences"]
    out.mkdir(mode=0o700)
    c.put(out/"case-comparisons.json",c.encoded(results));c.put(out/"differences.json",c.encoded(differences))
    c.unchanged()
    report={"schema":"heptatorch.complex-rankn-alias64.frozen-comparison.r40.v1","status":"PASS_EXACT_FROZEN_ACTUAL_TORCH_ALIAS64"if not differences else"FAIL_FROZEN_ACTUAL_TORCH_COMPARISON","cases":64,"positive_cases":32,"positive_passed":sum(x["passed"]for x in results),"packet_refusals":context["packets"],"lifetime_cases_passed":context["lifetimes"],"observation_fields_compared":416,"complete_payload_bytes_compared":context["payload_bytes"],"complete_payload_byte_comparison":True,"full_saved_wire_bytes_equal":True,"native_frames":qual["native_frames"],"native_commands":qual["native_commands"],"actual_torch_version":ar["torch_version"],"actual_torch_git_version":ar["torch_git_version"],"frozen_actual_reference_used":True,"torch_executed_this_run":False,"original_comparison_loop_unchanged":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}
    pin=c.put(out/"report.json",c.encoded(report))
    print(c.encoded({"status":report["status"],"report":pin,"positive_passed":report["positive_passed"],"fields":416,"payload_bytes":context["payload_bytes"]}).decode(),end="",flush=True)
    return 0 if not differences else 2
if __name__=="__main__":raise SystemExit(main())
