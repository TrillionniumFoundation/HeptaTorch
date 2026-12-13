#!/usr/bin/env python3
"""Own cold build of masked_select1467 Bool v2 over1457; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"tensor-masked-select1467-draft-v1/source-v2"
Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_select_v2"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"tensor-masked-select1467-draft-v1/native-build-v1"
SOURCE="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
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
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 need(not OUT.exists(),"one fresh cold build directory")
 own=read(Path(__file__))
 raw=read(S/"aggregate.hepta",SOURCE)
 contract=json.loads(read(Q/"source-contract.json","d6a8ca20df4d71aa2bae8da9c906ddce154d2d0df1ec92ab769fa3675d5c8efe"))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1467 and not contract["compiler_executed"]and not contract["native_executed"],"own SOURCE identity and scope")
 report=json.loads(read(S/"report.json","c503f4624adcbcfa992bc37531898a57087ebb439b3f6f420853ca58109efda9"))
 auth=json.loads(read(S/"actual-authority-raw-v1.json","9dc831d6958a038201c042300ee1474abfee73ad240e8f3f6614d9f6727d2638"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a26cddb95a-10ced-105bb"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 need(report["source_sha256"]==SOURCE and report["source_bytes"]==4786676 and report["functions"]==1467 and report["source_variants"]==36 and report["source_identity_refusals"]==72 and report["partition_units"]==28 and report["production_files"]==31 and report["own_complete_parser_diagnostic_roundtrips"]==37 and report["inherited1457_complete_parser_diagnostic_roundtrips"]==41 and report["complete_parser_diagnostic_roundtrips"]==78,"whole actual masked_select gates and complete typed diagnostics")
 need(report["inherited1457_variants"]==40 and report["inherited1457_identity_refusals"]==80 and report["inherited1445_variants"]==20 and report["inherited1445_identity_refusals"]==40 and report["inherited1445_original_refusal_constructions"]==12 and report["inherited1445_combined_core_constructions"]==8,"all original ancestor source controls preserved")
 need(report["whole1457_inverse"]and report["whole1445_inverse"]and report["whole158_inverse"]and report["whole159_inverse"]and report["maximum_block_arguments"]==16 and report["public_entry_unchanged"],"all actual whole-source inverse and ABI gates")
 need(all(report[k]is False for k in("reference_executed","compiler_executed","native_executed","Torch_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified")),"no numerical qualification imported")
 source_intent=json.loads(read(B/"continuation-inputs/scope-masked-select1467-complete-source-v2-intent.json","7afbd70abb03016c207b37f11fbea7100b8a54834a591a0eb51d99c57de04c71"))
 need(auth["request"]==source_intent["request"],"entire actual SOURCE request equals frozen exact intent")
 partition_record=json.loads(read(S/"partition/partition.json","9a6b80276c0ca16ce1184f1b22ea9c33088d63e4b2451b474bfd07edaa8eb9f5"))
 need(partition_record["compiler_executed"] is False and partition_record["full_HIA_semantics_claimed"] is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1467 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1467,"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"masked_select1467_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 read(S/"partition/manifest.json","10f7b19d03d05d071982b2d270d17540b2a5e72991bb3de487eb6fac52a7c11a")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 read(S/"source-controls.json","53eca0ef4071b503f808d6b771b70ba138c0effa4055e269b9a168663322babe")
 read(S/"original1457-source-controls.json","591e606f645da9f0716e344822c4a0c817117e60a209284fe1ca218a419e45e7")
 read(S/"original1445-source-controls/source-controls.json","c288e5eb44f9a025c8f1ca49b9b40f6cd9d844b6c1dd6b863039263732f494ce")
 read(S/"source-proof.json","fd03aa2e2b3d384e3854e8025f148aed7852730be01e4c13a5ce2357898d1302")
 read(S/"input-inventory.json","d70a60ef2fb42ea68eef43448647b79a38d8416bd1e19105bcd97fd765610bb5")
 composer=mod(Q/"project.py","159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc","scope_masked1467_cold_source")
 proof=composer.verify_source(raw,read)
 need(proof["complete_parent_inverse"]and proof["functions"]==1467 and proof["unchanged_parent_functions"]==1456 and proof["source_sha256"]==SOURCE,"own complete parent inverse")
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
 for path,pin in proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","scope_masked1467_exact_builder")
 need(builder.LIMITS==contract["unit_limits"]==partition_record["limits"]==report["fixed_limits"],"all original build and SOURCE limits equal")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.masked_select1467.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1467 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1467 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_MASKED_SELECT1467_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1467,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
