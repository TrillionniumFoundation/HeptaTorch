#!/usr/bin/env python3
"""Capture all historical SGD32 physical records, the three HIA versions and sources."""
import argparse,hashlib,io,json,os,stat,tarfile
from pathlib import Path
def need(c,m):
    if not c:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular original")
    b=p.read_bytes();need(ident(p.lstat())==ident(a),"stable original bytes");return b,a
def dump(p,o):
    with p.open("x") as f:json.dump(o,f,sort_keys=True,indent=2);f.write("\n")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    R=a.root.resolve();W=R/"f64_sgd_work";repo=R/"HeptaTorch";O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
    files={};dirs={};trees=[]
    def addfile(tag,p):
        need(tag not in files,"unique member");need(p.is_file() and not p.is_symlink(),"original file");files[tag]=p
    def tree(tag,p):
        need(p.is_dir() and not p.is_symlink(),"original directory");trees.append((tag,p))
        for x in [p,*sorted(p.rglob("*"))]:
            need(not x.is_symlink(),"no symbolic member")
            n=tag if x==p else tag+"/"+x.relative_to(p).as_posix()
            if x.is_dir():dirs[n]={"path":str(x),"mode":stat.S_IMODE(x.stat().st_mode)}
            else:addfile(n,x)
    for n in ("source2975-v1","source2976-v2","source2977-v3","native2975-application32-v1","reference32-v1"):
        tree("original-work/"+n,W/n)
    for n in ("compose2975-v1.py","clone-layout-reference-probe.json"):
        addfile("original-work/"+n,W/n)
    for p in sorted(W.glob("build297*-phase*.*")):
        if p.suffix in (".stdout",".stderr"):addfile("original-work/"+p.name,p)
    for d in ("native2975-image16-v1","native2977-v3"):
        for n in ("build.json","runtime.hepta","heptatorch"):addfile("original-work/"+d+"/"+n,W/d/n)
    tree("original-repository/tests/typed_training_optimizer_application_v1",repo/"tests/typed_training_optimizer_application_v1")
    tree("original-repository/tests/f64_clone_input_matmul54_native_v1",repo/"tests/f64_clone_input_matmul54_native_v1")
    addfile("original-repository/tools/current_runtime/f64_sgd_lowrank_v1/compose.py",repo/"tools/current_runtime/f64_sgd_lowrank_v1/compose.py")
    addfile("original-repository/tools/current_runtime/f64_unary_input_matmul_ad_v1/basis-hia-dsl.py",repo/"tools/current_runtime/f64_unary_input_matmul_ad_v1/basis-hia-dsl.py")
    for n in ("tests/pytorch_oracle.py","compatibility/pytorch-oracle-lock.json"):
        addfile("original-oracle/"+n,R/"reference-fixed215-v2/source"/n)
    for n in ("v1","v2","v3"):tree("source-audit-"+n,Path("/tmp/heptatorch-f64sgd-r58-originals-"+n))
    addfile("capture-source/capture.py",Path(__file__).resolve())
    addfile("capture-source/restore.py",Path(__file__).with_name("restore.py"))
    rows=[];unique={};archive=O/"payload.tar.xz"
    with tarfile.open(archive,"x:xz",format=tarfile.PAX_FORMAT,preset=6) as tf:
        for member,p in sorted(files.items()):
            b,s=read(p);q=pin(b);sha=q["sha256"];row={"member":member,"path":str(p),"mode":stat.S_IMODE(s.st_mode),"identity":ident(s),**q};rows.append(row)
            if sha not in unique:
                info=tarfile.TarInfo("blobs/"+sha+".bin");info.size=len(b);info.mode=0o644;info.uid=0;info.gid=0;info.mtime=0
                tf.addfile(info,io.BytesIO(b));unique[sha]=q["bytes"]
        # Every source is read a second time in full, including the large original reports.
        for row in rows:
            b,s=read(Path(row["path"]));need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and ident(s)==row["identity"],"complete source after capture")
    for tag,p in trees:
        want={n for n in files if n.startswith(tag+"/")}
        actual={tag+"/"+x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file()}
        need(want==actual,"complete all-and-only original tree")
    n=json.loads((W/"native2975-application32-v1/report.json").read_text())
    rb=(W/"reference32-v1/report.json").read_bytes()
    need(n["status"]=="FAIL" and n["cases"]==32 and len(n["failed"])==26,"original FAIL retained")
    need(pin((W/"native2975-image16-v1/heptatorch").read_bytes())==n["native"],"actual original ELF retained")
    need(pin((W/"native2975-image16-v1/build.json").read_bytes())==n["build"],"actual original build retained")
    need(pin(rb)==n["fixed_reference"],"actual original reference retained")
    manifest={"schema":"heptatorch.f64-sgd2975-2977-originals-cas.v1","files":rows,"directories":dirs,
       "archive":pin(archive.read_bytes()),"unique_blobs":len(unique),"original_files":len(rows),"original_bytes":sum(x["bytes"] for x in rows),
       "scope":"Complete original native2975 application32 tree, reference32 tree, all three source-version trees; exact listed original producer/support/oracle/build image records and all three current source-audit attempts. The other historical cold-build products are not in this packet.",
       "original_native_status":"FAIL26_PASS6","historical_reference_worker_custody_claimed":False,
       "native_executed":False,"Torch_executed":False,"full_pytorch_rewrite_complete":False}
    dump(O/"manifest.json",manifest)
    summary={k:manifest[k] for k in ("schema","archive","unique_blobs","original_files","original_bytes","original_native_status")}
    summary.update(status="PASS_COMPLETE_ORIGINAL_CAPTURE",manifest=pin((O/"manifest.json").read_bytes()))
    dump(O/"capture-report.json",summary);print(json.dumps(summary),flush=True)
if __name__=="__main__":main()
