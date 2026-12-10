#!/usr/bin/env python3
"""Publish exact completed original35/F64 reports and process logs without rerunning either."""
import argparse, hashlib, io, json, lzma, stat, tarfile
from pathlib import Path

def need(value,message):
    if not value: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def encoded(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(path):
    before=path.stat();raw=path.read_bytes();after=path.stat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(path.is_file() and not path.is_symlink() and key(before)==key(after),"complete unchanged ordinary file: "+str(path))
    return raw,stat.S_IMODE(before.st_mode)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("execution","controller-directory","controller-status","output"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args();e=a.execution.resolve(strict=True);out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False);sources={}
    def source(name,path,expected=None):
        raw,mode=stable(path);need(expected is None or sha(raw)==expected,"exact completed report: "+name)
        sources[name]=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode)
        return raw
    root=json.loads(source("reports/unified.json",e/"report.json","754acffa1b2a6a995c55502b8bc52769a2b9a1ed35b764821df9616eb4242c63"))
    inner=json.loads(source("reports/original35.json",e/"original35/report.json",root["original35_report_sha256"]))
    q=json.loads(source("reports/qualification.json",e/"original35/native/qualification.json",inner["qualification_sha256"]))
    f64=json.loads(source("reports/mandatory-F64.json",e/"F64/report.json",root["f64_report_sha256"]))
    gate=json.loads(source("reports/original-source-gates.json",e/"source-gates/report.json",root["source_gate_sha256"]))
    source("reports/reference-custody.json",e/"reference-custody.json")
    terminal=json.loads(source("controller/status.json",a.controller_status.resolve(strict=True)))
    need(root["status"]=="PASS_ACTUAL_UNIFIED_ORIGINAL35_AND_F64" and inner["status"]=="PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION"
        and q["status"]=="PASS_CURRENT_RUNTIME_FOCUSED" and root["groups"]==len(q["suites"])==35
        and root["cases"]==q["executed_cases_total"]==q["required_cases_total"]==sum(s["cases"] for s in q["suites"])==16365
        and q["failures"]==[] and all(s["status"]=="PASS" and s["qualified"] is True for s in q["suites"])
        and root["mandatory_f64_cases"]==1124 and root["mandatory_f64_sessions"]==1175
        and root["all_inputs_unchanged"] is True and q["all_inputs_unchanged"] is True
        and root["full_pytorch_rewrite_complete"] is False and q["schema_closure"] is False
        and terminal["state"]=="succeeded" and terminal["exit_code"]==0
        and terminal["output_complete"] is True and terminal["output_durable"] is True
        and terminal["terminal_publication_confirmed"] is True,"complete same-execution native/reader/custody result")
    for stage in root["stages"]:
        receipt=stage["receipt"]
        need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt["forced_cleanup"] and receipt["running_descendants_after_cleanup"]==[]
             and receipt["cleanup_errors"]==[],"every complete coordinator subprocess result")
        directory=e/(stage["name"]+"-execution")
        for path in sorted(directory.rglob("*")):
            if path.is_file():source("coordinator/"+stage["name"]+"/"+path.relative_to(directory).as_posix(),path)
    complete=e/"original35/complete-original35"
    for path in sorted(complete.rglob("*")):
        if path.is_file():source("original35-coordinator/"+path.relative_to(complete).as_posix(),path)
    controller=a.controller_directory.resolve(strict=True)
    for path in sorted(controller.iterdir()):
        if path.is_file():source("controller/"+path.name,path)
    for label in ("stdout","stderr"):
        row=sources["controller/"+label+".log"]
        need(row["bytes"]==terminal["log_bytes"][label]["stored"]==terminal["log_bytes"][label]["seen"]
            and terminal["log_synced"][label] and not terminal["log_truncated"][label],"complete terminal controller stream")
    groups=[]
    for suite in q["suites"]:
        row={k:v for k,v in suite.items() if k not in ("original_report","runner")}
        runner=suite["runner"]
        row["runner"]={k:v for k,v in runner.items() if k!="tracked_processes"}
        row["tracked_processes_count"]=len(runner.get("tracked_processes",[]))
        row["complete_original_report_canonical_sha256"]=sha(encoded(suite["original_report"]))
        row["complete_original_report_retained_in"]="reports/qualification.json"
        groups.append(row)
    (out/"groups.json").write_bytes(encoded(dict(schema="heptatorch.original35.v4.current-group-results.v1",
        groups=groups,count=35,cases=16365,qualification_sha256=inner["qualification_sha256"],
        original_historical_statuses_preserved=True,full_pytorch_rewrite_complete=False)))
    (out/"controller-status.json").write_bytes(encoded(terminal))
    (out/"coordinator-processes.json").write_bytes(encoded(root["stages"]))
    summary={k:v for k,v in root.items() if k not in ("inputs","stages")}
    summary.update(schema="heptatorch.original35.v4.publication-terminal.v1",original35_qualification_sha256=inner["qualification_sha256"],
        current_group_statuses={s["name"]:s["status"] for s in q["suites"]},
        failures=[],controller_job_id=terminal["job_id"],controller_complete=True,
        all35_executed_together=True,old_failed_run_rewritten=False,
        reports_bundle_scope="Complete core reports and process logs; physical producer streams and Owner files are retained in the separate complete execution archive.",
        full_raw_archive_transport_completed=False,controller_log_identities={k:sources["controller/"+k+".log"] for k in ("stdout","stderr")})
    (out/"terminal.json").write_bytes(encoded(summary))
    manifest_raw=encoded(dict(schema="heptatorch.original35.v4.complete-report-log-bundle.v1",files=sources,
        complete_core_reports_included=True,complete_coordinator_logs_included=True,
        complete_physical_execution_archive=False,full_pytorch_rewrite_complete=False))
    (out/"report-log-manifest.json").write_bytes(manifest_raw)
    archive=out/"complete-reports-and-logs.tar.xz"
    with lzma.LZMAFile(archive,"wb",format=lzma.FORMAT_XZ,filters=[{"id":lzma.FILTER_LZMA2,"preset":9,"dict_size":256<<20}]) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
            for name,row in sorted(sources.items()):
                raw,mode=stable(Path(row["path"]));need(sha(raw)==row["sha256"] and mode==row["mode"],"unchanged report/log")
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0;tar.addfile(info,io.BytesIO(raw))
            info=tarfile.TarInfo("MANIFEST.json");info.size=len(manifest_raw);info.mode=0o444;info.mtime=0;tar.addfile(info,io.BytesIO(manifest_raw))
    seen=set()
    with tarfile.open(archive,"r:xz") as tar:
        for member in tar:
            need(member.isfile() and member.name not in seen,"one ordinary archive member");seen.add(member.name);raw=tar.extractfile(member).read()
            if member.name=="MANIFEST.json":need(raw==manifest_raw,"complete embedded manifest")
            else:
                row=sources[member.name];need(sha(raw)==row["sha256"] and len(raw)==row["bytes"] and member.mode==row["mode"],"complete decompressed report/log bytes and mode")
    need(seen==set(sources)|{"MANIFEST.json"},"exact full member census")
    for name,row in sources.items():
        raw,mode=stable(Path(row["path"]));need(sha(raw)==row["sha256"] and mode==row["mode"],"every original report/log unchanged")
    raw=archive.read_bytes()
    receipt=dict(status="PASS_COMPLETE_REPORT_AND_LOG_BUNDLE_READBACK",archive_bytes=len(raw),archive_sha256=sha(raw),
        files=len(sources),payload_bytes=sum(r["bytes"] for r in sources.values()),all_members_read_back=True,original_reports_unchanged=True,
        complete_physical_execution_archive=False,full_pytorch_rewrite_complete=False)
    (out/"bundle-receipt.json").write_bytes(encoded(receipt))
    print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=="__main__": main()
