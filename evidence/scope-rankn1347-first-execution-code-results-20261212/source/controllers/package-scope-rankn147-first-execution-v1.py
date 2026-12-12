#!/usr/bin/env python3
"""Lossless frozen rankN first-execution package; never import or execute a qualifier."""
from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";R=B/"HeptaTorch";T=R/"tools/current_runtime"
PUB=B/"publication-scope-rankn147-first-execution-evidence-v1"
PREFIX="evidence/scope-rankn1347-first-execution-20261212"
CPREFIX="evidence/scope-rankn1347-first-execution-code-results-20261212"
RESTORE=C/"restore-scope-rankn147-first-execution-v1.py"
RESTORE_SHA="80fb0f44a3514bd9af3be19283353f3f29a00fd764180980523fcaa4f141f863"
RESTORE_DERIVATION=C/"restore-scope-rankn147-first-execution-v1-derivation.json"
RESTORE_DERIVATION_SHA="6f3dd724036dcf427b01162eed4defad754d8f4e09293eb6ec43036965d3fea1"
HANDOFF=C/"rankn1347-first-execution-evidence-scope-handoff-v1.json"
HANDOFF_SHA="00dd68bacc28412bd4067f062894c407912d722162e5860f5c932f458d1a6cea"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular original "+str(p))
 for q in(p,*p.parents):need(not q.is_symlink(),"no source symlink")
 b=p.read_bytes();z=p.lstat();f=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(f(s)==f(z)and len(b)==s.st_size,"stable whole original");return b,stat.S_IMODE(s.st_mode)
def describe(p):
 b,m=stable(p);return dict(path=str(p),bytes=len(b),mode=m,sha256=sha(b),git_blob_sha1=git(b))
def checked(p,row):
 b,m=stable(p);need(len(b)==row["bytes"]and sha(b)==row["sha256"]and git(b)==row["git_blob_sha1"]and m==row["mode"],"complete byte/mode identity "+str(p));return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(stable(p)==(b,mode),"actual written bytes and mode")
def copy(src,dst):
 b,m=stable(src);write(dst,b,m)
def restored_path(p):
 p=Path(p);need(p.is_absolute()and str(p)==str(PurePosixPath(str(p)))and ".."not in p.parts,"canonical physical original")
 return "rootfs/"+str(p).lstrip("/")
