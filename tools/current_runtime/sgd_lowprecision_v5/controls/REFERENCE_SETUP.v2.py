#!/usr/bin/env python3
"""Install only the already-frozen exact resolution into a new isolated path."""
import argparse, base64, csv, hashlib, io, json, os, resource, signal, subprocess, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path

def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--root",type=Path,required=True)
    a=ap.parse_args();r=a.root
    resolution=(r/"RESOLUTION.json").read_bytes()
    assert pin(resolution)["git_blob_sha"]=="35f743472caf68e88ef2c9826f7142ded12af0ea"
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
    begin=time.monotonic();cpu=time.process_time();doc=json.loads(resolution);files=[];source=[]
    for item in doc["install"]:
        d=item["download_info"];url=d["url"];sha=d["archive_info"]["hashes"]["sha256"]
        u=urllib.parse.urlparse(url);name=Path(urllib.parse.unquote(u.path)).name
        assert name.endswith(".whl") and "/"not in name
        p=r/name
        if u.scheme=="file":assert p==Path(urllib.parse.unquote(u.path)) and p.exists()
        else:
            assert u.scheme=="https" and u.hostname=="files.pythonhosted.org"
            if not p.exists():
                with urllib.request.urlopen(url,timeout=20)as response,p.open("xb")as stream:
                    while True:
                        block=response.read(1048576)
                        if not block:break
                        stream.write(block)
                    stream.flush();os.fsync(stream.fileno())
        assert hashlib.file_digest(p.open("rb"),"sha256").hexdigest()==sha
        with zipfile.ZipFile(p)as z:
            seen=set();total=0;members=[]
            for entry in z.infolist():
                assert entry.filename not in seen and not Path(entry.filename).is_absolute() and ".."not in Path(entry.filename).parts
                seen.add(entry.filename)
                with z.open(entry)as member:
                    h=hashlib.sha256();n=0
                    while True:
                        b=member.read(1048576)
                        if not b:break
                        h.update(b);n+=len(b)
                assert n==entry.file_size;total+=n
                members.append(dict(path=entry.filename,bytes=n,sha256=h.hexdigest(),CRC32=entry.CRC,full_EOF=True))
            source.append(dict(name=item["metadata"]["name"],version=item["metadata"]["version"],url=url,bytes=p.stat().st_size,sha256=sha,members=members,decoded_bytes=total))
        files.append(p)
    (r/"WHOLE_WHEEL_MANIFEST.v2.json").write_text(json.dumps(source,sort_keys=True,indent=2)+"\n")
    target=r/"site-v2";assert not target.exists()
    temporary=r/"install-temporary-v2";temporary.mkdir(exist_ok=False)
    environment=dict(os.environ,TMPDIR=str(temporary))
    assert os.statvfs(r).f_bavail*os.statvfs(r).f_frsize>=1610612736
    args=[sys.executable,"-I","-B","-m","pip","install","--no-index","--no-cache-dir","--no-deps","--no-compile","--disable-pip-version-check","--target",str(target),"--report",str(r/"INSTALL_REPORT.v2.json"),*[str(p)for p in files]]
    q=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,timeout=max(1,115-(time.monotonic()-begin)))
    (r/"install-v2.stdout").write_bytes(q.stdout);(r/"install-v2.stderr").write_bytes(q.stderr)
    assert q.returncode==0
    inventory={}
    for p in sorted(target.rglob("*")):
        if p.is_dir():continue
        assert p.is_file() and not p.is_symlink()
        with p.open("rb")as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
        inventory[p.relative_to(target).as_posix()]=dict(bytes=p.stat().st_size,sha256=h)
    checked=0;unhashed=[]
    for record in sorted(target.glob("*.dist-info/RECORD")):
        for path,digest,size in csv.reader(io.StringIO(record.read_text())):
            # pip --target relocates data scripts and manual pages below target.
            relative=Path(path)
            normalized=Path(os.path.normpath(str(target/relative)))
            if not normalized.is_relative_to(target):
                pieces=relative.parts
                if len(pieces)>1 and pieces[0]==".." and pieces[1]in("bin","share"):
                    normalized=target/Path(*pieces[1:])
                else:raise AssertionError("unknown RECORD relocation: "+path)
            key=normalized.relative_to(target).as_posix();assert key in inventory,(path,key)
            row=inventory[key]
            if size:assert row["bytes"]==int(size)
            if digest:
                algorithm,value=digest.split("=",1);assert algorithm=="sha256"
                actual=base64.urlsafe_b64encode(bytes.fromhex(row["sha256"])).decode().rstrip("=")
                assert actual==value;checked+=1
            else:unhashed.append(key)
    for p,item in zip(files,doc["install"]):assert hashlib.file_digest(p.open("rb"),"sha256").hexdigest()==item["download_info"]["archive_info"]["hashes"]["sha256"]
    manifest=(json.dumps(inventory,sort_keys=True,indent=2)+"\n").encode();(r/"INSTALLED_SITE_MANIFEST.v2.json").write_bytes(manifest)
    report=dict(status="PASS_EXACT_WHEEL_AND_FROZEN_NEW_DEPENDENCY_CLOSURE",resolution=pin(resolution),installed_manifest=pin(manifest),files=len(inventory),bytes=sum(v["bytes"]for v in inventory.values()),RECORD_hashes_checked=checked,RECORD_unhashed_full_identity_still_read=unhashed,wheel_count=len(files),install_returncode=q.returncode,install_stdout_EOF=True,install_stderr_EOF=True,install_reaped=True,old_environment_identity_inherited=False,Torch_executed=False,system_dynamic_library_closure_claimed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-begin)
    (r/"SETUP_REPORT.v2.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report),flush=True)

if __name__=="__main__":main()
