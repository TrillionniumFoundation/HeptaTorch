#!/usr/bin/env python3
"""Own cold build of actual combined158/159 SOURCE1457; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"rankn-i64-zero-operations1457-draft-v1/source-v1"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_zero_operations1457_v1"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"rankn-i64-zero-operations1457-draft-v1/native-build-v1"
SOURCE="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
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
 contract=json.loads(read(Q/"source-contract.json","9c1198b77467f24695904fd4d6d301838148d5e9f3730501c2d9fb58eaf458e7"))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1457 and not contract["compiler_executed"]and not contract["native_executed"],"own SOURCE identity and scope")
 report=json.loads(read(S/"report.json","b4f0bc8def1e7f0360ea3d896f14b21250080528f022d344680d21a73132068a"))
 auth=json.loads(read(B/"continuation-inputs/zero1457-source-ffd2-original-H-authority-v1.json","53e2c38ab335184c5f1905b064715d7b028565c4d97044e961798e17674869ce"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a26c797a3e-10ced-ffd2"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(auth["schema"]=="heptatorch.original-H-authority.v1"and auth["request"]==json.loads(r'''{"args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-zero1457-complete-source-v1.py"],"cpu_quota_percent":200,"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{"PYTHONDONTWRITEBYTECODE":"1","PYTHONHASHSEED":"0"},"executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","host":"ai395","idempotency_key":"runtime-validation-zero1457-complete-source-v1","memory_max_bytes":4294967296,"timeout_seconds":600}'''),"whole actual SOURCE request equals the frozen approved4350758d request")
 need(status["audit_recorded"]is True and status["automatic_retry"]is False and status["terminal_publication_confirmed"]is True,"actual durable SOURCE publication and no automatic retry")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 need(report["source_sha256"]==SOURCE and report["functions"]==1457 and report["source_variants"]==40 and report["source_identity_refusals"]==80 and report["partition_units"]==28 and report["complete_parser_diagnostic_roundtrips"]==41 and report["inherited1445_variants"]==20 and report["inherited1445_identity_refusals"]==40 and report["inherited1445_original_refusal_constructions"]==12 and report["inherited1445_combined_core_constructions"]==8 and report["whole1445_inverse"]is True and report["whole158_inverse"]is True and report["whole159_inverse"]is True and report["unchanged_parent_functions"]==1444 and report["all12_component_bodies_unchanged"]is True and report["public_entry_unchanged"]is True,"own whole1457 controls and every unchanged inherited1445 control; both complete component inverses")
 need(report["status"]=="PASS_COMBINED158_159_COMPLETE_SOURCE_THREE_WHOLE_INVERSES_STRICT_PARSER_AND_PARTITION_ONLY"and report["source_bytes"]==4751736 and report["production_files"]==32 and report["source_inputs"]==212 and report["maximum_block_arguments"]==16,"exact actual ffd2 full SOURCE result")
 need(all(report[key]is False for key in("compiler_executed","native_executed","Torch_executed","HIA_interpreted","reference_executed","native_qualification_transferred","combined_output_layout_or_version_qualified","combined_runtime_qualified")),"unmeasured numerical/reference scope remains unqualified")
 partition_record=json.loads(read(S/"partition/partition.json","04162339114a35ae672331e96ed07555b6928a238573631d5d482a8e965f6d73"))
 need(partition_record["compiler_executed"] is False and partition_record["full_HIA_semantics_claimed"] is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1457 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1457,"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"rankn_zero1457_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 read(S/"partition/manifest.json","d24430c9abfe021782b6565e3965b45eb9e148bf34cee35c8861fd45f0e92305")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"entire frozen local input physical mode")
 need(partition_record["limits"]==contract["unit_limits"]==report["fixed_limits"]and partition_record["maximum_block_arguments"]==16,"all original parser/compiler limits retained")
 read(S/"source-controls.json","591e606f645da9f0716e344822c4a0c817117e60a209284fe1ca218a419e45e7")
 read(S/"source-proof.json","b3ff25dbc12a5d69d61f0cb4202b9add3f0f91544267dfa481a950bc5f2cf717")
 read(S/"original1445-source-controls/source-controls.json","c288e5eb44f9a025c8f1ca49b9b40f6cd9d844b6c1dd6b863039263732f494ce")
 read(S/"input-inventory.json","c7c0b3a43e49cdabe02760851b27547d9aeb448c48c6bcdfac486efe3bbba31c")
 composer=mod(Q/"project.py","27a28cf2207734877a3f118349d21c7dbd13113b27aee3168a98f22bd6ec1de4","runtime_zero1457_cold_source")
 proof=composer.verify_source(raw,read)
 need(proof["complete_parent_inverse"]and proof["functions"]==1457 and proof["unchanged_parent_functions"]==1444,"own complete parent inverse")
 need(proof["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and proof["parent_functions"]==1445 and proof["changed_parent_functions"]==["command"]and proof["added_functions"]==contract["added_functions"]and len(proof["added_functions"])==12 and proof["complete_component158_inverse"]is True and proof["complete_component159_inverse"]is True and proof["all12_component_bodies_unchanged"]is True and proof["complete_public_entry_unchanged"]is True and proof["both_previous_command_aliases_complete"]is True and proof["native_qualification_transferred"]is False and proof["combined_runtime_qualified"]is False,"whole1445 parent and complete two1451 inverses with twelve unchanged component bodies; no runtime credit")
 need(set(proof["component_proofs"])=={"158","159"},"both original complete component verifier results")
 for label in("158","159"):
  component=proof["component_proofs"][label]
  need(component["source_sha256"]==contract["component_source_sha256"][label]and component["functions"]==1451 and component["complete_parent_inverse"]is True and component["native_qualification_transferred"]is False and component["native_executed"]is False and component["compiler_executed"]is False,"whole original component SOURCE verifier without qualification transfer")
 component159=proof["component_proofs"]["159"]
 need(component159["added_functions"]==["rankn_i64_nonzero_previous_command","rankn_i64_nonzero_emit_response","rankn_i64_nonzero_count","rankn_i64_nonzero_fill","rankn_i64_nonzero_tensor","rankn_i64_nonzero_command"]and component159["complete_previous_command_alias"]and component159["independent158_dispatch_census_verified"]and component159["output_layout_version_native_qualification_claimed"]is False,"all previous159 SOURCE predicates retained on its entire recovered bytes")
 parent_proof=proof["parent_proof"]
 need(parent_proof["source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and parent_proof["functions"]==1445,"actual complete1445 proof identity")
 need(parent_proof["parent_source_sha256"]=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"and parent_proof["component1433_source_sha256"]=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"and parent_proof["complete_original1433_projection"]and parent_proof["complete_original1411_projection"]and parent_proof["all1432_component_nondispatch_bodies_unchanged"]and parent_proof["all155_156_157_dispatch_and_kernel_bodies_unchanged"]and parent_proof["native_qualification_transferred"] is False,"whole1443 inverse and exact1433/1411 projections without qualification transfer")
 for path,pin in proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","runtime_zero1457_exact_builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.zero1457.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1457 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1457 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_ZERO1457_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1457,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
