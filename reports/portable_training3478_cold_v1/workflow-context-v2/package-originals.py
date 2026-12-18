#!/usr/bin/env python3
"""Stream complete controller originals and verify every archived byte and type."""
import hashlib,json,lzma,os,stat,tarfile
from pathlib import Path
ROOT=Path("/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2")
OUT=ROOT/"workflow-context-publication-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def digest(path):
 h=hashlib.sha256();n=0
 with path.open("rb")as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return {"bytes":n,"sha256":h.hexdigest()}
def info(path):
 s=path.lstat()
 v={"mode":stat.S_IMODE(s.st_mode),"nlink":s.st_nlink}
 if stat.S_ISLNK(s.st_mode):v.update(type="symlink",target=os.readlink(path))
 elif stat.S_ISDIR(s.st_mode):v.update(type="directory")
 elif stat.S_ISREG(s.st_mode):v.update(type="file",**digest(path))
 else:raise AssertionError("unsupported original type")
 return v
def main():
 OUT.mkdir()
 selected=["workflow-context-fix-v2","derive_workflow_v2.py","workflow_controls_v2.py","derive_workflow_v2_final.py","workflow_controls_v2_final.py","package_workflow_context_originals.py","retire_archived_duplicates.py","owned-duplicate-retirement-before.json","owned-duplicate-retirement.json"]
 population={}
 for name in selected:
  p=ROOT/name;need(p.exists(),"every selected actual original")
  population[name]=info(p)
  if p.is_dir():
   for q in sorted(p.rglob("*")):population[q.relative_to(ROOT).as_posix()]=info(q)
 manifest={"schema":"heptatorch.portable3478.complete-workflow-context-originals.v2","scope":"SOURCE_AND_EXPLICIT_CONTROL_PROCESSES_ONLY","files":population,"entries":len(population),"file_count":sum(v["type"]=="file"for v in population.values()),"bytes":sum(v.get("bytes",0)for v in population.values()),"native_or_numerical_qualification":False}
 mraw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
 (OUT/"complete-manifest.json").write_bytes(mraw)
 archive=OUT/"complete-workflow-context-originals.tar.xz"
 import io
 with lzma.open(archive,"wb",filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":32*(1<<20)}])as stream:
  with tarfile.open(fileobj=stream,mode="w|",format=tarfile.PAX_FORMAT)as t:
   def header(name,record):
    h=tarfile.TarInfo(name);h.mode=record["mode"];h.uid=h.gid=h.mtime=0
    if record["type"]=="directory":h.type=tarfile.DIRTYPE
    elif record["type"]=="symlink":h.type=tarfile.SYMTYPE;h.linkname=record["target"]
    else:h.type=tarfile.REGTYPE;h.size=record["bytes"]
    return h
   h=tarfile.TarInfo("complete-manifest.json");h.size=len(mraw);h.mode=0o644;t.addfile(h,io.BytesIO(mraw))
   for name,row in sorted(population.items()):
    p=ROOT/name;h=header(name,row)
    if row["type"]=="file":
     with p.open("rb")as f:t.addfile(h,f)
    else:t.addfile(h)
 checked=set();total=0
 with lzma.open(archive,"rb")as stream:
  with tarfile.open(fileobj=stream,mode="r|")as t:
   for m in t:
    if m.name=="complete-manifest.json":need(t.extractfile(m).read()==mraw,"whole manifest");continue
    need(m.name in population and m.name not in checked,"whole archive member set")
    row=population[m.name];need(m.mode==row["mode"],"whole original mode");checked.add(m.name)
    if row["type"]=="directory":need(m.isdir(),"original directory")
    elif row["type"]=="symlink":need(m.issym()and m.linkname==row["target"],"original symlink")
    else:
     need(m.isfile()and not m.islnk(),"whole file stored independently")
     h=hashlib.sha256();n=0
     with t.extractfile(m)as f:
      while b:=f.read(1<<20):h.update(b);n+=len(b)
     need(n==row["bytes"]and h.hexdigest()==row["sha256"],"every original byte");total+=n
  need(not any(stream.read()),"full XZ CRC/EOF and TAR tail")
 need(checked==set(population),"bidirectional complete archive population")
 for name,row in population.items():need(info(ROOT/name)==row,"every actual original unchanged")
 report={"status":"PASS_COMPLETE_WORKFLOW_CONTEXT_ORIGINALS_SOURCE_ONLY","archive":digest(archive),"manifest":digest(OUT/"complete-manifest.json"),"entries":len(population),"files":manifest["file_count"],"original_bytes":total,"all_original_types_modes_bytes_unchanged":True,"full_XZ_CRC_EOF":True,"cold_or_numerical_qualification":False}
 (OUT/"readback.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
