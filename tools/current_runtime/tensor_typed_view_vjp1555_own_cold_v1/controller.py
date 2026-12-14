#!/usr/bin/env python3
"""Own1555 cold bound to actual174c5: fresh30 objects plus link; no result ELF/Tensor/Torch execution."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-typed-view-vjp1555-draft-v1/source-v1")
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_typed_view_vjp1555_source_v1")
OUT=B/"tensor-typed-view-vjp1555-draft-v1/native-build-v1"
CONFIG_PATH=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-own-cold-config-v1.json")
CONFIG_SHA="d25ed83ebef8882cca15fbde2d0e49ebcd872fc47cb319225dc3747ec9ce769d"
SOURCE="44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"
SOURCE_CONTRACT="fb0b7505861deb8a2b1ecb2f2e65610314e12a32b8860c82ef28988f4d2fa109"
BUILD_CONTRACT="6dccf97fe0fd6e5e7e8d6a9c2062ab3a12e97779e81e178d4c2b0749dbd688c6"
SOURCE_INTENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-typed-view-vjp1555-complete-source-intent-v1.json")
SOURCE_INTENT_SHA="32a8845c6305d272429eaad1428ab81fa9c826d49654a8f93a13f663543595ff"
SOURCE_REQUEST_SHA="5a462e333bab64452855bbe19b9c9c1ff0c876243c3e6bb6c50b35aa442f9c69"
AUTHORITY_PATH=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-source174c5-original-authority-v1.json")
SOURCE_OUTPUTS=("source-build-contract.json","source-proof.json","source-controls.json","typed-ssa14.json","typed-ssa14-stdout.txt","function-identities.json","package-source-manifest.json","input-inventory.json","partition/manifest.json","partition/partition.json","aggregate.hepta","parent1542.hepta","whole-derivation.json","source-config.json")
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
def source_configuration():
 configuration_raw=read(CONFIG_PATH,CONFIG_SHA);configuration=json.loads(configuration_raw)
 need(configuration["schema"]=="heptatorch.typed-vjp1555.own-cold-configuration.v1"and configuration["source_directory"]==str(S)and configuration["package_directory"]==str(Q)and configuration["output_directory"]==str(OUT),"exact own source, package and fresh build namespaces")
 need(configuration["candidate"]==dict(bytes=5095294,sha256=SOURCE,git_blob_sha1="2266f170119869ce4e92df3c1c64c57b06e6a74f")and configuration["functions"]==1555,"complete current1555 candidate")
 need(configuration["limits"]==dict(expected_objects=30,expected_processes=31,cpu_quota_percent=100,memory_max_bytes=17179869184,timeout_seconds=3600,each_native_tool_timeout_seconds=120,minimum_free_bytes=17179869184,session_timeout_seconds=120),"all original cold resources and own30 objects plus link")
 actual=configuration["actual_SOURCE"]
 paths={relative:str(S/relative)for relative in SOURCE_OUTPUTS}
 paths.update(contract=str(Q/"source-contract.json"),report=str(S/"report.json"),source_intent=str(SOURCE_INTENT),authority=str(AUTHORITY_PATH))
 need(actual["units"]==30 and actual["source_files"]==216 and actual["local_inputs"]==215 and set(actual["files"])==set(paths),"all exact18 complete SOURCE roles and denominator")
 need(actual["output_pages"]==1 and actual["job_id"]=="1a2738b5e43-10ced-174c5","actual original job and exact one whole raw output page")
 for role,path in paths.items():
  row=actual["files"][role]
  need(set(row)=={"path","bytes","sha256","mode"}and row["path"]==path and type(row["bytes"])is int and row["bytes"]>=0 and type(row["sha256"])is str and len(row["sha256"])==64 and type(row["mode"])is int and row["mode"]in(0o600,0o644),"complete fixed whole-byte file binding "+role)
 need(actual["files"]["contract"]["sha256"]==SOURCE_CONTRACT and actual["files"]["source-build-contract.json"]["sha256"]==BUILD_CONTRACT and actual["files"]["source_intent"]["sha256"]==SOURCE_INTENT_SHA,"exact current contract, build contract and source intent")
 need(actual["files"]["aggregate.hepta"]["bytes"]==5095294 and actual["files"]["aggregate.hepta"]["sha256"]==SOURCE and actual["files"]["parent1542.hepta"]["bytes"]==5062247 and actual["files"]["parent1542.hepta"]["sha256"]=="329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1","whole own and exact1542 parent source evidence")
 return configuration,actual,configuration_raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 need(not OUT.exists()and not(OUT.parent/"cold-v1-admission.json").exists(),"one fresh cold build and admission")
 own=read(Path(__file__))
 configuration,actual,configuration_raw=source_configuration()
 contract_raw=bound_source(actual,"contract");contract=json.loads(contract_raw)
 build_contract_raw=bound_source(actual,"source-build-contract.json");build_contract=json.loads(build_contract_raw)
 report=json.loads(bound_source(actual,"report"));auth=json.loads(bound_source(actual,"authority"));source_intent=json.loads(bound_source(actual,"source_intent"))
 job=verify_source_authority(auth,source_intent,report,actual)
 request=source_intent["request"]
 need(sha(json.dumps(request,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode())==SOURCE_REQUEST_SHA,"entire original SOURCE request")
 need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6 and request["args"][4].encode()==read(S/"source-controller.py","cc426ae6ef48c1de704e9b278ac36f68fc006c29ea28f4072813bbbb512e777b")and sha(request["stdin"].encode())==request["args"][5],"whole actual source controller and configuration")
 need(request["timeout_seconds"]==600 and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296 and request["env"]=={}and request["idempotency_key"]=="scope-typed-view-vjp1555-complete-source-v1","exact existing SOURCE resources and identity")
 need(bound_source(actual,"source-config.json")==request["stdin"].encode(),"complete actual config equals original stdin")
 raw=bound_source(actual,"aggregate.hepta");parent=bound_source(actual,"parent1542.hepta")
 need(contract["schema"]=="heptatorch.typed-view-vjp1555.source-contract.v1"and contract["planned_namespace"]==str(Q)and contract["planned_output"]==str(S)and contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)==5095294 and contract["functions"]==1555 and contract["parent_functions"]==1542 and len(contract["local_inputs"])==215 and set(contract["local_inputs"])==set(contract["local_modes"]),"entire current216-file source identity and scope")
 need(contract["unchanged_parent_functions"]==1541 and contract["changed_parent_functions"]==["command"]and len(contract["added_functions"])==len(set(contract["added_functions"]))==13 and contract["wire"]==166,"all1555 bodies and exact new wire")
 need(report["status"]=="PASS_TYPED_VJP1555_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_AND14_SOURCE_IDENTITIES_ONLY"and report["source_sha256"]==SOURCE and report["source_bytes"]==len(raw)and report["functions"]==1555 and report["source_files"]==216 and report["source_local_inputs"]==215 and report["source_modes_all_exact"]and report["all_inputs_unchanged"],"entire own actual SOURCE success")
 need(report["source_contract_sha256"]==sha(contract_raw)and report["source_build_contract_sha256"]==sha(build_contract_raw)and report["unchanged_parent_functions"]==1541 and report["changed_parent_functions"]==contract["changed_parent_functions"]and report["added_functions"]==contract["added_functions"],"whole current source contracts and declared edits")
 need(report["complete_parent_inverse"]and report["complete1554_inverse"]and report["unchanged1554_functions"]==1553 and report["retained_wire165_and_prior_bodies_unchanged"],"all complete immediate parent and1554 readonly-lookup inverses")
 need((report["source_variants"],report["source_identity_refusals"],report["captured_identity_positive_checks"],report["typed_SSA_bodies"])==(14,28,2,14)and (contract["source_variants"],contract["source_identity_refusals"],contract["typed_SSA_bodies"])==(14,28,14),"all actual14 variants28 identity refusals2 positives14 complete SSA bodies")
 source_controls=json.loads(bound_source(actual,"source-controls.json"))
 need(source_controls["source_variants"]==14 and source_controls["source_identity_refusals"]==28 and len(source_controls["controls"])==14 and source_controls["captured_positive_checks"]==2 and sum(len(row["refusals"])for row in source_controls["controls"])==28 and source_controls["final_full_physical_recheck_required"],"complete exact original source controls")
 typed_raw=bound_source(actual,"typed-ssa14.json");typed=json.loads(typed_raw)
 need(typed_raw==read(Q/"frozen1555/local-ssa1555-v1.json",contract["local_inputs"]["frozen1555/local-ssa1555-v1.json"])and len(typed["checked_bodies"])==14 and typed["functions"]==1555 and typed["unchanged_parent_bodies"]==1541,"whole exact frozen14-body SSA result")
 need(report["model_results_development_evidence_only"]and contract["model_results_development_evidence_only"]and report["wire"]==166,"typed VJP source-only and development-only model boundary")
 need(report["unsupported"]==contract["unsupported"]==["general autograd or .grad accumulation","overlap or multi-edge gradient accumulation","F32/F64 extension1556","unqualified seed alias or unsupported geometry"],"explicit unchanged unsupported boundaries")
 for flag in("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_HIA_SSA_and_semantics_claimed","full_upstream_contract_qualified"):
  need(report[flag]is False,"no execution qualification imported "+flag)
 need(set(report["outputs"])==set(SOURCE_OUTPUTS),"all14 exact current SOURCE evidence roles")
 for role in SOURCE_OUTPUTS:
  row=actual["files"][role];announced=report["outputs"][role]
  need(announced["path"]==row["path"]and announced["bytes"]==row["bytes"]and announced["sha256"]==row["sha256"]and announced["mode"]==row["mode"],"actual reported complete evidence identity "+role)
  bound_source(actual,role)
 partition_record=json.loads(bound_source(actual,"partition/partition.json"));manifest=json.loads(bound_source(actual,"partition/manifest.json"))
 need(partition_record["status"]=="PASS_FIXED_SOURCE_ENVELOPE_AND_PARTITION_ONLY"and partition_record["compiler_executed"]is False and partition_record["full_HIA_SSA_and_semantics_claimed"]is False,"original fixed source-only partition")
 partition=partition_record["summary"];units=actual["units"];processes=units+1
 need(report["partition_units"]==partition["units_planned"]==units==30 and report["partition_summary"]==partition and partition["functions"]==partition["complete_core_bodies_matched"]==1555 and partition["source_sha256"]==SOURCE,"all actual30 source units and complete1555 partition")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"typed_view_vjp1555_%02d"%i for i in range(units-2)}and len(manifest["units"])==units and{row["name"]for row in manifest["units"]}==set(partition["module_dependencies"]),"exact30 unit/module dependency bijection")
 need(manifest==build_contract["expected_manifest"]and build_contract["source_contract_sha256"]==SOURCE_CONTRACT and build_contract["candidate"]==configuration["candidate"]and build_contract["functions"]==1555 and build_contract["own_fresh_object_count"]==units and build_contract["own_tool_processes"]==processes,"whole frozen original partition manifest and current cold denominator")
 need(build_contract["expected_source_variants"]==14 and build_contract["expected_identity_refusals"]==28 and build_contract["expected_typed_SSA_bodies"]==14 and build_contract["expected_identity_positive_checks"]==2,"original source/build contract counts")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"all complete current source bytes and modes")
 package=json.loads(bound_source(actual,"package-source-manifest.json"))
 need(type(package)is list and len(package)==216 and len({row["path"]for row in package})==216 and{row["path"]for row in package}==set(contract["local_inputs"])|{"source-contract.json"},"entire actual216-file source manifest")
 for row in package:
  path=Q/row["path"];data=read(path,row["sha256"])
  need(row["source_path"]==str(path)and row["bytes"]==len(data)and row["mode"]==stat.S_IMODE(path.lstat().st_mode)and row["git_blob_sha1"]==hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest(),"every complete manifest source/Git/mode")
 composer=mod(Q/"project.py",contract["local_inputs"]["project.py"],"nativeops_typed_vjp1555_cold_source")
 own_proof=composer.verify_source(raw,read)
 need(own_proof==json.loads(bound_source(actual,"source-proof.json"))and composer.recover_parent(raw,read)==parent,"entire original SOURCE proof and complete immediate1542 inverse")
 need(own_proof["functions"]==1555 and own_proof["parent_functions"]==1542 and own_proof["unchanged_parent_functions"]==1541 and own_proof["complete_parent_inverse"]and own_proof["complete_function_order_retained"]and own_proof["complete1554_inverse"]and own_proof["unchanged1554_functions"]==1553 and own_proof["readonly_lookup_complete_inverse"],"all current whole-body and readonly-lookup inverse proofs")
 need(own_proof["changed_parent_functions"]==contract["changed_parent_functions"]and own_proof["added_functions"]==contract["added_functions"]and own_proof["operation_data_path_closure_functions"]==72 and own_proof["complete_delegation_closure_functions"]==1302 and own_proof["complete_delegation_external"]==["rng_unit64","round_bf16","round_f16"]and own_proof["external_call_sites_unchanged"]==57,"all declared current edits and full original data/delegation/external closure")
 need(own_proof["parent_actual_SOURCE"]==report["parent_actual_SOURCE"]and own_proof["parent_actual_SOURCE"]["job_id"]=="1a2727efeb8-10ced-15e7c"and own_proof["parent_actual_SOURCE"]["source_files"]==169 and own_proof["parent_actual_SOURCE"]["source_variants"]==28 and own_proof["parent_actual_SOURCE"]["identity_refusals"]==56 and own_proof["parent_actual_SOURCE"]["typed_SSA_bodies"]==28 and own_proof["parent_actual_SOURCE"]["partition_units"]==30 and own_proof["parent_actual_SOURCE"]["qualification_transferred"]is False,"actual15e7c full parent SOURCE identity without qualification transfer")
 need({k:v for k,v in build_contract["parent_actual_SOURCE"].items()if k!="root_closure"}==own_proof["parent_actual_SOURCE"],"same complete parent SOURCE binding in original build contract")
 parent_proof=own_proof["parent_proof"]
 parent_contract=json.loads(read(Q/"history/parent1542/source-contract.json",contract["local_inputs"]["history/parent1542/source-contract.json"]))
 parent_report=json.loads(read(Q/"history/actual15e7c/report.json",contract["local_inputs"]["history/actual15e7c/report.json"]))
 need(parent_proof==json.loads(read(Q/"history/actual15e7c/source-proof.json",contract["local_inputs"]["history/actual15e7c/source-proof.json"]))and parent_report["source_contract_sha256"]==sha(read(Q/"history/parent1542/source-contract.json")),"complete original parent proof and contract bytes retained")
 need(parent_proof["functions"]==1542 and parent_proof["source_bytes"]==len(parent)==5062247 and parent_proof["source_sha256"]==sha(parent)and parent_proof["parent_functions"]==1524 and parent_proof["unchanged_parent_functions"]==1514 and parent_proof["complete_parent_inverse"]and parent_proof["complete_function_order_retained"]and parent_proof["whole_function_derivations"]==17,"all original1542 whole-body inverse proofs")
 need(parent_proof["changed_parent_functions"]==parent_contract["changed_parent_functions"]and parent_proof["added_functions"]==parent_contract["added_functions"]and parent_proof["protected_whole_functions"]==["rankn_leaf_geometry_valid","rankn_leaf_state_valid","rankn_leaf_descriptor_valid","rankn_leaf_enable","rankn_leaf_or_original_descriptor_valid","rankn_leaf_lookup","rankn_leaf_drop_tensor","rankn_leaf_emit_response","rankn_leaf_alias_from_wire","rankn_leaf_command","rankn_leaf_previous_command","entry","data_alias","rankn_fill_tensor","rankn_fill_address","rankn_fill_command","rankn_fill_emit_response","dtype_backward_admit","gradient_audit","graph_audit","typed_fill","record","graph_release_edge"]and parent_proof["external_call_sites_unchanged"]==57,"all original declared edits and protected leaf/numeric/Owner/AD bodies")
 need(parent_contract["AD_view_source_cases"]==[36,37,38,39]and parent_contract["native_numerical_view_cases_executed"]==[]and parent_report["model_results_development_evidence_only"]and parent_contract["model_results_development_evidence_only"]and parent_report["wire"]==165,"retained four view source cases and development-only parent model boundary")
 need(parent_report["unsupported"]==parent_contract["unsupported"]==["typed numerical backward","nonleaf or nested differentiable view","differentiable view creation under no_grad","retained gradients or hooks"],"original1542 unsupported boundaries retained as history")
 need(parent_report["complete_parent_inverse"]and parent_report["whole_function_derivations"]==17 and parent_report["retained_wire164_and_numeric_bodies_unchanged"],"original parent whole inverses and original numeric bodies retained")
 need(parent_proof["parent_actual_SOURCE"]==parent_report["parent_actual_SOURCE"]and parent_proof["parent_actual_SOURCE"]["job_id"]=="1a27206770b-10ced-1584f"and parent_proof["parent_actual_SOURCE"]["source_variants"]==97 and parent_proof["parent_actual_SOURCE"]["identity_refusals"]==194 and parent_proof["parent_actual_SOURCE"]["typed_parser_roundtrips"]==71 and parent_proof["parent_actual_SOURCE"]["partition_units"]==29 and parent_proof["parent_actual_SOURCE"]["qualification_transferred"]is False,"actual1584f full ancestor SOURCE identity without qualification transfer")
 ancestor_proof=parent_proof["parent_proof"]
 need(ancestor_proof["functions"]==1524 and ancestor_proof["source_bytes"]==parent_proof["parent_source_bytes"]==4991576 and ancestor_proof["source_sha256"]==parent_proof["parent_source_sha256"]=="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"and ancestor_proof["parent_functions"]==1493 and ancestor_proof["unchanged_parent_functions"]==1482 and ancestor_proof["complete_parent_inverse"]and ancestor_proof["complete_leaf1505_inverse"]and ancestor_proof["complete_where1512_inverse"],"all original1524 complete ancestor branch inverses retained")
 need(ancestor_proof["complete_public_entry_unchanged"]and ancestor_proof["complete_data_alias_unchanged"]and ancestor_proof["complete_original_fill_numeric_body_unchanged"] and ancestor_proof["external_call_sites_unchanged"]==57,"unchanged ancestor public/numeric/common body and full external calls")
 need(ancestor_proof["original_fill_reference_cases"]==48 and ancestor_proof["original_fill_attempts"]==112 and ancestor_proof["AD_view_cases_unimplemented"]==[36,37,38,39],"fixed original ancestor observation boundary retained as history, not current view qualification")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(own_proof[key]is False and contract[key]is False and parent_proof[key]is False and parent_contract[key]is False and ancestor_proof[key]is False,"no inherited or current numerical qualification")
 for path,pin in own_proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 toolkit=S/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
 for relative,row in build_contract["support_and_tools"].items():
  path=S/"portable/HeptaTorch"/relative;data=read(path,row["sha256"])
  need(len(data)==row["bytes"]and hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==row["git_blob_sha1"]and stat.S_IMODE(path.lstat().st_mode)==0o644,"all five original complete support/tool sources")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(toolkit/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","nativeops_typed_vjp1555_exact_builder")
 need(builder.LIMITS==build_contract["limits"]==partition_record["limits"]==report["fixed_limits"]and units<=builder.LIMITS["objects"],"all original build and SOURCE limits equal")
 checked,checked_units,checked_summary=builder.check_sources(manifest,S/"partition",read)
 need(checked==raw and len(checked_units)==units and checked_summary==partition,"whole source partition rechecked by unchanged actual builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.typed-vjp1555.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,configuration_sha256=sha(configuration_raw),actual_SOURCE_units=units,actual_expected_tool_processes=processes,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(toolkit/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1555 and built["units_planned"]==units and built["complete_core_bodies_matched"]==1555 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own exact SOURCE-derived fresh compiler objects and link")
 need(len(built["processes"])==processes and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all31 actual tool outcomes and complete EOF")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"]and stat.S_IMODE((OUT/"heptatorch").lstat().st_mode)==0o500,"own complete executable bytes and mode")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_TYPED_VJP1555_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1555,units=units,tool_processes=processes,configuration_sha256=sha(configuration_raw),build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own);write(OUT/"own-cold-config.json",configuration_raw)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
