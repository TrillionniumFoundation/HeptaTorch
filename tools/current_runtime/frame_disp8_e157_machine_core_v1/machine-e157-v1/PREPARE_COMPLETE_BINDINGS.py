#!/usr/bin/env python3
"""Bind exact completed disp8/e157 native outputs to the original whole MACHINE64."""
import ast,hashlib,json,os,re,stat,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
D=B/"source/frame-disp8-compiler-v1"
HERE=Path(__file__).resolve().parent
C=HERE/"controls"
P=D/"runtime-e157-binding-v1/package"
OLD=B/"owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package"
N=D/"runtime-e15765-v1/nativee157e693-disp8-local-v1"
FIELDS=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
FIXED={
"ORIGINAL_MOV32_MACHINE64_CONTROLLER.py":(43046,"c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345"),
"ORIGINAL_MACHINE64_CONTROLLER.py":(43046,"f5f07ff1ad2fe276c2e7b5f389307da29ebed8f7f2582a1df4624109d12830fd"),
"ORIGINAL_MOV32_LOCAL_MACHINE64.py":(15994,"f2e4dec00ee751783420c8b0b804e72fcc4fbcde28fd545196cf75320cf82c61"),
"RUN_MACHINE64_LOCAL.py":(15964,"2b07124f00f3302dfe62be133cf10a540573421ef419f13b3c022557312a335d"),
"COMPLETE_DISP8_MACHINE_CONTROLLER_RELATION.json":(133418,"26f91037e38943b5fb957c21f30fd6beba775f59e05eef1629bbfc7471499b8e"),
"ORIGINAL_SUPERVISED65.py":(21943,"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"),
"CHECK_COMPLETE_ORIGINAL_HEADER.py":(24974,"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"),
"ENTRY.py":(11421,"10d1724c40531b8bcd24386611dd9076ba22c12821570b56b9cdd075cef137f3")}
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
 old=files["ORIGINAL_MOV32_MACHINE64_CONTROLLER.py"];new=files["ORIGINAL_MACHINE64_CONTROLLER.py"]
 before=files["ORIGINAL_MOV32_LOCAL_MACHINE64.py"];after=files["RUN_MACHINE64_LOCAL.py"]
 rel=json.loads(files["COMPLETE_DISP8_MACHINE_CONTROLLER_RELATION.json"])
 relation(rel["original_controller"],old,new);relation(rel["adapter"],before,after)
 assert len(rel["original_controller"]["edits"])==1
 oldspec=assigned(before,"BLOCK_SPEC");newspec=assigned(after,"BLOCK_SPEC")
 assert len(oldspec)==len(newspec)==5
 for i,(a,b)in enumerate(zip(oldspec,newspec)):
  assert a["name"]==b["name"]and a["offset"]==b["offset"]and a["bytes"]==b["bytes"]
  ao=old[a["offset"]:a["offset"]+a["bytes"]];bn=new[b["offset"]:b["offset"]+b["bytes"]]
  assert pin(ao)["sha256"]==a["sha256"]and pin(bn)["sha256"]==b["sha256"]
  if i!=1:assert ao==bn
  else:assert ao.replace(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d",b"4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337")==bn
 for a,b in((old,new),(before,after)):
  fa={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(a).body if isinstance(n,ast.FunctionDef)}
  fb={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
  assert fa==fb
 for name,b in files.items():
  if name.endswith(".py"):compile(b,str(C/name),"exec",dont_inherit=True,optimize=0)
 entry=module(files["ENTRY.py"],C/"ENTRY.py","_disp8_new_complete_entry")
 context=entry.load(P);profile=context["profile"]
 assert entry.EXPECTED_PROFILE==assigned(after,"EXPECTED_PROFILE")
 assert profile["source_counts"]==dict(functions=4634,blocks=45030,instructions=213070,units_planned=64)
 assert profile["original14_limits"]==assigned(after,"EXPECTED_LIMITS")and len(profile["original14_limits"])==14
 oldprofile=json.loads(read(OLD/"PROFILE.json",(38681,"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8")))
 trial=json.loads(json.dumps(profile));trial["toolchain"]["compiler"]=oldprofile["toolchain"]["compiler"];trial["builder"]=oldprofile["builder"];assert enc(trial)==enc(oldprofile)
 for name,row in context["rows"].items():
  b=read(P/name,row)
  if name not in("PROFILE.json",profile["builder"]["path"]):assert b==read(OLD/name,row)
 oldbuilder=read(OLD/oldprofile["builder"]["path"],oldprofile["builder"])
 active=read(P/profile["builder"]["path"],profile["builder"])
 assert oldbuilder.replace(b"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d",b"4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337")==active
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"runtime-e157-binding-v1/toolchain"/name,profile["toolchain"][role])
 source=read(P/"source82/tools/current_runtime/source/runtime.hepta",(16107085,"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"))
 nr=read(N/"REPORT.json",assigned(after,"EXPECTED_REPORT"));native=json.loads(nr)
 assert native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["whole_inputs_after_equal"]is True and native["cleanup_actions"]==[]
 assert len(native["whole_inputs_before"])==116
 for p,row in native["whole_inputs_before"].items():
  read(Path(p),row);assert WATCH[p]["physical_fields"]==row["physical_fields"]
 br=read(N/"cold/build.json",assigned(after,"EXPECTED_BUILD"));build=json.loads(br);read(N/"cold/heptatorch",assigned(after,"EXPECTED_IMAGE"))
 assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==64 and len(build["processes"])==65 and build["complete_core_bodies_matched"]==4634
 parser_path=P/"source82/tools/current_runtime/build.py";parser_raw=read(parser_path,(18797,"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"));parser=module(parser_raw,parser_path,"_disp8_original_census")
 root=P/"source82/tools/current_runtime/source";manifest=json.loads(read(root/"manifest.json"));rows=[];imported=0
 assert len(manifest["units"])==64
 for unit in manifest["units"]:
  b=read(root/unit["path"]);assert pin(b)["sha256"]==unit["sha256"];parsed=parser.parse_source(b,unit=True)
  count=sum(target.decode("ascii")in parsed["imports"]for body in parsed["definitions"].values()for target in parser.CALL.findall(body))
  assert count==sum(target.decode("ascii")in parsed["imports"]for target in parser.CALL.findall(b));imported+=count
  rows.append(dict(name=unit["name"],source=pin(b),imported_call_occurrences=count))
 assert imported==27263 and assigned(after,"EXPECTED_COUNTS")==dict(functions=4634,blocks=45030,instructions=213070,external_calls=imported,unit_count=64)
 census=put(C/"COMPLETE_IMPORTED_CALL_CENSUS.json",dict(status="PASS",all64=rows,imported_call_occurrences=imported,original_parser=pin(parser_raw)))
 entry.recheck(context)
 for p,row in list(WATCH.items()):read(p,row)
 result=dict(schema="heptatorch-disp8-e157-machine64-preparation-v1",status="PASS_COMPLETE113_INPUTS_ALL64_CENSUS_AND_FULL_CONTROLLER_INVERSES",source=pin(source),profile=pin(read(P/"PROFILE.json")),native_report=pin(nr),build=pin(br),controller=pin(after),relation=pin(files["COMPLETE_DISP8_MACHINE_CONTROLLER_RELATION.json"]),original_machine_complete_pin=pin(new),census=census,all_four_other_computation_blocks_byte_identical=True,block2_only_new_compiler_identity_changed=True,all_helper_ASTs_unchanged=True,all14caps_and600wall4GiB_unlimitedCPU_nice19_preserved=True,original111_nonbinding_package_files_identical=True,all_input_bytes_and_versions_unchanged=True,inputs=WATCH,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_or_VM_executed=False,machine_executed=False,full_SOURCE_admission=None,aggregate_cgroup_qualification=False)
 rp=put(HERE/"BINDING_ADMISSION_REPORT.json",result);print(json.dumps(dict(status=result["status"],report=rp,CPU_seconds=result["CPU_seconds"],wall_seconds=result["wall_seconds"]),sort_keys=True))
if __name__=="__main__":main()
