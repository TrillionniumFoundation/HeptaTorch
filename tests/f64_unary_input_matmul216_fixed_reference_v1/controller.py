#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/data/heptatorch-root-f64-matmul-unary-input216-reference-v1")
PACKET=Path("/data/heptatorch-root-f64-matmul-unary-input216-reference-v1.packet.json")
ENV=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
ENV_SHA="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated reference wrapper")
raw=PACKET.read_bytes();need(pin(raw)==dict(bytes=381293,sha256="29fcb3b08033aba125ce4554e9e41faddbc6c295b37b2968e5889024654c8bac"),"whole frozen packet")
payload=json.loads(raw);R.mkdir();S=R/"source";S.mkdir()
for row in payload["files"]:
 b=row["text"].encode();need(pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole source pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"],"whole Git source identity")
 p=S/row["name"];need(p.parent==S,"ordinary source basename");p.write_bytes(b);need(p.read_bytes()==b,"full source readback")
 if p.suffix==".py":compile(b,str(p),"exec")
e=ENV.read_bytes();need(pin(e)["sha256"]==ENV_SHA,"exact fixed environment")
environment=json.loads(e);basis=Path(environment["root"]).parent/"fixed_torch_ci_v2"/"basis-process.py";b=basis.read_bytes()
need(pin(b)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
sp=importlib.util.spec_from_file_location("root_f64ad48_actual_process",basis);process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
(S/"source-index.json").read_bytes();A=R/"actual";D=R/"outer-process";D.mkdir()
argv=[sys.executable,"-I","-S","-B",str(S/"run.py"),"--environment",str(ENV),"--environment-sha256",ENV_SHA,"--source-manifest-sha256","4cfb64d64c8ae17d23f9098a591a2b0e8daa16473825bae337a02b81a77929bb","--output",str(A)]
save(R/"request.json",dict(argv=argv,packet=pin(raw),controller=pin(Path(__file__).read_bytes()),actual_run_new=True))
receipt=process.execute(argv,D,3000,cwd=R,mirror_stderr=True);save(R/"receipt.json",receipt)
need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole actual original-supervised successful reference")
result=json.loads((A/"report.json").read_bytes());need(result["status"]=="PASS_COMPLETE_FIXED_TORCH216_AND_FULL_CUSTODY" and result["cases"]==216 and result["entire_before_after_custody_equal"] and result["lock_released_before_join"],"whole216 actual custody suite")
save(R/"summary.json",dict(status="PASS_ACTUAL_FIXED_F64_MATMUL_UNARY_INPUT216",actual_suite=pin((A/"report.json").read_bytes()),actual_receipt=receipt,native_qualified=False,full_pytorch_rewrite_complete=False))
print(json.dumps(dict(status="PASS_ACTUAL_FIXED_F64_MATMUL_UNARY_INPUT216",actual_suite=pin((A/"report.json").read_bytes()),full_pytorch_rewrite_complete=False)),flush=True)
