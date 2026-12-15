"""Archive complete current2019 Unary1552, explicit eleven-pair reference, and every retained prior failure."""
import contextlib,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path
PUB=Path("/data/heptatorch-1b03-half-unary1552-complete-publication-v1")
SRC=Path("/data/heptatorch-1b03-half-unary-current2019-src-v4")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
RUNS={name:Path("/data/heptatorch-1b03-"+name.replace("_","-")+"-current2019-run-v2")
      for name in("half_neg","wide_neg","typed_relu")}
REPORTS={"half_neg":"f481c43691d3d75d73c2de6c32d21fb48bbd405264ed4b1c0d10c575806b098f",
 "wide_neg":"f7b480f55628697a200ec749de9e0bc2ac88430941c3aaf54cd48ba70848e70a",
 "typed_relu":"3b4d2b5cbaf034ffc308a01f97b14cf69eaa25ac673c2ebd865c5635335c9e33"}
JOBS={"half_neg":"1a27bb8afd6-10ced-1e9c5","wide_neg":"1a27bb8c92e-10ced-1e9c6","typed_relu":"1a27bb8e3ca-10ced-1e9c9"}
COUNTS={"half_neg":371,"wide_neg":405,"typed_relu":776}
EXTRA=Path("/data/heptatorch-1b03-half-unary-control-reference-run-v2")
REF_SOURCE=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
HISTORY=[Path("/data/heptatorch-1b03-half-unary-current2019-src-v"+str(v))for v in(1,2,3)]
HISTORY += [Path("/data/heptatorch-1b03-"+f+"-current2019-run-v1")for f in("half-neg","wide-neg","typed-relu")]
HISTORY += [Path("/data/heptatorch-1b03-half-unary-control-reference-run-v1")]
HISTORY_JOBS={"half_neg_v1":"1a27b7930ed-10ced-1e818","wide_neg_v1":"1a27b794c9d-10ced-1e81a",
 "typed_relu_v1":"1a27b7964ad-10ced-1e81b","missing_original_stage_v2":"1a27ba1402e-10ced-1e934",
 "missing_provenance_reference_v3":"1a27bae86d6-10ced-1e96d"}
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(p):
 s=Path(p).lstat();return(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,pin=None):
 p=Path(p);before=identity(p);need(stat.S_ISREG(before[2])and not p.is_symlink(),"ordinary file")
 raw=p.read_bytes();need(identity(p)==before and(pin is None or sha(raw)==pin),"stable exact input "+str(p));return raw
def hash_file(p):
 a=identity(p)
 with Path(p).open("rb")as f:value=hashlib.file_digest(f,"sha256").hexdigest()
 need(identity(p)==a,"stable whole large input");return value
def pin(p):return dict(bytes=Path(p).stat().st_size,sha256=hash_file(p))
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(read(p)==b,"whole written evidence")
def dump(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
P=json.load(sys.stdin)
need(set(P)=={"self_source","packer","reader","authorities","history_authorities","source_authority","reference_authority","original_driver","driver_inverse"}and set(P["authorities"])==set(RUNS),"exact archival input")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated archive")
need(not PUB.exists(),"fresh publication namespace");PUB.mkdir();source=PUB/"source";source.mkdir()
write(source/"driver.py",P["self_source"].encode())
for name,key,pin_sha in(("archive_evidence.py","packer","6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598"),
 ("archive_readback.py","reader","8f14de7c1d0b79a21afb6560c26fb7f2e3f8fa9b0bb39644ded8a8f6d6b151ed")):
 raw=P[key].encode();need(sha(raw)==pin_sha,"unchanged fully reviewed archive tool");write(source/name,raw)
write(source/"original-driver.py",P["original_driver"].encode())
need(sha(P["original_driver"].encode())=="0785115e447d24f9b44f0ca3ef88549a8ed85a6b3aa694056451f37e1c14cfa8","whole prior successful archive driver")
restored=P["self_source"]
for before_text,after_text in reversed(P["driver_inverse"]["substitutions"]):
 need(restored.count(after_text)==1,"unambiguous entire archive driver inverse")
 restored=restored.replace(after_text,before_text)
need(restored==P["original_driver"],"entire prior archive driver restored")
dump(source/"archive-driver-inverse.json",P["driver_inverse"])
def authority_check(authority,job_id,state,code):
 status=authority["status"];streams=authority["streams"]
 need(status["job_id"]==streams["job_id"]==job_id and status["state"]==state and status["exit_code"]==code
  and status["output_complete"]and status["output_durable"]and not status["timed_out"],"exact completed prior/new authority")
 for channel in("stdout","stderr"):
  row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]and row["next_offset"]==row["size"]==len(raw)
   and raw==row["text"].encode()and status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]==len(raw)
   and not status["log_truncated"][channel]and status["log_synced"][channel],"complete authority stream without truncation")
need(set(P["history_authorities"])==set(HISTORY_JOBS),"all five retained failed authorities")
for name,job_id in HISTORY_JOBS.items():
 authority_check(P["history_authorities"][name],job_id,"failed",1)
 dump(source/("prior-"+name+"-authority.json"),P["history_authorities"][name])
