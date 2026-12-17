#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/data/heptatorch-root-layout2970-cold-v1")
P=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
A=Path("/data/heptatorch-root-owned2964-cold-v2/paired/composed/aggregate.hepta")
T=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/native-first/toolchain")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r.get("started") is True and r.get("exit_code")==0 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0 and r.get("forced_cleanup") is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read();assert pin(raw)==dict(bytes=104996,sha256="6555eccdcee060d66972acd564abbe07b0c3e2d26258bbfa20b757deb329a0f7")
payload=json.loads(raw);R.mkdir();S=R/"source";S.mkdir();(R/"packet.json").write_bytes(raw);inputs={}
for row in payload["files"]:
 name=row["name"];assert "/" not in name and name not in (".","..")
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"]
 with (S/name).open("xb") as f:f.write(b)
 assert (S/name).read_bytes()==b
 if name.endswith(".py"):compile(b,name,"exec")
 inputs[name]=pin(b)
assert pin(A.read_bytes())==dict(bytes=9689050,sha256="b3beaa625a88f32364c4496b100c8afb6539e36ae4dba8b55cb620c7f9e471d9")
deps=json.loads((S/"build-dependencies.json").read_bytes())
for name,want in deps["project_inputs"].items():assert pin((P/name).read_bytes())==want
for name,file in (("compiler","stack-module-compiler"),("linker_image16","stack-linker-session")):assert pin((T/file).read_bytes())==deps[name]
assert pin((S/"process.py").read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("layout2970_process",S/"process.py");process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
d=R/"cold-process";d.mkdir()
argv=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(P),"--parent",str(A),"--compiler",str(T/"stack-module-compiler"),"--linker-image16",str(T/"stack-linker-session"),"--output",str(R/"paired"),"--timeout","1800"]
save(R/"request.json",dict(argv=argv,packet=pin(raw),parent=pin(A.read_bytes())))
receipt=process.execute(argv,d,3600,cwd=R,mirror_stderr=True);save(R/"receipt.json",receipt);assert complete(receipt)
b=(R/"paired/report.json").read_bytes();report=json.loads(b)
assert report["status"]=="PASS_TYPED_MATMUL2970_PAIRED_COLD_BUILD_ONLY" and report["functions"]==2970 and report["source"]==dict(bytes=9708168,sha256="f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7") and report["complete_products_identical"] and report["complete_parent_inverse"] and report["all_inputs_unchanged"]
for name,want in inputs.items():assert pin((S/name).read_bytes())==want
summary=dict(status="PASS_CURRENT2970_TWO_COLD_BUILDS",report=pin(b),source=report["source"],native_sha256=report["native_sha256"],products=report["paired_artifacts"],units=report["builds"]["native-first"]["units"],receipt=receipt,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="receipt"}),flush=True)
