import os,sys,json,stat,hashlib,tarfile,io,lzma,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-signbit97-archive-v1");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(root/"controls-input.json").write_bytes(raw)
controls=json.loads(raw);controlroot=root/"controls";controlroot.mkdir()
for name,text in controls.items():
 p=controlroot/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text)
out=(root/"quiet.stdout").open("xb");err=(root/"quiet.stderr").open("xb");os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def inspect(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b)
 t=p.lstat();assert stamp(s)==stamp(t),str(p)
 return dict(bytes=s.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=stamp(s))
report=dict(status="RUNNING",original_cases=97,native_sessions=106,full_pytorch_rewrite_complete=False)
try:
 inventory=root/"selected-roots.json"
 roots=[Path(p)for p in (
  "/home/qian-qi/heptatorch-1b03-signbit97-current2019-run-v1",
  "/home/qian-qi/heptatorch-1b03-signbit97-current2019-run-v2",
  "/home/qian-qi/heptatorch-1b03-signbit97-current2019-run-v3",
  "/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v3",
  "/home/qian-qi/heptatorch-1b03-signbit97-installed-snapshot-v3",
  "/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1/signbit97",
  "/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")]
 def selected(d,p):
  rel=p.relative_to(d).parts
  return not(d.name=="heptatorch-1b03-signbit97-current2019-src-v3"and len(rel)>=2 and rel[:2]==("repository","build"))
 d=roots[2]/"driver-report.json";s=roots[5]/"report.json"
 assert inspect(d)["sha256"]=="a5917a4855b226637abd5c2187c9591eec77c98b0396dd3855a968a3689022cf"
 assert inspect(s)["sha256"]=="ecd78ea2d55a80d1cb7ea9edca5b61b7997f1c5726dc0a4a4a8a48bd81b116da"
 assert json.loads(d.read_bytes())["status"]=="PASS_COMPLETE_ORIGINAL_SIGNBIT97_COMMON2019"
 assert json.loads(s.read_bytes())["status"]=="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN"
 initial=dict(roots=[],excluded_prefixes={"source-v3":"repository/build"},exclusion_reason="The externally reconstructed official installed snapshot is byte-verified by the original gate; its 12567 library bytes are not duplicated in this raw-session/source archive. Snapshot manifests and original full source custody remain retained.")
 for d in roots:
  chosen=[p for p in d.rglob("*")if p.is_file()and selected(d,p)]
  initial["roots"].append(dict(path=str(d),files=len(chosen),bytes=sum(p.stat().st_size for p in chosen),nonordinary=[]))
 dump(inventory,initial)
 assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>8*1024**3
 files=[]
 for prefix,d in [(p.name,p)for p in roots]+[("control-evidence",controlroot)]:
  assert not d.is_symlink()
  for p in sorted(d.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   if d!=controlroot and not selected(d,p):continue
   row=inspect(p);files.append(dict(archive_name=prefix+"/"+p.relative_to(d).as_posix(),path=str(p),**row))
 assert len({r["archive_name"]for r in files})==len(files)
 for original in initial["roots"]:
  rows=[r for r in files if r["path"].startswith(original["path"]+"/")]
  assert len(rows)==original["files"]and sum(r["bytes"]for r in rows)==original["bytes"]and not original["nonordinary"]
 manifest=dict(schema="heptatorch.common2019.signbit97.complete-raw-source-archive.v1",
  source_commit="93e99e567d3a66a279872f6078760a69b90693ed",
  source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
  native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
  roots=[str(p)for p in roots],files=files,total_files=len(files),total_bytes=sum(r["bytes"]for r in files),
  original_cases=97,native_sessions=106,frames=2347,assertions=8843,Owner_snapshots=774,mapping_snapshots=12,
  original_v1_missing_requirement_failure_retained=True,original_v2_obsolete_negative_opcode_failure_retained=True,
  complete_original97_native_and_pure_pass=True,complete_Tensor_and_Saved_role_offset_scan_pass=True,
  original_reference_300_second_budget_unchanged=True,original_eleven_installation_predicates_unchanged=True,
  selected_roots=initial,external_private_reference_files_not_duplicated=True,
  all17482_private_files_and_all12567_installed_snapshot_files_byte_verified_by_original_gate=True,
  full_pytorch_rewrite_complete=False)
 source_prefix=str(roots[3]/"repository")+"/"
 source_files=[r for r in files if r["path"].startswith(source_prefix)]
 assert len(source_files)==504

 dump(root/"manifest.json",manifest);mr=(root/"manifest.json").read_bytes()
 archive=root/"complete.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tar:
  ti=tarfile.TarInfo("manifest.json");ti.size=len(mr);ti.mode=0o400;ti.mtime=0;tar.addfile(ti,io.BytesIO(mr))
  for i,row in enumerate(files):
   p=Path(row["path"]);assert stamp(p.lstat())==row["physical"]
   ti=tarfile.TarInfo(row["archive_name"]);ti.size=row["bytes"];ti.mode=row["mode"];ti.mtime=0
   with p.open("rb")as f:tar.addfile(ti,f)
   assert stamp(p.lstat())==row["physical"]
   if i%500==0:dump(root/"progress.json",dict(stage="archive",completed=i,total=len(files)))
 seen=set();count=0;total=0;lookup={r["archive_name"]:r for r in files}
 with tarfile.open(archive,"r:xz")as tar:
  for m in tar:
   assert m.isfile()and m.name not in seen
   seen.add(m.name);stream=tar.extractfile(m);h=hashlib.sha256();n=0
   if m.name=="manifest.json":
    assert stream.read()==mr;continue
   row=lookup[m.name]
   while b:=stream.read(1<<20):h.update(b);n+=len(b)
   assert n==row["bytes"]==m.size and h.hexdigest()==row["sha256"]and m.mode==row["mode"],m.name
   count+=1;total+=n
 assert seen==set(lookup)|{"manifest.json"}and count==len(files)and total==manifest["total_bytes"]
 for row in files:
  assert inspect(Path(row["path"]))=={k:row[k]for k in("bytes","sha256","mode","physical")},row["path"]
 actual=inspect(archive);parts=[]
 with archive.open("rb")as f:
  while b:=f.read(64*1024*1024):
   p=root/("complete.tar.xz.part-%03d"%len(parts));p.open("xb").write(b)
   assert p.read_bytes()==b;parts.append(dict(path=str(p),bytes=len(b),sha256=sha(b)))
 joined=hashlib.sha256()
 for row in parts:
  with Path(row["path"]).open("rb")as f:
   while b:=f.read(1<<20):joined.update(b)
 assert joined.hexdigest()==actual["sha256"]
 report.update(status="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK",archive=dict(path=str(archive),**actual),
  manifest=dict(path=str(root/"manifest.json"),**inspect(root/"manifest.json")),parts=parts,member_count=len(seen),
  raw_files=count,raw_bytes=total,all_inputs_byte_mode_physical_unchanged=True,
  all_raw_member_bytes_sha256_mode_and_unique_census_rechecked=True,root_inventory=inspect(inventory),
  large_archive_github_publication_complete=False)
except BaseException as ex:
 report.update(status="FAIL",error=str(ex),traceback=traceback.format_exc());raise
finally:dump(root/"report.json",report)
print(json.dumps({k:report[k]for k in("status","member_count","raw_files","raw_bytes")}),flush=True)
