#!/usr/bin/env python3
"""Independent single-command142 Saved-exception commit support; no native execution."""
import hashlib,json,re,stat,sys,types,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
P=B/"targeted-grad-intermediate-draft-v1/source-v2"
O=B/"targeted-grad-execution-errors-draft-v1/source-v2"
PARENT="7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
PROVIDER="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
BUILDER="c75e4e6c74eebe7665ff249f7d653fae84da23b39fd3d9d05f66a1646b768160"
OWNERS="867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
MAGIC=0x5447534156454431
PREFIX="native_targeted_grad_"
CHANGED={PREFIX+n for n in ("context_alloc","check_node","release_saved","command")}
ADDED={PREFIX+n for n in ("error_single_request","error_eligible","error_dispose","error_clear_reply","commit_error")}
WATCH={}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete input "+str(p))
 need(pin is None or sha(raw)==pin,"complete input SHA "+str(p));need(p not in WATCH or WATCH[p]==raw,"single input identity")
 WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def save(name,value):return write(name,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def derive(raw,edits):
 text=raw.decode()
 for before,after,count in edits:
  need(text.count(before)==count,"exact complete derivation occurrence");text=text.replace(before,after,count)
 inverse=text
 for before,after,count in reversed(edits):
  need(inverse.count(after)==count,"exact complete inverse occurrence");inverse=inverse.replace(after,before,count)
 need(inverse.encode()==raw,"entire original bytes restored")
 return text.encode()
def success(f):
 f.block("done",[]);f.ret(f.c(1))
def zero(f):
 f.block("no",[]);f.ret(f.c(0))
def context_alloc():
 f=F(PREFIX+"context_alloc",["mutbuf"]);s,=f.args;n=f.get(s,f.c(8))
 f.br(f.eq(n,f.c(0)),"invariant",[s],"size",[s,n])
 s,n=f.block("size",["mutbuf","u64"]);limit=((1<<64)-1-64)//24
 f.br(f.gt(n,f.c(limit)),"resource",[s],"allocate",[s,n])
 s,n=f.block("allocate",["mutbuf","u64"]);p=f.call("alloc",s,f.add(f.c(64),f.mul(n,f.c(24))))
 f.br(f.eq(p,f.c(0)),"failure",[],"capacity",[s,n,p])
 s,n,p=f.block("capacity",["mutbuf","u64","u64"])
 f.put(s,p,64,f.sub(n,f.c(1)));f.put(s,p,72,f.c(0));f.put(s,p,80,f.c(0));f.ret(p)
 f.error("resource",3);f.error("invariant",9);f.failure();return f.finish()
def check_node():
 f=F(PREFIX+"check_node",["mutbuf","u64","u64"]);s,n,c=f.args;r=f.call(PREFIX+"route",s,c,n)
 f.br(f.ne(f.get(s,f.c(0)),f.c(0)),"failure",[],"kind",[s,n,c,r])
 s,n,c,r=f.block("kind",["mutbuf","u64","u64","u64"])
 f.br(f.eq(r,f.c(0)),"invariant",[s],"selected",[s,n,c,r])
 s,n,c,r=f.block("selected",["mutbuf","u64","u64","u64"])
 f.br(f.eq(r,f.c(2)),"execute",[s,n,c],"done",[])
 s,n,c=f.block("execute",["mutbuf","u64","u64"]);result=f.call("partial_check_node",s,n);errno=f.get(s,f.c(0))
 saved=f.bor(f.eq(errno,f.c(6)),f.eq(errno,f.c(10)));failed=f.band(f.eq(result,f.c(0)),saved)
 f.br(failed,"remember",[s,c,errno,result],"return",[result])
 s,c,errno,result=f.block("remember",["mutbuf","u64","u64","u64"]);f.put(s,c,72,errno);f.ret(result)
 result,=f.block("return",["u64"]);f.ret(result)
 success(f);f.error("invariant",9);f.failure();return f.finish()
def release_saved():
 f=F(PREFIX+"release_saved",["mutbuf","u64","u64"]);s,n,c=f.args;r=f.call(PREFIX+"route",s,c,n)
 f.br(f.ne(f.get(s,f.c(0)),f.c(0)),"failure",[],"kind",[s,n,c,r])
 s,n,c,r=f.block("kind",["mutbuf","u64","u64","u64"])
 f.br(f.eq(r,f.c(0)),"invariant",[s],"selected",[s,n,c,r])
 s,n,c,r=f.block("selected",["mutbuf","u64","u64","u64"])
 f.br(f.eq(r,f.c(2)),"execute",[s,n,c],"done",[])
 s,n,c=f.block("execute",["mutbuf","u64","u64"]);p=f.call("dptr",s,n);was=f.get(s,p,328)
 any_saved=f.c(0)
 for offset in (280,288,296):any_saved=f.op("bit.or",(any_saved,f.call("backward_getw",s,f.add(p,f.c(offset)))))
 result=f.call("release_backward_saved",s,n);errno=f.get(s,f.c(0));now=f.get(s,p,328)
 consumed=f.band(f.eq(result,f.c(1)),f.eq(errno,f.c(0)))
 consumed=f.band(consumed,f.band(f.eq(was,f.c(0)),f.eq(now,f.c(1))))
 consumed=f.band(consumed,f.ne(any_saved,f.c(0)))
 f.br(consumed,"remember",[s,c,result],"return",[result])
 s,c,result=f.block("remember",["mutbuf","u64","u64"]);f.put(s,c,80,f.c(1));f.ret(result)
 result,=f.block("return",["u64"]);f.ret(result)
 success(f);f.error("invariant",9);f.failure();return f.finish()
def single_request():
 f=F(PREFIX+"error_single_request",["readbuf"]);q,=f.args;length=f.op("buffer.len",(q,),t="usize");wanted=f.op("const",attrs={"value":96},t="usize")
 f.br(f.eq(length,wanted),"header",[q],"no",[])
 q,=f.block("header",["readbuf"])
 good=f.eq(f.call("getr",q,f.c(0)),f.c(int.from_bytes(b"HTORCH03","little")))
 for offset,value in ((8,1),(16,96),(24,0),(32,142),(80,0),(88,0)):
  good=f.band(good,f.eq(f.call("getr",q,f.c(offset)),f.c(value)))
 count=f.call("getr",q,f.c(72));good=f.band(good,f.bor(f.eq(count,f.c(1)),f.eq(count,f.c(2))))
 f.ret(f.select(good,f.c(1),f.c(0)));zero(f);return f.finish()
def eligible():
 f=F(PREFIX+"error_eligible",["mutbuf","readbuf","u64","u64","u64","u64"]);s,q,at,outat,c,status=f.args
 good=f.band(f.eq(at,f.c(32)),f.eq(outat,f.c(32)))
 good=f.band(good,f.bor(f.eq(status,f.c(6)),f.eq(status,f.c(10))))
 good=f.band(good,f.eq(f.get(s,f.c(0)),f.c(0)))
 f.br(good,"request",[s,q,c,status],"no",[])
 s,q,c,status=f.block("request",["mutbuf","readbuf","u64","u64"]);valid=f.call(PREFIX+"error_single_request",q)
 f.br(f.eq(valid,f.c(1)),"markers",[s,c,status],"no",[])
 s,c,status=f.block("markers",["mutbuf","u64","u64"])
 good=f.band(f.eq(f.get(s,c,72),status),f.eq(f.get(s,c,80),f.c(1)))
 f.ret(f.select(good,f.c(1),f.c(0)));zero(f);return f.finish()
def dispose_error_results():
 f=F(PREFIX+"error_dispose",["mutbuf","u64","u64"]);s,c,owner=f.args
 f.br(f.ne(f.get(s,f.c(0)),f.c(0)),"failure",[],"loop",[s,c,owner,f.c(0)])
 s,c,owner,i=f.block("loop",["mutbuf","u64","u64","u64"])
 f.br(f.lt(i,f.c(2)),"slot",[s,c,owner,i],"hold",[s,owner])
 s,c,owner,i=f.block("slot",["mutbuf","u64","u64","u64"]);address=f.add(c,f.add(f.c(32),f.mul(i,f.c(8))));h=f.get(s,address)
 f.br(f.eq(h,f.c(0)),"next",[s,c,owner,i],"drop",[s,c,owner,i,address,h])
 s,c,owner,i,address,h=f.block("drop",["mutbuf","u64","u64","u64","u64","u64"])
 result=f.call("drop_tensor",s,h);errno=f.get(s,f.c(0));good=f.band(f.eq(result,f.c(1)),f.eq(errno,f.c(0)))
 f.br(good,"clear",[s,c,owner,i,address],"invariant",[s])
 s,c,owner,i,address=f.block("clear",["mutbuf","u64","u64","u64","u64"]);f.put(s,address,0,f.c(0));f.j("next",s,c,owner,i)
 s,c,owner,i=f.block("next",["mutbuf","u64","u64","u64"]);f.j("loop",s,c,owner,f.add(i,f.c(1)))
 s,owner=f.block("hold",["mutbuf","u64"]);result=f.call("hold_release",s,owner);errno=f.get(s,f.c(0))
 good=f.band(f.eq(result,f.c(1)),f.eq(errno,f.c(0)));f.br(good,"done",[],"invariant",[s])
 success(f);f.error("invariant",9);f.failure();return f.finish()
def clear_reply():
 f=F(PREFIX+"error_clear_reply",["mutbuf"]);o,=f.args
 n=f.op("buffer.len",(o,),t="usize");minimum=f.op("const",attrs={"value":64},t="usize")
 f.br(f.ge(n,minimum),"clear",[o],"done",[])
 o,=f.block("clear",["mutbuf"])
 for at in (32,40,48,56):f.put(o,f.c(at),0,f.c(0))
 f.j("done");success(f);return f.finish()
def commit_error():
 f=F(PREFIX+"commit_error",["readbuf","mutbuf","u64"]);q,o,returned=f.args
 f.br(f.eq(returned,f.c(64)),"request",[q,o],"no",[])
 q,o=f.block("request",["readbuf","mutbuf"]);valid=f.call(PREFIX+"error_single_request",q)
 f.br(f.eq(valid,f.c(1)),"capacity",[o],"no",[])
 o,=f.block("capacity",["mutbuf"]);n=f.op("buffer.len",(o,),t="usize");minimum=f.op("const",attrs={"value":64},t="usize")
 f.br(f.ge(n,minimum),"reply",[o],"no",[])
 o,=f.block("reply",["mutbuf"]);status=f.get(o,f.c(40));good=f.bor(f.eq(status,f.c(6)),f.eq(status,f.c(10)))
 for at,value in ((0,int.from_bytes(b"HTORSP03","little")),(8,3),(16,1),(24,0),(32,142),(48,MAGIC),(56,0)):
  good=f.band(good,f.eq(f.get(o,f.c(at)),f.c(value)))
 f.ret(f.select(good,status,f.c(0)));zero(f);return f.finish()
def command():
 f=F(PREFIX+"command",["readbuf","mutbuf","mutbuf","u64","u64"]);r,reply,s,at,outat=f.args
 out=f.call(PREFIX+"admit",s,r,at)
 f.br(f.eq(out,f.c(0)),"failure",[s,reply,outat],"allocate",[r,reply,s,at,outat,out])
 r,reply,s,at,outat,out=f.block("allocate",["readbuf","mutbuf","mutbuf","u64","u64","u64"])
 c=f.call(PREFIX+"context_alloc",s)
 f.br(f.eq(c,f.c(0)),"failure",[s,reply,outat],"initialize",[r,reply,s,at,outat,out,c])
 r,reply,s,at,outat,out,c=f.block("initialize",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64"])
 owner=f.get(s,f.c(80));f.call("memory_fill",s,c,f.c(64),f.c(0));ready=f.call(PREFIX+"context",s,r,at,c)
 f.br(f.eq(ready,f.c(0)),"dispose_error",[s,reply,outat,owner],"execute",[r,reply,s,at,outat,out,c,owner])
 r,reply,s,at,outat,out,c,owner=f.block("execute",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64","u64"])
 seed=f.get(s,c,16);retain=f.call("native_softmin_protocol_word",r,at,f.c(6));status=f.call(PREFIX+"execute",s,c,out,seed,retain)
 eligible=f.call(PREFIX+"error_eligible",s,r,at,outat,c,status)
 f.br(f.eq(eligible,f.c(1)),"semantic_cleanup",[s,reply,outat,c,owner,status],"results",[r,reply,s,at,outat,c,owner,status])
 r,reply,s,at,outat,c,owner,status=f.block("results",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64","u64"])
 count=f.call("native_softmin_protocol_word",r,at,f.c(5));a=f.get(s,c,32);b=f.get(s,c,40);errno=f.get(s,f.c(0))
 bad=f.bor(f.eq(a,f.c(0)),f.band(f.eq(count,f.c(2)),f.eq(b,f.c(0))))
 pristine=f.band(f.eq(status,f.c(0)),f.eq(errno,f.c(0)));incomplete=f.band(pristine,bad)
 f.br(incomplete,"missing",[s,reply,outat,owner],"dispose",[s,reply,outat,owner,status,count,a,b])
 s,reply,outat,c,owner,status=f.block("semantic_cleanup",["mutbuf","mutbuf","u64","u64","u64","u64"])
 cleaned=f.call(PREFIX+"error_dispose",s,c,owner)
 f.br(f.eq(cleaned,f.c(1)),"semantic_reply",[s,reply,outat,status],"failure",[s,reply,outat])
 s,reply,outat,status=f.block("semantic_reply",["mutbuf","mutbuf","u64","u64"])
 end=f.call("native_softmin_protocol_reply",s,reply,outat,f.c(142),f.c(MAGIC),f.c(0))
 f.put(reply,outat,8,status);f.ret(end)
 s,reply,outat,owner=f.block("missing",["mutbuf","mutbuf","u64","u64"]);f.call("terror",s,f.c(9));f.j("dispose_error",s,reply,outat,owner)
 s,reply,outat,owner=f.block("dispose_error",["mutbuf","mutbuf","u64","u64"]);f.call(PREFIX+"dispose",s,owner,f.c(0));f.j("failure",s,reply,outat)
 s,reply,outat,owner,status,count,a,b=f.block("dispose",["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64"])
 ok=f.call(PREFIX+"dispose",s,owner,status)
 f.br(f.eq(ok,f.c(0)),"failure",[s,reply,outat],"payload",[s,reply,outat,count,a,b])
 s,reply,outat,count,a,b=f.block("payload",["mutbuf","mutbuf","u64","u64","u64","u64"]);f.put(reply,outat,32,a)
 f.br(f.eq(count,f.c(2)),"second",[s,reply,outat,count,a,b],"reply",[s,reply,outat,count,a])
 s,reply,outat,count,a,b=f.block("second",["mutbuf","mutbuf","u64","u64","u64","u64"]);f.put(reply,outat,40,b);f.j("reply",s,reply,outat,count,a)
 s,reply,outat,count,a=f.block("reply",["mutbuf","mutbuf","u64","u64","u64"])
 f.ret(f.call("native_softmin_protocol_reply",s,reply,outat,f.c(142),a,f.mul(count,f.c(8))))
 s,reply,outat=f.block("failure",["mutbuf","mutbuf","u64"]);z=f.c(0);f.ret(f.call("native_softmin_protocol_reply",s,reply,outat,f.c(142),z,z));return f.finish()
def owners_derive(raw):
 declaration='fn entry(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf) -> (u32) effects(read,write,trap) external()\n'
 add=declaration+'fn native_targeted_grad_commit_error(q:readbuf,o:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\nfn native_targeted_grad_error_clear_reply(o:mutbuf) -> (u64) effects(read,write,trap) external()\n'
 old='  branch success8 commit(original8,trial8,returned8,rw_execute) refusal(s8,o8,original8,trial8,slots8,pool8,hint_slots8,hint_pool8,status8,rw_execute)\n'
 new='''  semantic_size:u64 = int.cast(returned8) {"mode":"wrap"}
  semantic_status:u64 = call(s8,o8,semantic_size) {"function":"native_targeted_grad_commit_error"}
  semantic_zero:u64 = const() {"value":0}
  semantic_selected:bool = compare.ne(semantic_status,semantic_zero)
  branch semantic_selected semantic_header(o8,original8,trial8,semantic_status,rw_execute) ordinary_status(s8,o8,original8,trial8,slots8,pool8,hint_slots8,hint_pool8,status8,returned8,success8,rw_execute)
block ordinary_status(os:readbuf,oo:mutbuf,old:buffer,next:buffer,sl:u64,po:u64,hs:u64,hp:u64,er:u64,n:u32,ok:bool,rw_ordinary:mutbuf)
  branch ok commit(old,next,n,rw_ordinary) refusal(os,oo,old,next,sl,po,hs,hp,er,rw_ordinary)
block semantic_header(so:mutbuf,sold:buffer,snext:buffer,se:u64,rw_semantic:mutbuf)
  semantic_loan:mutbuf = borrow.mut(snext)
  semantic_header_status:u64 = call(semantic_loan) {"function":"state_header"}
  _ = loan.end(semantic_loan)
  semantic_header_zero:u64 = const() {"value":0}
  semantic_clean:bool = compare.eq(semantic_header_status,semantic_header_zero)
  branch semantic_clean semantic_commit(so,sold,snext,se,rw_semantic) failed(so,sold,snext,semantic_header_status,rw_semantic)
block semantic_commit(co:mutbuf,cold:buffer,cnext:buffer,ce:u64,rw_semantic_commit:mutbuf)
  semantic_error_size:u64 = call(co,ce) {"function":"reply_error"}
  semantic_error_result:u32 = int.cast(semantic_error_size) {"mode":"wrap"}
  _ = owner.drop(cold)
  ret(cnext,semantic_error_result)
'''
 entry_call='  returned8:u32 = call(s8,o8,m8,rw_execute) {"function":"entry"}\n'
 cleared='  semantic_clear:u64 = call(o8) {"function":"native_targeted_grad_error_clear_reply"}\n'+entry_call
 edits=[(declaration,add,1),(entry_call,cleared,1),(old,new,1)]
 return derive(raw,edits),edits
def audit_owner_functions(parsed):
 """Complete per-function SSA, scope, edge, multi-result and call-ABI validation."""
 signatures={n:tuple(tuple(x.decode()for x in part)for part in sig)for n,sig in parsed["signatures"].items()}
 records=[]
 for name,raw in parsed["definitions"].items():
  lines=raw.decode().splitlines();blocks={};entries=[];active=None
  for line in lines[1:-1]:
   b=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
   if b:
    label,args=b.groups();need(label not in blocks,"unique owner block")
    params=[]if not args else[tuple(x.split(":"))for x in args.split(",")]
    need(all(len(x)==2 for x in params)and len(params)<=16,"complete owner block parameters")
    blocks[label]=params;entries.append((label,params,[]));active=entries[-1][2]
   else:need(active is not None,"no orphan owners instruction");active.append(line)
  header=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0])
  need(header is not None and header[1]==name and header[5]in blocks,"complete owner header")
  need(tuple(t for _,t in blocks[header[5]])==signatures[name][0],"entry parameter types")
  globals_seen=set();instructions=0;calls=0;edges=0
  for label,params,body in entries:
   local={}
   for v,t in params:
    need(v not in globals_seen,"global owner SSA parameter unique");globals_seen.add(v);local[v]=t
   terminal=False
   def values(text):
    xs=[]if not text else text.split(",")
    need(all(re.fullmatch(r"\w+",x)and x in local for x in xs),"owner value in actual block scope")
    return xs,[local[x]for x in xs]
   def edge(target,args):
    nonlocal edges
    need(target in blocks,"defined owner branch target");xs,types=values(args)
    need(types==[t for _,t in blocks[target]],"owner branch exact argument types");edges+=1
   for line in body:
    need(not terminal,"no instruction after terminal")
    m=re.fullmatch(r"  (.+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
    if m:
     destination,op,args,attr=m.groups();xs,types=values(args);attrs=json.loads(attr)if attr else{}
     dest=[]if destination=="_"else[tuple(x.split(":"))for x in destination.split(",")]
     need(all(len(x)==2 and re.fullmatch(r"\w+",x[0])for x in dest),"complete owners result binding")
     declared=[x[1]for x in dest]
     if op=="call":
      need(set(attrs)=={"function"}and attrs["function"]in signatures,"exact owner call target")
      ins,outs,_=signatures[attrs["function"]];need(types==list(ins),"complete owner call argument types")
      mutable=[v for v,t in zip(xs,types)if t in("mutbuf","buffer")];need(len(set(mutable))==len(mutable),"no repeated mutable owner call operand")
      expected=list(outs);calls+=1
     elif op=="const":
      need(not xs and set(attrs)=={"value"}and len(declared)==1 and declared[0]in("u64","u32","usize","bool"),"owner constant")
      need(type(attrs["value"])is int and 0<=attrs["value"]<(1<<(32 if declared[0]=="u32"else 64)),"bounded owner integer constant");expected=declared
     elif op=="int.cast":
      need(len(types)==1 and types[0]in("u32","u64","usize")and len(declared)==1 and declared[0]in("u32","u64","usize")and attrs=={"mode":"wrap"},"owner exact cast");expected=declared
     elif op=="buffer.len":need(len(types)==1 and types[0]in("buffer","readbuf","mutbuf")and not attrs,"owner buffer length");expected=["usize"]
     elif op=="buffer.try_new":need(types==["usize"]and not attrs,"owner allocator operands");expected=["buffer","bool"]
     elif op in("borrow.read","borrow.mut"):need(types==["buffer"]and not attrs,"owner borrow operand");expected=["readbuf"if op=="borrow.read"else"mutbuf"]
     elif op=="loan.end":need(len(types)==1 and types[0]in("readbuf","mutbuf")and not attrs,"owner loan end");expected=[]
     elif op=="owner.drop":need(types==["buffer"]and not attrs,"owner drop");expected=[]
     elif op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"):
      need(len(types)==2 and types[0]==types[1]and types[0]in("u64","u32","usize","bool")and not attrs,"owner comparison");expected=["bool"]
     elif op in("bool.and","bool.or"):need(types==["bool","bool"]and not attrs,"owner boolean");expected=["bool"]
     elif op=="select":need(len(types)==3 and types[0]=="bool"and types[1]==types[2]and not attrs,"owner select");expected=[types[1]]
     else:raise ValueError("unlisted complete owner opcode "+op)
     need(declared==expected,"complete owner multi-result types")
     for v,t in dest:
      need(v not in globals_seen,"global owner SSA result unique");globals_seen.add(v);local[v]=t
     instructions+=1;continue
    branch=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
    jump=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line)
    ret=re.fullmatch(r"  ret\(([^)]*)\)",line)
    if branch:
     condition,yes,ya,no,na=branch.groups();need(local.get(condition)=="bool","owner branch boolean");edge(yes,ya);edge(no,na)
    elif jump:edge(jump[1],jump[2])
    elif ret:
     _,types=values(ret[1]);need(types==list(signatures[name][1]),"owner complete return types")
    else:raise ValueError("unparsed complete owner line "+line)
    terminal=True
   need(terminal,"complete owners block terminal")
  records.append(dict(name=name,bytes=len(raw),sha256=sha(raw),blocks=len(entries),instructions=instructions,calls=calls,edges=edges,SSA_values=len(globals_seen)))
 return records
def full_inverse(raw,derivation):
 original=read(derivation["parent_path"],derivation["parent_sha256"])
 added=derivation.get("added_functions",[])
 suffix=b"".join(read(row["path"],row["sha256"])for row in added)
 need(not suffix or raw.endswith(suffix),"whole helper suffix")
 result=raw[:-len(suffix)]if suffix else raw
 for row in reversed(derivation["changed_functions"]):
  before=read(row["before"]["path"],row["before"]["sha256"]);after=read(row["after"]["path"],row["after"]["sha256"])
  need(result.count(after)==1,"whole inverse exact changed body");result=result.replace(after,before,1)
 need(result==original,"whole actual parent inverse")
 return original
def main():
 global F
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated Python3.12")
 O.mkdir(parents=True,exist_ok=False);write("generator.py",read(Path(__file__).resolve()))
 build=module(T/"build.py",BUILD,"execution_error_original_build")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py",ALPHA,"execution_error_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py",PROVIDER,"execution_error_original_signatures")
 builder=module(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py",BUILDER,"execution_error_original_hia_builder");F=builder.F
 write("origins/complete-hia-builder.py",read(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py",BUILDER))
 parent=read(P/"aggregate.hepta",PARENT);parsed_parent=build.parse_source(parent);defs=parsed_parent["definitions"]
 need(parsed_parent["functions"]==1265 and parsed_parent["blocks"]==16899,"exact frozen1265 source")
 lineage=json.loads(read(P/"whole-source-derivation.json","cd2c7e4b713b6c0355355563e14c3e32c862b5a73c90f7ff51c628f85c22c075"))
 single=full_inverse(parent,lineage)
 need(sha(single)=="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b","full intermediate-to-single-Owner inverse")
 single_path=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
 single_d=json.loads(read(single_path/"whole-source-derivation.json","149c95c59cc4d1274662c9d7a594bdda2eb2f46ff0acfda347cdfc370742ed21"))
 normalized=full_inverse(single,single_d)
 need(sha(normalized)=="65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856","whole single-Owner-to-normalized inverse")
 np=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
 nd=json.loads(read(np/"whole-source-derivation.json","309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b"))
 restored=bytearray();cursor=0
 for row in nd["changed_interfunction_gaps"]:
  at=row["normalized_offset"];gap=bytes.fromhex(row["hex"]);need(cursor<=at<=len(normalized)and gap==b"\n"*row["bytes"],"all30 exact LF gaps")
  restored.extend(normalized[cursor:at]);restored.extend(gap);cursor=at
 restored.extend(normalized[cursor:])
 need(bytes(restored)==read(np/"complete-parent.hepta","591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"),"whole actual591b inverse")
 replacements={PREFIX+"context_alloc":context_alloc(),PREFIX+"check_node":check_node(),PREFIX+"release_saved":release_saved(),PREFIX+"command":command()}
 added={PREFIX+"error_single_request":single_request(),PREFIX+"error_eligible":eligible(),PREFIX+"error_dispose":dispose_error_results(),PREFIX+"error_clear_reply":clear_reply(),PREFIX+"commit_error":commit_error()}
 need(set(replacements)==CHANGED and set(added)==ADDED and set(added).isdisjoint(defs),"four changed/five added complete functions")
 # The ordinary branch is generated from the entire old builder, with the already-proven parent changes.
 builder_text=read(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py",BUILDER).decode()
 start=builder_text.index("def targeted_command():\n");end=builder_text.index("\ndef dispatcher",start)
 ordinary=builder_text[start:end]
 ordinary=ordinary.replace('c=f.call("alloc",s,f.c(64))','f.c(64);c=f.call("native_targeted_grad_context_alloc",s)')
 ordinary=ordinary.replace('f.call("native_targeted_grad_execute",s,s,c,out,seed,retain)','f.call("native_targeted_grad_execute",s,c,out,seed,retain)')
 namespace=dict(F=F);exec(compile(ordinary,"complete-parent-command-builder","exec"),namespace)
 need(namespace["targeted_command"]()==defs[PREFIX+"command"],"entire original command body reconstructed, including all successful/error reply paths")
 candidate=parent
 for n in sorted(replacements):
  need(candidate.count(defs[n])==1,"unique entire replacement");candidate=candidate.replace(defs[n],replacements[n],1)
 suffix=b"".join(added[n]for n in sorted(added));candidate+=suffix
 parsed=build.parse_source(candidate);newdefs=parsed["definitions"]
 need(parsed["functions"]==1270 and set(newdefs)==set(defs)|ADDED,"exact complete fixed parser/function set")
 need({n for n in defs if defs[n]!=newdefs[n]}==CHANGED,"all other1261 whole bodies unchanged")
 inverse=candidate[:-len(suffix)]
 for n in sorted(replacements,reverse=True):need(inverse.count(replacements[n])==1,"whole replacement inverse");inverse=inverse.replace(replacements[n],defs[n],1)
 need(inverse==parent,"complete frozen7de source inverse")
 support={};sigs=provider.signatures(newdefs,support)
 for p,body in support.items():need(read(p,sha(body))==body,"all original external ABI support")
 audits=[]
 for n,body in newdefs.items():
  alpha.audit(body,sigs,True);item=alpha.parse(body,sigs)
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(item["blocks"]),maximum_block_parameters=max(len(b["parameters"])for b in item["blocks"])))
 for n in CHANGED|ADDED:need(sigs[n][0].count("mutbuf")== (2 if n==PREFIX+"command"else 1 if n!=PREFIX+"error_single_request"else 0),"no duplicate same-Owner mutable ABI")
 oldowners=read(T/"source/units/owners.hepta",OWNERS);owners,owners_edits=owners_derive(oldowners)
 op=build.parse_source(oldowners,unit=True);np_owners=build.parse_source(owners,unit=True)
 need({n for n in op["definitions"]if op["definitions"][n]!=np_owners["definitions"][n]}=={"step_impl"} and set(op["definitions"])==set(np_owners["definitions"]),"only complete step_impl body changed in owners")
 need(set(np_owners["imports"])==set(op["imports"])|{PREFIX+"commit_error",PREFIX+"error_clear_reply"},"exact two new owners imports")
 original_owner_audits=audit_owner_functions(op);new_owner_audits=audit_owner_functions(np_owners)
 need(len(original_owner_audits)==len(new_owner_audits)==len(op["definitions"]),"all original and new complete owners functions separately audited")
 build_raw=read(T/"build.py",BUILD);build_edits=[
  ('ROOT = Path(__file__).resolve().parents[2]\n','ROOT = Path('+repr(str(R))+')\n',1),
  ('"owners": "'+OWNERS+'"','"owners": "'+sha(owners)+'"',1)]
 derived_build=derive(build_raw,build_edits);partition=read(T/"partition.py",PARTITION)
 write("aggregate.hepta",candidate);write("complete-parent.hepta",parent)
 changed_rows=[]
 for n in sorted(CHANGED):changed_rows.append(dict(name=n,before=write("before/"+n+".hepta",defs[n]),after=write("after/"+n+".hepta",replacements[n]),whole_body_inverse=True))
 added_rows=[dict(name=n,**write("added/"+n+".hepta",added[n]))for n in sorted(ADDED)]
 owner_before=write("origins/complete-original-owners.hepta",oldowners);owner_after=write("owners.hepta",owners)
 owner_step_before=write("origins/complete-original-step_impl.hepta",op["definitions"]["step_impl"])
 owner_step_after=write("step_impl.hepta",np_owners["definitions"]["step_impl"])
 build_before=write("origins/complete-original-build.py",build_raw);build_after=write("build.py",derived_build)
 partition_file=write("partition.py",partition)
 support_d=save("complete-support-and-build-derivation.json",dict(schema="heptatorch.targeted-grad.saved-exception.complete-support-inverse.v1",files=[
  dict(role="owners",before=owner_before,after=owner_after,edits=[dict(before=a,after=b,count=c)for a,b,c in owners_edits]),
  dict(role="build",before=build_before,after=build_after,edits=[dict(before=a,after=b,count=c)for a,b,c in build_edits])],
  entire_original_bytes_restored=True,changed_owners_functions=["step_impl"],all_other_owner_functions_byte_identical=True,original_step=owner_step_before,new_step=owner_step_after,partition=partition_file,original_partition_byte_identical=True,global_original_support_and_build_unmodified=True,original_limits=build.LIMITS))
 critical=["native_targeted_grad_execute","native_targeted_grad_apply","native_targeted_grad_capture","partial_check_node","release_backward_saved","release_backward_saved_body","gradient_clear_marks","release_backward_scratch","retained_release_reservations","native_targeted_grad_dispose","entry","frame_valid","state_header","reply_error","drop_tensor","hold_release"]
 for n in critical:need(newdefs[n]==defs[n],"whole critical original body unchanged "+n)
 contract=save("execution-error-contract.json",dict(schema="heptatorch.targeted-grad.saved-exception-poststate.v1",source_sha256=sha(candidate),parent_sha256=PARENT,functions=1270,whole_reference_cases=250,whole_reference_rounds=1000,retained_intermediate_rounds_unsupported=200,
  admission=dict(single_complete_request_bytes=96,command_count=1,command=142,input_record_offset=32,output_record_offset=32,target_count=[1,2],retain_graph=0,flags=0,public_gradient_accumulation=False),
  private_context=dict(bytes="64 + 24 * state.next_descriptor_id",capacity_offset=64,saved_exception_offset=72,successful_saved_consumption_offset=80,markers_explicitly_initialized_zero=True,descriptor_cell_zero_not_a_real_node=True),
  consumption_evidence=dict(route=2,original_release_backward_saved_result=1,errno=0,old_saved_freed=0,new_saved_freed=1,at_least_one_actual_saved_token_offsets=[280,288,296]),
  error_evidence=dict(route=2,original_partial_check_node_return=0,original_actual_errno=[6,10],executor_return_equals_actual_saved_errno=True,executor_all_scratch_cleanup_succeeded=True),
  failure_public_results=dict(slots=[32,40],release_each_nonzero_slot_once=True,duplicate_handles_counted_per_slot=True,uses_actual_drop_tensor_not_graph_node_release=True,context_hold_released_only_after_result_slots=True),
  post_cleanup=dict(original_entry_success_cleanup_required=True,original_state_header_must_return_zero_before_commit=True,original_reply_error_return_bytes=32,old_error_response_bytes_unchanged=True),
  private_reply=dict(marker_cleared_before_every_entry_attempt_including_retry=True,clear_requires_output_capacity_at_least=64,cleared_record_offsets=[32,40,48,56],returned_bytes=64,header_version=3,completed=1,header_status=0,record_command=142,record_status=[6,10],record_value=MAGIC,payload_bytes=0,never_published_to_user=True),
  other_errors_whole_transaction_rollback=True,resource_retry_and_budget_unchanged=True,multi_command_packet_whole_rollback=True,mathematics_and_reference_unchanged=True,original_global_build_and_support_unmodified=True,native_execution_performed=False,whole800_seal=False))
 derivation=save("whole-source-derivation.json",dict(schema="heptatorch.targeted-grad.saved-exception.complete-source-inverse.v1",parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=sha(candidate),source_bytes=len(candidate),functions=1270,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=changed_rows,added_functions=added_rows,unchanged_complete_functions=1261,complete_parent_inverse=True,complete_ancestor591b_inverse=True,support_derivation=support_d,execution_error_contract=contract,original_parser_sha256=BUILD,original_alpha_sha256=ALPHA,original_signature_provider_sha256=PROVIDER,original_limits=build.LIMITS,native_executed=False,model_result_transferred=False))
 audit=save("all-function-ssa.json",dict(status="PASS_COMPLETE1270_ORIGINAL_PARSER_GLOBAL_SSA_ABI",source_sha256=sha(candidate),functions=1270,audits=audits,actual_owners_complete_multivalue_SSA_and_ABI=new_owner_audits,original_owners_complete_multivalue_SSA_and_ABI=original_owner_audits))
 # Independently derived support admission; no monkeypatch of the global builder.
 actual_build=module(O/"build.py",sha(derived_build),"execution_error_explicit_build")
 actual_partition=module(O/"partition.py",PARTITION,"execution_error_explicit_partition")
 need(actual_build.LIMITS==build.LIMITS and actual_build.COMPILER==build.COMPILER and actual_build.LINKER==build.LINKER and actual_build.SUPPORT=={**build.SUPPORT,"owners":sha(owners)},"only exact independent owner support pin changed")
 rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"])
 units=actual_partition.partition(candidate,rng,owners,"targeted_saved_error1270")
 source_root=O/"partition";source_root.mkdir();(source_root/"units").mkdir()
 write("partition/runtime.hepta",candidate)
 for name,body in units:write("partition/units/"+name+".hepta",body)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-saved-exception1270-independent-support",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[dict(name=n,path="units/"+n+".hepta",sha256=sha(b))for n,b in units])
 manifest_file=save("partition/manifest.json",manifest)
 allraw,validated,summary=actual_build.check_sources(manifest,source_root,read)
 need(allraw==candidate and len(validated)==len(units),"every exact physical unit/source/import/support checked")
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all source inputs unchanged")
 inventory=save("input-inventory.json",[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(WATCH.items(),key=lambda x:str(x[0]))])
 report=dict(status="PASS_TARGETED_SAVED_EXCEPTION_COMPLETE_SOURCE_INVERSES_PARSER_SSA_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),parent_sha256=PARENT,functions=1270,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),unchanged_complete_functions=1261,owners_sha256=sha(owners),original_owners_sha256=OWNERS,build_sha256=sha(derived_build),original_build_sha256=BUILD,partition_sha256=PARTITION,physical_units=len(validated),complete_parent_inverse=True,complete_ancestor591b_inverse=True,all_inputs_unchanged=True,whole_source_derivation=derivation,support_and_build_derivation=support_d,execution_error_contract=contract,all_function_ssa=audit,input_inventory=inventory,partition_manifest=manifest_file,partition_summary=summary,original_limits=build.LIMITS,maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),compiler_executed=False,model_executed=False,native_executed=False,cold_started=False,whole800_source_seal=False)
 save("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists()and not (O/"failure.json").exists():save("failure.json",dict(status="FAIL_TARGETED_SAVED_EXCEPTION_SOURCE_PREPARATION",type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),parent_sha256=PARENT,compiler_executed=False,native_executed=False))
  raise
