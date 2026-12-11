#!/usr/bin/env python3
"""Replay all250 frozen caff1270 model cases through its real independent owners step."""
import hashlib,importlib.util,json,lzma,os,signal,stat,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
M=B/"targeted-grad-execution-errors-draft-v1/model-v1"
BUILD=B/"targeted-grad-execution-errors-draft-v1/native-build-v1"
N=B/"integrated-view-saved1177/rrelu-qualification-v1/execution/native"
O=B/"targeted-grad-execution-errors-draft-v1/native-replay-v1"
S=B/"targeted-grad-execution-errors-draft-v1/source-v2"
ERROR_CONTRACT=B/"targeted-grad-subset-leaves-draft-v1/native-error-response-contract-v1"
ORIGINAL_REPLAY=B/"targeted-grad-subset-leaves-draft-v1/native-model-replay-single-owner-v1"
RESPONSE_DERIVATIONS=[]
SOURCE="caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b"
IMAGE="670de724394902849360f2c846db0d7196678aadf71a00605fdb98ca1f425472"
WATCH={};OWNERS={};NATIVE=None;EVENTS=None;CURRENT="admission";DONE=[]
OWNERS_SHA="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size,"complete stable regular input "+str(path))
 digest=sha(raw);need(pin is None or digest==pin,"complete input SHA "+str(path))
 row=dict(bytes=len(raw),sha256=digest);need(str(path)not in WATCH or WATCH[str(path)]==row,"one complete input identity")
 WATCH[str(path)]=row;return raw
def write(path,raw):
 with path.open("xb")as f:f.write(raw)
def save(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__);return mod
def relative(root,name):
 need(isinstance(name,str)and name and not Path(name).is_absolute()and ".."not in Path(name).parts and str(Path(name))==name,"normalized original relative path")
 return root/name
def packed_owner(path,digest):
 packed=read(path);raw=lzma.decompress(packed);need(sha(raw)==digest and len(raw)<=64*(1<<20),"complete expected decoded Owner");return raw
def original_owner(row,phase):
 info=row[phase];packed=read(relative(N,info["path"]),info["compressed_sha256"]);raw=lzma.decompress(packed)
 need(len(packed)==info["compressed_bytes"]and len(raw)==info["bytes"]and sha(raw)==info["sha256"],"complete original public-prelude Owner");return raw
def retain_owner(observation):
 raw=observation["bytes"];digest=sha(raw)
 if digest not in OWNERS:
  packed=lzma.compress(raw,preset=1);need(lzma.decompress(packed)==raw,"whole actual Owner archive roundtrip")
  path=O/"owners"/(digest+".xz");write(path,packed)
  OWNERS[digest]=dict(path=str(path.relative_to(O)),bytes=len(raw),sha256=digest,compressed_bytes=len(packed),compressed_sha256=sha(packed))
 return dict(OWNERS[digest],pointer=observation["pointer"],length=observation["length"],live=observation["live"])
def exchange(label,request,expected_response,expected_before,expected_after,expected_status):
 global CURRENT
 CURRENT=label;before=NATIVE.owner();before_record=retain_owner(before)
 response=NATIVE.exchange(request);after=NATIVE.owner();after_record=retain_owner(after)
 actual_status=struct.unpack_from("<Q",response,24)[0]if len(response)>=32 else None
 checks=dict(before_Owner_equal=before["bytes"]==expected_before,response_equal=response==expected_response,committed_Owner_equal=after["bytes"]==expected_after,status_equal=actual_status==expected_status)
 event=dict(label=label,frame=NATIVE.frames,pid=NATIVE.pid,request_bytes=len(request),request_sha256=sha(request),response_bytes=len(response),response_sha256=sha(response),expected_response_sha256=sha(expected_response),before=before_record,after=after_record,expected_before_sha256=sha(expected_before),expected_after_sha256=sha(expected_after),actual_status=actual_status,expected_status=expected_status,checks=checks)
 EVENTS.write(json.dumps(event,sort_keys=True,allow_nan=False)+"\n");EVENTS.flush()
 if not all(checks.values()):
  save(NATIVE.directory/"first-difference.json",event);write(NATIVE.directory/"expected-response.bin",expected_response)
  for name,raw in (("expected-before",expected_before),("expected-after",expected_after)):write(NATIVE.directory/(name+".owner.xz"),lzma.compress(raw,preset=1))
 need(all(checks.values()),"whole actual native response and committed Owner match: "+label)
 return event
