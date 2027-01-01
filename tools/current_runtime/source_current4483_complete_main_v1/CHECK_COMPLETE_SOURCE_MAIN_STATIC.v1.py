#!/usr/bin/env python3
import ast,copy,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
O=Path("/tmp/heptatorch-source4483-fullmain-static-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(20)
started=time.monotonic();cpu=time.process_time();q=json.loads(sys.stdin.buffer.read())
before=q["before"].encode();after=q["after"].encode();runtime=q["runtime"].encode()
need(pin(before)==dict(bytes=58191,sha256="8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223")
 and pin(after)==dict(bytes=55670,sha256="a3268732b367cb4b64e3be8e0d295a602918142996b408e99bf69937813dec80")
 and pin(runtime)==dict(bytes=23202,sha256="e2a9480458241dd755ebf0db42404c947918efb8ccf5e2c883f941ed93a9d73e"),"all exact complete frozen controls")
f=before
for e in q["edits"]:
 a=e["before"].encode();b=e["after"].encode();need(f.count(a)==e.get("count",1),"entire forward cardinality");f=f.replace(a,b)
need(f==after,"whole25 forward")
f=after
for e in reversed(q["edits"]):
 a=e["before"].encode();b=e["after"].encode();need(f.count(b)==e.get("count",1),"entire reverse cardinality");f=f.replace(b,a)
need(f==before,"whole25 inverse")
A=ast.parse(before);B=ast.parse(after);C=ast.parse(runtime)
for tree in(A,B,C):compile(tree,"complete-frozen-controller","exec")
def funcs(tree):return {n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
old,new=funcs(A),funcs(B)
need(set(new)==set(old)|{"bind_current4483_runtime"},"only one additional top-level helper")
unchanged=[]
for name,node in old.items():
 if name=="main":continue
 need(ast.dump(node,include_attributes=False)==ast.dump(new[name],include_attributes=False),"complete unchanged original helper "+name);unchanged.append(name)
need({"read","put","packed","scope_relations","final_readback","final_readback_plan","OrderedInitialReads","bind_ai_io","run_explicit_ai_source"}<=set(unchanged),"all original I/O/resource/cleanup helpers")
main=new["main"];calls=[]
for n in ast.walk(main):
 if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=="CURRENT4483":
  calls.append((n.lineno,n.func.attr))
calls.sort()
need([n for _,n in calls]==["bind_reference","materialize_candidate","start_query","start_core","gate","collect","finalize"],
     "one actual parent call each in original Query-before-Core-before-gate-before-collection order")
attrs=[n for n in ast.walk(main)if isinstance(n,ast.Attribute)]
need(not any(isinstance(n.value,ast.Name)and n.value.id=="CT"and n.attr in("run_physical_gate","finalize_static_endpoint")for n in attrs),
     "old147 gate/finalizer cannot grant current4483")
need(after.count(b'initial_values("candidate110"')==1 and after.count(b'final_readback(final_reads.read,**final_values)')==1
 and after.count(b'final_jobs=final_readback_plan(**final_values)')==1
 and after.count(b'FINAL_READS.OrderedFinalReads(read,final_jobs)')==1,
     "entire original566 initial and587 final populations still execute")
need(after.count(b'SUP.final_extra_reads(current,prepared["endpoint"],final_readback_record,read)')==1
 and after.count(b'AIIO.final_readback()')==1 and after.count(b'AIIO.verify_query_record(query_io,query_io["request"])')==1,
     "all original reference extra, real entity, and Query IO checks retained")
need(b'gc.unfreeze()'in after and b'for task in(core_task,query_task):'in after
 and b'cleanup_errors.append' in after,"original actual cleanup and failure propagation")
need(b'CURRENT4483_PARENT_PHYSICAL'not in after,"no alternate unbound physical gate")
helper=new["bind_current4483_runtime"]
constants=[n.value for n in ast.walk(helper)if isinstance(n,ast.Constant)]
need(23202 in constants and pin(runtime)["sha256"]in constants,"main binds this exact complete helper")
ns={"__name__":"_checked_runtime_pure_helpers","__file__":"/tmp/current4483-static-runtime.py"}
exec(compile(C,ns["__file__"],"exec"),ns)
R=ns["Runtime"];data=b"complete\x00current\xffinput";wanted=pin(data)
logical="/heptatorch/current4483-source-full-v1/test/input";actual="/tmp/current4483-static-copy/input"
seen=[]
def strict(p,expected=None):
 seen.append((str(p),expected));need(str(p)==actual,"only declared actual path")
 need(expected==dict(path=actual,**wanted),"whole actual pin preserved")
 return data
x=R.__new__(R);x.strict=strict;x.extra={logical:dict(path=actual,**wanted)};x.actual={actual:dict(path=actual,**wanted)}
class Fallback:
 def read(self,p,expected=None):raise AssertionError("original IO refuses undeclared path")
x.io=Fallback()
need(x.read(logical,dict(path=logical,**wanted))==data and x.read(actual)==data
 and len(seen)==2,"complete explicit logical/actual delegation")
negative=[]
for label,op in [
 ("unknown input",lambda:x.read("/tmp/unbound")),
 ("relative input",lambda:x.read("relative")),
 ("parent component",lambda:x.read("/tmp/../escape")),
 ("different expected length",lambda:x.read(logical,dict(path=logical,bytes=len(data)+1,sha256=wanted["sha256"]))),
 ("different expected digest",lambda:x.read(logical,dict(path=logical,bytes=len(data),sha256="0"*64))),
 ("boolean bytes",lambda:ns["row"](dict(path=actual,bytes=True,sha256=wanted["sha256"]))),
 ("extra row key",lambda:ns["row"](dict(path=actual,**wanted,unused=1))),
 ("uppercase digest",lambda:ns["row"](dict(path=actual,bytes=len(data),sha256=wanted["sha256"].upper())))]:
 try:op()
 except AssertionError as e:negative.append(dict(name=label,status="REJECTED",message=str(e)))
 else:raise AssertionError("accepted negative "+label)
need(len(negative)==8,"all exact read/pin refusal controls")
need(not O.exists(),"new isolated diagnostic output");O.mkdir(mode=0o700)
report=dict(schema="heptatorch.current4483.full-source-main.actual-static-check.v1",
 status="PASS_WHOLE25_EDITS_ALL_ORIGINAL_HELPERS_PARENT_CALL_ORDER_AND8_IO_REFUSALS",
 before=pin(before),after=pin(after),runtime=pin(runtime),complete_edits=len(q["edits"]),
 whole_forward=True,whole_reverse=True,all_original_helpers_AST_unchanged=sorted(unchanged),
 actual_parent_call_order=[dict(line=line,call=name)for line,name in calls],
 reference566_and587_and_all_extra_calls_preserved=True,current110_additional_independent=True,
 negative_controls=negative,actual_original_strict_reader_executed=False,
 runtime_constructor_executed=False,full_SOURCE_main_executed=False,model_executed=False,
 native_executed=False,same_UID_userbus_admission=False,full_SOURCE_admission=None,
 elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu,
 RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
b=enc(report)
with(O/"REPORT.json").open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
need((O/"REPORT.json").read_bytes()==b,"whole actual report readback")
print(json.dumps(dict(status=report["status"],report=dict(path=str(O/"REPORT.json"),**pin(b))),sort_keys=True))
