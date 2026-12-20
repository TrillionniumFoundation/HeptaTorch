"""Seal every original and complete source input without moving its physical identity."""
import base64,gzip,hashlib,json,os,shutil,stat,tarfile
from pathlib import Path
Q=Path("/tmp/HeptaTorch-current-predicate-select-gap-v1")
I=Path("/tmp/HeptaTorch-current-lookup-component-v1/inputs")
P=Path("/tmp/HeptaTorch-predicate-prefix-publication-v1")
NS="tools/current_runtime/successor_admission/current_predicate_prefix_f65_v1"
N=P/"repository"/NS
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
def physical(path):
 s=path.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def pin(path):
 b=path.read_bytes();return dict(bytes=len(b),sha256=sha(b))
P.mkdir(exist_ok=False);N.mkdir(parents=True)
items=[("work/"+p.relative_to(Q).as_posix(),p) for p in sorted(Q.rglob("*")) if p.is_file()]
items += [("inputs/basis/"+p.relative_to(I/"basis").as_posix(),p) for p in sorted((I/"basis").rglob("*")) if p.is_file()]
items += [("inputs/"+name,I/name) for name in ("source-current.hepta","source-canonical.hepta")]
assert len({name for name,p in items})==len(items)
rows=[]
for name,path in sorted(items):
 before=physical(path);raw=path.read_bytes();assert physical(path)==before
 rows.append(dict(path=name,source=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before["mode"]),
                  original_physical=before))
manifest=dict(schema="heptatorch.current-predicate-prefix.complete-originals.v1",
 files=rows,member_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),
 source_origin=dict(namespace="tools/current_runtime/successor_admission/current_lookup_f65_v1",
                    commit="4358eb57964c29df4cafe28f2d2c8b8971f3ecad",qualification_transfer=False))
archive=P/"originals.tar.gz"
with archive.open("xb") as target:
 with gzip.GzipFile(fileobj=target,mode="wb",mtime=0,filename="",compresslevel=6) as zipped:
  with tarfile.open(fileobj=zipped,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for row in rows:
    path=Path(row["source"]);assert pin(path)==dict(bytes=row["bytes"],sha256=row["sha256"])
    entry=tarfile.TarInfo(row["path"]);entry.size=row["bytes"];entry.mode=row["mode"];entry.mtime=0
    with path.open("rb") as original:tar.addfile(entry,original)
 target.flush();os.fsync(target.fileno())
found={}
with tarfile.open(archive,"r|gz") as tar:
 for member in tar:
  assert member.isfile() and member.name not in found
  row=next(r for r in rows if r["path"]==member.name)
  raw=tar.extractfile(member).read()
  assert len(raw)==row["bytes"] and sha(raw)==row["sha256"] and member.mode==row["mode"]
  assert raw==Path(row["source"]).read_bytes() and physical(Path(row["source"]))==row["original_physical"]
  found[member.name]=dict(bytes=len(raw),sha256=sha(raw),mode=member.mode)
assert len(found)==len(rows)
digest=hashlib.sha256();size=0
with gzip.open(archive,"rb") as f:
 while block:=f.read(65536):size+=len(block);digest.update(block)
rawtar=dict(bytes=size,sha256=digest.hexdigest())
(N/"transport").mkdir()
parts=[]
with archive.open("rb") as f:
 offset=0
 while block:=f.read(48000):
  name="transport/part-"+str(len(parts)).zfill(5)+".b64";encoded=base64.b64encode(block)+b"\n"
  (N/name).write_bytes(encoded)
  parts.append(dict(path=name,offset=offset,bytes=len(encoded),sha256=sha(encoded),
                    decoded_bytes=len(block),decoded_sha256=sha(block)))
  offset+=len(block)
save(N/"archive-manifest.json",manifest)
transport=dict(schema="heptatorch.current-predicate-prefix.transport.v1",archive=pin(archive),raw_tar=rawtar,parts=parts)
save(N/"transport-index.json",transport)
save(P/"original-member-readback.json",dict(status="PASS",files=found,member_count=len(rows),
 complete_source_bytes_modes_and_physical_identities_unchanged=True,archive=pin(archive),raw_tar=rawtar))
for path in sorted((Q/"source").iterdir()):
 assert path.is_file()
 out=N/"source"/path.name;out.parent.mkdir(exist_ok=True);shutil.copyfile(path,out)
shutil.copyfile(Q/"PROOF.md",N/"PROOF.md")
expose={}
for folder in ("original-f65-v1","partition-f65-v1","typed-f65-v1","typed-prefix-f65-v2","controls-prefix-f65-v1"):
 for name in ("report.json","result.json") if folder!="typed-prefix-f65-v2" else ("report.json",):
  p=Q/folder/name
  if not p.exists():continue
  relative="evidence/"+folder+"/"+name;target=N/relative;target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(p,target);expose[relative]="work/"+folder+"/"+name
for folder in ("original-f65-control-v1","partition-f65-control-v1","typed-f65-control-v1","typed-prefix-f65-control-v2","controls-prefix-f65-control-v1"):
 for name in ("request.json","terminal.json","stdout.bin","stderr.bin"):
  p=Q/folder/name;relative="evidence/"+folder+"/"+name;target=N/relative;target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(p,target);expose[relative]="work/"+folder+"/"+name
for name in ("readonly-contract-diagnostic-v1.json",):
 target=N/"evidence"/name;shutil.copyfile(Q/name,target);expose["evidence/"+name]="work/"+name
scope=dict(schema="heptatorch.current-predicate-prefix.scope.v1",
 status="CONDITIONAL_PREFIX_ONLY",
 source_sha256=pin(I/"source-current.hepta")["sha256"],source_functions=3752,
 archive=pin(archive),prefix_result=pin(Q/"typed-prefix-f65-v2/result.json"),
 controls=pin(Q/"controls-prefix-f65-v1/report.json"),base_case_count=24,negative_controls=18,positive_expression_cells=47,
 dtype_domain=[1,2,3],requires_domain=[0,1],rank_domain=[0,4],word_size_bits=64,
 exact_old_paths=dict(work=str(Q),basis=str(I/"basis")),
 exposed_evidence=expose,
 original_failures_retained=["original-f65-v1","partition-f65-v1","typed-f65-v1"],
 old_api_or_preflight_callback_modified=False,frozen_GuardVM_modified=False,
 complete_kind_word_domain_retained=True,original_four_kind_derivative_succeeded=False,
 entire_view_or_inherited_validator_readonly_qualified=False,inherited_error_frame_complete=False,
 source33_qualified=False,original35_qualified=False,population_provenance_complete=False,
 owner_geometry_complete=False,default_promoted=False,full_rewrite_qualified=False,native_executed=False,Torch_executed=False)
save(N/"STATUS.json",scope)
save(P/"preparation-summary.json",dict(namespace=NS,namespace_path=str(N),member_count=len(rows),
 logical_bytes=manifest["logical_bytes"],archive=pin(archive),raw_tar=rawtar,transport_parts=len(parts)))
D=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-predicate-gap-durable-v1")
copy=D/"complete-prefix-originals-v1.tar.gz"
shutil.copyfile(archive,copy)
assert pin(copy)==pin(archive)
for file in ("archive-manifest.json","transport-index.json","STATUS.json"):
 shutil.copyfile(N/file,D/("complete-prefix-"+file))
save(D/"complete-prefix-backup-receipt.json",dict(archive=pin(copy),source=str(archive),
 complete_members=len(rows),new_copy_physical=physical(copy),original_physical_not_transferred=True))
print(json.dumps(json.loads((P/"preparation-summary.json").read_text()),sort_keys=True))
