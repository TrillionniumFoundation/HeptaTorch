#!/usr/bin/env python3
"""Lossless CAS publication and independently restored whole bytes; no numerical execution."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
PUB=B/"publication-scope-broadcast-shapes-reference119182-v1"
PREFIX="evidence/scope-broadcast-shapes-reference119182-20261212"
Q=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shapes_reference_v1"
RESTORE=C/"restore-scope-broadcast-reference119182-v1.py";RESTORE_SHA="571596750556125da9fb2ca44b22c285acc0763b7881a366b4397a62cc8833a0"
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
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--details",type=Path,required=True);a=ap.parse_args();D=a.details.resolve(strict=True);started=time.monotonic()
 detail=json.loads(stable(D/"report.json")[0])
 need(detail["status"]=="PASS_COMPLETE_EVIDENCE_DETAILS_AND_BYTE_INVERSES_ONLY"and detail["cases"]==119182 and detail["controls_reexecuted"]is False,"completed immutable details")
 P=PUB/"payload";need(not P.exists(),"create-only publication payload");E=P/PREFIX;E.mkdir(parents=True)
 need(sha(stable(RESTORE)[0])==RESTORE_SHA,"whole independent restorer")
 origins=json.loads(stable(D/"original-files.json")[0])["files"];original={r["path"]:r for r in origins}
 extra=[Path(__file__),RESTORE]
 for root in(D,PUB/"inventory-v1"):extra.extend(p for p in root.rglob("*")if p.is_file())
 for p in extra:
  r=describe(p);need(str(p)not in original or original[str(p)]==r,"one physical identity");original[str(p)]=r
 original_roots=json.loads(stable(PUB/"inventory-v1/inventory.json")[0])["roots"]
 for root,paths in original_roots.items():need({str(p)for p in Path(root).rglob("*")if p.is_file()}==set(paths),"unchanged complete original directory census")
 objects={};physical={};members=[]
 for p,row in sorted(original.items()):
  raw=checked(Path(p),row);h=row["sha256"];obj=dict(bytes=len(raw),git_blob_sha1=git(raw))
  need(h not in objects or objects[h]==obj,"one CAS identity");objects[h]=obj;physical.setdefault(h,Path(p))
  members.append(dict(original_path=p,restore_path=restored_path(p),bytes=row["bytes"],sha256=h,git_blob_sha1=row["git_blob_sha1"],mode=row["mode"]))
 catalog=dict(schema="heptatorch.scope-broadcast.complete-original-members.v1",members=members,objects=objects,original_roots=original_roots,
  scope="Complete evidence/controller/source bytes and modes. Both installed12567-member custody manifests retained; not an installable copy of the entire Torch environment.",
  source_controls=10,readback_controls=12,HIA_semantic_controls=20,cases=119182,Torch_executed_by_packager=False,HIA_executed_by_packager=False,native_executed_by_packager=False)
 catalog_path=E/"complete-members.json";write(catalog_path,js(catalog));archive_path=PUB/"complete-evidence.cas.tar.xz"
 with archive_path.open("xb")as rawstream,lzma.LZMAFile(rawstream,"w",format=lzma.FORMAT_XZ,preset=6)as compressed,tarfile.open(fileobj=compressed,mode="w|",format=tarfile.USTAR_FORMAT)as archive:
  for h in sorted(objects):
   raw,_=stable(physical[h]);need(sha(raw)==h and len(raw)==objects[h]["bytes"]and git(raw)==objects[h]["git_blob_sha1"],"whole immutable CAS input")
   info=tarfile.TarInfo("objects/"+h);info.size=len(raw);info.mode=0o600;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;archive.addfile(info,io.BytesIO(raw))
 archive_row=describe(archive_path);volumes=[];offset=0;ordinal=0
 with archive_path.open("rb")as src:
  while True:
   raw=src.read(9000000)
   if not raw:break
   name="archive/complete-evidence.cas.tar.xz.part-"+str(ordinal).zfill(4);write(E/name,raw)
   volumes.append(dict(path=name,offset=offset,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)));offset+=len(raw);ordinal+=1
 need(offset==archive_row["bytes"],"whole archive split")
 catalog_row=describe(catalog_path);index=dict(schema="heptatorch.scope-broadcast.complete-cas-archive.v1",
  catalog=dict(path="complete-members.json",bytes=catalog_row["bytes"],sha256=catalog_row["sha256"],git_blob_sha1=catalog_row["git_blob_sha1"]),
  archive=dict(bytes=archive_row["bytes"],sha256=archive_row["sha256"],git_blob_sha1=archive_row["git_blob_sha1"],format="tar.xz",preset=6),
  volumes=volumes,members=len(members),unique_objects=len(objects),original_bytes=sum(r["bytes"]for r in members),unique_bytes=sum(r["bytes"]for r in objects.values()))
 write(E/"archive/index.json",js(index));copy(RESTORE,E/"restore.py")
 print(json.dumps(dict(stage="archive-complete",members=len(members),original_bytes=index["original_bytes"],unique_objects=len(objects),compressed_bytes=archive_row["bytes"],volumes=len(volumes))),flush=True)
 roundtrip=PUB/"roundtrip-v1"
 run=subprocess.run([sys.executable,"-I","-S","-B",str(E/"restore.py"),"--evidence",str(E),"--output",str(roundtrip)],cwd=str(PUB),env={},stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600)
 write(PUB/"restore.stdout",run.stdout);write(PUB/"restore.stderr",run.stderr)
 need(run.returncode==0 and run.stderr==b"","actual independent complete restore")
 restored=json.loads(stable(roundtrip/"restore-report.json")[0])
 need(restored["members"]==len(members)and restored["restored_bytes"]==index["original_bytes"]and restored["all_member_SHA256_GitSHA1_bytes_modes_exact"]is True,"full actual restore")
 for row in members:
  src=Path(row["original_path"]);dst=roundtrip/row["restore_path"]
  need(checked(src,original[str(src)])==checked(dst,row),"independent whole restored bytes and mode")
 need({str(p.relative_to(roundtrip))for p in(roundtrip/"rootfs").rglob("*")if p.is_file()}=={r["restore_path"]for r in members},"independent exact restored census")
 roundtrip_report=dict(status="PASS_INDEPENDENT_WHOLE_ORIGINAL_BYTES_MODES_AND_RESTORED_CENSUS",members=len(members),original_bytes=index["original_bytes"],unique_objects=len(objects),
  all_source_bytes_modes_unchanged=True,complete_restorer_result=restored,
  actual_process=dict(exit_code=run.returncode,stdout_bytes=len(run.stdout),stdout_sha256=sha(run.stdout),stderr_bytes=len(run.stderr),stderr_sha256=sha(run.stderr)),
  Torch_executed=False,HIA_executed=False,native_executed=False)
 write(E/"roundtrip-verification.json",js(roundtrip_report));copy(roundtrip/"restore-report.json",E/"restore-report.json");copy(PUB/"restore.stdout",E/"restore.stdout");copy(PUB/"restore.stderr",E/"restore.stderr")
 direct={}
 def add(src,rel):
  need(rel not in direct,"unique direct publication leaf");direct[rel]=Path(src)
 for p in Q.rglob("*"):
  if p.is_file():add(p,"source/reference-framework/"+str(p.relative_to(Q)))
 for path in original:
  p=Path(path)
  if p.parent==C and(p.suffix in(".py",".hepta")or"derivation"in p.name or p.name in("prepare-rankn-broadcast-shapes-reference-v1-material.json","launch-broadcast-shapes-fixed119182-v1-intent.json","launch-rankn-fixed-reference-v1-intent.json","scope-broadcast-evidence-details-bfd4-unobserved-fence-v1.json")):
   add(p,"source/controllers/"+p.name)
 for root,label,names in[
  (B/"rankn-broadcast-shapes-reference-source-preparation-v1","source-preparation",["report.json","actual-authority-raw-v1.json","source-controls.json","input-inventory.json"]),
  (B/"rankn-broadcast-shapes-fixed-reference-v1","fixed-reference",["report.json","actual-authority-raw-v1.json","oracle-provenance.json","source-input-manifest.json"]),
  (B/"rankn-broadcast-shapes-official-comparison-v1","comparison",["report.json","actual-authority-raw-v1.json","four-ABI-boundary-differences.json","readback-controls.json","input-inventory.json"]),
  (B/"rankn-checked-broadcast-shape-model-v1","actual-hia-model",["report.json","actual-authority-raw-v1.json","semantic-controls.json","input-inventory.json","complete-original-model.py","complete-original-phase.py"])]:
  for name in names:add(root/name,"executed/"+label+"/"+name)
 for p in(B/"rankn-checked-broadcast-shape-model-v1/actual-bodies").glob("*"):add(p,"source/model-actual-bodies/"+p.name)
 for name in["report.json","actual-terminal-summary.json","complete-controller-inverses.json","unsigned251-full-detail-index.json","rank-abi4-full-detail-index.json","accepted-shapes-outside-tensor-policy292.json"]:
  add(D/name,"details/"+name)
 for name in["scope-broadcast-shape-independent-review-v1.json","scope-rankn-broadcast-offset-independent-review-v1.json"]:add(C/name,"independent-review/"+name)
 for rel,src in sorted(direct.items()):copy(src,E/rel)
 readme="""# Complete fixed Torch broadcast-shape evidence:119182 original cases

