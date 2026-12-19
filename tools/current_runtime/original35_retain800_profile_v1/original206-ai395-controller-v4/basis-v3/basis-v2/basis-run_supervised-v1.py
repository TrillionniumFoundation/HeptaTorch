#!/usr/bin/env python3
"""Supervise unchanged original206 preparation with the retained original phase budget."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repository","admission","validation-source","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--expected-admission-sha256",required=True);p.add_argument("--expected-source-lock-sha256",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"unchanged isolated original source preparation")
    raw=(HERE/"source-lock.json").read_bytes();need(pin(raw)["sha256"]==a.expected_source_lock_sha256,"whole source lock")
    lock=json.loads(raw);need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"},"complete closed source controller")
    for row in lock["files"]:
        path=HERE/row["path"];st=path.lstat();b=path.read_bytes()
        need(pin(b)=={k:row[k]for k in("bytes","sha256")}and stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==row["mode"]==420,"all complete original controller sources")
    need(pin((HERE/"basis-process.py").read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original supervisor")
    spec=importlib.util.spec_from_file_location("retained800_original206_process",HERE/"basis-process.py");P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/"control";control.mkdir()
    argv=[sys.executable,"-I","-S","-B",str(HERE/"run_prepare.py"),"--repository",str(a.repository.resolve(strict=True)),"--admission",str(a.admission.resolve(strict=True)),"--expected-admission-sha256",a.expected_admission_sha256,"--validation-source",str(a.validation_source.resolve(strict=True)),"--output",str(out/"prepared"),"--audit-output",str(out/"preparation-audit.json")]
    write(control/"request-intent.json",enc(dict(argv=argv,cwd=str(out),timeout_seconds=1200)))
    terminal=P.execute(argv,control,1200,cwd=out);write(control/"terminal.json",enc(terminal))
    clean=terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in BAD)
    report=dict(schema="heptatorch.original35.retained800.original206-supervision.v1",status="PASS_ACTUAL_UNCHANGED_ORIGINAL206_PREPARATION_ONLY"if clean else"FAIL_ACTUAL_ORIGINAL206_PREPARATION",terminal=terminal,source_lock=pin(raw),admission_sha256=a.expected_admission_sha256,repository=str(a.repository),validation_source=str(a.validation_source),phase_timeout_seconds=1200,outer_timeout_seconds=3600,numerical_qualification_transferred=False)
    if clean:
        report["preparation"]=pin((out/"prepared/preparation.json").read_bytes());report["preparation_audit"]=pin((out/"preparation-audit.json").read_bytes())
    write(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if clean else 1
if __name__=="__main__":raise SystemExit(main())

