#!/usr/bin/env python3
"""Bind the completed d690c378 original65 to unchanged MOV32 MACHINE64 algorithms."""
import ast,hashlib,json,os,re,stat,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
HERE=Path(__file__).resolve().parent
C=HERE/"controls"
P=B/"precision/public-cat-stack-f32-v1/variable-parents-v3/complete113-v1/package"
N=Path("/tmp/heptatorch-public-cat-stack-parents-d690c378-native65-v1")
FIELDS=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
FIXED={k:tuple(v)for k,v in {'RUN_MACHINE64_LOCAL.py': [15953, 'fc9884fa800c65b89ad70c37ed641ffe81b02f2cca83aeab9e1a6e424757fac7'], 'ORIGINAL_MOV32_LOCAL_MACHINE64.py': [15994, 'f2e4dec00ee751783420c8b0b804e72fcc4fbcde28fd545196cf75320cf82c61'], 'CHECK_COMPLETE_ORIGINAL_HEADER.py': [24974, '039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'], 'ENTRY.py': [11421, '20a8c69fee0a9fd60842da97b50b22d318aac67eb7d91bcf8b460e51ca3a6c4b'], 'COMPLETE_MACHINE_CONTROLLER_INVERSE.json': [37433, 'ec1019f97c0426b4dfb01e40d740f0c79923e221ba0c480820611d5d5caed93d'], 'ORIGINAL_SUPERVISED65.py': [21943, '127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'], 'ORIGINAL_MACHINE64_CONTROLLER.py': [43046, 'c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345']}.items()}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w=None):
 p=Path(p);assert p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  a=[getattr(s,k)for k in FIELDS];b=f.read();assert a==[getattr(os.fstat(f.fileno()),k)for k in FIELDS]
 assert a==[getattr(p.lstat(),k)for k in FIELDS]and len(b)==s.st_size
 h=pin(b)
 if w is not None:
  if isinstance(w,tuple):assert(h["bytes"],h["sha256"])==w,(str(p),h,w)
  else:assert all(h[k]==w[k]for k in("bytes","sha256"))
 row=dict(path=str(p),**h,physical_fields=a)
 if str(p)in WATCH:assert WATCH[str(p)]==row
 WATCH[str(p)]=row;return b
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def module(b,p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def assigned(text,key):
 ns=[n for n in ast.parse(text).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==key for t in n.targets)]
 assert len(ns)==1;return ast.literal_eval(ns[0].value)
def relation(row,old,new):
 assert row["before_complete_utf8"].encode()==old and row["after_complete_utf8"].encode()==new
 assert row["before"]=={k:pin(old)[k]for k in row["before"]}and row["after"]=={k:pin(new)[k]for k in row["after"]}
 forward=old.decode()
 for e in row["edits"]:
  assert forward.count(e["before"])==e["count"];forward=forward.replace(e["before"],e["after"])
 assert forward.encode()==new
 reverse=new.decode()
 for e in reversed(row["edits"]):
  assert reverse.count(e["after"])==e["count"];reverse=reverse.replace(e["after"],e["before"])
 assert reverse.encode()==old
