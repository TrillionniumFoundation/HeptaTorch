#!/usr/bin/env python3
"""Own cold build of count_nonzero1451 SOURCE v2 over1445; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"rankn-i64-count-nonzero-draft-v1/source-v2"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_v2"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"rankn-i64-count-nonzero-draft-v1/native-build-v1"
SOURCE="fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621"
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
 contract=json.loads(read(Q/"source-contract.json","f93c59b248d85169c1276f22492fcf70c9574bbf18f628be9a858a815d77d874"))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1451 and not contract["compiler_executed"]and not contract["native_executed"],"own SOURCE identity and scope")
 report=json.loads(read(S/"report.json","639555157351f65a584fd59f5b493fc59f8abbb2c53db58e0980fdeb2f41ab16"))
 auth=json.loads(read(S/"actual-authority-raw-v1.json","3a874e7928f18e19cf76a60f311a41adf75a1bde98c3b2aee005ae2d7b5b65af"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a26b34a230-10ced-f9f7"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 need(report["source_sha256"]==SOURCE and report["functions"]==1451 and report["source_variants"]==20 and report["source_identity_refusals"]==40 and report["partition_units"]==28 and report["complete_parser_diagnostic_roundtrips"]==21 and report["failed_source_v1_preserved"]is True and report["HIA_changes_from_v1"]==0,"whole fixed source gates and complete diagnostic repair")
 partition_record=json.loads(read(S/"partition/partition.json","a9e96ae93627cfe6dac4407d8e7e532680804ad75629abfdffa9fdfb77999a2d"))
 need(partition_record["compiler_executed"] is False and partition_record["full_HIA_semantics_claimed"] is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1451 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1451,"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"rankn_count_nonzero1451_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 read(S/"partition/manifest.json","32a228f2e65e2805ee2df66544a6dee3bc6925b5a6fbce4987938de33b5df112")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 read(S/"source-controls.json","d51d3fffd4e3358d06e8bfe24dff910947b32d6e6afc3538497c75ffd576fe05")
 read(S/"source-proof.json","ac0ef106208c1271d84dd685774581ad7abfc65fe653f5be592b50e91b5514c4")
 read(S/"input-inventory.json","22a0e7aea13ae8e58d357b2124fcc1e57142f6b59852826500df6dfcd0350099")
 composer=mod(Q/"project.py","e84d4eeccdb888b292da11a4fc2752a5936dd7d11e8735bf2c9b4b613f1111bd","scope_count1451_cold_source")
 proof=composer.verify_source(raw,read)
 need(proof["complete_parent_inverse"]and proof["functions"]==1451 and proof["unchanged_parent_functions"]==1444,"own complete parent inverse")
 need(proof["parent_source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and proof["parent_functions"]==1445 and proof["old138_and_155_156_157_unchanged"]and proof["whole_singleton_copy_component_unchanged"]and proof["direct_count_no_singleton_copy_branch"]and proof["native_qualification_transferred"]is False,"complete1445 parent and existing operators; no qualification transfer")
 parent_proof=proof["complete1445_parent_proof"]
 need(parent_proof["source_sha256"]=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"and parent_proof["functions"]==1445,"actual complete1445 proof identity")
 need(parent_proof["parent_source_sha256"]=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"and parent_proof["component1433_source_sha256"]=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"and parent_proof["complete_original1433_projection"]and parent_proof["complete_original1411_projection"]and parent_proof["all1432_component_nondispatch_bodies_unchanged"]and parent_proof["all155_156_157_dispatch_and_kernel_bodies_unchanged"]and parent_proof["native_qualification_transferred"] is False,"whole1443 inverse and exact1433/1411 projections without qualification transfer")
 for path,pin in proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","scope_count1451_exact_builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.count_nonzero1451.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1451 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1451 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_COUNT_NONZERO1451_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1451,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
