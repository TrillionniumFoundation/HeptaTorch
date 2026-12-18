"""Preserve all source-only generated resource bridge originals and failures."""
from pathlib import Path
import gzip,hashlib,json,os,shutil,stat,zipfile
ROOT=Path("/dev/shm/heptatorch-materializer-resource-bridge-c10d-v2")
FAILED=Path("/dev/shm/heptatorch-materializer-resource-bridge-c10d-v1")
OUT=Path("/dev/shm/heptatorch-materializer-resource-publication-c10d-v1")
PREFIX="reports/f64_factory3485_original35_materializer_v1/resource-bridge-v1"
PKG="tools/current_runtime/f64_factory3485_original35_materializer_v1"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("resource bridge preservation: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"all output bytes")
def raw(p):
 s=p.lstat()
 if stat.S_ISDIR(s.st_mode):return b""
 if stat.S_ISLNK(s.st_mode):
  need(p==ROOT/"generated-join-process-v1/proof/physical-refusals/symlink.py","only the declared negative-control symlink")
  return os.fsencode(os.readlink(p))
 need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"single original regular file")
 return p.read_bytes()
def snap(p):
 a=p.lstat();b=raw(p);z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in FIELDS),"one whole stable original")
 kind="directory" if stat.S_ISDIR(a.st_mode) else "symlink-negative-control" if stat.S_ISLNK(a.st_mode) else "regular"
 return dict(path=str(p),kind=kind,**pin(b),mode=stat.S_IMODE(a.st_mode),unix_mode=a.st_mode,
  physical={k:getattr(a,k) for k in FIELDS})
def file_rows():
 rows=[]
 for label,root in (("main-v2",ROOT),("failed-setup-v1",FAILED)):
  need(root.is_dir(),"complete existing attempt root")
  for path in [root,*sorted(root.rglob("*"))]:
   row=snap(path);relative=path.relative_to(root).as_posix()
   name=label+("" if relative=="." else "/"+relative)
   if row["kind"]=="directory":name+="/"
   row.update(archive_name=name);rows.append(row)
 need(len({r["archive_name"] for r in rows})==len(rows),"unique complete member names")
 return rows
def add(z,name,b,mode):
 info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=mode<<16
 if name.endswith("/"):info.external_attr|=0x10
 info.compress_type=zipfile.ZIP_DEFLATED
 z.writestr(info,b,compresslevel=6)
