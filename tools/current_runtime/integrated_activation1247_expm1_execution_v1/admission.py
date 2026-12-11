#!/usr/bin/env python3
"""Read actual SOURCE99b4 and unique cold9992, without executing numerical code."""
from pathlib import Path
import hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";TOOLS=R/"tools/current_runtime"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
MATH_PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
MATH_CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
BRIDGE_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
BRIDGE_CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
NATIVE="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"
BUILDS=("0cfd9bee45835ec96390cc7e2ecfa1d1ab4e2a3f60cf48afbab672459f3ab92c",
        "1466be1001e1f56ee119449860222bfd7fd527fda1c9425871890a4b3f68a7f1")
COLD=B/"softmax-exact1247-recovery-unique-cold-v2"
PAIR=COLD/"two-cold"
COLD_JOB="1a265c12fe6-10ced-9992"
SOURCE_JOB="1a265c3e08a-10ced-99b4"
SRC=B/"exact1247-expm-identity-source-v2"
GENERIC="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
CONTRACTS={
 "main":"830798cabf52c4e374409e7c905e41d218814630eecc0b4b48d4df182c7f60a7",
 "target":"324a7e0f068384afa3ed5360b9542ad7360b5738ab0041e2a013533ebb6a1099",
 "resources":"6148123f14cf8177faf27b3d8cb9f93d64ee4f0c7f6bd7b08500c8d16a752ef5"}
DIRECTORIES={
 "main":"integrated_activation1247_expm1_qualification_v2",
 "target":"integrated_activation1247_expm1_batch4080_v2",
 "resources":"integrated_activation1247_expm1_resources_v2"}
PINS={
 "cold_terminal":"987a49bfb84599115a7c8fca46f1030b5bd05d55c51a5dc0746b9ae2ad0c0304",
 "cold_output":"56974bd2c719cb5233a550773cba8eddbcef1e925cd83adca43db96f614d07ed",
 "chain":"ffed345fc4b824d3b5dc43c3a4a4e94c053285e8b80aed161932178054a7fe98",
 "pair":"2f3e7fc763202f228f52b1019de90bb35561d62ca49561a40502d283989dae22",
 "fresh":"5ba6d6fcd9128db1ff7dfba9114c98a2e29bd3149bd85abe98682fdd07ac4329",
 "controls":"c9b4f73b30f325a24a76340fe5a777a346cf76b386def159efafa6fd1bd30cae",
 "math_proof":"fddf3ab20a6e15ddb9c5447aecbfa5fd420cffb237c52755a4e00cfa4e69e5af",
 "source_terminal":"6dd60f7b24eb68648d465d8bf4a2f6a771c956be9e6b1b78647d6ced96734373",
 "source_output":"1db8574c33d83d2c832d2fee2b355205d59ad9622ff9a7c89d73a762f7ec4d39",
 "source_report":"aa6d675b0c9f616dd682a6957626ab8560e1b3f73b6a59dd962579e7b31b4344",
 "source_inputs":"6b3edaf75903601f6e2a39e9bda53241ad4071c11825675f20e5fecc46ff01d6",
 "source_proof":"d2bcab7447fa929c1e5ddb6ea2396b3190d6044260e13b6f83531be5c286f768",
 "adapter_controls":"970a4c40cd645baf344405adba2ad00726e3e52a71e328b0c6d28cb3d41d8bd5",
 "tuple_controls":"989a47bb2026fb8976897badbae06b600f6cfe74878473fef59ea538eceb3770",
 "target_controls":"c271ae58730cefba4a00f353e2fd0632c53d0b4eb1e8c33f6c5c52979b497999",
 "resource_controls":"d7cfc8a6559ce4e94924511fa0e6909a038c29218586802c856ba092657189c4"}
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def match(record,expected,label):
 need(type(record) is dict,label+" complete dictionary")
 for key,value in expected.items():
  need(key in record and type(record[key]) is type(value) and record[key]==value,label+" explicit "+key)
def tooldata(value):
 return value if "job_id" in value else value.get("structuredContent") or json.loads(next(c["text"] for c in value["content"] if c["type"]=="text"))
