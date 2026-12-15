"""Archive every current2019 original Half arithmetic raw file and full shared reference."""
import contextlib,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path
PUB=Path("/data/heptatorch-1b03-half-math-complete-publication-v1")
SRC=Path("/data/heptatorch-1b03-half-math-current2019-src-v1")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
RUNS={name:Path("/data/heptatorch-1b03-"+name.replace("_","-")+"-current2019-run-v1")
      for name in("half_mul","half_addsub","half_div")}
REPORTS={"half_mul":"1cec030e7b1071caad49e52c4d022e09e395360e39dc51b31efbd3b1485b00b7",
 "half_addsub":"df5042a6bef0be63b6a58447d720e97aa279d848a3c9075122631b1b51ecbf25",
 "half_div":"7bac9e10445691437e2008e5caa2cd058babe459b78904544f50aa0fc60eb3d1"}
JOBS={"half_mul":"1a27b4798f4-10ced-1e677","half_addsub":"1a27b47e092-10ced-1e67a","half_div":"1a27b47fb21-10ced-1e67c"}
COUNTS={"half_mul":312,"half_addsub":1006,"half_div":1196}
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
need(set(P)=={"self_source","packer","reader","authorities"}and set(P["authorities"])==set(RUNS),"exact archival input")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated archive")
need(not PUB.exists(),"fresh publication namespace");PUB.mkdir();source=PUB/"source";source.mkdir()
write(source/"driver.py",P["self_source"].encode())
for name,key,pin_sha in(("archive_evidence.py","packer","6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598"),
 ("archive_readback.py","reader","8f14de7c1d0b79a21afb6560c26fb7f2e3f8fa9b0bb39644ded8a8f6d6b151ed")):
 raw=P[key].encode();need(sha(raw)==pin_sha,"unchanged fully reviewed archive tool");write(source/name,raw)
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
 summary[family]=dict(driver_report=pin(path/"driver-report.json"),gate=gate,source_domain=pure["source_domain"])
 all_gates.append(gate)
read(SRC/"source-stage.json","ec1593f0daff11b15620c9cccb77971c116d630e3042ec3dec543e0aa314967c")
read(BUILD/"runtime.hepta","0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
read(BUILD/"heptatorch","babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c")
read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
selections=[SRC,*RUNS.values(),REFERENCE,BUILD,MANIFEST,*sorted(source.iterdir())]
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
receipt=dict(schema="heptatorch.half-math.complete-archive.v1",status="PASS_COMPLETE_RAW_ARCHIVE",
 archive=pin(archive),files_manifest=pin(PUB/"files.json"),uncompressed_archive=manifest["archive"],
 complete_tar_members=readback["members"],complete_original_files=len(before),complete_original_bytes=raw_bytes,
 every_member_name_mode_bytes_and_original_metadata_verified=True,
 complete_compressed_to_verified_tar_sha256_equal=True,all_original_input_bytes_and_identities_unchanged=True,
 missing_inputs=[],original_cases=sum(COUNTS.values()),native_qualification_inferred_from_transport=False)
dump(PUB/"archive-receipt.json",receipt)
qualification=dict(schema="heptatorch.common2019.original-half-arithmetic2514.complete.v1",
 status="PASS_COMPLETE_ORIGINAL_THREE_GROUPS",groups=summary,original_cases=sum(COUNTS.values()),
 frames=sum(g["frames"]for g in all_gates),assertions=sum(g["assertions"]for g in all_gates),
 bitwise_elements=sum(g["bitwise_elements"]for g in all_gates),Owner_snapshots=sum(g["owner_snapshots"]for g in all_gates),
 all_original_native_and_both_original_pure_gates_pass=True,current_source2019_and117_and_private17482_unchanged=True,
 same_complete_original4066_reference_included=True,archive=receipt,raw_remote_published=False,
 independent_CI_qualified=False,full_PyTorch_rewrite_complete=False)
dump(PUB/"qualification-summary.json",qualification)
print(json.dumps(dict(status=receipt["status"],original_cases=2514,files=len(before),raw_bytes=raw_bytes,
 members=readback["members"],archive=receipt["archive"],manifest=receipt["files_manifest"],
 receipt=pin(PUB/"archive-receipt.json"),summary=pin(PUB/"qualification-summary.json")),sort_keys=True),flush=True)
