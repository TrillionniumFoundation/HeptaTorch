"""Run only the new source producer and finite pure-parser controls."""
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/portable_f64_factory3485_parse_cache_v1"
OUT=ROOT/"execution-v1"
LOCK="dbe0a4659695f0bf2ddd3788cd47fb3addd1594c25dce8f50d9bfa99d93db63a"
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw
def snapshot():
    paths=sorted(p for p in PKG.rglob("*") if p.is_file())+[Path(__file__)]
    return {str(p):dict(bytes=len(p.read_bytes()),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mode=p.stat().st_mode & 0o777) for p in paths}
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.umask(0o022)
assert not OUT.exists()
old_mask=os.umask(0o022)
OUT.mkdir(mode=0o755)
before=snapshot();save(OUT/"inputs-before.json",before)
overall=[]
try:
    for label,script in (("source","source.py"),("controls","controls.py")):
        stage=OUT/label;stage.mkdir(mode=0o755)
        argv=[sys.executable,"-I","-S","-B",str(PKG/script),"--expected-inputs-sha256",LOCK,"--output",str(stage/"actual")]
        request=dict(argv=argv,cwd=str(PKG),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022,inherited_umask=old_mask,
                     full_reader_executed=False,native_executed=False,Torch_executed=False)
        save(stage/"request.json",request);start=time.monotonic()
        try:
            result=subprocess.run(argv,cwd=PKG,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
            stdout,stderr=result.stdout,result.stderr
            terminal=dict(returncode=result.returncode,elapsed_seconds=time.monotonic()-start,timed_out=False,stdout_eof=True,stderr_eof=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-start,timed_out=True,stdout_eof=False,stderr_eof=False,error_type=type(error).__name__)
        save(stage/"stdout",stdout);save(stage/"stderr",stderr);save(stage/"terminal.json",terminal)
        overall.append(dict(stage=label,terminal=terminal))
        if terminal["returncode"]!=0:
            save(OUT/"terminal.json",dict(status="FAIL_SOURCE_ONLY_CHILD",stages=overall))
            raise SystemExit(1)
    after=snapshot();save(OUT/"inputs-after.json",after)
    assert before==after
    save(OUT/"terminal.json",dict(status="PASS_SOURCE_PRODUCER_AND_FINITE_PURE_PARSER_CONTROLS_ONLY",stages=overall))
    print(json.dumps(dict(status="PASS_SOURCE_PRODUCER_AND_FINITE_PURE_PARSER_CONTROLS_ONLY",stages=overall),sort_keys=True))
finally:
    os.umask(old_mask)
