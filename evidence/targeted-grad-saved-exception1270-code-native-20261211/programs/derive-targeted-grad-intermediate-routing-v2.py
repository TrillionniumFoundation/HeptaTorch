#!/usr/bin/env python3
"""Independent private intermediate-target routing; never writes public .grad."""
import hashlib,json,re,stat,sys,types,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
O=B/"targeted-grad-intermediate-draft-v1/source-v2"
PARENT="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
PROVIDER="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
BUILDER="c75e4e6c74eebe7665ff249f7d653fae84da23b39fd3d9d05f66a1646b768160"
PREFIX="native_targeted_grad_"
CHANGED={PREFIX+n for n in ("admit","command","context","cone","mark","apply","capture","execute")}
WATCH={}
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete input "+str(p))
 need(pin is None or sha(raw)==pin,"complete SHA "+str(p));need(p not in WATCH or WATCH[p]==raw,"input unchanged")
 WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def save(name,value):return write(name,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def replace(raw,edits):
 text=raw.decode()
 for before,after,count in edits:
  need(text.count(before)==count,"exact full literal edit")
  text=text.replace(before,after,count)
 inverse=text
 for before,after,count in reversed(edits):
  need(inverse.count(after)==count,"exact full literal inverse")
  inverse=inverse.replace(after,before,count)
 need(inverse.encode()==raw,"whole original function inverse")
 return text.encode()
def cell(f,c,n):return f.add(f.add(c,f.c(64)),f.mul(n,f.c(24)))
def success(f):
 f.block("done",[]);f.ret(f.c(1))
def context_alloc():
 f=F(PREFIX+"context_alloc",["mutbuf"]);s,=f.args;n=f.get(s,f.c(8))
 f.br(f.eq(n,f.c(0)),"invariant",[s],"size",[s,n])
 s,n=f.block("size",["mutbuf","u64"])
 limit=((1<<64)-1-64)//24
 f.br(f.gt(n,f.c(limit)),"resource",[s],"allocate",[s,n])
 s,n=f.block("allocate",["mutbuf","u64"]);size=f.add(f.c(64),f.mul(n,f.c(24)));p=f.call("alloc",s,size)
 f.br(f.eq(p,f.c(0)),"failure",[],"capacity",[s,n,p])
 s,n,p=f.block("capacity",["mutbuf","u64","u64"])
 f.put(s,p,64,f.sub(n,f.c(1)));f.ret(p)
 f.error("resource",3);f.error("invariant",9);f.failure();return f.finish()
def target():
 f=F(PREFIX+"target",["mutbuf","u64"]);s,n=f.args;p=f.call("dptr",s,n)
 f.br(f.ne(f.get(s,p,32),f.c(1)),"unsupported",[s],"kind",[s,n,p])
 s,n,p=f.block("kind",["mutbuf","u64","u64"])
 f.br(f.eq(f.get(s,p,40),f.c(0)),"leaf",[s,n],"nonleaf",[s,n])
 s,n=f.block("leaf",["mutbuf","u64"]);f.ret(f.call(PREFIX+"leaf_target",s,n))
 s,n=f.block("nonleaf",["mutbuf","u64"]);f.ret(f.call("history_backward_root",s,n))
 f.error("unsupported",7);return f.finish()
def key():
 f=F(PREFIX+"working_key",["mutbuf","u64"]);s,n=f.args;p=f.call("dptr",s,n)
 f.br(f.eq(f.get(s,p,40),f.c(0)),"leaf",[s,n],"nonleaf",[n])
 s,n=f.block("leaf",["mutbuf","u64"]);f.ret(f.call(PREFIX+"leaf_target",s,n))
 n,=f.block("nonleaf",["u64"]);f.ret(n);return f.finish()
def route():
 f=F(PREFIX+"route",["mutbuf","u64","u64"]);s,c,n=f.args
 f.br(f.eq(n,f.c(0)),"absent",[],"range",[s,c,n])
 s,c,n=f.block("range",["mutbuf","u64","u64"]);m=f.get(s,c,64)
 f.br(f.gt(n,m),"invariant",[s],"flags",[s,c,n])
 s,c,n=f.block("flags",["mutbuf","u64","u64"]);flags=f.get(s,cell(f,c,n))
 good=f.band(f.ge(flags,f.c(32)),f.lt(flags,f.c(48)))
 f.br(good,"classify",[flags],"invariant",[s])
 flags,=f.block("classify",["u64"]);own=f.op("bit.and",(flags,f.c(3)));desc=f.op("bit.and",(flags,f.c(12)))
 f.ret(f.select(f.ne(desc,f.c(0)),f.c(2),f.select(f.ne(own,f.c(0)),f.c(1),f.c(0))))
 f.block("absent",[]);f.ret(f.c(0));f.error("invariant",9);return f.finish()
def cone():
 f=F(PREFIX+"cone",["mutbuf","u64","u64","u64"]);s,c,m,e=f.args
 cap=f.get(s,c,64);f.br(f.ne(cap,m),"invariant",[s],"begin",[s,c,m,e])
 s,c,m,e=f.block("begin",["mutbuf","u64","u64","u64"]);t0=f.get(s,c);t1=f.get(s,c,8);k=f.get(s,c,24)
 f.j("loop",s,c,m,e,t0,t1,k,f.c(1),f.c(0))
 ty=["mutbuf"]+["u64"]*8
 s,c,m,e,t0,t1,k,n,seen=f.block("loop",ty)
 f.br(f.le(n,m),"node",[s,c,m,e,t0,t1,k,n,seen],"finish",[s,k,seen])
 s,c,m,e,t0,t1,k,n,seen=f.block("node",ty);p=f.call("dptr",s,n)
 active=f.band(f.ne(f.get(s,p,304),f.c(0)),f.eq(f.get(s,p,168),e))
 f.br(active,"check",[s,c,m,e,t0,t1,k,n,seen,p],"next",[s,c,m,e,t0,t1,k,n,seen])
 s,c,m,e,t0,t1,k,n,seen,p=f.block("check",ty+["u64"])
 typed=f.get(s,p,576);retained=f.call("history_retained_enabled",s,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"role",[s,c,m,e,t0,t1,k,n,seen,typed,retained])
 s,c,m,e,t0,t1,k,n,seen,typed,retained=f.block("role",ty+["u64","u64"])
 bad=f.bor(f.ne(typed,f.c(0)),f.ne(retained,f.c(0)))
 f.br(bad,"unsupported",[s],"key",[s,c,m,e,t0,t1,k,n,seen])
 s,c,m,e,t0,t1,k,n,seen=f.block("key",ty);target=f.call(PREFIX+"working_key",s,n)
 f.br(f.eq(target,f.c(0)),"failure",[],"matches",[s,c,m,e,t0,t1,k,n,seen,target])
 s,c,m,e,t0,t1,k,n,seen,target=f.block("matches",ty+["u64"])
 a=f.select(f.eq(target,t0),f.c(1),f.c(0));b=f.select(f.band(f.eq(k,f.c(2)),f.eq(target,t1)),f.c(2),f.c(0))
 bits=f.op("bit.or",(a,b));overlap=f.op("bit.and",(bits,seen))
 f.br(f.ne(overlap,f.c(0)),"unsupported",[s],"store",[s,c,m,e,t0,t1,k,n,seen,bits])
 s,c,m,e,t0,t1,k,n,seen,bits=f.block("store",ty+["u64"])
 f.put(s,cell(f,c,n),0,bits);f.j("next",s,c,m,e,t0,t1,k,n,f.op("bit.or",(seen,bits)))
 s,c,m,e,t0,t1,k,n,seen=f.block("next",ty);f.j("loop",s,c,m,e,t0,t1,k,f.add(n,f.c(1)),seen)
 s,k,seen=f.block("finish",["mutbuf","u64","u64"]);required=f.select(f.eq(k,f.c(2)),f.c(3),f.c(1))
 f.br(f.eq(seen,required),"done",[],"unsupported",[s])
 success(f);f.error("unsupported",7);f.error("invariant",9);f.failure();return f.finish()

def validate_routes():
 f=F(PREFIX+"validate_routes",["mutbuf","u64","u64","u64"]);s,c,m,e=f.args;f.j("loop",s,c,m,e,f.c(1))
 ty=["mutbuf"]+["u64"]*4
 s,c,m,e,n=f.block("loop",ty);f.br(f.le(n,m),"node",[s,c,m,e,n],"done",[])
 s,c,m,e,n=f.block("node",ty);p=f.call("dptr",s,n)
 active=f.band(f.ne(f.get(s,p,304),f.c(0)),f.eq(f.get(s,p,168),e))
 f.br(active,"check",[s,c,m,e,n],"next",[s,c,m,e,n])
 s,c,m,e,n=f.block("check",ty);r=f.call(PREFIX+"route",s,c,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"next",[s,c,m,e,n])
 s,c,m,e,n=f.block("next",ty);f.j("loop",s,c,m,e,f.add(n,f.c(1)))
 success(f);f.failure();return f.finish()
def paths():
 f=F(PREFIX+"paths",["mutbuf","u64","u64","u64"]);s,c,root,e=f.args
 cap=f.get(s,c,64);bad=f.bor(f.eq(root,f.c(0)),f.gt(root,cap))
 f.br(bad,"invariant",[s],"enter",[s,c,root,e])
 s,c,root,e=f.block("enter",["mutbuf","u64","u64","u64"]);at=cell(f,c,root);flags=f.get(s,at)
 f.br(f.gt(flags,f.c(3)),"invariant",[s],"start_root",[s,c,root,e,at,flags])
 s,c,root,e,at,flags=f.block("start_root",["mutbuf"]+["u64"]*5)
 f.put(s,at,0,f.op("bit.or",(flags,f.c(16))));f.j("loop",s,c,e,root)
 ty=["mutbuf"]+["u64"]*3
 s,c,e,n=f.block("loop",ty);f.br(f.eq(n,f.c(0)),"complete",[s,c,e],"current",[s,c,e,n])
 s,c,e,n=f.block("current",ty);at=cell(f,c,n);flags=f.get(s,at);index=f.get(s,at,8)
 active=f.band(f.ge(flags,f.c(16)),f.lt(flags,f.c(32)))
 f.br(active,"count",[s,c,e,n,at,flags,index],"invariant",[s])
 s,c,e,n,at,flags,index=f.block("count",["mutbuf"]+["u64"]*6);total=f.call("gradient_parent_count",s,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"choose",[s,c,e,n,at,flags,index,total])
 s,c,e,n,at,flags,index,total=f.block("choose",["mutbuf"]+["u64"]*7)
 f.br(f.lt(index,total),"parent",[s,c,e,n,at,flags,index],"finish",[s,c,e,n,at,flags])
 s,c,e,n,at,flags,index=f.block("parent",["mutbuf"]+["u64"]*6)
 p=f.call("gradient_parent_at",s,n,index);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"enabled",[s,c,e,n,at,flags,index,p])
 s,c,e,n,at,flags,index,p=f.block("enabled",["mutbuf"]+["u64"]*7)
 f.br(f.eq(p,f.c(0)),"advance",[s,c,e,n,at,index],"range",[s,c,e,n,at,flags,index,p])
 s,c,e,n,at,flags,index,p=f.block("range",["mutbuf"]+["u64"]*7)
 cap=f.get(s,c,64);f.br(f.gt(p,cap),"invariant",[s],"live",[s,c,e,n,at,flags,index,p])
 s,c,e,n,at,flags,index,p=f.block("live",["mutbuf"]+["u64"]*7);pp=f.call("dptr",s,p)
 live=f.band(f.ne(f.get(s,pp,304),f.c(0)),f.eq(f.get(s,pp,168),e))
 f.br(live,"state",[s,c,e,n,at,flags,index,p],"invariant",[s])
 s,c,e,n,at,flags,index,p=f.block("state",["mutbuf"]+["u64"]*7);pa=cell(f,c,p);pf=f.get(s,pa)
 done=f.band(f.ge(pf,f.c(32)),f.lt(pf,f.c(48)))
 f.br(done,"fold",[s,c,e,n,at,flags,index,pf],"unvisited",[s,c,e,n,p,pa,pf])
 s,c,e,n,at,flags,index,pf=f.block("fold",["mutbuf"]+["u64"]*7)
 own=f.op("bit.and",(pf,f.c(3)));desc=f.op("bit.and",(f.op("int.shr.checked",(pf,f.c(2))),f.c(3)))
 combined=f.op("bit.or",(own,desc));new=f.op("bit.or",(flags,f.mul(combined,f.c(4))))
 f.put(s,at,0,new);f.j("advance",s,c,e,n,at,index)
 s,c,e,n,p,pa,pf=f.block("unvisited",["mutbuf"]+["u64"]*6)
 f.br(f.le(pf,f.c(3)),"descend",[s,c,e,n,p,pa,pf],"invariant",[s])
 s,c,e,n,p,pa,pf=f.block("descend",["mutbuf"]+["u64"]*6)
 f.put(s,pa,16,n);f.put(s,pa,0,f.op("bit.or",(pf,f.c(16))));f.j("loop",s,c,e,p)
 s,c,e,n,at,index=f.block("advance",["mutbuf"]+["u64"]*5);f.put(s,at,8,f.add(index,f.c(1)));f.j("loop",s,c,e,n)
 s,c,e,n,at,flags=f.block("finish",["mutbuf"]+["u64"]*5)
 finished=f.op("bit.or",(f.op("bit.and",(flags,f.c(15))),f.c(32)));f.put(s,at,0,finished)
 previous=f.get(s,at,16);f.j("loop",s,c,e,previous)
 s,c,e=f.block("complete",["mutbuf","u64","u64"]);m=f.get(s,c,64)
 f.ret(f.call(PREFIX+"validate_routes",s,c,m,e))
 f.error("invariant",9);f.failure();return f.finish()