def authority(status,output,job,size):
 t=tooldata(status);o=tooldata(output)
 match(t,dict(job_id=job,state="succeeded",exit_code=0,output_complete=True,output_durable=True,
  terminal_publication_confirmed=True,timed_out=False,cancelled=False),"original actual H terminal")
 need(o["job_id"]==job,"same original output identity")
 for name,n in (("stdout",size),("stderr",0)):
  row=o[name];raw=row["text"].encode()
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)==n and row["eof"] is True
   and bytes.fromhex(row["bytes_hex"])==raw and t["log_bytes"][name]["stored"]==n
   and t["log_synced"][name] is True and t["log_truncated"][name] is False,"full actual "+name+" bytes and EOF")
 return o["stdout"]["text"]
def validate_source(o):
 match(o,dict(status="PASS_EXACT1247_EXPM_THREE_WHOLE_IDENTITY_GATES_SOURCE_ONLY",
  source_sha256=SOURCE,project_sha256=BRIDGE_PROJECT,candidate_contract_sha256=BRIDGE_CONTRACT,functions=1247,
  complete_source_files=1704,contracts=CONTRACTS,resource_controls=99,target_controls=38,
  source_tuple_controls=11,source_proof_adapter_controls=40,
  whole_actual_to_original800_source_chain_verified=True,
  source_proof_sha256=PINS["source_proof"],source_inputs_sha256=PINS["source_inputs"],
  native_executed=False,Torch_executed=False,cold_started=False,numerical_qualification_transferred=False),
  "completed Expm SOURCE")
 need([p["stage"]for p in o["processes"]]==["original-resource99","original-target38"],"all original Expm source subprocesses")
def validate_chain(o):
 match(o,dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",source_sha256=SOURCE,
  project_sha256=MATH_PROJECT,source_contract_sha256=MATH_CONTRACT,functions=1247,native_sha256=NATIVE,
  build_sha256=list(BUILDS),pair_report_sha256=PINS["pair"],source_readback_sha256=PINS["fresh"],
  source_controls_sha256=PINS["controls"],source_prerequisite_job_id="1a2658f0f51-10ced-9794",
  source_prerequisite_terminal_sha256="54c291351d4b4f0dce8a5d661490b7d6beda224653124aec0b7ccd16a127253e",
  source_prerequisite_output_sha256="fe1d70f7a046c0feadc4a0f9d12415f774a663540bd6717a161ff729920f3849",
  source_prerequisite_report_sha256="42e3fb80162bdcfa93520b7829845515a6c78def7f1bc16b6fe29107a1787034",
  source_prerequisite_wrapper_sha256="a887d384147ce852a9fa707ecba2f38459dc6dda795aca4c3607d3532a6b83d0",
  complete_original800_inverse_verified=True,complete_strict1233_parent_and_intermediate_normalization_inverses_verified=True,
  all1030_source_controls_executed=True,inherited111_executions=1,actual_math_receipt_refusals=32,
  all_four_same_source_exact_math_models_bound=True,global_shared_add_sub_mul_div_exp_helpers_unchanged=True,
  numerical_bodies_changed=True,native_runtime_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,automatic_retry=False),
  "unique exact1247 cold chain")
 need(len(o["processes"])==1 and o["processes"][0]["name"]=="two-cold-build-pair","one original pair process")
def validate_pair(o):
 match(o,dict(schema="heptatorch.softmax-exact1247.two-cold.v2",status="PASS_TWO_COLD_BUILDS_ONLY",
  source_sha256=SOURCE,native_sha256=NATIVE,functions=1247,units=25,native_tool_processes=52,
  build_sha256=list(BUILDS),cold_directories=[str(PAIR/("native-"+str(i)))for i in (1,2)],
  source_controls_sha256=PINS["controls"],original_generic_reader_sha256=GENERIC,
  original_generic_reader_modified=False,objects_reused=False,native_runtime_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False),"complete actual two-cold pair")
 need(len(o["full_byte_comparisons"])==52 and len(o["source_inputs"])==1549,"all25 units and full1549 physical pair inputs")
 need([p["name"]for p in o["processes"]]==["frozen-parser-and-partition","source-controls","complete-source-projection","cold-build-1","cold-build-2"],
  "all five original cold stages in order")
