"""Reproduce unchanged fill16 native/replay and compare every semantic field to frozen actual Torch."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("source","build","evidence","alias","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);idx=c.index(pkg,a.inputs_sha256)
    source=c.direct(a.source);native=c.direct(a.build);evidence=c.direct(a.evidence);alias=c.direct(a.alias);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir(),"absent fill output")
    profile=c.parse(c.read(pkg/"fill16-profile-template.json",idx["files"]["fill16-profile-template.json"])[0])
    c.need(profile["schema"]=="heptatorch.complex-fill16.profile.r40.v1"and profile["modules"]==idx["modules"],"unchanged original fill profile/modules")
    c.need(profile["fixture"]["sha256"]==idx["fill16"]["fixture_sha256"],"same frozen fill population")
    old_profile=json.loads(json.dumps(profile));products={}
    for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
        c.need({k:profile["products"][key][k]for k in("bytes","sha256")}==idx["products"][key],"same qualified product")
        _,products[key]=c.read(native/name,idx["products"][key])
    build_raw,products["build"]=c.read(native/"build.json");build=c.parse(build_raw)
    c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"complete fresh42+1 image")
    _,fixture=c.read(pkg/"fill16/FIXTURE_INPUTS.json",idx["files"]["fill16/FIXTURE_INPUTS.json"])
    _,basis_profile=c.read(alias/"profile.json")
    bindings=source/"client/heptatorch"
    for name,pin in idx["modules"].items():c.read(bindings/name,pin)
    profile.update(bindings=str(bindings),fixture=fixture,products=products,basis_profile=basis_profile)
    c.need({k:v for k,v in profile.items()if k not in("bindings","fixture","products","basis_profile")}=={k:v for k,v in old_profile.items()if k not in("bindings","fixture","products","basis_profile")},"only actual product/fixture path rebindings")
    ref=idx["fill16"]["reference"];raw_reference=c.read(evidence/c.relative(ref["rows"]["member"]),ref["rows"])[0]
    actual_report=c.parse(c.read(evidence/c.relative(ref["report"]["member"]),ref["report"])[0])
    c.need(actual_report["status"]=="PASS_ACTUAL_TORCH_REFERENCE"and actual_report["cases"]==16 and actual_report["reference"]["bytes"]==len(raw_reference)and actual_report["reference"]["sha256"]==c.sha(raw_reference),"original complete actual Torch capture")
    c.unchanged();out.mkdir(mode=0o700);pp=c.put(out/"profile.json",c.encoded(profile));c.put(out/"profile-rebinding.json",c.encoded({"original":old_profile,"fresh":profile}))
    python=[sys.executable,"-I","-S","-B"];runner=pkg/"fill16/source/runner.py";phases=[]
    common=python+[runner,"--profile",out/"profile.json","--profile-sha256",pp["sha256"]]
    phases.append(c.phase(out,"native16",common+["--mode","native","--output",out/"native"],300))
    phases.append(c.phase(out,"replay16",common+["--mode","replay","--replay",out/"native","--output",out/"replay"],300))
    nr=c.parse(c.read(out/"native/report.json")[0]);rr=c.parse(c.read(out/"replay/report.json")[0])
    for report in(nr,rr):
        c.need(report["status"]=="PASS_NATIVE_OBSERVATIONS"and report["captured"]==16 and report["raised"]==0 and report["lifetime_pass"]and report["lifetime_pass_count"]==16 and report["complete_protocol_sessions"]==16,"all16 complete observations/lifetimes")
    c.need(nr["native_processes"]==16 and rr["native_processes"]==0 and rr["full_saved_wire_observation_bytes_equal"],"complete original wire replay")
    raw_native,native_rows=c.read(out/"native/case-results.jsonl",idx["fill16"]["qualified_rows"]);raw_replay,replay_rows=c.read(out/"replay/case-results.jsonl",idx["fill16"]["qualified_rows"])
    c.need(raw_native==raw_replay,"complete native/replay observation bytes")
    metrics=c.parse(c.read(out/"native/transport-census.json")[0]);c.need(len(metrics)==16 and all(m["protocol_complete"]for m in metrics),"all16 complete physical protocol records")
    frames=sum(m["protocol"]["frames"]for m in metrics);commands=sum(m["protocol"]["commands"]for m in metrics)
    c.need(frames==commands==712,"original complete fill frame/command population")
    phases.append(c.phase(out,"frozen-actual-comparison",python+[pkg/"fill16/source/compare.py","--reference",evidence/c.relative(ref["rows"]["member"]),"--candidate",out/"native/case-results.jsonl","--output",out/"comparison"],180))
    cr,cp=c.read(out/"comparison/report.json");comp=c.parse(cr)
    c.need(comp["status"]=="PASS"and comp["passed"]==16 and comp["failed"]==0 and comp["compared_fields"]==3296 and comp["expected_fields_dropped"]is False and comp["float_tolerance"]is None,"all original comparison fields")
    def data_bytes(value):
        if isinstance(value,dict):
            total=0
            for name,item in value.items():
                if name=="data_hex":c.need(type(item)is str and len(item)%2==0,"complete hex bytes");total+=len(bytes.fromhex(item))
                else:total+=data_bytes(item)
            return total
        if isinstance(value,list):return sum(data_bytes(item)for item in value)
        return 0
    actual=[json.loads(line)for line in raw_reference.splitlines()];payload=data_bytes(actual);c.need(len(actual)==16 and payload==7488,"all actual fill payload bytes")
    c.unchanged()
    report={"schema":"heptatorch.complex-rankn-alias64.fill16-public.r40.v1","status":"PASS_NATIVE_FILL16_FULL_REPLAY_AND_FROZEN_ACTUAL","native_cases":16,"actual_cases":16,"lifetime_cases":16,"fields":3296,"complete_payload_bytes":payload,"native_frames":frames,"native_commands":commands,"native_processes":16,"replay_native_processes":0,"complete_saved_wire_replay":True,"original_runner_and_comparison_unchanged":True,"same_original_qualified_case_result_bytes":True,"all_inputs_bytes_and_nine_fields_unchanged":True,"torch_executed":False,"actual_torch_version":actual_report["torch_version"],"actual_torch_git_version":actual_report["torch_git_version"],"native_rows":native_rows,"replay_rows":replay_rows,"comparison":cp,"phases":phases,"full_pytorch_rewrite_complete":False}
    rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"cases":16,"fields":3296,"payload_bytes":payload}).decode(),end="",flush=True)
if __name__=="__main__":main()
