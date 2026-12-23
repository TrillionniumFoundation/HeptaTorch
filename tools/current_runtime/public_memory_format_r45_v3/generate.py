#!/usr/bin/env python3
"""Add the exact original public backward exception boundary to the frozen fourteen-module client."""
import argparse,ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
BEFORE_INDEX={"bytes":1786,"sha256":"6e7cf0017e682601a8bf67e225d53504086a9d0a2ee5b85399033759c7a251da"}
DONOR_INDEX={"bytes":1649,"sha256":"749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
APPLY_PIN={"bytes":6408,"sha256":"45bf50cab53dddbb3e8999253dfb42e92eb181b94e3d5c06dd8b228248560bfd"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def physical(p):
 s=p.stat();return{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole written readback");return pin(b)
def top(b,name):
 a=[n for n in ast.parse(b).body if getattr(n,"name",None)==name];need(len(a)==1,"one declaration");return a[0]
def method(b,cls,name):
 a=[n for n in top(b,cls).body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(a)==1,"one method");return a[0]
def span(b,n):
 start=min([n.lineno]+[d.lineno for d in getattr(n,"decorator_list",[])]);return b"".join(b.splitlines(keepends=True)[start-1:n.end_lineno])
def functions(b):
 d={}
 for n in ast.parse(b).body:
  if isinstance(n,ast.FunctionDef):d[n.name]=span(b,n)
  elif isinstance(n,ast.ClassDef):
   for x in n.body:
    if isinstance(x,ast.FunctionDef):d[n.name+"."+x.name]=span(b,x)
 return d
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"-I -S -B")
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in("basis","donor","apply_source","package","output","reverse_output"):p.add_argument("--"+n.replace("_","-"),type=Path,required=True)
 a=p.parse_args();accepted={}
 for p in vars(a).values():
  need(p.is_absolute(),"absolute paths")
  for q in(p,*p.parents):need(not q.is_symlink(),"no symlink")
 need(all(not p.exists()and p.parent.is_dir()for p in(a.package,a.output,a.reverse_output)),"fresh outputs")
 def read(p):
  s=physical(p);need(int(s["st_nlink"])==1,"single-link source");b=p.read_bytes();need(s==physical(p),"stable source");accepted[str(p)]={**pin(b),"physical":s};return b
 basis={p.name:read(p)for p in sorted(a.basis.iterdir())if p.is_file()};donor={p.name:read(p)for p in sorted(a.donor.iterdir())if p.is_file()}
 need(set(basis)=={p.name for p in a.basis.iterdir()}and len(basis)==14,"complete14")
 need(set(donor)=={p.name for p in a.donor.iterdir()}and len(donor)==13,"complete13")
 bi={n:pin(b)for n,b in basis.items()};di={n:pin(b)for n,b in donor.items()};need(pin(enc(bi))==BEFORE_INDEX and pin(enc(di))==DONOR_INDEX,"fixed clients")
 apply=read(a.apply_source);need(pin(apply)==APPLY_PIN,"unchanged exact applier")
 before=basis["_tensor.py"];d=donor["_tensor.py"];after=before;edits=[]
 def edit(old,new,why):
  nonlocal after
  need(after.count(old)==1,"unique source edit");after=after.replace(old,new,1);edits.append({"operation":"replace","before":old.decode(),"after":new.decode(),"description":why})
 old_backward=span(before,method(before,"Tensor","backward"))
 donor_backward=span(d,method(d,"Tensor","backward"))
 handlers=[n for n in ast.walk(method(d,"Tensor","backward"))if isinstance(n,ast.ExceptHandler)and isinstance(n.type,ast.Name)and n.type.id=="NativeError"and n.name=="error"and any(isinstance(x,ast.Raise)and isinstance(x.exc,ast.Call)and isinstance(x.exc.func,ast.Name)and x.exc.func.id=="RuntimeError"for x in ast.walk(n))]
 need(len(handlers)==1,"one exact donor public error boundary")
 donor_handler=span(d,handlers[0])
 partial=b"if partial or error.status == 6:";ordinary=b"if error.status == 6:"
 need(donor_handler.count(partial)==1,"single partial flag predicate")
 handler=donor_handler.replace(partial,ordinary,1)
 need(handler.replace(ordinary,partial,1)==donor_handler,"entire original handler inverse")
 old_handlers=[n for n in ast.walk(method(before,"Tensor","backward"))if isinstance(n,ast.ExceptHandler)and isinstance(n.type,ast.Name)and n.type.id=="NativeError"and n.name is None]
 need(len(old_handlers)==1,"one original public rethrow")
 old_handler=span(before,old_handlers[0])
 need(old_backward.count(old_handler)==1,"whole original handler")
 new_backward=old_backward.replace(old_handler,handler,1)
 edit(old_backward,new_backward,"exact donor ordinary opcode57 error boundary; partial flag removed because current client has no partial58 path")
 old_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(old_backward.decode().lstrip()))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="command"]
 new_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(new_backward.decode().lstrip()))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="command"]
 need(old_calls==new_calls and len(old_calls)==1,"identical existing opcode57 call")
 need(b"58 if"not in new_backward and b"_requires_partial_backward"not in new_backward,"no partial behavior")
 ast.parse(after);oldf,newf=functions(before),functions(after)
 need(set(newf)==set(oldf),"no added function")
 need({n for n in oldf if oldf[n]!=newf[n]}=={"Tensor.backward"},"only existing backward changed")
 inverse=after
 for e in reversed(edits):
  x,y=e["before"].encode(),e["after"].encode();need(inverse.count(y)==1,"unique inverse");inverse=inverse.replace(y,x,1)
 need(inverse==before,"whole source module inverse")
 need(oldf["TensorSession._take_gradient_layout_warning"]==newf["TensorSession._take_gradient_layout_warning"],"exact v2 warning reader unchanged")
 status_path=a.basis.parents[1]/"public-memory-format-error-status-audit-r45-v1/report.json"
 status_raw=read(status_path)
 need(pin(status_raw)=={"bytes":189078,"sha256":"1bf80f8b563d24515b546d0fc2870825338e0a3445d67514881fffdfb7aff660"},"fixed complete original failure evidence")
 audit=json.loads(status_raw)
 need(audit["all_inputs_unchanged"]and audit["all_original_raw_events_verified"]and len(audit["backward_refusals"])==30 and all(x["error"]["status"]==6 for x in audit["backward_refusals"]),"actual thirty status6 refusals")
 cur=dict(basis);cur["_tensor.py"]=after;ai={n:pin(b)for n,b in cur.items()};a.package.mkdir(mode=0o700);files={}
 for name,b in[("before/_tensor.py",before),("after/_tensor.py",after),("donor/_tensor.py",d),("before-index.json",enc(bi)),("after-index.json",enc(ai)),("donor-index.json",enc(di)),("apply.py",apply),("generate.py",Path(__file__).read_bytes()),("donor-backward.py",donor_backward),("donor-error-handler.py",donor_handler),("ordinary-error-handler.py",handler)]:files[name]=put(a.package/name,b)
 transform={"schema":"heptatorch.public-backward-error.exact-closure.r45.v1","status":"PASS_SOURCE_ONLY","changed_modules":["_tensor.py"],"edits":{"_tensor.py":edits},"whole_module_inverse":True,"ordinary_handler_derivation":{"before":donor_handler.decode(),"after":handler.decode(),"single_condition_before":partial.decode(),"single_condition_after":ordinary.decode(),"complete_inverse":True},"original_native_opcode57_call_ast_unchanged":True,"no_partial58_behavior_imported":True}
 files["TRANSFORM.json"]=put(a.package/"TRANSFORM.json",transform)
 distribution={"status":"PASS_ORIGINAL_30_REFUSALS_STATUS6","original_complete_audit":{**pin(status_raw),"path":str(status_path)},"original_audit_inputs":audit["inputs"],"actual_backward_refusals":30,"actual_status_distribution":{"6":30},"all_original_raw_events_verified":True,"all_inputs_unchanged":True,"all_original_failures_preserved":True,"original_34_comparison":{"passed":4,"failed":30,"only_difference":"semantic.backward_after.type NativeError versus RuntimeError"}}
 files["FILL34_STATUS_DISTRIBUTION.json"]=put(a.package/"FILL34_STATUS_DISTRIBUTION.json",distribution)
 closure={"status":"PASS_SOURCE_ONLY","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"donor_index":DONOR_INDEX,"unchanged_module_count":13,"all_other_existing_functions_byte_unchanged":True,"unchanged_functions":{n:pin(b)for n,b in oldf.items()if n!="Tensor.backward"},"changed_before":pin(old_backward),"changed_after":pin(new_backward),"native_call_ast":old_calls,"exact_donor_handler":pin(donor_handler),"ordinary_handler":pin(handler),"entire_handler_inverse":True,"mapped_native_statuses":[6,12,64114],"all_other_native_statuses_unmodified":True,"runtimeerror_messages":{"6":"str(original NativeError)","12":"element 0 of tensors does not require grad and does not have a grad_fn","64114":"unsupported operation: more than one element of the written-to tensor refers to a single memory location. Please clone() the tensor before performing the operation."},"exception_chain":{"cause":None,"context":"original NativeError with original status","suppress_context":True},"native_protocol_module_byte_unchanged":True,"gradient_warning_reader_and_lock_scope_unchanged":True,"partial58_not_added":True,"input_source":accepted}
 files["SOURCE_CLOSURE.json"]=put(a.package/"SOURCE_CLOSURE.json",closure)
 put(a.package/"INPUTS.json",{"schema":"heptatorch.public-memory-format.error-inputs.r45.v3","changed_modules":["_tensor.py"],"files":files})
 procs=[]
 for direction,src,out in[("forward",a.basis,a.output),("reverse",a.output/"heptatorch",a.reverse_output)]:
  argv=[sys.executable,"-I","-S","-B",str(a.package/"apply.py"),"--basis",str(src),"--output",str(out)]
  if direction=="reverse":argv.append("--reverse")
  x=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);put(a.package/(direction+".request.json"),{"argv":argv,"stdin_bytes":0});put(a.package/(direction+".stdout"),x.stdout);put(a.package/(direction+".stderr"),x.stderr)
  procs.append({"direction":direction,"exit_code":x.returncode,"stdout":pin(x.stdout),"stderr":pin(x.stderr)});need(x.returncode==0,"actual applier")
 for n,b in basis.items():
  p=a.reverse_output/"heptatorch"/n;need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE((a.basis/n).stat().st_mode),"complete14 byte/mode roundtrip")
 for p,e in accepted.items():
  q=Path(p);need(physical(q)==e["physical"]and pin(q.read_bytes())=={k:e[k]for k in("bytes","sha256")},"original inputs unchanged")
 report={"status":"PASS_EXACT_ERROR_BOUNDARY_14_MODULE_ROUNDTRIP","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"all_inputs_unchanged":True,"whole_module_inverse":True,"original_opcode57_call_ast_unchanged":True,"partial58_not_added":True,"native_qualification":"NOT_RUN_BY_THIS_SOURCE_PREPARER","processes":procs}
 rp=put(a.package/"ROUNDTRIP.json",report)
 print(json.dumps({"status":report["status"],"client":str(a.output),"index":pin(enc(ai)),"package":str(a.package),"roundtrip":rp},sort_keys=True),flush=True)
if __name__=="__main__":main()
