#!/usr/bin/env python3
"""Restore both complete fixed historical step-word references; execute no backend."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMMON_SHA="5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"
raw=(HERE/"common.py").read_bytes()
assert hashlib.sha256(raw).hexdigest()==COMMON_SHA
import importlib.util
G=importlib.util.module_from_spec(importlib.util.spec_from_file_location("step3884_reference_helpers",HERE/"common.py"))
exec(compile(raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),G.__dict__)
assert (HERE/"common.py").read_bytes()==raw
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def invoke(module,argv):
    original=list(sys.argv)
    try:
        sys.argv=list(argv);result=module.main()
        G.need(result is None or result==0,"entire original restoration returned success")
    finally:sys.argv=original
def terminal(value):
    G.need(value["started"] and value["exit_code"]==0 and value["stdout_EOF"] and value["stderr_EOF"]
        and value["stderr_bytes"]==0 and value["timeout_seconds"]==1200
        and not any(value.get(k) for k in BAD),"all original fixed-reference process predicates")
def main():
    G.environment();p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("historical-root","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();historical=a.historical_root.absolute();out=a.output.absolute()
    G.need(historical.resolve(strict=True)==historical and historical.is_dir(),"fixed ordinary historical checkout")
    G.need(not out.exists(),"independent absent historical restoration output")
    out.mkdir(parents=True,exist_ok=False);inputs=G.Inputs();code=1
    result=dict(schema="heptatorch.step3884.complete-historical-reference-restoration.v1",
        status="FAIL_COMPLETE_HISTORICAL_REFERENCE_RESTORATION",complete_references={},
        complete_original_reference_reports={},original_qualification_inherited=False,
        Torch_executed=False,current_native_executed=False,
        historical_private_files_rechecked_here=False,historical_physical_identity_recreated=False)
    try:
        c,cpin=G.contract();inputs.read(HERE/"contract.json",cpin)
        for name,pin in c["local_inputs"].items():inputs.read(G.relative(HERE,name),pin)
        for name,pin in c["historical_inputs"].items():inputs.read(G.relative(historical,name),pin)
        for profile in ("f32step16","f64step16"):
            wanted=c["profiles"][profile];r=wanted["reference_originals"];target=out/profile
            target.mkdir(parents=True,exist_ok=False);origin=G.relative(historical,r["historical_root"])
            restoration=[]
            if profile=="f32step16":
                for label,name in (("reassemble","reassemble.py"),("verify","verify.py")):
                    pin=c["historical_inputs"][r["historical_root"]+"/"+name]
                    module=G.module(origin/name,"step3884_original_f32_"+label,pin)
                    if label=="reassemble":
                        invoke(module,[str(origin/name),"--index",str(origin/"transport-index.json"),
                            "--output",str(target/"complete-originals.tar.gz"),"--report",str(target/"reassembly.json")])
                        report_path=target/"reassembly.json"
                    else:
                        invoke(module,[str(origin/name),"--archive",str(target/"complete-originals.tar.gz"),
                            "--output",str(target/"original"),"--report",str(target/"verification.json")])
                        report_path=target/"verification.json"
                    report_raw=inputs.read(report_path);restoration.append(dict(name=label,identity=G.identity(report_raw),complete_report=G.decode(report_raw)))
                G.need(restoration[0]["complete_report"]["status"]=="PASS_ALL_TRANSPORT_AND_WHOLE_ARCHIVE_BYTES"
                    and restoration[1]["complete_report"]["status"]=="PASS_ALL10_COMPLETE_REFERENCE_ORIGINALS",
                    "both complete original F32 transport and verification reports")
                original=target/"original"
            else:
                module=G.module(origin/"restore.py","step3884_original_f64_restore",
                    c["historical_inputs"][r["historical_root"]+"/restore.py"])
                invoke(module,[str(origin/"restore.py"),"--index",str(origin/"index.json"),
                    "--parts",str(origin/"parts"),"--output",str(target/"restored")])
                report_path=target/"restored/report.json";report_raw=inputs.read(report_path)
                rr=G.decode(report_raw)
                G.need(rr["status"]=="PASS_COMPLETE_ORIGINALS_REASSEMBLED_AND_RESTORED"
                    and rr["records"]==10 and rr["parts"]==46 and rr["unique_blobs"]==9
                    and rr["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
                    and rr["producer_executed"] is False and rr["Torch_executed"] is False
                    and rr["native_executed"] is False and rr["new_numeric_qualification_granted"] is False,
                    "complete original F64 restoration and read-only audit")
                restoration.append(dict(name="restore",identity=G.identity(report_raw),complete_report=rr))
                original=target/"restored/original/reference-step-word"
            expected=r["complete_original_files"]
            actual=sorted(p.relative_to(original).as_posix() for p in original.rglob("*") if p.is_file())
            G.need(actual==sorted(expected) and len(actual)==10,"all ten original reference files")
            docs={name:inputs.read(G.relative(original,name),pin) for name,pin in expected.items()}
            G.need(sum(map(len,docs.values()))==r["complete_original_bytes"],"entire original reference byte population")
            outer=G.decode(docs["report.json"]);eleven=G.decode(docs["actual-provenance/report.json"])
            data=G.decode(docs[r["mathematics_relative_path"]])
            G.need(outer["status"]==r["outer_status"],"exact original outer reference status")
            G.need(outer["entire_before_after_custody_equal"] is True and outer["lock_released_before_native_join"] is True,
                "historical complete custody and lock-release predicates retained")
            if profile=="f32step16":
                G.need(outer["all_inputs_unchanged"] is True,"entire original F32 source inputs unchanged")
            else:
                G.need((outer["cases"],outer["cycles"],outer["snapshots"],outer["private_files"],outer["official_members"])==
                    (16,128,3168,17467,12567),"complete original F64 reference population")
                G.need(G.decode(docs["process/runner.json"])==outer["process"]
                    and G.decode(docs["process/request-intent.json"])==outer["request_intent"],"whole original F64 process records")
                terminal(outer["process"])
                for stream in ("stdout","stderr"):
                    G.need(G.identity(docs["process/runner."+stream])==dict(bytes=outer["process"][stream+"_bytes"],
                        sha256=outer["process"][stream+"_sha256"]),"complete original F64 process stream")
                G.need(G.identity(docs["actual-provenance/report.json"])==outer["actual_eleven_report"]
                    and data["actual_process"]==eleven["actual_process"],"same original eleven-predicate process")
            G.need(docs["complete-private-before.json"]==docs["complete-private-after.json"]
                and G.identity(docs["complete-private-before.json"])==r["historical_custody"],"all original custody bytes retained")
            G.need(eleven["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
                and len(eleven["oracle_provenance"]["checks"])==11
                and all(v is True for v in eleven["oracle_provenance"]["checks"].values()),"every original actual reference predicate")
            t=G.decode(docs["process/runner.json"]);terminal(t);G.need(docs["process/runner.stderr"]==b"","original empty stderr")
            G.need(data["status"]==wanted["reference_status"] and data["inputs_unchanged"] and data["rng_unchanged"]
                and data["cases"]==16 and len(data["rows"])==16 and data["cycles"]==128 and data["snapshots"]==3168
                and data["audit"]==data["original_audit"]==dict(process_attempts=0),"complete mathematical report and original read-only observations")
            case_raw=inputs.read(HERE/profile/"cases.json",wanted["cases"]);plan=G.decode(case_raw)
            G.need(data["case_source"]==G.identity(case_raw)
                and [row["spec"] for row in data["rows"]]==plan["cases"]
                and all(row["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" for row in data["rows"]),
                "every complete fixed case object and reference observation")
            path=original/r["mathematics_relative_path"];raw=inputs.read(path,wanted["reference"])
            result["complete_references"][profile]=dict(path=str(path),identity=G.identity(raw),
                historical_publication=c["historical_publication"],original_reports=10,
                complete_original_bytes=r["complete_original_bytes"],source_cases=G.identity(case_raw),
                original_private_custody=r["historical_custody"],fresh_Torch_executed=False,
                historical_private_environment_recreated=False)
            result["complete_original_reference_reports"][profile]=dict(
                root=str(original),files={name:G.identity(value) for name,value in docs.items()},
                original_outer_report=outer,complete_eleven_predicate_report=eleven,
                original_process=t,restoration=restoration,historical_physical_records_preserved=True,
                historical_absolute_paths_preserved=True,current_inodes_claimed_equal_to_history=False)
            del docs,data
        result["complete_inputs"]=inputs.finish()
        result.update(status="PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY",
            original_complete_files=20,original_complete_bytes=58095591,
            all_current_restoration_inputs_unchanged=True,current_native_executed=False,Torch_executed=False)
        code=0
    except BaseException:result["complete_failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",result)
        print(json.dumps({k:result.get(k) for k in ("schema","status","original_complete_files",
            "original_complete_bytes","Torch_executed","current_native_executed","complete_failure")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