def mark():
 f=F(PREFIX+"mark",["mutbuf","u64","u64","u64","u64"]);s,n,e,c,m=f.args
 initial=f.call("partial_mark",s,n,e)
 f.br(f.eq(initial,f.c(0)),"failure",[],"cone",[s,n,e,c,m])
 s,n,e,c,m=f.block("cone",["mutbuf"]+["u64"]*4);ok=f.call(PREFIX+"cone",s,c,m,e)
 f.br(f.eq(ok,f.c(0)),"failure",[],"paths",[s,c,n,e])
 s,c,n,e=f.block("paths",["mutbuf"]+["u64"]*3);f.ret(f.call(PREFIX+"paths",s,c,n,e))
 f.failure();return f.finish()
def conditional_saved(name,callee):
 f=F(PREFIX+name,["mutbuf","u64","u64"]);s,n,c=f.args;r=f.call(PREFIX+"route",s,c,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"kind",[s,n,r])
 s,n,r=f.block("kind",["mutbuf","u64","u64"]);f.br(f.eq(r,f.c(0)),"invariant",[s],"selected",[s,n,r])
 s,n,r=f.block("selected",["mutbuf","u64","u64"]);f.br(f.eq(r,f.c(2)),"execute",[s,n],"done",[])
 s,n=f.block("execute",["mutbuf","u64"]);f.ret(f.call(callee,s,n))
 success(f);f.error("invariant",9);f.failure();return f.finish()
