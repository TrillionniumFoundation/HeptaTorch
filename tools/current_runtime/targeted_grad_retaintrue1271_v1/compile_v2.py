#!/usr/bin/env python3
"""Compile all original25 physical partitions for independent retained1271; never link or execute."""
import hashlib,importlib.util,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
O=B/"targeted-grad-retaintrue-saved-errors-draft-v1/compiler-v1"
S=B/"targeted-grad-retaintrue-saved-errors-draft-v1/source-v1"
ANCESTOR="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
SOURCE="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20"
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
 # BEGIN RETAINTRUE COMPILER FULL INVERSE
 rr=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/compile-targeted-retaintrue1271-v2-derivation.json"),"a045642c0e03a2bbad51b40c5f3cbaf6bcebe265077ba61afab9b96be09b8224");dd=json.loads(rr);pp=read(Path(dd["previous_path"]),dd["previous_sha256"]);tt=Path(__file__).read_text()
 aa=tt.index("\n # BEGIN RETAINTRUE COMPILER FULL INVERSE\n")+1;zz=tt.index("\n # END RETAINTRUE COMPILER FULL INVERSE\n")+len("\n # END RETAINTRUE COMPILER FULL INVERSE\n");cc=tt[:aa]+tt[zz:]
 need(cc==dd["derived_complete_core"]and sha(cc.encode())==dd["derived_core_sha256"],"complete new compiler adapter core")
 ii=cc
 for ee in reversed(dd["edits"]):
  need(ii.count(ee["after"])==ee["count"],"new compiler full inverse occurrence");ii=ii.replace(ee["after"],ee["before"],ee["count"])
 need(ii.encode()==pp,"entire frozen bb89 compiler and all unchanged execution/ELF/budget predicates restored")
 write(O/"complete-bb89-compiler-harness.py",pp);write(O/"retaintrue-compiler-harness-derivation.json",rr)
 # END RETAINTRUE COMPILER FULL INVERSE
 # BEGIN RETAINED COMPILER FULL INVERSE
 dr=read(B/"continuation-inputs/compile-targeted-retained1271-v1-derivation.json","c9d878931e27789aa84d55036976e1669d5c106ab723df31c007807b8d407cc0");d=json.loads(dr)
 original=read(Path(d["previous_path"]),d["previous_sha256"]);text=read(B/"continuation-inputs/compile-targeted-retained1271-v1.py","64d9512e4270a15ff21bb4f88bf5b0c19d3937a4372ee26362a0489633aeaeaa").decode();a=text.index("\n # BEGIN RETAINED COMPILER FULL INVERSE\n")+1;z=text.index("\n # END RETAINED COMPILER FULL INVERSE\n")+len("\n # END RETAINED COMPILER FULL INVERSE\n");core=text[:a]+text[z:]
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
 raw=read(S/"aggregate.hepta",SOURCE);parent=read(S/"complete-parent.hepta",ANCESTOR)
 need(parent==read(N/"aggregate.hepta",ANCESTOR),"entire frozen bb89 retained1271 parent")
 derivation=json.loads(read(S/"whole-source-derivation.json","5b61a9e9a686aa5540f2aac6dd05dd9a08f4a35b3567ef84e053fc145c9dedfe"))
 source_report=json.loads(read(S/"report.json","5e46cafca5c3114b055673ff725b332213f084130aa4883ac208402682f07859"))
 need(source_report["source_sha256"]==SOURCE and source_report["parent_sha256"]==ANCESTOR and source_report["physical_units"]==25 and source_report["whole_parent_byte_inverse"]is True,"actual retained source identity and partition")
 parsed=build.parse_source(raw);old=build.parse_source(parent)["definitions"];new=parsed["definitions"]
 changed={x["name"]for x in derivation["changed_functions"]};added={x["name"]for x in derivation["added_functions"]}
 need(parsed["functions"]==1271 and len(old)==1271 and changed=={"native_targeted_grad_error_single_request"}and not added,"whole actual single function two-instruction predicate change")
 suffix=b"".join(read(Path(x["path"]),x["sha256"])for x in sorted(derivation["added_functions"],key=lambda x:x["name"]))
 need(suffix==b"","no added function suffix")
 restored=raw
 for row in reversed(derivation["changed_functions"]):
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(before==old[row["name"]]and after==new[row["name"]],"full source bodies")
  inverse=after.decode()
  for edit in reversed(row["edits"]):
   need(inverse.count(edit["after"])==edit["count"],"full body inverse occurrence");inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
  need(inverse.encode()==before and restored.count(after)==1,"whole before/after inverse")
  restored=restored.replace(after,before,1)
 need(restored==parent and set(new)==set(old)|added and {n for n in old if old[n]!=new[n]}==changed and len(old)-len(changed)==1270,"entire bb89 parent inverse and1270 unchanged functions")
 need(read(S/"owners.hepta",build.SUPPORT["owners"])==read(N/"owners.hepta",build.SUPPORT["owners"]),"original caff owners complete unchanged")
 need(read(S/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")==read(N/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"),"original commit/reply implementation unchanged")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","retained1271_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","retained1271_original_signatures")
 support={};sigs=provider.signatures(new,support)
 for path,contents in support.items():need(read(path,sha(contents))==contents,"all original signature support")
 for body in new.values():alpha.audit(body,sigs,True);need(max(len(b["parameters"])for b in alpha.parse(body,sigs)["blocks"])<=16,"original16 block parameter limit")
 read(S/"all-function-ssa.json","c6557786a35fbc92011ded9c8fdcd18af3f137af65e93cac90315236648b1a4f")
 read(S/"input-inventory.json","f92a1d9d6b22c98a6e6202bc39cd20e8cc82df06c79fa6af803cfabd28495d41")
 read(S/"actual-authority-raw-v1.json","8d2e8479dee2cf409c6134a64ca64a6b039bba03136a078c79b39315917c2120")
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"]);owners=read(S/"owners.hepta",build.SUPPORT["owners"])
 read(S/"actual-retention-release-gate-proof.json","00c49345d78bc6d03e362987443029e44e0bd10ed6c5fda73c2885a005f51010")
 units=part.partition(raw,rng,owners,"targeted_retaintrue1271")
 src=O/"source";src.mkdir();(src/"units").mkdir()
 write(src/"runtime.hepta",raw)
 for name,unit in units:write(src/"units"/(name+".hepta"),unit)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-retaintrue1271-original-partition-compiler-only",runtime=dict(path="runtime.hepta",sha256=SOURCE,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=name,path="units/"+name+".hepta",sha256=sha(unit))for name,unit in units])
 save(src/"manifest.json",manifest)
 runtime,validated,summary=build.check_sources(manifest,src,read)
 need(runtime==raw and len(validated)==len(units)==25 and summary==source_report["partition_summary"],"all original25 partition sources complete")
 save(O/"partition-and-identity.json",dict(status="PASS_ORIGINAL_COMPLETE_PARSER_AND_PARTITION",source_sha256=SOURCE,functions=1271,whole_bb89_retained1271_inverse=True,summary=summary,original_limits=build.LIMITS))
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
 result=dict(status="PASS_RETAINTRUE1271_ALL_ORIGINAL_PHYSICAL_COMPILER_UNITS_ONLY",source_sha256=SOURCE,parent_sha256=ANCESTOR,whole_bb89_retained1271_source_inverse=True,changed_functions=sorted(changed),added_functions=sorted(added),functions=1271,blocks=parsed["blocks"],units=len(validated),original_build_sha256=BUILD,original_partition_sha256=PARTITION,compiler_sha256=COMPILER,original_limits=build.LIMITS,processes=PROCESSES,complete_generic_summary=summary,input_manifest={str(p):dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},all_inputs_unchanged=True,unchanged_complete_functions=1270,model_executed=False,model_result_transferred=False,linker_executed=False,native_runtime_executed=False,objects_reused_by_cold_build=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),processes=PROCESSES,native_runtime_executed=False,linker_executed=False))
  raise
