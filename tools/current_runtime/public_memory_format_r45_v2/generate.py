#!/usr/bin/env python3
"""Add the exact original native gradient-layout event reader to the frozen memory-format client."""
import argparse,ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
BEFORE_INDEX={"bytes":1786,"sha256":"92f3b132d130b3bfa690b36cd5009a85b0d47e85fc062a62c54bf2871835a375"}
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
 tree=ast.parse(d);assigns={}
 for n in tree.body:
  if isinstance(n,ast.Assign):
   for t in n.targets:
    if isinstance(t,ast.Name):assigns[t.id]=n
 names=["_GRADIENT_LAYOUT_WARNED","_GRADIENT_LAYOUT_WARNING_LOCK","_GRADIENT_LAYOUT_WARNING_SITE"]
 need(all(n in assigns for n in names),"original warning globals")
 lines=d.splitlines(keepends=True);globals_raw=b"".join(lines[assigns[names[0]].lineno-1:assigns[names[-1]].end_lineno])
 anchor=b"_TRANSPOSE_WARNING_LOCK = threading.Lock()\n"
 edit(anchor,anchor+b"\n"+globals_raw,"exact original warning state, once lock and fixed Torch location")
 helper=span(d,method(d,"TensorSession","_take_gradient_layout_warning"))
 old_handle=span(before,method(before,"TensorSession","_handle"))
 edit(old_handle,helper+b"\n\n"+old_handle,"exact complete donor 60133 event reader before unchanged handle guard")
 old_backward=span(before,method(before,"Tensor","backward"));mark=b"        with self._session._gate:\n";need(old_backward.count(mark)==1,"one old session gate")
 prefix,command=old_backward.split(mark);need(command.startswith(b"            self._session.native.command(\n"),"exact original opcode57 command")
 need(b"57, self._session._handle(self),"in command and b"60133"not in old_backward,"original command unchanged")
 command_nested=b"".join(b"    "+line for line in command.splitlines(keepends=True))
 new_backward=(prefix+b"        warning_message = None\n        native_error = None\n"+mark+b"            try:\n"+command_nested+b"            except NativeError as error:\n                warning_message = self._session._take_gradient_layout_warning()\n                native_error = error\n            else:\n                warning_message = self._session._take_gradient_layout_warning()\n        # User warning hooks run after both session and once locks are released.\n        if native_error is not None:\n            try:\n                raise native_error.with_traceback(native_error.__traceback__)\n            except NativeError:\n                if warning_message is not None:\n                    warnings.warn(warning_message, UserWarning, stacklevel=2)\n                raise\n        if warning_message is not None:\n            warnings.warn(warning_message, UserWarning, stacklevel=2)\n")
 edit(old_backward,new_backward,"read the native event after unchanged opcode57 success or NativeError; emit outside locks and preserve current exception")
 need(all(n.encode()not in before for n in names),"new warning globals only")
 old_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(old_backward.decode().lstrip()))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="command"]
 new_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(new_backward.decode().lstrip()))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="command"]
 need(old_calls==new_calls and len(old_calls)==1,"identical existing opcode57 call expression")
 ast.parse(after);oldf,newf=functions(before),functions(after)
 need(set(newf)-set(oldf)=={"TensorSession._take_gradient_layout_warning"},"one added exact session reader")
 need({n for n in oldf if oldf[n]!=newf[n]}=={"Tensor.backward"},"only existing backward changed")
 inverse=after
 for e in reversed(edits):
  x,y=e["before"].encode(),e["after"].encode();need(inverse.count(y)==1,"unique inverse");inverse=inverse.replace(y,x,1)
 need(inverse==before,"whole source module inverse")
 need(span(after,method(after,"TensorSession","_take_gradient_layout_warning"))==helper,"exact donor helper bytes")
 cur=dict(basis);cur["_tensor.py"]=after;ai={n:pin(b)for n,b in cur.items()};a.package.mkdir(mode=0o700);files={}
 for name,b in[("before/_tensor.py",before),("after/_tensor.py",after),("donor/_tensor.py",d),("before-index.json",enc(bi)),("after-index.json",enc(ai)),("donor-index.json",enc(di)),("apply.py",apply),("generate.py",Path(__file__).read_bytes()),("donor-backward.py",span(d,method(d,"Tensor","backward")))]:files[name]=put(a.package/name,b)
 transform={"schema":"heptatorch.public-gradient-layout-warning.exact-closure.r45.v1","status":"PASS_SOURCE_ONLY","changed_modules":["_tensor.py"],"edits":{"_tensor.py":edits},"whole_module_inverse":True,"original_native_opcode57_call_ast_unchanged":True,"no_partial58_behavior_imported":True,"no_error_translation_imported":True}
 files["TRANSFORM.json"]=put(a.package/"TRANSFORM.json",transform)
 closure={"status":"PASS_SOURCE_ONLY","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"donor_index":DONOR_INDEX,"unchanged_module_count":13,"all_other_existing_functions_byte_unchanged":True,"unchanged_functions":{n:pin(b)for n,b in oldf.items()if n!="Tensor.backward"},"changed_before":pin(old_backward),"changed_after":pin(new_backward),"native_call_ast":old_calls,"original_event_reader":pin(helper),"event_abi":{"opcode":60133,"absent":{"value":0,"payload_bytes":0},"present":{"value":1,"payload_bytes":144},"whole_two_rank_shape_stride_padding_guards":True},"warning_hooks_outside_session_and_once_locks":True,"native_error_object_and_class_preserved":True,"partial58_not_added":True,"event_queries_may_add_physical_frames":True,"inputs":accepted}
 files["SOURCE_CLOSURE.json"]=put(a.package/"SOURCE_CLOSURE.json",closure)
 put(a.package/"INPUTS.json",{"schema":"heptatorch.public-memory-format.warning-inputs.r45.v2","changed_modules":["_tensor.py"],"files":files})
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
 report={"status":"PASS_EXACT_WARNING_CLOSURE_14_MODULE_ROUNDTRIP","before_index":BEFORE_INDEX,"after_index":pin(enc(ai)),"all_inputs_unchanged":True,"whole_module_inverse":True,"original_opcode57_call_ast_unchanged":True,"partial58_not_added":True,"native_qualification":"NOT_RUN_BY_THIS_SOURCE_PREPARER","processes":procs}
 rp=put(a.package/"ROUNDTRIP.json",report)
 print(json.dumps({"status":report["status"],"client":str(a.output),"index":pin(enc(ai)),"package":str(a.package),"roundtrip":rp},sort_keys=True),flush=True)
if __name__=="__main__":main()
