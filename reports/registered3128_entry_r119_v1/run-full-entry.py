#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,stat,sys,zipfile
R=Path("/tmp/heptatorch-root-registered3128-r118-v1");P=R/"repository";A=Path("/workspace/scratch/26f138161a0c/registered3128-r118-recovery")
B=Path("/tmp/heptatorch-root-unified3128-r117-v1/paired/native-first")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
proc=P/"tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
need(pin(proc.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original supervisor")
s=importlib.util.spec_from_file_location("registered3128_original_supervisor",proc);M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
log=R/"entry-process";log.mkdir()
argv=[sys.executable,"-I","-S","-B",str(P/"tools/current_runtime/rankn_current/build.py"),"--repo-root",str(P),"--profile","unified3128","--compiler",str(B/"toolchain/stack-module-compiler"),"--linker",str(B/"toolchain/stack-linker-session"),"--output",str(R/"entry-full-cold")]
dump(R/"entry-request.json",dict(argv=argv,timeout_seconds=3000,actual_canonical_full_cold=True))
receipt=M.execute(argv,log,3000,cwd=R,mirror_stderr=True);dump(R/"entry-terminal.json",receipt)
for ch in ["stdout","stderr"]:need(pin((log/("runner."+ch)).read_bytes())==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"whole original canonical stream")
summary=dict(schema="heptatorch.registered3128.actual-canonical-full-cold.r118.v1",status="FAIL_OR_INCOMPLETE",actual_original_process=receipt,source_from_complete_checkout_only=True,numerical_qualification_transferred=False,default_profile_changed=False,full_pytorch_rewrite_complete=False)
if receipt["exit_code"]==0:
 need(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ["timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"]),"whole successful canonical original process")
 E=R/"entry-full-cold";source=pin((E/"composed/aggregate.hepta").read_bytes());native=pin((E/"native/heptatorch").read_bytes());report=json.loads((E/"native/build.json").read_bytes());admission=json.loads((E/"composed/source-admission.json").read_bytes())
 need(source==dict(bytes=10215323,sha256="957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342") and native==dict(bytes=11694080,sha256="e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85"),"entire canonical source and ELF equal independently cold-tested image")
 need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["functions"]==3128 and report["units_planned"]==59 and report["objects_reused"] is False,"full actual canonical cold")
 need(admission["status"]=="PASS_REGISTERED3128_COMPLETE_SOURCE_LINEAGE" and admission["all_original_source_stages_reexecuted"] and admission["source_from_complete_checkout_only"] and admission["all3128_function_SSA_checked"],"complete checked source lineage")
 summary.update(status="PASS_CANONICAL_FULL_COLD",source=source,native=native,functions=3128,source_admission=pin((E/"composed/source-admission.json").read_bytes()),build_report=pin((E/"native/build.json").read_bytes()),manifest=pin((E/"source/manifest.json").read_bytes()))
dump(R/"entry-summary.json",summary);dump(A/"entry-summary.json",summary)
archive=A/"HeptaTorch_Registered3128_CompleteFullCold_r118_v1.zip";members=[]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
 for p in sorted(R.rglob("*")):
  need(not p.is_symlink(),"ordinary canonical artifact")
  if p.is_file():
   st=p.stat();need(st.st_nlink==1,"ordinary single canonical file");raw=p.read_bytes();need(len(raw)==st.st_size,"whole canonical file");name=p.relative_to(R).as_posix();mode=stat.S_IMODE(st.st_mode)
   info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);members.append(dict(path=name,mode=mode,**pin(raw)))
with zipfile.ZipFile(archive) as z:
 need(z.testzip() is None and len(z.infolist())==len(members) and set(z.namelist())=={x["path"] for x in members},"whole exact canonical package")
 for row in members:need(pin(z.read(row["path"]))=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(z.getinfo(row["path"]).external_attr>>16)==row["mode"],"every complete canonical byte and mode")
capture=dict(schema="heptatorch.registered3128.full-canonical-originals.r118.v1",archive=dict(path=str(archive),**pin(archive.read_bytes())),file_count=len(members),uncompressed_bytes=sum(x["bytes"] for x in members),members=members,all_original_bytes_crc_sha_modes_verified=True,actual_canonical_status=summary["status"])
manifest=A/"HeptaTorch_Registered3128_CompleteFullCold_r118_v1.members.json";dump(manifest,capture)
print(json.dumps(dict(summary=summary,capture={k:v for k,v in capture.items() if k!="members"},manifest=pin(manifest.read_bytes())),sort_keys=True),flush=True)
need(summary["status"]=="PASS_CANONICAL_FULL_COLD","actual complete canonical entry")

