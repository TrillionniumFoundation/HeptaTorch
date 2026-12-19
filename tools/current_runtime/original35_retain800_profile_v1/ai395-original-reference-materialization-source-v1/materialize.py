"""Prepare independent complete source trees and exact original wheel/pip inputs."""
import hashlib,json,os,shutil,stat,sys
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v1")
SOURCE=Path("/tmp/HeptaTorch-original35-retain800-ai395-original-inputs-v2/actual-v1/materials/repository")
CANDIDATE=Path("/tmp/HeptaTorch-original35-retain800-ai395-command-integration-v1/actual-v1/integrated/candidate")
WHEEL=Path("/tmp/HeptaTorch-original35-ai395-official-wheel-recovery-v1/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
PIP=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/HeptaTorch/build")
PINS={"pytorch-install.json":(158235,"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c"),"pytorch-reference-support-install.json":(56696,"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948")}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fact(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"complete regular source")
    h=hashlib.sha256();size=0
    with p.open("rb")as f:
        while b:=f.read(1<<20):h.update(b);size+=len(b)
    t=p.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(all(getattr(s,k)==getattr(t,k)for k in fields)and size==s.st_size,"stable whole physical file")
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical={k:getattr(s,k)for k in fields})
def catalog(root):
    paths=sorted(root.rglob("*"));need(not any(p.is_symlink()for p in paths),"no symlinks in source")
    return {p.relative_to(root).as_posix():fact(p)for p in paths if p.is_file()}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),"original exact CPython3.12.16 isolated interpreter")
    need(not ROOT.exists(),"new physical materialization namespace");ROOT.mkdir()
    original={};copied={}
    for name,basis,count in (("source",SOURCE,3310),("candidate",CANDIDATE,6145)):
        rows=catalog(basis);need(len(rows)==count,"complete original source denominator "+name);original[name]=rows
        dest=ROOT/name;shutil.copytree(basis,dest,copy_function=shutil.copy2);actual=catalog(dest)
        need(set(actual)==set(rows),"whole source tree copy")
        for rel,row in rows.items():
            got=actual[rel];need(all(got[k]==row[k]for k in("bytes","sha256","mode"))and got["physical"]["st_nlink"]==1,"all independent whole copied file bytes")
            need((got["physical"]["st_dev"],got["physical"]["st_ino"])!=(row["physical"]["st_dev"],row["physical"]["st_ino"]),"no original source inode aliases")
        copied[name]=actual
    wheel=fact(WHEEL);need((wheel["bytes"],wheel["sha256"])==(209530490,"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"),"whole unchanged official wheel")
    extras={}
    for name in("source","candidate"):
        root=ROOT/name;build=root/"build";build.mkdir(exist_ok=True)
        dst=build/"pytorch-reference-wheel.whl";need(not dst.exists(),"new independent wheel destination")
        shutil.copyfile(WHEEL,dst);dst.chmod(0o644);row=fact(dst);need((row["bytes"],row["sha256"])==(wheel["bytes"],wheel["sha256"])and row["physical"]["st_nlink"]==1,"complete independent original wheel")
        extras[str(dst)]=row;need(not(root/"build/pytorch-reference-installed").exists(),"new original installed pool required")
        for filename,(size,digest)in PINS.items():
            src=PIP/filename;b=src.read_bytes();need(len(b)==size and sha(b)==digest,"whole fixed original pip report")
            dest=build/filename
            if dest.exists():need(dest.read_bytes()==b,"existing pip report must remain exact")
            else:
                with dest.open("xb")as f:f.write(b)
                dest.chmod(0o644)
            extras[str(dest)]=fact(dest)
    x=extras[str(ROOT/"source/build/pytorch-reference-wheel.whl")]["physical"];y=extras[str(ROOT/"candidate/build/pytorch-reference-wheel.whl")]["physical"]
    need((x["st_dev"],x["st_ino"])!=(y["st_dev"],y["st_ino"]),"both original wheel copies independent")
    for name,basis in(("source",SOURCE),("candidate",CANDIDATE)):
        need(catalog(basis)==original[name],"every prior source identity survives entire copy")
    need(fact(WHEEL)==wheel,"original complete wheel unchanged")
    report=dict(schema="heptatorch.original35.complete-original-reference-physical-materialization.v1",status="PASS_BOTH_COMPLETE_TREES_AND_INDEPENDENT_ORIGINAL_WHEELS",original=original,copied=copied,materialized=extras,original_source_count=3310,prior_candidate_count=6145,source=str(ROOT/"source"),candidate=str(ROOT/"candidate"),Torch_executed=False,native_executed=False,numerical_qualification=False,source_gates_not_yet_fixed=True)
    b=enc(report);(ROOT/"materialization-report.json").write_bytes(b)
    print(json.dumps(dict(status=report["status"],report=dict(bytes=len(b),sha256=sha(b)),source=report["source"],candidate=report["candidate"])),flush=True)
if __name__=="__main__":main()

