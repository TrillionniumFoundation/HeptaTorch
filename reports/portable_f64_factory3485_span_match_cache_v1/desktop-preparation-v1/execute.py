"""Execute only the two finite local Python source/cache checks."""
import argparse,hashlib,json,os,resource,signal,stat,subprocess,sys,time
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and path.resolve(strict=True)==path
    first={k:getattr(a,k)for k in FIELDS}
    with path.open("rb")as f:
        assert {k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==first
        raw=f.read()
        assert {k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==first
    assert {k:getattr(path.lstat(),k)for k in FIELDS}==first and len(raw)==a.st_size
    return raw,dict(**pin(raw),mode=stat.S_IMODE(a.st_mode),physical_identity=first)
def save(path,data):
    raw=data if type(data)is bytes else (json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb")as f:f.write(raw)
    path.chmod(0o644);assert read(path)[0]==raw
def census(root):
    return {p.name:read(p)[1]for p in sorted(root.iterdir())}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--package",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    assert sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
    pkg=a.package;out=a.output
    assert pkg.is_absolute()and pkg.resolve(strict=True)==pkg
    assert out.is_absolute()and out.parent.resolve(strict=True)==out.parent and not out.exists()and not out.is_symlink()
    before=census(pkg);lockraw,_=read(pkg/"inputs.json");lock=json.loads(lockraw)
    assert set(before)==set(lock["files"])|{"inputs.json"}
    for name,row in lock["files"].items():
        assert before[name]["mode"]==0o644 and all(before[name][k]==row[k]for k in ("bytes","sha256"))
    out.mkdir(mode=0o755)
    save(out/"inputs-before.json",before)
    save(out/"executed.py",Path(__file__).resolve().read_bytes())
    save(out/"environment.json",dict(version=sys.version,executable=str(Path(sys.executable).resolve()),
         executable_pin=pin(Path(sys.executable).resolve().read_bytes()),affinity=sorted(os.sched_getaffinity(0))))
    rows=[];overall=0
    for stage,limit in (("source",256*1024*1024),("controls",512*1024*1024)):
        dest=out/stage;dest.mkdir()
        command=[sys.executable,"-I","-S","-B",str(pkg/(stage+".py")),
                 "--expected-inputs-sha256",pin(lockraw)["sha256"],"--output",str(dest/"actual")]
        save(dest/"request.json",dict(argv=command,cwd=str(pkg),timeout_seconds=120,
            address_space_bytes=limit,cpus=1,nice=10,scope="finite local Python source/parser checks only"))
        def limits():
            resource.setrlimit(resource.RLIMIT_AS,(limit,limit));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
            os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.setpriority(os.PRIO_PROCESS,0,max(10,os.getpriority(os.PRIO_PROCESS,0)))
        start=time.monotonic();timed_out=False
        with (dest/"stdout").open("xb")as stdout,(dest/"stderr").open("xb")as stderr:
            process=subprocess.Popen(command,cwd=pkg,stdout=stdout,stderr=stderr,
                                     start_new_session=True,preexec_fn=limits)
            try:code=process.wait(timeout=120)
            except subprocess.TimeoutExpired:
                timed_out=True;os.killpg(process.pid,signal.SIGTERM)
                try:code=process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid,signal.SIGKILL);code=process.wait(timeout=2)
        elapsed=time.monotonic()-start
        for name in ("stdout","stderr"):(dest/name).chmod(0o644)
        row=dict(stage=stage,returncode=code,timed_out=timed_out,elapsed_seconds=elapsed,
                 stdout_eof=True,stderr_eof=True,
                 stdout=read(dest/"stdout")[1],stderr=read(dest/"stderr")[1])
        save(dest/"terminal.json",row);rows.append(row)
        if code or timed_out:overall=1;break
    after=census(pkg);assert before==after
    save(out/"inputs-after.json",after)
    save(out/"terminal.json",dict(returncode=overall,stages=rows,inputs_unchanged=True,
         full_reader_executed=False,HIA_executed=False,native_executed=False,Torch_executed=False,
         new_remote_job_started=False,performance_qualified=False,runtime_qualified=False))
    print(json.dumps(dict(returncode=overall,stages=[{k:r[k]for k in
        ("stage","returncode","elapsed_seconds","timed_out")}for r in rows]),sort_keys=True))
    return overall
if __name__=="__main__":raise SystemExit(main())
