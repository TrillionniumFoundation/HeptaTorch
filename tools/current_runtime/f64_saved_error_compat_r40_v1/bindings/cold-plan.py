import hashlib,json,os,stat,sys
from pathlib import Path,PurePosixPath
d=json.load(sys.stdin)
root=Path(d["root"]);repo=root/"repository"
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def require(v,m):
 if not v: raise ValueError(m)
def no_links(p):
 require(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"absolute non-symlink path required")
def read(p):
 no_links(p)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb") as f:
  st=os.fstat(f.fileno());a={k:str(getattr(st,k)) for k in P}
  require(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"single link regular file required")
  raw=f.read()
  require(a=={k:str(getattr(os.fstat(f.fileno()),k)) for k in P},"open identity changed")
 require(a=={k:str(getattr(p.lstat(),k)) for k in P},"path identity changed")
 return raw,{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":a}
def write(p,raw):
 no_links(p);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True);no_links(p.parent)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as f:
  require(f.write(raw)==len(raw),"short write");f.flush();os.fsync(f.fileno())
 data,state=read(p);require(data==raw,"full readback mismatch")
 return state
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()

import types,time
def pin(s):return {k:s[k] for k in ("bytes","sha256")}
def module(p,raw,n):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(raw,str(p),"exec"),m.__dict__);return m
rp=Path(d["source_report"]["path"]);raw,state=read(rp);require(pin(state)=={k:d["source_report"][k] for k in ("bytes","sha256")},"source report differs")
src=json.loads(raw);require(src["schema"]=="heptatorch.f64-selfmul-error-effects-capacity-root64.source-qualified.r40.v1" and src["status"]=="PASS" and src["source_only"] is True and src["accepted_inputs_unchanged"] is True and src["native_executed"] is False,"f64 numeric complex joint source not qualified")
require(src["source_summary"]["functions"]==d["runtime"]["functions"] and src["source_summary"]["blocks"]==d["runtime"]["blocks"] and src["source_summary"]["instructions"]==d["runtime"]["instructions"] and src["source_summary"]["units_planned"]==d["units"] and src["external_calls"]["union"]==d["source_external_calls"] and src["limits"]==d["limits"],"source census and limits differ")
watched={str(rp):state}
for p,s in d.get("driver_files",{}).items():
 require(read(Path(p))[1]==s,"cold driver changed");watched[p]=s
for row in src["accepted_inputs"]:
 p=row["path"];_,s=read(Path(p))
 require(pin(s)=={k:row[k] for k in ("bytes","sha256")} and [s["physical"][k] for k in P]==[str(v) for v in row["identity"]],"source input/output changed");watched[p]=s
recovery=Path(d["recovery"]);home=recovery/"repository/tools/current_runtime/grad_owned_f64_dag_r39_v1"
raw,st=read(home/"check.py");require(pin(st)==d["check"],"check differs");watched[str(home/"check.py")]=st;check=module(home/"check.py",raw,"fixed_peer_cold_check")
raw,st=read(home/"process_supervisor.py");require(pin(st)==d["supervisor"],"supervisor differs");watched[str(home/"process_supervisor.py")]=st;supervisor=module(home/"process_supervisor.py",raw,"fixed_peer_cold_supervisor")
elf=recovery/"repository/tools/current_runtime/f64_joint_native_r39_v1/inspect_relocations.py";raw,st=read(elf);require(st["sha256"]==d["elf_inspector"]["sha256"],"ELF inspector differs");watched[str(elf)]=st
compiler=Path(d["compiler"]);linker=Path(d["linker"])
for p,sha in ((compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),(linker,"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")):
 raw,st=read(p);require(st["sha256"]==sha,"native tool differs");watched[str(p)]=st
