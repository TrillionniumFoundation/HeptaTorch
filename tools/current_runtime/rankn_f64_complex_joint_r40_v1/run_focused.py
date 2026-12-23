"""Run the unchanged original 32+8, alias64, fill16, and fill72 populations on one joint image."""
import argparse,copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("source","build","evidence","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);idx=c.index(pkg,a.inputs_sha256)
    source=c.direct(a.source);buildroot=c.direct(a.build);evidence=c.direct(a.evidence);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir(),"fresh focused output")
    for name,pin in idx["source_outputs"].items():c.read(source/c.relative(name),pin)
    raw,bp=c.read(buildroot/"build.json");build=c.parse(raw)
    c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==3950 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"fresh complete joint image")
    products={"build":bp}
    for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(buildroot/name,idx["products"][key])[1]
    numeric=evidence/"numeric";alias_evidence=evidence/"alias";fill_evidence=evidence/"fill72"
    fixture=numeric/"frozen32";reference=numeric/"torch-reference32/case-results.jsonl"
    c.read(fixture/"FIXTURE_INPUTS.json",idx["fixture_index"]);c.read(reference,idx["reference_decoded"])
    client=source/"client/heptatorch";ci=c.read(source/"CLIENT_INPUTS.json",idx["source_outputs"]["CLIENT_INPUTS.json"])[1]
    modules=c.parse(c.read(source/"CLIENT_INPUTS.json")[0]);c.need(modules==idx["modules"],"all13 paired modules")
    profile={"client":str(client),"client_index":ci,"modules":modules,"products":products}
    c.unchanged();out.mkdir(mode=0o700);queries=out/"queries";queries.mkdir();python=[sys.executable,"-I","-S","-B"];phases=[]
    def phase(label,args,timeout=600):phases.append(c.phase(out,label,python+args,timeout))
    for kind,program,template in(("native32","original32.py","original32-request.json"),("multiview8","original8.py","original8-request.json")):
        original=c.parse(c.read(pkg/template,idx["files"][template])[0]);query=copy.deepcopy(original);query["output"]=str(out/kind);query["profile"]=profile
        driver=c.read(pkg/program,idx["files"][program])[0];key="driver_source"if kind=="native32"else"script";c.need(query[key].encode()==driver,"whole original numerical controller")
        if kind=="native32":query["fixture"]=str(fixture);query["fixture_index"]=c.read(fixture/"FIXTURE_INPUTS.json",idx["fixture_index"])[1];query["reference"]=c.read(reference,idx["reference_decoded"])[1]
        inverse=copy.deepcopy(query)
        for field in("output","profile","fixture","fixture_index","reference"):
            if field in original:inverse[field]=original[field]
        c.need(inverse==original,"complete original numerical request inverse")
        qp=c.put(queries/(kind+".json"),c.encoded(query))
        phase("actual-"+kind,[pkg/"invoke_json.py","--program",pkg/program,"--program-sha256",idx["files"][program]["sha256"],"--input",queries/(kind+".json"),"--input-sha256",qp["sha256"]])
    phase("all32-and8-frozen-full-wire",[pkg/"verify_evidence.py","--evidence",numeric,"--fresh",out,"--output",out/"numeric-comparison","--inputs-sha256",a.inputs_sha256],300)
    numeric_result=c.parse(c.read(out/"numeric-comparison/report.json")[0]);c.need(numeric_result["status"]=="PASS_COMPLETE_FIXED32_8_EVIDENCE_AND_FRESH_COMPARISON"and numeric_result["fresh"]["archived_fresh_stream_pairs"]==160,"all numerical fields and160 original full streams")
    query={"output":str(out/"alias64"),"fixture":str(pkg/"fixture"),"fixture_sha256":idx["fixture_sha256"],"bindings":str(client),"modules":modules,"products":products,"source":c.read(pkg/"native_alias64.py",idx["files"]["native_alias64.py"])[0].decode()}
    for key,name in(("common","fixture/source/common.py"),("checker","helpers/check.py"),("supervisor","helpers/process_supervisor.py")):query[key]=c.read(pkg/name,idx["files"][name])[1]
    qp=c.put(queries/"alias64.json",c.encoded(query))
    phase("actual-alias64",[pkg/"invoke_json.py","--program",pkg/"native_alias64.py","--program-sha256",idx["files"]["native_alias64.py"]["sha256"],"--input",queries/"alias64.json","--input-sha256",qp["sha256"]],1800)
    phase("alias64-frozen-actual-comparison",[pkg/"compare_frozen.py","--inputs-sha256",a.inputs_sha256,"--native",out/"alias64","--build",buildroot,"--evidence",alias_evidence,"--output",out/"alias64-comparison"],300)
    ar,ap=c.read(out/"alias64-comparison/report.json");alias=c.parse(ar);c.need(alias["status"]=="PASS_EXACT_FROZEN_ACTUAL_TORCH_ALIAS64"and alias["positive_passed"]==32 and alias["packet_refusals"]==32 and alias["lifetime_cases_passed"]==64 and alias["observation_fields_compared"]==416 and alias["complete_payload_bytes_compared"]==8162880,"all original alias64 fields and physical bytes")
    phase("actual-fill16",[pkg/"run_fill16.py","--source",source,"--build",buildroot,"--evidence",alias_evidence,"--alias",out/"alias64","--output",out/"fill16","--inputs-sha256",a.inputs_sha256],900)
    fr,fp=c.read(out/"fill16/report.json");fill16=c.parse(fr);c.need(fill16["status"]=="PASS_NATIVE_FILL16_FULL_REPLAY_AND_FROZEN_ACTUAL"and fill16["native_cases"]==fill16["lifetime_cases"]==16 and fill16["fields"]==3296 and fill16["complete_payload_bytes"]==7488,"all original fill16 population")
    fill=out/"fill72";fill.mkdir();fi=idx["fill72"];reference=c.read(fill_evidence/c.relative(fi["reference"]["member"]),fi["reference"])[1];fixture=c.read(pkg/"fill72/FIXTURE_INPUTS.json",fi["fixture_index"])[1]
    profile={"schema":"heptatorch.complex-fill72.profile.r40.v1","fixture":fixture,"bindings":str(client),"modules":modules,"products":products};pp=c.put(fill/"profile.json",c.encoded(profile))
    runner=[pkg/"fill72/source/runner.py","--profile",fill/"profile.json","--profile-sha256",pp["sha256"]]
    phase("actual-fill72",runner+["--output",fill/"native","--mode","native"],900)
    phase("full-wire-replay72",runner+["--output",fill/"replay","--mode","replay","--replay",fill/"native"],900)
    phase("fill72-frozen-actual-comparison",[pkg/"fill72/source/compare.py","--reference",reference["path"],"--candidate",fill/"native/case-results.jsonl","--output",fill/"comparison"],180)
    nr,np=c.read(fill/"native/report.json");native=c.parse(nr);rr,rp=c.read(fill/"replay/report.json");replay=c.parse(rr);cr,cp=c.read(fill/"comparison/report.json");comp=c.parse(cr)
    for row in(native,replay):c.need(row["status"]=="PASS_NATIVE_OBSERVATIONS"and row["captured"]==72 and row["raised"]==0 and row["lifetime_pass_count"]==72 and row["complete_protocol_sessions"]==72 and row["all_inputs_bytes_and_nine_fields_unchanged"],"all72 semantics lifetimes and complete protocol")
    c.need(replay["full_saved_wire_observation_bytes_equal"]and native["native_processes"]==72 and replay["native_processes"]==0,"all72 complete saved wire")
    fresh=c.read(fill/"native/case-results.jsonl")[0];replayed=c.read(fill/"replay/case-results.jsonl")[0];frozen=c.read(fill_evidence/c.relative(fi["native72_observations"]["member"]),fi["native72_observations"])[0]
    c.need(fresh==replayed==frozen,"whole fresh replayed and frozen fill72 bytes")
    c.need(comp["status"]=="PASS"and comp["cases"]==comp["passed"]==72 and comp["failed"]==0 and comp["compared_fields"]==14832 and comp["float_tolerance"]is None and comp["expected_fields_dropped"]is False,"all14832 original exact fields")
    c.unchanged()
    report={"schema":"heptatorch.rankn-f64-complex-joint.focused.r40.v1","status":"PASS_ALL192_FOCUSED_CASES_ON_ONE_JOINT_IMAGE","cases":192,"numeric32":32,"numeric32_lifetime":32,"multiview8":8,"alias64":64,"alias64_lifetime":64,"fill16":16,"fill16_lifetime":16,"fill72":72,"fill72_lifetime":72,"alias64_frozen_fields":416,"fill16_frozen_fields":3296,"fill72_frozen_fields":14832,"numeric_archived_fresh_full_streams":160,"all_original_runners_observers_comparators_unchanged":True,"entire_saved_wire_replay":True,"all_input_bytes_and_nine_fields_unchanged":True,"torch_executed":False,"frozen_actual_torch_captures_used":True,"products":products,"alias64_comparison":ap,"fill16_report":fp,"fill72_native":np,"fill72_replay":rp,"fill72_comparison":cp,"phases":phases,"full_pytorch_rewrite_complete":False}
    report_pin=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":report_pin,"cases":192}).decode(),end="",flush=True)
if __name__=="__main__":main()