This packet preserves the complete already executed fixed Torch observations, actual HIA model results and strict all-case readback. Packaging did not execute Torch, HIA, a compiler or a native candidate.

## Actual results and scope

Original helper SHA256:dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403.

The actual HIA model covered119182 cases:27757 valid shapes and91425 refusals, with20 semantic damaged-source controls. The fixed official public torch.broadcast_shapes observed every119182 case:27761 success and91421 RuntimeError. Strict comparison found119178 directly comparable cases, comprising27757 matching complete shapes and91421 matching refusals, with zero unexpected differences.

Four exact rank-ABI boundaries remain explicit:two actual rank65 argument pairs and two invalid UINT64_MAX supplied rank words whose actual shape arrays are empty. No original case was filtered or rewritten. All251 unsigned-dimension cases remain:186 matching shapes and65 matching refusals. Their verbatim official, HIA and comparison rows are archived with full original line hashes.

292 successful shape-only results lie outside at least one declared Tensor rank/dimension/numel policy. No Tensor allocation, Storage, AD, full PyTorch or native-runtime qualification is inferred.

## Complete sources, controls and custody

Complete reference/case/model programs and full before/after controller inverses are retained.10 source-control refusals,12 readback-control refusals,20 HIA semantic controls and all actual raw H authority objects are preserved. Additional complete mutated control inputs are reconstructed from frozen recipes and rows without rerunning the controls.

