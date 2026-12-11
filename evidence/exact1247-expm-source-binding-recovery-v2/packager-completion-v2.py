#!/usr/bin/env python3
"""Publish-object preparation for the completed exact1247 Expm three-gate SOURCE binding."""
import argparse,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
P=B/"publication-exact1247-expm-three-gates-source-v2"
I=B/"continuation-inputs/exact1247-expm-three-gates-publication-inputs-v1.json"
I_SHA="8209bee64281e892ef4d48d56c93dd5d7c122c8a0ae5385c09c806aed87728c4"
RESTORE=B/"continuation-inputs/restore-exact1247-expm-source-increment-v1.py"
RESTORE_SHA="7f19cc414c9445e07e7682a54b10e6479929cee0f9f1614d3af7cc5a9f09aa72"
SRC=B/"exact1247-expm-identity-source-v2";PREP=B/"exact1247-expm-identity-preparation-v2"
E="evidence/exact1247-expm-source-binding-recovery-v2"
SCHEMA="heptatorch.exact1247.expm-source-increment.v1"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 s=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"canonical regular single-link input "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(key(s)==key(z) and len(raw)==s.st_size and (pin is None or sha(raw)==pin),"complete stable input "+str(path))
 return raw
def write(path,raw):
 path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o600);need(read(path)==raw,"whole write readback")
