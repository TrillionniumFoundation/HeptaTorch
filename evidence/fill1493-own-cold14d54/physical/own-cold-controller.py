#!/usr/bin/env python3
"""Inactive fill163 own1493 cold draft. Exact own SOURCE bindings are mandatory; execute no Tensor or Torch request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"tensor-masked-scatter1475-draft-v1/source-v4"
Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_scatter_v4"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"tensor-masked-scatter1475-draft-v1/native-build-v4"
SOURCE="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
CONFIG_PATH=B/"continuation-inputs/scope-masked-scatter1475-own-cold-config-v4.json"
CONFIG_SHA="208f5c07dd476ff5fca6ce6181da51ed190994df5cc139255e2c1945aabf37c1"
WHERE_S=B/"tensor-where1487-promotion-draft-v1/source-v1"
WHERE_Q=B/"HeptaTorch/tools/current_runtime/tensor_where_promotion1487_source_v1"
WHERE_OUT=B/"tensor-where1487-promotion-draft-v1/native-build-v1"
WHERE_SOURCE="9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1"
WHERE_CONFIG_PATH=B/"continuation-inputs/scope-where1487-promotion-own-cold-config-v1.json"
WHERE_CONFIG_SHA="d118a6c102e6856927bb18b6ce22fd86f8391c660d5e0b6c41a75767f7912a60"
FILL_S=B/"tensor-rankn-fill1493-draft-v1/source-v1"
FILL_Q=B/"HeptaTorch/tools/current_runtime/tensor_rankn_fill_source_v1"
FILL_OUT=B/"tensor-rankn-fill1493-draft-v1/native-build-v1"
FILL_SOURCE="69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c"
FILL_CONFIG_PATH=B/"continuation-inputs/runtime-fill163-own-cold-config-v1.json"
FILL_CONFIG_SHA="d49a9372c21d214ef570d72f347f566f5e85491e9607618f6ccf74c26d936f7b"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged original bytes/mode");WATCH[str(p)]=row;return raw
def write(p,b):
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only evidence")
def mod(p,h,name):
 raw=read(p,h);m=type(sys)(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def source_configuration():
 raw=read(CONFIG_PATH,CONFIG_SHA);config=json.loads(raw)
 need(config["schema"]=="heptatorch.masked-scatter1475.own-cold-configuration.v1"and config["source_actual_frozen"]is True,"cold refuses unfrozen or unexecuted SOURCE configuration")
 candidate=config["candidate"]
 need(candidate["source_sha256"]==SOURCE and candidate["functions"]==1475 and candidate["parent_source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"and candidate["parent_functions"]==1467,"entire own candidate and frozen1467 parent")
 actual=config["source_actual"];need(type(actual)is dict and set(actual)=={"job_id","units","production_files","output_pages","files"},"complete final actual SOURCE envelope")
 need(type(actual["job_id"])is str and actual["job_id"]and type(actual["units"])is int and 2<actual["units"]<=64 and type(actual["production_files"])is int and actual["production_files"]>1 and type(actual["output_pages"])is int and actual["output_pages"]>0,"actual SOURCE denominators, never prior cold object counts")
 expected={"contract":Q/"source-contract.json","report":S/"report.json","authority":S/"actual-authority-raw-v1.json","source_intent":B/"continuation-inputs/scope-masked-scatter1475-complete-source-v4-intent.json","partition_record":S/"partition/partition.json","partition_manifest":S/"partition/manifest.json","controls_own":S/"source-controls.json","controls1467":S/"original1467-source-controls.json","controls1457":S/"original1457-source-controls.json","controls1445":S/"original1445-source-controls/source-controls.json","source_proof":S/"source-proof.json","input_inventory":S/"input-inventory.json"}
 need(type(actual["files"])is dict and set(actual["files"])==set(expected),"complete exact source evidence file denominator")
 for role,path in expected.items():
  row=actual["files"][role]
  need(type(row)is dict and set(row)=={"path","bytes","sha256","mode"}and row["path"]==str(path),"one exact frozen source evidence path")
  need(type(row["bytes"])is int and row["bytes"]>0 and type(row["sha256"])is str and len(row["sha256"])==64 and set(row["sha256"])<=set("0123456789abcdef")and type(row["mode"])is int and 0<=row["mode"]<=0o7777,"whole source evidence identity and actual mode")
 return config,actual,raw
def bound_source(actual,role):
 row=actual["files"][role];raw=read(Path(row["path"]),row["sha256"])
 need(len(raw)==row["bytes"]and stat.S_IMODE(Path(row["path"]).lstat().st_mode)==row["mode"],"complete actual source bytes/mode "+role)
 return raw
def verify_source_authority(auth,intent,report,actual):
 need(auth["schema"]=="heptatorch.original-H-authority.v1"and auth["request"]==intent["request"],"entire actual SOURCE request and exact original-H envelope")
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);job=actual["job_id"]
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==job,"own original SOURCE job identity")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual SOURCE terminal success")
 need(type(auth["output_pages_raw"])is list and len(auth["output_pages_raw"])==actual["output_pages"],"all exact actual output pages")
 parts={"stdout":[],"stderr":[]};offsets={"stdout":0,"stderr":0};eofs={"stdout":False,"stderr":False}
 for raw_page in auth["output_pages_raw"]:
  need(type(raw_page)is str and not all(eofs.values()),"one ordered raw page until both EOF")
  page=json.loads(raw_page);need(page["job_id"]==job,"every original page bound to same SOURCE job")
  for kind in("stdout","stderr"):
   stream=page[kind];data=stream["text"].encode();limit=status["log_bytes"][kind]["stored"]
   need(type(stream["offset"])is int and type(stream["next_offset"])is int and type(stream["size"])is int and stream["offset"]==offsets[kind]and stream["next_offset"]==offsets[kind]+len(data)and stream["size"]==limit and stream["next_offset"]<=limit and data==bytes.fromhex(stream["bytes_hex"]),"continuous whole raw bytes, text and total stream extent")
   need(type(stream["eof"])is bool and(not eofs[kind]or(not data and stream["eof"]))and stream["eof"]==(stream["next_offset"]==limit),"exact original EOF progression")
   parts[kind].append(data);offsets[kind]=stream["next_offset"];eofs[kind]=stream["eof"]
 for kind in("stdout","stderr"):
  need(eofs[kind]and offsets[kind]==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"complete original seen/stored/EOF with no truncation or sync error")
 stdout=b"".join(parts["stdout"]);stderr=b"".join(parts["stderr"])
 need(not stderr and json.loads(stdout)==report,"lossless complete SOURCE report equals the entire original stdout")
 return job
def parent_source_preflight():
 configuration,actual,configuration_raw=source_configuration()
 raw=read(S/"aggregate.hepta",SOURCE)
 need(len(raw)==configuration["candidate"]["source_bytes"],"whole own candidate extent")
 contract_raw=bound_source(actual,"contract");contract=json.loads(contract_raw)
 need(contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)and contract["functions"]==1475 and contract["parent_functions"]==1467 and contract["semantic_reference_frozen"]is True and not contract["compiler_executed"]and not contract["native_executed"],"own final SOURCE identity and scope")
 report=json.loads(bound_source(actual,"report"));auth=json.loads(bound_source(actual,"authority"));source_intent=json.loads(bound_source(actual,"source_intent"))
 job=verify_source_authority(auth,source_intent,report,actual)
 units=actual["units"];processes=units+1
 need(report["source_sha256"]==SOURCE and report["source_bytes"]==len(raw)and report["functions"]==1475 and report["source_variants"]==48 and report["source_identity_refusals"]==96 and report["partition_units"]==units and report["production_files"]==actual["production_files"]==len(contract["local_inputs"])+1,"whole actual own source gates and actual partition denominator")
 need(report["own_complete_parser_diagnostic_roundtrips"]==49 and report["inherited1467_complete_parser_diagnostic_roundtrips"]==37 and report["inherited1457_complete_parser_diagnostic_roundtrips"]==41 and report["complete_parser_diagnostic_roundtrips"]==127,"all complete typed diagnostics retained")
 need(report["inherited1467_variants"]==36 and report["inherited1467_identity_refusals"]==72 and report["inherited1457_variants"]==40 and report["inherited1457_identity_refusals"]==80 and report["inherited1445_variants"]==20 and report["inherited1445_identity_refusals"]==40 and report["inherited1445_original_refusal_constructions"]==12 and report["inherited1445_combined_core_constructions"]==8,"all original1467 and older source controls preserved")
 need(report["whole1467_inverse"]and report["whole1457_inverse"]and report["whole1445_inverse"]and report["whole158_inverse"]and report["whole159_inverse"]and report["maximum_block_arguments"]==16 and report["public_entry_unchanged"],"all actual whole-source inverse and ABI gates")
 need(all(report[k]is False for k in("reference_executed","compiler_executed","native_executed","Torch_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified")),"no numerical qualification imported")
 need(report["source_contract_sha256"]==sha(contract_raw)and contract["units_planned"]==units,"actual emitted source contract and complete actual partition count")
 for role,field in(("partition_manifest","manifest_sha256"),("controls_own","controls_sha256"),("controls1467","inherited1467_controls_sha256"),("controls1457","inherited1457_controls_sha256"),("controls1445","inherited1445_controls_sha256"),("source_proof","source_proof_sha256"),("input_inventory","input_inventory_sha256")):
  need(actual["files"][role]["sha256"]==report[field],"every frozen actual evidence digest matches original SOURCE report")
 partition_record=json.loads(bound_source(actual,"partition_record"))
 need(partition_record["compiler_executed"] is False and partition_record["full_HIA_semantics_claimed"] is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1475 and partition["source_sha256"]==SOURCE and partition["units_planned"]==units and partition["complete_core_bodies_matched"]==1475,"unchanged partitioner complete actual source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"masked_scatter1475_%02d"%i for i in range(units-2)},"exact actual core unit set and two original support units")
 manifest=json.loads(bound_source(actual,"partition_manifest"))
 need(len(manifest["units"])==units and {row["name"]for row in manifest["units"]}==set(partition["module_dependencies"]),"actual manifest/dependency bijection")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"entire local source actual mode")
 for role in("controls_own","controls1467","controls1457","controls1445","source_proof","input_inventory"):bound_source(actual,role)
 composer=mod(Q/"project.py",contract["local_inputs"]["project.py"],"scope_masked_scatter1475_cold_source")
 own_proof=composer.verify_source(raw,read)
 need(own_proof["source_sha256"]==SOURCE and own_proof["source_bytes"]==len(raw)and own_proof["functions"]==1475 and own_proof["parent_functions"]==1467 and own_proof["unchanged_parent_functions"]==1466,"own whole1475 source and actual parent counts")
 need(own_proof["complete_parent_inverse"]and own_proof["complete_public_entry_unchanged"]and own_proof["complete_previous_dispatcher_alias"]and own_proof["complete_response_emitter_inverse"]and own_proof["native_qualification_transferred"]is False,"own complete1467 inverse and public entry without qualification transfer")
 need(own_proof["complete_inactive161_inverse"]is True and report["whole_inactive161_inverse"]is True and own_proof["semantic_revision_changed_functions"]==report["semantic_revision_changed_functions"]==configuration["semantic_revision"]["two_functions"],"entire old inactive1475 inverse and only two changed bodies")
 need(own_proof["complete_failed_source_v2_inverse"]is True and report["whole_failed_source_v2_inverse"]is True and own_proof["separator_removed_bytes"]==report["separator_removed_bytes"]==configuration["separator_revision"]["removed_extra_LF_bytes"]==8 and own_proof["all1475_complete_bodies_unchanged_by_separator_revision"]is True and report["all1475_complete_bodies_unchanged_by_separator_revision"]is True,"exact eight-LF source correction and whole failed-v2 inverse")
 observed=own_proof["bounded_fixed48_characterization"]
 need(observed==report["bounded_fixed48_characterization"]and observed["job_id"]==configuration["semantic_revision"]["actual48_job"]and observed["cases"]==48 and observed["successes"]==40 and observed["rejected"]==8 and observed["initial_output_Version"]==0 and observed["raw_Bool65_cases"]==8 and observed["full_matrix_qualified"]is False and observed["outer_gap_Bool_unobserved"]is True,"same bounded actual48 evidence without full-matrix qualification")

 proof=own_proof["parent_proof"]
 need(proof["complete_parent_inverse"]and proof["functions"]==1467 and proof["unchanged_parent_functions"]==1456 and proof["source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"and proof["source_bytes"]==4786676,"entire frozen1467 source proof retained")
 need(proof["parent_source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"and proof["parent_functions"]==1457 and proof["complete_public_entry_unchanged"]and proof["complete_previous_dispatcher_alias"]and proof["complete_response_emitter_inverse"]and proof["native_qualification_transferred"]is False,"whole unchanged1457 parent and public entry")
 combined_proof=proof["parent_proof"]
 need(combined_proof["source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"and combined_proof["functions"]==1457 and combined_proof["complete_parent_inverse"]and combined_proof["complete_component158_inverse"]and combined_proof["complete_component159_inverse"]and combined_proof["all12_component_bodies_unchanged"]and combined_proof["both_previous_command_aliases_complete"]and combined_proof["native_qualification_transferred"]is False,"all original combined1457 proof predicates")
 component158_proof=combined_proof["component_proofs"]["158"]
 component159_proof=combined_proof["component_proofs"]["159"]
 need(component158_proof["source_sha256"]=="fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621"and component158_proof["functions"]==1451 and component158_proof["complete_parent_inverse"]and component158_proof["unchanged_parent_functions"]==1444,"original1451 count158 full inverse retained")
 need(component159_proof["source_sha256"]=="8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d"and component159_proof["functions"]==1451 and component159_proof["complete_parent_inverse"]and component159_proof["native_qualification_transferred"]is False,"original1451 nonzero159 full inverse retained")
 need(component158_proof["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and component158_proof["parent_functions"]==1445 and component158_proof["old138_and_155_156_157_unchanged"]and component158_proof["whole_singleton_copy_component_unchanged"]and component158_proof["direct_count_no_singleton_copy_branch"]and component158_proof["native_qualification_transferred"]is False,"complete1445 parent and existing operators; no qualification transfer")
 parent_proof=combined_proof["parent_proof"]
 need(parent_proof==component158_proof["complete1445_parent_proof"]==component159_proof["parent_proof"],"entire common1445 proof equals both independent original components")
 need(parent_proof["source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and parent_proof["functions"]==1445,"actual complete1445 proof identity")
 need(parent_proof["parent_source_sha256"]=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"and parent_proof["component1433_source_sha256"]=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"and parent_proof["complete_original1433_projection"]and parent_proof["complete_original1411_projection"]and parent_proof["all1432_component_nondispatch_bodies_unchanged"]and parent_proof["all155_156_157_dispatch_and_kernel_bodies_unchanged"]and parent_proof["native_qualification_transferred"] is False,"whole1443 inverse and exact1433/1411 projections without qualification transfer")
 for path,pin in own_proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 return dict(raw=raw,proof=own_proof,configuration=configuration,actual=actual,report=report,contract=contract)
def where_source_configuration():
 S=WHERE_S;Q=WHERE_Q;SOURCE=WHERE_SOURCE
 raw=read(WHERE_CONFIG_PATH,WHERE_CONFIG_SHA);config=json.loads(raw)
 need(config["schema"]=="heptatorch.where1487-promotion.own-cold-configuration.v1"and config["source_actual_frozen"]is True,"cold refuses unfrozen or unexecuted SOURCE configuration")
 candidate=config["candidate"]
 need(candidate["source_sha256"]==SOURCE and candidate["functions"]==1487 and candidate["parent_source_sha256"]=="d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"and candidate["parent_functions"]==1486,"entire own candidate and frozen1486 parent")
 actual=config["source_actual"];need(type(actual)is dict and set(actual)=={"job_id","units","production_files","output_pages","files"},"complete final actual SOURCE envelope")
 need(type(actual["job_id"])is str and actual["job_id"]and type(actual["units"])is int and 2<actual["units"]<=64 and type(actual["production_files"])is int and actual["production_files"]>1 and type(actual["output_pages"])is int and actual["output_pages"]>0,"actual SOURCE denominators, never prior cold object counts")
 expected={"contract":Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_where_promotion1487_source_v1/source-contract.json"),"report":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/report.json"),"authority":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/actual-authority-raw-v1.json"),"source_intent":Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where1487-promotion-complete-source-v1-intent.json"),"partition_record":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/partition/partition.json"),"partition_manifest":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/partition/manifest.json"),"controls_own":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/source-controls.json"),"source_proof":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/source-proof.json"),"input_inventory":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/input-inventory.json"),"parent_binding":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/historical-parent-SOURCE-binding.json"),"parent_proof":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/parent-proof.json"),"baseline":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/complete-baseline-parser-diagnostic.json")}
 need(type(actual["files"])is dict and set(actual["files"])==set(expected),"complete exact source evidence file denominator")
 for role,path in expected.items():
  row=actual["files"][role]
  need(type(row)is dict and set(row)=={"path","bytes","sha256","mode"}and row["path"]==str(path),"one exact frozen source evidence path")
  need(type(row["bytes"])is int and row["bytes"]>0 and type(row["sha256"])is str and len(row["sha256"])==64 and set(row["sha256"])<=set("0123456789abcdef")and type(row["mode"])is int and 0<=row["mode"]<=0o7777,"whole source evidence identity and actual mode")
 return config,actual,raw
def completed_parent_source_preflight():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 S=WHERE_S;Q=WHERE_Q;OUT=WHERE_OUT;SOURCE=WHERE_SOURCE
 need(OUT==WHERE_OUT,"historical parent namespace is fixed; no parent build is run")
 own=read(Path(__file__))
 configuration,actual,configuration_raw=where_source_configuration()
 prior=parent_source_preflight()
 raw=read(S/"aggregate.hepta",SOURCE);need(len(raw)==configuration["candidate"]["source_bytes"],"whole own candidate extent")
 contract_raw=bound_source(actual,"contract");contract=json.loads(contract_raw)
 need(contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)and contract["functions"]==1487 and contract["parent_functions"]==1486 and not contract["compiler_executed"]and not contract["native_executed"],"own final SOURCE identity and scope")
 report=json.loads(bound_source(actual,"report"));auth=json.loads(bound_source(actual,"authority"));source_intent=json.loads(bound_source(actual,"source_intent"))
 job=verify_source_authority(auth,source_intent,report,actual)
 units=actual["units"];processes=units+1
 need(configuration["limits"]["expected_objects"]==units and configuration["limits"]["expected_processes"]==processes,"counts only from final actual SOURCE")
 need(report["status"]=="PASS_WHERE1487_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"and report["source_sha256"]==SOURCE and report["source_bytes"]==len(raw)and report["functions"]==1487 and report["source_variants"]==15 and report["source_identity_refusals"]==30 and report["partition_units"]==units and report["production_files"]==actual["production_files"]==len(contract["local_inputs"])+1,"whole actual own SOURCE gates and partition denominator")
 need(report["new_complete_parser_diagnostic_roundtrips"]==contract["new_complete_parser_diagnostic_roundtrips"]==16 and report["historical_complete_parser_diagnostic_roundtrips"]==contract["historical_parent_complete_parser_diagnostics"]==164 and report["historical_controls_reexecuted"]is False and contract["historical_parent_controls_reexecuted"]is False,"new16 and historical164 distinct with no rerun or transfer")
 need(report["complete_parent_inverse"]is True and report["complete_parent_public_source_proof_equal"]is True and report["parent_functions"]==1486 and report["unchanged_parent_functions"]==1484 and report["original_parent_source_inputs"]==426 and report["maximum_block_arguments"]==16,"entire1486 inverse and original ABI gates")
 need(all(report[k]is False for k in("reference_executed","compiler_executed","native_executed","Torch_executed","HIA_interpreted","native_qualification_transferred","semantic_mutant_kills_claimed","full_upstream_contract_qualified")),"no numerical execution credit imported")
 need(report["source_contract_sha256"]==sha(contract_raw)and contract["units_planned"]==units,"actual emitted contract and source-only partition count")
 for role,field in(("partition_manifest","manifest_sha256"),("controls_own","controls_sha256"),("source_proof","source_proof_sha256"),("input_inventory","input_inventory_sha256")):
  need(actual["files"][role]["sha256"]==report[field],"every reported frozen evidence digest")
 partition_record=json.loads(bound_source(actual,"partition_record"))
 need(partition_record["compiler_executed"]is False and partition_record["full_HIA_semantics_claimed"]is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1487 and partition["source_sha256"]==SOURCE and partition["units_planned"]==units and partition["complete_core_bodies_matched"]==1487,"fixed partitioner entire actual source")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"where1487_%02d"%i for i in range(units-2)},"actual core unit set and two original support units")
 manifest=json.loads(bound_source(actual,"partition_manifest"));need(len(manifest["units"])==units and{row["name"]for row in manifest["units"]}==set(partition["module_dependencies"]),"manifest dependency bijection")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"all complete source files and modes")
 for role in("controls_own","source_proof","input_inventory","parent_binding","parent_proof","baseline"):bound_source(actual,role)
 composer=mod(Q/"project.py",contract["local_inputs"]["project.py"],"scope_where1487_cold_source")
 own_proof=composer.verify_source(raw,read)
 need(own_proof["source_sha256"]==SOURCE and own_proof["source_bytes"]==len(raw)and own_proof["functions"]==1487 and own_proof["parent_functions"]==1486 and own_proof["unchanged_parent_functions"]==1484,"own entire1487 and original parent counts")
 need(own_proof["complete_parent_inverse"]and own_proof["complete_public_entry_unchanged"]and own_proof["complete_dispatcher_unchanged"]and own_proof["complete_conversion_helpers_unchanged"]and own_proof["native_qualification_transferred"]is False,"whole source inverse and unchanged public entry/conversion helpers")
 parent=read(composer.PARENT,composer.CONFIG["parent_source_sha256"])
 need(composer.recover_parent(raw,read)==parent and own_proof["parent_proof"]["parent_proof"]==prior["proof"],"whole1486 inverse and unchanged1475 predecessor proof")
 need(own_proof["parent_proof"]["parent_source_sha256"]==sha(prior["raw"])and own_proof["parent_proof"]["complete_parent_inverse"]is True,"entire unchanged1475 chain")
 observed=own_proof["parent_original_fixed48_characterization"]
 need(observed==configuration["original_fixed48_characterization"]==report["original_fixed48_characterization"],"all original fixed48 observations unchanged")
 need(observed["successes"]==45 and observed["rejected"]==3 and observed["cases"]==48 and observed["record_controls_reexecuted"]==0 and observed["reference_reexecuted"]is False and observed["full_upstream_contract_qualified"]is False,"finite reference boundary with no qualification transfer")
 need(contract["original_reference_sha256"]==observed["observations_sha256"]and contract["reference_indices"]==[46,47],"exact two newly admitted original cases")
 parent_binding=json.loads(bound_source(actual,"parent_binding"))
 need(parent_binding["historical_parser_diagnostics"]==164 and parent_binding["newly_executed_historical_controls"]==0 and parent_binding["qualification_transferred"]is False,"historical parent control result remains historical")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(own_proof[key]is False,"no inherited or own numerical execution credit")
 for path,pin in own_proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 return dict(raw=raw,proof=own_proof,configuration=configuration,actual=actual,report=report,contract=contract,job_id=job)

def fill_source_configuration():
 S=FILL_S;Q=FILL_Q;SOURCE=FILL_SOURCE
 need(FILL_CONFIG_SHA!="UNBOUND_OWN_ACTUAL_SOURCE_CONFIGURATION","own cold draft refuses missing actual SOURCE bindings")
 raw=read(FILL_CONFIG_PATH,FILL_CONFIG_SHA);config=json.loads(raw)
 need(config["schema"]=="heptatorch.fill163.own-cold-configuration.v1"and config["source_actual_frozen"]is True,"cold refuses unfrozen or unexecuted SOURCE configuration")
 candidate=config["candidate"]
 need(candidate["source_sha256"]==SOURCE and candidate["functions"]==1493 and candidate["parent_source_sha256"]=="9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1"and candidate["parent_functions"]==1487,"entire own candidate and frozen1487 parent")
 actual=config["source_actual"];need(type(actual)is dict and set(actual)=={"job_id","units","production_files","output_pages","files"},"complete final actual SOURCE envelope")
 need(type(actual["job_id"])is str and actual["job_id"]and type(actual["units"])is int and 2<actual["units"]<=64 and type(actual["production_files"])is int and actual["production_files"]>1 and type(actual["output_pages"])is int and actual["output_pages"]>0,"actual SOURCE denominators, never prior cold object counts")
 expected={"contract":Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_fill_source_v1/source-contract.json"),"report":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/report.json"),"authority":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/actual-authority-raw-v1.json"),"source_intent":Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-fill163-complete-source-v1-intent.json"),"partition_record":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/partition/partition.json"),"partition_manifest":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/partition/manifest.json"),"controls_own":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/source-controls.json"),"source_proof":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/source-proof.json"),"input_inventory":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/input-inventory.json"),"parent_binding":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/historical-parent-SOURCE-binding.json"),"parent_proof":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/parent-proof.json"),"baseline":Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-fill1493-draft-v1/source-v1/complete-baseline-parser-diagnostic.json")}
 need(type(actual["files"])is dict and set(actual["files"])==set(expected),"complete exact source evidence file denominator")
 for role,path in expected.items():
  row=actual["files"][role]
  need(type(row)is dict and set(row)=={"path","bytes","sha256","mode"}and row["path"]==str(path),"one exact frozen source evidence path")
  need(type(row["bytes"])is int and row["bytes"]>0 and type(row["sha256"])is str and len(row["sha256"])==64 and set(row["sha256"])<=set("0123456789abcdef")and type(row["mode"])is int and 0<=row["mode"]<=0o7777,"whole source evidence identity and actual mode")
 return config,actual,raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 S=FILL_S;Q=FILL_Q;OUT=FILL_OUT;SOURCE=FILL_SOURCE
 need(not OUT.exists(),"one fresh cold build directory")
 own=read(Path(__file__))
 configuration,actual,configuration_raw=fill_source_configuration()
 prior=completed_parent_source_preflight()
 raw=read(S/"aggregate.hepta",SOURCE);need(len(raw)==configuration["candidate"]["source_bytes"],"whole own candidate extent")
 contract_raw=bound_source(actual,"contract");contract=json.loads(contract_raw)
 need(contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)and contract["functions"]==1493 and contract["parent_functions"]==1487 and len(contract["local_inputs"])==224 and contract["semantic_reference_frozen"]is False and not contract["compiler_executed"]and not contract["native_executed"],"own final SOURCE identity and scope")
 report=json.loads(bound_source(actual,"report"));auth=json.loads(bound_source(actual,"authority"));source_intent=json.loads(bound_source(actual,"source_intent"))
 job=verify_source_authority(auth,source_intent,report,actual)
 units=actual["units"];processes=units+1
 need(configuration["limits"]["expected_objects"]==units and configuration["limits"]["expected_processes"]==processes,"counts only from final actual SOURCE")
 need(report["status"]=="PASS_FILL1493_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"and report["source_sha256"]==SOURCE and report["source_bytes"]==len(raw)and report["functions"]==1493 and report["source_variants"]==32 and report["source_identity_refusals"]==64 and report["partition_units"]==units and report["production_files"]==actual["production_files"]==len(contract["local_inputs"])+1,"whole actual own SOURCE gates and partition denominator")
 need(report["new_complete_parser_diagnostic_roundtrips"]==contract["new_complete_parser_diagnostic_roundtrips"]==33 and report["historical_complete_parser_diagnostic_roundtrips"]==contract["historical_parent_complete_parser_diagnostics"]==180 and report["historical_controls_reexecuted"]is False and contract["historical_parent_controls_reexecuted"]is False,"new33 and historical180 distinct with no rerun or transfer")
 need(report["complete_parent_inverse"]is True and report["complete_parent_public_source_proof_equal"]is True and report["parent_functions"]==1487 and report["unchanged_parent_functions"]==1486 and report["original_parent_source_inputs"]==583 and report["maximum_block_arguments"]==16,"entire1487 inverse and original ABI gates")
 need(all(report[k]is False for k in("reference_executed","compiler_executed","native_executed","Torch_executed","HIA_interpreted","native_qualification_transferred","semantic_mutant_kills_claimed","full_upstream_contract_qualified")),"no numerical execution credit imported")
 need(report["source_contract_sha256"]==sha(contract_raw)and contract["units_planned"]==units,"actual emitted contract and source-only partition count")
 for role,field in(("partition_manifest","manifest_sha256"),("controls_own","controls_sha256"),("source_proof","source_proof_sha256"),("input_inventory","input_inventory_sha256")):
  need(actual["files"][role]["sha256"]==report[field],"every reported frozen evidence digest")
 partition_record=json.loads(bound_source(actual,"partition_record"))
 need(partition_record["compiler_executed"]is False and partition_record["full_HIA_semantics_claimed"]is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1493 and partition["source_sha256"]==SOURCE and partition["units_planned"]==units and partition["complete_core_bodies_matched"]==1493,"fixed partitioner entire actual source")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"fill1493_%02d"%i for i in range(units-2)},"actual core unit set and two original support units")
 manifest=json.loads(bound_source(actual,"partition_manifest"));need(len(manifest["units"])==units and{row["name"]for row in manifest["units"]}==set(partition["module_dependencies"]),"manifest dependency bijection")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"all complete source files and modes")
 for role in("controls_own","source_proof","input_inventory","parent_binding","parent_proof","baseline"):bound_source(actual,role)
 composer=mod(Q/"project.py",contract["local_inputs"]["project.py"],"runtime_fill1493_cold_source")
 own_proof=composer.verify_source(raw,read)
 need(own_proof["source_sha256"]==SOURCE and own_proof["source_bytes"]==len(raw)and own_proof["functions"]==1493 and own_proof["parent_functions"]==1487 and own_proof["unchanged_parent_functions"]==1486,"own entire1493 and original parent counts")
 need(own_proof["complete_parent_inverse"]and own_proof["complete_public_entry_unchanged"]and own_proof["complete_dispatcher_unchanged"]is False and own_proof["complete_previous_dispatcher_alias"]is True and own_proof["complete_old_fill_address_Version_helpers_unchanged"]is True and own_proof["native_qualification_transferred"]is False,"whole source inverse and unchanged public entry/fill helpers")
 parent=read(composer.PARENT,composer.CONFIG["parent_source_sha256"])
 need(composer.recover_parent(raw,read)==parent and own_proof["parent_proof"]==prior["proof"],"whole1487 inverse and exact complete prior SOURCE proof")
 need(own_proof["parent_source_sha256"]==sha(prior["raw"])and own_proof["parent_proof"]["complete_parent_inverse"]is True,"entire unchanged1487 chain")
 observed=own_proof["parent_original_fixed48_characterization"]
 need(observed==configuration["original_parent_fixed48_characterization"]==report["original_fixed48_characterization"]==prior["proof"]["parent_original_fixed48_characterization"],"all original fixed48 observations unchanged")
 need(observed["successes"]==45 and observed["rejected"]==3 and observed["cases"]==48 and observed["record_controls_reexecuted"]==0 and observed["reference_reexecuted"]is False and observed["full_upstream_contract_qualified"]is False,"finite reference boundary with no qualification transfer")
 need(prior["contract"]["original_reference_sha256"]==observed["observations_sha256"]and prior["contract"]["reference_indices"]==[46,47],"original parent where promotion observations remain fixed")
 need(contract["semantic_reference_frozen"]is False and own_proof["semantic_reference_frozen"]is False and own_proof["fill163_semantic_observations_pending"]is True and report["fill163_fixed48_observations_pending"]is True,"own fill semantics and numerical comparison remain pending")
 parent_binding=json.loads(bound_source(actual,"parent_binding"))
 need(parent_binding["historical_parser_diagnostics"]==180 and parent_binding["newly_executed_historical_controls"]==0 and parent_binding["qualification_transferred"]is False,"historical parent control result remains historical")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(own_proof[key]is False,"no inherited or own numerical execution credit")
 for path,pin in own_proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","runtime_fill1493_exact_builder")
 need(builder.LIMITS==contract["unit_limits"]==partition_record["limits"]==report["fixed_limits"]and units<=builder.LIMITS["objects"],"all original build and SOURCE limits equal; actual own unit count within bound")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.fill163.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,configuration_sha256=sha(configuration_raw),actual_SOURCE_units=units,actual_expected_tool_processes=processes,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1493 and built["units_planned"]==units and built["complete_core_bodies_matched"]==1493 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own exact SOURCE-derived fresh compiler objects and link")
 need(len(built["processes"])==processes and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all actual SOURCE-derived tool outcomes and complete EOF")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_FILL163_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1493,units=units,tool_processes=processes,configuration_sha256=sha(configuration_raw),build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own);write(OUT/"own-cold-config.json",configuration_raw)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
