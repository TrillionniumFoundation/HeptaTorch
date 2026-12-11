#!/usr/bin/env python3
"""Meaningful scoped-input sharing refusal controls, isolated from all frozen inputs."""
import ast,hashlib,json,os,stat,sys,types
from pathlib import Path
import argparse
HERE=Path(__file__).resolve().parent;D=HERE
_parser=argparse.ArgumentParser(description=__doc__);_parser.add_argument("--output",type=Path,required=True)
O=_parser.parse_args().output
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(D/"input_transaction.py").read_bytes();assert sha(raw)=="d694eb73ffb75a52431acb404c35a8de1efb1da4682d9217e9e79a4187f12569"
engine=types.ModuleType("explicit_source_input_controls_engine");engine.__file__=str(D/"input_transaction.py");sys.modules[engine.__name__]=engine;exec(compile(raw,engine.__file__,"exec",dont_inherit=True,optimize=0),engine.__dict__)
O.mkdir(exist_ok=False);results=[];positives=[]
def encode(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def fixture(name,payload=b"complete fixed input\n",cycle=False):
 d=O/name;d.mkdir();f=d/"input.bin";f.write_bytes(payload);f.chmod(0o600)
 source=("from pathlib import Path\nimport hashlib\nROOT=Path("+repr(str(d))+")\nDATA=Path("+repr(str(f))+")\ndef verify_inputs(repository=ROOT):\n assert repository==ROOT\n assert DATA.lstat().st_nlink==1\n "+("return verify_inputs(repository)\n"if cycle else"return {DATA:DATA.read_bytes()}\n")+"def verify_source(candidate,bind):\n values=verify_inputs()\n return candidate,{'input_sha256':hashlib.sha256(values[DATA]).hexdigest()}\n").encode()
 py=d/"project.py";py.write_bytes(source);py.chmod(0o600)
 tree=ast.parse(source);fns={n.name:dict(line=n.lineno,end_line=n.end_lineno)for n in tree.body if isinstance(n,ast.FunctionDef)}
 def row(p):b=p.read_bytes();return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
 spec=dict(schema="heptatorch.logsoftmax1257.explicit-input-function-sharing-draft.v1",whole_source_verifications_memoized=False,cross_process_cache=False,modules={str(py):dict(**row(py),functions=fns)},physical_inputs={str(py):row(py),str(f):row(f)})
 mp=d/"manifest.json";mb=encode(spec);mp.write_bytes(mb)
 m=types.ModuleType("isolated_"+name);m.__file__=str(py);sys.modules[m.__name__]=m;exec(compile(source,str(py),"exec",dont_inherit=True,optimize=0),m.__dict__)
 def bind(p,pin=None):
  b=Path(p).read_bytes();assert pin is None or sha(b)==pin;return b
 ctx=engine.Transaction(mp,sha(mb),bind)
 return d,f,py,mp,m,ctx,bind
def refused(label,action):
 try:action()
 except (ValueError,AssertionError,FileNotFoundError)as e:results.append(dict(label=label,refused=True,error_type=type(e).__name__,error=str(e)))
 else:raise AssertionError("missing actual refusal: "+label)
d,f,py,mp,m,c,bind=fixture("positive")
before_code=m.verify_inputs.__code__;before_globals=m.verify_inputs.__globals__;before_defaults=m.verify_inputs.__defaults__
a=c.call(m.verify_inputs);b=c.call(m.verify_inputs)
assert a==b and a is not b and c.reuses==1 and len(c.snapshots)==1
x=c.call(m.verify_source,b"actual-candidate",bind);y=c.call(m.verify_source,b"actual-candidate",bind)
assert x==y and c.source_executions==2 and m.verify_inputs.__code__ is before_code and m.verify_inputs.__globals__ is before_globals and m.verify_inputs.__defaults__ is before_defaults
proof=c.finish();assert proof["closed"] and all(x["complete_inverse"]for x in proof["complete_derivations"])
positives.append(dict(label="actual_complete_functions_and_two_uncached_source_calls",source_calls=2,input_executions=1,actual_reuses=c.reuses,original_callable_unchanged=True,whole_inverses=True))
refused("closed_transaction_cannot_transfer_acceptance",lambda:c.call(m.verify_inputs))
fresh=engine.Transaction(mp,sha(mp.read_bytes()),bind);fresh.call(m.verify_inputs);assert fresh.reuses==0 and len(fresh.snapshots)==1;fresh.finish();positives.append(dict(label="independent_transaction_performs_original_input_checker_again",actual_reuses=0))
d,f,py,mp,m,c,bind=fixture("empty_input",b"");assert c.call(m.verify_inputs)=={f:b""};c.finish();positives.append(dict(label="exact_empty_complete_input_is_not_dropped",bytes=0))
for label,change in [
 ("changed_input_bytes",lambda f:f.write_bytes(b"complete fixed inpuU\n")),
 ("changed_input_mode",lambda f:f.chmod(0o640)),
 ("new_hardlink_changes_nlink",lambda f:os.link(f,f.with_name("second-link.bin"))),
 ("same_bytes_new_inode",lambda f:(f.with_name("replacement.bin").write_bytes(f.read_bytes()),f.with_name("replacement.bin").chmod(0o600),os.replace(f.with_name("replacement.bin"),f))),
 ("same_bytes_new_mtime",lambda f:os.utime(f,ns=(f.stat().st_atime_ns,f.stat().st_mtime_ns+1000000))),
 ("missing_input",lambda f:f.unlink()),
 ("same_bytes_symlink",lambda f:(f.with_name("target.bin").write_bytes(f.read_bytes()),f.unlink(),f.symlink_to("target.bin")))]:
 d,f,py,mp,m,c,bind=fixture(label);c.call(m.verify_inputs);change(f);refused(label,lambda:c.call(m.verify_inputs))
for label,change in [
 ("cached_value_changed",lambda values,f:values.__setitem__(f,b"changed")),
 ("cached_missing_input",lambda values,f:values.clear()),
 ("cached_key_is_not_Path",lambda values,f:values.__setitem__(str(f),values.pop(f))),
 ("cached_value_is_not_bytes",lambda values,f:values.__setitem__(f,bytearray(values[f])))]:
 d,f,py,mp,m,c,bind=fixture(label);c.call(m.verify_inputs);values,seal=next(iter(c.snapshots.values()));change(values,f);refused(label,lambda:c.call(m.verify_inputs))
d,f,py,mp,m,c,bind=fixture("cached_seal_changed");c.call(m.verify_inputs);k=next(iter(c.snapshots));v,_=c.snapshots[k];c.snapshots[k]=(v,"0"*64);refused("cached_whole_map_seal_changed",lambda:c.call(m.verify_inputs))
d,f,py,mp,m,c,bind=fixture("unknown_repository");refused("repository_string_not_original_Path",lambda:c.call(m.verify_inputs,str(d)));refused("wrong_original_repository",lambda:c.call(m.verify_inputs,Path("/not-the-original-repository")))
d,f,py,mp,m,c,bind=fixture("module_changed");c.call(m.verify_inputs);py.write_bytes(py.read_bytes()+b"\n");refused("changed_complete_original_module",lambda:c.call(m.verify_inputs))
d,f,py,mp,m,c,bind=fixture("code_changed");fn=types.FunctionType(m.verify_inputs.__code__.replace(co_name="changed"),m.__dict__,"verify_inputs",m.verify_inputs.__defaults__);refused("changed_original_compiled_function",lambda:c.call(fn))
fn=types.FunctionType(m.verify_inputs.__code__,m.__dict__,"unknown_checker",m.verify_inputs.__defaults__);refused("undeclared_function",lambda:c.call(fn))
env=dict(m.__dict__);env["__file__"]=str(d/"not-original.py");fn=types.FunctionType(m.verify_inputs.__code__,env,"verify_inputs",m.verify_inputs.__defaults__);refused("changed_original_namespace_file",lambda:c.call(fn))
fn=types.FunctionType(m.verify_inputs.__code__,m.__dict__,"verify_inputs",(Path("/wrong-default"),));refused("changed_original_default_argument",lambda:c.call(fn))
env=dict(m.__dict__);env["DATA"]=d/"unknown-physical-input";env["DATA"].write_bytes(b"same");fn=types.FunctionType(m.verify_inputs.__code__,env,"verify_inputs",m.verify_inputs.__defaults__);refused("returned_unknown_physical_input",lambda:c.call(fn))
d,f,py,mp,m,c,bind=fixture("recursive",cycle=True);refused("recursive_input_cycle",lambda:c.call(m.verify_inputs))
refused("wrong_whole_manifest_sha256",lambda:engine.Transaction(mp,"0"*64,bind))
for label,key,value in [("wrong_manifest_schema","schema","unknown"),("source_proof_cache_declared","whole_source_verifications_memoized",True),("cross_process_cache_declared","cross_process_cache",True)]:
 d,f,py,mp,m,c,bind=fixture(label);spec=json.loads(mp.read_bytes());spec[key]=value;raw=encode(spec);mp.write_bytes(raw);refused(label,lambda:engine.Transaction(mp,sha(raw),bind))
report=dict(status="PASS_SCOPED_INPUT_SHARING_REFUSAL_CONTROLS_ONLY",actual_refusals=len(results),positive_controls=len(positives),refusals=results,positives=positives,frozen_source_modified=False,native_executed=False,Torch_executed=False,compiler_executed=False,runtime_qualification_granted=False,engine_sha256="d694eb73ffb75a52431acb404c35a8de1efb1da4682d9217e9e79a4187f12569")
(O/"report.json").write_bytes(encode(report));print(json.dumps(dict(status=report["status"],actual_refusals=len(results),positive_controls=len(positives))),flush=True)
