#!/usr/bin/env python3
"""Compile the independent c5e entry successor; no inherited compiler or model credit."""
import hashlib,importlib.util,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
D=B/"continuation-inputs/compile-negative-softmax1265-targeted-entry-v1.derivation.json"
O=B/"negative-softmax1265-targeted-entry-v1/compiler-v1"
S=B/"negative-softmax1265-targeted-entry-v1/source-v1"
ANCESTOR="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
SOURCE="5706715a756134ef1badb1c1e09aa07a6a59e530a7d0194f007f1754b08ae580"
FAMILY="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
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
def verify_original_driver_inverse():
 own=read(Path(__file__).resolve());record=json.loads(read(D))
 need(record["original_sha256"]=="fe04d0aa05bde525034e9dcda9081b8b2b580cf8f913b5f73d0579747dedf328"and record["derived_sha256"]==sha(own),"whole compiler driver identities")
 recovered=own.decode()
 for edit in reversed(record["edits"]):
  need(edit["after"]and recovered.count(edit["after"])==1,"unique whole driver reverse edit")
  recovered=recovered.replace(edit["after"],edit["before"],1)
 original=read(B/"continuation-inputs/compile-single-owner-targeted-subset1251-v1.py",record["original_sha256"])
 need(recovered.encode()==original,"complete original compiler driver byte inverse")
 forward=original.decode()
 for edit in record["edits"]:
  need(edit["before"]and forward.count(edit["before"])==1,"unique whole driver forward edit")
  forward=forward.replace(edit["before"],edit["after"],1)
 need(forward.encode()==own,"whole driver forward roundtrip")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 O.mkdir(parents=True,exist_ok=False);verify_original_driver_inverse()
 build=module(T/"build.py",BUILD,"subset1251_fixed_original_build")
 part=module(T/"partition.py",PARTITION,"subset1251_fixed_original_partition")
 need(part.build.LIMITS==build.LIMITS and build.COMPILER==COMPILER and build.LIMITS["parameters"]==16,"unchanged original native compiler/partition limits")
 raw=read(S/"aggregate.hepta",SOURCE);parent=read(S/"complete-parent.hepta",ANCESTOR)
 need(read(B/"negative-softmax1251-composition-v1/aggregate.hepta",ANCESTOR)==parent,"complete actual c5e parent")
 evidence=json.loads(read(S/"report.json","4bc572e599f518d3b22a874c48c9680466b562b20cd3a066db7aeee1baadea12"))
 derivation=json.loads(read(S/"complete-derivation.json","aa383453f17a66f23b4824e20c481279611bf1ae699ed14805ce12ee95020dd9"))
 need(evidence["source_sha256"]==SOURCE and evidence["parent_sha256"]==ANCESTOR and evidence["functions"]==1265 and evidence["unchanged_parent_functions"]==1250 and evidence["changed_functions"]==["command"]and evidence["original_neg_variants"]==18 and evidence["original_neg_refusals"]==36 and evidence["compiler_executed"]is False,"precise independent source-only result")
 need(derivation["candidate_sha256"]==SOURCE and derivation["parent_sha256"]==ANCESTOR and derivation["imported_family_source_sha256"]==FAMILY and derivation["whole_parent_byte_inverse"]is True,"complete identity and body inverse")
 parsed=build.parse_source(raw);before=build.parse_source(parent)
 need(parsed["functions"]==1265 and before["functions"]==1251 and parsed["blocks"]==16881,"entire candidate and distinct whole parent")
 fixed=read(B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi/aggregate.hepta",FAMILY);fixed_defs=build.parse_source(fixed)["definitions"]
 additions=derivation["added"];names=[row["name"]for row in additions]
 need(len(names)==len(set(names))==14 and set(names).isdisjoint(before["definitions"]),"exact new entry family absent from c5e")
 tail=b"".join(row["complete_body"].encode()for row in additions)
 need(raw.endswith(tail),"whole fourteen-body suffix")
 for row in additions:need(parsed["definitions"][row["name"]]==row["complete_body"].encode()==fixed_defs[row["name"]],"every entire imported repaired body")
 need(len(derivation["changed"])==1 and derivation["changed"][0]["name"]=="command","one declared original body change")
 change=derivation["changed"][0];prior=change["before"].encode();actual=change["after"].encode()
 need(prior==before["definitions"]["command"]and actual==parsed["definitions"]["command"]==fixed_defs["command"],"whole old/new command bytes")
 remaining=raw[:-len(tail)];need(remaining.count(actual)==1,"unique new complete command")
 recovered=remaining.replace(actual,prior,1)
 need(recovered==parent and parent.count(prior)==1 and parent.replace(prior,actual,1)+tail==raw,"complete c5e bidirectional inverse")
 need(set(parsed["definitions"])==set(before["definitions"])|set(names)and {n for n in before["definitions"]if before["definitions"][n]!=parsed["definitions"][n]}=={"command"},"all1250 other parent functions complete and unchanged")
 need(parsed["definitions"]["targeted_grad_previous_command"]==prior.replace(b"fn command(",b"fn targeted_grad_previous_command(",1),"entire current-parent command alias")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","c5e1265_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","c5e1265_original_signatures")
 support={};sigs=provider.signatures(parsed["definitions"],support)
 for path,contents in support.items():need(read(path,sha(contents))==contents,"all original signature support whole bytes")
 for body in parsed["definitions"].values():alpha.audit(body,sigs,True)
 private={"native_targeted_grad_"+n for n in ("execute","mark","cone","apply","capture")}
 need(all(sum(t=="mutbuf"for t in sigs[n][0])==1 for n in private),"five private APIs each have one actual mutable Owner capability")
 read(S/"input-inventory.json","df78c9c35f85d78741fd3cb0f29fd0d0ece3d107f87620e7f3e1e7565ce12322")
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"]);owners=read(T/"source/units/owners.hepta",build.SUPPORT["owners"])
 units=part.partition(raw,rng,owners,"negative_softmax1265")
 src=O/"source";src.mkdir();(src/"units").mkdir()
 write(src/"runtime.hepta",raw)
 for name,unit in units:write(src/"units"/(name+".hepta"),unit)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="negative-softmax1265-repaired-entry-original-partition-compiler-only",runtime=dict(path="runtime.hepta",sha256=SOURCE,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=name,path="units/"+name+".hepta",sha256=sha(unit))for name,unit in units])
 save(src/"manifest.json",manifest)
 runtime,validated,summary=build.check_sources(manifest,src,read)
 need(runtime==raw and len(validated)==len(units) and len(validated)>=3,"all original partition sources complete")
 save(O/"partition-and-identity.json",dict(status="PASS_ORIGINAL_COMPLETE_PARSER_AND_PARTITION",source_sha256=SOURCE,functions=1265,whole_c5e_inverse=True,summary=summary,original_limits=build.LIMITS))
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
 result=dict(status="PASS_INDEPENDENT_C5E_TARGETED1265_ALL_PHYSICAL_COMPILER_UNITS_ONLY",source_sha256=SOURCE,parent_sha256=ANCESTOR,imported_family_source_sha256=FAMILY,whole_c5e_source_inverse=True,changed_functions=["command"],added_functions=names,unchanged_parent_functions=1250,functions=1265,blocks=parsed["blocks"],units=len(validated),original_build_sha256=BUILD,original_partition_sha256=PARTITION,compiler_sha256=COMPILER,original_limits=build.LIMITS,processes=PROCESSES,complete_generic_summary=summary,input_manifest={str(p):dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},all_inputs_unchanged=True,model_executed=False,model_result_transferred=False,prior_compiler_qualification_transferred=False,linker_executed=False,native_runtime_executed=False,cold_executed=False,objects_reused_by_cold_build=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),processes=PROCESSES,native_runtime_executed=False,linker_executed=False))
  raise