def transport(source,dest,compressed=False):
 raw,_=stable(source);data=zlib.compress(raw,9)if compressed else raw
 if compressed:need(zlib.decompress(data)==raw,"complete zlib roundtrip")
 dest.mkdir(parents=True);chunks=[]
 for ordinal,offset in enumerate(range(0,len(data),45000)):
  block=data[offset:offset+45000];encoded=base64.b64encode(block);path=dest/("chunk-"+str(ordinal).zfill(4)+".txt");write(path,encoded)
  need(base64.b64decode(encoded,validate=True)==block,"complete chunk roundtrip")
  chunks.append(dict(index=ordinal,path=str(path),offset=offset,raw_bytes=len(block),raw_sha256=sha(block),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
 index=dict(schema="heptatorch.scope.zlib9-base64-text.v1"if compressed else"heptatorch.scope.immutable-blob-base64.v1",
  original=dict(path=str(source),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)),
  transport=dict(compression="zlib9"if compressed else"none",bytes=len(data),sha256=sha(data),chunk_raw_bytes=45000,chunk_count=len(chunks)),chunks=chunks)
 ip=dest/"index.json";write(ip,js(index));return dict(path=str(ip),bytes=ip.stat().st_size,sha256=sha(ip.read_bytes()),original=index["original"],chunk_count=len(chunks))

def all_json(value):
 yield value
 if isinstance(value,dict):
  for item in value.values():yield from all_json(item)
 elif isinstance(value,list):
  for item in value:yield from all_json(item)
 elif isinstance(value,str)and value.lstrip().startswith(("{","[")):
  try:inner=json.loads(value)
  except(ValueError,TypeError):return
  if inner!=value:yield from all_json(inner)
def git_leaves(P):
 leaves=[];tree=[];binary=[]
 for p in sorted(P.rglob("*")):
  if not p.is_file():continue
  raw,mode=stable(p);rel=str(p.relative_to(P));gm="100755"if mode&0o111 else"100644"
  row=dict(path=rel,mode=gm,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(p))
  try:text=raw.decode("utf-8");utf8=True
  except UnicodeDecodeError:utf8=False;text=None
  required=(not utf8)or len(raw)>60000;row.update(encoding="utf-8"if utf8 else"binary",blob_required=required);leaves.append(row)
  entry=dict(path=rel,mode=gm,type="blob")
  if required:entry["sha"]=row["git_blob_sha1"];binary.append(dict(row,ordinal=len(binary)))
  else:entry["content"]=text
  tree.append(entry)
 need(len({e["path"]for e in tree})==len(tree),"one Git path")
 return leaves,tree,binary
def emit_metadata(O,manifest,tree,binary):
 write(O/"manifest.json",js(manifest));write(O/"tree-entries.json",js(tree));write(O/"binary-entries.json",js(binary))
 meta=[]
 for name in("manifest","tree-entries","binary-entries"):
  meta.append(dict(name=name,index=transport(O/(name+".json"),O/"metadata-zlib-transport-v1"/name,True)))
 write(O/"metadata-zlib-transport-v1/report.json",js(dict(schema="zlib-publication-metadata-transport.v1",entries=meta)))
 return meta
def main():
 started=time.monotonic();I=PUB/"inventory-v1";iv=json.loads(stable(I/"inventory.json")[0]);ir=json.loads(stable(I/"report.json")[0])
 need(ir["status"]=="PASS_COMPLETE_FROZEN_RANKN_FIRST_EXECUTION_INVENTORY_ONLY"and ir["authorities"]==9 and ir["roots"]==17,"complete original inventory")
 need(sha(stable(HANDOFF)[0])==HANDOFF_SHA,"pinned complete handoff");h=json.loads(stable(HANDOFF)[0])
 need(iv["candidate"]==h["candidate"]and ir["candidate"]==h["candidate"],"same frozen candidate")
 need(sha(stable(RESTORE)[0])==RESTORE_SHA and sha(stable(RESTORE_DERIVATION)[0])==RESTORE_DERIVATION_SHA,"pinned complete restorer and inverse")
 d=json.loads(stable(RESTORE_DERIVATION)[0]);restored_text=d["whole_after"]
 need(restored_text.encode()==stable(RESTORE)[0],"restorer full after")
 for edit in reversed(d["edits"]):
  need(restored_text.count(edit["after"])==1,"unique restorer reverse edit");restored_text=restored_text.replace(edit["after"],edit["before"])
 need(restored_text==d["whole_before"]and sha(restored_text.encode())==d["parent"]["sha256"]and stable(d["parent"]["path"])[0]==restored_text.encode(),"complete parent restorer inverse")
 P=PUB/"payload";need(not P.exists(),"new complete publication payload");E=P/PREFIX;E.mkdir(parents=True)
 original={r["path"]:r for r in iv["files"]};roots=iv["roots"]
 def add(p):
  row=describe(p);need(row["path"]not in original or original[row["path"]]==row,"one physical identity");original[row["path"]]=row
 for p in[Path(__file__),RESTORE,RESTORE_DERIVATION,Path(d["parent"]["path"]),C/"scope-rankn147-first-execution-inventory-v1-launch-raw.json"]:add(p)
 for p in I.rglob("*"):
  if p.is_file():add(p)
 for row in h["execution_roots"]+h["model_roots"]:
  auth=json.loads(stable(row["authority"]["path"])[0])
  for obj in all_json(auth):
   if not isinstance(obj,dict)or not isinstance(obj.get("args"),list):continue
   for arg in obj["args"]:
    if isinstance(arg,str)and arg.startswith(str(B)+"/")and arg.endswith(".py"):
     p=Path(arg);need(p.is_file(),"actual launched source remains available");add(p)
 for root,paths in roots.items():need({str(p)for p in Path(root).rglob("*")if p.is_file()}==set(paths),"frozen complete directory census")
 objects={};physical={};members=[]
 for ordinal,(p,row)in enumerate(sorted(original.items())):
  raw=checked(Path(p),row);hh=row["sha256"];obj=dict(bytes=len(raw),git_blob_sha1=git(raw))
  need(hh not in objects or objects[hh]==obj,"one CAS byte identity");objects[hh]=obj;physical.setdefault(hh,Path(p))
  members.append(dict(original_path=p,restore_path=restored_path(p),bytes=row["bytes"],sha256=hh,git_blob_sha1=row["git_blob_sha1"],mode=row["mode"]))
  if ordinal and ordinal%10000==0:print(json.dumps(dict(stage="all-original-byte-mode-verification",files=ordinal)),flush=True)
 catalog=dict(schema="heptatorch.scope-rankn-first-execution.complete-original-members.v1",members=members,objects=objects,original_roots=roots,
  candidate=h["candidate"],native_frame_counts=h["native_frame_counts"],model_scope=h["model_scope"],outside_scope=h["still_pending_outside_this_packet"],
  scope="Complete frozen physical execution/reference/source bytes and modes. Existing XZ Owner files retained as files; their logical contents are not inflated. Installed-file custody manifests remain complete, not an installable Torch environment.",
  Torch_executed_by_packager=False,HIA_executed_by_packager=False,native_executed_by_packager=False)
 catalog_raw=js(catalog);catalog_path=PUB/"complete-members.json";write(catalog_path,catalog_raw)
 encoded_catalog=lzma.compress(catalog_raw,format=lzma.FORMAT_XZ,preset=6);need(lzma.decompress(encoded_catalog)==catalog_raw,"complete catalog XZ roundtrip")
 write(E/"complete-members.json.xz",encoded_catalog)
 available=os.statvfs(PUB);need(available.f_bavail*available.f_frsize>sum(r["bytes"]for r in members)*4+sum(r["bytes"]for r in objects.values())*5,"complete archive/restore capacity")

 archive_path=PUB/"complete-evidence.cas.tar.xz"
 with archive_path.open("xb")as rawstream,lzma.LZMAFile(rawstream,"w",format=lzma.FORMAT_XZ,preset=6)as compressed,tarfile.open(fileobj=compressed,mode="w|",format=tarfile.USTAR_FORMAT)as archive:
  for ordinal,hh in enumerate(sorted(objects)):
   raw,_=stable(physical[hh]);need(sha(raw)==hh and len(raw)==objects[hh]["bytes"]and git(raw)==objects[hh]["git_blob_sha1"],"whole immutable CAS input")
   info=tarfile.TarInfo("objects/"+hh);info.size=len(raw);info.mode=0o600;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;archive.addfile(info,io.BytesIO(raw))
   if ordinal and ordinal%10000==0:print(json.dumps(dict(stage="complete-physical-CAS-archive",objects=ordinal)),flush=True)
 ar=describe(archive_path);volumes=[];offset=0;ordinal=0
 with archive_path.open("rb")as src:
  while True:
   raw=src.read(9000000)
   if not raw:break
   name="archive/complete-evidence.cas.tar.xz.part-"+str(ordinal).zfill(4);write(E/name,raw)
   volumes.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)));offset+=len(raw);ordinal+=1
 need(offset==ar["bytes"],"whole archive split")
 index=dict(schema="heptatorch.scope-rankn-first-execution.complete-cas-archive.v1",
  catalog=dict(path="complete-members.json.xz",bytes=len(encoded_catalog),sha256=sha(encoded_catalog),git_blob_sha1=git(encoded_catalog),compression="xz",
   decoded=dict(bytes=len(catalog_raw),sha256=sha(catalog_raw),git_blob_sha1=git(catalog_raw))),
  archive=dict(bytes=ar["bytes"],sha256=ar["sha256"],git_blob_sha1=ar["git_blob_sha1"],format="tar.xz",preset=6),
  volumes=volumes,members=len(members),unique_objects=len(objects),original_bytes=sum(r["bytes"]for r in members),unique_bytes=sum(r["bytes"]for r in objects.values()))
 write(E/"archive/index.json",js(index));copy(RESTORE,E/"restore.py")
 print(json.dumps(dict(stage="archive-complete",members=len(members),original_bytes=index["original_bytes"],unique_objects=len(objects),compressed_bytes=ar["bytes"],volumes=len(volumes))),flush=True)
 roundtrip=PUB/"roundtrip-v1"
 run=subprocess.run([sys.executable,"-I","-S","-B",str(E/"restore.py"),"--evidence",str(E),"--output",str(roundtrip)],cwd=str(PUB),env={},stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600)
 write(PUB/"restore.stdout",run.stdout);write(PUB/"restore.stderr",run.stderr)
 need(run.returncode==0 and run.stderr==b"","actual independent whole restore")
 rr=json.loads(stable(roundtrip/"restore-report.json")[0])
 need(rr["members"]==len(members)and rr["restored_bytes"]==index["original_bytes"]and rr["all_member_SHA256_GitSHA1_bytes_modes_exact"]is True,"actual restore exact")
 for row in members:
  need(checked(Path(row["original_path"]),original[row["original_path"]])==checked(roundtrip/row["restore_path"],row),"independent whole bytes and modes")
 need({str(p.relative_to(roundtrip))for p in(roundtrip/"rootfs").rglob("*")if p.is_file()}=={r["restore_path"]for r in members},"independent exact restored census")
 for root,paths in roots.items():need({str(p)for p in Path(root).rglob("*")if p.is_file()}==set(paths),"all frozen original directories still exact")
 verification=dict(status="PASS_INDEPENDENT_WHOLE_ORIGINAL_BYTES_MODES_AND_RESTORED_CENSUS",members=len(members),original_bytes=index["original_bytes"],unique_objects=len(objects),all_source_bytes_modes_unchanged=True,complete_restorer_result=rr,
  actual_process=dict(exit_code=run.returncode,stdout_bytes=len(run.stdout),stdout_sha256=sha(run.stdout),stderr_bytes=len(run.stderr),stderr_sha256=sha(run.stderr)),
  Torch_executed=False,HIA_executed=False,native_executed=False,source_or_qualifier_executed=False)
 write(E/"roundtrip-verification.json",js(verification));copy(roundtrip/"restore-report.json",E/"restore-report.json");copy(PUB/"restore.stdout",E/"restore.stdout");copy(PUB/"restore.stderr",E/"restore.stderr")
 for root in h["production_directories"]+h["reference_source_directories"]:
  for path in roots[root]:
   p=Path(path);copy(p,P/p.relative_to(R))
 direct={}
 def expose(src,rel):
  need(rel not in direct,"unique direct evidence path");direct[rel]=Path(src)
 for p in list(original):
  q=Path(p)
  if q.parent==C and q.suffix in(".py",".hepta",".json")and original[p]["bytes"]<=60000:expose(q,"source/controllers/"+q.name)
 for group in("execution_roots","model_roots"):
  for row in h[group]:
   label=Path(row["root"]).name
   for path in roots[row["root"]]:
    p=Path(path)
    if p.parent==Path(row["root"])and p.suffix in(".json",".py",".txt",".stdout",".stderr")and original[path]["bytes"]<=60000:expose(p,"executed/"+label+"/"+p.name)
 for row in h["reference_roots"]:
  root=Path(row["root"])
  for path in roots[str(root)]:
   p=Path(path)
   if p.parent==root and p.suffix in(".json",".py",".txt",".stdout",".stderr")and original[path]["bytes"]<=60000:expose(p,"reference/"+root.name+"/"+p.name)
 for name in("report.json","actual-authority-summary.json","actual-authority-raw-v1.json"):expose(I/name,"inventory/"+name)
 expose(HANDOFF,"scope-handoff.json");expose(RESTORE_DERIVATION,"source/packaging/restorer-derivation.json");expose(Path(d["parent"]["path"]),"source/packaging/original-restorer.py")
 for rel,src in sorted(direct.items()):copy(src,E/rel)
 summary=dict(schema="heptatorch.rankn-first-execution.scope-and-actual-results.v1",candidate=h["candidate"],
  published_source_cold_parent_commit="9ddfe90bb7424170e52332b86f19cbe480614782",
  native_and_pure_domains=dict(core_cases=1998,alias_cases=2268,protocol_cases=115),native_frame_counts=h["native_frame_counts"],total_native_frames=sum(h["native_frame_counts"].values()),
  model_only_scope=h["model_scope"],actual_authorities=json.loads(stable(I/"actual-authority-summary.json")[0]),
  reference_roots=h["reference_roots"],outside_scope=h["still_pending_outside_this_packet"],complete_raw_and_source_catalog=describe(catalog_path),
  archive=index,full_restore_actual_exit_code=0,all_original_byte_modes_verified=True,
  original_outputs_not_reexecuted=True,default_runtime_promotion=False,full_PyTorch_contract_qualified=False,Git_commit_or_ref_updated=False)
 write(E/"actual-results-and-scope.json",js(summary))
 readme="""# Rank-N1347 first execution: complete frozen evidence

This packet preserves the already completed rank-N protocol147 core1998, detached alias2268 and protocol115 native executions, their complete pure readbacks, the original fixed Torch references, the producer/pure/reference code and all raw physical execution files. Packaging does not execute any of those gates.

The sole candidate is source b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94 with actual ELF5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260. Its source/cold ancestor was separately published as9ddfe90bb7424170e52332b86f19cbe480614782. Existing source and cold qualification is not transferred to another image.

Core1998 has76299 native frames, alias2268 has198714 and protocol115 has1299:276312 native frames in total. Pure readback verifies these records and does not add new native executions. Complete original reports and authority objects remain recoverable.

The controlled Owner33 result is HIA interpretation only:32 real HIA audit refusals and2 duplicate-registration refusals over33 controlled cases, with the complete actual native baseline response and699024-byte Owner reproduced. It does not establish native corruption behavior, allocator growth or OOM behavior.

The separate35 semantic mutations,17 legacy-entry families and8 resource/transaction scenarios are outside this packet. The35 mutations were not all differentiated in the first original run. No full upstream contract or default-runtime promotion is claimed.

## Exact physical preservation

The archive preserves original files and POSIX modes, including existing compressed XZ Owner/CAS files as physical files. It does not expand the multi-gigabyte logical Owner stream into duplicate publication members. Complete original observations, requests, responses, events, snapshots, compressed Owner records, producer/pure reports, source contracts and raw H authority text are retained. The complete installed-file custody manifests are evidence, not an installable Torch environment.

The uncompressed complete-members.json is represented in Git by one lossless complete-members.json.xz. archive/index.json pins both the encoded and decoded complete catalog with SHA256, Git blob SHA1 and exact byte sizes. Archive pieces and the reassembled complete archive have the same dual-hash checks.

Run with Python3 standard library:
python3 restore.py --evidence . --output /absolute/new/restore-directory

Only a fresh output directory is allowed. Every original appears beneath rootfs with its exact original bytes and mode. The restorer checks single-link regular files, no symlinks, exact CAS/member sets, complete XZ EOF, no trailing archive, and every complete byte/mode identity. An independent actual restore and a second full comparison to all original files have passed; see roundtrip-verification.json.

Small full source/report files are directly visible; every larger file remains complete in the archive. Upload of an immutable object alone is not a Git commit or ref update. The repository coordinator owns publication.
"""
 write(E/"README.md",readme.encode())

 report=dict(status="PASS_COMPLETE_RESTORABLE_RANKN_FIRST_EXECUTION_PACKET_ONLY",prefix=PREFIX,members=len(members),original_bytes=index["original_bytes"],unique_objects=len(objects),unique_bytes=index["unique_bytes"],archive_bytes=ar["bytes"],archive_sha256=ar["sha256"],volumes=len(volumes),candidate=h["candidate"],native_frame_counts=h["native_frame_counts"],model_scope=h["model_scope"],outside_scope=h["still_pending_outside_this_packet"],whole_restore_actual_exit_code=0,whole_byte_mode_restore_verified=True,Torch_executed=False,HIA_executed=False,native_executed=False,source_or_qualifier_executed=False,full_upstream_contract_or_default_runtime_qualified=False,Git_commit_or_ref_updated=False)
 write(E/"package-report.json",js(report))
 leaves,tree,binary=git_leaves(P)
 manifest=dict(schema="heptatorch.complete-publication-leaves.v1",prefix=PREFIX,leaves=leaves,entries=len(leaves),payload_bytes=sum(r["bytes"]for r in leaves),binary_entries=len(binary),archive=index,report=report)
 emit_metadata(PUB,manifest,tree,binary)
 transports=[dict(ordinal=r["ordinal"],index=transport(Path(r["physical_path"]),PUB/"binary-transport-v1"/("object-"+str(r["ordinal"]).zfill(4))))for r in binary]
 write(PUB/"binary-transport-v1/report.json",js(dict(schema="immutable-publication-blob-transport.v1",objects=transports)))
 CP=PUB/"code-results-increment-v1";PP=CP/"payload";skipped=[]
 for row in leaves:
  if row["blob_required"]or row["path"].startswith(PREFIX+"/archive/")or row["path"]in(PREFIX+"/README.md",PREFIX+"/restore.py",PREFIX+"/complete-members.json.xz"):
   skipped.append(row);continue
  target=row["path"]if row["path"].startswith("tools/")else CPREFIX+"/"+row["path"][len(PREFIX)+1:]
  copy(Path(row["physical_path"]),PP/target)
 compact_report=dict(status="PASS_COMPLETE_CODE_AND_SMALL_RESULTS_INCREMENT_ONLY",candidate=h["candidate"],full_packet_manifest=describe(PUB/"manifest.json"),
  full_remote_restore_already_verified=True,raw_archive_and_catalog_in_this_increment=False,full_original_files_claimed_published=False,omitted_leaf_count=len(skipped),omitted_git_blob_sha1=[r["git_blob_sha1"]for r in skipped],
  native_frame_counts=h["native_frame_counts"],model_only_scope=h["model_scope"],outside_scope=h["still_pending_outside_this_packet"],source_bytes_unchanged=True,executed_any_gate=False,Git_commit_or_ref_updated=False)
 write(PP/CPREFIX/"increment-scope.json",js(compact_report))
 write(PP/CPREFIX/"README.md",b"# Rank-N1347 code and small actual results\n\nThis increment contains complete producer, pure-reader and fixed-reference source files plus small full reports and original authority text. It does not contain the full physical raw archive or its catalog. All larger original files remain in the separately prepared and actually restored complete packet named by increment-scope.json; this increment does not claim those raw originals have been published to Git. Native core1998/alias2268/protocol115 results and HIA-only Owner33 remain separate. No new execution or default-runtime promotion occurred.\n")
 cl,ct,cb=git_leaves(PP)
 need(not cb,"compact increment must have no pending blob")
 cm=dict(schema="heptatorch.complete-publication-leaves.v1",prefix=CPREFIX,leaves=cl,entries=len(cl),payload_bytes=sum(r["bytes"]for r in cl),binary_entries=0,report=compact_report)
 emit_metadata(CP,cm,ct,cb);write(CP/"report.json",js(dict(status=compact_report["status"],entries=len(cl),payload_bytes=cm["payload_bytes"],manifest=describe(CP/"manifest.json"),tree_entries=describe(CP/"tree-entries.json"),metadata_transport=describe(CP/"metadata-zlib-transport-v1/report.json"),no_pending_binary_objects=True,raw_archive_in_this_increment=False)))
 final=dict(report,publication_entries=len(leaves),binary_entries=len(binary),inline_entries=len(leaves)-len(binary),manifest=describe(PUB/"manifest.json"),tree_entries=describe(PUB/"tree-entries.json"),binary_index=describe(PUB/"binary-entries.json"),metadata_transport=describe(PUB/"metadata-zlib-transport-v1/report.json"),binary_transport=describe(PUB/"binary-transport-v1/report.json"),roundtrip_report=describe(E/"roundtrip-verification.json"),archive_index=describe(E/"archive/index.json"),catalog=describe(catalog_path),compressed_catalog=describe(E/"complete-members.json.xz"),compact_report=describe(CP/"report.json"),seconds=time.monotonic()-started)
 write(PUB/"report.json",js(final));print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":main()
