#!/usr/bin/env python3
"""Archive complete9794 completion documents and every original compiler artifact."""
import hashlib,importlib.util,io,json,lzma,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
D=T/"softmax_exact1247_source_protocol_bridge_v2"
SOURCE=B/"softmax-exact1247-source-v2/recovery-v1"
BRIDGE=B/"exact1247-source-proof-bridge-seal-v2"
P=B/"publication-exact1247-recovery-bridge-complete-v1"
RESTORER=B/"continuation-inputs/restore-exact1247-bridge-complete-documents-v1.py"
RESTORER_SHA="f4cc3297aa7563dab21ea2598c39c13cbe9facf6714785480d591d39b5775807"
PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
COMPLETION="06f944e54a409f545d0780fd934cd49e3ceb4be99b600ba36255bf10eedef1f9"
PY=B/"native-activation-oracle-v1/python-base/bin/python3.12"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,msg):
 if not ok:raise AssertionError("actual9794 document package: "+msg)
def read(path,pin=None):
 path=Path(path);s=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1,"complete regular original "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda a:(a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)
 need(key(s)==key(z)and len(raw)==s.st_size and(pin is None or sha(raw)==pin),"unchanged entire original "+str(path));return raw
def put(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw and stat.S_IMODE(path.stat().st_mode)==mode,"complete fresh file")
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure interpreter")
 p_raw=read(D/"project.py",PROJECT);read(D/"source-contract.json",CONTRACT)
 sp=importlib.util.spec_from_file_location("actual9794_package_source_admission",D/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p
 exec(compile(p_raw,str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 observed=p.completion(p.local_inputs());complete=json.loads(read(D/"source-completion.json",COMPLETION))
 need(len(complete["documents"])==20 and observed["report"]["complete_source_files"]==1548 and observed["report"]["compiler_units"]==25,"actual20 completed documents/1548 source census/25 units")
 need(not P.exists(),"fresh package directory");P.mkdir(parents=True)
 raw_by_path={};rows={}
 def add(path,pin=None,role=None):
  path=Path(path);raw=read(path,pin);relative=path.relative_to(B).as_posix();key=str(path)
  if key in rows:
   need(raw_by_path[key]==raw,"one immutable whole original");rows[key]["roles"].append(role);return
  raw_by_path[key]=raw;rows[key]=dict(original_path=key,archive_member="original/"+relative,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=stat.S_IMODE(path.stat().st_mode),roles=[role])
 for role,r in complete["documents"].items():
  add(Path(r["path"]),r["sha256"],"actual9794-completion/"+role);need(len(raw_by_path[r["path"]])==r["bytes"],"complete original document length")
 compiler_root=SOURCE/"compiler-preflight";compiler_files=[]
 for path in sorted(compiler_root.rglob("*")):
  s=path.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  need(stat.S_ISREG(s.st_mode)and not stat.S_ISLNK(s.st_mode),"entire compiler regular census")
  add(path,role="actual25-compiler/"+path.relative_to(compiler_root).as_posix());compiler_files.append(path)
 need(len(compiler_files)==135,"entire actual completed compiler directory")
 compiler=json.loads(raw_by_path[str(compiler_root/"report.json")])
 need(len(compiler["processes"])==compiler["units"]==25,"complete25 original compiler processes")
 for proc in compiler["processes"]:
  n=proc["name"];src=read(compiler_root/"objects"/(n+".hepta"),proc["input_sha256"])
  stdout=read(compiler_root/"objects"/(n+".o"),proc["stdout_sha256"]);stderr=read(compiler_root/"objects"/(n+".stderr"),proc["stderr_sha256"])
  need(len(src)==proc["input_bytes"]and len(stdout)==proc["stdout_bytes"]and len(stderr)==proc["stderr_bytes"]==0 and proc["exit_code"]==0 and proc["stdout_EOF"]is proc["stderr_EOF"]is True,"all25 actual full input/stdout/stderr streams")
  need(json.loads(read(compiler_root/"objects"/(n+".process.json")))==proc,"whole original compiler receipt")
 contract=json.loads(read(D/"source-contract.json",CONTRACT))
 for name,pin in contract["local_inputs"].items():add(D/name,pin,"complete-fixed-bridge-source")
 add(D/"source-contract.json",CONTRACT,"actual-new-bridge-contract")
 for name,pin in {
  "declarations-report.json":"b788b9158dd70fe6c8d80153f940cec96bfdca4ee6c99857bc67b2e7f88241c4",
  "report.json":"95d64027d6a3f8ffbbdd1d8cf73994a0f7f448e8003de7cd3a7ace4a0fe12250",
  "adapter-controls-report.json":"970a4c40cd645baf344405adba2ad00726e3e52a71e328b0c6d28cb3d41d8bd5",
  "original-source-proof.json":"fddf3ab20a6e15ddb9c5447aecbfa5fd420cffb237c52755a4e00cfa4e69e5af",
  "actual-adapted-proof.json":"d2bcab7447fa929c1e5ddb6ea2396b3190d6044260e13b6f83531be5c286f768",
  "actual-terminal-and-output.json":"66616e69cdb4237caa2be086065a381ee55cf5d7fb6d838d2d8c58a583f844b0"}.items():add(BRIDGE/name,pin,"actual-bridge-completion-and-original51-controls")
 add(B/"continuation-inputs/check-exact1247-recovery-bridge-actual9794-v2.py","321ea0b616c23a88f19451b915d9dd26b8bef5c79392c20cc2da49f983be12ec","actual-bridge-controls-controller")
 add(T/"softmax_exact_f32_v2/project.py","0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e","fixed-math-producer")
 add(T/"softmax_exact_f32_v2/source-contract.json","44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9","fixed-math-contract")
 records=[rows[k]for k in sorted(rows)]
 catalog=dict(schema="heptatorch.actual9794-bridge.complete-original-documents.v1",
  original_files=len(records),original_bytes=sum(r["bytes"]for r in records),
  source_sha256=p.SOURCE,functions=1247,math_project_sha256=p.PROJECT,math_contract_sha256=p.CONTRACT,
  bridge_project_sha256=PROJECT,bridge_contract_sha256=CONTRACT,completion_sha256=COMPLETION,
  actual_source_job="1a2658f0f51-10ced-9794",original_source_completion_documents=20,
  compiler_directory_files=135,physical_compiler_units=25,source_input_manifest_entries=1548,
  full1548_physical_source_inputs_copied=False,all_complete_manifest_and_proof_bytes_preserved=True,
  native_execution_performed=False,files=records)
 catalog_raw=enc(catalog);put(P/"originals-manifest.json",catalog_raw)
 archive=P/"complete-original-documents.tar.xz"
 with lzma.open(archive,"xb",preset=6)as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   def member(name,raw,mode):
    item=tarfile.TarInfo(name);item.type=tarfile.REGTYPE;item.size=len(raw);item.mode=mode;item.uid=item.gid=0;item.uname=item.gname="";item.mtime=0
    tar.addfile(item,io.BytesIO(raw))
   member("CATALOG.json",catalog_raw,0o600)
   for r in records:member(r["archive_member"],raw_by_path[r["original_path"]],r["mode"])
 archive.chmod(0o600);archive_raw=read(archive);parts=[]
 for index,start in enumerate(range(0,len(archive_raw),9000000)):
  raw=archive_raw[start:start+9000000];name="parts/complete-original-documents.tar.xz.part"+str(index).zfill(4);put(P/name,raw)
  parts.append(dict(index=index,name=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 index=dict(schema="heptatorch.actual9794.complete-document-archive-parts.v1",
  archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),part_count=len(parts),parts=parts)
 index_raw=enc(index);put(P/"parts-index.json",index_raw)
 restore_raw=read(RESTORER,RESTORER_SHA);put(P/"restore.py",restore_raw)
 argv=[str(PY),"-I","-S","-B",str(P/"restore.py"),
  "--manifest",str(P/"originals-manifest.json"),"--expected-manifest-sha256",sha(catalog_raw),
  "--archive",str(P/"roundtrip-assembled.tar.xz"),"--expected-archive-sha256",sha(archive_raw),
  "--parts-index",str(P/"parts-index.json"),"--expected-parts-index-sha256",sha(index_raw),
  "--output",str(P/"roundtrip"),"--report",str(P/"roundtrip-report.json")]
 start=time.monotonic()
 with(P/"restore.stdout").open("xb")as so,(P/"restore.stderr").open("xb")as se:
  completed=subprocess.run(argv,cwd=B,stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=600,check=False)
 stdout=read(P/"restore.stdout");stderr=read(P/"restore.stderr")
 process=dict(argv=argv,exit_code=completed.returncode,seconds=time.monotonic()-start,timeout_seconds=600,
  stdout_bytes=len(stdout),stderr_bytes=len(stderr),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_EOF=True,stderr_EOF=True)
 put(P/"restore.process.json",enc(process));need(completed.returncode==0 and not stderr,"actual complete fresh restore")
 restored=json.loads(read(P/"roundtrip-report.json"))
 need(restored["original_files"]==len(records)and restored["original_bytes"]==catalog["original_bytes"],"whole restore census")
 for r in records:
  original=read(Path(r["original_path"]),r["sha256"]);recovered=read(P/"roundtrip"/r["archive_member"],r["sha256"])
  need(original==recovered==raw_by_path[r["original_path"]] and stat.S_IMODE((P/"roundtrip"/r["archive_member"]).stat().st_mode)==r["mode"],"every complete recovered byte and mode re-compared to actual original")
 report=dict(status="PASS_ACTUAL9794_ALL20_COMPLETION_DOCUMENTS_ALL25_COMPILER_ARTIFACTS_AND_BRIDGE51_CONTROLS_FULL_RESTORE",
  original_files=len(records),original_bytes=catalog["original_bytes"],archive_members=len(records)+1,
  original_source_completion_documents=20,compiler_directory_files=135,physical_compiler_units=25,
  source_input_manifest_entries=1548,full1548_physical_source_inputs_copied=False,
  complete_proof_input_manifest_aggregate_canonical_and_all_logs_preserved=True,
  original_proof_controls=26,original_contract_controls=14,original_tuple_controls=11,
  source_sha256=p.SOURCE,functions=1247,bridge_project_sha256=PROJECT,bridge_contract_sha256=CONTRACT,
  completion_sha256=COMPLETION,manifest_sha256=sha(catalog_raw),archive_sha256=sha(archive_raw),archive_bytes=len(archive_raw),
  parts_index_sha256=sha(index_raw),roundtrip_report_sha256=sha(read(P/"roundtrip-report.json")),
  restore_process_sha256=sha(enc(process)),restorer_sha256=RESTORER_SHA,
  all_original_bytes_rechecked_after_restore=True,native_execution_performed=False,cold_execution_performed=False)
 put(P/"report.json",enc(report))
 evidence="tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2/evidence/actual9794-v1/"
 readme=("# Actual SOURCE 9794 and explicit compatibility bridge\n\n"
  "This increment preserves the actual successful SOURCE recovery 9794, the bridge declarations 9971, and the original 26 proof, 14 contract and 11 tuple controls from 998d. It does not claim native execution or transfer numerical qualification.\n\n"
  "The archive contains every one of the 20 documents named by the completed SOURCE manifest, the entire 135-file directory for the 25 actual compiler processes, both complete proof objects, all 20 bridge source/contract files and the actual control receipts. Every listed original is stored as a regular tar member with its full bytes and mode, restored into a fresh directory, and compared again with its unchanged original. The complete source-input manifest records 1,548 physical inputs; those 1,548 physical source files are not copied by this document archive.\n\n"
  "The archive is split into ordered parts of at most 9,000,000 bytes. The parts index binds their full SHA-256 and Git blob SHA-1 and the assembled archive. Run restore.py with the explicit expected manifest, parts-index and archive SHA-256 values. The restorer verifies every part, assembles the exact archive, rejects extra/duplicate/link/traversal members, and verifies every recovered byte and mode. CATALOG.json is the exact manifest embedded once in the archive.\n\n"
  "The two production additions are source-completion.json and source-contract.json. Earlier prepared bridge source files remain unchanged. The original 9428 unknown attempt and all preparation histories remain in their prior evidence packages; this increment accepts only the real successful recovery 9794.\n").encode()
 put(P/"README.md",readme);put(P/"packager.py",read(Path(__file__)))
 direct=[("tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2/"+name,D/name)for name in ["source-completion.json","source-contract.json"]]
 for name in ["README.md","report.json","restore.py","packager.py","originals-manifest.json","parts-index.json","roundtrip-report.json","restore.process.json","restore.stdout","restore.stderr"]:direct.append((evidence+name,P/name))
 for name in ["declarations-report.json","report.json","adapter-controls-report.json","actual-terminal-and-output.json"]:direct.append((evidence+"bridge/"+name,BRIDGE/name))
 for name in ["report.json","authoritative-terminal.json","authoritative-output.json"]:direct.append((evidence+"source9794/"+name,SOURCE/name))
 for part in parts:direct.append((evidence+part["name"],P/part["name"]))
 payload=[];inline=[];binary=[]
 for name,original in direct:
  raw=read(original);target=P/"files"/name;put(target,raw,0o644)
  row=dict(path=name,physical_path=str(target),original_path=str(original),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100644")
  payload.append(row)
  try:text=raw.decode("utf-8")
  except UnicodeDecodeError:text=None
  if text is not None and len(raw)<=55000:inline.append(dict(path=name,mode="100644",type="blob",content=text))
  else:binary.append(dict(path=name,mode="100644",type="blob",sha=git(raw),sha256=sha(raw),bytes=len(raw),physical_path=str(target)))
 entries=inline+[dict(path=r["path"],mode=r["mode"],type=r["type"],sha=r["sha"])for r in binary]
 need(len({r["path"]for r in payload})==len(payload)==len(entries),"unique complete publication paths")
 publication=dict(schema="heptatorch.actual9794-bridge.complete-document-publication.v1",
  status=report["status"],files=payload,file_count=len(payload),inline_entries=len(inline),binary_entries=len(binary),
  original_files=len(records),original_bytes=catalog["original_bytes"],archive_parts=len(parts),
  source_completion_documents=20,compiler_directory_files=135,physical_compiler_units=25,
  source_input_manifest_entries=1548,full1548_physical_source_inputs_copied=False,
  native_execution_performed=False,cold_execution_performed=False,source_sha256=p.SOURCE,
  bridge_project_sha256=PROJECT,bridge_contract_sha256=CONTRACT,completion_sha256=COMPLETION,
  originals_manifest_sha256=sha(catalog_raw),parts_index_sha256=sha(index_raw),roundtrip_report_sha256=report["roundtrip_report_sha256"])
 put(P/"publication-manifest.json",enc(publication));put(P/"tree-entries.json",enc(entries))
 put(P/"inline-entries.json",enc(inline));put(P/"binary-entries.json",enc(binary))
 chunks=[];batch=[]
 for entry in inline:
  if batch and len(enc(batch+[entry]))>50000:
   name="inline-parts/part-%04d.json"%len(chunks);data=enc(batch);put(P/name,data)
   chunks.append(dict(path=str(P/name),bytes=len(data),sha256=sha(data),entries=len(batch)));batch=[]
  batch.append(entry)
 if batch:
  name="inline-parts/part-%04d.json"%len(chunks);data=enc(batch);put(P/name,data)
  chunks.append(dict(path=str(P/name),bytes=len(data),sha256=sha(data),entries=len(batch)))
 put(P/"inline-parts/index.json",enc(dict(parts=chunks,total_entries=len(inline),inline_entries_sha256=sha(enc(inline)))))
 print(json.dumps(dict(report=report,publication_manifest_sha256=sha(enc(publication)),tree_entries_sha256=sha(enc(entries)),
  payload_files=len(payload),inline_files=len(inline),binary_files=binary,package=str(P)),sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as e:
  if P.exists()and not(P/"failure.json").exists():
   put(P/"failure.json",enc(dict(status="FAILED_PRESERVED_COMPLETE_DOCUMENT_PACKAGE",exception_type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),native_execution_performed=False,cold_execution_performed=False)))
  raise