for name,key,job_id in(("stage","source_authority","1a27bb4792a-10ced-1e99f"),("reference11","reference_authority","1a27bb6151c-10ced-1e9af")):
 authority_check(P[key],job_id,"succeeded",0);dump(source/(name+"-authority.json"),P[key])
extra=json.loads(read(EXTRA/"report.json","45a08eefb8dfe749b4d7f35f3cabd47c4415421762c18f4748424dba94b09d5d"))
need(extra["status"]=="PASS_COMPLETE_PRIVATE_UNARY11_REFERENCE"and not extra["failures"]
 and extra["complete_private_before_after_equal"]and extra["sources_before"]==extra["sources_after"],"actual full eleven-pair custody")
for path in HISTORY:
 need(path.is_dir()and not path.is_symlink(),"every explicit prior source/run preserved")
for family in("half-neg","wide-neg","typed-relu"):
 previous=json.loads(read(Path("/data/heptatorch-1b03-"+family+"-current2019-run-v1")/"driver-report.json"))
 need(previous["status"]=="FAIL"and previous["failures"],"old failed native qualification remains failed")
prior_reference=json.loads(read(HISTORY[-1]/"report.json"))
need(prior_reference["status"]=="FAIL"and prior_reference["failures"],"missing-provenance reference failure unchanged")
summary={};all_gates=[]
for family,path in RUNS.items():
 authority=P["authorities"][family];status=authority["status"];streams=authority["streams"]
 need(status["job_id"]==streams["job_id"]==JOBS[family]and status["state"]=="succeeded"and status["exit_code"]==0
  and status["output_complete"]and status["output_durable"]and not status["timed_out"],"actual original complete job authority")
 for channel in("stdout","stderr"):
  row=streams[channel];need(row["offset"]==0 and row["eof"]and row["next_offset"]==row["size"]==len(bytes.fromhex(row["bytes_hex"])),
   "whole authoritative stream")
  need(bytes.fromhex(row["bytes_hex"])==row["text"].encode()and
    status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]==row["size"]and
    not status["log_truncated"][channel]and status["log_synced"][channel],"full authoritative bytes")
 need(not streams["stderr"]["text"],"zero actual driver stderr")
 report=json.loads(read(path/"driver-report.json",REPORTS[family]))
 need(report["status"]=="PASS_COMPLETE_ORIGINAL_"+family.upper()+"_COMMON2019"and not report["failures"]
  and report["complete_private_before_after_equal"]and report["complete_build_before_after_equal"]
  and report["source_before"]==report["source_after"],"complete original numerical, Owner and custody result")
 gate=report["gate"];need(gate["cases"]==gate["native_sessions"]==COUNTS[family]and gate["physical_replay"],"complete original population")
 need(json.loads(streams["stdout"]["text"].splitlines()[-1])["gate"]==gate,"authority output binds exact original gate")
 pure=json.loads(read(path/"independent-physical-qualification.json"))
 need(pure["qualification"]==gate and pure["source_domain"]==report["actual_observed_source_domain"],
  "independent full original replay and correct role-offset scan")
 dump(source/(family+"-authority.json"),authority)
 proof=json.loads(read(path/"current-numerical-control-successors.json"))
 need(proof==report["explicit_numerical_control_successors"]and proof["explicit_new_numerical_successors"]=={"half_neg":10,"wide_neg":1,"typed_relu":11}[family]
  and proof["reference_sha256"]==extra["reference"]["report_sha256"]
  and proof["reference_process_sha256"]==extra["reference"]["process_sha256"],"all22 explicit original control positions and same actual eleven-pair reference")
 need(report["original_native_budget_seconds"]==1200 and report["original_main_qualify_Observer_AST_unchanged"]
  and report["original_main_numerical_Owner_OOM_FE_lifetime_predicates_unchanged"]
  and report["old_refusal_predicate_scope_explicitly_changed_at22_positions"],"unaltered original numerical, lifecycle and resource gates; explicit control extension")
 summary[family]=dict(driver_report=pin(path/"driver-report.json"),gate=gate,source_domain=pure["source_domain"],additional_control_successors=proof)
 all_gates.append(gate)
