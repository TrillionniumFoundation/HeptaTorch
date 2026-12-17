#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/dev/shm/heptatorch-root-f64clone-input54-original2842-v1")
B=Path("/tmp/heptatorch-root-f64ad-clone-runtime-v2/paired-clone-v1/native-first")
S=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/successor-v8/source")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated supervisor controller")
sp=S/"process.py";need(pin(sp.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
spec=importlib.util.spec_from_file_location("original_process",sp);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
out=R/"actual-native48-v5";out.mkdir(exist_ok=False);(out/"process").mkdir()
argv=[sys.executable,"-I","-S","-B",str(R/"source/native48.py"),"--build",str(B),"--out",str(R/"native48-v5")]
save(out/"request.json",dict(argv=argv,controller=pin(Path(__file__).read_bytes()),supervisor=pin(sp.read_bytes()),source_sha256="c3e06d68c3e6622b010d370fb3e584ffb479e9b44e97af4db1bdde903494c02e",native_sha256="da046f5cbf93a094c7b560013288537e1f1926e69540c07b32b624f128cfe309",all_original_integer_lifetime_Owner_predicates_retained=True,signed_zero_and_version_pending_actual_fixed_PyTorch_join=True))
receipt=process.execute(argv,out/"process",2400,cwd=R,mirror_stderr=True);save(out/"receipt.json",receipt)
need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual native48 outer process success")
raw=(R/"native48-v5/report.json").read_bytes();j=json.loads(raw)
need(j["status"]=="PASS_FINITE_F64_MATMUL_LEAF_AD" and j["cases"]==54 and j["tail_clone_depth"]==2 and j["failed"]==[] and not j["diagnostic_prefix"] and j["native_executed"],"complete original finite48 actual pass")
summary={k:j[k] for k in ("status","cases","failed","frames","complete_Owner_endpoints","source","native")}
summary.update(report=pin(raw),actual_receipt=receipt,signed_zero_and_version_qualified=False,full_pytorch_rewrite_complete=False)
save(out/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="actual_receipt"}),flush=True)
