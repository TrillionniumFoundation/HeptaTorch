#!/usr/bin/env python3
import argparse,base64,hashlib,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
def identity(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary physical file")
    raw=path.read_bytes();b=path.lstat()
    fields=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns]
    need(fields(a)==fields(b) and len(raw)==b.st_size,"complete stable original")
    return dict(**pin(raw),mode=stat.S_IMODE(b.st_mode),identity=fields(b),nlink=b.st_nlink)
p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--selection",type=Path);a=p.parse_args()
root=a.root.resolve(strict=True);out=a.output.absolute();need(a.selection is not None or not out.is_relative_to(root),"capture outside originals or explicit complete selected physical files");out.mkdir(parents=True,exist_ok=False)
if a.selection:
    names=json.loads(a.selection.read_bytes())["files"];scope="explicit complete selected physical original files"
else:
    all_paths=sorted(root.rglob("*"));need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in all_paths),"all ordinary actual evidence paths")
    names=[p.relative_to(root).as_posix() for p in all_paths if p.is_file()];scope="all physical original files under the explicit completed evidence root"
need(len(set(names))==len(names),"unique original names")
need(all(not (root/name).is_relative_to(out) for name in names),"no selected input inside capture output")
rows=[]
for name in sorted(names):
    rel=PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts and str(rel)==name,"contained canonical name")
    rows.append(dict(path=name,original_path=str(root/name),**identity(root/name)))
manifest=dict(schema="heptatorch.complete-local-evidence-physical-files.v1",original_root=str(root),scope=scope,files=rows,file_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows))
raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(out/"files.json").write_bytes(raw)
with tarfile.open(out/"complete.tar.xz","w:xz",format=tarfile.GNU_FORMAT,preset=3) as tar:
    for row in rows:
        path=root/row["path"];need(identity(path)=={k:row[k] for k in ("bytes","sha256","blob","mode","identity","nlink")},"original unchanged before full archive")
        info=tarfile.TarInfo(row["path"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
        with path.open("rb") as f:tar.addfile(info,f)
        need(identity(path)=={k:row[k] for k in ("bytes","sha256","blob","mode","identity","nlink")},"original unchanged after complete EOF")
archive=(out/"complete.tar.xz").read_bytes();parts=[]
for i,start in enumerate(range(0,len(archive),393216)):
    block=archive[start:start+393216];name="parts/part-%04d.b64"%i;path=out/name;path.parent.mkdir(exist_ok=True);encoded=base64.b64encode(block)+b"\n";path.write_bytes(encoded);parts.append(dict(path=name,**pin(encoded),raw=pin(block)))
packet=dict(schema="heptatorch.complete-local-evidence-packet.v1",files=pin(raw),archive=pin(archive),parts=parts,file_count=len(rows),logical_bytes=manifest["logical_bytes"],all_selected_original_bytes_and_modes_preserved=True,new_numerical_execution=False)
(out/"packet.json").write_text(json.dumps(packet,sort_keys=True,indent=2)+"\n")
print(json.dumps(packet,sort_keys=True))
