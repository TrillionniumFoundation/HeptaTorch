#!/usr/bin/env python3
"""One isolated1411 complete cold build, admitted by actual source and exact96 HIA model."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
Q=T/"rankn_i64_dims_singleton_copy_v1";S=B/"rankn152-singleton-copy-draft-v1/source-v2"
BASE=B/"rankn152-singleton-copy-draft-v1";O=BASE/"own-cold-v3";PD=BASE/"partition-v1";D=BASE/"native-build-v1"
MODEL=B/"rankn152-singleton-copy-fixed-reference-entry-controls-v4"
MODEL_SOURCE=C/"model-rankn152-singleton-copy-fixed-reference-controls-v4.py"
SOURCE="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"
PARENT="5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"complete single-link regular input")
 b=path.read_bytes();need(meta(a)==meta(path.lstat())and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole immutable input "+str(path))
 item=dict(bytes=len(b),sha256=sha(b));need(str(path)not in WATCH or WATCH[str(path)]==item,"one input identity");WATCH[str(path)]=item;return b
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,data):
 with path.open("xb")as f:f.write(data)
def load(path,pin,name):
 b=read(path,pin);m=type(sys)(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def tool(obj):
 need(obj.get("isError")is False and isinstance(obj["content"],list),"actual successful H tool result")
 texts=[x["text"]for x in obj["content"]if x["type"]=="text"];need(len(texts)==1,"one complete original H JSON text");return json.loads(texts[0])
def authority(path,pin,job,report,keys):
 a=json.loads(read(path,pin));sk,ok,lk,rk=keys
 status=tool(a[sk]);output=tool(a[ok]);launch=tool(a[lk]);request=a[rk]
 need(status["job_id"]==output["job_id"]==launch["job"]["id"]==job,"one actual H job identity")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["terminal_publication_confirmed"]is True
      and status["output_complete"]is True and status["output_durable"]is True and status["cancelled"]is False and status["timed_out"]is False,"actual confirmed successful terminal")
 need(launch["job"]["launch_state"]=="launched"and launch["launch"]["ok"]is True,"real launched workload")
 for name in("stdout","stderr"):
  s=output[name];raw=bytes.fromhex(s["bytes_hex"]);need(s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)and s["eof"]is True and raw.decode()==s["text"],"complete final single-page H stream")
  need(status["log_bytes"][name]["stored"]==status["log_bytes"][name]["seen"]==len(raw)and status["log_synced"][name]is True and status["log_truncated"][name]is False and status["log_errors"][name]is None,"full durable original H bytes")
 need(output["stderr"]["size"]==0 and json.loads(output["stdout"]["text"].splitlines()[-1])==report,"full emitted report equals actual file")
 return request
def admit():
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated readonly source/build admission before Torch")
 WATCH.clear()
 a=argparse.Namespace(model_report_sha256="878ddab0bec47d2895ee9899927fce0b3fd5f84c4038e80b93c5b1ff9e49f58b",model_authority_sha256="88f13f7b349ee8ec09f8396f6023b44bc834590dbee6290fdafb9dc1b5cd6932")
 read(Path(__file__))
 source_report=json.loads(read(S/"report.json","35f7161bf3de086d502a47ee7ab7b5244e76f6cdffbe24cffc528d0a71f836ae"))
 authority(S/"actual-authority-raw-v1.json","1fc59acb460e54a1d16f512b12ca3d54906d58e8bb3666d610d613c2e5866bbd","1a2699e4c3a-10ced-dd74",source_report,("status","output","launch","request"))
 need(source_report["source_sha256"]==SOURCE and source_report["functions"]==1411 and source_report["complete1409_inverse"]is True,"actual complete1411 source")
 model_report=json.loads(read(MODEL/"report.json",a.model_report_sha256))
 req=authority(MODEL/"actual-authority-raw-v1.json",a.model_authority_sha256,"1a269c2d5e2-10ced-e1d4",model_report,("status_response","output_response","launch_response","launch_request"))
 need(req["executable"]==str(PURE)and req["args"]==["-I","-S","-B",str(MODEL_SOURCE)]and req["timeout_seconds"]==675 and req["cpu_quota_percent"]==100 and req["memory_max_bytes"]==1073741824,"exact original model executable and budget")
 read(MODEL_SOURCE,"1d382ca3bf6f0b1ad9f904076410e2000f666ceda63ed92e75e2570b9cd1376f")
 need(model_report["status"]=="PASS_SINGLETON_COPY_ORIGINAL96_REREAD_NEW3_AND8_CONTROLS"and model_report["source_sha256"]==SOURCE and model_report["parent_source_sha256"]==PARENT,"exact source model report")
 need(model_report["selected_cases"]==96 and model_report["selection"]["selected"]=={"fast":72,"general":24}and model_report["semantic_mutants"]==model_report["semantic_mutants_detected"]==8,"full96 plus8 real semantic refusals")
 for key in("whole_Owner_and_response_and_released_Owner_equal","all_selected_frozen_Torch_predicates_unchanged","actual_HIA_allocator_in_existing_Owner","original_integer_interpreter_inverse","original_read_write_boundaries_pinned"):
  need(model_report[key]is True,"complete model predicate "+key)
 for key in("native_executed","Torch_executed","OS_allocator_growth_executed","compiler_executed","maximum128MiB_request_executed"):need(model_report[key]is False,"model qualification boundary")
 read(MODEL/"snapshot-byte-offset-unit-proof.json",model_report["snapshot_byte_offset_unit_proof_sha256"])
 read(MODEL/"all-cases.json",model_report["all_cases_sha256"]);controls=json.loads(read(MODEL/"semantic-controls.json",model_report["semantic_control_results_sha256"]));need(len(controls)==8 and all(x["whole_inverse"]is True and x["outcome"]=="DETECTED"and x["execution_error"]is None and x["counterexample"]for x in controls),"eight complete mutant inverse reports")
 need(model_report["positive_operations_reexecuted"]is False and model_report["previous_positive_job_id"]=="1a269ac4dfc-10ced-df2e"and model_report["previous_positive_job_remains_failed"]is True,"failed positive producer remains explicitly failed")
 need(model_report["original_model_elapsed_seconds"]==121.786 and model_report["retained_survivor_model_elapsed_seconds"]==102.356 and model_report["continuation_budget_seconds"]==675 and model_report["original_cumulative_budget_seconds"]==900,"both actual previous attempts charged")
 model_authority=json.loads(read(MODEL/"actual-authority-raw-v1.json",a.model_authority_sha256));mt=tool(model_authority["status_response"]);ml=tool(model_authority["launch_response"])
 model_actual_seconds=(mt["at_unix_ms"]-ml["job"]["created_unix_ms"])/1000
 need(model_actual_seconds==14.241 and model_report["seconds"]<=model_actual_seconds and 121.786+102.356+model_actual_seconds<=900,"complete actual cumulative model wall time")
 survivor_raw=read(B/"rankn152-singleton-copy-fixed-reference-entry-controls-v3/actual-authority-raw-v1.json","ff9e0fa9a3d7c5a858d03af0550232cdf603ca55a7bf56c22d6945ae5df5aa9a");survivor=tool(json.loads(survivor_raw)["status_response"])
 need(survivor["job_id"]==model_report["previous_survivor_job"]=="1a269b3ce20-10ced-e004"and survivor["state"]=="failed"and survivor["exit_code"]==1 and sha(survivor_raw)==model_report["previous_survivor_authority_sha256"],"retained genuine previous surviving mutation FAIL")
 need(model_report["independent_fixed_reference_cases"]==model_report["new3_positive_operations_executed"]==3,"new independent3 denominator")
 reference_root=B/"rankn152-singleton-three-fixed-reference-v1"
 reference_report=json.loads(read(reference_root/"report.json","17397a1900ddf282adb995da77640a529a014978825c7c01042f378bfce4f807"))
 authority(reference_root/"actual-authority-raw-v1.json",model_report["independent3_authority_sha256"],"1a269bd2c0e-10ced-e133",reference_report,("status_response","output_response","launch_response","launch_request"))
 need(reference_report["counts"]["success"]==3 and reference_report["counts"]["rejected"]==0 and reference_report["custody"]["installed_before_members"]==reference_report["custody"]["installed_after_members"]==12567 and len(reference_report["custody"]["original_eleven_checks"])==11 and all(x is True for x in reference_report["custody"]["original_eleven_checks"].values()),"whole independent3 original custody")
 read(reference_root/"observations.jsonl",model_report["independent3_reference_sha256"])
 new3=json.loads(read(MODEL/"independent3-cases.json",model_report["independent3_results_sha256"]));need(len(new3)==3 and [r["operation"]for r in new3]==["sum","amin","amax"],"three actual original and candidate whole-entry results")
 for r in new3:
  folder=MODEL/"independent3"/("%06d"%r["independent_index"]);need(r["all17_actual_frozen_fields_and_all_words"]is True and set(r["whole_equal"])=={"request","response","before","after","released"},"complete independent3 domains")
  need({x.name for x in folder.iterdir()}=={k+".bin"for k in r["whole_equal"]}|{"report.json"},"new3 full directory census")
  need(json.loads(read(folder/"report.json"))==r,"complete new3 local report")
  for name,pin in r["whole_equal"].items():need(len(read(folder/(name+".bin"),pin["sha256"]))==pin["bytes"],"new3 every full actual frame and Owner")

 positive=json.loads(read(MODEL/"independent96-reread.json",model_report["independent96_reread_sha256"]))
 need(positive["status"]=="PASS_INDEPENDENT_COMPLETE96_PHYSICAL_REREAD_OF_RETAINED_FAILED_JOB"and positive["original_job"]=="1a269ac4dfc-10ced-df2e"and positive["original_job_remains_failed"]is True and positive["cases"]==96 and positive["complete_case_files"]==576 and positive["positive_operations_reexecuted"]is False,"independent all96 and576 physical files")
 prior_authority=read(B/"rankn152-singleton-copy-fixed-reference-entry-model-v2/actual-authority-raw-v1.json","128d16703ed9e24a9f658e64a1329ed721b1198f53a383908da6e6827f09edba")
 need(sha(prior_authority)==model_report["previous_positive_authority_sha256"]==positive["original_authority_sha256"],"exact original failed rawH binding")
 prior_status=tool(json.loads(prior_authority)["status_response"])
 need(prior_status["job_id"]=="1a269ac4dfc-10ced-df2e"and prior_status["state"]=="failed"and prior_status["exit_code"]==1 and prior_status["terminal_publication_confirmed"]is True,"no success qualification from failed job")
 for f in positive["files"]:need(len(read(f["path"],f["sha256"]))==f["bytes"]and stat.S_IMODE(Path(f["path"]).stat().st_mode)==f["mode"],"every full physical case file and original mode")
 model_candidate=read(S/"aggregate.hepta",SOURCE)
 for control in controls:
  b=control["full_named_function_boundary"];folder=MODEL/"controls"/control["label"]
  before=read(folder/"complete-original-body.hepta",b["original_body_sha256"]);after=read(folder/"complete-mutated-body.hepta",b["mutant_body_sha256"])
  need(model_candidate[b["function_start"]:b["function_end"]]==before and sha(model_candidate[:b["function_start"]]+after+model_candidate[b["function_end"]:])==control["mutant_source_sha256"],"complete real mutant source binding")
  need(json.loads(read(folder/"result.json"))==control,"complete per-control actual result")
  for item in control["attempts"]:
   actual=json.loads(read(folder/("attempt-%03d.json"%item["attempt"])))
   need(actual=={k:v for k,v in item.items()if k!="counterexample_evidence"},"immediate attempt record before full counterexample capture")
   if "counterexample_evidence"in item:
    for name,pin in item["counterexample_evidence"]["files"].items():need(len(read(folder/"counterexample"/name,pin["sha256"]))==pin["bytes"],"complete actual counterexample request response Owner and frozen reference")

 project=load(Q/"project.py","6ccd531f208245aca12705ffb6b7ddda8dd937d7bc067c193f397f40874ef1f8","singleton_copy_project")
 contract=json.loads(read(Q/"source-contract.json","6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996"))
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 candidate=read(S/"aggregate.hepta",SOURCE);proof=project.verify_source(candidate,read)
 need(proof["complete_parent_inverse"]is True and proof["unchanged_parent_functions"]==1408 and project.sha(project.recover_previous(candidate))==PARENT,"fresh complete1409 inverse")
 need(json.loads(read(O/"fresh-source-proof.json"))==proof,"complete actual cold fresh source proof reproduced")
 buildscript=T/"tensor_rankn_unified1396_v2/build_portable.py";partscript=T/"tensor_rankn_unified1396_v2/partition_portable.py"
 read(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
 read(partscript,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de")
 rng=T/"source/units/rng03.hepta";owners=T/"tensor_rankn_unified1396_v2/owners.hepta"
 read(rng,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865");read(owners,"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler");linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f");read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 read(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
 cold_report=json.loads(read(O/"report.json","4a4e7c622d65160bbecfeae6dd96abdbada9b166ee799fec993c409aca93909a"))
 cold_request=authority(O/"actual-authority-raw-v1.json","c57228de64927a2f47b39c06484f477f939dbdfdc2169beea4fee0320ff90d33","1a269c67f9f-10ced-e216",cold_report,("status_response","output_response","launch_response","launch_request"))
 expected_request=json.loads("{\"host\":\"ai395\",\"executable\":\"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12\",\"args\":[\"-I\",\"-S\",\"-B\",\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1411-own-cold-v3.py\",\"--model-report-sha256\",\"878ddab0bec47d2895ee9899927fce0b3fd5f84c4038e80b93c5b1ff9e49f58b\",\"--model-authority-sha256\",\"88f13f7b349ee8ec09f8396f6023b44bc834590dbee6290fdafb9dc1b5cd6932\"],\"cwd\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"idempotency_key\":\"native-ops-rankn152-singleton-copy1411-own-cold-v3-20261212\",\"timeout_seconds\":3600,\"cpu_quota_percent\":200,\"memory_max_bytes\":4294967296}")
 need(cold_request==expected_request,"complete original cold executable/argv/limits/operation identity")
 need(cold_report["status"]=="PASS_SINGLETON_COPY1411_COMPLETE_SOURCE_MODEL_AND_OWN_COLD_ONLY"
  and cold_report["source_sha256"]==SOURCE and cold_report["parent_source_sha256"]==PARENT
  and cold_report["functions"]==1411 and cold_report["units"]==27 and cold_report["compiler_and_linker_processes"]==28
  and cold_report["native_image_executed"]is cold_report["Torch_executed"]is cold_report["original_role7_qualification_transferred"]is False
  and cold_report["model_report_sha256"]==a.model_report_sha256 and cold_report["model_authority_sha256"]==a.model_authority_sha256,"whole actual own cold report")
 for process in cold_report["processes"]:
  need(process["exit_code"]==0 and process["stdout_EOF"]is process["stderr_EOF"]is True and process["stderr_bytes"]==0
   and 0<process["timeout_seconds"]<=3600,"all original cold child limits and actual completion")
  need(json.loads(read(O/(process["label"]+"-process.json")))==process,"complete actual cold child receipt")
  for channel in("stdout","stderr"):
   need(len(read(O/(process["label"]+"."+channel),process[channel+"_sha256"]))==process[channel+"_bytes"],"entire actual cold child log")
 br=json.loads(read(D/"build.json","b6216dc4c849d56e01cd7b211e38098d46bf85bf654474332a9ccf30db4bf09c"))
 partition=json.loads(read(PD/"partition.json","8b2f3df339224c9fd8d581ab616b2a48389d0c762d413a63986d51b6da5ef15d"))
 manifest_raw=read(PD/"manifest.json","1e4523c75abe11eea35beeaa32c2c02add1a60b63942e72bdb8a3cc28516dd19");manifest=json.loads(manifest_raw)
 need(partition["source_sha256"]==SOURCE and partition["functions"]==partition["complete_core_bodies_matched"]==1411
  and partition["manifest_sha256"]==sha(manifest_raw)and partition["original_unit_pins_reproduced"]is False,"whole own partition and no substituted old unit identities")
 original=load(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","rankn1411_readonly_fixed_portable_builder")
 full_source,units,summary=original.check_sources(manifest,PD,read)
 need(full_source==candidate and len(units)==27 and all(br[k]==v for k,v in summary.items()),"every complete current unit body/SSA/import dependency recomputed")
 local_contract=json.loads(read(Path(__file__).with_name("source-contract.json")))
 binder=load(Path(__file__).with_name("build_binding.py"),local_contract["local_inputs"]["build_binding.py"],"rankn1411_original_full_build_binding")
 binding=binder.bind_build(D/"build.json",D/"heptatorch")
 need(binding["functions"]==1411 and binding["objects"]==27 and binding["native_sha256"]=="2716f32f2d4d256d90eb748b97c707db58c22ba0021be14e94811749d4ba625e"
  and binding["source_sha256"]==SOURCE and binding["report_sha256"]==cold_report["build_sha256"]==sha(read(D/"build.json")),"whole own linked image admission")
 need(br["limits"]==original.LIMITS and br["objects_reused"]is False and br["all_inputs_unchanged"]is True and br["link_exit"]==0,"all original complete compiler/link/stack budgets and fresh objects")
 need(len(br["processes"])==28 and all(x["started"]is True and x["exit_code"]==0 and x["stdout_EOF"]is x["stderr_EOF"]is True and x["stderr_bytes"]==0 for x in br["processes"]),"every actual compiler and linker terminal")
 inspector=load(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","rankn1411_readonly_fixed_stack_inspector")
 views=[];objects=[]
 for (entry,raw,parsed),unit in zip(units,br["units"]):
  need(entry["name"]==unit["name"]and sha(raw)==unit["source_sha256"],"same complete compiled source order")
  need(read(D/(unit["name"]+".hepta"),unit["source_sha256"])==raw,"whole build input source copy")
  obj=read(D/(unit["name"]+".o"),unit["object_sha256"]);objects.append(obj)
  need(len(obj)==unit["object_bytes"]and read(D/(unit["name"]+".stderr"))==b"","whole compiled object and stderr")
  views.append(inspector.inspect(raw,obj))
 stack=inspector.longest(views);need({k:v for k,v in stack.items()if k!="per_function_path_bytes"}==br["stack"]
  and stack["maximum_path_bytes"]<=original.LIMITS["stack_path_bytes"],"actual full object stack recomputed under unchanged original budget")
 import struct
 request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
 need(read(D/"link.request.bin",br["processes"][-1]["input_sha256"])==request and read(D/"link.stderr")==b"","complete linker transaction reconstructed from all own objects")
 need(read(D/"runtime.hepta",SOURCE)==candidate and read(D/"manifest.json",br["manifest_sha256"])==manifest_raw,"whole cold source and manifest copies")
 image=read(D/"heptatorch",binding["native_sha256"]);need(len(image)==br["native_bytes"]==5976064 and stat.S_IMODE((D/"heptatorch").stat().st_mode)==0o500,"full native image and executable mode")
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  read(D/"toolchain"/name,br[role+"_sha256"])
 for path,row in br["inputs"].items():need(len(read(path,row["sha256"]))==row["bytes"],"all actual compiler inputs")
 cold_inventory=json.loads(read(O/"input-inventory.json"))
 for path,row in cold_inventory.items():need(len(read(path,row["sha256"]))==row["bytes"],"entire cold source/model/input inventory reread")
 allocator_report=json.loads(read(B/"rankn152-singleton1411-role7-allocation-authority-v1/report.json","dc2946b9cfa4feecaa391f0bacc53a18a6e553e4e5b239055502bd6df69c6283"))
 authority(B/"rankn152-singleton1411-role7-allocation-authority-v1/actual-authority-raw-v1.json","7da066eff98e45a75826c475d0773646326543b201ecc91182b3d3c4ef19caf0","1a269d028c6-10ced-e341",allocator_report,("status_response","output_response","launch_response","launch_request"))
 need(allocator_report["native_executed"]is False and allocator_report["authority_sha256"]=="837c45b7fdda91ce8afca0003f6f17a1f6878b94dab7c483c2320169bf5ec4ea","actual readonly allocator binding")
 for path,row in list(WATCH.items()):need(len(read(path,row["sha256"]))==row["bytes"],"every complete input remains unchanged")
 read(C/"rankn152-resource12-native-v2-actual-authority.json","b0268c17f802c287302cf6838f47a2649900b5dc66ff3ad9abdeddaab470470c")
 read(B/"rankn152-resource12-first-failure-diagnosis-v2/report.json","f9884973c62887ac305e221408333d7b4808cab6e6880ad139e72d62ecf1c157")
 profile=dict(source_sha256=SOURCE,functions=1411,native_sha256=binding["native_sha256"],source_contract_sha256="6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996",
  build_sha256=sha(read(D/"build.json")),independent_cold_builds=1,source_proof=proof,build=binding,
  cold_report_sha256="4a4e7c622d65160bbecfeae6dd96abdbada9b166ee799fec993c409aca93909a",cold_authority_sha256="c57228de64927a2f47b39c06484f477f939dbdfdc2169beea4fee0320ff90d33",
  actual_cold_job="1a269c67f9f-10ced-e216",native_qualification_transferred=False,original_role7_qualification_pending=True)
 return profile,dict(WATCH)
