#!/usr/bin/env python3
"""Join the exact original native94 report to actual fixed Torch94; retain four factory blockers."""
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
    p.add_argument("--native-report",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--native-sources",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.typed-matmul94.complete-native-Torch-join.v1",status="FAIL",
        error=None,failures=[],inputs={},audit=AUDIT,processes_launched=False,Torch_imported=False,
        raw_Owner_archives_replayed_in_this_join=False,original_raw_native_report_not_rewritten=True,
        new_numerical_execution=False,full_pytorch_rewrite_complete=False)
    def bind(path,expected=None):
        b=read(path);q=pin(b)
        if expected is not None:need(q==simple(expected),"whole expected original "+str(path))
        old=report["inputs"].setdefault(str(path),q);need(old==q,"complete bound input stable")
        return b
    try:
        bind(Path(__file__))
        native_raw=bind(a.native_report,dict(bytes=18057893,sha256="4adb7076e48b56e6ca41fc9c6b69a94f081d98565f059734239c73f3dbad23a7"))
        encoded=base64.b64encode(gzip.compress(native_raw,compresslevel=9,mtime=0))+b"\n"
        (a.output/"original-native94-report.json.gz.b64").write_bytes(encoded)
        report["lossless_original_native_archive"]=pin(encoded)
        n=json.loads(native_raw)
        factory_names=("half-reject-F64-grad-left","half-reject-F64-grad-right","bf16-reject-F64-grad-left","bf16-reject-F64-grad-right")
        need(n["status"]=="FAIL_NORMAL_CASES" and n["cases"]==len(n["rows"])==94
             and n["failed_cases"]==list(factory_names) and n["frames"]==2154 and n["complete_Owner_endpoints"]==4308
             and n["native_executed"] is True and n["Torch_executed"] is False and n["predecessor"] is False,
             "complete original native94 report retains its four setup failures")
        need(n["source"]["sha256"]=="d1bccbec4311f08cbc1ee7de4878379479da92611d1b42aa8c6e2bcdbf2bd8f8"
             and n["native"]["sha256"]=="b7917529d37d49de54adacab6bdd4f377d738f74e50098a2e764869854c2a539",
             "same exact frozen source and image")
        need({Path(k).name for k in n["inputs"]}=={q.name for q in a.native_sources.iterdir()},"whole original native observer source census")
        for path,want in n["inputs"].items():bind(a.native_sources/Path(path).name,want)
        plan_raw=bind(a.native_sources/"cases.json",dict(bytes=55362,sha256="7890c4c2b0e9495a254820945130894539d7f37e6da84653c8b464cf4c93cb3f"))
        plan=json.loads(plan_raw)
        suite_raw=bind(a.reference/"report.json",dict(bytes=12948,sha256="490cc62e45e657a085bb2d2cc1ed1290f4b69d8255a022486dc69fa5cbf43ee6"))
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
        need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH94_AND_FULL_CUSTODY" and suite["entire_before_after_custody_equal"] is True
             and suite["lock_released_before_join"] is True and suite["all_inputs_unchanged"] is True
             and suite["private_files"]==17467 and suite["official_members"]==12567,"complete original custody suite")
        before=bind(a.reference/"complete-private-before.json",suite["before"])
        after=bind(a.reference/"complete-private-after.json",suite["after"])
        need(before==after,"every original private and official member record before/after equal")
        del before,after
        for path,want in suite["inputs"].items():bind(path,want)
        for path,want in suite["fixed_sources"].items():bind(path,want)
        need(prov["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and len(prov["oracle_provenance"]["checks"])==11 and all(v is True for v in prov["oracle_provenance"]["checks"].values())
             and prov["actual_process"]["pid"]==receipt["pid"] and prov["actual_process"]["argv"]==receipt["argv"]
             and prov["actual_process"]["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
             and prov["audit"]==dict(process_attempts=0),"same child all11 actual provenance")
        need(t["status"]=="OBSERVED_ALL94_ACTUAL_FIXED_TORCH_MATMUL" and t["cases"]==len(t["rows"])==94
             and t["actual_process"]["pid"]==receipt["pid"] and t["actual_process"]["argv"]==receipt["argv"]
             and t["original_eleven_report"]==pin(prov_raw) and t["source_manifest"]==suite["source_manifest"]
             and t["rng_unchanged"] is True and t["rng_before_hex"]==t["rng_after_hex"] and t["all_inputs_unchanged"] is True
             and t["audit"]==t["original_audit"]==dict(process_attempts=0),"whole same-input actual reference")
        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
                "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
        rows=[];successes=exceptions=grad=values=factory=0
        for index,(spec,nr,tr) in enumerate(zip(plan["cases"],n["rows"],t["rows"],strict=True)):
            need(nr["spec"]==tr["spec"]==spec and nr["name"]==tr["name"]==spec["name"],"every fixed literal input and ordering identical")
            if spec["name"] in factory_names:
                need(spec["error"]==5 and spec["a"]["dtype"]==spec["b"]["dtype"] and spec["a"]["dtype"] in (5,6)
                     and spec["a"]["requires"]+spec["b"]["requires"]==1,"exact four unsupported Half/BFloat16 factory inputs")
                need(nr["status"]=="FAIL" and nr["native_exit_code"]==0 and "actual original typed factory" in nr["error"]
                     and "observed_matmul_status" not in nr and not nr.get("cleanup_errors") and not nr.get("finish_error"),
                     "original setup failures remain failed; matmul was not reached")
                need(nr["frames"]==(1 if spec["a"]["requires"] else 3) and nr["complete_Owner_endpoints"]==2*nr["frames"],
                     "complete fixed setup-failure Owner endpoint extent")
                need(tr["actual_pid"]==receipt["pid"] and tr["exception"] is None and tr["result"]["requires_grad"] is True
                     and tr["result"]["is_leaf"] is False,"actual Torch supports these inputs; native factory remains open")
                rows.append(dict(index=index,name=spec["name"],status="OPEN_NATIVE_FACTORY_REQUIRES_GRAD",
                    native_original_status=nr["status"],native_pid=nr["actual_pid"],Torch_pid=tr["actual_pid"],
                    observed_matmul_status=None,original_error=nr["error"],comparisons=[]))
                factory+=1
                continue
            need(nr["status"]=="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER" and nr["error"] is None and nr["native_exit_code"]==0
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
            elif spec["error"]==5:
                need(tr["exception"] is None and tr["result"]["requires_grad"] is True and tr["result"]["is_leaf"] is False,
                     "explicit unsupported native F64 gradient remains outside forward qualification")
                entry["scope"]="native F64 gradient unsupported; actual Torch success retained";grad+=1
            else:
                need(spec["error"] in (2,7) and tr["exception"] is not None and tr["result"] is None,
                     "same shape/dtype refusal domain")
                entry["scope"]="native refusal and actual Torch exception";exceptions+=1
            rows.append(entry)
        need((successes,exceptions,grad,values,factory)==(70,18,2,408,4),"whole fixed70+18+2+4 and408 values")
        report.update(rows=rows,cases=94,numeric_forward_cases=successes,forward_values=values,shape_dtype_refusals=exceptions,
                      unsupported_F64_gradient_cases=grad,actual_reference=pin(t_raw),original_provenance=pin(prov_raw),
                      original_native=pin(native_raw),source=n["source"],native=n["native"],
                      whole_report_native_frames=2154,whole_report_Owner_endpoints=4308,all11_original_predicates=True,\
                      factory_setup_blockers=factory,complete_94_normal_gate_claimed=False,
                      entire_before_after_custody_equal=True)
        need(not report["failures"],"all supported logical, physical and metadata comparisons")
        for path,want in report["inputs"].items():need(pin(read(path))==want,"every complete input unchanged at end")
        report["status"]="PASS_ALL70_FORWARD_NUMERICS_WITH_ACTUAL_FIXED_TORCH_AND_FOUR_OPEN_FACTORY_CASES"
    except BaseException:report["error"]=traceback.format_exc()
    report["audit"]=dict(AUDIT)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","numeric_forward_cases","forward_values","shape_dtype_refusals","unsupported_F64_gradient_cases","factory_setup_blockers","audit","failures","error")}),flush=True)
    return int(report["status"]!="PASS_ALL70_FORWARD_NUMERICS_WITH_ACTUAL_FIXED_TORCH_AND_FOUR_OPEN_FACTORY_CASES")
if __name__=="__main__":raise SystemExit(main())
