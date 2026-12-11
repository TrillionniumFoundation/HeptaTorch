#!/usr/bin/env python3
"""Replay all250 frozen retained1271 V11 model cases through their own actual native image."""
import hashlib,importlib.util,json,lzma,os,re,signal,stat,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
M=B/"targeted-grad-retained-intermediate-draft-v1/model-v1"
BUILD=B/"targeted-grad-retained-intermediate-draft-v1/native-build-v2"
N=B/"integrated-view-saved1177/rrelu-qualification-v1/execution/native"
O=B/"targeted-grad-retained-intermediate-draft-v1/native-replay-v1"
S=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
ERROR_CONTRACT=B/"targeted-grad-subset-leaves-draft-v1/native-error-response-contract-v1"
ORIGINAL_REPLAY=B/"targeted-grad-subset-leaves-draft-v1/native-model-replay-single-owner-v1"
RESPONSE_DERIVATIONS=[]
SOURCE="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
IMAGE="144ef2cffa6b3b4dfcafd49bf99c012477cb1332a48ed44defcd873553a6a3ed"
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
 original_path=B/"continuation-inputs/replay-targeted-saved-exception1270-native-model250-v1.py"
 original=read(original_path,"ca5dc7fa85da3f0e141998311ce703f210bfeaed8f57af3a88b4e9466ac53466")
 current=read(Path(__file__).resolve());d_raw=read(Path(__file__).with_name(Path(__file__).stem+"-derivation.json"));d=json.loads(d_raw)
 need(d["original_sha256"]==sha(original) and d["candidate_sha256"]==sha(current),"whole retained native observer identities")
 inverse=current.decode()
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"complete retained native observer inverse occurrence")
  inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"entire frozen caff native observer restored")
 write(O/"complete-parent-native-observer.py",original);write(O/"complete-retained-observer-derivation.json",d_raw)
 parent=module(original_path,"ca5dc7fa85da3f0e141998311ce703f210bfeaed8f57af3a88b4e9466ac53466","retained_complete_parent_observer_source_admission")
 parent.O=O/"parent-source-admission";parent.O.mkdir()
 parent.admit_complete_observer_inverse()
 for path,entry in parent.WATCH.items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every complete parent source and observer input")
 authority(S,"81ab96dba6d63f7d192f03b9223474e91aac587b8941dcecdd861b842d08e3e6","f5ff1090482c031f344ce34f54caa1e0e588c9ce7d155346fd98fc3fd9aeb1d8","1a2665a67ed-10ced-a35f")
 proof=json.loads(read(S/"whole-source-derivation.json","2a1d3d0522e8835bd7fa384be7a03c68b9c65437fcf92b5ff743bbe0c7bec0d6"))
 source=read(S/"aggregate.hepta",SOURCE)
 prior=read(S/"complete-parent.hepta","caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b")
 need(prior==read(parent.S/"aggregate.hepta",parent.SOURCE),"entire actual parent caff source")
 definitions={m[1].decode():m[0] for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",source,re.M|re.S)}
 previous={m[1].decode():m[0] for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",prior,re.M|re.S)}
 changed={r["name"] for r in proof["changed_functions"]};added={r["name"] for r in proof["added_functions"]}
 need(proof["source_sha256"]==SOURCE and proof["parent_sha256"]==parent.SOURCE and len(definitions)==1271 and len(previous)==1270,"exact complete1271 source identity")
 need(changed=={"native_targeted_grad_cone","native_targeted_grad_execute"} and added=={"native_targeted_grad_retained_apply"},"exact retained two changes and one added function")
 need(set(definitions)==set(previous)|added and {n for n in previous if definitions[n]!=previous[n]}==changed,"all original1268 other functions unchanged")
 suffix=b"".join(read(Path(r["path"]),r["sha256"]) for r in sorted(proof["added_functions"],key=lambda r:r["name"]))
 need(source.endswith(suffix) and suffix==definitions["native_targeted_grad_retained_apply"],"complete exact retained wrapper suffix")
 inverse=source[:-len(suffix)]
 for row in reversed(proof["changed_functions"]):
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(before==previous[row["name"]] and after==definitions[row["name"]] and len(before)==row["before"]["bytes"] and len(after)==row["after"]["bytes"],"complete actual changed bodies")
  restored=after.decode()
  for e in reversed(row["edits"]):
   need(restored.count(e["after"])==e["count"],"entire retained body edit inverse");restored=restored.replace(e["after"],e["before"],e["count"])
  need(restored.encode()==before and inverse.count(after)==1,"exact complete before body")
  inverse=inverse.replace(after,before,1)
 need(inverse==prior and len(proof["unchanged"])==1268,"entire frozen caff1270 restored")
 for row in proof["unchanged"]:need(definitions[row["name"]]==previous[row["name"]] and len(definitions[row["name"]])==row["bytes"] and sha(definitions[row["name"]])==row["sha256"],"whole unchanged function census")
 for name,pin in (("owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),("build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"),("step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")):
  need(read(S/name,pin)==read(parent.S/name,pin),"whole original support unchanged "+name)
 source_report=json.loads(read(S/"report.json","205a52ef5d622f64436cf8ac418c6b088000ef02b50c76a7d9d87501b44dd914"))
 need(source_report["whole_parent_byte_inverse"]is True and source_report["physical_units"]==25 and source_report["compiler_executed"]is False,"actual source-only report")
 contract=json.loads(read(S/"retained-contract.json","5da61be1f49215b62544e02ef160e2f0e4807fc67d58d5ca64db2a747aff673c"))
 need(contract["source_sha256"]==SOURCE and contract["whole_reference_cases"]==250 and contract["whole_reference_rounds"]==1000 and contract["new_retained_cases"]==50 and contract["new_retained_rounds"]==200 and contract["public_leaf_gradients_unchanged"]is True and contract["original_support_owners_and_step_impl_unchanged"]is True,"exact retained bounded semantic scope")
 inputs=json.loads(read(S/"input-inventory.json","37c2acfc40247afc28f8f081078d1bed6e4de04db763ff7166e98c9fac320595"))
 for path,entry in inputs.items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete source generation inputs")
 partition_pin="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4";partition_path=R/"tools/current_runtime/partition.py"
 need(inputs[str(partition_path)]["sha256"]==partition_pin and read(partition_path,partition_pin)==read(parent.S/"partition.py",partition_pin),"actual complete original partition input and parent copy")
 read(S/"all-function-ssa.json","418c212f942f247963a3e2a96eadc09959374991dcffbf56bee615042a0825ff")
 read(S/"source-controls.json","4d6c75e0f63da045c719a729921c26f0fc6e0b98dd20e058fcc698a8ab428c26")
 v11=read(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py","aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c")
 vd=json.loads(read(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11-derivation.json","f12acc667d03142cfea85f1aca3cb62deb532556f208195b6fc7e0645e3496f8"))
 v10=read(B/"continuation-inputs/model-targeted-grad-saved-exception-v10.py","46c891b5e204616bdd89daca3e459f696c6e8b9ba233b43b06388d4383e3fe6e")
 need(vd["previous_sha256"]==sha(v10) and vd["whole_previous_byte_inverse"]is True,"complete original V10 and V11 derivation identities")
 vt=v11.decode();vb=vt.index("\n  # BEGIN V11 WHOLE ORIGINAL MODEL INVERSE\n")+1;ve=vt.index("\n  # END V11 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V11 WHOLE ORIGINAL MODEL INVERSE\n")
 vi=vt[:vb]+vt[ve:]
 need(vi==vd["derived_complete_core"] and sha(vi.encode())==vd["derived_core_sha256"],"complete fixed V11 actual core and its exact proof wrapper")
 for e in reversed(vd["edits"]):
  need(vi.count(e["after"])==e["count"],"whole V11 model inverse occurrence");vi=vi.replace(e["after"],e["before"],e["count"])
 need(vi.encode()==v10,"entire frozen V10 model restored; V11 assertions retained as actual target")
 save(O/"independent-source-and-native-observer-admission.json",dict(source_sha256=SOURCE,owners_sha256=OWNERS_SHA,functions=1271,parent_source_sha256=parent.SOURCE,whole_source_inverse=True,all1268_other_functions_unchanged=True,whole_support_inverse=True,whole_original_observer_inverse=True,whole_model_v10_inverse=True,outer_timeout_seconds=7200,original_session_read_seconds=120,all_frozen_v11_model_case_comparators_unchanged=True,original_fixed250_reference_bytes_unchanged=True,OS_boundary_requires_actual_native_owner_and_response_equality=True,parent_native_qualification_transferred=False,retain_true_saved_error_hook_poststate_generalization=False))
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
 source=read(B/"targeted-grad-retained-intermediate-draft-v1/compiler-v1/source/runtime.hepta",SOURCE)
 owners=read(S/"owners.hepta",OWNERS_SHA)
 need(owners==read(B/"targeted-grad-retained-intermediate-draft-v1/compiler-v1/source/units/owners.hepta",OWNERS_SHA),"complete actual compiled independent owners")
 runtime=builder.parse_source(source);support=builder.parse_source(owners,unit=True)
 need(runtime["functions"]==1271 and support["exports"]==["step","close"]and report["source_sha256"]=="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b","complete actual native contract source")
 definitions=dict(runtime["definitions"]);need(not(definitions.keys()&support["definitions"].keys()),"unique exact native definitions");definitions.update(support["definitions"])
 need(set(report["functions"])=={"entry","make_trial","mux_refuse_tensor","mux_request_kind","object_address","putw","reply_error","so_data_base","so_uget","step","step_impl","tensor_step"},"entire fixed native error path")
 for name,entry in report["functions"].items():
  raw=read(Path(entry["path"]),entry["sha256"]);need(len(raw)==entry["bytes"],"complete original function bytes "+name)
  if name=="step_impl":
   need(raw==read(B/"targeted-grad-execution-errors-draft-v1/source-v2/origins/complete-original-step_impl.hepta","66f462758208d64b7c090392359c2cecba47328cc0d730de2796a9e15acc1d0c") and definitions[name]==read(S/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"),"whole exact original and independent changed step")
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
 build=json.loads(read(BUILD/"report.json","946d5e8b5b902550c9e70abc7a3fbd3c58648706565b943c88964af73f25a4c3"))
 authority(BUILD,"61f5f437cf8ccf04bef7ce69f9df5c9861f6e621749be86042c3b10f0c63d8e7","940482aab71cb694011eaa1b64565c9a266d82300e5ce8fafb0a5561c7091d0e","1a26679de9b-10ced-a5b1")
 need(build["status"]=="PASS_RETAINED1271_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY" and build["functions"]==1271 and build["independent_build_sha256"]=="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","exact independently cold built1271")
 for path,entry in build["inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete actual cold build inputs")
 need(build["source_sha256"]==SOURCE and build["native_sha256"]==IMAGE and build["all25_complete_cold_objects_match_prior"]and build["runtime_executed"]is False,"actual same-source original cold build")
 read(BUILD/"cold/heptatorch",IMAGE);read(BUILD/"cold/build.json",build["actual_build_report_sha256"])
 model=json.loads(read(M/"report.json","c1414e8023aad72a39438b3a4bd4b7389c6ecc19348941cffe5e47231320b070"))
 authority(M,"2ad114da4b63c92d720f4c3839defb12fdf0c3d848b9f2b3bb513d0de4f73773","671eaec3b6c2c810d7df4b2ba6b7e642aca97430e484cd573ffd97d131d03b42","1a26665b1b4-10ced-a48c")
 need(model["status"]=="PASS_FULL_BOUNDED_MODEL_CENSUS_ONLY" and model["functions"]==1271 and model["independent_owners_sha256"]==OWNERS_SHA and model["semantic_error_commits"]==24,"actual source and support bound250model")
 read(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py","aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c")
 need(model["source_sha256"]==SOURCE and len(model["cases"])==250 and not model["failures"]and model["round_classification"]["actual_recorded_rounds"]==1000,"complete exact-source original model")
 need(model["round_classification"]["successful_results_compared_with_original_reference"]==765 and model["round_classification"]["matching_original_failure_phase"]==235 and model["round_classification"]["explicit_unsupported_rejections_not_reference_equivalence"]==0,"all original250 and1000 V11 classifications with no unsupported rounds")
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
 need(expected_frames==sum(row["frames"] for row in model["cases"])==8834 and expected_rounds==1000 and expected_semantic==model["semantic_error_commits"]==24,"complete recorded public frame, targeted-round and retained/Saved-exception denominators")
 need(expected_frames+len(prelude)*len(case_plan)==13084 and len(prelude)*len(case_plan)==4250,"all actual per-case frame counts recomputed from whole V11 catalogs")
 save(O/"admission.json",dict(source_sha256=SOURCE,native_sha256=IMAGE,model_report_sha256="c1414e8023aad72a39438b3a4bd4b7389c6ecc19348941cffe5e47231320b070",cases=250,targeted_rounds=1000,model_frames=expected_frames,expected_semantic_error_commits=expected_semantic,expected_error_rollbacks=expected_errors-expected_semantic,total_native_frames=expected_frames+len(prelude)*len(case_plan),public_prelude_frames_per_case=17,initial_owner_sha256=sha(initial),initial_owner_bytes=len(initial),only_public_requests_create_state=True,process_memory_writes=False,original_wire_and_owner_client_unchanged=True,original_model_predicates_unchanged=True,complete_two_cold_and800_source_qualification=False))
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
 need(len(DONE)==250 and completed_frames==expected_frames==8834 and completed_rounds==1000 and semantic_commits==expected_semantic==24 and refusal_rollbacks+semantic_commits==expected_errors,"entire original replay and both exact error state transitions completed")
 need(sum(row["native_frames"] for row in DONE)==completed_frames+len(prelude)*len(DONE)==13084,"all actual completed native frame counts and original public prelude")
 for path,entry in list(WATCH.items()):need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete inputs unchanged through real native replay")
 save(O/"owners.json",OWNERS);save(O/"complete-inputs.json",WATCH);save(O/"complete-native-response-derivations.json",RESPONSE_DERIVATIONS)
 report=dict(status="PASS_RETAINED1271_REAL_NATIVE_COMPLETE_MODEL_REPLAY_ONLY",response_equality_target="whole immutable original native step response",complete_original_direct_entry_outputs_retained=True,native_error_response_derivations=len(RESPONSE_DERIVATIONS),original_native_v1_failure_retained=True,whole_observer_v1_inverse=True,source_sha256=SOURCE,native_sha256=IMAGE,functions=1271,cases=250,targeted_rounds=1000,model_frames=completed_frames,public_prelude_frames=4250,total_native_frames=sum(row["native_frames"]for row in DONE),refusal_rollbacks=refusal_rollbacks,semantic_error_commits=semantic_commits,total_error_responses=refusal_rollbacks+semantic_commits,independent_owners_sha256=OWNERS_SHA,whole_original_observer_v2_inverse=True,model_classification_preserved=model["round_classification"],case_results=DONE,all_actual_response_bytes_equal=True,all_actual_before_and_committed_Owner_bytes_equal=True,all_processes_exited_zero=True,all_inputs_unchanged=True,inputs=len(WATCH),owners=len(OWNERS),only_public_requests_created_state=True,process_memory_writes=False,interpreter_executed=False,Torch_executed=False,frozen_v11_classification_unchanged=True,original_retained_reference_cases=50,original_retained_reference_rounds=200,unsupported_rounds=0,retain_true_saved_error_hook_poststate_generalization=False,native_internal_pre_rollback_trial_not_observed=True,original_reference_fields_not_observed=model["not_all_original_reference_fields_observed"],complete_two_cold_and800_source_qualification=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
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
