#!/usr/bin/env python3
"""Compare exact completed native28 to the same-input actual fixed Torch28 without processes."""
import sys
AUDIT={"process_attempts":0,"torch_import_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("complete join launches no processes")
    if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
        AUDIT["torch_import_attempts"]+=1
        raise RuntimeError("complete join imports no Torch")
sys.addaudithook(audit)
import argparse,base64,gzip,hashlib,json,stat,traceback
from pathlib import Path

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link complete input "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole input")
    return b
def simple(v):return {k:v[k] for k in ("bytes","sha256")}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native-report","pure-report","build-directory","native-sources","reference","reference-relocations","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--variant",choices=("standalone2792","combined2806"),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    cfg=json.loads("{\"standalone2792\":{\"functions\":2792,\"source\":\"24b2ecb9a21f7382ad9746a1871fca5f5e76addad85982d8f9620a7eeea762b2\",\"image\":\"20492b880eeb90e851c468505a79c17997ad1d6fac907ec05894f2b1e9f737fd\",\"report\":{\"bytes\":11557991,\"sha256\":\"2abe7f6e230e0324ef64429cdc858dc963b3dc8d21ebe4c962e2b419c0440bfb\"},\"pure\":{\"bytes\":178078,\"sha256\":\"700a404a82899d9187655c193aedf000a96cd5123e1020c78a701a18eaeca6c8\"}},\"combined2806\":{\"functions\":2806,\"source\":\"5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e\",\"image\":\"94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac\",\"report\":{\"bytes\":11558567,\"sha256\":\"8437be3b5a3f03185fc86bc1cd37f2fdaa56e1b0b4a1f92602a597f6ed14cd2c\"},\"pure\":{\"bytes\":178711,\"sha256\":\"1e836852a17f31a609c800204d852ab7ea6e3c00c1c797ebe7a1ab5e13330635\"}}}")[a.variant]
    relocation_raw=read(a.reference_relocations);relocations=json.loads(relocation_raw)
    need(isinstance(relocations,dict) and all(isinstance(k,str) and isinstance(v,str) for k,v in relocations.items()),"explicit full path relocation")
    report=dict(schema="heptatorch.rankn52.fixed-Torch48.complete-join.v1",status="FAIL",error=None,failures=[],inputs={},
        variant=a.variant,audit=AUDIT,processes_launched=False,Torch_imported=False,new_numerical_execution=False,
        original_raw_native_report_not_rewritten=True,current_private_environment_rechecked=False,
        reference_paths_relocated=True,relocation_uses={},full_pytorch_rewrite_complete=False)
    def bind(path,expected=None):
        original=str(path);path=relocations.get(original,original)
        if path!=original:report["relocation_uses"][original]=path
        b=read(path);q=pin(b)
        if expected is not None:need(q==simple(expected),"whole expected original "+str(path))
        old=report["inputs"].setdefault(str(path),q);need(old==q,"complete bound input stable")
        return b
    try:
        bind(a.reference_relocations,pin(relocation_raw));bind(Path(__file__))
        native_raw=bind(a.native_report,cfg["report"]);n=json.loads(native_raw)
        need(n["status"]=="PASS_ALL52_NORMAL_RANKN_CASES_AND_COMPLETE_OWNER" and n["cases"]==len(n["rows"])==52
             and n["failed_cases"]==[] and n["frames"]==948 and n["complete_Owner_endpoints"]==1896
             and n["native_executed"] is True and n["Torch_executed"] is False,"whole exact successful native52 scope")
        need(n["source"]["sha256"]==cfg["source"] and n["native"]["sha256"]==cfg["image"],"same exact source and native image")
        source_index=json.loads(bind(a.native_sources/"source-index.json"))
        census={p.relative_to(a.native_sources).as_posix() for p in a.native_sources.rglob("*") if p.is_file()}
        need(census==set(source_index["files"])|{"source-index.json"},"whole native observer source census")
        expected={str(a.native_sources/name) for name in census}|{str(a.build_directory/name) for name in ("build.json","runtime.hepta","heptatorch")}
        need(set(n["inputs"])==expected,"every native source/build/image input exactly")
        for path,want in n["inputs"].items():bind(path,want)
        for name,want in source_index["files"].items():bind(a.native_sources/name,want)
        build_raw=bind(a.build_directory/"build.json",n["build_report"]);build=json.loads(build_raw)
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==cfg["functions"] and build["units_planned"]==54
             and not build["objects_reused"] and build["all_inputs_unchanged"] and build["source_sha256"]==cfg["source"]
             and build["native_sha256"]==cfg["image"],"whole actual cold source and image admission")
        bind(a.build_directory/"runtime.hepta",n["source"]);bind(a.build_directory/"heptatorch",n["native"])
        pure_raw=bind(a.pure_report,cfg["pure"]);pure=json.loads(pure_raw)
        need(pure["status"]=="PASS_ALL52_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==52
             and pure["frames"]==948 and pure["Owner_endpoints"]==1896 and pure["physical_files"]==629
             and pure["logical_Owner_bytes"]==1289000256 and pure["source"]==n["source"] and pure["native"]==n["native"]
             and pure["original_report"]==pin(native_raw) and pure["all_inputs_unchanged"] is True
             and pure["complete_original_case_reports_equal"] is True and pure["native_executed"] is False
             and pure["Torch_executed"] is False and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),
             "same-image full independent raw replay and earliest audit")
        for path,want in pure["inputs"].items():bind(path,want)
        plan_raw=bind(a.native_sources/"cases.json",dict(bytes=58473,sha256="57577df8cf026ae53c903755feef6884a7d829ad3c7719a1a915a882234d682d"))
        plan=json.loads(plan_raw)
        suite_raw=bind(a.reference/"report.json",dict(bytes=13866,sha256="47e08898b066d3b8cbfc8ecb38ed5fac9f1fb3a7ef4340725547946ab1ccd738"))
        suite=json.loads(suite_raw)
        t_raw=bind(a.reference/"actual-provenance/matmul-report.json",suite["actual_matmul_report"]);t=json.loads(t_raw)
        prov_raw=bind(a.reference/"actual-provenance/report.json",suite["actual_eleven_report"]);prov=json.loads(prov_raw)
        receipt_raw=bind(a.reference/"process/runner.json");receipt=json.loads(receipt_raw)
        need(receipt==suite["process"] and receipt["exit_code"]==0 and receipt["started"] is True and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"]
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True,"complete original actual child success")
        for channel in ("stdout","stderr"):
            bind(a.reference/("process/runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
        need(receipt["stderr_bytes"]==0,"empty actual child stderr")
        need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH48_AND_FULL_CUSTODY" and suite["entire_before_after_custody_equal"] is True
             and suite["lock_released_before_join"] is True and suite["all_inputs_unchanged"] is True
             and suite["private_files"]==17467 and suite["official_members"]==12567,"complete original custody suite")
        before=bind(suite["before"]["path"],suite["before"])
        after=bind(suite["after"]["path"],suite["after"])
        need(before==after,"every original private and official member record before/after equal")
        del before,after
        for path,want in suite["inputs"].items():bind(path,want)
        for path,want in suite["fixed_sources"].items():bind(path,want)
        need(prov["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and len(prov["oracle_provenance"]["checks"])==11 and all(v is True for v in prov["oracle_provenance"]["checks"].values())
             and prov["actual_process"]["pid"]==receipt["pid"] and prov["actual_process"]["argv"]==receipt["argv"]
             and prov["actual_process"]["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
             and prov["audit"]==dict(process_attempts=0),"same child all11 actual provenance")
        need(t["status"]=="OBSERVED_ALL48_ACTUAL_FIXED_TORCH_MATMUL" and t["cases"]==len(t["rows"])==48
             and t["actual_process"]["pid"]==receipt["pid"] and t["actual_process"]["argv"]==receipt["argv"]
             and t["original_eleven_report"]==pin(prov_raw) and t["source_manifest"]==suite["source_manifest"]
             and t["rng_unchanged"] is True and t["rng_before_hex"]==t["rng_after_hex"] and t["all_inputs_unchanged"] is True
             and t["audit"]==t["original_audit"]==dict(process_attempts=0),"whole same-input actual reference")
        need(set(relocations)==set(suite["inputs"])|set(suite["fixed_sources"])|{suite["before"]["path"],suite["after"]["path"]},"exact original reference relocation census")
        intent=json.loads(bind(a.reference/"process/request-intent.json"))
        need(intent==suite["request_intent"] and intent["argv"]==receipt["argv"] and intent["timeout_seconds"]==receipt["timeout_seconds"],"complete original request and argv")
        need(prov["actual_process"]["cwd"]==t["actual_process"]["cwd"]==intent["cwd"],"original actual cwd unchanged")
        reference_plan=json.loads(bind("/data/heptatorch-matmul-rankn-r3-v1/reference-source-v1/cases.json"))
        need(reference_plan["cases"]==[x for x in plan["cases"] if x["scope"]!="native-resource-bound-only"]
             and [x["spec"] for x in t["rows"]]==reference_plan["cases"] and len({x["name"] for x in t["rows"]})==48,
             "all actual48 literal specs/order exactly equal native52 except four explicit resource controls")
        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
                "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
        rows=[];successes=exceptions=grad=values=resources=ref_index=0
        for spec,nr in zip(plan["cases"],n["rows"],strict=True):
            need(nr["spec"]==spec and nr["name"]==spec["name"] and nr["status"]=="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER"
                 and nr["error"] is None and nr["native_exit_code"]==0 and nr["observed_matmul_status"]==spec["error"],"complete native52 row")
            if spec["scope"]=="native-resource-bound-only":
                need(spec["error"]==2 and "result" not in nr,"explicit native-only resource bound")
                rows.append(dict(name=spec["name"],scope="native-only resource bound; no Torch parity claimed",native_status=2,native_pid=nr["actual_pid"]))
                resources+=1;continue
            tr=t["rows"][ref_index];need(tr["index"]==ref_index,"actual reference order");ref_index+=1
            need(nr["spec"]==tr["spec"]==spec and nr["name"]==tr["name"]==spec["name"],"every fixed literal input and ordering identical")
            need(nr["status"]=="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER" and nr["error"] is None and nr["native_exit_code"]==0
                 and nr["observed_matmul_status"]==spec["error"] and tr["actual_pid"]==receipt["pid"],"actual per-case native and Torch identities")
            entry=dict(name=spec["name"],native_pid=nr["actual_pid"],Torch_pid=tr["actual_pid"],native_status=nr["observed_matmul_status"],comparisons=[])
            for role in ("input_a","input_b"):
                for field in fields:
                    equal=nr[role][field]==tr[role][field]
                    if not equal:report["failures"].append(dict(name=spec["name"],role=role,field=field,native=nr[role][field],reference=tr[role][field]))
                entry["comparisons"].append(dict(role=role,fields=list(fields),all_equal=all(nr[role][f]==tr[role][f] for f in fields)))
            if spec["error"]==0:
                need(tr["exception"] is None and tr["result"] is not None,"supported forward actual Torch success")
                for field in fields:
                    equal=nr["result"][field]==tr["result"][field]
                    if not equal:report["failures"].append(dict(name=spec["name"],role="result",field=field,native=nr["result"][field],reference=tr["result"][field]))
                entry["comparisons"].append(dict(role="result",fields=list(fields),all_equal=all(nr["result"][f]==tr["result"][f] for f in fields)))
                successes+=1;values+=nr["result"]["numel"]
            elif spec["scope"]=="unsupported-native-gradient":
                need(spec["error"]==nr["observed_matmul_status"]==7,"explicit unsupported high-rank AD")
                need(tr["exception"] is None and tr["result"]["requires_grad"] is True and tr["result"]["is_leaf"] is False,
                     "explicit unsupported native high-rank gradient remains outside forward qualification")
                entry["scope"]="native high-rank gradient unsupported; actual Torch success retained";grad+=1
            else:
                need(spec["error"] in (2,7) and tr["exception"] is not None and tr["result"] is None,
                     "same shape/dtype refusal domain")
                entry["scope"]="native refusal and actual Torch exception";exceptions+=1
            rows.append(entry)
        need((successes,exceptions,grad,values,resources,ref_index)==(36,10,2,344,4,48),"entire original36+10+2+4 and344 values")
        report.update(rows=rows,cases=52,numeric_forward_cases=successes,forward_values=values,shape_dtype_refusals=exceptions,
            unsupported_highrank_gradient_cases=grad,native_resource_refusals=resources,actual_reference=pin(t_raw),
            original_provenance=pin(prov_raw),original_native=pin(native_raw),source=n["source"],native=n["native"],
            whole_report_native_frames=948,whole_report_Owner_endpoints=1896,independent_pure_report=pin(pure_raw),
            all11_original_predicates=True,entire_before_after_custody_equal=True,all_native_pure_input_files_reread=True)
        need(not report["failures"],"all supported logical, physical and metadata comparisons")
        for path,want in report["inputs"].items():need(pin(read(path))==want,"every complete input unchanged at end")
        need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),"zero process/Torch in complete join")
        report["status"]="PASS_ALL36_FORWARD344_VALUES_AND_ALL52_EXPLICIT_SCOPE_WITH_ORIGINAL_FIXED_TORCH48"
    except BaseException:report["error"]=traceback.format_exc()
    report["audit"]=dict(AUDIT)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","numeric_forward_cases","forward_values","shape_dtype_refusals","unsupported_highrank_gradient_cases","native_resource_refusals","audit","failures","error")}),flush=True)
    return int(report["status"]!="PASS_ALL36_FORWARD344_VALUES_AND_ALL52_EXPLICIT_SCOPE_WITH_ORIGINAL_FIXED_TORCH48")
if __name__=="__main__":raise SystemExit(main())
