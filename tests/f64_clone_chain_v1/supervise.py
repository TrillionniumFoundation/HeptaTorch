#!/usr/bin/env python3
"""Capture one explicitly bounded reference, native or replay stage."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import time


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary complete supervisor input")
    raw = path.read_bytes()
    b = path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),
         "stable complete supervisor input")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def snapshot(roots):
    allocated=logical=files=0
    for root in roots:
        if root.exists():
            for p in root.rglob("*"):
                s=p.lstat()
                need(not stat.S_ISLNK(s.st_mode), "ordinary actual output tree")
                if stat.S_ISREG(s.st_mode):
                    allocated+=s.st_blocks*512;logical+=s.st_size;files+=1
    mem=int(next(row.split()[1] for row in Path("/proc/meminfo").read_text().splitlines()
                 if row.startswith("MemAvailable:")))*1024
    return dict(free=min(shutil.disk_usage(root.parent).free for root in roots),
                memory_available=mem,allocated=allocated,logical=logical,files=files)


def tree_RSS(pid):
    rows={}
    for p in Path("/proc").glob("[0-9]*/stat"):
        try:
            row=p.read_text().rsplit(")",1)[1].split()
            rows[int(p.parent.name)]=(int(row[1]),int(row[21])*os.sysconf("SC_PAGE_SIZE"))
        except (OSError,ValueError,IndexError):
            pass
    owned={pid}
    while True:
        nxt=owned|{child for child,(parent,_) in rows.items() if parent in owned}
        if nxt==owned:break
        owned=nxt
    return sum(rows.get(child,(0,0))[1] for child in owned)


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--config",type=Path,required=True)
    a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"Python -I -S -B")
    config=json.loads(a.config.read_bytes())
    need(set(config)=={"argv","output","control","inputs","timeout","allocated_cap","oracle_lock"},
         "entire explicit stage configuration")
    output,control=Path(config["output"]).absolute(),Path(config["control"]).absolute()
    need(output!=control and not output.exists() and not control.exists(),"two distinct fresh stage outputs")
    control.mkdir(parents=True,exist_ok=False)
    roots=[output,control]
    before={path:identity(path) for path in [str(a.config.absolute()),str(Path(__file__).resolve()),*config["inputs"]]}
    initial=snapshot(roots)
    request=dict(config=config,inputs=before,initial=initial,startup_disk=900000000,startup_memory=2*1024**3,
                 running_disk=512*1024**2,running_memory=2*1024**3,sampling_seconds=0.1)
    (control/"request.json").write_text(json.dumps(request,sort_keys=True,indent=2)+"\n")
    need(initial["free"]>=900000000 and initial["memory_available"]>=2*1024**3,
         "unchanged 900000000 B disk / 2 GiB memory startup profile")
    lock=None;lock_record=None
    if config["oracle_lock"] is not None:
        lock=Path(config["oracle_lock"]).open("a+b")
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        st=os.fstat(lock.fileno())
        lock_record=dict(path=str(Path(config["oracle_lock"]).absolute()),device=st.st_dev,inode=st.st_ino,
                         mode="LOCK_EX|LOCK_NB",held_until_child_exit=True)
    start=time.monotonic();samples=[];violations=[];peak=0
    try:
        with (control/"stdout").open("wb") as out,(control/"stderr").open("wb") as err:
            child=subprocess.Popen(config["argv"],stdout=out,stderr=err,start_new_session=True,
                env={"PATH":"/usr/local/bin:/usr/bin:/bin","LANG":"C","LC_ALL":"C","TMPDIR":"/tmp"})
            while True:
                sample=snapshot(roots);sample.update(elapsed=time.monotonic()-start,owned_RSS=tree_RSS(child.pid))
                samples.append(sample);peak=max(peak,sample["owned_RSS"])
                if sample["free"]<512*1024**2:violations.append("disk reserve")
                if sample["memory_available"]<2*1024**3:violations.append("memory reserve")
                if sample["allocated"]>config["allocated_cap"]:violations.append("complete actual output cap")
                if sample["elapsed"]>config["timeout"]:violations.append("timeout")
                if violations:
                    try:os.killpg(child.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid,signal.SIGKILL);child.wait()
                    break
                if child.poll() is not None:break
                time.sleep(0.1)
    finally:
        if lock is not None:lock.close()
    after={path:identity(path) for path in before}
    report=dict(schema="heptatorch.f64-clone-chain.stage.v1",argv=config["argv"],exit_code=child.returncode,
        stdout_EOF=True,stderr_EOF=True,stdout=identity(control/"stdout"),stderr=identity(control/"stderr"),
        elapsed=time.monotonic()-start,violations=violations,samples=samples,peak_owned_RSS=peak,
        shared_oracle_lock=lock_record,before=before,after=after,all_inputs_unchanged=before==after,final=snapshot(roots))
    (control/"process.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("exit_code","elapsed","violations","peak_owned_RSS","all_inputs_unchanged","final")}),flush=True)
    need(child.returncode==0 and not violations and before==after and not (control/"stderr").stat().st_size,
         "complete successful bounded stage, streams and immutable producers")


if __name__=="__main__":
    main()
