#!/usr/bin/env python3
"""Draft: explicit single-invocation source input DAG, with no cached source-proof result."""
import ast,hashlib,inspect,json,stat,time,types
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("explicit source-input DAG: "+message)
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
class Transaction:
 def __init__(self,manifest,expected,bind):
  self.path=Path(manifest);raw=self.path.read_bytes();need(sha(raw)==expected,"whole explicit manifest")
  self.spec=json.loads(raw);need(self.spec["schema"]=="heptatorch.logsoftmax1257.explicit-input-function-sharing-draft.v1" and self.spec["whole_source_verifications_memoized"] is False and self.spec["cross_process_cache"] is False,"declared no source-proof or cross-process cache")
  self.bind=bind;self.snapshots={};self.active=set();self.derivations={};self.code_cache={};self.physical={};self.metadata={};self.reuses=0;self.executions=[];self.source_executions=0;self.closed=False
 def read(self,path):
  p=Path(path);need(str(p) in self.spec["physical_inputs"],"unknown physical input: "+str(p));row=self.spec["physical_inputs"][str(p)]
  a=p.lstat();need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and not p.is_symlink(),"canonical regular actual input")
  raw=p.read_bytes();z=p.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
  need(key(a)==key(z) and len(raw)==row["bytes"] and sha(raw)==row["sha256"] and stat.S_IMODE(z.st_mode)==row["mode"],"complete unchanged physical input: "+str(p))
  identity=tuple(str(v)for v in key(z))
  need(str(p) not in self.metadata or self.metadata[str(p)]==identity,"device/inode/mode/link-count/size/mtime/ctime unchanged across the complete input transaction")
  self.metadata[str(p)]=identity
  need(self.bind(p,row["sha256"])==raw,"actual binder read equals complete input");self.physical[str(p)]=dict(row)
  return raw
 def identify(self,fn):
  need(isinstance(fn,types.FunctionType) and fn.__closure__ is None,"original top-level Python checker")
  ps=fn.__code__.co_filename;name=fn.__name__;need(ps in self.spec["modules"],"unknown original source module "+ps)
  row=self.spec["modules"][ps];need(name in row["functions"] and fn.__globals__.get("__file__")==ps,"unknown original function or namespace")
  raw=self.read(Path(ps));need(sha(raw)==row["sha256"],"entire original pinned module")
  key=(ps,sha(raw))
  if key not in self.code_cache:
   code=compile(raw,ps,"exec",dont_inherit=True,optimize=0)
   self.code_cache[key]={c.co_name:c for c in code.co_consts if isinstance(c,types.CodeType)}
  expected=self.code_cache[key].get(name)
  need(expected is not None and expected==fn.__code__ and expected.co_firstlineno==fn.__code__.co_firstlineno and expected.co_filename==ps,"actual complete original function code")
  return ps,name,raw,row
 def derive(self,fn,ps,name,raw,row):
  tree=ast.parse(raw,filename=ps);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name]
  need(len(nodes)==1 and not nodes[0].decorator_list,"one undecorated complete original function");node=nodes[0]
  lines=raw.splitlines(keepends=True);starts=[];off=0
  for line in lines:starts.append(off);off+=len(line)
  begin=starts[node.lineno-1];end=sum(len(x)for x in lines[:node.end_lineno])
  original=raw[begin:end];edits=[]
  for call in ast.walk(node):
   if not isinstance(call,ast.Call):continue
   f=call.func;target=(isinstance(f,ast.Name)and f.id in ("verify_inputs","verify_source"))or(isinstance(f,ast.Attribute)and f.attr in ("verify_inputs","verify_source"))
   special=ps.endswith("/integrated_activation1217_common_inputs_v2/project.py") and name=="verify_inputs" and isinstance(f,ast.Attribute)and isinstance(f.value,ast.Name)and f.value.id=="graph"and f.attr=="collect"
   if not(target or special):continue
   a=starts[call.lineno-1]+call.col_offset-begin;b=starts[call.end_lineno-1]+call.end_col_offset-begin
   fe=starts[f.end_lineno-1]+f.end_col_offset-begin
   before=original[a:b];callee=original[a:fe];tail=original[fe:b];need(tail.startswith(b"(")and tail.endswith(b")"),"explicit original call shape")
   args=tail[1:-1];after=b"__source_input_transaction.call("+callee+(b","+args if args.strip()else b"")+b")"
   edits.append(dict(start=a,end=b,before=before.decode(),after=after.decode()))
  edits.sort(key=lambda e:e["start"]);need(all(a["end"]<=b["start"]for a,b in zip(edits,edits[1:])),"nonoverlapping explicit call substitutions")
  changed=original
  for e in reversed(edits):
   need(changed[e["start"]:e["end"]]==e["before"].encode(),"original exact call bytes")
   changed=changed[:e["start"]]+e["after"].encode()+changed[e["end"]:]
  restored=changed;delta=0;forward=[]
  for e in edits:
   a=e["start"]+delta;b=a+len(e["after"].encode());forward.append((a,b,e));delta+=len(e["after"].encode())-len(e["before"].encode())
  for a,b,e in reversed(forward):
   need(restored[a:b]==e["after"].encode(),"exact inverse call bytes")
   restored=restored[:a]+e["before"].encode()+restored[b:]
  need(restored==original and raw[:begin]+restored+raw[end:]==raw,"complete function and whole-module byte inverse")
  env=dict(fn.__globals__);need("__source_input_transaction"not in env,"explicit separate callback namespace")
  env["__source_input_transaction"]=self
  exec(compile(b"\n"*(node.lineno-1)+changed,ps,"exec",dont_inherit=True,optimize=0),env)
  actual=env[name];need(actual.__defaults__==fn.__defaults__ and actual.__kwdefaults__==fn.__kwdefaults__ and actual.__globals__ is not fn.__globals__,"all defaults and original namespace preserved")
  key=ps+"::"+name
  record=dict(path=ps,function=name,original_module_sha256=sha(raw),original_function_sha256=sha(original),derived_function_sha256=sha(changed),derived_whole_module_sha256=sha(raw[:begin]+changed+raw[end:]),complete_inverse=True,edits=edits)
  need(key not in self.derivations or self.derivations[key]==record,"one complete derivation per original function");self.derivations[key]=record
  return actual
 def arguments(self,fn,args,kwargs):
  bound=inspect.signature(fn).bind(*args,**kwargs);bound.apply_defaults();result=[]
  for key,value in bound.arguments.items():
   need(key=="repository","only original repository arguments may share an input result")
   if value is None:result.append((key,"none",None))
   else:need(type(value)is type(Path("/")),"exact original Path repository argument");result.append((key,"path",str(value)))
  return tuple(result)
 def check_snapshot(self,value,seal):
  need(type(value)is dict and value and sha(encode([dict(path=str(p),bytes=len(raw),sha256=sha(raw))for p,raw in sorted(value.items(),key=lambda x:str(x[0]))]))==seal,"complete unchanged input-map identity")
  for p,raw in value.items():
   need(type(p)is type(Path("/"))and type(raw)is bytes,"original Path to whole bytes map")
   need(self.read(p)==raw,"every actual reused physical input reread in full")
 def call(self,fn,*args,**kwargs):
  need(not self.closed,"transaction is not reusable after close")
  ps,name,raw,row=self.identify(fn)
  cache_key=(ps,row["sha256"],name,self.arguments(fn,args,kwargs))if name=="verify_inputs"else None
  if cache_key is not None and cache_key in self.snapshots:
   value,seal=self.snapshots[cache_key];self.check_snapshot(value,seal);self.reuses+=1;return dict(value)
  identity=(ps,name,cache_key);need(identity not in self.active,"no recursive source/input cycle");self.active.add(identity)
  if name=="verify_source":self.source_executions+=1
  original_code=fn.__code__;original_defaults=fn.__defaults__;original_globals=fn.__globals__
  start=time.monotonic()
  try:
   actual=self.derive(fn,ps,name,raw,row);value=actual(*args,**kwargs)
   need(fn.__code__ is original_code and fn.__defaults__ is original_defaults and fn.__globals__ is original_globals,"original callable object unchanged")
   if cache_key is not None:
    need(type(value)is dict and value and all(type(p)is type(Path("/"))and type(b)is bytes for p,b in value.items()),"whole actual input result")
    copied=dict(value);seal=sha(encode([dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(copied.items(),key=lambda x:str(x[0]))]))
    self.check_snapshot(copied,seal);self.snapshots[cache_key]=(copied,seal);value=dict(copied)
   self.executions.append(dict(path=ps,function=name,seconds=time.monotonic()-start,whole_function_executed=True,input_result_shared=cache_key is not None))
   return value
  finally:self.active.remove(identity)
 def finish(self):
  need(not self.closed and not self.active,"complete non-running invocation")
  for value,seal in self.snapshots.values():self.check_snapshot(value,seal)
  for p in list(self.physical):self.read(p)
  self.closed=True
  return self.report()
 def report(self):
  return dict(schema="heptatorch.explicit-input-transaction-diagnostic.v1",complete_original_functions=self.executions,input_nodes_executed=len(self.snapshots),input_map_full_byte_reread_reuses=self.reuses,source_verifications_actually_executed=self.source_executions,complete_derivations=list(self.derivations.values()),captured_physical_inputs=self.physical,full_transaction_file_identity=self.metadata,source_proof_cache_used=False,cross_profile_cache_used=False,original_module_or_function_modified=False,closed=self.closed,native_executed=False,qualification_granted=False)
