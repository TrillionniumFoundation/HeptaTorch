import ast,base64,difflib,gzip,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def oid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input");a=ph(p);s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");b=p.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and ph(p)==a,"complete input");need(row.get("physical",a)==a,"recorded physical identity changed");state={**pin(b),"physical":a};need(str(p)not in watched or watched[str(p)]==state,"input changed");watched[str(p)]=state;return b
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh output");O.mkdir(mode=0o700)
def put(rel,b):
 p=O/rel;need(not Path(rel).is_absolute()and ".."not in Path(rel).parts,"relative output")
 missing=[];cur=p.parent
 while not cur.exists():missing.append(cur);cur=cur.parent
 for d in reversed(missing):d.mkdir(mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"complete readback");r={"path":str(p),**pin(b),"git_blob":oid(b),"physical":ph(p)};outputs[str(p)]=r;return r
put("run.py",q["script"].encode());put("request.json",js(q))

import subprocess,time,types,struct
raw=read(q["source"]);builder=q["builder"].encode();need(pin(builder)==q["builder_pin"],"fixed builder")
br=put("tools/build.py",builder);B=types.ModuleType("fixed_builder");B.__file__=br["path"];exec(compile(builder,B.__file__,"exec"),B.__dict__);need(B.LIMITS==q["limits"],"fourteen caps")
old=B.parse_source(raw);need(old["functions"]==3941,"parent functions")
birth_sources={};birth_pending=["typed_descriptor"];birth_seen=set()
while birth_pending:
 name=birth_pending.pop()
 if name in birth_seen:continue
 birth_seen.add(name);need(name in old["definitions"],"birth constructor dependency")
 birth_sources[name]=put("birth-evidence/"+name+".hepta",old["definitions"][name])
 for dep in sorted(old["calls"][name]):
  if "descriptor" in dep and dep not in birth_seen:birth_pending.append(dep)
need(len(birth_seen)<=32,"bounded constructor source closure")
birth_index=put("birth-evidence.json",js(birth_sources))
lowering=put("v2-to-v3-literal-edits.json",js(q["call_lowering_literals"]))
new=raw;entries={}
for name,c in q["changes"].items():
 a=c["before"].encode();b=c["after"].encode();need(old["definitions"][name]==a and pin(a)==c["before_pin"]and pin(b)==c["after_pin"],"exact function pins")
 x=a
 for e in c["edits"]:
  p=e["old"].encode();t=e["new"].encode();need(x.count(p)==1,"literal forward");x=x.replace(p,t,1)
 need(x==b,"all literals forward")
 for e in reversed(c["edits"]):
  p=e["old"].encode();t=e["new"].encode();need(x.count(t)==1,"literal inverse");x=x.replace(t,p,1)
 need(x==a and new.count(a)==1,"complete function inverse");new=new.replace(a,b,1)
 entries[name]={"old":put("old/"+name+".hepta",a),"new":put("new/"+name+".hepta",b),"callsite_delta":b.count(b" = call(")-a.count(b" = call(")}
current=B.parse_source(new);need(current["definitions"].keys()==old["definitions"].keys()and current["signatures"]==old["signatures"],"population and signatures")
reverse=new
for name,c in reversed(list(q["changes"].items())):
 a=c["before"].encode();b=c["after"].encode();need(reverse.count(b)==1,"whole inverse");reverse=reverse.replace(b,a,1)
need(reverse==raw,"aggregate full inverse")
matrix=[]
for name,a in old["definitions"].items():
 b=current["definitions"][name];need((a!=b)==(name in entries),"only requested changes");matrix.append({"name":name,"before":pin(a),"after":pin(b),"changed":a!=b})
