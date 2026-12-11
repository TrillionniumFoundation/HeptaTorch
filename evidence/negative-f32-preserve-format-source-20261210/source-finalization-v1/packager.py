#!/usr/bin/env python3
"""Archive completed Neg SOURCE evidence; no compiler, Torch or native execution."""
import base64,hashlib,io,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
D=B/"negative-f32-layout-draft-v1";O=D/"production-source-preflight-v1"
T=R/"tools/current_runtime/negative_f32_preserve_format_v1"
PUB=B/"publication-negative-f32-source-terminal-increment-v1"
PREFIX="evidence/negative-f32-preserve-format-source-20261210/source-finalization-v1"
E=PUB/"payload"/PREFIX
RESTORER=B/"continuation-inputs/restore-negative-source-terminal-increment-v1.py"
CONTROLLER=B/"continuation-inputs/install-and-qualify-negative-f32-source-v1.py"
PINS={
"report.json":"2c41f873eaf332df2bb24e37ba3fbeff3ab1b86582618bd19827cb26c8b35865",
"authoritative-raw-terminal-and-output-v1.json":"12261e32cef9ea4e3b6d6a9cbd262876919d648800f775f8907d286b6b789ff1",
"sealed/aggregate.hepta":"d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede",
"sealed/aggregate.source-proof.json":"d94b9b765a03ee2d1458e2ce5f7637f64033b46780a79292354146e89e048a04",
"sealed/source-inputs.json":"7c72f64940a575e247c0320f12f1de8973018806103fe1afe2e2f162e3893864",
"sealed/report.json":"c8abff9d10af5ac7fb96161766251f4b893a4a9589c64ca140ee95c66221ff68",
"compiler-preflight/report.json":"26812a44a5a831bfc1a5111f0b71ee6b1b21763c8000a69c6ff5025196fb87bf",
"source-controls/report.json":"c1899574a58a5b521a6ec70411a09aeec641db405c7cdfa07bb374b3b1636ee7"}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(p,pin=None):
 p=Path(p);s=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 assert key(s)==key(t) and len(b)==s.st_size
 if pin is not None:assert sha(b)==pin,(str(p),"pin")
 return b,stat.S_IMODE(s.st_mode)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644)
