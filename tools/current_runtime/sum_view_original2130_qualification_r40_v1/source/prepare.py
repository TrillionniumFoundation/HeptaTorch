import hashlib,json,os,stat,sys,time
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);assert not O.exists();O.mkdir(mode=0o700);os.umask(0o077)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":sha(b)}
def physical(p):return{k:str(getattr(p.stat(),k))for k in F}
states={};written={}
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"path");st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular")
 a=physical(p);b=p.read_bytes();need(physical(p)==a,"read9");r={**pin(b),"physical":a}
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"pin "+str(p))
 if str(p)in states:need(states[str(p)]==r,"stable "+str(p))
 states[str(p)]=r;return b
def put(rel,b,mode=0o600):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"write");f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(p.read_bytes()==b,"whole written readback");written[str(p)]={**pin(b),"physical":physical(p)}
 return p
for r in q["git_files"]:
 b=r["text"].encode();need(pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]},"Git full SHA");need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha"],"Git OID")
 put("repository/"+r["path"],b)
for r in q["fixed_helpers"]:
 b=read(r["source"],r);put("repository/"+r["path"],b)
cold_path=Path(q["cold_report"]["path"]);cold_raw=read(cold_path,q["cold_report"]);cold=json.loads(cold_raw);put("original/cold-report.json",cold_raw)
need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["native_compiler_and_linker_processes"]==42 and cold["actual_elf_external_calls"]==32766 and cold["identical_whole_products"]==45,"cold scope")
need(cold["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]is True and cold["all_phase_receipts_unchanged"]is True and cold["all_phase_requests_match_actual_invocation"]is True,"cold receipts")
need(cold["limits"]==q["limits"]and len(q["limits"])==14,"14 exact limits")
C=Path(cold["products"]["cold1"]["directory"]);need(C==Path(q["cold_directory"]),"cold directory")
whole=cold["products"]["cold1"]["whole_products"];need(len(whole)==45 and sum(n.endswith(".o")for n in whole)==41,"41 whole objects")
for name,p in whole.items():read(C/name,p)
build_raw=read(C/"build.json",q["products"]["build"]);build=json.loads(build_raw)
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["all_inputs_unchanged"]is True and build["objects_reused"]is False,"real build")
need(build["limits"]==q["limits"]and build["functions"]==3941 and len(build["units"])==41 and len(build["processes"])==42,"build population")
need(all(p["started"]is True and type(p["exit_code"])is int and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True for p in build["processes"]),"42 real process terminals")
for p,e in build["inputs"].items():read(p,e)
products={}
for name,filename in (("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json"),("build","build.json")):
 b=read(C/filename,q["products"][name]);p=put("native-inputs/"+filename,b,0o700 if name=="image"else 0o600);products[name]={"path":str(p),**pin(b)}
modules_raw=read(q["client_index"]["path"],q["client_index"]);modules=json.loads(modules_raw);need(set(modules)==set(q["modules"]),"all13modules");need(modules==q["modules"],"exact new13")
put("original/CLIENT_INPUTS.json",modules_raw)
for name,p in modules.items():
 need("/"not in name and name.endswith(".py"),"module name");put("client/heptatorch/"+name,read(Path(q["client"])/name,p))
for p,e in list(states.items()):read(p,e)
report={"schema":"heptatorch.node12.original2130.preparation.r40.v1","status":"PASS_COMPLETE_FROZEN_INPUTS_AND_NEW_BINDINGS","cold_report":q["cold_report"],"products":products,"bindings":str(O/"client/heptatorch"),"modules":modules,"original_inputs":states,"written_inputs":written,"original_whole_products":45,"cold_native_processes":42,"units":41,"functions":3941,"actual_elf_external_calls":32766,"limits":q["limits"],"frozen_groups":[2080,16,34],"protocol_cases":14,"torch_executed":False,"new_native_qualification_executed":False,"history_wire_counts_replaced_by_current_complete_actual_counts":True,"observer_reference_comparator_originals_preserved":True,"global17gates":"HOLD"}
put("prepare.py",q["source"].encode());put("prepare-input.json",js(q));rp=put("preparation-report.json",js(report));print(json.dumps({"status":report["status"],"report":{"path":str(rp),**pin(rp.read_bytes())},"products":products,"modules":13,"original_inputs":len(states),"written_inputs":len(written)},sort_keys=True),flush=True)
