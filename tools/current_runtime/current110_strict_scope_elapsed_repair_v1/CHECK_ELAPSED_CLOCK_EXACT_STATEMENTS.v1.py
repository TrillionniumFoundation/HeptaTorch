#!/usr/bin/env python3
import ast,copy,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
O=Path("/tmp/heptatorch-strict-source-scope-elapsed-fix-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(20)
started=time.monotonic();cpu=time.process_time();q=json.loads(sys.stdin.buffer.read())
before=q["before"].encode();after=q["after"].encode()
need(pin(before)==dict(bytes=23457,sha256="1f01212d2726dff7ac5b3fae6d237a32d2fecb451e92a7abdb7e3ee38c9db745")and pin(after)==dict(bytes=23478,sha256="687a4b49235d557ba2f8cdc97065393837d8c40506fe1a7c93903c393906a573"),"whole original and repaired controls")
A=ast.parse(before);B=ast.parse(after);compile(A,"old.py","exec");compile(B,"new.py","exec")
need(not any(isinstance(x,ast.Name)and x.id=="export_start"for x in ast.walk(A)),"new local name has no prior binding")
names=[x for x in ast.walk(B)if isinstance(x,ast.Name)and x.id=="export_start"];need(len(names)==3,"one store and two loads only")
C=copy.deepcopy(B)
for x in ast.walk(C):
 if isinstance(x,ast.Name)and x.id=="export_start":x.id="start"
need(ast.dump(A,include_attributes=False)==ast.dump(C,include_attributes=False),"entire AST inverse and all checks unchanged")
oldmain=next(x for x in A.body if isinstance(x,ast.FunctionDef)and x.name=="main")
newmain=next(x for x in B.body if isinstance(x,ast.FunctionDef)and x.name=="main")
def parts(main,local):
 allnodes=list(ast.walk(main))
 clocks=[x for x in allnodes if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id=="start"and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Attribute)and x.value.func.attr=="monotonic"]
 export=[x for x in allnodes if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id==local for t in x.targets)and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Attribute)and x.value.func.attr=="index"]
 need(len(clocks)==len(export)==1,"one real timer assignment and one actual exports offset")
 statements=sorted([x for x in allnodes if isinstance(x,ast.Assign)and x.lineno==export[0].lineno],key=lambda x:x.col_offset)
 need(len(statements)==4,"complete four original export-line assignments")
 elapsed=[x for x in allnodes if isinstance(x,ast.Assign)and any(isinstance(t,ast.Subscript)and isinstance(t.value,ast.Name)and t.value.id=="report"and isinstance(t.slice,ast.Constant)and t.slice.value=="elapsed_seconds"for t in x.targets)]
 need(len(elapsed)==1,"complete actual finally elapsed assignment")
 return compile(ast.fix_missing_locations(ast.Module(body=[clocks[0],*statements,elapsed[0]],type_ignores=[])),"exact-original-statement-scope","exec")
oldcode=parts(oldmain,"start");newcode=parts(newmain,"export_start")
stores=[x for x in ast.walk(newmain)if isinstance(x,ast.Name)and isinstance(x.ctx,ast.Store)and x.id=="start"]
need(len(stores)==1,"timer has exactly one store in the full repaired function")
rows=[]
for offset in(0,1,32,512,4096,16384):
 for first,delta in((0.0,0.125),(10.25,1.5),(1000.0,0.0),(100000.5,20.25)):
  raw=b"x"*offset+b"exports(existing)\n"+b"def_tail\n";values=[]
  for control in(oldcode,newcode):
   clock=iter((first,first+delta));calls=[]
   def tick():v=next(clock);calls.append(v);return v
   ns={"time":types.SimpleNamespace(monotonic=tick),"raw":raw,"shared":"adam_scalar65_66_67_shared_ua_entry_v1","report":{}}
   exec(control,ns)
   need(calls==[first,first+delta],"only actual start/final clock calls")
   values.append(ns)
  old,new=values
  need(all(old[k]==new[k]for k in("end","old","new"))and new["raw"]==raw,"all complete export fragments unchanged")
  need(new["report"]["elapsed_seconds"]==delta and old["report"]["elapsed_seconds"]==first+delta-offset,"actual offset-independent elapsed and retained old failure witness")
  rows.append(dict(export_offset=offset,start_clock=first,end_clock=first+delta,old_elapsed=old["report"]["elapsed_seconds"],repaired_elapsed=new["report"]["elapsed_seconds"],export_before=pin(new["old"]),export_after=pin(new["new"]),all_export_bytes_identical=True))
need(len(rows)==24 and any(x["old_elapsed"]<0 for x in rows)and any(x["old_elapsed"]>180 for x in rows),"actual negative and oversized old telemetry witnesses")
need(not O.exists(),"new exact test output");O.mkdir(mode=0o700)
report=dict(schema="heptatorch.strict-source.elapsed-only.actual-check.v1",status="PASS_FULL_CONTROL_AST_INVERSE_AND24_EXACT_STATEMENT_TIMING_CASES",before=pin(before),after=pin(after),whole_AST_inverse=True,repaired_timer_stores=1,renamed_identifier_nodes=3,cases=rows,all_original_source_predicates_and_negatives_unchanged=True,original_source_gate_executed=False,native_executed=False,model_executed=False,historical_report_values_rewritten=False,synthetic_clock_cases_only=True,actual_elapsed_seconds=time.monotonic()-started,actual_CPU_seconds=time.process_time()-cpu,RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
b=enc(report)
with(O/"REPORT.json").open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
need((O/"REPORT.json").read_bytes()==b,"complete actual report readback")
print(json.dumps(dict(status=report["status"],report=dict(path=str(O/"REPORT.json"),**pin(b))),sort_keys=True))