def main():
 start=time.monotonic();cpu=time.process_time()
 files={name:read(C/name,w)for name,w in FIXED.items()}
 before=files["ORIGINAL_MOV32_LOCAL_MACHINE64.py"];after=files["RUN_MACHINE64_LOCAL.py"]
 rel=json.loads(files["COMPLETE_MACHINE_CONTROLLER_INVERSE.json"]);relation(rel,before,after)
 oldspec=assigned(before,"BLOCK_SPEC");newspec=assigned(after,"BLOCK_SPEC")
 assert oldspec==newspec and len(newspec)==5
 original=files["ORIGINAL_MACHINE64_CONTROLLER.py"]
 for spec in newspec:
  body=original[spec["offset"]:spec["offset"]+spec["bytes"]]
  assert len(body)==spec["bytes"]and pin(body)["sha256"]==spec["sha256"]
 fa={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
 fb={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(after).body if isinstance(n,ast.FunctionDef)}
 assert fa==fb
 for name,b in files.items():
  if name.endswith(".py"):compile(b,str(C/name),"exec",dont_inherit=True,optimize=0)
 entry=module(files["ENTRY.py"],C/"ENTRY.py","_currentd690_complete_entry")
 context=entry.load(P);profile=context["profile"]
 assert entry.EXPECTED_PROFILE==assigned(after,"EXPECTED_PROFILE")
 counts=dict(functions=4634,blocks=45035,instructions=213152,units_planned=64)
 assert profile["source_counts"]==counts and profile["original14_limits"]==assigned(after,"EXPECTED_LIMITS")
 assert len(profile["original14_limits"])==14
 assert profile["original_supervised_gate"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)
 assert profile["original_tool_calls"]==dict(compiler=64,linker=1,per_call_timeout_seconds=120)
 assert profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False
 assert len(context["rows"])==112 and len(context["data"])==113 and set(context["data"])==set(context["rows"])|{"PROFILE.json"}
 for name,row in context["rows"].items():read(P/name,row)
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(B/"integration38b5-mov32-v1/toolchain"/name,profile["toolchain"][role])
 assert profile["toolchain"]["compiler"]["sha256"]=="fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"
 assert profile["toolchain"]["linker"]["sha256"]=="9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"
 source=read(P/"source82/tools/current_runtime/source/runtime.hepta",(16112131,"d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1"))
 nr=read(N/"REPORT.json",assigned(after,"EXPECTED_REPORT"));native=json.loads(nr)
 assert native["schema"]=="heptatorch.currentd690c378-public-cat-stack-parents.new-local-original65-diagnostic.v1"
 assert native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["whole_inputs_after_equal"]is True and native["cleanup_actions"]==[]
 assert len(native["whole_inputs_before"])==116
 assert native["original14_limits"]==profile["original14_limits"]and native["original_wall_seconds"]==600 and native["original_per_tool_wall_seconds"]==120 and native["requested_memory_bytes"]==4294967296
 for path,row in native["whole_inputs_before"].items():
  read(Path(path),row);assert WATCH[path]["physical_fields"]==row["physical_fields"]
 br=read(N/"cold/build.json",assigned(after,"EXPECTED_BUILD"));build=json.loads(br);image=read(N/"cold/heptatorch",assigned(after,"EXPECTED_IMAGE"))
 assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==64 and len(build["processes"])==65 and build["complete_core_bodies_matched"]==4634
 assert build["processes"]==native["products"]["actual_tool_processes"]
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["elapsed_seconds"]<=120 and p["stderr_bytes"]==0 for p in build["processes"])
 for k in("functions","blocks","instructions"):assert build[k]==counts[k]
 parser_path=P/"source82/tools/current_runtime/build.py";parser_raw=read(parser_path,(18797,"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"));parser=module(parser_raw,parser_path,"_currentd690_original_census")
 root=P/"source82/tools/current_runtime/source";manifest=json.loads(read(root/"manifest.json"));rows=[];imported=0
 assert len(manifest["units"])==64
 for unit in manifest["units"]:
  b=read(root/unit["path"]);assert pin(b)["sha256"]==unit["sha256"];parsed=parser.parse_source(b,unit=True)
  count=sum(target.decode("ascii")in parsed["imports"]for body in parsed["definitions"].values()for target in parser.CALL.findall(body))
  assert count==sum(target.decode("ascii")in parsed["imports"]for target in parser.CALL.findall(b));imported+=count
  rows.append(dict(name=unit["name"],source=pin(b),imported_call_occurrences=count))
 assert imported==27264 and assigned(after,"EXPECTED_COUNTS")==dict(functions=4634,blocks=45035,instructions=213152,external_calls=imported,unit_count=64)
 census=put(C/"COMPLETE_IMPORTED_CALL_CENSUS.json",dict(status="PASS",all64=rows,imported_call_occurrences=imported,original_parser=pin(parser_raw)))
 entry.recheck(context)
 for p,row in list(WATCH.items()):read(p,row)
 result=dict(schema="heptatorch.currentd690c378.machine64-preparation.v1",status="PASS_COMPLETE113_INPUTS_ALL64_CENSUS_AND_FULL_CONTROLLER_INVERSE",source=pin(source),profile=pin(read(P/"PROFILE.json")),native_report=pin(nr),build=pin(br),image=pin(image),controller=pin(after),relation=pin(files["COMPLETE_MACHINE_CONTROLLER_INVERSE.json"]),original_machine_complete_pin=pin(original),census=census,all_five_original_computation_blocks_byte_identical=True,original_MOV32_two_constant_builder_inverse_unchanged=True,all_helper_ASTs_unchanged=True,all14caps_and600wall4GiB_unlimitedCPU_nice19_preserved=True,all_input_bytes_and_versions_unchanged=True,inputs=WATCH,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_or_VM_executed=False,machine_executed=False,full_SOURCE_admission=None,aggregate_cgroup_qualification=False)
 rp=put(HERE/"BINDING_ADMISSION_REPORT.json",result);print(json.dumps(dict(status=result["status"],report=rp,CPU_seconds=result["CPU_seconds"],wall_seconds=result["wall_seconds"]),sort_keys=True))
if __name__=="__main__":main()
