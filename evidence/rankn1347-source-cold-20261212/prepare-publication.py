#!/usr/bin/env python3
"""Complete immutable source/cold evidence packet, with full byte/mode restoration."""
from pathlib import Path
import base64,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile,time,traceback,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
H=B/"tensor-rankn-geometry-draft-v1";S=H/"source-v2";D=H/"native-build-v2"
P=B/"publication-rankn1347-source-cold-v1";E=Path("evidence/rankn1347-source-cold-20261212")
RESTORER=C/"restore-rankn1347-source-cold-cas-v1.py";RESTORER_SHA="34c7ecb94a26ce973d2b9498dd0be29708c707d90c2df5efdde419d39f370d43"
P.mkdir(parents=True,exist_ok=False);PAY=P/"payload";PAY.mkdir()
FILES={};OBJECTS={};DIRECTORIES={};ROOTS={};OUTPUTS={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"whole single-link regular input "+str(path))
 raw=path.read_bytes();z=path.lstat();sig=lambda v:(v.st_dev,v.st_ino,v.st_nlink,v.st_size,v.st_mtime_ns,v.st_ctime_ns,v.st_mode)
 need(sig(a)==sig(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable identity "+str(path))
 return raw,a
def add(path,pin=None):
 path=Path(path);raw,a=stable(path,pin);h=sha(raw)
 row=dict(path=str(path),bytes=len(raw),sha256=h,mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in FILES or FILES[str(path)]==row,"one original identity");FILES[str(path)]=row
 need(h not in OBJECTS or OBJECTS[h]==raw,"CAS full equality");OBJECTS[h]=raw;return raw
def census(root):
 rows=[]
 for path in [root,*sorted(root.rglob("*"),key=lambda p:str(p))]:
  a=path.lstat();need(not path.is_symlink(),"no source symlink")
  if stat.S_ISDIR(a.st_mode):DIRECTORIES[str(path)]=dict(path=str(path),mode=stat.S_IMODE(a.st_mode));kind="directory"
  elif stat.S_ISREG(a.st_mode):add(path);kind="file"
  else:raise AssertionError("special input "+str(path))
  rows.append(dict(path=str(path.relative_to(root)),kind=kind,mode=stat.S_IMODE(a.st_mode)))
 return rows
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 need(path.read_bytes()==raw,"whole output readback")
def payload(rel,raw,original=None,mode="100644"):
 rel=Path(rel);put(PAY/rel,raw)
 OUTPUTS[str(rel)]=dict(path=str(rel),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=mode,original=original)
def main():
 started=time.monotonic()
 directories=["source-v1","source-v2","source-validation-v1","source-validation-v2","native-build-v1","native-build-v2","compiler-function-diagnosis-v1","compiler-block-diagnosis-v1","compiler-mutable-capability-correction-v2"]
 for name in directories:
  root=H/name;ROOTS[str(root)]=census(root)
 root=B/"scope-rankn-owner-closure-v2";ROOTS[str(root)]=census(root)
 for directory in (H/"source-validation-v1",H/"source-validation-v2",D):
  inventory=json.loads(add(directory/"input-inventory.json"))
  if directory==D:need(len(inventory)==254,"all254 actual cold inputs")
  for path,row in inventory.items():
   raw=add(Path(path),row["sha256"]);need(len(raw)==row["bytes"]and FILES[path]["mode"]==row["mode"],"all original inventory bytes/modes")
 fixed={
  C/"run-rankn1346-own-draft-cold-v1.py":"eddf2c6a49f287cfe866b76cb0776f2a877bb43744ef1d7cffa32e6ff329ecc6",
  C/"run-rankn1347-own-draft-cold-v2.py":"4b2a4bdd03ad0feb3270183b8a00272d6984a1e0089dee31dd9fd413082d87f2",
  C/"rankn1347-cold-controller-complete-inverse-v2.json":"bfd7840525c3f190cded8457f4cc05bf118b3e70500477e6cbf736d46e96cadd",
  C/"diagnose-rankn1346-compiler-unit02-v1.py":"b23aab2f9c95d2c728081f69faceceefdee9b77fbb3065a981742c31a5b85f12",
  C/"diagnose-rankn-copy-contiguous-blocks-v1.py":"a00052d98279b8667d85b04b1216be29651f888eaaad19fb98ac926e7c211e57",
  C/"validate-rankn-single-owner-copy-correction-v2.py":"ef8e7ef9029fa80e8d0a8de07c201b0beeba4c5ed1fc314e3125c453e9b48a52",
  C/"root-rankn1347-source-cold-independent-readback-v1.json":"a984ac79e874b31338928e3788e733f9c87bb78ab3ebd2d20ff61b66d3cef3f4",
  B/"scope-rankn-nine-body-independent-review-v1/report.json":"d9caf91f9ac5999cbd5d300d9458cec59e4913c026f31882cb22c0932fc5a7b4",
  RESTORER:RESTORER_SHA
 }
 for path,pin in fixed.items():add(path,pin)
 add(Path(__file__).resolve())
 need(sha(add(S/"aggregate.hepta"))=="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94","complete frozen1347")
 need(sha(add(D/"cold/heptatorch"))=="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260","own actual ELF")
 source_files=sorted([Path(path)for path in FILES if Path(path).is_relative_to(S)],key=lambda p:str(p))
 need(len(source_files)==53,"all53 production files")
 for path in source_files:
  rel=Path("tools/current_runtime/tensor_rankn_geometry_v1")/path.relative_to(S);payload(rel,add(path),str(path))
 for name in ("report.json","actual-authority-raw-v1.json"):
  for sub in ("source-validation-v1","source-validation-v2","native-build-v1","native-build-v2"):
   path=H/sub/name
   if path.exists():payload(E/"reports"/sub/name,add(path),str(path))
 payload(E/"reports/independent-nine-body-review.json",add(B/"scope-rankn-nine-body-independent-review-v1/report.json"),str(B/"scope-rankn-nine-body-independent-review-v1/report.json"))
 payload(E/"reports/root-independent-source-cold-readback.json",add(C/"root-rankn1347-source-cold-independent-readback-v1.json"),str(C/"root-rankn1347-source-cold-independent-readback-v1.json"))
 payload(E/"restore.py",add(RESTORER,RESTORER_SHA),str(RESTORER))
 payload(E/"prepare-publication.py",add(Path(__file__).resolve()),str(Path(__file__).resolve()))
 catalog=dict(schema="heptatorch.complete-original-CAS-catalog.v1",scope="SOURCE_BUILD_ONLY",files=[FILES[k]for k in sorted(FILES)],directories=[DIRECTORIES[k]for k in sorted(DIRECTORIES)],complete_directory_census=ROOTS)
 catalog_raw=enc(catalog);catalog_xz=lzma.compress(catalog_raw,preset=6);put(P/"original-catalog.json",catalog_raw)
 payload(E/"original-catalog.json.xz",catalog_xz)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w:xz",preset=6,format=tarfile.USTAR_FORMAT)as tar:
  for name,raw in [("MANIFEST.json",catalog_raw)]+[("objects/"+h,OBJECTS[h])for h in sorted(OBJECTS)]:
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.uid=info.gid=info.mtime=0;info.uname=info.gname="";tar.addfile(info,io.BytesIO(raw))
 archive=stream.getvalue();parts=[]
 for i,offset in enumerate(range(0,len(archive),9000000)):
  raw=archive[offset:offset+9000000];rel=Path("archive")/("complete.cas.tar.xz.part-%04d"%i);payload(E/rel,raw)
  parts.append(dict(path=str(rel),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema="heptatorch.rankn-source-cold.cas-index.v1",format="CAS objects plus exact MANIFEST.json in tar.xz",bytes=len(archive),sha256=sha(archive),parts=parts,
  catalog=dict(path="original-catalog.json.xz",bytes=len(catalog_xz),sha256=sha(catalog_xz),raw_bytes=len(catalog_raw),raw_sha256=sha(catalog_raw)),originals=len(FILES),CAS_objects=len(OBJECTS),original_bytes=sum(r["bytes"]for r in FILES.values()))
 payload(E/"archive-index.json",enc(index))
 spec=importlib.util.spec_from_file_location("rankn_complete_cas_restorer",RESTORER);module=importlib.util.module_from_spec(spec)
 exec(compile(add(RESTORER,RESTORER_SHA),str(RESTORER),"exec",dont_inherit=True,optimize=0),module.__dict__)
 restored=module.restore(PAY/E/"archive-index.json",P/"restored")
 for path,row in FILES.items():
  live=stable(Path(path),row["sha256"])[0];copy=P/"restored/originals"/path.lstrip("/")
  need(live==copy.read_bytes()and stat.S_IMODE(copy.stat().st_mode)==row["mode"],"every restored original compared to complete live bytes/mode")
 for root,old in list(ROOTS.items()):need(census(Path(root))==old,"every complete original directory census unchanged")
 need(len(FILES)==len(catalog["files"])and len(DIRECTORIES)==len(catalog["directories"]),"no closure growth after archive")
 roundtrip=dict(restored,complete_live_originals_recompared=True,complete_directory_census_recompared=True)
 put(P/"roundtrip-report.json",enc(roundtrip));payload(E/"roundtrip-report.json",enc(roundtrip))
 readme=("""# Rank-N geometry 1347: source and independent build
This packet publishes the complete frozen wire147 version1 source, whole1317 byte inverse, complete original1346 compiler failure and the narrow single-owner copy-capability correction.
Scope: SOURCE_BUILD_ONLY. The26 fixed-compiler objects and one link actually completed; no parent or external-candidate behavior qualification is transferred by this packet.
CPU public dtype0/1/2/4/5/6, ranks0..64, detached no-autograd geometry, ordinary finite byte offsets only. Other backend/autograd/full rewrite targets remain open.
The53 production files are direct bytes from the admitted source-v2. The historical project intentionally pins its exact physical predecessor; the CAS archive restores every declared source/build original and all254 actual cold input files into a fresh prefix, preserving full bytes and modes.
The CAS index and catalog enumerate every original, including empty tool stderr and failed unit records. Restore with: python3 restore.py --index archive-index.json --output NEW_DIRECTORY.
Native1998, alias2268, legacy143-146 and allocation rollback qualification are separate evidence streams; this packet makes no numerical or lifecycle PASS claim.
""").encode()
 payload(E/"README.md",readme)
 report=dict(status="PASS_COMPLETE_RANKN1347_SOURCE_BUILD_ONLY_PACKET",source_sha256="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94",
  project_sha256="d80b5a23317b74058e9dd5d72228af9d8efa51eb03d7cb6b6b0802e5821afcbd",source_contract_sha256="6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9",
  native_sha256="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260",production_files=53,functions=1347,compiler_units=26,link_processes=1,
  actual_source_job="1a268357125-10ced-b8b8",actual_cold_job="1a268369b3f-10ced-b8f1",failed_original_cold_job="1a2682f807a-10ced-b7b6",
  originals=len(FILES),original_bytes=index["original_bytes"],CAS_objects=len(OBJECTS),archive_bytes=len(archive),archive_sha256=sha(archive),archive_parts=len(parts),
  archive_index=str(PAY/E/"archive-index.json"),catalog=str(PAY/E/"original-catalog.json.xz"),restorer=str(PAY/E/"restore.py"),
  complete_restore=True,complete_live_originals_recompared=True,all254_actual_cold_inputs_archived=True,runtime_qualification_claimed=False,
  preparation_seconds=time.monotonic()-started)
 payload(E/"package-report.json",enc(report))
 manifest=dict(schema="heptatorch.complete-publication-manifest.v1",scope="SOURCE_BUILD_ONLY",production_root="tools/current_runtime/tensor_rankn_geometry_v1",
  root_report=report,files=[OUTPUTS[k]for k in sorted(OUTPUTS)],original_catalog_sha256=sha(catalog_raw),original_directory_census=ROOTS)
 put(P/"publication-manifest.json",enc(manifest))
 entries=[];inline=[];binary=[]
 for name,row in sorted(OUTPUTS.items()):
  raw=(PAY/name).read_bytes();need(sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"complete publication payload bytes and Git blob")
  e=dict(path=name,mode=row["mode"],type="blob")
  try:text=raw.decode("utf-8");textual=(b"\0"not in raw and len(raw)<=300000)
  except UnicodeDecodeError:textual=False
  if textual:e["content"]=text;inline.append(e)
  else:e["sha"]=row["git_blob_sha1"];binary.append(dict(e,file=str(PAY/name),bytes=len(raw),sha256=sha(raw)))
  entries.append(e)
 put(P/"tree-entries.json",enc(entries));put(P/"inline-entries.json",enc(inline))
 put(P/"binary-entries.json",enc([{k:r[k]for k in("path","mode","type","sha")}for r in binary]))
 put(P/"binary-files.json",enc(binary))
 transports=[]
 for ordinal,row in enumerate(binary):
  raw=(Path(row["file"])).read_bytes();directory=P/"binary-transport"/("object-%04d"%ordinal);chunks=[]
  for i,offset in enumerate(range(0,len(raw),45000)):
   chunk=raw[offset:offset+45000];encoded=base64.b64encode(chunk);name="chunk-%04d.b64"%i;put(directory/"chunks"/name,encoded)
   chunks.append(dict(index=i,name=name,raw_bytes=len(chunk),raw_sha256=sha(chunk),text_bytes=len(encoded),text_sha256=sha(encoded)))
  idx=dict(schema="heptatorch.complete-binary-base64-transport.v1",path=row["file"],publication_path=row["path"],bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),chunk_directory=str(directory/"chunks"),chunks=chunks)
  put(directory/"index.json",enc(idx));transports.append(dict(index=str(directory/"index.json"),bytes=len(enc(idx)),sha256=sha(enc(idx)),source=row))
 put(P/"binary-transport-report.json",enc(transports))
 text_transport=[]
 for name in ("tree-entries.json","publication-manifest.json","binary-files.json"):
  raw=(P/name).read_bytes();packed=zlib.compress(raw,9);directory=P/"text-zlib-transport"/name.replace(".","-");chunks=[]
  for i,offset in enumerate(range(0,len(packed),45000)):
   part=packed[offset:offset+45000];encoded=base64.b64encode(part);file="chunk-%04d.b64"%i;put(directory/file,encoded)
   chunks.append(dict(path=str(directory/file),bytes=len(part),sha256=sha(part),text_bytes=len(encoded),text_sha256=sha(encoded)))
  idx=dict(schema="heptatorch.lossless-text-zlib-transport.v1",source=str(P/name),source_bytes=len(raw),source_sha256=sha(raw),compressed_bytes=len(packed),compressed_sha256=sha(packed),chunks=chunks)
  put(directory/"index.json",enc(idx));text_transport.append(dict(name=name,index=str(directory/"index.json"),bytes=len(enc(idx)),sha256=sha(enc(idx))))
 put(P/"text-zlib-transport-report.json",enc(text_transport))
 final=dict(report,payload_files=len(entries),inline_files=len(inline),binary_files=len(binary),
  manifest=dict(path=str(P/"publication-manifest.json"),bytes=(P/"publication-manifest.json").stat().st_size,sha256=sha((P/"publication-manifest.json").read_bytes())),
  tree_entries=dict(path=str(P/"tree-entries.json"),bytes=(P/"tree-entries.json").stat().st_size,sha256=sha((P/"tree-entries.json").read_bytes())),
  binary_transport_report=str(P/"binary-transport-report.json"),text_transport_report=str(P/"text-zlib-transport-report.json"))
 put(P/"report.json",enc(final))
 print(json.dumps(final,sort_keys=True),flush=True)
try:main()
except BaseException:
 put(P/"failure.json",enc(dict(status="FAIL_PACKET_PREPARATION",traceback=traceback.format_exc(),native_or_compiler_executed=False)));raise
