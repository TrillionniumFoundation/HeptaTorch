"""Shared exact-byte transport and process helpers for frozen activation evidence."""
import hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
PARENT_TREE="feead35fbd362990a6d4cedbc719b2b27e0a64c6"
PARENT_INDEX={"bytes":191169,"sha256":"51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e"}
PARENT_MANIFEST={"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=PurePosixPath(n);assert n and str(p)==n and not p.is_absolute()and "\\"not in n and all(x not in(".","..")for x in p.parts)
 return n
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p,w=None):
 ph=physical(p);b=p.read_bytes();assert physical(p)==ph and len(b)==int(ph["st_size"])
 if w is not None:assert pin(b)=={k:w[k]for k in("bytes","sha256")},str(p)
 return b,ph
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def git_blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def git_tree(files):
 root={}
 for name,oid in files.items():
  bits=safe(name).split("/");node=root
  for part in bits[:-1]:
   if part not in node:node[part]={}
   assert isinstance(node[part],dict);node=node[part]
  assert bits[-1]not in node;node[bits[-1]]=oid
 def build(node):
  rows=[]
  for name,value in node.items():
   tree=isinstance(value,dict);oid=build(value)if tree else value
   rows.append((name.encode()+(b"/"if tree else b""),(b"40000"if tree else b"100644")+b" "+name.encode()+b"\0"+bytes.fromhex(oid)))
  raw=b"".join(v for k,v in sorted(rows))
  return hashlib.sha1(b"tree "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 return build(root)
def inspect_packet(packet,index_pin=None,tree_pin=None):
 iraw,iph=read(packet/"EXECUTION_INPUTS.json",index_pin);index=json.loads(iraw);rows={};oids={}
 for r in index["files"]:
  name=safe(r["path"]);assert name not in rows;p=packet/name;assert p.resolve(strict=True)==p
  b,ph=read(p,r);assert git_blob(b)==r["git_oid"];oids[name]=r["git_oid"];rows[name]={**pin(b),"physical":ph}
 actual=set()
 for p in packet.rglob("*"):
  assert not p.is_symlink()
  if p.is_file():actual.add(p.relative_to(packet).as_posix())
 assert actual==set(rows)|{"EXECUTION_INPUTS.json"}
 oids["EXECUTION_INPUTS.json"]=git_blob(iraw);tree=git_tree(oids)
 if tree_pin is not None:assert tree==tree_pin
 return {"files":rows,"index_bytes":iraw,"index_physical":iph,"tree":tree,"schema":index["schema"]}
def recheck_packet(packet,state):
 for name,r in state["files"].items():assert read(packet/name,r)[1]==r["physical"]
 assert read(packet/"EXECUTION_INPUTS.json")==(state["index_bytes"],state["index_physical"])
def execute(output,name,arguments,timeout,expected=0):
 control=output/"controls"/safe(name);control.mkdir(parents=True,exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,arguments)]
 save(control/"request.json",{"argv":argv,"cwd":str(output),"timeout_seconds":timeout,"stdin_bytes":0,"expected_exit_code":expected,"new_native_Torch_compiler_allowed":False,"stdout_stderr_files_opened_before_launch":True})
 start=time.monotonic();timed_out=False
 with(control/"stdout.bin").open("xb")as cout,(control/"stderr.bin").open("xb")as cerr:
  proc=subprocess.Popen(argv,cwd=output,stdin=subprocess.DEVNULL,stdout=cout,stderr=cerr,start_new_session=True);save(control/"started.json",{"pid":proc.pid,"started_ns":time.time_ns()})
  try:proc.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(proc.pid,signal.SIGTERM)
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
  cout.flush();os.fsync(cout.fileno());cerr.flush();os.fsync(cerr.fileno())
 stdout=read(control/"stdout.bin")[0];stderr=read(control/"stderr.bin")[0]
 terminal={"name":name,"exit_code":proc.returncode,"expected_exit_code":expected,"timed_out":timed_out,"process_stopped":True,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"seconds":time.monotonic()-start}
 save(control/"terminal.json",terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
 assert proc.returncode==expected and not timed_out and not stderr,(name,terminal)
 return terminal