def main():
 need(not OUT.exists(),"new immutable preservation root")
 OUT.mkdir()
 # Keep the exact executed producer among the preserved inputs.
 dest=ROOT/"pack_complete.py";need(not dest.exists(),"new preserved producer")
 shutil.copy2(Path(__file__),dest)
 rows=file_rows()
 terminal=json.loads((ROOT/"generated-join-process-v1/terminal.json").read_bytes())
 summary=json.loads((ROOT/"generated-join-process-v1/proof/summary.json").read_bytes())
 need(terminal["returncode"]==0 and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0
  and terminal["stdout"]["eof"] and terminal["stderr"]["eof"],"actual complete source process terminal")
 need(summary["exact_generated_resource_entry_executed"] and summary["input_paths"]==149
  and summary["rejected_controls"]==32 and not summary["actual_cold_profile_supplied"],"actual generated source-only join")
 report=ROOT/"generated-join-process-v1/proof/report.json.gz"
 need(pin(report.read_bytes())["sha256"]==summary["report"]["compressed"]["sha256"],"whole original gzip")
 digest=hashlib.sha256();size=0
 with gzip.open(report,"rb") as f:
  while block:=f.read(1<<20):digest.update(block);size+=len(block)
 need(dict(bytes=size,sha256=digest.hexdigest())==summary["report"]["complete_json"],
  "all original JSON bytes plus gzip CRC and EOF")
 manifest=dict(schema="heptatorch.final3485.generated-resource-complete-originals.v1",
  original_roots=[str(ROOT),str(FAILED)],files=rows,
  regular_files=sum(r["kind"]=="regular" for r in rows),
  preserved_negative_symlinks=sum(r["kind"]=="symlink-negative-control" for r in rows),
  directories=sum(r["kind"]=="directory" for r in rows),
  original_payload_bytes=sum(r["bytes"] for r in rows),
  negative_symlink_payload_is_the_exact_link_target_and_never_followed=True,
  expanded_complete_report=summary["report"]["complete_json"],
  actual_native_or_Torch_execution=False,actual_cold_admission=False)
 manifest_raw=enc(manifest);write(OUT/"complete-file-manifest.json",manifest_raw)
 archive=OUT/"CompleteOriginal35GeneratedResource37SourcesAndControls_v1.zip"
 with zipfile.ZipFile(archive,"x",allowZip64=True) as z:
  for row in rows:
   p=Path(row["path"]);need(snap(p)=={k:v for k,v in row.items() if k!="archive_name"},"whole original before ZIP write")
   add(z,row["archive_name"],raw(p),row["unix_mode"])
  add(z,"preservation/complete-file-manifest.json",manifest_raw,stat.S_IFREG|0o644)
 archive_raw=archive.read_bytes();archive_pin=pin(archive_raw)
 with zipfile.ZipFile(archive) as z:
  need(len(z.infolist())==len(rows)+1 and len(set(z.namelist()))==len(rows)+1,"all ZIP members exactly")
  need(z.testzip() is None,"every member CRC")
  for row in rows:
   info=z.getinfo(row["archive_name"]);data=z.read(info)
   need(len(data)==row["bytes"] and sha(data)==row["sha256"]
    and info.external_attr>>16==row["unix_mode"],"entire original member bytes/type/mode/CRC/EOF")
  need(z.read("preservation/complete-file-manifest.json")==manifest_raw,"entire original manifest")
 need(file_rows()==rows,"all original files/types/modes/physical identities unchanged after archive")
 repo=OUT/"repository"
 # New production code: current generator remains in place; only this task's files change.
 live=[PKG+"/"+name for name in ("resource_bridge.py","resource-inputs.json","derive.py","prepare_execution.py","README.md")]
 live+=["tests/f64_factory3485_original35_materializer_v1/controls.py"]
 lock=json.loads((ROOT/"repository"/PKG/"resource-inputs.json").read_bytes())
 live += [r["path"] for r in lock["files"]]
 need(len(live)==len(set(live))==145,"six live files plus all139 fixed proof inputs")
 for relative in live:write(repo/relative,(ROOT/"repository"/relative).read_bytes())
 # Complete source/process evidence. Larger full proofs remain in the lossless complete archive.
 selected={
  "qualification.json":ROOT/"qualification.json",
  "tool-observations.json":ROOT/"tool-observations-final-v1.json",
  "source/setup.py":ROOT/"setup.py","source/setup.json":ROOT/"setup.json",
  "source/integrate.py":ROOT/"integrate.py","source/make_full_replay.py":ROOT/"make_full_replay.py",
  "source/full_generated_join.py":ROOT/"full_generated_join.py",
  "source/run_generated_join.py":ROOT/"run_generated_join.py",
  "source/stage_controls.py":ROOT/"stage_controls.py",
  "source/run_original_controls.py":ROOT/"run_original_controls.py",
  "source/pack_complete.py":ROOT/"pack_complete.py",
  "source/actual-generated-command_routes.py":ROOT/"repository/tools/current_runtime/successor_admission/command_routes.py",
  "source/parent-generated-command_routes.py":ROOT/"basis/parent-generated-command-routes.py",
  "source/original-controls.py":ROOT/"basis/parent-materializer-controls.py",
  "stage-controls/report.json":ROOT/"stage-controls-actual-v1/report.json",
  "stage-controls/whole-stage-inverse.json":ROOT/"stage-controls-actual-v1/whole-stage-inverse.json",
  "original-materializer/report.json":ROOT/"original-controls-actual-v1/report.json",
  "original-materializer/prepare-whole-inverse.json":ROOT/"original-controls-actual-v1/prepare-whole-inverse.json",
  "original-materializer/command-whole-inverse.json":ROOT/"original-controls-actual-v1/command-whole-inverse.json",
 }
 for p in sorted((ROOT/"source-check-v1").iterdir()):selected["source-check-v1/"+p.name]=p
 for label,folder in (("generated-entry-process","generated-join-process-v1"),("original-materializer-process","original-control-process-v1")):
  for name in ("request.json","terminal.json","stdout","stderr"):selected[label+"/"+name]=ROOT/folder/name
 for name in ("summary.json","source-declaration.json","source-transition.json","source-inverse.json"):
  selected["generated-entry/"+name]=ROOT/"generated-join-process-v1/proof"/name
 for relative,path in selected.items():write(repo/PREFIX/relative,path.read_bytes())
 part_rows=[];joined=hashlib.sha256();total=0
 for i,start in enumerate(range(0,len(archive_raw),196608)):
  b=archive_raw[start:start+196608];rel=PREFIX+"/archive/part-"+str(i).zfill(4)+".bin"
  write(repo/rel,b);part_rows.append(dict(path=rel,offset=start,**pin(b)));joined.update(b);total+=len(b)
 need(total==len(archive_raw) and joined.hexdigest()==archive_pin["sha256"],"all ordered parts reconstruct every original ZIP byte")
 join=dict(schema="heptatorch.complete-source-archive-parts.v1",archive=dict(filename=archive.name,**archive_pin),
  parts=part_rows,part_max_bytes=196608,complete_readback=True,
  regular_files=manifest["regular_files"],negative_symlinks=manifest["preserved_negative_symlinks"],
  directories=manifest["directories"],whole_original_payload_bytes=manifest["original_payload_bytes"],
  no_symlink_is_extracted_or_followed=True,all_originals_and_failed_setup_preserved=True)
 write(repo/PREFIX/"archive/join.json",enc(join))
 write(repo/PREFIX/"archive/complete-file-manifest.json",manifest_raw)
 verification=dict(status="PASS_COMPLETE_GENERATED_RESOURCE_SOURCE_ARCHIVE_READBACK_ONLY",
  archive=archive_pin,all_original_files_before_after_unchanged=True,all_members_SHA_mode_CRC_EOF=True,
  full_expanded_report=summary["report"]["complete_json"],full_gzip_CRC_EOF=True,
  members=len(rows)+1,original_regular_files=manifest["regular_files"],
  original_negative_symlinks=manifest["preserved_negative_symlinks"],original_directories=manifest["directories"],
  source_only=True,native_executed=False,Torch_executed=False,actual_cold_profile_admitted=False)
 write(repo/PREFIX/"archive/readback.json",enc(verification))
 publish=[]
 for p in sorted(repo.rglob("*")):
  if not p.is_file():continue
  b=p.read_bytes();publish.append(dict(path=p.relative_to(repo).as_posix(),mode="100644",type="blob",**pin(b)))
 record=dict(repository=str(repo),files=publish,total_bytes=sum(r["bytes"] for r in publish),
  count=len(publish),existing_modified_paths=[PKG+"/derive.py",PKG+"/prepare_execution.py",
   PKG+"/README.md","tests/f64_factory3485_original35_materializer_v1/controls.py"],
  all_other_paths_new=True,qualification_scope="SOURCE_ONLY")
 write(OUT/"publish-manifest.json",enc(record))
 print(json.dumps(dict(status=verification["status"],archive=archive_pin,regular_files=manifest["regular_files"],
  directories=manifest["directories"],negative_symlinks=manifest["preserved_negative_symlinks"],
  original_bytes=manifest["original_payload_bytes"],parts=len(part_rows),
  publish_count=len(publish),publish_bytes=record["total_bytes"],root=str(OUT)),sort_keys=True))
if __name__=="__main__":main()