def validate_fresh(o):
 match(o,dict(status="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY",source_sha256=SOURCE,
  source_contract_sha256=MATH_CONTRACT,functions=1247,complete_source_files=1548,original800_sha256=CANONICAL,
  source_proof_sha256=PINS["math_proof"],native_execution_performed=False),"fresh complete original800 readback")
 need(len(o["full_source_inputs"])==1548,"all1548 freshly admitted complete source roles")
def validate_controls(o):
 match(o,dict(status="PASS_SOURCE_CONTROLS_ONLY",schema="heptatorch.softmax-exact1247.source-controls.v2",
  source_sha256=SOURCE,functions=1247,corrupted_candidates=1030,production_refusals=2060,
  inherited111_executions=1,actual_math_model_receipt_refusals=32,all_inputs_unchanged=True,
  native_runtime_executed=False,numerical_qualification_transferred=False),"complete actual source refusal chain")
 need(o["local_controls"]["corrupted_candidates"]==46 and o["protocol_controls"]["corrupted_candidates"]==58
  and o["inherited_controls"]["corrupted_candidates"]==926
  and o["inherited_controls"]["local_controls"]["corrupted_candidates"]==65
  and o["inherited_controls"]["inherited_controls"]["corrupted_candidates"]==861,
  "46+58+926 and nested65+861 with original111 once")
def processes(rows,root,bind,name_key="name",expected_timeouts=None):
 for i,row in enumerate(rows):
  need(row["exit_code"]==0 and row["timed_out"] is False and row["stdout_EOF"] is True
   and row["stderr_EOF"] is True,"all original subprocess terminals")
  if expected_timeouts is not None:need(row["timeout_seconds"]==expected_timeouts[i],"unchanged original subprocess budget")
  for channel in ("stdout","stderr"):
   raw=bind(root/(row[name_key]+"."+channel),row[channel+"_sha256"])
   need(len(raw)==row[channel+"_bytes"] and (channel!="stderr" or raw==b""),"entire original subprocess "+channel)
def load(path,pin,bind,name):
 raw=bind(path,pin);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def verify_framework(bind,expected):
 raw=bind(HERE/"source-contract.json",expected);c=json.loads(raw)
 match(c,dict(schema="heptatorch.exact1247.expm-native-execution.v1",source_sha256=SOURCE,functions=1247,
  cold_job_id=COLD_JOB,cold_chain_sha256=PINS["chain"],cold_pair_sha256=PINS["pair"],
  math_project_sha256=MATH_PROJECT,math_contract_sha256=MATH_CONTRACT,
  bridge_project_sha256=BRIDGE_PROJECT,bridge_contract_sha256=BRIDGE_CONTRACT,
  main_cases=6394,lifecycle_cases=42,target_cases=16,resource_cases=4,
  source_contracts=CONTRACTS,numerical_qualification_transferred=False,automatic_retry=False),"explicit execution source contract")
 for name,pin in c["local_inputs"].items():bind(HERE/name,pin)
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},
  "complete execution production census without extra files")
 d=json.loads(bind(HERE/"controller-derivation.json",c["local_inputs"]["controller-derivation.json"]))
 for role,row in d["files"].items():
  current=bind(HERE/role,row["derived_sha256"]).decode();old=bind(HERE/row["origin"],row["original_sha256"]).decode()
  need(bind(Path(row["original_path"]),row["original_sha256"])==old.encode(),"entire immutable original controller")
  for edit in reversed(row["edits"]):
   need(current.count(edit["after"])==edit["count"],"unique reverse source anchor "+edit["label"])
   current=current.replace(edit["after"],edit["before"])
  need(current==old,"complete controller byte inverse "+role)
 return c