def authority(directory,terminal_sha,output_sha,job):
 terminal=json.loads(read(directory/"authoritative-terminal.json",terminal_sha));output=json.loads(read(directory/"authoritative-output.json",output_sha))
 need(terminal["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual complete original job authority")
 need(output["job_id"]==job,"same original output identity")
 for stream in ("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["next_offset"]==row["size"]==len(raw) and raw==row["text"].encode(),"entire original output bytes and EOF")
  need(terminal["log_bytes"][stream]["seen"]==terminal["log_bytes"][stream]["stored"]==len(raw) and terminal["log_synced"][stream]is True and terminal["log_truncated"][stream]is False and terminal["log_errors"][stream]is None,"confirmed durable full original output")
 need(output["stderr"]["size"]==0,"empty original stderr")
 return terminal,output
def admit_complete_observer_inverse():
 original=read(B/"continuation-inputs/replay-single-owner1251-native-model250-v2.py","34106406dd24c98119926a1f1d623815f49f070674dcd6d19141cf7561c1a4a3")
 current=read(Path(__file__).resolve());d_raw=read(Path(__file__).with_name(Path(__file__).stem+"-derivation.json"));d=json.loads(d_raw)
 need(d["original_sha256"]==sha(original) and d["candidate_sha256"]==sha(current),"whole original native observer identities")
 inverse=current.decode()
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"complete native observer inverse occurrence")
  inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"whole original V2 native observer restored")
 write(O/"complete-original-native-observer-v2.py",original);write(O/"complete-new-observer-derivation.json",d_raw)
 prior=json.loads(read(B/"targeted-grad-subset-leaves-draft-v1/native-model-replay-single-owner-v2/root-actual-terminal-and-output-v1.json","cfab52d73b9b8961df8ba632062d794f1a2a83a4635de02d9f9dff957589e4a9"))
 need(prior["original_launch_arguments"]["timeout_seconds"]==7200,"actual original native replay outer budget")
 proof=json.loads(read(S/"whole-source-derivation.json","443cbe6484bc74da58739c63fed1e8831d34236b7294060ec0331f4ab61d51c2"))
 source=read(S/"aggregate.hepta",SOURCE);inverse=source
 need(proof["source_sha256"]==SOURCE and proof["functions"]==1270 and len(proof["changed_functions"])==4 and len(proof["added_functions"])==5,"all independent HIA definitions")
 for row in proof["changed_functions"]:
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(len(before)==row["before"]["bytes"] and len(after)==row["after"]["bytes"] and inverse.count(after)==1,"whole HIA changed body inverse")
  inverse=inverse.replace(after,before,1)
 for row in proof["added_functions"]:
  added=read(Path(row["path"]),row["sha256"]);need(len(added)==row["bytes"] and inverse.count(added)==1,"whole HIA added body inverse")
  inverse=inverse.replace(added,b"",1)
 need(inverse==read(Path(proof["parent_path"]),proof["parent_sha256"]),"complete frozen7de source restored")
 support=json.loads(read(S/"complete-support-and-build-derivation.json","cccd3bccc3f22f4cd6f1ad2df3083cf591cc0daf3a162f1d98720ae4b3eac08e"))
 need(len(support["files"])==2 and support["changed_owners_functions"]==["step_impl"],"independent owners change scope")
 for row in support["files"]:
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"]);restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"exact support inverse count")
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(restored.encode()==before,"whole original owners and builder restored")
 read(S/"execution-error-contract.json","03fb951075367da14c0fa6d50fb28829b6a48f9c78bc5f9785b123fc71a7699e")
 read(B/"continuation-inputs/model-targeted-saved-exception-boundaries-v1.py","22c5735879503b73ae06ce3b0c679f03e753d100e9533a966a59f838dc7fa140")
 save(O/"independent-source-and-native-observer-admission.json",dict(source_sha256=SOURCE,owners_sha256=OWNERS_SHA,functions=1270,whole_source_inverse=True,whole_support_inverse=True,whole_original_observer_inverse=True,outer_timeout_seconds=7200,original_session_read_seconds=120,all_original_model_case_comparators_unchanged=True,OS_boundary_requires_actual_native_owner_and_response_equality=True))
