#!/usr/bin/env python3
"""Compile all original26 physical partitions for integrated1295; never link or execute."""
import hashlib,importlib.util,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
O=B/"integrated-math-targeted1295-draft-v1/compiler-v1"
S=B/"integrated-math-targeted1295-draft-v1/source-v1"
ANCESTOR="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
SOURCE="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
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
 # BEGIN INTEGRATED1295 COMPILER WHOLE INVERSE
 _integrated_previous=Path('/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-targeted-retained1271-v1.py').read_bytes()
 need(sha(_integrated_previous)=='64d9512e4270a15ff21bb4f88bf5b0c19d3937a4372ee26362a0489633aeaeaa',"complete original observer/compiler source")
 _integrated_derivation_raw=Path('/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-integrated-math-targeted1295-v1-derivation.json').read_bytes()
 need(sha(_integrated_derivation_raw)=='e7bb4abf0057122fe812ca23c7abe57d2481c4900b0a7e5a42647c1b96af13ab',"complete independent identity derivation")
 _integrated_derivation=json.loads(_integrated_derivation_raw);_integrated_text=Path(__file__).read_text()
 _integrated_begin=_integrated_text.index('\n # BEGIN INTEGRATED1295 COMPILER WHOLE INVERSE\n')+1
 _integrated_end=_integrated_text.index('\n # END INTEGRATED1295 COMPILER WHOLE INVERSE\n')+len('\n # END INTEGRATED1295 COMPILER WHOLE INVERSE\n')
 _integrated_core=_integrated_text[:_integrated_begin]+_integrated_text[_integrated_end:]
 need(_integrated_core==_integrated_derivation["derived_complete_core"]and sha(_integrated_core.encode())==_integrated_derivation["derived_core_sha256"],"entire actual new source core")
 _integrated_inverse=_integrated_core
 for _integrated_edit in reversed(_integrated_derivation["edits"]):
  need(_integrated_inverse.count(_integrated_edit["after"])==_integrated_edit["count"],"exact full inverse occurrence");_integrated_inverse=_integrated_inverse.replace(_integrated_edit["after"],_integrated_edit["before"],_integrated_edit["count"])
 need(_integrated_inverse.encode()==_integrated_previous,"whole original execution and comparison source restored")
 (O/"complete-immediate-compiler-origin.py").write_bytes(_integrated_previous)
 (O/"complete-integrated1295-compiler-derivation.json").write_bytes(_integrated_derivation_raw)
 # END INTEGRATED1295 COMPILER WHOLE INVERSE
 # BEGIN RETAINED COMPILER FULL INVERSE
 dr=read(B/"continuation-inputs/compile-targeted-retained1271-v1-derivation.json","c9d878931e27789aa84d55036976e1669d5c106ab723df31c007807b8d407cc0");d=json.loads(dr)
 original=read(Path(d["previous_path"]),d["previous_sha256"]);text=(B/"continuation-inputs/compile-targeted-retained1271-v1.py").read_text();a=text.index("\n # BEGIN RETAINED COMPILER FULL INVERSE\n")+1;z=text.index("\n # END RETAINED COMPILER FULL INVERSE\n")+len("\n # END RETAINED COMPILER FULL INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire retained compiler source core")
 inverse=core
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"whole compiler inverse occurrence");inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"whole original compiler admission, execution loop, all original ELF limits and120s per-unit budget restored")
 write(O/"complete-original-compiler-harness.py",original);write(O/"compiler-harness-derivation.json",dr)
 # END RETAINED COMPILER FULL INVERSE
 build=module(S/"build.py",BUILD,"retained1271_fixed_original_build")
 part=module(T/"partition.py",PARTITION,"subset1251_fixed_original_partition")
 need(part.build.LIMITS==build.LIMITS and build.COMPILER==COMPILER and build.LIMITS["parameters"]==16,"unchanged original native compiler/partition limits")
 part.build=build
 admission=module(B/"continuation-inputs/admit-integrated-math-targeted1295-v1.py","87f78dbc1e91ed3a067b64ba79202852e72091d943d3aba9f1e518ed50469e1e","integrated1295_actual_complete_composition_admission")
 raw,parsed,source_report,composition=admission.admit(read)
 need(sha(raw)==SOURCE and parsed["functions"]==1295 and source_report["target_parent_sha256"]==ANCESTOR,"exact new1295 and whole BB parent identities")
 changed=set(source_report["shared_math_complete_functions"]);added=set(source_report["math_added_functions"])
 need(len(changed)==5 and len(added)==24 and composition["shared_unchanged_functions"]==1224,"exact actual composition scope")
 save(O/"integrated1295-complete-source-admission.json",composition)
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"]);owners=read(S/"owners.hepta",build.SUPPORT["owners"])
 units=part.partition(raw,rng,owners,"math_targeted1295")
 src=O/"source";src.mkdir();(src/"units").mkdir()
 write(src/"runtime.hepta",raw)
 for name,unit in units:write(src/"units"/(name+".hepta"),unit)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="integrated-math-targeted1295-original-partition-compiler-only",runtime=dict(path="runtime.hepta",sha256=SOURCE,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=name,path="units/"+name+".hepta",sha256=sha(unit))for name,unit in units])
 save(src/"manifest.json",manifest)
 runtime,validated,summary=build.check_sources(manifest,src,read)
 need(runtime==raw and len(validated)==len(units)==26 and summary==source_report["partition_summary"],"all original26 partition sources complete")
 save(O/"partition-and-identity.json",dict(status="PASS_ORIGINAL_COMPLETE_PARSER_AND_PARTITION",source_sha256=SOURCE,functions=1295,whole_three_parent_inverses=True,summary=summary,original_limits=build.LIMITS))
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
 result=dict(status="PASS_INTEGRATED1295_ALL_ORIGINAL_PHYSICAL_COMPILER_UNITS_ONLY",source_sha256=SOURCE,parent_sha256=ANCESTOR,whole_three_parent_source_inverses=True,changed_functions=sorted(changed),added_functions=sorted(added),functions=1295,blocks=parsed["blocks"],units=len(validated),original_build_sha256=BUILD,original_partition_sha256=PARTITION,compiler_sha256=COMPILER,original_limits=build.LIMITS,processes=PROCESSES,complete_generic_summary=summary,input_manifest={str(p):dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},all_inputs_unchanged=True,unchanged_complete_functions=1266,shared_three_parent_identical_functions=1224,model_executed=False,model_result_transferred=False,linker_executed=False,native_runtime_executed=False,objects_reused_by_cold_build=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),processes=PROCESSES,native_runtime_executed=False,linker_executed=False))
  raise