def admit(bind):
 need(not(COLD/"failure.json").exists() and not(PAIR/"failure.json").exists() and not(SRC/"failure.json").exists(),
  "no failed prerequisite can become native qualification")
 def j(path,pin):return json.loads(bind(path,pin))
 sr=j(SRC/"report.json",PINS["source_report"]);validate_source(sr)
 slog=authority(j(SRC/"authoritative-terminal.json",PINS["source_terminal"]),
  j(SRC/"authoritative-output.json",PINS["source_output"]),SOURCE_JOB,4665)
 need(json.loads(slog.splitlines()[-1])==sr,"entire Expm SOURCE report equals actual final stdout")
 processes(sr["processes"],SRC/"logs",bind,"stage",[1800,5400])
 manifest=j(SRC/"source-inputs.json",PINS["source_inputs"])
 need(len(manifest)==1704,"complete Expm SOURCE input census")
 for spelling,row in manifest.items():
  path=Path(spelling);raw=bind(path,row["sha256"])
  need(set(row)=={"bytes","mode","sha256","snapshot"} and len(raw)==row["bytes"]
   and stat.S_IMODE(path.lstat().st_mode)==row["mode"]
   and row["snapshot"]=="source-inputs/"+row["sha256"]+".bin"
   and bind(SRC/row["snapshot"],row["sha256"])==raw,"all original Expm SOURCE bytes, physical modes and snapshots")
 proof=j(SRC/"source-proof.json",PINS["source_proof"]);math_proof=j(SRC/"actual-math-source-proof.json",PINS["math_proof"])
 need(proof==dict(math_proof,native_qualification_transferred=False,numerical_qualification_transferred=False)
  and all(k not in math_proof for k in ("native_qualification_transferred","numerical_qualification_transferred")),
  "full proof differs only by two declared false aliases")
 need(math_proof["source_sha256"]==SOURCE and math_proof["functions"]==1247
  and math_proof["whole_actual_to_original800_source_chain_verified"] is True
  and math_proof["native_execution_performed"] is False
  and math_proof["canonical800_source_sha256"]==CANONICAL,"entire actual math source proof")
 ac=j(SRC/"proof-adapter-controls.json",PINS["adapter_controls"])
 need(ac["proof_refusals"]==26 and ac["contract_refusals"]==14 and len(ac["refusals"])==40
  and ac["whole_original_proof_inverse"] and ac["all_original_fields_preserved"] and not ac["native_executed"],"all original40 bridge refusals")
 tc=j(SRC/"tuple-controls.json",PINS["tuple_controls"])
 need(len(tc["refusals"])==11 and tc["complete_original_tuple_preserved"] and tc["canonical800_source_sha256"]==CANONICAL
  and not tc["native_executed"] and not tc["numerical_qualification"],"all original11 tuple refusals")
 tr=j(SRC/"target38/report.json",PINS["target_controls"])
 need(tr["source_controls"]==38 and tr["source_contract_sha256"]==CONTRACTS["target"]
  and tr["complete_reader_inverse"] and tr["complete_original_per_case_call_AST_equal"]
  and not tr["native_executed"] and not tr["Torch_executed"],"all original38 target refusals")
 rr=j(SRC/"resource99/report.json",PINS["resource_controls"])
 need(rr["negative_controls_count"]==99 and rr["fixture_contract_sha256"]==CONTRACTS["resources"]
  and rr["three_resource_files_and_four_framework_files_whole_inverse"] and rr["original_comparisons_loops_and_recovery_unchanged"]
  and rr["four_fixed_C_F_references_verified"] and not rr["native_executed"] and not rr["Torch_executed"],"all original99 resource refusals")
 for role,pin in CONTRACTS.items():bind(TOOLS/DIRECTORIES[role]/"source-contract.json",pin)
 bind(TOOLS/"softmax_exact1247_source_protocol_bridge_v2/project.py",BRIDGE_PROJECT)
 bind(TOOLS/"softmax_exact1247_source_protocol_bridge_v2/source-contract.json",BRIDGE_CONTRACT)
 bind(TOOLS/"softmax_exact_f32_v2/project.py",MATH_PROJECT);bind(TOOLS/"softmax_exact_f32_v2/source-contract.json",MATH_CONTRACT)
 chain=j(COLD/"chain.json",PINS["chain"]);validate_chain(chain)
 clog=authority(j(COLD/"root-actual-terminal-v1.json",PINS["cold_terminal"]),
  j(COLD/"root-actual-output-v1.json",PINS["cold_output"]),COLD_JOB,5424)
 need(json.loads(clog.splitlines()[-1])==chain,"entire cold chain equals original actual H final stdout")
 processes(chain["processes"],COLD/"coordinator-logs",bind,expected_timeouts=[18000])
 fresh=j(COLD/"source-readback.json",PINS["fresh"]);validate_fresh(fresh)
 for spelling,row in fresh["full_source_inputs"].items():
  need(set(row)=={"bytes","sha256"} and len(bind(Path(spelling),row["sha256"]))==row["bytes"],"every fresh complete source readback input")
 controls=j(PAIR/"source-controls.json",PINS["controls"]);validate_controls(controls)
 pair=j(PAIR/"report.json",PINS["pair"]);validate_pair(pair)
 need(chain["build_sha256"]==pair["build_sha256"] and pair["source_controls_sha256"]==chain["source_controls_sha256"],"chain and full pair agreement")
 processes(pair["processes"],PAIR/"logs",bind,expected_timeouts=[600,7200,1800,1800,1800])
 for spelling,row in pair["source_inputs"].items():
  path=Path(spelling);raw=bind(path,row["sha256"])
  need(set(row)=={"bytes","sha256","mode","snapshot"} and len(raw)==row["bytes"]
   and stat.S_IMODE(path.lstat().st_mode)==row["mode"]
   and row["snapshot"]==str(PAIR/"source-inputs"/row["sha256"])
   and bind(Path(row["snapshot"]),row["sha256"])==raw,"all1549 original pair source bytes and snapshots")
 projection=j(PAIR/"candidate/projection.json",pair["source_projection_sha256"])
 need(projection["source_sha256"]==SOURCE and projection["functions"]==1247
  and projection["complete_source_inverse_chain_verified"] and projection["complete_parent_byte_inverse"]
  and projection["complete_intermediate_normalization_inverse"] and not projection["native_execution_performed"],
  "complete actual source projection before both builds")
 generic=load(TOOLS/"unified_cpu/qualify.py",GENERIC,bind,"exact1247_expm_original_generic_pair_reader")
 builds=[]
 for i,pin in enumerate(BUILDS,1):
  directory=PAIR/("native-"+str(i));record=j(directory/"build.json",pin)
  actual,physical=generic.admit_build(R,directory)
  need(actual==record and actual["source_sha256"]==SOURCE and actual["native_sha256"]==NATIVE
   and actual["functions"]==actual["complete_core_bodies_matched"]==1247
   and len(actual["units"])==25 and len(actual["processes"])==26
   and actual["objects_reused"] is False and actual["all_inputs_unchanged"] is True,"original full physical independent build admission")
  for path,raw in physical.items():need(bind(path,sha(raw))==raw,"every complete original generic-reader input")
  builds.append(record)
 need(builds[0]["units"]==builds[1]["units"],"both complete ordered unit inventories")
 expected_names=["runtime.hepta","heptatorch"]
 for row in builds[0]["units"]:expected_names.extend((row["name"]+".hepta",row["name"]+".o"))
 need([r["name"]for r in pair["full_byte_comparisons"]]==expected_names and len(set(expected_names))==52,
  "complete ordered25-unit artifact coverage")
 for row in pair["full_byte_comparisons"]:
  paths=[PAIR/n/row["name"]for n in ("native-1","native-2")]
  values=[bind(p,row["sha256"])for p in paths]
  need(values[0]==values[1] and len(values[0])==row["bytes"] and row["complete_bytes_equal"] is True
   and row["independent_file_identity"] is True
   and (paths[0].stat().st_dev,paths[0].stat().st_ino)!=(paths[1].stat().st_dev,paths[1].stat().st_ino),"all52 actual independent cold artifacts")
 return dict(chain=chain,pair=pair,source_report=sr,
  source_report_sha256=PINS["source_report"],cold_chain_sha256=PINS["chain"],cold_pair_sha256=PINS["pair"],
  candidate_verifier_project_sha256=BRIDGE_PROJECT,candidate_verifier_contract_sha256=BRIDGE_CONTRACT,
  native_executed_by_admission=False,numerical_qualification_transferred=False)