def dump(path,x):write(path,enc(x))
def census(root):
 names=[]
 for p in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
  s=p.lstat();need(not stat.S_ISLNK(s.st_mode),"no source symlinks")
  if stat.S_ISDIR(s.st_mode):continue
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular source census")
  names.append(p.relative_to(root).as_posix())
 return names
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"pure publication process")
 selfraw=read(Path(__file__).resolve(),a.expected_self_sha256)
 inp=json.loads(read(I,I_SHA));source=json.loads(read(Path(inp["source_report"]["path"]),inp["source_report"]["sha256"]))
 install=json.loads(read(Path(inp["installation_report"]["path"]),inp["installation_report"]["sha256"]))
 need(source["status"]=="PASS_EXACT1247_EXPM_THREE_WHOLE_IDENTITY_GATES_SOURCE_ONLY" and source["functions"]==1247 and source["complete_source_files"]==1704,"actual complete source scope")
 need(source["resource_controls"]==99 and source["target_controls"]==38 and source["source_proof_adapter_controls"]==40 and source["source_tuple_controls"]==11 and not source["native_executed"] and not source["Torch_executed"],"all actual unchanged source gates")
 need(source["contracts"]==install["contracts"] and source["source_sha256"]=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6" and source["project_sha256"]=="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a" and source["candidate_contract_sha256"]=="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99","exact current candidate and all execution contracts")
 termraw=read(SRC/"authoritative-terminal.json","6dd60f7b24eb68648d465d8bf4a2f6a771c956be9e6b1b78647d6ced96734373")
 outraw=read(SRC/"authoritative-output.json","1db8574c33d83d2c832d2fee2b355205d59ad9622ff9a7c89d73a762f7ec4d39")
 term=json.loads(termraw);out=json.loads(outraw)
 need(term["job_id"]=="1a265c3e08a-10ced-99b4" and term["state"]=="succeeded" and term["exit_code"]==0 and term["output_complete"] and term["output_durable"] and term["terminal_publication_confirmed"] and not term["timed_out"] and not term["cancelled"],"original authoritative SOURCE success")
 need(out["stdout"]["offset"]==out["stderr"]["offset"]==0 and out["stdout"]["eof"] and out["stderr"]["eof"] and out["stdout"]["next_offset"]==4665 and out["stderr"]["next_offset"]==0 and json.loads(out["stdout"]["text"].strip().splitlines()[-1])==source,"complete raw H stdout/report equality")
 inputmapraw=read(SRC/"source-inputs.json",source["source_inputs_sha256"]);inputmap=json.loads(inputmapraw)
 need(len(inputmap)==1704,"all complete source identities")
 P.mkdir(mode=0o700,exist_ok=False);(P/"payload").mkdir();(P/"parts").mkdir()
 original=[];contents={};seen=set();payload={}
 def add(path,name,role):
  need(str(path) not in seen and name not in contents,"unique original identity")
  raw=read(path);s=path.lstat();seen.add(str(path));contents[name]=raw
  original.append(dict(path=name,source_path=str(path),role=role,bytes=len(raw),mode=stat.S_IMODE(s.st_mode),sha256=sha(raw),git_blob_sha1=git(raw)))
  return raw
 def pub(path,raw,origin=None):
  need(path not in payload,"unique publication path")
  dest=P/"payload"/path;write(dest,raw)
  payload[path]=dict(path=path,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(dest),original_source=origin)
 source_census={}
 for role,group in sorted(inp["production_groups"].items()):
  root=Path(group["directory"]);names=census(root)
  need(names==sorted(group["files"]),"complete frozen production directory census "+role)
  source_census[role]=dict(directory=str(root),files=names)
  for name in names:
   path=root/name;row=group["files"][name];raw=read(path,row["sha256"])
   need(len(raw)==row["bytes"] and str(path) in inputmap and inputmap[str(path)]["sha256"]==sha(raw) and inputmap[str(path)]["bytes"]==len(raw) and inputmap[str(path)]["mode"]==stat.S_IMODE(path.lstat().st_mode),"every complete production source in actual1704 map")
   add(path,"production/"+root.name+"/"+name,"complete_frozen_production")
   pub(path.relative_to(R).as_posix(),raw,str(path))
 need(sum(len(r["files"]) for r in source_census.values())==58,"all58 production files")
 for root,prefix,role in ((PREP,"preparation","complete_preparation_and_installation_records"),(SRC,"source-output","complete_source_records_except_captured_physical_inputs")):
  for name in census(root):
   if root==SRC and name.startswith("source-inputs/"):continue
   add(root/name,prefix+"/"+name,role)
 for path,name in ((Path(__file__).resolve(),"publication/packager.py"),(RESTORE,"publication/restore.py"),(I,"publication/inputs.json")):
  add(path,name,"publication_source")
 need(len(original)<5000 and sum(x["bytes"] for x in original)<200000000,"bounded source-only increment")
 original.sort(key=lambda x:x["path"])
 catalog=dict(schema=SCHEMA,files_count=len(original),original_bytes=sum(x["bytes"] for x in original),files=original,source_sha256=source["source_sha256"],functions=1247,production_files=58,production_directory_census=source_census,source_inputs_sha256=source["source_inputs_sha256"],physical_source_inputs_listed=1704,physical_source_inputs_archive_included=False,native_qualification_transferred=False,source_report_sha256=inp["source_report"]["sha256"],source_job_id=term["job_id"],parent_bridge_completion_git_commit="130a3371311277e121e44b547921d2dfe91e1fcb")
 catraw=enc(catalog);write(P/"originals-manifest.json",catraw)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT) as archive:
  for row in original+[dict(path="MANIFEST.json",mode=0o600,bytes=len(catraw))]:
   raw=catraw if row["path"]=="MANIFEST.json" else contents[row["path"]]
   ti=tarfile.TarInfo(row["path"]);ti.size=len(raw);ti.mode=row["mode"];ti.uid=ti.gid=0;ti.uname=ti.gname="";ti.mtime=0
   archive.addfile(ti,io.BytesIO(raw))
 tarraw=stream.getvalue();compressed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6)
 parts=[]
 for number,at in enumerate(range(0,len(compressed),9000000)):
  raw=compressed[at:at+9000000];name="parts/complete-source-records.tar.xz.part"+str(number).zfill(4)
  write(P/name,raw);parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema=SCHEMA+".archive-index",catalog_sha256=sha(catraw),archive_bytes=len(compressed),archive_sha256=sha(compressed),tar_bytes=len(tarraw),tar_sha256=sha(tarraw),parts=parts)
 dump(P/"parts-index.json",index)
 restorer=read(RESTORE,RESTORE_SHA);write(P/"restore.py",restorer)
 argv=[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--catalog",str(P/"originals-manifest.json"),"--expected-catalog-sha256",sha(catraw),"--index",str(P/"parts-index.json"),"--expected-index-sha256",sha(enc(index)),"--output",str(P/"recovered"),"--report",str(P/"roundtrip-report.json")]
 started=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=300)
 write(P/"restore.stdout",r.stdout);write(P/"restore.stderr",r.stderr)
 receipt=dict(argv=argv,exit_code=r.returncode,seconds=time.monotonic()-started,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),stdout_EOF=True,stderr_EOF=True)
 dump(P/"restore-process.json",receipt);need(r.returncode==0 and not r.stderr,"actual complete restore success")
 for row in original:
  need(read(P/"recovered"/row["path"],row["sha256"])==read(Path(row["source_path"]),row["sha256"]) and stat.S_IMODE((P/"recovered"/row["path"]).lstat().st_mode)==row["mode"],"all complete restored originals equal unchanged live sources")
 for role,c in source_census.items():need(census(Path(c["directory"]))==c["files"],"production directory census unchanged")
 small={
  "source-report.json":SRC/"report.json",
  "source-authoritative-terminal.json":SRC/"authoritative-terminal.json",
  "source-authoritative-output.json":SRC/"authoritative-output.json",
  "source-complete-authority.json":SRC/"actual-terminal-and-output.json",
  "preparation-installation-complete-authority.json":PREP/"actual-preparation-and-installation-authority.json",
  "installation-report.json":PREP/"installation/report.json",
  "preparation-report.json":PREP/"report.json",
  "source-tuple-controls.json":SRC/"tuple-controls.json",
  "source-proof-adapter-controls.json":SRC/"proof-adapter-controls.json",
  "resource99-report.json":SRC/"resource99/report.json",
  "target38-report.json":SRC/"target38/report.json"}
 for name,path in small.items():pub(E+"/"+name,read(path),str(path))
 pub(E+"/source-inputs.json",inputmapraw,str(SRC/"source-inputs.json"))
 pub(E+"/originals-manifest.json",catraw,str(P/"originals-manifest.json"))
 for name in ("parts-index.json","restore.py","roundtrip-report.json","restore-process.json","restore.stdout","restore.stderr"):pub(E+"/"+name,read(P/name),str(P/name))
 pub(E+"/packager.py",selfraw,str(Path(__file__).resolve()))
 pub(E+"/publication-inputs.json",read(I,I_SHA),str(I))
 for part in parts:pub(E+"/"+part["path"],read(P/part["path"],part["sha256"]),str(P/part["path"]))
 readme="""# Expm exact1247: completed SOURCE binding only

This increment contains all 58 frozen production files in the three Expm gate directories and their explicit identity-binding framework. The original 6,394 main cases, 42 lifecycle cases, original cases 4080–4095, four fixed C/F resource cases, numerical comparisons, full Owner predicates, and execution budgets remain unchanged.

Actual job 1a265c3e08a-10ced-99b4 succeeded with exit 0 and complete durable 4,665-byte stdout and empty stderr. It completed the original 99 resource source controls, 38 target source controls, 40 proof-adapter controls, 11 tuple controls, and a fresh complete inverse to the original 800-function source. This grants SOURCE admission only. No native execution, cold build, numerical PASS, or previous-image qualification is transferred.

The runtime source identity is 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6, 1,247 functions. The explicit verifier bridge is project 7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a and contract 03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99. The mathematical cold-build producer remains independently identified by project 0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e and contract 44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9.

source-inputs.json preserves every one of the 1,704 captured physical-source identities. The archive contains the 58 complete production sources, all preparation/installation records, every completed SOURCE output except the redundant source-inputs content store, full proofs, all small reports and original H receipts, and publication sources. It does not duplicate all 1,704 physical source bodies. The original 9794 complete evidence and bridge completion were published at commit 130a3371311277e121e44b547921d2dfe91e1fcb; this increment retains that exact dependency.

The archive catalog lists each included original path, complete byte count, SHA256, Git blob SHA1, and POSIX mode. restore.py verifies all compressed parts, the entire expanded tar, each member and its mode, rejects links and extra members, and re-reads every restored file. The actual roundtrip also compared every restored original with its unchanged live source. Reconstruct the evidence using the catalog and index hashes in the package report; the restorer executes no restored artifact.

Old 9428 preparation and its unknown completion remain preserved through the binding framework's full original files. This increment uses only actual SOURCE9794 and the explicit v2 bridge; no unknown completion value is accepted.
"""
 pub(E+"/README.md",readme.encode())
 report=dict(status="PASS_COMPLETE_EXPM1247_SOURCE_INCREMENT_RESTORED_ONLY",source_job_id=term["job_id"],production_files=58,original_files=len(original),original_bytes=catalog["original_bytes"],tar_members=len(original)+1,archive_bytes=len(compressed),archive_sha256=sha(compressed),catalog_sha256=sha(catraw),index_sha256=sha(enc(index)),physical_source_inputs_listed=1704,physical_source_inputs_archive_included=False,all_originals_roundtrip_and_live_bytes_modes_equal=True,source_gate_counts=dict(resource=99,target=38,proof_adapter=40,tuple=11),native_executed=False,Torch_executed=False,cold_started=False,publication_only=True)
 pub(E+"/package-report.json",enc(report))
 entries=[];inline=[];binary=[]
 for name,row in sorted(payload.items()):
  raw=read(Path(row["physical_path"]),row["sha256"])
  if name.startswith(E+"/parts/"):
   e=dict(path=name,mode="100644",type="blob",sha=row["git_blob_sha1"]);binary.append(e)
  else:
   text=raw.decode("utf-8");need(text.encode()==raw,"complete UTF8 publication text")
   e=dict(path=name,mode="100644",type="blob",content=text);inline.append(e)
  entries.append(e)
 dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 manifest=dict(schema=SCHEMA+".publication-manifest",files=[payload[k] for k in sorted(payload)],publication_files=len(payload),inline_files=len(inline),binary_files=len(binary),production_files=58,originals_manifest_sha256=sha(catraw),archive_index_sha256=sha(enc(index)),scope=report)
 dump(P/"publication-manifest.json",manifest)
 for number,e in enumerate(binary):
  meta=payload[e["path"]];raw=read(Path(meta["physical_path"]),meta["sha256"])
  import base64
  encoded=base64.b64encode(raw).decode("ascii");td=P/"binary-transport-v1"/("object-"+str(number).zfill(4));rows=[]
  for part,at in enumerate(range(0,len(encoded),60000)):
   name="chunk-"+str(part).zfill(5)+".txt";data=encoded[at:at+60000].encode();write(td/name,data)
   rows.append(dict(path=str(td/name),bytes=len(data),sha256=sha(data)))
  dump(td/"index.json",dict(schema=SCHEMA+".binary-transport",object=meta,base64_characters=len(encoded),chunks=rows))
 report.update(publication_files=len(payload),inline_files=len(inline),binary_files=len(binary),tree_entries_sha256=sha(read(P/"tree-entries.json")),tree_entries_bytes=(P/"tree-entries.json").stat().st_size,publication_manifest_sha256=sha(read(P/"publication-manifest.json")),publication_manifest_bytes=(P/"publication-manifest.json").stat().st_size)
 dump(P/"report.json",report)
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__archived_packager_main__":
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--expected-self-sha256",required=True)
 main(a.parse_args())

