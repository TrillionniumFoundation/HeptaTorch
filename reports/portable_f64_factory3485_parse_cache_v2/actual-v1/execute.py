"""Execute only the explicit parser source producers and finite controls."""
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/portable_f64_factory3485_parse_cache_v2"
OUT=ROOT/"execution-v1"
LOCK="449173b15cf43734a9d84e7ef46330716415c3ec8b1f4cc4a0099409d8250c30"
CORE_LOCK="3fdf8a3924c424eaface66de3f64082b4acac9d214b0db7d0fbc069b19a9d42d"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")

def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw

def snapshot():
    paths=sorted(p for p in PKG.rglob("*") if p.is_file())+[Path(__file__)]
    result={}
    for p in paths:
        assert not p.is_symlink()
        before=p.stat();raw=p.read_bytes();after=p.stat()
        ident={k:getattr(before,k) for k in FIELDS}
        assert ident=={k:getattr(after,k) for k in FIELDS}
        result[str(p)]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                            mode=before.st_mode & 0o777,physical_identity=ident)
    return result

def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.umask(0o022)

assert not OUT.exists()
old_mask=os.umask(0o022)
OUT.mkdir(mode=0o755)
before=snapshot();save(OUT/"inputs-before.json",before)
stages=[]
try:
    for label,script,wanted in (
        ("prepare","prepare.py",LOCK),("source","core/source.py",CORE_LOCK),
        ("controls","core/controls.py",CORE_LOCK),("trace","trace_controls.py",LOCK)):
        stage=OUT/label;stage.mkdir(mode=0o755)
        argv=[sys.executable,"-I","-S","-B",str(PKG/script),
              "--expected-inputs-sha256",wanted,"--output",str(stage/"actual")]
        if label=="trace":
            control=OUT/"controls/actual/report.json"
            argv += ["--controls-report",str(control),"--expected-controls-sha256",
                     hashlib.sha256(control.read_bytes()).hexdigest()]
        request=dict(argv=argv,cwd=str(PKG),timeout_seconds=60,address_space_bytes=512*(1<<20),
                     cpu_count=1,umask=0o022,inherited_umask=old_mask,
                     full_reader_executed=False,native_executed=False,Torch_executed=False)
        save(stage/"request.json",request);start=time.monotonic()
        try:
            result=subprocess.run(argv,cwd=PKG,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                  timeout=60,preexec_fn=limits)
            stdout,stderr=result.stdout,result.stderr
            terminal=dict(returncode=result.returncode,elapsed_seconds=time.monotonic()-start,
                          timed_out=False,stdout_eof=True,stderr_eof=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-start,timed_out=True,
                          stdout_eof=False,stderr_eof=False,error_type=type(error).__name__)
        save(stage/"stdout",stdout);save(stage/"stderr",stderr);save(stage/"terminal.json",terminal)
        stages.append(dict(stage=label,terminal=terminal))
        if terminal["returncode"]!=0:
            save(OUT/"terminal.json",dict(status="FAIL_SOURCE_ONLY_CHILD",stages=stages))
            print(json.dumps(dict(status="FAIL_SOURCE_ONLY_CHILD",stages=stages),sort_keys=True))
            raise SystemExit(1)
    after=snapshot();save(OUT/"inputs-after.json",after)
    assert before==after
    value=dict(status="PASS_PARSER_V2_SOURCE_ORIGINAL_FINITE_AND_ALL_142_COMPLETE_TRACE_CONTROLS_ONLY",
               stages=stages,inputs_unchanged=True,full_reader_executed=False,native_executed=False,
               Torch_executed=False,performance_qualified=False)
    save(OUT/"terminal.json",value)
    print(json.dumps(value,sort_keys=True))
finally:
    os.umask(old_mask)