def edges_wrapper():
 f=F(PREFIX+"edges",["mutbuf","u64","u64","u64","u64"]);s,q,n,mode,c=f.args
 r=f.call(PREFIX+"route",s,c,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"kind",[s,q,n,mode,c,r])
 s,q,n,mode,c,r=f.block("kind",["mutbuf"]+["u64"]*5)
 f.br(f.eq(r,f.c(2)),"execute",[s,q,n,mode,c],"done",[])
 s,q,n,mode,c=f.block("execute",["mutbuf"]+["u64"]*4);f.ret(f.call(PREFIX+"edges_body",s,q,n,mode,c))
 success(f);f.failure();return f.finish()
def edge_parent():
 f=F(PREFIX+"edge_parent",["mutbuf","u64","u64","u64","u64"]);s,q,p,mode,c=f.args
 r=f.call(PREFIX+"route",s,c,p);err=f.get(s,f.c(0));f.br(f.ne(err,f.c(0)),"failure",[],"kind",[s,q,p,mode,r])
 s,q,p,mode,r=f.block("kind",["mutbuf"]+["u64"]*4)
 f.br(f.eq(r,f.c(0)),"done",[],"execute",[s,q,p,mode])
 s,q,p,mode=f.block("execute",["mutbuf"]+["u64"]*3);f.ret(f.call("partial_parent",s,q,p,mode))
 success(f);f.failure();return f.finish()
