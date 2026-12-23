"""Restore exact source, cold-build42 units, execute original32+8, and compare full archived wire."""
import argparse,base64,gzip,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import public_common as c
def main():
    c.guard();ap=argparse.ArgumentParser(description=__doc__)
    for name in("repository","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args();pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output)
    c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"absent output outside package");idx=c.index(pkg,a.inputs_sha256)
    for name,pin in idx["repository_inputs"].items():c.read(repo/c.relative(name),pin)
    for key,path in(("compiler",c.direct(a.compiler)),("linker",c.direct(a.linker))):c.read(path,idx["tools"][key]);c.need(os.access(path,os.X_OK),"pinned executable native tool")
    c.unchanged();out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];report={"schema":"heptatorch.f64-rankn-numeric32.public-run.r40.v1","status":"RUNNING","phases":[],"full_pytorch_rewrite_complete":False}
    def phase(label,args,timeout):report["phases"].append(c.phase(out,label,python+args,timeout))
    try:
        phase("restore-source",[pkg/"restore.py","--repository",repo,"--output",out/"source","--inputs-sha256",a.inputs_sha256],600)
        sr=c.parse(c.read(out/"source/restore-report.json")[0]);c.need(sr["status"]=="PASS_EXACT_60_FILE_NUMERIC32_RECONSTRUCTION"and sr["files"]==60,"all restored files")
        for name,pin in idx["source_outputs"].items():c.read(out/"source"/c.relative(name),pin)
        phase("cold42-plus-link",[out/"source/tools/current_runtime/build.py","--manifest",out/"source/tools/current_runtime/source/manifest.json","--source-root",out/"source/tools/current_runtime/source","--compiler",a.compiler,"--linker",a.linker,"--output",out/"native"],900)
        br,bp=c.read(out/"native/build.json");build=c.parse(br)
        c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==3950 and build["units_planned"]==42 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False and build["limits"]==idx["limits"],"fresh42+1 and original14limits")
        for p in build["processes"]:c.need(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["stderr_bytes"]==0 and not p.get("timed_out",False),"complete compiler/linker termination")
        c.need(len(idx["objects"])==42,"all42 object pins")
        for name,pin in idx["objects"].items():c.read(out/"native"/c.relative(name),pin)
        products={"build":bp}
        for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(out/"native"/name,idx["products"][key])[1]
        phase("restore-complete-evidence",[pkg/"restore_evidence.py","--output",out/"evidence","--inputs-sha256",idx["evidence_index"]["sha256"]],300)
        fixture=out/"evidence/frozen32";reference=out/"evidence/torch-reference32/case-results.jsonl"
        c.read(fixture/"FIXTURE_INPUTS.json",idx["fixture_index"]);c.read(reference,idx["reference_decoded"])
        client=out/"source/client/heptatorch";ci=c.read(out/"source/CLIENT_INPUTS.json",idx["source_outputs"]["CLIENT_INPUTS.json"])[1]
        modules=c.parse(c.read(out/"source/CLIENT_INPUTS.json")[0]);profile={"client":str(client),"client_index":ci,"modules":modules,"products":products}
        queries=out/"queries";queries.mkdir()
        for kind,program,template in(("native32","original32.py","original32-request.json"),("multiview8","original8.py","original8-request.json")):
            original=c.parse(c.read(pkg/template,idx["files"][template])[0]);query=json.loads(json.dumps(original));query["output"]=str(out/kind);query["profile"]=profile
            source=c.read(pkg/program,idx["files"][program])[0];key="driver_source"if kind=="native32"else"script";c.need(query[key].encode()==source,"original observer controller bytes")
            if kind=="native32":query["fixture"]=str(fixture);query["fixture_index"]=c.read(fixture/"FIXTURE_INPUTS.json",idx["fixture_index"])[1];query["reference"]=c.read(reference,idx["reference_decoded"])[1]
            for field in original:
                if field not in("output","profile","fixture","fixture_index","reference"):c.need(query[field]==original[field],"only invocation paths/products rebound")
            qp=c.put(queries/(kind+".json"),c.encoded(query))
            phase("actual-"+kind,[pkg/"invoke_json.py","--program",pkg/program,"--program-sha256",idx["files"][program]["sha256"],"--input",queries/(kind+".json"),"--input-sha256",qp["sha256"]],600)
        phase("full-fixed-and-wire-compare",[pkg/"verify_evidence.py","--evidence",out/"evidence","--fresh",out,"--output",out/"comparison","--inputs-sha256",a.inputs_sha256],300)
        ev,ep=c.read(out/"comparison/report.json");comparison=c.parse(ev);c.need(comparison["status"]=="PASS_COMPLETE_FIXED32_8_EVIDENCE_AND_FRESH_COMPARISON"and comparison["fresh"]["archived_fresh_stream_pairs"]==160,"all40 cases and160 archived/fresh stream pairs")
        c.unchanged();report.update(status="PASS_COMPLETE_SOURCE_COLD_NATIVE32_8_AND_FROZEN_TORCH_COMPARISON",source_files=60,functions=3950,units=42,native_compilations=42,native_links=1,exact_objects=42,source_external_calls=32751,qualified_identical_image_external_calls=32751,call_headroom=17,original32_semantic_passed=32,original32_lifetime_passed=32,original8_passed=8,actual_native_and_replay_sessions=80,archived_fresh_complete_stream_pairs=160,closed_fixed_tracked_f64_cases=12,products=products,comparison=ep,all_input_bytes_and_nine_physical_fields_unchanged=True,native_runtime_executed_this_run=True,torch_executed_this_run=False,frozen_actual_torch_reference_reused=True,default_runtime_promoted=False,all17_full_rewrite_gates_closed=False)
        rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":products["image"],"native32":32,"multiview8":8}).decode(),end="",flush=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
        raise
if __name__=="__main__":main()
