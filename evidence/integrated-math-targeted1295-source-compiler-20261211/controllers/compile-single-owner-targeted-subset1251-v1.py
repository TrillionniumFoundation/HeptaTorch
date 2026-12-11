#!/usr/bin/env python3
"""Compile every original physical partition after the proven single-Owner ABI repair."""
import hashlib,importlib.util,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
O=B/"targeted-grad-subset-leaves-draft-v1/compiler-single-owner-v1"
S=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
ANCESTOR="65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856"
SOURCE="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
PARENT="591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
CP=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
WATCH={};PROCESSES=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size,"stable complete regular file "+str(p))
 need(pin is None or sha(raw)==pin,"whole input identity "+str(p));need(p not in WATCH or WATCH[p]==raw,"single input identity");WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(p,raw):
 with p.open("xb")as f:f.write(raw)
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve())
 build=module(T/"build.py",BUILD,"subset1251_fixed_original_build")
 part=module(T/"partition.py",PARTITION,"subset1251_fixed_original_partition")
 need(part.build.LIMITS==build.LIMITS and build.COMPILER==COMPILER and build.LIMITS["parameters"]==16,"unchanged original native compiler/partition limits")
 raw=read(N/"aggregate.hepta",ANCESTOR);parent=read(N/"complete-parent.hepta",PARENT)
 normalization=json.loads(read(N/"report.json","0dcb84572edb7af88b6f5bd803d3ddf4bcffbf26be64d21dc755f0e8722be326"))
 derivation=json.loads(read(N/"whole-source-derivation.json","309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b"))
 read(N/"all-function-ssa.json","81e200da57ae72a418a6fd7b148d5846dedcdb4b4eae27ba4b080723bb518eeb")
 need(normalization["source_sha256"]==ANCESTOR and normalization["parent_sha256"]==PARENT and normalization["unchanged_complete_functions"]==1251 and normalization["changed_function_bodies"]==0,"whole actual normalized source evidence")
 restored=bytearray();cursor=0
 for gap in derivation["changed_interfunction_gaps"]:
  at=gap["normalized_offset"];removed=bytes.fromhex(gap["hex"])
  need(cursor<=at<=len(raw) and removed==b"\n"*gap["bytes"],"ordered LF-only whole inverse")
  restored.extend(raw[cursor:at]);restored.extend(removed);cursor=at
 restored.extend(raw[cursor:]);need(bytes(restored)==parent,"entire591b inverse before any compiler execution")
 parsed=build.parse_source(raw)
 need(parsed["functions"]==1251 and parsed["blocks"]==16791 and len(derivation["all_complete_bodies"])==1251,"entire original complete runtime parser")
 for row in derivation["all_complete_bodies"]:
  body=parsed["definitions"][row["name"]];need(sha(body)==row["sha256"] and len(body)==row["bytes"],"whole normalized body identity")
 # Admit the entire same-Owner specialization before the unchanged compiler loop.
 repair=json.loads(read(S/"report.json","232cbf5e67e71d6f04f45827f98bfbf2c3eb7e0443ec6cda9394b429529734aa"))
 repair_derivation=json.loads(read(S/"whole-source-derivation.json","149c95c59cc4d1274662c9d7a594bdda2eb2f46ff0acfda347cdfc370742ed21"))
 actual=read(S/"aggregate.hepta",SOURCE);whole_before=read(S/"complete-parent.hepta",ANCESTOR)
 need(whole_before==raw and repair["source_sha256"]==SOURCE and repair["parent_sha256"]==ANCESTOR and repair["ancestor_591b_sha256"]==PARENT and repair["unchanged_complete_functions"]==1245 and repair["private_callsite_count"]==5 and repair["mutable_edge_count"]==119,"actual six-body repair and complete same-Owner domain")
 helper=module(S/"generator.py","e793d962f5e5fe11530e1eadc5acd05898d426746592b4aec5514aef0738d9d9","single_owner_actual_source_generator")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","single_owner_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","single_owner_original_signatures")
 support={};sigs=provider.signatures(parsed["definitions"],support)
 for path,contents in support.items():need(read(path,sha(contents))==contents,"all original signature support bytes")
 _,same_owner=helper.prove_same_owner(parsed["definitions"],alpha,sigs)
 need(same_owner==json.loads(read(S/"same-owner-precondition.json","7784be07cc571957992d7016993d10f68e6c5cdf060d55a2cc3575fe3e672035")),"independent full actual call/edge precondition recomputation")
 candidate=build.parse_source(actual);recovered=actual
 changed=repair_derivation["changed_functions"]
 need(len(changed)==6 and {row["name"]for row in changed}==helper.CHANGED and repair_derivation["added_functions"]==[],"exact six existing bodies without new functions")
 drops={name:[i for i,t in enumerate(sigs[name][0])if t=="mutbuf"][1]for name in helper.PRIVATE}
 quotient_rows=[]
 for row in changed:
  name=row["name"]
  need(row["before"]["path"]==str(S/"before"/(name+".hepta"))and row["after"]["path"]==str(S/"after"/(name+".hepta")),"exact whole body paths")
  old=read(Path(row["before"]["path"]),row["before"]["sha256"]);new=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(old==parsed["definitions"][name]and new==candidate["definitions"][name]and len(old)==row["before"]["bytes"]and len(new)==row["after"]["bytes"],"all entire before/after bodies match aggregate")
  quotient_rows.append(helper.verify_quotient(old,new,alpha,drops))
  need(recovered.count(new)==1,"unique entire new body inverse");recovered=recovered.replace(new,old,1)
 need(recovered==raw and set(candidate["definitions"])==set(parsed["definitions"])and {name for name in parsed["definitions"]if parsed["definitions"][name]!=candidate["definitions"][name]}==helper.CHANGED,"entire65bb source inverse and all1245 other bodies unchanged")
 quotient=json.loads(read(S/"instruction-and-control-flow-quotient.json","5590961785e8ebe224512002be35c4279eed7bb033bd193f76ba6ae9eb0c31df"))
 need(quotient_rows==quotient["rows"]and quotient["new_allocations_added"]==0 and quotient["instructions_added_or_removed"]==0 and quotient["reply_buffer_substitution_used"]is False,"all computation/control records preserved")
 need(helper.restore_normalization(recovered,derivation)==parent,"independent whole6-body then original30LF inverse to591b")
 new_support={};new_sigs=provider.signatures(candidate["definitions"],new_support)
 need(new_support==support,"unchanged compiler support")
 for body in candidate["definitions"].values():alpha.audit(body,new_sigs,True)
 read(S/"all-function-ssa.json","29afa210f0e622510d1d8fe553b317569c82f98e78a51d779bcf994e3d69e703")
 read(S/"input-inventory.json","a4eb74a17d495aa5f884948fa4493a81fe13e3bbe2238ad6109f8deef2e770c3")
 need(candidate["functions"]==parsed["functions"]==1251 and candidate["blocks"]==parsed["blocks"]and candidate["instructions"]==parsed["instructions"],"all original function/block/instruction counts")
 raw=actual;parsed=candidate
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"]);owners=read(T/"source/units/owners.hepta",build.SUPPORT["owners"])
 units=part.partition(raw,rng,owners,"targeted_subset1251")
 src=O/"source";src.mkdir();(src/"units").mkdir()
 write(src/"runtime.hepta",raw)
 for name,unit in units:write(src/"units"/(name+".hepta"),unit)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-subset1251-original-partition-compiler-only",runtime=dict(path="runtime.hepta",sha256=SOURCE,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=name,path="units/"+name+".hepta",sha256=sha(unit))for name,unit in units])
 save(src/"manifest.json",manifest)
 runtime,validated,summary=build.check_sources(manifest,src,read)
 need(runtime==raw and len(validated)==len(units) and len(validated)>=3,"all original partition sources complete")
 save(O/"partition-and-identity.json",dict(status="PASS_ORIGINAL_COMPLETE_PARSER_AND_PARTITION",source_sha256=SOURCE,functions=1251,whole591b_inverse=True,summary=summary,original_limits=build.LIMITS))
 compiler=read(CP,COMPILER);exe=O/"stack-module-compiler";write(exe,compiler);exe.chmod(0o500)
 objects=O/"objects";objects.mkdir()
 print(json.dumps(dict(stage="all-physical-units",source_sha256=SOURCE,units=len(validated),per_unit_timeout_seconds=120)),flush=True)
 for entry,unit,description in validated:
  name=entry["name"];started=time.monotonic();write(objects/(name+".hepta"),unit)
  try:
   child=subprocess.run([str(exe)],input=unit,capture_output=True,cwd=objects,env={"PATH":""},timeout=120)
  except subprocess.TimeoutExpired as exc:
   stdout=exc.stdout or b"";stderr=exc.stderr or b"";write(objects/(name+".o"),stdout);write(objects/(name+".stderr"),stderr)
   row=dict(name=name,input_sha256=sha(unit),input_bytes=len(unit),seconds=time.monotonic()-started,timeout_seconds=120,timed_out=True,exit_code=None,stdout_EOF=False,stderr_EOF=False,stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
   PROCESSES.append(row);save(objects/(name+".process.json"),row);raise
  write(objects/(name+".o"),child.stdout);write(objects/(name+".stderr"),child.stderr)
  row=dict(name=name,input_sha256=sha(unit),input_bytes=len(unit),exit_code=child.returncode,seconds=time.monotonic()-started,timeout_seconds=120,timed_out=False,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(child.stdout),stdout_sha256=sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=sha(child.stderr))
  PROCESSES.append(row);save(objects/(name+".process.json"),row)
  need(child.returncode==0 and not child.stderr,"original native compiler accepts whole unit "+name)
  need(len(child.stdout)>=64 and child.stdout[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",child.stdout,16)[0]==1 and struct.unpack_from("<H",child.stdout,18)[0]==62 and len(child.stdout)<=build.LIMITS["object_bytes"],"original complete x86-64 relocatable object constraints "+name)
  print(json.dumps(dict(unit=name,status="PASS_COMPILER_ONLY",completed=len(PROCESSES),units=len(validated))),flush=True)
 need(read(exe,COMPILER)==compiler,"whole compiler snapshot unchanged")
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all compiler/source inputs unchanged")
 result=dict(status="PASS_SINGLE_OWNER_SUBSET1251_ALL_ORIGINAL_PHYSICAL_COMPILER_UNITS_ONLY",source_sha256=SOURCE,parent_sha256=ANCESTOR,ancestor_591b_sha256=PARENT,whole65bb_source_inverse=True,changed_functions=sorted(helper.CHANGED),functions=1251,blocks=parsed["blocks"],units=len(validated),original_build_sha256=BUILD,original_partition_sha256=PARTITION,compiler_sha256=COMPILER,original_limits=build.LIMITS,processes=PROCESSES,complete_generic_summary=summary,input_manifest={str(p):dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},all_inputs_unchanged=True,whole591b_source_inverse=True,model_executed=False,model_result_transferred=False,linker_executed=False,native_runtime_executed=False,objects_reused_by_cold_build=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),processes=PROCESSES,native_runtime_executed=False,linker_executed=False))
  raise