def merge_edge():
 f=F(PREFIX+"merge_edge",["mutbuf","u64","u64","u64","u64","u64"]);s,n,p,index,data,c=f.args
 r=f.call(PREFIX+"route",s,c,p);err=f.get(s,f.c(0));f.br(f.ne(err,f.c(0)),"failure",[],"kind",[s,n,p,index,data,r])
 s,n,p,index,data,r=f.block("kind",["mutbuf"]+["u64"]*5)
 f.br(f.eq(r,f.c(0)),"done",[],"execute",[s,n,p,index,data])
 s,n,p,index,data=f.block("execute",["mutbuf"]+["u64"]*4);f.ret(f.call("incoming_merge_edge",s,n,p,index,data))
 success(f);f.failure();return f.finish()
def apply():
 f=F(PREFIX+"apply",["mutbuf","u64","u64","u64"]);s,n,work,c=f.args
 r=f.call(PREFIX+"route",s,c,n);err=f.get(s,f.c(0))
 f.br(f.ne(err,f.c(0)),"failure",[],"kind",[s,n,work,c,r])
 s,n,work,c,r=f.block("kind",["mutbuf"]+["u64"]*4)
 f.br(f.eq(r,f.c(0)),"invariant",[s],"capture",[s,n,work,c,r])
 s,n,work,c,r=f.block("capture",["mutbuf"]+["u64"]*4)
 ok=f.call(PREFIX+"capture",s,n,c);err=f.get(s,f.c(0))
 bad=f.bor(f.eq(ok,f.c(0)),f.ne(err,f.c(0)));f.br(bad,"failure",[],"choose",[s,n,work,c,r])
 s,n,work,c,r=f.block("choose",["mutbuf"]+["u64"]*4)
 f.br(f.eq(r,f.c(2)),"propagate",[s,n,work,c],"clear",[s,n])
 s,n,work,c=f.block("propagate",["mutbuf"]+["u64"]*3)
 f.ret(f.call(PREFIX+"propagate",s,n,work,c))
 s,n=f.block("clear",["mutbuf","u64"]);f.call("incoming_clear",s,n);z=f.c(0)
 for off in (3992,4000,4008):f.put(s,f.c(off),0,z)
 f.call("memory_fill",s,f.c(3808),f.c(88),z);err=f.get(s,z);f.ret(f.select(f.eq(err,z),f.c(1),z))
 f.error("invariant",9);f.failure();return f.finish()