run=root/"cold-qualification-v1";require(not run.exists(),"new run required");run.mkdir(mode=0o700)
check.save(run/"request.json",d);check.save(run/"inputs-before.json",watched)
report={"schema":"heptatorch.f64-selfmul-error-effects-capacity-root64-one-cold.r40.v1","status":"RUNNING","runtime_qualified":False,"full_pytorch_rewrite_complete":False,"phases":[],"limits":d["limits"],"objects_reused":False}
check.save(run/"report.json",report);start=time.monotonic();products={};states={};trees={}
states[str(run/"request.json")]=read(run/"request.json")[1]
states[str(run/"inputs-before.json")]=read(run/"inputs-before.json")[1]
def accept_tree(path):
 require(str(path)not in trees,"tree accepted twice")
 members=[]
 for directory,dirs,files in os.walk(path,followlinks=False):
  for n in dirs:require(not (Path(directory)/n).is_symlink(),"symlinked output directory")
  for n in files:
   p=Path(directory)/n;_,s=read(p);require(str(p)not in states or states[str(p)]==s,"accepted output changed")
   states[str(p)]=s;members.append(str(p.relative_to(path)))
 trees[str(path)]=sorted(members)
def accept_phase(name,terminal,argv,timeout):
 for suffix in ("-request.json","-terminal.json",".stdout",".stderr"):
  p=run/(name+suffix);raw,s=read(p);require(str(p)not in states or states[str(p)]==s,"phase receipt changed");states[str(p)]=s
 check.exact({"argv":list(map(str,argv)),"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False},check.parse(read(run/(name+"-request.json"))[0]),name+".request")
 check.exact(terminal,check.parse(read(run/(name+"-terminal.json"))[0]),name+".terminal")
 for stream in ("stdout","stderr"):require(pin(states[str(run/(name+"."+stream))])==terminal[stream],"phase stream differs")
try:
 candidate=root/"candidate/tools/current_runtime";source=candidate/"source"
 for label in ("cold1",):
  out=run/label
  argv=["/usr/bin/python3","-I","-S","-B",str(candidate/"build.py"),"--manifest",str(source/"manifest.json"),"--source-root",str(source),"--compiler",str(compiler),"--linker",str(linker),"--output",str(out)]
  report["phases"].append(check.run_phase(run,label,argv,180,supervisor.supervise));accept_phase(label,report["phases"][-1],argv,180);check.save(run/"report.json",report,replace=True)
  br,bst=read(out/"build.json");build=check.parse(br);states[str(out/"build.json")]=bst
  require(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False and build["all_inputs_unchanged"] is True,"cold build incomplete")
  require(build["functions"]==d["runtime"]["functions"] and build["complete_core_bodies_matched"]==d["runtime"]["functions"] and build["units_planned"]==d["units"] and len(build["units"])==d["units"] and build["blocks"]==d["runtime"]["blocks"] and build["instructions"]==d["runtime"]["instructions"],"actual source census differs")
  require(build["limits"]==d["limits"] and len(build["processes"])==d["units"]+1 and all(p["started"] is True and type(p["exit_code"]) is int and p["exit_code"]==0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True for p in build["processes"]),"actual compiler/linker terminations incomplete")
  table={}
  for name in ("heptatorch","runtime.hepta","manifest.json","link.request.bin",*[u["name"]+".o" for u in build["units"]]):
   data,s=read(out/name);states[str(out/name)]=s;table[name]=pin(s)
  require(table["runtime.hepta"]["sha256"]==d["runtime"]["sha256"] and table["manifest.json"]=={k:d["manifest"][k] for k in ("bytes","sha256")},"cold runtime/manifest differs")
  require(table["heptatorch"]["sha256"]==build["native_sha256"] and table["heptatorch"]["bytes"]==build["native_bytes"],"native image differs")
  require({u["name"]+".o":{"bytes":u["object_bytes"],"sha256":u["object_sha256"]} for u in build["units"]}=={k:v for k,v in table.items() if k.endswith(".o")},"actual object table differs")
  for path,s in build["inputs"].items():
   _,actual=read(Path(path));require(pin(actual)==pin(s),"cold input bytes differ");states[path]=actual
  import struct
  request=read(out/"link.request.bin")[0]
  object_payloads=[read(out/(u["name"]+".o"))[0]for u in build["units"]]
  expected_request=b"HIACGS01"+struct.pack("<3Q",d["units"],4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in object_payloads)
  require(request==expected_request,"complete link request framing differs")
  require(build["stack"]["maximum_path_bytes"]<=d["limits"]["stack_path_bytes"],"stack bound differs")
  for proc in build["processes"]:
   label2=proc["name"];input_raw=request if label2=="link"else read(out/(label2+".hepta"))[0]
   output_raw=read(out/("heptatorch"if label2=="link"else label2+".o"))[0];error_raw=read(out/(label2+".stderr"))[0]
   require(hashlib.sha256(input_raw).hexdigest()==proc["input_sha256"]and len(input_raw)==proc["input_bytes"],"compiler/linker input record differs")
   require(hashlib.sha256(output_raw).hexdigest()==proc["stdout_sha256"]and len(output_raw)==proc["stdout_bytes"],"compiler/linker stdout record differs")
   require(not error_raw and hashlib.sha256(error_raw).hexdigest()==proc["stderr_sha256"]and len(error_raw)==proc["stderr_bytes"],"compiler/linker stderr record differs")
  accept_tree(out)
  products[label]={"directory":str(out),"build":pin(bst),"whole_products":table,"native_processes":len(build["processes"])}
 require(len(products)==1,"exactly one fresh cold build required")
 config={"root":str(run/"elf-census"),"builds":{k:v["directory"] for k,v in products.items()}}
 check.save(run/"elf-request-input.json",config)
 config_raw,config_state=read(run/"elf-request-input.json")
 check.exact(config,check.parse(config_raw),"elf.request.input")
 states[str(run/"elf-request-input.json")]=config_state
 wrapper="import hashlib,io,sys;from pathlib import Path;p=Path(sys.argv[1]);r=p.read_bytes();assert hashlib.sha256(r).hexdigest()==sys.argv[3];sys.stdin=io.StringIO(Path(sys.argv[2]).read_text());exec(compile(r,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})"
 argv=["/usr/bin/python3","-I","-S","-B","-c",wrapper,str(elf),str(run/"elf-request-input.json"),d["elf_inspector"]["sha256"]]
 report["phases"].append(check.run_phase(run,"elf-census",argv,60,supervisor.supervise));accept_phase("elf-census",report["phases"][-1],argv,60);accept_tree(run/"elf-census")
 raw,s=read(run/"elf-census/report.json");census=check.parse(raw);states[str(run/"elf-census/report.json")]=s
 require(census["status"]=="PASS_EXACT_BUILD_OBJECTS" and census["all_input_bytes_and_nine_physical_fields_unchanged"] is True,"ELF census incomplete")
 for label,p in products.items():
  b=census["builds"][label];require(b["relocations"]==b["undefined_symbol_relocations"]==d["source_external_calls"] and b["relocations"]<=32768 and b["native_sha256"]==p["whole_products"]["heptatorch"]["sha256"],"ELF call census differs")
 for path,members in trees.items():
  observed=[]
  for directory,dirs,files in os.walk(path,followlinks=False):
   for n in dirs:require(not (Path(directory)/n).is_symlink(),"symlinked output directory")
   for n in files:observed.append(str((Path(directory)/n).relative_to(path)))
  require(sorted(observed)==members,"accepted output tree membership changed")
 for path,s in states.items():require(read(Path(path))[1]==s,"cold product changed")
 for path,s in watched.items():require(read(Path(path))[1]==s,"watched source changed")
 check.save(run/"verified-products.json",states);check.save(run/"inputs-after.json",watched)
 report.update(status="PASS_ONE_COLD_BUILD",source=src["source_summary"],native_compiler_and_linker_processes=d["units"]+1,identical_whole_products=len(products["cold1"]["whole_products"]),accepted_output_files=len(states),accepted_output_trees=len(trees),all_phase_receipts_unchanged=True,all_phase_requests_match_actual_invocation=True,elf_request_input_unchanged=True,all_accepted_output_tree_membership_unchanged=True,products=products,actual_elf_external_calls=d["source_external_calls"],external_call_headroom=32768-d["source_external_calls"],all_input_and_output_bytes_and_nine_physical_fields_unchanged=True,seconds=time.monotonic()-start)
except BaseException as error:
 report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error)},products=products,seconds=time.monotonic()-start);check.save(run/"report.json",report,replace=True);raise
check.save(run/"report.json",report,replace=True);rs=read(run/"report.json")[1]
print(json.dumps({"status":report["status"],"report":{"path":str(run/"report.json"),**pin(rs)},"products":{k:{"directory":v["directory"],"build":v["build"],"heptatorch":v["whole_products"]["heptatorch"]} for k,v in products.items()},"native_processes":d["units"]+1,"actual_elf_external_calls":report["actual_elf_external_calls"],"seconds":report["seconds"]},sort_keys=True))