def admit_native_error_contract():
 admit_complete_observer_inverse()
 parent_path=B/"continuation-inputs/replay-single-owner1251-native-model250-v1.py"
 parent_raw=read(parent_path,"7cd95dab32573d990ec68099b504602c002126dad91cd008b62862696627c6f5")
 self_path=B/"continuation-inputs/replay-single-owner1251-native-model250-v2.py"
 self_raw=read(self_path,"34106406dd24c98119926a1f1d623815f49f070674dcd6d19141cf7561c1a4a3");derivation_raw=read(self_path.with_name(self_path.stem+"-derivation.json"));derivation=json.loads(derivation_raw)
 need(derivation["original_sha256"]==sha(parent_raw)and derivation["candidate_sha256"]==sha(self_raw),"whole replay observer identities")
 restored=self_raw.decode()
 for edit in reversed(derivation["edits"]):
  need(restored.count(edit["after"])==1,"unique whole observer inverse")
  restored=restored.replace(edit["after"],edit["before"],1)
 need(restored.encode()==parent_raw,"entire original native V1 observer restored")
 write(O/"complete-original-replay-v1.py",parent_raw);write(O/"complete-observer-derivation.json",derivation_raw)
 report=json.loads(read(ERROR_CONTRACT/"report.json","9e38bf1d0eb8f27a140892645205607dc1a27e4dd61a05ac83811ab618b28ddc"))
 read(ERROR_CONTRACT/"root-actual-terminal-and-output-v1.json","a81c72899ddb7b2d116b316c48915f2308c4b477fc0c39b51d657b9f4a88a0a1")
 read(ORIGINAL_REPLAY/"root-actual-failure-terminal-and-output-v1.json","383fd0adf7997f204b1d0b009d38309a65b8204cc535466fda0766b0bc16abfb")
 builder=module(R/"tools/current_runtime/build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d","native_error_original_parser")
 source=read(B/"targeted-grad-execution-errors-draft-v1/compiler-v1/source/runtime.hepta",SOURCE)
 owners=read(S/"owners.hepta",OWNERS_SHA)
 need(owners==read(B/"targeted-grad-execution-errors-draft-v1/compiler-v1/source/units/owners.hepta",OWNERS_SHA),"complete actual compiled independent owners")
 runtime=builder.parse_source(source);support=builder.parse_source(owners,unit=True)
 need(runtime["functions"]==1270 and support["exports"]==["step","close"]and report["source_sha256"]=="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b","complete actual native contract source")
 definitions=dict(runtime["definitions"]);need(not(definitions.keys()&support["definitions"].keys()),"unique exact native definitions");definitions.update(support["definitions"])
 need(set(report["functions"])=={"entry","make_trial","mux_refuse_tensor","mux_request_kind","object_address","putw","reply_error","so_data_base","so_uget","step","step_impl","tensor_step"},"entire fixed native error path")
 for name,entry in report["functions"].items():
  raw=read(Path(entry["path"]),entry["sha256"]);need(len(raw)==entry["bytes"],"complete original function bytes "+name)
  if name=="step_impl":
   need(raw==read(S/"origins/complete-original-step_impl.hepta","66f462758208d64b7c090392359c2cecba47328cc0d730de2796a9e15acc1d0c") and definitions[name]==read(S/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"),"whole exact original and independent changed step")
  else:need(raw==definitions[name],"complete unchanged original native function "+name)
 need(report["reply_error_complete_callee_closure"]==["object_address","putw","reply_error","so_data_base","so_uget"],"complete reply_error helper closure")
 # Exact original step_impl.failed drops trial, calls reply_error, and returns original.
 # Exact reply_error writes four little-endian u64 words and returns 32.
 # putw maps these four offsets identically and writes all eight bytes of each word.
 failing_expected=read(ORIGINAL_REPLAY/"case-0003/expected-response.bin","a68df9fb6376df626df72591838bd85142553e4313a9d3d2e0a97f51374fefde")
 failing_transport=read(ORIGINAL_REPLAY/"case-0003/responses.frames.bin","19256a57baddd8634fd98d277e0188913b41be8df7a279f0a43ed4dba052aa15")
 offset=0;frames=[]
 while offset<len(failing_transport):
  need(offset+16<=len(failing_transport)and failing_transport[offset:offset+8]==b"HTOWNS01","complete retained native transport envelope")
  size=struct.unpack_from("<Q",failing_transport,offset+8)[0];end=offset+16+size;need(end<=len(failing_transport),"complete retained native frame")
  frames.append(failing_transport[offset+16:end]);offset=end
 need(len(frames)==36 and len(failing_expected)==64 and struct.unpack_from("<Q",failing_expected,24)[0]==7,"original complete V1 counterexample")
 canonical=struct.pack("<4Q",3688536413609874504,3,0,7)
 need(frames[-1]==canonical and failing_expected!=canonical,"exact source-derived 32-byte result explains retained native failure")
 save(O/"native-error-contract-admission.json",dict(source_sha256=SOURCE,owners_sha256=sha(owners),whole_original_functions=report["functions"],reply_error_callee_closure=report["reply_error_complete_callee_closure"],whole_original_replay_inverse=True,original_v1_failure_retained=True,failed_native_response_explained=True,native_response_equality_remains_whole_byte_equality=True,original_direct_entry_model_unchanged=True,nonzero_status_without_growth_retry_rule="ordinary errors discard trial; narrowly selected Saved6/10 after actual consumed prefix commit clean trial; reply_error always writes HTORSP03,version3,count0,status and returns32",success_rule="commit trial; return complete original direct-entry bytes",not_a_general_model_of_allocation_retries=True))
def native_step_expected_response(request,direct,before,trial,status,label,semantic):
 need(request[:8]==b"HTORCH03"and len(direct)>=32 and direct[:8]==b"HTORSP03"and struct.unpack_from("<Q",direct,8)[0]==3,"fixed complete tensor request and direct-entry response contract")
 direct_status=struct.unpack_from("<Q",direct,24)[0]
 if semantic:
  need(type(semantic)is bool and status in(6,10) and direct_status==0 and len(request)==96 and len(direct)==64,"exact semantic-error extents")
  q=struct.unpack("<12Q",request);r=struct.unpack("<8Q",direct)
  need(q[:4]==(int.from_bytes(b"HTORCH03","little"),1,96,0) and q[4]==142 and q[9]in(1,2) and q[10:]==(0,0),"single exact142 retainFalse domain")
  need(r==(3688536413609874504,3,1,0,142,status,0x5447534156454431,0),"complete private marker selected by source-bound owners step")
 else:need(direct_status==status,"entire ordinary direct-entry status preserved")
 if status==0:
  need(not semantic,"success cannot be a semantic exception")
  return direct
 if status==3:
  need(len(before)>=139296 and len(trial)>=64,"complete original state and growth hints")
  slots=struct.unpack_from("<Q",before,139264+16)[0];pool=struct.unpack_from("<Q",before,139264+24)[0]
  hint_slots=struct.unpack_from("<Q",trial,48)[0];hint_pool=struct.unpack_from("<Q",trial,56)[0]
  need(hint_slots<=slots and hint_pool<=pool,"allocation growth retry is outside this frozen direct-entry replay; never erase a required retry")
 canonical=struct.pack("<4Q",3688536413609874504,3,0,status)
 RESPONSE_DERIVATIONS.append(dict(label=label,status=status,direct_entry_bytes=len(direct),direct_entry_sha256=sha(direct),native_step_bytes=len(canonical),native_step_sha256=sha(canonical),original_reply_error_sha256="7773c67fa3f161dfb2f4bf5af1f28a57a498f2e008bd5db62a10618c4151954c",independent_step_impl_sha256="1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171",semantic_error_committed=semantic,committed_owner_sha256=sha(trial if semantic else before)))
 return canonical
def main():
 global NATIVE,EVENTS,CURRENT
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)and "torch"not in sys.modules,"pure isolated native replay coordinator")
 O.mkdir(parents=True,exist_ok=False);(O/"owners").mkdir();started=time.monotonic();read(Path(__file__).resolve());admit_native_error_contract()
 build=json.loads(read(BUILD/"report.json","d648e0cdb9fd35ad52d613901319eb869bb4eb53f02c0ecc79ed6244dce229f7"))
 authority(BUILD,"57c8a38d08da6daaffdebc058e2ac615db424ca0767cd9c8457332f9caf49afc","b14b066ceb5c6eb306b0474e4e47ff94a5b622c64bde5b6faa384b78693de4ad","1a26657af01-10ced-a2fb")
 need(build["status"]=="PASS_SAVED_EXCEPTION1270_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY" and build["functions"]==1270 and build["independent_build_sha256"]=="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","exact independently cold built1270")
 for path,entry in build["inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete actual cold build inputs")
 need(build["source_sha256"]==SOURCE and build["native_sha256"]==IMAGE and build["all25_complete_cold_objects_match_prior"]and build["runtime_executed"]is False,"actual same-source original cold build")
 read(BUILD/"cold/heptatorch",IMAGE);read(BUILD/"cold/build.json",build["actual_build_report_sha256"])
 model=json.loads(read(M/"report.json","94a5b8a2fd58a9d29f9be7bd4dd461a60422c0fbd8178660fd5874a2443be79c"))
 authority(M,"3cf668aff659fdd9a2176bf3525b943cf260a885edbbd26f96c46299cb66382f","9722d5f2e0c569d9bf092f9d04bbcc10bffe9b680105d2b23eb2720a129f2cbc","1a2664a4dc1-10ced-a1b5")
 need(model["status"]=="PASS_FULL_BOUNDED_MODEL_CENSUS_ONLY" and model["functions"]==1270 and model["independent_owners_sha256"]==OWNERS_SHA and model["semantic_error_commits"]==4,"actual source and support bound250model")
 read(B/"continuation-inputs/model-targeted-grad-saved-exception-v10.py","46c891b5e204616bdd89daca3e459f696c6e8b9ba233b43b06388d4383e3fe6e")
 need(model["source_sha256"]==SOURCE and len(model["cases"])==250 and not model["failures"]and model["round_classification"]["actual_recorded_rounds"]==1000,"complete exact-source original model")
 for path,entry in model["complete_inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every full original model source input")
 reference=[json.loads(line)for line in read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da").splitlines()]
 need(len(reference)==250,"entire unchanged original reference")
 wire=module(R/"tests/integer_tensor_review/wire/protocol.py","7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9","single_owner_original_wire")
 read(R/"tests/integer_tensor_review/wire/owner_client.py","dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
 need(wire.Session.read_exact.__defaults__==(120,),"original complete session read deadline")
 engine=module(B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py","9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894","fixed_model_original_public_prelude")
 transcript=engine.transcript();need(len(transcript)==25,"complete original prelude provenance")
 for path,entry in engine.watched.items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all original transcript inputs")
 prelude=[]
 for index,(row,request,response)in enumerate(transcript[:17]):
  before=original_owner(row,"before");after=original_owner(row,"after")
  prelude.append((index,request,response,before,after,struct.unpack_from("<Q",response,24)[0]))
 initial=original_owner(transcript[17][0],"before")
 need(sha(initial)=="68db141a96221458a51bbcb9e5297fd358d0d6652f2077d63e119d2baeb2b10f"and len(initial)==699024 and prelude[-1][4]==initial,"public first17 frames construct the exact modeled initial Owner")
 case_plan=[];expected_frames=0;expected_rounds=0;expected_semantic=0;expected_errors=0
 for index,summary in enumerate(model["cases"]):
  name="case-%04d"%index;need(summary["case"]==name,"all250 original case ordering")
  directory=M/name;case=json.loads(read(directory/"report.json",summary["report_sha256"]))
  need(case["status"]=="PASS_PURE_BOUNDED_CASE_ONLY"and len(case["frames"])==summary["frames"]and case["frames"][0]["before_owner_sha256"]==sha(initial),"complete per-case fixed frame catalog")
  need(json.loads(read(directory/"complete-original-reference.json"))==reference[index],"whole original case reference unchanged")
  expected_frames+=len(case["frames"]);expected_rounds+=sum(row["label"].startswith("targeted-round-")for row in case["frames"]);case_plan.append((index,name,directory,case))
  need(all(type(row["semantic_error_committed"])is bool for row in case["frames"]),"explicit semantic commit mode for every frame")
  expected_semantic+=sum(row["semantic_error_committed"]for row in case["frames"]);expected_errors+=sum(row["status"]!=0 for row in case["frames"])
 need(expected_frames==8604 and expected_rounds==1000 and expected_semantic==4,"complete recorded public frame, targeted-round and Saved-exception denominators")
 save(O/"admission.json",dict(source_sha256=SOURCE,native_sha256=IMAGE,model_report_sha256="94a5b8a2fd58a9d29f9be7bd4dd461a60422c0fbd8178660fd5874a2443be79c",cases=250,targeted_rounds=1000,model_frames=8604,public_prelude_frames_per_case=17,initial_owner_sha256=sha(initial),initial_owner_bytes=len(initial),only_public_requests_create_state=True,process_memory_writes=False,original_wire_and_owner_client_unchanged=True,original_model_predicates_unchanged=True,complete_two_cold_and800_source_qualification=False))
 completed_frames=0;completed_rounds=0;refusal_rollbacks=0;semantic_commits=0
 for index,name,directory,case in case_plan:
  CURRENT=name+"/start";native_dir=O/name;NATIVE=wire.Session(BUILD/"cold/heptatorch",directory=native_dir)
  EVENTS=(native_dir/"owner-events.jsonl").open("x")
  for number,request,response,before,after,status in prelude:exchange(name+"/public-prelude-%02d"%number,request,response,before,after,status)
  need(NATIVE.owner()["bytes"]==initial,"real public initialization equals fixed model input")
  for frame,row in enumerate(case["frames"]):
   stem="%04d-%s"%(frame,row["label"])
   request=read(directory/(stem+".request.bin"),row["request_sha256"]);expected=read(directory/(stem+".response.bin"),row["response_sha256"])
   before=packed_owner(directory/(stem+".before-owner.bin.xz"),row["before_owner_sha256"])
   trial=packed_owner(directory/(stem+".trial-owner.bin.xz"),row["trial_owner_sha256"])
   expected_status=struct.unpack_from("<Q",expected,24)[0];need(expected_status==row["status"],"entire recorded response status")
   semantic=row["semantic_error_committed"];need(type(semantic)is bool,"explicit frozen semantic-error mode")
   direct=read(directory/(stem+".direct-entry-response.bin"),row["direct_response_sha256"])
   committed=trial if expected_status==0 or semantic else before
   recorded_committed=packed_owner(directory/(stem+".committed-owner.bin.xz"),row["committed_model_owner_sha256"])
   need(recorded_committed==committed and sha(committed)==row["committed_model_owner_sha256"],"complete exact same-source model committed Owner")
   boundary=json.loads(read(directory/(stem+".actual-boundary.json")))
   direct_status=struct.unpack_from("<Q",direct,24)[0]
   expected_boundary=dict(status=expected_status,direct_status=direct_status,semantic_status=expected_status if semantic else 0,state_header_before_commit=0 if semantic else None,semantic_error_committed=semantic,committed=bool(expected_status==0 or semantic),rollback_exact=None if expected_status==0 or semantic else True)
   need(boundary==expected_boundary and row["semantic_status"]==expected_boundary["semantic_status"] and row["state_header_before_commit"]==expected_boundary["state_header_before_commit"],"whole exact actual HIA boundary record")
   native_expected=native_step_expected_response(request,direct,before,trial,expected_status,name+"/"+row["label"],semantic)
   need(native_expected==expected,"entire source-derived native response equals captured original reply_error or success response")
   exchange(name+"/"+row["label"],request,native_expected,before,committed,expected_status)
   completed_frames+=1;completed_rounds+=row["label"].startswith("targeted-round-");refusal_rollbacks+=bool(expected_status and not semantic);semantic_commits+=semantic
  EVENTS.close();EVENTS=None;NATIVE.finish()
  need(NATIVE.exit_code==0 and NATIVE.input is None and NATIVE.output is None and NATIVE.stderr is None,"real native process terminal and complete original EOF checks")
  summary=dict(case=name,pid=NATIVE.pid,exit_code=NATIVE.exit_code,native_frames=NATIVE.frames,model_frames=len(case["frames"]),public_prelude_frames=17,all_responses_equal=True,all_complete_owners_equal=True,transport_sha256=sha((native_dir/"transport.json").read_bytes()),owner_events_sha256=sha((native_dir/"owner-events.jsonl").read_bytes()))
  save(native_dir/"report.json",summary);DONE.append(summary);NATIVE=None
  if len(DONE)%10==0:print(json.dumps(dict(stage="actual-native-all250-fixed-model-replay",completed_cases=len(DONE),model_frames=completed_frames,targeted_rounds=completed_rounds,refusal_rollbacks=refusal_rollbacks)),flush=True)
 need(len(DONE)==250 and completed_frames==8604 and completed_rounds==1000 and semantic_commits==expected_semantic==4 and refusal_rollbacks+semantic_commits==expected_errors,"entire original replay and both exact error state transitions completed")
 for path,entry in list(WATCH.items()):need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete inputs unchanged through real native replay")
 save(O/"owners.json",OWNERS);save(O/"complete-inputs.json",WATCH);save(O/"complete-native-response-derivations.json",RESPONSE_DERIVATIONS)
 report=dict(status="PASS_SAVED_EXCEPTION1270_REAL_NATIVE_COMPLETE_MODEL_REPLAY_ONLY",response_equality_target="whole immutable original native step response",complete_original_direct_entry_outputs_retained=True,native_error_response_derivations=len(RESPONSE_DERIVATIONS),original_native_v1_failure_retained=True,whole_observer_v1_inverse=True,source_sha256=SOURCE,native_sha256=IMAGE,functions=1270,cases=250,targeted_rounds=1000,model_frames=completed_frames,public_prelude_frames=4250,total_native_frames=sum(row["native_frames"]for row in DONE),refusal_rollbacks=refusal_rollbacks,semantic_error_commits=semantic_commits,total_error_responses=refusal_rollbacks+semantic_commits,independent_owners_sha256=OWNERS_SHA,whole_original_observer_v2_inverse=True,model_classification_preserved=model["round_classification"],case_results=DONE,all_actual_response_bytes_equal=True,all_actual_before_and_committed_Owner_bytes_equal=True,all_processes_exited_zero=True,all_inputs_unchanged=True,inputs=len(WATCH),owners=len(OWNERS),only_public_requests_created_state=True,process_memory_writes=False,interpreter_executed=False,Torch_executed=False,original_unsupported_domain_unchanged=True,native_internal_pre_rollback_trial_not_observed=True,original_reference_fields_not_observed=model["not_all_original_reference_fields_observed"],complete_two_cold_and800_source_qualification=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","cases","targeted_rounds","model_frames","total_native_frames","refusal_rollbacks","semantic_error_commits","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  failure=dict(status="FAIL_ACTUAL_NATIVE_REPLAY",stage=CURRENT,completed_cases=DONE,traceback=traceback.format_exc(),partial_run_qualified=False,process_memory_writes=False)
  if EVENTS is not None:EVENTS.close()
  if NATIVE is not None:
   try:NATIVE.finish();failure["failed_case_process_exit"]=NATIVE.exit_code
   except BaseException:
    failure["cleanup_traceback"]=traceback.format_exc()
    if NATIVE.poll()is None:os.kill(NATIVE.pid,signal.SIGKILL);os.waitpid(NATIVE.pid,0)
  if O.exists():
   if not (O/"failure.json").exists():save(O/"failure.json",failure)
   if not (O/"owners.json").exists():save(O/"owners.json",OWNERS)
   if not (O/"complete-inputs.json").exists():save(O/"complete-inputs.json",WATCH)
   if not (O/"complete-native-response-derivations.json").exists():save(O/"complete-native-response-derivations.json",RESPONSE_DERIVATIONS)
  raise
