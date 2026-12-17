#!/usr/bin/env python3
"""Execute the complete combined2806 paired build through the original supervisor."""
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/tmp/heptatorch-root-combined2806-v1")
S=R/"source"
P=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/parent-project")
T=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3/native-first/toolchain")
A=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3/native-first/runtime.hepta")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated paired controller")
deps=json.loads((S/"build-dependencies.json").read_bytes())
for name,want in deps["project_inputs"].items():need(pin((P/name).read_bytes())==want,"complete original project input")
for name,file in (("compiler","stack-module-compiler"),("linker_image16","stack-linker-session")):need(pin((T/file).read_bytes())==deps[name],"complete original native tool")
need(pin(A.read_bytes())==dict(bytes=9195082,sha256="2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"),"complete frozen parent")
supervisor=S/"leaf/process.py";need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
spec=importlib.util.spec_from_file_location("root_combined_actual_process",supervisor);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
out=R/"actual-cold-v1";out.mkdir();(out/"process").mkdir()
argv=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(P),"--parent",str(A),"--compiler",str(T/"stack-module-compiler"),"--linker-image16",str(T/"stack-linker-session"),"--output",str(R/"paired-v1"),"--timeout","1800"]
save(out/"request.json",dict(argv=argv,controller=pin(Path(__file__).read_bytes()),supervisor=pin(supervisor.read_bytes()),intended_source_sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e",prior_image_qualifications_transferred=False))
receipt=process.execute(argv,out/"process",3000,cwd=R,mirror_stderr=True);save(out/"receipt.json",receipt)
need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual successful whole paired execution")
raw=(R/"paired-v1/report.json").read_bytes();j=json.loads(raw)
need(j["status"]=="PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY" and j["functions"]==2806 and j["source"]==dict(bytes=9324076,sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e") and j["complete_products_identical"] and j["complete_parent_inverse"] and j["all_inputs_unchanged"],"all source and paired product predicates")
summary=dict(status="PASS_COMBINED2806_ACTUAL_PAIRED_COLD_ONLY",source=j["source"],functions=2806,native_sha256=j["native_sha256"],units=j["builds"]["native-first"]["units"],products=j["paired_artifacts"],paired_report=pin(raw),actual_receipt=receipt,numerical_qualification=False,full_pytorch_rewrite_complete=False)
save(out/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="actual_receipt"}),flush=True)
