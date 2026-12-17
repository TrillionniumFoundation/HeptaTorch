#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/data/heptatorch-root-f64-unary2846-persistent-v1")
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
raw=(R/"packet.json").read_bytes();need(pin(raw)==dict(bytes=507740,sha256="fcba66f1f5193d3aa90c2eedf397cd863142171ae8ea7bf4aa37d2d87ba9f3b4"),"whole frozen packet")
payload=json.loads(raw);inputs={}
for row in payload["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute() and len(rel.parts)==2 and rel.parts[0] in ("source","native-source","unary216-source","archive") and ".." not in rel.parts,"closed source paths")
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
need(build["status"]=="PASS_TYPED_MATMUL2846_PAIRED_COLD_BUILD_ONLY" and build["functions"]==2846 and build["source"]==dict(bytes=9476461,sha256="7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252") and build["native_sha256"]=="c06f9f950bef9913295bb9e564fbfbc21fafe1a6743cadabacc7e5c774e58cf1" and build["complete_products_identical"] and build["complete_parent_inverse"] and build["all_inputs_unchanged"],"whole exact new paired products")
normal_results={}
for tag,package,count,frames,status,kind in (
 ("clone54","native-source",54,7994,"PASS_FINITE_F64_MATMUL_LEAF_AD","input_clone_DAGs"),
 ("unary216","unary216-source",216,31976,"PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD","input_unary_DAGs")):
 normal=R/(tag+"-process");normal.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(R/package/"native48.py"),"--build",str(R/"paired/native-first"),"--out",str(R/tag)]
 save(R/(tag+"-request.json"),dict(argv=argv,packet=pin(raw),separate_new_execution=True,original_cloud_raw_restored=False))
 normal_receipt=process.execute(argv,normal,3000,cwd=R,mirror_stderr=True);save(R/(tag+"-receipt.json"),normal_receipt)
 need(complete(normal_receipt),"actual new "+tag+" success")
 data_raw=(R/tag/"report.json").read_bytes();data=json.loads(data_raw)
 need(data["status"]==status and data["cases"]==count and data["full_scope_cases"]==count and data["failed"]==[] and data[kind] and data["frames"]==frames and data["complete_Owner_endpoints"]==2*frames and not data["diagnostic_prefix"],"entire actual "+tag+" original predicates")
 need(data["source"]==build["source"] and data["native"]["sha256"]==build["native_sha256"],"same exact cold and numeric image")
 normal_results[tag]=dict(cases=count,frames=frames,complete_Owner_endpoints=2*frames,report=pin(data_raw),actual_receipt=normal_receipt)
 del data,data_raw
for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,"every source unchanged")
summary=dict(schema="heptatorch.unary2846.separate-persistent-execution.v1",status="PASS_NEW_PERSISTENT_COLD_AND_NATIVE54_AND_NATIVE216",cold_receipt=receipt,paired=pin(build_raw),source=build["source"],native_sha256=build["native_sha256"],normal=normal_results,sources=inputs,original_cloud_raw_restored=False,strict_fixed_Torch_qualified=False,independent_pure_qualified=False,full_raw_archive_qualified=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k not in ("cold_receipt","normal","sources")}),flush=True)
archive_dir=Path(str(R)+"-archive-process-v1");archive_dir.mkdir()
archive_argv=[sys.executable,"-I","-S","-B",str(R/"archive/complete.py")]
save(archive_dir/"request.json",dict(argv=archive_argv,source=inputs[str(R/"archive/complete.py")],all_numeric_originals_terminal=True))
archive_receipt=process.execute(archive_argv,archive_dir,2400,cwd=R,mirror_stderr=True);save(archive_dir/"receipt.json",archive_receipt)
need(complete(archive_receipt),"actual original artifact archive and independent restore success")
verification=Path(str(R)+"-complete-originals-v1")/"verification.json";record=json.loads(verification.read_bytes())
need(record["status"]=="PASS_ALL_ORIGINAL_BYTES_MODES_WITHOUT_ORIGINAL_PATH_ACCESS" and record["audit"]==dict(original_path_open_attempts=0,process_attempts=0,Torch_import_attempts=0),"complete independent archive restore")
save(archive_dir/"summary.json",dict(status="PASS_NEW_NATIVE54_216_AND_COMPLETE_ORIGINAL_ARCHIVE",numeric_summary=pin((R/"summary.json").read_bytes()),verification=pin(verification.read_bytes()),archive=record["archive"],files=record["files"],directories=record["directories"],original_cloud_raw_restored=False,strict_qualification=False,full_pytorch_rewrite_complete=False))
print(json.dumps(dict(status="PASS_NEW_NATIVE54_216_AND_COMPLETE_ORIGINAL_ARCHIVE",files=record["files"],archive=record["archive"])),flush=True)