def dump(p,obj):save(p,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 assert not PUB.exists();start=time.time();inputs={}
 for name,pin in PINS.items():inputs["production-source-preflight-v1/"+name]=(O/name,*read(O/name,pin))
 pipeline=json.loads(inputs["production-source-preflight-v1/report.json"][1])
 assert pipeline["status"]=="PASS_NEGATIVE_SOURCE_CONTROLS_ALL_COMPILER_UNITS_AND_WHOLE800_ONLY"
 assert all(pipeline[k] is False for k in ["cold_started","linker_executed","native_executed","numerical_qualification_transferred"])
 assert len(pipeline["processes"])==3
 for row,(name,budget) in zip(pipeline["processes"],[("source-controls",1800),("all-original-physical-compiler-units",3600),("whole-source-seal-to-canonical800",7200)]):
  assert row["name"]==name and row["exit_code"]==0 and row["timed_out"]is False and row["timeout_seconds"]==budget and row["stdout_EOF"]is True and row["stderr_EOF"]is True
  for ext in ["stdout","stderr"]:
   p=O/"logs"/(name+"."+ext);b,m=read(p,row[ext+"_sha256"]);assert len(b)==row[ext+"_bytes"]
   inputs["production-source-preflight-v1/logs/"+p.name]=(p,b,m)
  p=O/"logs"/(name+".process.json");b,m=read(p);assert json.loads(b)==row
  inputs["production-source-preflight-v1/logs/"+p.name]=(p,b,m)
 for name in ["production-manifest.json","installation.json"]:
  p=O/name;b,m=read(p)
  if name=="production-manifest.json":assert sha(b)==pipeline["production_manifest_sha256"]
  inputs["production-source-preflight-v1/"+name]=(p,b,m)
 for name,pin in [("project.py","dfb2f83ec3896242e62e7d60ce2d69e2d9dfdfd0ef9936ef929fda8e508b5d20"),("source-contract.json","650a97ae677f8e8a826931e660c4622fdb379b4b6a77965a2f20495b051c3c27")]:
  p=T/name;inputs["production/"+name]=(p,*read(p,pin))
 inputs["controller/"+CONTROLLER.name]=(CONTROLLER,*read(CONTROLLER,"87c8266ee6f944d5c2c422992caf373e6520ab80b33e029020d862dfaa1f259e"))
 sealed=json.loads(inputs["production-source-preflight-v1/sealed/report.json"][1])
 assert sealed["complete_source_files"]==1528 and sealed["functions"]==1221 and sealed["whole_actual_to_original800_source_chain_verified"]is True
 authority=json.loads(inputs["production-source-preflight-v1/authoritative-raw-terminal-and-output-v1.json"][1])
 assert authority["job_id"]=="1a26541a28c-10ced-93aa"
 terminal=json.loads(next(c["text"] for c in authority["status"]["content"] if c["type"]=="text"))
 assert terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True
 assert terminal["log_bytes"]["stdout"]["stored"]==9194 and terminal["log_bytes"]["stderr"]["stored"]==0
 review_path=D/"non-f32-admission-source-review-v1.json"
 review_raw,review_mode=read(review_path,"9442a8d07ad42e4b39c7b5634f5cd7978d3c0ee1402c5657faa2f5a02e76cfcc")
 review=json.loads(review_raw);assert len(review["complete_inputs"])==13
 inputs["non-f32-static-review/report.json"]=(review_path,review_raw,review_mode)
 aggregate=inputs["production-source-preflight-v1/sealed/aggregate.hepta"][1]
 for row in review["complete_inputs"]:
  p=Path(row["path"]);b,m=read(p,row["sha256"]);assert len(b)==row["bytes"] and aggregate.count(b)==1
  inputs["non-f32-static-review/"+p.parent.name+"/"+p.name]=(p,b,m)
 E.mkdir(parents=True)
 restorer_raw,_=read(RESTORER,"11ed73aedf7ae2e534998fe08361c43adbbe82613a5b3357ee2baf9db5cf1593");compile(restorer_raw,str(RESTORER),"exec")
 save(E/"restore.py",restorer_raw);save(E/"packager.py",read(Path(__file__).resolve())[0])
 members=[]
 for name,(path,b,mode) in sorted(inputs.items()):
  assert mode&0o7000==0
  members.append(dict(archive_path=name,original_path=str(path),bytes=len(b),sha256=sha(b),mode=format(mode,"04o")))
 catalog=dict(schema="heptatorch.negative-source-terminal-members.v1",members=members,member_count=len(members),original_bytes=sum(r["bytes"] for r in members),physical_source_snapshot_included=False,source_inputs_manifest_members=1528)
 dump(E/"original-members.json",catalog)
 archive=PUB/"source-terminal-records.tar.xz"
 with tarfile.open(archive,"x:xz",format=tarfile.PAX_FORMAT,preset=6) as tar:
  for name,(_,b,mode) in sorted(inputs.items()):
   ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=mode;ti.uid=ti.gid=0;ti.uname=ti.gname="";ti.mtime=0
   tar.addfile(ti,io.BytesIO(b))
 archive_raw,_=read(archive);parts=[]
 for i,off in enumerate(range(0,len(archive_raw),9000000)):
  b=archive_raw[off:off+9000000];name="archive/source-terminal-records.tar.xz.part-"+str(i).zfill(4)
  save(E/name,b);parts.append(dict(path=name,bytes=len(b),sha256=sha(b),git_blob_sha1=git(b)))
 index=dict(schema="heptatorch.negative-source-terminal-archive.v1",archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),catalog_sha256=sha(read(E/"original-members.json")[0]),restorer_sha256=sha(restorer_raw),parts=parts,member_count=len(members))
 dump(E/"archive/index.json",index)
 restore_out=PUB/"roundtrip"
 cp=subprocess.run([sys.executable,"-I","-S","-B",str(E/"restore.py"),"--evidence",str(E),"--output",str(restore_out)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
 save(PUB/"restore.stdout",cp.stdout);save(PUB/"restore.stderr",cp.stderr)
 assert cp.returncode==0 and not cp.stderr,(cp.returncode,cp.stderr.decode(errors="replace"))
 restore_report=json.loads(cp.stdout);assert restore_report["files"]==len(members)
 for name,(path,b,mode) in inputs.items():
  restored,rm=read(restore_out/name);current,cm=read(path);assert restored==current==b and rm==cm==mode
 roundtrip=dict(status="PASS_ALL_ORIGINAL_TERMINAL_RECORD_BYTES_MODES_AND_ARCHIVE_MEMBERS",member_count=len(members),original_bytes=catalog["original_bytes"],archive_sha256=index["archive_sha256"],all_original_inputs_unchanged=True,all_restored_bytes_and_modes_equal=True,regular_single_link=True,restore_result=restore_report,restore_stdout_sha256=sha(cp.stdout),restore_stderr_sha256=sha(cp.stderr),restore_exit_code=cp.returncode)
 dump(E/"roundtrip-verification.json",roundtrip)
 scope=dict(status="SOURCE_ONLY_ACTUAL_PASS_NO_NATIVE",job_id=authority["job_id"],source_sha256=sealed["source_sha256"],project_sha256=sealed["project_sha256"],source_contract_sha256=sealed["source_contract_sha256"],functions=1221,physical_compiler_units=24,complete_source_inputs_verified_by_original_run=1528,canonical800_sha256=sealed["canonical800_sha256"],native_executed=False,linker_executed=False,cold_started=False,physical1528_source_snapshot_included=False,source_inputs_manifest_included=True,complete_source_proof_included=True,complete_three_stage_stdout_stderr_included=True,old_checkpoint_package_unchanged=True,non_f32_complete_body_files=13,non_f32_review_static_only=True)
 dump(E/"source-finalization.json",scope)
 for dst,src in [("pipeline-report.json","report.json"),("sealed-report.json","sealed/report.json"),("actual-93aa-authority.json","authoritative-raw-terminal-and-output-v1.json")]:
  save(E/dst,inputs["production-source-preflight-v1/"+src][1])
 save(E/"non-f32-static-review.json",review_raw)
 readme="""# Neg F32 actual SOURCE completion

This is a separate completion increment for the frozen Neg source component. It leaves the earlier 50-file checkpoint publication unchanged.

Original job 1a26541a28c-10ced-93aa completed with exit code 0, complete durable logs, 9,194 stdout bytes and zero stderr bytes. Its three original stages passed: source controls (18 complete-source variants / 36 production refusals plus 18 framework corruption refusals); all 24 original physical compiler units; and the complete 1,528-input source chain back to the canonical original 800 source.

The standalone candidate d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede contains 1,221 functions. It changes three parent bodies and adds four functions. This increment executes no compiler, linker, cold build, Torch reference or native numerical suite. It transfers no qualification to another candidate. The separate ea34 / 1,251-function integer-HIA model and bounded wire142 prototype are not standalone native results.

## Complete original records

The archive contains the complete pipeline report and original 93aa authority; sealed aggregate.hepta, aggregate.source-proof.json, source-inputs.json and report.json; all three complete stdout, stderr and process receipts; the full compiler and source-control reports; installation/production manifests; and the exact project, contract and original execution controller. Original file bytes and POSIX modes are preserved. No proof or log is truncated, including the multi-megabyte source proof.

The static non-F32 admission review and all 13 complete referenced HIA bodies are also included. Each exact body occurs once in the sealed standalone aggregate. In particular, all five v3 bodies are retained: wide_neg_tensor, half_neg_tensor, typed_descriptor, scalar_previous_typed_descriptor and dtype_backward_admit. This is a source-domain argument, not all-dtype numerical or resource qualification.

source-inputs.json records the original verified inventory. This small increment does not contain physical snapshots of all 1,528 source inputs. Their physical files are not copied or claimed to be present here. original-members.json lists the exact, smaller included record set.

## Restore

Run python3 restore.py --evidence /absolute/path/to/this/directory --output /absolute/new/output.

The output must not exist. The restorer verifies every part and the whole archive, its own source and the catalog, exact member names/types/counts, complete bytes and modes. It rejects symlinks, hard links, traversal, extra or missing members, and output overwrite. Restored files are independent regular single-link files.

roundtrip-verification.json records actual complete restoration and a second byte/mode comparison against every frozen original input. All complete originals remain at their original paths. Archive, payload and original evidence are separate from the expendable recovery directory.
"""
 save(E/"README.md",readme.encode())
 package_report=dict(status="PASS_COMPLETE_NEG_SOURCE_TERMINAL_INCREMENT_AND_FULL_RESTORE_ONLY",source_job=authority["job_id"],source_sha256=sealed["source_sha256"],members=len(members),original_bytes=catalog["original_bytes"],complete_source_proof_bytes=len(inputs["production-source-preflight-v1/sealed/aggregate.source-proof.json"][1]),archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),parts=len(parts),roundtrip_sha256=sha(read(E/"roundtrip-verification.json")[0]),native_executed=False,cold_started=False,physical1528_source_snapshot_included=False,non_f32_complete_body_files=13,seconds=time.time()-start)
 dump(E/"package-report.json",package_report)
 files=[];entries=[];blobs=[]
 for p in sorted((PUB/"payload").rglob("*")):
  if not p.is_file():continue
  b,_=read(p);rel=str(p.relative_to(PUB/"payload"));row=dict(path=rel,source=str(p),mode="100644",bytes=len(b),sha256=sha(b),git_blob_sha1=git(b));files.append(row)
  if ".tar.xz.part-" in p.name or len(b)>60000:
   entries.append(dict(path=rel,mode="100644",type="blob",sha=row["git_blob_sha1"]));blobs.append(dict(ordinal=len(blobs),**row))
  else:entries.append(dict(path=rel,mode="100644",type="blob",content=b.decode("utf-8")))
 manifest=dict(schema="heptatorch.complete-publication-manifest.v1",files=files,scope=scope,exact_payload_files=len(files))
 dump(PUB/"manifest.json",manifest);dump(PUB/"tree-entries.json",entries);dump(PUB/"blob-entries.json",blobs);dump(PUB/"report.json",package_report)
 raw=read(PUB/"tree-entries.json")[0];transport=PUB/"metadata-transport";transport.mkdir();chunks=[]
 for i,off in enumerate(range(0,len(raw),45000)):
  b=raw[off:off+45000];enc=base64.b64encode(b);name="chunk-"+str(i).zfill(4)+".txt";save(transport/name,enc)
  chunks.append(dict(path=str(transport/name),offset=off,raw_bytes=len(b),raw_sha256=sha(b),base64_bytes=len(enc),base64_sha256=sha(enc)))
 dump(transport/"index.json",dict(source=str(PUB/"tree-entries.json"),bytes=len(raw),sha256=sha(raw),chunks=chunks))
 for _,(path,b,mode) in inputs.items():current,cm=read(path);assert current==b and cm==mode
 print(json.dumps(dict(**package_report,payload_files=len(files),binary_files=len(blobs),manifest_sha256=sha(read(PUB/"manifest.json")[0]),tree_entries_sha256=sha(read(PUB/"tree-entries.json")[0]),blob_entries_sha256=sha(read(PUB/"blob-entries.json")[0]),metadata_index_sha256=sha(read(transport/"index.json")[0])),sort_keys=True),flush=True)
if __name__=="__main__":main()