read(SRC/"source-stage.json","dd191727d9a102c07bc918c032ac2166b723d2b2d681652d1da86874bc4a3421")
read(BUILD/"runtime.hepta","0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
read(BUILD/"heptatorch","babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c")
read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
selections=[SRC,*RUNS.values(),REFERENCE,REF_SOURCE,EXTRA,*HISTORY,BUILD,MANIFEST,*sorted(source.iterdir())]
def census():
 result={}
 for root in selections:
  paths=sorted(root.rglob("*"))if root.is_dir()else[root]
  for p in paths:
   if p.is_dir():continue
   row=identity(p);need(stat.S_ISREG(row[2])and p.stat().st_nlink==1 and not p.is_symlink(),"ordinary selected raw evidence")
   need(str(p)not in result,"non-overlapping exact selected files")
   result[str(p)]=row
 return result
before=census();raw_bytes=sum(v[3]for v in before.values())
fs=os.statvfs(PUB);available=fs.f_bavail*fs.f_frsize
peak=raw_bytes*2+len(before)*16384+64*(1<<20)
need(available>=10*(1<<30)+peak,"10GiB reserve plus complete tar/compression peak")
dump(PUB/"capacity-before.json",dict(available_bytes=available,source_files=len(before),
 raw_file_bytes=raw_bytes,reserved_bytes=10*(1<<30),conservative_additional_peak_bytes=peak))
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
packer=module(source/"archive_evidence.py","unchanged_linear_evidence_packer")
roots={"data":Path("/data"),"home":Path("/home/qian-qi")}
includes=[]
for path in selections:
 label="data"if path.is_relative_to(roots["data"])else"home"
 includes.append(label+"/"+str(path.relative_to(roots[label])))
manifest=packer.pack(PUB/"uncompressed",roots,includes)
need(not manifest["missing_inputs"],"all required source and raw included")
reader=module(source/"archive_readback.py","unchanged_full_archive_member_reader")
original_argv=sys.argv[:];capture=io.StringIO()
try:
 sys.argv=[str(source/"archive_readback.py"),"--directory",str(PUB/"uncompressed")]
 with contextlib.redirect_stdout(capture):need(reader.main()==0,"original complete archive member readback")
finally:sys.argv[:]=original_argv
write(PUB/"archive-reader.stdout",capture.getvalue().encode())
readback=json.loads(read(PUB/"uncompressed/archive-readback.json"))
need(readback["files"]==len(before)and readback["file_bytes_read"]==raw_bytes and not readback["missing_inputs"],
 "complete selected file population, byte total and all members")
archive=PUB/"complete.tar.xz";tar=PUB/"uncompressed/native-evidence.tar"
with tar.open("rb")as src,lzma.open(archive,"xb",preset=6)as dst:
 for block in iter(lambda:src.read(1<<20),b""):dst.write(block)
decompressed=hashlib.sha256();size=0
with lzma.open(archive,"rb")as f:
 for block in iter(lambda:f.read(1<<20),b""):decompressed.update(block);size+=len(block)
need(size==manifest["archive"]["size"]and decompressed.hexdigest()==manifest["archive"]["sha256"],
 "entire compressed archive decodes to the complete fully verified original tar bytes")
write(PUB/"files.json",read(PUB/"uncompressed/manifest.json"))
need(census()==before,"all original selected physical identities and file census remain unchanged")
member_files={x["path"]:x for x in manifest["members"]if x["kind"]=="file"}
need(len(member_files)==len(before),"one exact manifest entry per original file")
for path,row in before.items():
 p=Path(path);label="data"if p.is_relative_to(roots["data"])else"home"
 name=label+"/"+str(p.relative_to(roots[label]))
 need(name in member_files and hash_file(path)==member_files[name]["sha256"],
      "each original whole source/raw file remains byte-identical")
# The packer uses a linear selection index. Avoid reintroducing pairwise
# source matching in archive selection; every exact file is bound above.
receipt=dict(schema="heptatorch.half-unary1552.complete-archive.v1",status="PASS_COMPLETE_RAW_ARCHIVE",
 archive=pin(archive),files_manifest=pin(PUB/"files.json"),uncompressed_archive=manifest["archive"],
 complete_tar_members=readback["members"],complete_original_files=len(before),complete_original_bytes=raw_bytes,
 every_member_name_mode_bytes_and_original_metadata_verified=True,
 complete_compressed_to_verified_tar_sha256_equal=True,all_original_input_bytes_and_identities_unchanged=True,
 missing_inputs=[],original_cases=sum(COUNTS.values()),native_qualification_inferred_from_transport=False)
dump(PUB/"archive-receipt.json",receipt)
qualification=dict(schema="heptatorch.common2019.original-half-unary1552.complete.v1",
 status="PASS_COMPLETE_ORIGINAL_THREE_GROUPS",groups=summary,original_cases=sum(COUNTS.values()),
 frames=sum(g["frames"]for g in all_gates),assertions=sum(g["assertions"]for g in all_gates),
 bitwise_elements=sum(g["bitwise_elements"]for g in all_gates),Owner_snapshots=sum(g["owner_snapshots"]for g in all_gates),
 all_original_native_and_both_original_pure_gates_pass=True,current_source2019_and117_and_private17482_unchanged=True,
 same_complete_original4066_reference_included=True,complete_actual_additional_reference_pairs=11,explicit_original_successor_control_positions=22,
 all_five_original_failed_authorities_and_complete_prior_raw_included=True,archive=receipt,raw_remote_published=False,
 independent_CI_qualified=False,full_PyTorch_rewrite_complete=False)
dump(PUB/"qualification-summary.json",qualification)
print(json.dumps(dict(status=receipt["status"],original_cases=1552,files=len(before),raw_bytes=raw_bytes,
 members=readback["members"],archive=receipt["archive"],manifest=receipt["files_manifest"],
 receipt=pin(PUB/"archive-receipt.json"),summary=pin(PUB/"qualification-summary.json")),sort_keys=True),flush=True)
