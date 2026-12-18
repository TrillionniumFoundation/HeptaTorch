"""Actual finite parent6107 producer adaptation and unchanged controls."""
import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/portable_f64_factory3485_parent_custody_pin_v1"
OUT=ROOT/"execution-v1"
LOCK="3bb9b1cf10469dc3eef98fa0f03f4cb15f5dadfcfd56c8b25fa45aba20e673f7"
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
def snapshot():
    paths=sorted(p for p in PKG.rglob("*") if p.is_file())+[Path(__file__)]
    return {str(p):dict(bytes=len(p.read_bytes()),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mode=p.stat().st_mode&0o777) for p in paths}
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.umask(0o022)
assert not OUT.exists()
old_mask=os.umask(0o022);OUT.mkdir(mode=0o755)
before=snapshot();save(OUT/"inputs-before.json",before)
jobs=[
 ("prepare",[sys.executable,"-I","-S","-B",str(PKG/"prepare.py"),"--expected-inputs-sha256",LOCK,"--output",str(OUT/"prepared")]),
 ("derive",[sys.executable,"-I","-S","-B",str(OUT/"prepared/derive.py"),"--basis",str(PKG/"basis-parent-custody.py"),"--output",str(OUT/"derived")]),
 ("controls",[sys.executable,"-I","-S","-B",str(PKG/"controls.py"),"--producer",str(OUT/"prepared/derive.py"),"--basis",str(PKG/"basis-parent-custody.py"),"--output",str(OUT/"controls")])]
results=[]
try:
    for name,argv in jobs:
        stage=OUT/(name+"-process");stage.mkdir(mode=0o755)
        save(stage/"request.json",dict(argv=argv,cwd=str(PKG),timeout_seconds=60,address_space_bytes=512*(1<<20),cpu_count=1,umask=0o022,inherited_umask=old_mask))
        start=time.monotonic()
        try:
            p=subprocess.run(argv,cwd=PKG,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
            terminal=dict(returncode=p.returncode,elapsed_seconds=time.monotonic()-start,timed_out=False,stdout_eof=True,stderr_eof=True)
            stdout,stderr=p.stdout,p.stderr
        except subprocess.TimeoutExpired as error:
            terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-start,timed_out=True,stdout_eof=False,stderr_eof=False)
            stdout,stderr=error.stdout or b"",error.stderr or b""
        save(stage/"stdout",stdout);save(stage/"stderr",stderr);save(stage/"terminal.json",terminal)
        results.append(dict(stage=name,terminal=terminal))
        if terminal["returncode"]!=0:
            save(OUT/"report.json",dict(status="FAIL_PARENT6107_FINITE_SOURCE_OR_CONTROL",stages=results))
            raise SystemExit(1)
    after=snapshot();save(OUT/"inputs-after.json",after);assert before==after
    report=dict(status="PASS_PARENT6107_SOURCE_ADAPTATION_AND_ORIGINAL_FINITE_CONTROLS_ONLY",stages=results,
                full_binding_executed=False,native_executed=False,Torch_executed=False,inputs_unchanged=True)
    save(OUT/"report.json",report);print(json.dumps(report,sort_keys=True))
finally:
    os.umask(old_mask)
