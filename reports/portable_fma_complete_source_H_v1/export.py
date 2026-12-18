import gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary whole source report")
 raw=path.read_bytes();after=path.lstat()
 need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source report")
 return raw
os.umask(0o022)
root=Path("/tmp/HeptaTorch-portable-f32-tanh-vjp-H-v1")
out=Path("/tmp/HeptaTorch-portable-fma-source-export-H-v1");out.mkdir(exist_ok=False)
top_raw=read(root/"source/source-admission.json")
need(pin(top_raw)==dict(bytes=20326,sha256="820442f9bd678e3d119b883d2f95038d9ffef5d1285740b538aa6c4c2415acfd"),"actual complete source top")
top=json.loads(top_raw);need(top["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and top["source_inputs"]==841,"whole source admission")
need(pin(read(root/"source/source/source-admission.json"))==top["actual_fma_source_admission"],"actual full inner source proof")
terminal_raw=read(root/"source-terminal.json");terminal=json.loads(terminal_raw)
need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0,"actual source terminal")
for channel in ("stdout","stderr"):need(pin(read(root/"process"/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"whole producer stream")
included={};omitted={};bodies={}
for path in sorted(root.rglob("*")):
 row=path.lstat();need(not path.is_symlink(),"no source evidence symlink")
 if stat.S_ISDIR(row.st_mode):continue
 raw=read(path);name=path.relative_to(root).as_posix();entry=dict(mode=stat.S_IMODE(row.st_mode),**pin(raw))
 if path.suffix==".hepta":omitted[name]=entry
 else:included[name]=entry;bodies[name]=raw
manifest=dict(schema="heptatorch.portable-fma.complete-source-archive.v1",status="COMPLETE_ACTUAL_SOURCE_EVIDENCE",source_root=str(root),source=top["source"],complete_source_top=pin(top_raw),complete_inner_proof=top["actual_fma_source_admission"],actual_source_terminal=pin(terminal_raw),included_files=included,omitted_regenerable_HIA_sources=omitted,omission_rule="Only .hepta generated source outputs omitted; every such entire file byte count, SHA256 and mode retained.",complete_report_file_count=len(included),complete_report_bytes=sum(x["bytes"] for x in included.values()),numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
bodies["complete-archive-manifest.json"]=manifest_raw
archive=out/"complete-source-evidence.tar.gz"
with archive.open("xb") as target:
 with gzip.GzipFile(fileobj=target,mode="wb",filename="",mtime=0,compresslevel=9) as compressed:
  with tarfile.open(fileobj=compressed,mode="w") as tar:
   for name,raw in sorted(bodies.items()):
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=included[name]["mode"] if name in included else 0o644;info.uid=info.gid=0;info.mtime=0
    tar.addfile(info,io.BytesIO(raw))
with tarfile.open(archive,"r:gz") as tar:
 members=tar.getmembers();need(len(members)==len(bodies) and len({m.name for m in members})==len(bodies),"exact complete archive member population")
 for m in members:
  need(m.isfile() and m.name in bodies and tar.extractfile(m).read()==bodies[m.name],"every whole archive member")
for name,wanted in {**included,**omitted}.items():
 path=root/name;need(pin(read(path))=={k:wanted[k] for k in ("bytes","sha256")} and stat.S_IMODE(path.lstat().st_mode)==wanted["mode"],"every actual source file unchanged after archive")
with (out/"complete-archive-manifest.json").open("xb") as f:f.write(manifest_raw)
report=dict(status="PASS_COMPLETE_SOURCE_ARCHIVE_VERIFIED",archive=pin(read(archive)),manifest=pin(manifest_raw),archive_members=len(bodies),included_source_files=len(included),included_source_bytes=manifest["complete_report_bytes"],omitted_regenerable_HIA_files=len(omitted),all_original_files_reread=True,all_archive_members_compared_whole=True,actual_producer_exit_code=terminal["exit_code"],numerical_qualification_transferred=False)
with (out/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
