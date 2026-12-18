"""Run the unmodified final argument-source CLI and controls on CPython 3.12."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
MANIFEST="276ae34c8cdc33947ef044627ddf8c78465f9b55369a186ea76055a99f8b0d2e"
PACKAGER="38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
SOURCE="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
    if not ok:raise ValueError("final3485 hosted source: "+message)
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def snapshot(p):
    p=Path(p);s=p.lstat()
    need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,
         "one canonical regular input")
    b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in FIELDS),"stable full read")
    return dict(path=str(p),**pin(b),physical={k:getattr(t,k) for k in FIELDS})
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,"complete output readback")
def process(argv,cwd,out):
    out.mkdir(parents=True,exist_ok=False)
    cpus=sorted(os.sched_getaffinity(0));need(cpus,"one available CPU")
    request=dict(argv=[str(x) for x in argv],cwd=str(cwd),timeout_seconds=1200,
        cleanup_seconds=15,address_space_bytes=4*(1<<30),cpus=[cpus[0]],umask=0o022)
    write(out/"request.json",encoded(request))
    def limits():
        resource.setrlimit(resource.RLIMIT_AS,(4*(1<<30),4*(1<<30)))
        os.sched_setaffinity(0,{cpus[0]});os.umask(0o022)
    start=time.monotonic();child=None;timed_out=False;failure=None
    try:
        with (out/"stdout").open("xb") as stdout,(out/"stderr").open("xb") as stderr:
            child=subprocess.Popen(request["argv"],cwd=cwd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
                start_new_session=True,preexec_fn=limits,close_fds=True)
            try:child.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                timed_out=True;deadline=time.monotonic()+15
                os.killpg(child.pid,signal.SIGTERM)
                try:child.wait(timeout=min(2,max(0,deadline-time.monotonic())))
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGKILL)
                    child.wait(timeout=max(0,deadline-time.monotonic()))
    except BaseException:failure=traceback.format_exc()
    terminal=dict(request=request,started=child is not None,pid=child.pid if child else None,
        exit_code=child.returncode if child else None,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
        spawn_or_cleanup_error=failure,stdout=snapshot(out/"stdout"),stderr=snapshot(out/"stderr"),
        stdout_EOF=child is not None and child.returncode is not None,
        stderr_EOF=child is not None and child.returncode is not None,
        HIA_executed=False,Torch_executed=False)
    write(out/"terminal.json",encoded(terminal))
    need(terminal["exit_code"]==0 and not timed_out and failure is None and terminal["stderr"]["bytes"]==0
         and terminal["stdout_EOF"] and terminal["stderr_EOF"],"complete successful source child: "+out.name)
    return terminal
def execute(repo,out):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),"isolated asserted CPython3.12")
    manifest_raw=(HERE/"fixed-inputs.json").read_bytes()
    need(sha(manifest_raw)==MANIFEST and sha((HERE/"package_evidence.py").read_bytes())==PACKAGER,
        "fixed complete manifest and archive writer")
    manifest=json.loads(manifest_raw)
    need(manifest["repository"]=="TrillionniumFoundation/HeptaTorch" and len(manifest["files"])==27
         and manifest["original_producer_files"]==12 and manifest["original_control_files"]==1
         and manifest["compressed_parent_parts"]==11 and manifest["compatibility_producer_files"]==3,
         "entire original twenty-seven input population")
    input_paths=[Path(__file__).resolve(),HERE/"fixed-inputs.json",HERE/"package_evidence.py"]
    for row in manifest["files"]:
        relative=Path(row["repository_path"])
        need(not relative.is_absolute() and ".." not in relative.parts,"fixed repository path")
        path=repo/relative;raw=path.read_bytes()
        need(pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"])
             and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_sha1"],
             "complete original bytes and Git object: "+row["repository_path"])
        need(stat.S_IMODE(path.lstat().st_mode)==row["mode"],"complete original file mode")
        input_paths.append(path)
    before={str(p):snapshot(p) for p in input_paths}
    need(len(before)==30,"all original inputs and three coordinator files")
    write(out/"fixed-inputs.json",manifest_raw)
    deployed={}
    for row in manifest["files"]:
        dest=Path(row["destination"])
        need(not dest.is_absolute() and ".." not in dest.parts,"local fixed input destination")
        path=out/"inputs"/dest;write(path,(repo/row["repository_path"]).read_bytes())
        deployed[row["destination"]]=snapshot(path)
    write(out/"deployed-inputs.json",encoded(deployed))
    compressed=b"".join((out/"inputs"/name).read_bytes() for name in manifest["parent"]["parts"])
    need(pin(compressed)==manifest["parent"]["gzip"],"all original compressed parent bytes")
    parent=gzip.decompress(compressed)
    need(pin(parent)==manifest["parent"]["complete"],"all original parent bytes and complete gzip CRC/EOF")
    parent_path=out/"parent/aggregate.hepta";write(parent_path,parent)
    producer=out/"inputs/original/producer/source.py"
    controls=out/"inputs/original/tests/controls.py"
    python=Path(sys.executable).resolve(strict=True)
    source=process([python,"-I","-S","-B",producer,"--parent",parent_path,"--output",out/"source"],repo,out/"processes/source")
    source_report=json.loads((out/"source/report.json").read_bytes())
    actual=(out/"source/aggregate.hepta").read_bytes()
    need(source_report["status"]=="PASS_ORIGINAL_RANK_SOURCE_SSA_RELATIONS_ONLY"
         and pin(actual)==dict(bytes=11582508,sha256=SOURCE)
         and source_report["gates"]["original_static_gates"]["functions"]==3485,
         "actual complete strict original source CLI")
    tested=process([python,"-I","-S","-B",controls,"--producer",producer,"--parent",parent_path,
        "--candidate",out/"source/aggregate.hepta","--output",out/"controls"],repo,out/"processes/controls")
    controls_report=json.loads((out/"controls/report.json").read_bytes())
    need(controls_report["status"]=="PASS_SOURCE_RELATIONS_AND_SEMANTIC_CONTROLS_ONLY"
         and (controls_report["positive_cases"],controls_report["semantic_refusals"],controls_report["whole_parent_refusals"])==(1,18,2),
         "all unchanged original positive and twenty refusal controls")
    after={str(p):snapshot(p) for p in input_paths}
    need(before==after and deployed=={name:snapshot(out/"inputs"/name) for name in deployed},
         "every original checkout and deployed input remains physically and byte-for-byte unchanged")
    return dict(schema="heptatorch.final3485.hosted-original-source-cli.v1",
        status="PASS_FINAL3485_ORIGINAL_SOURCE_CLI_AND_CONTROLS",
        source=pin(actual),parent=pin(parent),functions=3485,children=2,
        source_process=source,controls_process=tested,
        positive_controls=1,semantic_refusals=18,whole_parent_refusals=2,
        whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
        interpreter=dict(path=str(python),version=sys.version,identity=snapshot(python)),
        compatibility_helpers_preserved_without_execution=True,
        HIA_executed=False,Torch_executed=False,compiler_executed=False,
        actual_two_cold_admitted=False,full_original35_qualified=False,whole_pytorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();repo=a.repository.resolve(strict=True);out=a.output.absolute()
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(repo),"new independent output")
    out.mkdir(parents=True,exist_ok=False);os.umask(0o022);failed=False
    try:report=execute(repo,out)
    except BaseException:
        failed=True;report=dict(schema="heptatorch.final3485.hosted-original-source-cli.v1",
            status="FAIL_FINAL3485_ORIGINAL_SOURCE_CLI_OR_CONTROLS",complete_traceback=traceback.format_exc(),
            HIA_executed=False,Torch_executed=False,actual_two_cold_admitted=False,full_original35_qualified=False)
    write(out/"report.json",encoded(report))
    print(json.dumps(dict(status=report["status"],report=snapshot(out/"report.json")),sort_keys=True))
    return int(failed)
if __name__=="__main__":raise SystemExit(main())

