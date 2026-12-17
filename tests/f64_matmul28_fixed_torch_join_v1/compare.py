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
    p.add_argument("--native-gzip-base64",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--native-sources",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.f64-matmul28.complete-native-Torch-join.v1",status="FAIL",
        error=None,failures=[],inputs={},audit=AUDIT,processes_launched=False,Torch_imported=False,
        raw_Owner_archives_replayed_in_this_join=False,original_raw_native_report_not_rewritten=True,
        new_numerical_execution=False,full_pytorch_rewrite_complete=False)
    def bind(path,expected=None):
        b=read(path);q=pin(b)
        if expected is not None:need(q==simple(expected),"whole expected original "+str(path))
        old=report["inputs"].setdefault(str(path),q);need(old==q,"complete bound input stable")
        return b
    try:
        encoded=bind(a.native_gzip_base64,dict(bytes=118013,sha256="45dad1f677a1e16f6a9037888dae107dda4afd658d29dc95d07107f970b02e11"))
        compressed=base64.b64decode(encoded,validate=False)
        native_raw=gzip.decompress(compressed)
        need(pin(native_raw)==dict(bytes=5623364,sha256="f967be5502fb04405161c867488d241c68cbf3557005ce6d0a73019b98a36a9f"),"whole original actual native28 report from fixed Git")
        (a.output/"original-native28-report.json").write_bytes(native_raw)
        n=json.loads(native_raw)
        need(n["status"]=="PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER" and n["cases"]==len(n["rows"])==28
             and n["failed_cases"]==[] and n["frames"]==656 and n["complete_Owner_endpoints"]==1312
             and n["native_executed"] is True and n["Torch_executed"] is False and n["predecessor"] is False,
             "complete actual native28 report scope")
        need(n["source"]["sha256"]=="7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147"
             and n["native"]["sha256"]=="b3decbe47ef0507d272228062025eecb924094403e65f3a742c186ae10b251ed",
             "same exact frozen source and image")
        need({Path(k).name for k in n["inputs"]}=={q.name for q in a.native_sources.iterdir()},"whole original native observer source census")
        for path,want in n["inputs"].items():bind(a.native_sources/Path(path).name,want)
        plan_raw=bind(a.native_sources/"cases.json",dict(bytes=17556,sha256="8c90f1932217603443a179f80491169fa7304236e13f888dccb6bd7c97a73d34"))
        plan=json.loads(plan_raw)
        suite_raw=bind(a.reference/"report.json",dict(bytes=11445,sha256="40b933e14627af8f1be600be534d393bbd3f5ce00898c5a782eba9b046519ec8"))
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
        need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH28_AND_FULL_CUSTODY" and suite["entire_before_after_custody_equal"] is True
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
        need(t["status"]=="OBSERVED_ALL28_ACTUAL_FIXED_TORCH_MATMUL" and t["cases"]==len(t["rows"])==28
             and t["actual_process"]["pid"]==receipt["pid"] and t["actual_process"]["argv"]==receipt["argv"]
             and t["original_eleven_report"]==pin(prov_raw) and t["source_manifest"]==suite["source_manifest"]
             and t["rng_unchanged"] is True and t["rng_before_hex"]==t["rng_after_hex"] and t["all_inputs_unchanged"] is True
             and t["audit"]==t["original_audit"]==dict(process_attempts=0),"whole same-input actual reference")
        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
                "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
        rows=[];successes=exceptions=grad=values=0
        for spec,nr,tr in zip(plan["cases"],n["rows"],t["rows"],strict=True):
            need(nr["spec"]==tr["spec"]==spec and nr["name"]==tr["name"]==spec["name"],"every fixed literal input and ordering identical")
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
        need((successes,exceptions,grad,values)==(20,6,2,150),"whole fixed20+6+2 and150 values")
        report.update(rows=rows,cases=28,numeric_forward_cases=successes,forward_values=values,shape_dtype_refusals=exceptions,
                      unsupported_F64_gradient_cases=grad,actual_reference=pin(t_raw),original_provenance=pin(prov_raw),
                      original_native=pin(native_raw),source=n["source"],native=n["native"],
                      whole_report_native_frames=656,whole_report_Owner_endpoints=1312,all11_original_predicates=True,
                      entire_before_after_custody_equal=True)
        need(not report["failures"],"all supported logical, physical and metadata comparisons")
        for path,want in report["inputs"].items():need(pin(read(path))==want,"every complete input unchanged at end")
        report["status"]="PASS_ALL20_FORWARD_NUMERICS_AND_ALL28_EXPLICIT_SCOPE_WITH_ACTUAL_FIXED_TORCH"
    except BaseException:report["error"]=traceback.format_exc()
    report["audit"]=dict(AUDIT)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","numeric_forward_cases","forward_values","shape_dtype_refusals","unsupported_F64_gradient_cases","audit","failures","error")}),flush=True)
    return int(report["status"]!="PASS_ALL20_FORWARD_NUMERICS_AND_ALL28_EXPLICIT_SCOPE_WITH_ACTUAL_FIXED_TORCH")
if __name__=="__main__":raise SystemExit(main())
