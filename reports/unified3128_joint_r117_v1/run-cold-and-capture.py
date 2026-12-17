#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,stat,sys,zipfile
R=Path("/tmp/heptatorch-root-unified3128-r117-v1");P=R/"repository"
B=Path("/tmp/heptatorch-root-unified3124-r116-restored/paired-v2/native-first")
A=Path("/workspace/scratch/26f138161a0c/unified3128-r117-inputs")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
proc=R/"original-process.py";need(pin(proc.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original supervisor")
s=importlib.util.spec_from_file_location("unified3128_original_supervisor",proc);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
log=R/"cold-process";log.mkdir()
argv=[sys.executable,"-I","-S","-B",str(P/"tools/current_runtime/unified3128_v1/build.py"),"--project",str(P),"--parent",str(R/"parent3112.hepta"),"--compiler",str(B/"toolchain/stack-module-compiler"),"--linker-image16",str(B/"toolchain/stack-linker-session"),"--output",str(R/"paired"),"--timeout","1800"]
dump(R/"cold-request.json",dict(argv=argv,timeout_seconds=4000))
receipt=m.execute(argv,log,4000,cwd=R,mirror_stderr=True);dump(R/"cold-terminal.json",receipt)
for ch in ["stdout","stderr"]:need(pin((log/("runner."+ch)).read_bytes())==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"whole original process stream")
summary=dict(schema="heptatorch.unified3128.actual-paired-cold.r117.v1",actual_original_process=receipt,status="FAIL_OR_INCOMPLETE",native_application_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
if receipt["exit_code"]==0:
 need(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ["timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"]),"original full terminal")
 report=json.loads((R/"paired/report.json").read_bytes())
 first=json.loads((R/"paired/native-first/build.json").read_bytes());second=json.loads((R/"paired/native-second/build.json").read_bytes())
 need(report["status"]=="PASS_UNIFIED3128_PAIRED_COLD_BUILD_ONLY" and first["functions"]==second["functions"]==3128,"complete source and dual cold")
 source=pin((R/"paired/native-first/runtime.hepta").read_bytes());native=pin((R/"paired/native-first/heptatorch").read_bytes())
 need((R/"paired/native-first/runtime.hepta").read_bytes()==(R/"paired/native-second/runtime.hepta").read_bytes() and (R/"paired/native-first/heptatorch").read_bytes()==(R/"paired/native-second/heptatorch").read_bytes(),"both entire source and ELF identical")
 summary.update(status="PASS_DOUBLE_COLD",source=source,native=native,functions=3128,paired_report=pin((R/"paired/report.json").read_bytes()),source_admission=pin((R/"paired/composed/source-admission.json").read_bytes()))
dump(R/"cold-summary.json",summary);dump(A/"cold-summary.json",summary)
archive=A/"HeptaTorch_Unified3128_CompleteCold_r117_v1.zip";members=[]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
 for p in sorted(R.rglob("*")):
  need(not p.is_symlink(),"ordinary cold artifact")
  if p.is_file():
   st=p.stat();need(st.st_nlink==1,"single physical cold member");raw=p.read_bytes();need(len(raw)==st.st_size,"whole cold file");rel=p.relative_to(R).as_posix();mode=stat.S_IMODE(st.st_mode)
   info=zipfile.ZipInfo(rel);info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);members.append(dict(path=rel,mode=mode,**pin(raw)))
with zipfile.ZipFile(archive) as z:
 need(z.testzip() is None and len(z.infolist())==len(members) and set(z.namelist())=={x["path"] for x in members},"whole original cold population and CRC")
 for row in members:need(pin(z.read(row["path"]))=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(z.getinfo(row["path"]).external_attr>>16)==row["mode"],"every complete cold byte and mode")
capture=dict(schema="heptatorch.unified3128.complete-cold-originals.r117.v1",archive=dict(path=str(archive),**pin(archive.read_bytes())),file_count=len(members),uncompressed_bytes=sum(x["bytes"] for x in members),members=members,all_original_bytes_crc_sha_modes_verified=True,actual_cold_status=summary["status"])
manifest=A/"HeptaTorch_Unified3128_CompleteCold_r117_v1.members.json";dump(manifest,capture)
print(json.dumps(dict(summary=summary,capture={k:v for k,v in capture.items() if k!="members"},manifest=pin(manifest.read_bytes())),sort_keys=True),flush=True)
need(summary["status"]=="PASS_DOUBLE_COLD","actual complete original cold")