# Explicit completion layer. The original packager above is retained inert for full byte inverse.
def complete_publication(a):
 Q=B/"publication-exact1247-expm-three-gates-source-v3"
 SELF=Path(__file__).resolve();selfraw=read(SELF,a.expected_self_sha256)
 ORIGINAL=B/"continuation-inputs/prepare-exact1247-expm-source-increment-v1.py"
 oldraw=read(ORIGINAL,"d93fac4d4507d278ee35a85ae6aed58ebb691c8587ea8dd7226ba491b254a279")
 DERIV=B/"continuation-inputs/complete-exact1247-expm-source-increment-v2-derivation.json"
 dr=read(DERIV);d=json.loads(dr)
 need(d["original_sha256"]==sha(oldraw) and d["derived_sha256"]==sha(selfraw),"complete packager identities")
 recovered=selfraw.decode()
 for edit in reversed(d["edits"]):
  need(recovered.count(edit["after"])==edit["count"],"complete packager inverse anchor")
  recovered=recovered.replace(edit["after"],edit["before"],edit["count"])
 need(recovered.encode()==oldraw,"whole original packager inverse")
 catraw=read(P/"originals-manifest.json","7ad532c7b5bc16276b6910591f1dfbc1d212f79c083c55948eaf6d0cbeaeae77")
 indexraw=read(P/"parts-index.json","16b1c303c30a6a67131624daaa99165553caefa8b0ca7e0e4788635d7975641a")
 oldround=read(P/"roundtrip-report.json","b6eecd6efd75c0a72ca6b86f70725dc91c8c7daedbeba006a227330e99980e49")
 catalog=json.loads(catraw);index=json.loads(indexraw);rr=json.loads(oldround)
 need(catalog["files_count"]==85 and catalog["production_files"]==58 and rr["files"]==85 and rr["all_original_modes_and_bytes_equal"],"immutable original archive domain")
 need(rr["archive_sha256"]==index["archive_sha256"]=="652c74ca492a272a74057fa7735774c7dc2db652f56cf10c0a8d0cf785c2a926" and index["archive_bytes"]==345444 and len(index["parts"])==1,"same original archive, no repacking")
 PREPARATION=B/"exact1247-expm-binding-framework-preparation-v2/report.json"
 pr=read(PREPARATION,"e2133a05d536f11bb69db74237dcaed9078f5671988801c029ff639ea9d179d6");preparation=json.loads(pr)
 need(preparation["status"]=="PREPARED_SOURCE9794_EXPM_FRAMEWORK_FULL_INVERSES_AND27_REFUSALS_ONLY" and len(preparation["preparation_refusals"])==27 and len(preparation["files"])==20,"actual missing preparation report, same source scope")
 source=json.loads(read(SRC/"report.json","aa6d675b0c9f616dd682a6957626ab8560e1b3f73b6a59dd962579e7b31b4344"))
 need(source["status"]=="PASS_EXACT1247_EXPM_THREE_WHOLE_IDENTITY_GATES_SOURCE_ONLY" and source["complete_source_files"]==1704 and not source["native_executed"],"unchanged original source success")
 extra=dict(path="preparation-framework/report.json",source_path=str(PREPARATION),role="actual_framework_preparation_report_explicit_corrected_location",bytes=len(pr),mode=stat.S_IMODE(PREPARATION.lstat().st_mode),sha256=sha(pr),git_blob_sha1=git(pr),bundle_path="preparation-report.json")
 complete=dict(schema="heptatorch.exact1247.expm-complete-catalog.v2",files=catalog["files"]+[extra],archived_original_files=85,direct_original_files=1,complete_original_files=86,complete_original_bytes=catalog["original_bytes"]+len(pr),core_catalog_sha256=sha(catraw),core_index_sha256=sha(indexraw),physical_source_inputs_listed=1704,physical_source_inputs_archive_included=False,native_qualification_transferred=False)
 Q.mkdir(mode=0o700,exist_ok=False);(Q/"payload").mkdir();(Q/"parts").mkdir()
 write(Q/"originals-manifest.json",catraw);write(Q/"parts-index.json",indexraw)
 write(Q/"complete-originals-manifest.json",enc(complete));write(Q/"preparation-report.json",pr)
 write(Q/"restore.py",read(RESTORE,RESTORE_SHA))
 COMPLETE_RESTORE=B/"continuation-inputs/restore-complete-exact1247-expm-source-increment-v2.py"
 complete_restore=read(COMPLETE_RESTORE,"6a6f8ebe26782dbbf0fcc464a1140019ee5d0206a58ed58b19a1667009865cbb");write(Q/"restore_complete.py",complete_restore)
 for part in index["parts"]:write(Q/part["path"],read(P/part["path"],part["sha256"]))
 argv=[sys.executable,"-I","-S","-B",str(Q/"restore_complete.py"),"--bundle",str(Q),"--expected-complete-catalog-sha256",sha(enc(complete)),"--output",str(Q/"recovered"),"--report",str(Q/"complete-roundtrip-report.json")]
 started=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=360)
 write(Q/"restore-complete.stdout",r.stdout);write(Q/"restore-complete.stderr",r.stderr)
 process=dict(argv=argv,exit_code=r.returncode,seconds=time.monotonic()-started,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),stdout_EOF=True,stderr_EOF=True)
 dump(Q/"restore-complete-process.json",process);need(r.returncode==0 and not r.stderr,"actual complete86 restoration")
 for row in complete["files"]:
  need(read(Q/"recovered"/row["path"],row["sha256"])==read(Path(row["source_path"]),row["sha256"]) and stat.S_IMODE((Q/"recovered"/row["path"]).lstat().st_mode)==row["mode"],"every complete86 original still exact")
 for role,c in catalog["production_directory_census"].items():need(census(Path(c["directory"]))==c["files"],"unchanged production directory census")
 payload={}
 def pub(name,raw,origin):
  need(name not in payload,"unique publication path");dest=Q/"payload"/name;write(dest,raw)
  payload[name]=dict(path=name,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(dest),original_source=origin)
 for row in catalog["files"]:
  if row["role"]=="complete_frozen_production":
   path=Path(row["source_path"]);pub(path.relative_to(R).as_posix(),read(path,row["sha256"]),str(path))
 need(len(payload)==58,"all58 complete production files")
 small={
  "source-report.json":SRC/"report.json",
  "source-authoritative-terminal.json":SRC/"authoritative-terminal.json",
  "source-authoritative-output.json":SRC/"authoritative-output.json",
  "source-complete-authority.json":SRC/"actual-terminal-and-output.json",
  "preparation-installation-complete-authority.json":PREP/"actual-preparation-and-installation-authority.json",
  "installation-report.json":PREP/"installation/report.json",
  "source-tuple-controls.json":SRC/"tuple-controls.json",
  "source-proof-adapter-controls.json":SRC/"proof-adapter-controls.json",
  "resource99-report.json":SRC/"resource99/report.json",
  "target38-report.json":SRC/"target38/report.json",
  "source-inputs.json":SRC/"source-inputs.json"}
 for name,path in small.items():pub(E+"/"+name,read(path),str(path))
 bundle_files=["originals-manifest.json","parts-index.json","complete-originals-manifest.json","preparation-report.json","restore.py","restore_complete.py","complete-roundtrip-report.json","restore-complete-process.json","restore-complete.stdout","restore-complete.stderr","complete-roundtrip-report.json.core.json","complete-roundtrip-report.json.core.stdout","complete-roundtrip-report.json.core.stderr"]
 for name in bundle_files:pub(E+"/"+name,read(Q/name),str(Q/name))
 pub(E+"/original-packager-v1.py",oldraw,str(ORIGINAL))
 pub(E+"/packager-completion-v2.py",selfraw,str(SELF))
 pub(E+"/packager-completion-derivation.json",dr,str(DERIV))
 HISTORY=B/"continuation-inputs/exact1247-expm-publication9c53-failure-history-v1.json"
 pub(E+"/original9c53-publication-failure-history.json",read(HISTORY,"9af17a49db682914757b918a6d9e3a1ad19427f83351c4c0cdad5ec4f6b33c05"),str(HISTORY))
 pub(E+"/publication-inputs.json",read(I,I_SHA),str(I))
 for part in index["parts"]:pub(E+"/"+part["path"],read(Q/part["path"],part["sha256"]),str(P/part["path"]))
 readme="""# Expm exact1247: completed SOURCE binding

This package contains all 58 complete frozen production files in the three Expm gate directories and their identity-binding framework. The original 6,394 main cases, 42 lifecycle cases, cases 4080–4095, four fixed C/F resource cases, numerical comparisons, full Owner predicates and execution budgets remain unchanged.

Actual job 1a265c3e08a-10ced-99b4 succeeded with exit 0, complete durable 4,665-byte stdout and empty stderr. The original 99 resource source controls, 38 target source controls, 40 proof-adapter controls, 11 tuple controls, and a fresh complete inverse to the original 800-function source all completed. This is SOURCE-only admission. No native execution, cold build or numerical qualification is transferred.

The runtime source is 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6, with 1,247 functions. The verifier bridge is project 7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a and contract 03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99. The mathematical build producer is independently identified by project 0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e and contract 44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9.

source-inputs.json preserves all 1,704 captured physical-source identities. The unchanged core archive contains 85 originals: the 58 production files, complete installation and SOURCE records, full proofs, original H receipts, and publication sources. The actual framework preparation report is supplied directly as preparation-report.json. The complete-originals-manifest.json covers the union of all 86 originals. These records do not duplicate the bodies of all 1,704 physical source inputs. The actual9794 completion and bridge evidence were published at commit 130a3371311277e121e44b547921d2dfe91e1fcb.

Original packaging job9c53 successfully built and restored the 85-original archive, then failed because a direct-publication mapping referred to the wrong preparation-report location. Its complete raw H failure is retained. This completion layer reuses the exact compressed archive, catalog and index without repacking. It preserves the entire old packager through an explicit whole-file inverse and maps the actual existing preparation report by its complete SHA. No source qualification or numerical computation was rerun.

Use restore_complete.py with --bundle pointing here, a fresh --output, a fresh --report, and --expected-complete-catalog-sha256 from package-report.json. It invokes the unchanged original archive restorer, verifies all 85 archived originals, restores the one direct preparation report, and checks all 86 bytes/modes plus the full file census. The actual package run also re-read every original from its existing physical source and compared the full bytes and modes. Neither restorer executes restored source.
"""
 pub(E+"/README.md",readme.encode(),None)
 report=dict(status="PASS_COMPLETE_EXPM1247_SOURCE_INCREMENT_WITH_PRESERVED_PACKAGING_FAILURE_ONLY",source_job_id="1a265c3e08a-10ced-99b4",production_files=58,archived_original_files=85,direct_original_files=1,complete_original_files=86,complete_original_bytes=complete["complete_original_bytes"],archive_bytes=index["archive_bytes"],archive_sha256=index["archive_sha256"],archive_reused_byte_identical=True,core_catalog_sha256=sha(catraw),complete_catalog_sha256=sha(enc(complete)),index_sha256=sha(indexraw),whole_packager_inverse=True,preserved_failed_job_id="1a26603d4d8-10ced-9c53",physical_source_inputs_listed=1704,physical_source_inputs_archive_included=False,all86_originals_roundtrip_and_live_bytes_modes_equal=True,source_gate_counts=dict(resource=99,target=38,proof_adapter=40,tuple=11),native_executed=False,Torch_executed=False,cold_started=False)
 pub(E+"/package-report.json",enc(report),None)
 entries=[];inline=[];binary=[]
 for name,row in sorted(payload.items()):
  raw=read(Path(row["physical_path"]),row["sha256"])
  if name.startswith(E+"/parts/"):entry=dict(path=name,mode="100644",type="blob",sha=row["git_blob_sha1"]);binary.append(entry)
  else:entry=dict(path=name,mode="100644",type="blob",content=raw.decode("utf-8"));inline.append(entry)
  entries.append(entry)
 dump(Q/"tree-entries.json",entries);dump(Q/"inline-entries.json",inline);dump(Q/"binary-entries.json",binary)
 manifest=dict(schema=SCHEMA+".publication-manifest-v2",files=[payload[k] for k in sorted(payload)],publication_files=len(payload),inline_files=len(inline),binary_files=len(binary),production_files=58,complete_originals_manifest_sha256=sha(enc(complete)),core_archive_index_sha256=sha(indexraw),scope=report)
 dump(Q/"publication-manifest.json",manifest)
 for number,entry in enumerate(binary):
  meta=payload[entry["path"]];raw=read(Path(meta["physical_path"]),meta["sha256"])
  import base64
  encoded=base64.b64encode(raw).decode();td=Q/"binary-transport-v1"/("object-"+str(number).zfill(4));rows=[]
  for part,at in enumerate(range(0,len(encoded),60000)):
   path=td/("chunk-"+str(part).zfill(5)+".txt");data=encoded[at:at+60000].encode();write(path,data);rows.append(dict(path=str(path),bytes=len(data),sha256=sha(data)))
  dump(td/"index.json",dict(schema=SCHEMA+".binary-transport",object=meta,base64_characters=len(encoded),chunks=rows))
 report.update(publication_files=len(payload),inline_files=len(inline),binary_files=len(binary),tree_entries_bytes=(Q/"tree-entries.json").stat().st_size,tree_entries_sha256=sha(read(Q/"tree-entries.json")),publication_manifest_bytes=(Q/"publication-manifest.json").stat().st_size,publication_manifest_sha256=sha(read(Q/"publication-manifest.json")))
 dump(Q/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser(description="Complete the preserved Expm publication without repacking its archive.");parser.add_argument("--expected-self-sha256",required=True)
 complete_publication(parser.parse_args())
