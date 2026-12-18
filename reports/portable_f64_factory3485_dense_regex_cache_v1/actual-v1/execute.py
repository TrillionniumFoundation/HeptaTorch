"""Execute only this new source producer and finite parser controls."""
import hashlib
import json
import os
import resource
import stat
import subprocess
import sys
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/portable_f64_factory3485_dense_regex_cache_v1"
OUT=ROOT/"execution-v1"
LOCK="e60b646c82b2c715ebafb98d6996c453206a2cec64485b3ffa0d70c33b192b80"
NAMES={"inputs.json","cache.py","derive.py","source.py","controls.py","fixtures.py","README.md","basis-dense-parser.py"}
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw
def snapshot():
    assert {p.name for p in PKG.iterdir()}==NAMES
    result={}
    for p in sorted(PKG.iterdir())+[Path(__file__).resolve()]:
        a=p.lstat();before={n:getattr(a,n) for n in FIELDS}
        assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644
        with p.open("rb") as stream:
            assert {n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before
            raw=stream.read()
            assert {n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before
        assert {n:getattr(p.lstat(),n) for n in FIELDS}==before and len(raw)==a.st_size
        result[str(p)]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o644,physical_identity=before)
    return result
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.umask(0o022)
assert not OUT.exists()
old_mask=os.umask(0o022);OUT.mkdir(mode=0o755)
before=snapshot();save(OUT/"inputs-before.json",before)
overall=[];status="FAIL_SOURCE_ONLY_CHILD"
try:
    for label,script in (("source","source.py"),("controls","controls.py")):
        stage=OUT/label;stage.mkdir(mode=0o755)
        argv=[sys.executable,"-I","-S","-B",str(PKG/script),"--expected-inputs-sha256",LOCK,"--output",str(stage/"actual")]
        request=dict(argv=argv,cwd=str(PKG),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,
                     umask=0o022,inherited_umask=old_mask,python=sys.version,
                     only_finite_new_source_and_parser_controls=True,
                     original_reader_budgets_changed=False,full_reader_executed=False,
                     native_executed=False,Torch_executed=False)
        save(stage/"request.json",request);start=time.monotonic()
        try:
            process=subprocess.run(argv,cwd=PKG,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
            stdout,stderr=process.stdout,process.stderr
            terminal=dict(returncode=process.returncode,elapsed_seconds=time.monotonic()-start,
                          timed_out=False,stdout_eof=True,stderr_eof=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b"",error.stderr or b""
            terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-start,timed_out=True,
                          stdout_eof=False,stderr_eof=False,error_type=type(error).__name__)
        save(stage/"stdout",stdout);save(stage/"stderr",stderr);save(stage/"terminal.json",terminal)
        overall.append(dict(stage=label,terminal=terminal))
        if terminal["returncode"]!=0:raise SystemExit(1)
    status="PASS_SOURCE_AND_FINITE_DENSE_REGEX_CONTROLS_ONLY"
finally:
    after=snapshot();save(OUT/"inputs-after.json",after);assert before==after
    terminal=dict(status=status,stages=overall,whole_fixed_package_unchanged=True)
    save(OUT/"terminal.json",terminal)
    print(json.dumps(terminal,sort_keys=True))
    os.umask(old_mask)
