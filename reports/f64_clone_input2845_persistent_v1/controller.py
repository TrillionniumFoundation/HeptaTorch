#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/data/heptatorch-root-f64clone-input2845-persistent-v1")
S=R/"source";N=R/"native-source"
P=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
A=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/composed/aggregate.hepta")
T=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/native-first/toolchain")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r.get("started") is True and r.get("exit_code")==0 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0 and r.get("forced_cleanup") is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated persistent controller")
raw=(R/"packet.json").read_bytes();need(pin(raw)==dict(bytes=294915,sha256="c0a9663afbd71cc8f00dec87b5c47cacbaf5289cd55922d534faebfe6eee1894"),"whole frozen packet")
payload=json.loads(raw);inputs={}
for row in payload["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute() and len(rel.parts)==2 and rel.parts[0] in ("source","native-source") and ".." not in rel.parts,"closed source paths")
 p=R/rel;p.parent.mkdir(exist_ok=True);b=row["text"].encode()
 need(pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole source bytes")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"],"whole Git source identity")
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"full source readback")
 if p.suffix==".py":compile(b,str(p),"exec")
 inputs[str(p)]=pin(b)
deps=json.loads((S/"build-dependencies.json").read_bytes())
for name,wanted in deps["project_inputs"].items():need(pin((P/name).read_bytes())==wanted,"complete portable project "+name)
for name,file in (("compiler","stack-module-compiler"),("linker_image16","stack-linker-session")):need(pin((T/file).read_bytes())==deps[name],"whole compiler/linker")
need(pin(A.read_bytes())==dict(bytes=9324076,sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"),"complete fixed parent")
supervisor=S/"process.py";need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process")
sp=importlib.util.spec_from_file_location("cloneinput_persistent_process",supervisor);process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
cold=R/"cold-process";cold.mkdir()
argv=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(P),"--parent",str(A),"--compiler",str(T/"stack-module-compiler"),"--linker-image16",str(T/"stack-linker-session"),"--output",str(R/"paired"),"--timeout","1800"]
save(R/"cold-request.json",dict(argv=argv,controller=pin(Path(__file__).read_bytes()),packet=pin(raw),separate_new_execution=True,original_cloud_raw_restored=False))
receipt=process.execute(argv,cold,3000,cwd=R,mirror_stderr=True);save(R/"cold-receipt.json",receipt)
need(complete(receipt),"actual new paired cold success")
build_raw=(R/"paired/report.json").read_bytes();build=json.loads(build_raw)
need(build["status"]=="PASS_TYPED_MATMUL2845_PAIRED_COLD_BUILD_ONLY" and build["functions"]==2845 and build["source"]==dict(bytes=9470239,sha256="454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5") and build["native_sha256"]=="9d7f57b6b086d03b9de2dd44fd9af6b1b399c26f2f5f03b1874bfec847c8239e" and build["complete_products_identical"] and build["complete_parent_inverse"] and build["all_inputs_unchanged"],"whole exact new paired products")
normal=R/"normal-process";normal.mkdir()
argv=[sys.executable,"-I","-S","-B",str(N/"native48.py"),"--build",str(R/"paired/native-first"),"--out",str(R/"normal54")]
save(R/"normal-request.json",dict(argv=argv,packet=pin(raw),separate_new_execution=True,original_cloud_raw_restored=False))
normal_receipt=process.execute(argv,normal,2400,cwd=R,mirror_stderr=True);save(R/"normal-receipt.json",normal_receipt)
need(complete(normal_receipt),"actual new native54 success")
data_raw=(R/"normal54/report.json").read_bytes();data=json.loads(data_raw)
need(data["status"]=="PASS_FINITE_F64_MATMUL_LEAF_AD" and data["cases"]==54 and data["full_scope_cases"]==54 and data["failed"]==[] and data["input_clone_DAGs"] and data["frames"]==7994 and data["complete_Owner_endpoints"]==15988 and not data["diagnostic_prefix"],"entire actual finite54 predicates")
for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,"every source unchanged")
summary=dict(schema="heptatorch.clone-input2845.separate-persistent-execution.v1",status="PASS_NEW_PERSISTENT_COLD_AND_NATIVE54",cold_receipt=receipt,normal_receipt=normal_receipt,paired=pin(build_raw),native_report=pin(data_raw),source=data["source"],native=data["native"],cases=54,frames=data["frames"],complete_Owner_endpoints=data["complete_Owner_endpoints"],sources=inputs,original_cloud_raw_restored=False,strict_fixed_Torch_qualified=False,independent_pure_qualified=False,full_raw_archive_qualified=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k not in ("cold_receipt","normal_receipt","sources")}),flush=True)
