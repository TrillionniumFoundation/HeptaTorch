#!/usr/bin/env python3
import importlib.util,json,hashlib,sys
from pathlib import Path
R=Path("/tmp/heptatorch-int64-unified2962-overlay-v1")
OUT=R/"actual-paired2973-v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,j):
 with p.open("x") as f:f.write(json.dumps(j,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated outer controller")
S=R/"build-source";sup=S/"process.py"
need(pin(sup.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole supervisor")
idx=json.loads((S/"source-index.json").read_bytes())
need(set(idx["files"])|{"source-index.json"}=={p.name for p in S.iterdir()},"complete new build source census")
for n,w in idx["files"].items():need(pin((S/n).read_bytes())==w,"complete source input")
sp=importlib.util.spec_from_file_location("int64_2973_original_supervisor",sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
OUT.mkdir(exist_ok=False);(OUT/"process").mkdir()
root=Path("/workspace/library-files/HeptaTorch_work_6bd16b57")
project=root/"HeptaTorch";native=root/"builds/training2962-unified-v1/native"
argv=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(project),"--source-producer",str(R/"source-v2/compose.py"),"--parent",str(native/"runtime.hepta"),"--compiler",str(native/"toolchain/stack-module-compiler"),"--linker-image16",str(native/"toolchain/stack-linker-session"),"--output",str(OUT/"paired-v1"),"--timeout","1800"]
save(OUT/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=3000,controller=pin(Path(__file__).read_bytes()),source_index=pin((S/"source-index.json").read_bytes()),qualification_transferred=False,other_host_unknown_native_request_not_replayed=True))
receipt=P.execute(argv,OUT/"process",3000,cwd=R,mirror_stderr=True);save(OUT/"receipt.json",receipt)
need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual cold terminal")
raw=(OUT/"paired-v1/report.json").read_bytes();p=json.loads(raw)
need(p["status"]=="PASS_TYPED_MATMUL2973_PAIRED_COLD_BUILD_ONLY" and p["functions"]==2973 and p["source"]==dict(bytes=9725664,sha256="9c163f98b2ef5753c956f2be7b6b1a146346f93585eaab4abe8493a6b6533749") and p["complete_products_identical"] and p["complete_parent_inverse"] and p["all_inputs_unchanged"],"same complete frozen source and all paired products")
summary=dict(status="PASS_CURRENT2962_PLUS_INT64_2973_ACTUAL_PAIRED_COLD",source=p["source"],native_sha256=p["native_sha256"],functions=2973,products=p["paired_artifacts"],units=p["builds"]["native-first"]["units"],paired_report=pin(raw),receipt=receipt,numerical_qualification=False,full_pytorch_rewrite_complete=False)
save(OUT/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="receipt"}),flush=True)