The original11 provenance checks and both12567-member installed-inventory snapshots remain complete. All24 program source snapshots and their original names/modes are recoverable. The original Python executable snapshot and install/process/capsule records remain. This is a complete evidence archive, not a claim to contain an installable copy of every Torch installation member.

## Restore

Use Python3 standard library:
python3 restore.py --evidence . --output /absolute/new/restore-directory

The restorer verifies every split and whole archive SHA256/GitSHA1, the exact CAS member set, and each restored original byte/mode/single-link identity. Original absolute names are represented only beneath the new output rootfs directory; original paths are never overwritten.

The independent restore has actually completed. roundtrip-verification.json records a second complete byte/mode comparison with every original source. complete-members.json and archive/index.json are the authoritative catalogs. Small sources/reports are exposed directly; large observations, comparisons, snapshots and detailed subsets remain untruncated in the archive.

The initial packaging-only bfd4 launch remains UNKNOWN, with its original request/launch/read errors and fence retained. It was not replayed. Successor c034 genuinely failed on an authority field-name mismatch before extracting observations; that complete failure is retained. A distinct successor accepts only each original receipt's exact known field, without changing any original numerical result or predicate.

Git publication belongs to the repository coordinator. This packet or an uploaded immutable blob alone does not mean a commit/ref has been updated.
"""
 write(E/"README.md",readme.encode())
 report=dict(status="PASS_COMPLETE_RESTORABLE_BROADCAST_SHAPES_EVIDENCE_PACKET_ONLY",prefix=PREFIX,members=len(members),original_bytes=index["original_bytes"],
  unique_objects=len(objects),unique_bytes=index["unique_bytes"],archive_bytes=archive_row["bytes"],archive_sha256=archive_row["sha256"],volumes=len(volumes),
  cases=119182,comparable_cases=119178,matching_shapes=27757,matching_refusals=91421,rank_ABI_boundary_cases=4,unsigned_cases=251,unexpected_differences=0,
  original_source_controls=10,original_readback_controls=12,original_HIA_semantic_controls=20,provenance_checks=11,installed_before=12567,installed_after=12567,
  full_original_and_snapshot_files_recoverable=True,whole_restore_actual_exit_code=0,whole_byte_mode_restore_verified=True,
  Torch_executed=False,HIA_executed=False,native_executed=False,Tensor_AD_or_full_contract_qualified=False,Git_commit_or_ref_updated=False)
 write(E/"package-report.json",js(report))
 leaves=[];tree=[];binary=[]
 for p in sorted(E.rglob("*")):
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
 manifest=dict(schema="heptatorch.complete-publication-leaves.v1",prefix=PREFIX,leaves=leaves,entries=len(leaves),payload_bytes=sum(r["bytes"]for r in leaves),binary_entries=len(binary),archive=index,report=report)
 write(PUB/"manifest.json",js(manifest));write(PUB/"tree-entries.json",js(tree));write(PUB/"binary-entries.json",js(binary))
 need(len(tree)==len(leaves)and len({x["path"]for x in tree})==len(tree),"unique complete leaf set")
 for row,entry in zip(leaves,tree):
  raw,_=stable(row["physical_path"]);need(sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"immutable full leaf")
  need((entry["content"].encode()==raw)if"content"in entry else entry["sha"]==git(raw),"complete Git object identity")
 transports=[dict(ordinal=r["ordinal"],index=transport(Path(r["physical_path"]),PUB/"binary-transport-v1"/("object-"+str(r["ordinal"]).zfill(4))))for r in binary]
 write(PUB/"binary-transport-v1/report.json",js(dict(schema="immutable-publication-blob-transport.v1",objects=transports)))
 meta=[]
 for name,src in[("manifest",PUB/"manifest.json"),("tree-entries",PUB/"tree-entries.json"),("binary-entries",PUB/"binary-entries.json"),("complete-members",catalog_path),("archive-index",E/"archive/index.json"),("package-report",E/"package-report.json")]:
  meta.append(dict(name=name,index=transport(src,PUB/"metadata-zlib-transport-v1"/name,True)))
 write(PUB/"metadata-zlib-transport-v1/report.json",js(dict(schema="zlib-publication-metadata-transport.v1",entries=meta)))
 final=dict(report,publication_entries=len(leaves),binary_entries=len(binary),inline_entries=len(leaves)-len(binary),
  manifest=describe(PUB/"manifest.json"),tree_entries=describe(PUB/"tree-entries.json"),binary_index=describe(PUB/"binary-entries.json"),
  metadata_transport=describe(PUB/"metadata-zlib-transport-v1/report.json"),binary_transport=describe(PUB/"binary-transport-v1/report.json"),
  roundtrip_report=describe(E/"roundtrip-verification.json"),archive_index=describe(E/"archive/index.json"),catalog=describe(catalog_path),seconds=time.monotonic()-started)
 write(PUB/"report.json",js(final));print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":main()
