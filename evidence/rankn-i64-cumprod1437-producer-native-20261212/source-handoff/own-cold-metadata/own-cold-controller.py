#!/usr/bin/env python3
"""Own cold build of the actual 1437 cumprod source; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"rankn-i64-cumprod-draft-v1/source-v1"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_v1"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"rankn-i64-cumprod-draft-v1/native-build-v1"
SOURCE="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"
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
 inverse_path=Path(__file__).with_name("run-runtime-cumprod1437-own-cold-v1-derivation.json")
 inverse=json.loads(read(inverse_path));prior=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-cumsum1431-own-cold-v1.py"),"791c329c8ee09c86320743530058fd0394a8b37a1770d435c469370a3b268241")
 restored=own
 for edit in reversed(inverse["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"whole original cold controller inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==prior and sha(own)==inverse["derived_sha256"],"whole original cold controller inverse")
 raw=read(S/"aggregate.hepta",SOURCE)
 contract=json.loads(read(Q/"source-contract.json","e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468"))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1437 and not contract["compiler_executed"]and not contract["native_executed"],"own SOURCE identity and scope")
 report=json.loads(read(S/"report.json","c5a186d7e5a42e91aedc49318c80135901dc5bf19d97826c78f7e588514d61f3"))
 auth=json.loads(read(S/"actual-authority-raw-v1.json","cc08b5821a59cc57f577a7d129da4dfba8964d5214966c8c838498ec0b26bacb"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a26a131c7e-10ced-e8ea"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 need(report["source_sha256"]==SOURCE and report["functions"]==1437 and report["source_variants"]==10 and report["source_refusals"]==20 and report["units_planned"]==27,"whole fixed source gates")
 composer=mod(Q/"compose.py","d1e0505117707ec24804e81b185cf073e785d0c9c5d134d98ed79ebaebd3777d","scope_cumprod1437_cold_source")
 proof=composer.verify_source(raw)
 need(proof["complete_parent_inverse"]and proof["functions"]==1437 and proof["unchanged_parent_functions"]==1430,"own complete parent inverse")
 for path,pin in proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","scope_cumprod1437_exact_builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.cumprod1437.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1437 and built["units_planned"]==27 and built["complete_core_bodies_matched"]==1437 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own all27 compiler objects and link")
 need(len(built["processes"])==28 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all28 actual native tool outcomes")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_CUMPROD1437_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1437,units=27,tool_processes=28,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