original=put("original/runtime.hepta",raw);runtime=put("aggregate/runtime.hepta",new);inverse=put("inverse/runtime.hepta",reverse)
matrix_row=put("whole-functions.json",js(matrix));literals=put("literal-edits.json",js({n:c["edits"]for n,c in q["changes"].items()}))
abi=put("ABI.json",q["abi_text"].encode());need({k:abi[k]for k in("bytes","sha256")}==q["abi_pin"],"ABI pin")
selected=set(entries);imports=sorted(set().union(*(current["calls"][n]for n in selected))-selected);need(set(imports)<=current["definitions"].keys(),"exact direct signatures available")
unit=b"hia-asm.v1 hepta.hia.program.v8 gradfn_query5_changed_r40_v1\nexports("+",".join(sorted(selected)).encode()+b")\n"
for name in imports:
 header=current["definitions"][name].split(b"\n",1)[0]+b"\n";unit+=re.sub(rb"entry\(\w+\)\n$",b"external()\n",header)
unit+=b"".join(current["definitions"][n]for n in sorted(selected));up=B.parse_source(unit,unit=True);ur=put("compile/changed.hia",unit)
tool=put("toolchain/stack-module-compiler",read(q["compiler"]));tp=Path(tool["path"]);tp.chmod(0o500);tool["physical"]=ph(tp);outputs[str(tp)]=tool
cr=put("compile/request.json",js({"argv":[str(tp)],"stdin":ur,"timeout_seconds":120,"cwd":str(O),"environment":{"PATH":""},"compiler":tool}))
started=time.monotonic()
try:
 p=subprocess.run([str(tp)],input=unit,capture_output=True,cwd=O,env={"PATH":""},timeout=120)
 out=p.stdout;err=p.stderr;terminal={"exit_code":p.returncode,"timed_out":False,"stdout_EOF":True,"stderr_EOF":True}
except subprocess.TimeoutExpired as e:
 out=e.stdout or b"";err=e.stderr or b"";terminal={"exit_code":None,"timed_out":True,"stdout_EOF":False,"stderr_EOF":False}
terminal["elapsed_seconds"]=time.monotonic()-started;obj=put("compile/stdout.o",out);stderr=put("compile/stderr.bin",err);terminal.update(stdout=obj,stderr=stderr);tr=put("compile/terminal.json",js(terminal))
passed=terminal["exit_code"]==0 and not err and len(out)>=64 and out[:4]==b"\x7fELF"and struct.unpack_from("<H",out,16)[0]==1 and len(out)<=B.LIMITS["object_bytes"]
for path,row in list(watched.items()):read({"path":path,**row})
for path,row in list(outputs.items()):need(ph(Path(path))==row["physical"]and pin(Path(path).read_bytes())=={k:row[k]for k in("bytes","sha256")},"final full output "+path)
report={"schema":"heptatorch.gradfn-query5-native-source.r40.v1","status":"PASS_SOURCE_AND_ISOLATED_COMPILE"if passed else"FAIL_ISOLATED_COMPILE","source":q["source"],"original":original,"runtime":runtime,"inverse":inverse,"ABI":abi,"changed_functions":entries,"unchanged_complete_functions":3941-len(entries),"functions_before":old["functions"],"functions_after":current["functions"],"blocks":current["blocks"],"instructions":current["instructions"],"whole_functions":matrix_row,"literal_inverse":literals,"builder":br,"all14_limits":B.LIMITS,"isolated_unit":{"file":ur,"definitions":up["functions"],"signatures":len(up["signatures"]),"blocks":up["blocks"],"instructions":up["instructions"]},"compile_request":cr,"compile_terminal":tr,"compiler_input":q["compiler"],"callsite_delta":sum(v["callsite_delta"]for v in entries.values()),"actual_external_relocations_measured":False,"joint_placement_qualified":False,"runtime_executed":False,"Torch_executed":False,"all17_gates":"HOLD","input_watch":watched,"birth_constructor_sources":birth_index,"call_lowering_inverse":lowering,"source_candidate_version":3}
rr=put("source-report.json",js(report));print(json.dumps({"status":report["status"],"report":rr,"ABI":abi,"runtime":runtime,"compiler_exit":terminal["exit_code"],"compiler_stderr_bytes":len(err),"object":obj,"changed":len(entries),"functions":current["functions"],"callsite_delta":report["callsite_delta"],"birth_sources":birth_sources,"birth_index":birth_index},sort_keys=True),flush=True)
raise SystemExit(0 if passed else 1)