def clone_with_context(raw,original,new_name,calls,forbid_leaf=False):
 """Thread one scalar context through the exact complete original CFG."""
 text=raw.decode();lines=text.splitlines(keepends=True);out=[];edits=[];block=None
 entry=re.search(r" entry\((\w+)\)\n",lines[0]).group(1)
 for line in lines:
  after=line
  if line.startswith("fn "):
   need(line.startswith("fn "+original+"("),"exact original clone name")
   close=line.index(") ->")
   after=line[:close]+",tg_context_"+entry+":u64"+line[close:]
   after=after.replace("fn "+original+"(","fn "+new_name+"(",1)
  elif line.startswith("block "):
   block=re.match(r"block (\w+)\(",line).group(1);close=line.index(")")
   prefix="," if line[6+len(block)+1:close] else ""
   after=line[:close]+prefix+"tg_context_"+block+":u64"+line[close:]
  elif line.lstrip().startswith(("jump ","branch ")):
   need(block is not None,"context block selected")
   after=re.sub(r"(\w+)\(([^()]*)\)",lambda m:m[1]+"("+m[2]+(","if m[2]else"")+"tg_context_"+block+")",line)
  elif ' = call(' in line:
   match=re.search(r'call\(([^()]*)\) \{"function":"([^"]+)"\}',line)
   if match and match[2]in calls:
    after=line[:match.start()]+'call('+match[1]+',tg_context_'+block+') {"function":"'+calls[match[2]]+'"}'+line[match.end():]
   if forbid_leaf and block=="b1" and '"function":"partial_apply_node"'in line:
    need(line=='  v15:u64 = call(v9,v10) {"function":"partial_apply_node"}\n',"exact public leaf branch excluded")
    after='  tg_leaf_rejected:u64 = const() {"value":9}\n  v15:u64 = call(v9,tg_leaf_rejected) {"function":"terror"}\n'
  if after!=line:edits.append((line,after,1))
  out.append(after)
 result="".join(out).encode()
 need(replace(raw,edits)==result,"complete original-body context derivation")
 return result,edits
