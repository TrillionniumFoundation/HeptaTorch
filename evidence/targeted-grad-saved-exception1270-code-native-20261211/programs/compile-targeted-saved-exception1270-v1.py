#!/usr/bin/env python3
"""Compile every actual physical unit of the independent Saved-exception support."""
import hashlib,importlib.util,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
O=B/"targeted-grad-execution-errors-draft-v1/compiler-v1"
X=B/"targeted-grad-execution-errors-draft-v1/source-v2"
E_SOURCE="caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b"
D=B/"targeted-grad-intermediate-draft-v1/source-v2"
S=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
ANCESTOR="65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856"
SINGLE_OWNER_SOURCE="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
SOURCE="7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8"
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
 actual=read(S/"aggregate.hepta",SINGLE_OWNER_SOURCE);whole_before=read(S/"complete-parent.hepta",ANCESTOR)
 need(whole_before==raw and repair["source_sha256"]==SINGLE_OWNER_SOURCE and repair["parent_sha256"]==ANCESTOR and repair["ancestor_591b_sha256"]==PARENT and repair["unchanged_complete_functions"]==1245 and repair["private_callsite_count"]==5 and repair["mutable_edge_count"]==119,"actual six-body repair and complete same-Owner domain")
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
 # Independent intermediate routing admission, followed by the unchanged native compiler loop.
 intermediate_report=json.loads(read(D/"report.json","d73539b797d3b25eb31f2674dcef654373572a458c2207acc96130f12b470f09"))
 authority=json.loads(read(D/"authoritative-terminal.json","dfabd2b429df17df8cf3d7814a76ab9b5371a24ef81de678d310150378da9dbc"))
 output=json.loads(read(D/"authoritative-output.json","593b2961e628c493dc5d5a2c1193eba70c8d64e71a88ae06f017a4461b1e3893"))
 need(authority["job_id"]=="1a26613963b-10ced-9d27" and authority["state"]=="succeeded" and authority["exit_code"]==0 and authority["output_complete"]is True and authority["output_durable"]is True and authority["terminal_publication_confirmed"]is True and authority["timed_out"]is False and authority["cancelled"]is False,"actual source terminal")
 need(output["job_id"]==authority["job_id"],"same original source process")
 for stream in ("stdout","stderr"):
  item=output[stream];raw_log=bytes.fromhex(item["bytes_hex"])
  need(item["offset"]==0 and item["eof"]is True and item["size"]==item["next_offset"]==len(raw_log)and raw_log==item["text"].encode()and authority["log_bytes"][stream]["seen"]==authority["log_bytes"][stream]["stored"]==len(raw_log)and authority["log_synced"][stream]is True and authority["log_truncated"][stream]is False and authority["log_errors"][stream]is None,"complete actual source log")
 need(output["stderr"]["text"]=="" and json.loads(output["stdout"]["text"])==intermediate_report,"actual full source report emitted by original task")
 intermediate_d=json.loads(read(D/"whole-source-derivation.json","cd2c7e4b713b6c0355355563e14c3e32c862b5a73c90f7ff51c628f85c22c075"))
 intermediate=read(D/"aggregate.hepta",SOURCE)
 need(read(D/"complete-parent.hepta",SINGLE_OWNER_SOURCE)==actual,"entire frozen5bc parent")
 intermediate_parsed=build.parse_source(intermediate)
 need(intermediate_report["source_sha256"]==SOURCE and intermediate_report["parent_sha256"]==SINGLE_OWNER_SOURCE and intermediate_report["functions"]==1265 and intermediate_report["unchanged_complete_functions"]==1243,"actual intermediate complete source report")
 need(intermediate_d["source_sha256"]==SOURCE and intermediate_d["parent_sha256"]==SINGLE_OWNER_SOURCE and len(intermediate_d["changed_functions"])==8 and len(intermediate_d["added_functions"])==14,"exact8 changed14 added")
 added_names=[];whole_added=[]
 for row in intermediate_d["added_functions"]:
  name=row["name"];need(row["path"]==str(D/"added"/(name+".hepta")),"exact whole new helper path")
  body=read(row["path"],row["sha256"]);need(len(body)==row["bytes"]and body==intermediate_parsed["definitions"][name]and name not in candidate["definitions"],"entire added body")
  added_names.append(name);whole_added.append(body)
 need(added_names==sorted(added_names),"deterministic whole helper order")
 added_suffix=b"".join(whole_added);need(intermediate.endswith(added_suffix),"complete actual appended helper suffix")
 inverse=intermediate[:-len(added_suffix)]
 intermediate_changed=[]
 for row in intermediate_d["changed_functions"]:
  name=row["name"];intermediate_changed.append(name)
  need(row["before"]["path"]==str(D/"before"/(name+".hepta"))and row["after"]["path"]==str(D/"after"/(name+".hepta")),"all exact changed-body paths")
  before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"])
  need(before==candidate["definitions"][name]and after==intermediate_parsed["definitions"][name]and len(before)==row["before"]["bytes"]and len(after)==row["after"]["bytes"],"all eight entire before/after bodies")
  need(inverse.count(after)==1,"entire new body unique");inverse=inverse.replace(after,before,1)
 need(inverse==actual and set(intermediate_parsed["definitions"])==set(candidate["definitions"])|set(added_names),"independent complete5bc inverse")
 need({n for n in candidate["definitions"]if candidate["definitions"][n]!=intermediate_parsed["definitions"][n]}==set(intermediate_changed),"all1243 untouched function bytes")
 clone_rows=json.loads(read(D/"whole-clone-derivations.json","5a749a8c5d54344af920285a34a363ece8f8d3829c710848d38ba56f4b4f9931"))
 need(len(clone_rows)==3,"all three exact original private control clones")
 for row in clone_rows:
  before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"]);text=after.decode()
  need(before==candidate["definitions"][row["original_name"]]and after==intermediate_parsed["definitions"][row["derived_name"]],"complete source clone bindings")
  for edit in reversed(row["edits"]):
   need(text.count(edit["after"])==edit["count"],"complete context threading inverse")
   text=text.replace(edit["after"],edit["before"],edit["count"])
  need(text.encode()==before,"entire original global control body restored")
 routing=json.loads(read(D/"routing-and-lifetime-contract.json","4e07d8464179eff2a1fcc175a0a7ea1eb4a76c997e84314c90ab9040a4bf0791"))
 need(routing["retained_intermediate_rounds_explicitly_unsupported"]==200 and routing["full_reference_cases"]==250 and routing["full_reference_rounds"]==1000 and routing["epochs_not_cleared_for_unrequested_ancestors"]is True and routing["full_original_scratch_cleanup_including_unrequested_nodes"]is True,"full original reference and scratch scope")
 intermediate_support={};intermediate_sigs=provider.signatures(intermediate_parsed["definitions"],intermediate_support)
 need(intermediate_support==new_support,"whole original compiler support")
 for body in intermediate_parsed["definitions"].values():alpha.audit(body,intermediate_sigs,True)
 read(D/"all-function-ssa.json","c6fc407c11cfb97f470601be9c1a950dff33f0d558ddeaa340f5d825b9cd7e9a")
 read(D/"input-inventory.json","e2d70cbbfbde162ae3a6018b69597d8bfb051e6ae278ca8f547c2cb516b94719")
 need(intermediate_parsed["functions"]==1265 and intermediate_parsed["blocks"]==16899,"actual complete intermediate source parser")
 raw=intermediate;parsed=intermediate_parsed
 # Begin independent Saved-exception full source/support/build admission.
 error_report=json.loads(read(X/"report.json","c64b5faefa80af87ba5e08cd80a3c9a69b4cb4844f7d51a621e6385b29d1c20a"))
 error_d=json.loads(read(X/"whole-source-derivation.json","443cbe6484bc74da58739c63fed1e8831d34236b7294060ec0331f4ab61d51c2"))
 error_raw=read(X/"aggregate.hepta",E_SOURCE);error_parsed=build.parse_source(error_raw)
 need(read(X/"complete-parent.hepta",SOURCE)==raw and error_report["parent_sha256"]==SOURCE and error_report["source_sha256"]==E_SOURCE and error_report["functions"]==1270,"entire actual7de parent")
 error_changed=[];error_added=[];suffix=[]
 for row in error_d["added_functions"]:
  name=row["name"];body=read(row["path"],row["sha256"])
  need(row["path"]==str(X/"added"/(name+".hepta"))and body==error_parsed["definitions"][name]and name not in parsed["definitions"],"all five exact added helpers")
  error_added.append(name);suffix.append(body)
 suffix=b"".join(suffix);need(error_raw.endswith(suffix),"whole five-helper suffix")
 recovered=error_raw[:-len(suffix)]
 for row in error_d["changed_functions"]:
  name=row["name"];before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"])
  need(before==parsed["definitions"][name]and after==error_parsed["definitions"][name]and recovered.count(after)==1,"all complete before/after bodies")
  recovered=recovered.replace(after,before,1);error_changed.append(name)
 need(len(error_changed)==4 and len(error_added)==5 and recovered==raw and set(error_parsed["definitions"])==set(parsed["definitions"])|set(error_added),"whole7de inverse and all1261 untouched bodies")
 need({n for n in parsed["definitions"]if parsed["definitions"][n]!=error_parsed["definitions"][n]}==set(error_changed),"precise complete changed set")
 error_support={};error_sigs=provider.signatures(error_parsed["definitions"],error_support)
 need(error_support==new_support,"original core external ABI support")
 for body in error_parsed["definitions"].values():alpha.audit(body,error_sigs,True)
 support_d=json.loads(read(X/"complete-support-and-build-derivation.json","cccd3bccc3f22f4cd6f1ad2df3083cf591cc0daf3a162f1d98720ae4b3eac08e"))
 need([x["role"]for x in support_d["files"]]==["owners","build"],"exact explicit support changes")
 support_raw={}
 for row in support_d["files"]:
  before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"]);text=after.decode()
  for e in reversed(row["edits"]):
   need(text.count(e["after"])==e["count"],"whole support inverse occurrence");text=text.replace(e["after"],e["before"],e["count"])
  need(text.encode()==before,"entire original support/build restored");support_raw[row["role"]]=(before,after)
 need(support_raw["owners"][0]==read(T/"source/units/owners.hepta",build.SUPPORT["owners"])and support_raw["build"][0]==read(T/"build.py",BUILD),"global originals unchanged")
 terminal=json.loads(read(X/"authoritative-terminal.json","00f854ad2f67443fd7cfadd9a3f3ac0d33ff597262ebe1bd24ce0e932638565a"))
 output=json.loads(read(X/"authoritative-output.json","12cc53550829b9747c83482ae2c4e74a9984cdd23833498970987922850db67c"))
 need(terminal["job_id"]==output["job_id"]=="1a2663ef27e-10ced-a0f3"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual source authority")
 for stream in ("stdout","stderr"):
  item=output[stream];data=bytes.fromhex(item["bytes_hex"])
  need(data==item["text"].encode()and item["offset"]==0 and item["eof"]is True and item["size"]==item["next_offset"]==len(data)and terminal["log_bytes"][stream]["seen"]==terminal["log_bytes"][stream]["stored"]==len(data)and terminal["log_errors"][stream]is None and terminal["log_truncated"][stream]is False and terminal["log_synced"][stream]is True,"whole original source logs")
 need(output["stderr"]["text"]==""and json.loads(output["stdout"]["text"])==error_report,"complete report actually emitted")
 generator_d=json.loads(read(B/"continuation-inputs/derive-targeted-grad-saved-exception-commit-v2-derivation.json"))
 generator=read(X/"generator.py","a64ff51db08c0e7c477892ceb718241c9803c3f00840e9423ae7c5e4eace5b3c")
 need(generator_d["derived_sha256"]==sha(generator),"actual source generator whole identity")
 inverse_generator=generator.decode()
 for e in reversed(generator_d["edits"]):
  need(inverse_generator.count(e["after"])==e["count"],"entire generator inverse occurrence");inverse_generator=inverse_generator.replace(e["after"],e["before"],e["count"])
 need(inverse_generator.encode()==read(generator_d["original_path"],generator_d["original_sha256"]),"whole failed V1 generator preserved")
 build=module(X/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","targeted_saved_error_explicit_build")
 part=module(X/"partition.py",PARTITION,"targeted_saved_error_original_partition")
 need(build.LIMITS==support_d["original_limits"]and part.build.LIMITS==build.LIMITS and build.COMPILER==COMPILER and build.LIMITS["parameters"]==16,"all original physical compiler budgets")
 need(build.SUPPORT["owners"]=="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e","exact explicit new owners pin")
 contract=json.loads(read(X/"execution-error-contract.json","03fb951075367da14c0fa6d50fb28829b6a48f9c78bc5f9785b123fc71a7699e"))
 need(contract["other_errors_whole_transaction_rollback"]is True and contract["whole_reference_cases"]==250 and contract["whole_reference_rounds"]==1000 and contract["retained_intermediate_rounds_unsupported"]==200,"original reference and bounded exception scope")
 read(X/"all-function-ssa.json","cf8a27ec6829bb34dc0c61e0af0487ca9d94992e614de7e47833ab4ee49b2254")
 read(X/"input-inventory.json","afb9a10cdb4ada2f6c56969aa3c14f67d1bc6d8a672b0dfb5ede572430e571a7")
 raw=error_raw;parsed=error_parsed
 # End independent Saved-exception full source/support/build admission.
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"]);owners=read(X/"owners.hepta",build.SUPPORT["owners"])
 units=part.partition(raw,rng,owners,"targeted_saved_error1270")
 src=O/"source";src.mkdir();(src/"units").mkdir()
 write(src/"runtime.hepta",raw)
 for name,unit in units:write(src/"units"/(name+".hepta"),unit)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-saved-exception1270-independent-support-compiler-only",runtime=dict(path="runtime.hepta",sha256=E_SOURCE,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=name,path="units/"+name+".hepta",sha256=sha(unit))for name,unit in units])
 save(src/"manifest.json",manifest)
 runtime,validated,summary=build.check_sources(manifest,src,read)
 need(runtime==raw and len(validated)==len(units) and len(validated)>=3,"all original partition sources complete")
 save(O/"partition-and-identity.json",dict(status="PASS_ORIGINAL_COMPLETE_PARSER_AND_PARTITION",source_sha256=E_SOURCE,functions=1270,whole7de_inverse=True,whole5bc_inverse=True,whole591b_inverse=True,summary=summary,original_limits=build.LIMITS))
 compiler=read(CP,COMPILER);exe=O/"stack-module-compiler";write(exe,compiler);exe.chmod(0o500)
 objects=O/"objects";objects.mkdir()
 print(json.dumps(dict(stage="all-physical-units",source_sha256=E_SOURCE,units=len(validated),per_unit_timeout_seconds=120)),flush=True)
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
 result=dict(status="PASS_TARGETED_SAVED_EXCEPTION1270_ALL_ORIGINAL_PHYSICAL_COMPILER_UNITS_ONLY",source_sha256=E_SOURCE,parent_sha256=SOURCE,owners_sha256=build.SUPPORT["owners"],independent_build_sha256=sha(support_raw["build"][1]),whole7de_source_inverse=True,normalized_ancestor_sha256=ANCESTOR,ancestor_591b_sha256=PARENT,whole65bb_source_inverse=True,whole5bc_source_inverse=True,changed_functions=error_changed,added_functions=error_added,functions=1270,blocks=parsed["blocks"],units=len(validated),original_build_sha256=BUILD,original_partition_sha256=PARTITION,compiler_sha256=COMPILER,original_limits=build.LIMITS,processes=PROCESSES,complete_generic_summary=summary,input_manifest={str(p):dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},all_inputs_unchanged=True,whole591b_source_inverse=True,model_executed=False,model_result_transferred=False,linker_executed=False,native_runtime_executed=False,objects_reused_by_cold_build=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=E_SOURCE,traceback=traceback.format_exc(),processes=PROCESSES,native_runtime_executed=False,linker_executed=False))
  raise