def main():
 global F
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated Python")
 O.mkdir(parents=True,exist_ok=False);write("generator.py",read(Path(__file__).resolve()))
 generator_old=read(B/"continuation-inputs/derive-targeted-grad-intermediate-routing-v1.py","4af96fe6f41f6a51b4e7f0a88fdee5a80f6af18082a1d4602e88e2195f8e5c1a")
 generator_d=read(B/"continuation-inputs/derive-targeted-grad-intermediate-routing-v2-derivation.json")
 generator_derivation=json.loads(generator_d);generator_new=read(Path(__file__).resolve())
 need(generator_derivation["original_sha256"]==sha(generator_old)and generator_derivation["derived_sha256"]==sha(generator_new),"full report-only preparation identities")
 generator_inverse=generator_new.decode()
 for item in reversed(generator_derivation["edits"]):
  need(generator_inverse.count(item["after"])==item["count"],"complete generator inverse occurrence")
  generator_inverse=generator_inverse.replace(item["after"],item["before"],item["count"])
 need(generator_inverse.encode()==generator_old,"complete previous failed generator inverse")
 write("origins/complete-failed-generator-v1.py",generator_old);write("origins/complete-generator-v2-derivation.json",generator_d)
 build=module(T/"build.py",BUILD,"intermediate_fixed_build")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py",ALPHA,"intermediate_fixed_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py",PROVIDER,"intermediate_fixed_signatures")
 builder=module(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py",BUILDER,"intermediate_original_hia_builder");F=builder.F
 write("origins/complete-hia-builder.py",read(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py",BUILDER))
 parent=read(P/"aggregate.hepta",PARENT);old=build.parse_source(parent);defs=old["definitions"]
 need(old["functions"]==1251 and old["blocks"]==16791 and build.LIMITS["parameters"]==16,"actual fixed1251 parent/parser/limits")
 lineage_raw=read(P/"whole-source-derivation.json","149c95c59cc4d1274662c9d7a594bdda2eb2f46ff0acfda347cdfc370742ed21");lineage=json.loads(lineage_raw)
 restored=parent
 for row in reversed(lineage["changed_functions"]):
  before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"])
  need(restored.count(after)==1,"entire single-Owner ancestor inverse")
  restored=restored.replace(after,before,1)
 norm=read(P/"complete-parent.hepta","65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856")
 need(restored==norm,"whole normalized65bb parent inverse")
 norm_path=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
 norm_raw=read(norm_path/"whole-source-derivation.json","309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b");norm_d=json.loads(norm_raw)
 ancestor=bytearray();cursor=0
 for gap in norm_d["changed_interfunction_gaps"]:
  at=gap["normalized_offset"];removed=bytes.fromhex(gap["hex"])
  need(cursor<=at<=len(norm)and removed==b"\n"*gap["bytes"],"all thirty exact LF inverse")
  ancestor.extend(norm[cursor:at]);ancestor.extend(removed);cursor=at
 ancestor.extend(norm[cursor:])
 ancestor_original=read(norm_path/"complete-parent.hepta","591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200")
 need(bytes(ancestor)==ancestor_original,"entire original591b inverse")
 write("origins/complete-single-owner-derivation.json",lineage_raw);write("origins/complete-normalization-derivation.json",norm_raw)
 support={};signatures=provider.signatures(defs,support)
 for p,b in support.items():need(read(p,sha(b))==b,"complete original ABI support")
 replacements={};literal={}
 for name,before,after,count in [
  (PREFIX+"admit",'"function":"native_targeted_grad_leaf_target"','"function":"native_targeted_grad_target"',1),
  (PREFIX+"capture",'"function":"native_targeted_grad_leaf_target"','"function":"native_targeted_grad_working_key"',1),
  (PREFIX+"command",'  v15:u64 = call(v10,v14) {"function":"alloc"}\n','  v15:u64 = call(v10) {"function":"native_targeted_grad_context_alloc"}\n',1)]:
  literal[name]=[(before,after,count)];replacements[name]=replace(defs[name],literal[name])
 name=PREFIX+"context"
 literal[name]=[
  ('  v33:u64 = const() {"value":8}\n','  tg_canonical_target:u64 = call(v23,v32) {"function":"native_targeted_grad_target"}\n  v33:u64 = const() {"value":8}\n',1),
  ('  v36:u64 = call(v23,v35,v32) {"function":"putw"}\n','  v36:u64 = call(v23,v35,tg_canonical_target) {"function":"putw"}\n',1)]
 replacements[name]=replace(defs[name],literal[name])
 name=PREFIX+"execute";literal[name]=[
  ('call(v312,v323,v326,v344) {"function":"partial_edges"}','call(v312,v323,v326,v344,v314) {"function":"native_targeted_grad_edges"}',1),
  ('call(v1034,v1045,v1054,v1076) {"function":"partial_edges"}','call(v1034,v1045,v1054,v1076,v1036) {"function":"native_targeted_grad_edges"}',1),
  ('call(v785,v805) {"function":"partial_check_node"}','call(v785,v805,v787) {"function":"native_targeted_grad_check_node"}',1),
  ('call(v967,v987) {"function":"release_backward_saved"}','call(v967,v987,v969) {"function":"native_targeted_grad_release_saved"}',1)]
 replacements[name]=replace(defs[name],literal[name])
 for n,fn in [("cone",cone),("mark",mark),("apply",apply)]:replacements[PREFIX+n]=fn()
 need(set(replacements)==CHANGED,"exact eight changed private/command functions")
 added={}
 for fn in (context_alloc,target,key,route,validate_routes,paths,edges_wrapper,edge_parent,merge_edge):
  raw=fn();name=re.match(rb"fn (\w+)\(",raw)[1].decode();need(name not in added and name not in defs,"unique new private helper");added[name]=raw
 added[PREFIX+"check_node"]=conditional_saved("check_node","partial_check_node")
 added[PREFIX+"release_saved"]=conditional_saved("release_saved","release_backward_saved")
 clones=[]
 for original,new_name,calls,forbid in [
  ("partial_edges",PREFIX+"edges_body",{"partial_parent":PREFIX+"edge_parent"},False),
  ("gradient_finish",PREFIX+"finish",{"incoming_merge_edge":PREFIX+"merge_edge"},False),
  ("gradient_apply",PREFIX+"propagate",{"gradient_finish":PREFIX+"finish"},True)]:
  raw,edits=clone_with_context(defs[original],original,new_name,calls,forbid);added[new_name]=raw
  clones.append(dict(original_name=original,derived_name=new_name,before=write("clones/"+original+".before.hepta",defs[original]),after=write("clones/"+new_name+".after.hepta",raw),edits=[dict(before=a,after=b,count=c)for a,b,c in edits],entire_original_inverse=True,public_leaf_apply_explicitly_forbidden=forbid))
 need(len(added)==14 and set(added).isdisjoint(defs),"fourteen private helpers; no existing public helper is replaced")
 candidate=parent
 for name in sorted(replacements):
  need(candidate.count(defs[name])==1,"unique complete function replacement")
  candidate=candidate.replace(defs[name],replacements[name],1)
 suffix=b"".join(added[n]for n in sorted(added));candidate+=suffix
 need(read(B/"targeted-grad-intermediate-draft-v1/source-v1/aggregate.hepta","7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8")==candidate,"complete generated HIA unchanged after report-only variable correction")
 parsed=build.parse_source(candidate);new_defs=parsed["definitions"]
 need(parsed["functions"]==1265 and set(new_defs)==set(defs)|set(added),"complete fixed parser and exact helper set")
 need({n for n in defs if new_defs[n]!=defs[n]}==CHANGED,"exact eight whole functions changed; all other1243 byte identical")
 recovered=candidate[:-len(suffix)];need(candidate.endswith(suffix),"exact helper suffix")
 for name in sorted(replacements,reverse=True):
  need(recovered.count(replacements[name])==1,"unique entire new body inverse")
  recovered=recovered.replace(replacements[name],defs[name],1)
 need(recovered==parent,"whole current5bc parent inverse")
 new_support={};new_signatures=provider.signatures(new_defs,new_support)
 need(new_support==support,"all original external ABI support bytes remain identical")
 audits=[]
 for name,body in new_defs.items():
  alpha.audit(body,new_signatures,True);p=alpha.parse(body,new_signatures)
  maxargs=max(len(b["parameters"])for b in p["blocks"]);need(maxargs<=16,"all original parameter limits")
  audits.append(dict(name=name,bytes=len(body),sha256=sha(body),blocks=len(p["blocks"]),maximum_block_parameters=maxargs))
 for n in sorted(CHANGED|set(added)):
  count=new_signatures[n][0].count("mutbuf")
  need(count==(2 if n==PREFIX+"command" else 1),"real single-Owner ABI except distinct command reply")
 for n in CHANGED:need(new_signatures[n]==signatures[n],"all original private/public call signatures unchanged")
 # The ordinary global operations, scratch lifetime and full structural marker are immutable.
 unchanged_critical=["partial_mark","partial_check_node","gradient_prepare","gradient_apply","gradient_finish","release_backward_saved","release_backward_saved_body","release_backward_scratch","incoming_mark_preserve_targets","native_targeted_grad_ensure_work","incoming_adopt_gradient","incoming_clear","gradient_clear_marks","retained_apply","history_retained_enabled","native_targeted_grad_materialize","native_softmin_protocol_public_acquire"]
 for n in unchanged_critical:need(new_defs[n]==defs[n],"original critical whole body unchanged "+n)
 write("aggregate.hepta",candidate);write("complete-parent.hepta",parent)
 rows=[]
 for n in sorted(CHANGED):
  rows.append(dict(name=n,before=write("before/"+n+".hepta",defs[n]),after=write("after/"+n+".hepta",replacements[n]),whole_body_inverse=True,literal_edits=[dict(before=a,after=b,count=c)for a,b,c in literal.get(n,[])]))
 adds=[dict(name=n,**write("added/"+n+".hepta",added[n]))for n in sorted(added)]
 clonefile=save("whole-clone-derivations.json",clones)
 plan=save("routing-and-lifetime-contract.json",dict(schema="heptatorch.private-targeted-grad.intermediate-routing.v1",requested_outputs=1,requested_targets=[1,2],dtype="F32",full_reference_cases=250,full_reference_rounds=1000,retained_intermediate_rounds_explicitly_unsupported=200,unsupported_retained_hooks_preserved=True,context_bytes="64 + 24 * state.next_descriptor_id",context_capacity_offset=64,cell_address="context + 64 + 24 * node_id",cell_fields=dict(flags=0,next_edge=8,previous_dfs_node=16),flag_bits=dict(target_slots=[0,1],targets_below=[2,3],visiting=4,finished=5),finished_flags_range=[32,47],route_values=dict(unused=0,capture_and_stop=1,propagate=2),structural_epoch_marking_and_scratch_setup_unchanged=True,epochs_not_cleared_for_unrequested_ancestors=True,unused_queue_edges_and_incoming_merges_skipped=True,full_original_scratch_cleanup_including_unrequested_nodes=True,capture_before_propagating_requested_intermediate=True,stopped_target_saved_validation_and_release_skipped=True,retained_false_only_releases_executed_backward_nodes=True,no_public_grad_writes=True,duplicate_result_slots_each_own_reference=True,mathematical_kernels_unchanged=True,new_allocated_context_is_single_owned_hold=True,context_overflow_refusal=3,malformed_route_refusal=9,all_failures_use_original_whole_transaction_rollback=True))
 derive=save("whole-source-derivation.json",dict(schema="heptatorch.targeted-grad.intermediate.complete-source-inverse.v1",parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=sha(candidate),source_bytes=len(candidate),functions=1265,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=rows,added_functions=adds,unchanged_complete_functions=1243,complete_parent_inverse=True,complete_single_owner_inverse=True,complete_thirty_lf_inverse=True,original591b_sha256=sha(ancestor_original),cloned_private_control_functions=clonefile,routing_and_lifetime_contract=plan,original_parser_sha256=BUILD,original_alpha_sha256=ALPHA,original_signature_provider_sha256=PROVIDER,original_limits=build.LIMITS,native_execution_performed=False,model_result_transferred=False,reference_changed=False))
 auditfile=save("all-function-ssa.json",dict(status="PASS_ORIGINAL1265_PARSER_GLOBAL_SSA_AND_CALL_ABI",functions=1265,source_sha256=sha(candidate),audits=audits))
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all complete inputs unchanged")
 inventory=save("input-inventory.json",[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(WATCH.items(),key=lambda item:str(item[0]))])
 report=dict(status="PASS_PRIVATE_INTERMEDIATE_ROUTING_COMPLETE_SOURCE_INVERSE_PARSER_SSA_ABI_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),parent_sha256=PARENT,functions=1265,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=sorted(CHANGED),added_functions=sorted(added),unchanged_complete_functions=1243,maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),whole_derivation=derive,all_function_ssa=auditfile,input_inventory=inventory,private_clones=clonefile,routing_and_lifetime_contract=plan,complete_parent_inverse=True,complete_ancestor591b_inverse=True,all_inputs_unchanged=True,source_reference_cases=250,source_reference_rounds=1000,retained_intermediate_rounds_remain_unsupported=200,compiler_executed=False,model_executed=False,native_executed=False,cold_started=False,whole800_source_seal=False)
 save("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists()and not (O/"failure.json").exists():save("failure.json",dict(status="FAIL_PRIVATE_INTERMEDIATE_SOURCE_PREPARATION",type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),parent_sha256=PARENT,compiler_executed=False,native_executed=False))
  raise
