import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated flags")
request=sys.stdin.buffer.read(1048577);need(len(request)<=1048576,"bounded complete request");q=parse(request)
need(set(q)=={"schema","root","output","files","stage_manifest","unit","resource"}and q["schema"]=="r47.ai-source-stage23-binder-create-only.v1","closed request")
need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912),"original finite budget")
root=Path(q["root"]);out=Path(q["output"])
need(str(root)=="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"and out==root/"ai-source-binder-v3-materialization-v1","exact new roots")
need(root.is_dir()and all(not p.is_symlink()for p in(root,*root.parents))and not out.exists(),"ordinary root and fresh output")
names=dict(code="PAGE_CURSOR_SOURCE_COLD_BINDING.ai-v3.py",inverse="PAGE_CURSOR_SOURCE_COLD_BINDING.ai-v3.WHOLE_INVERSE.json",templates="PAGE_CURSOR_SOURCE_COLD_BINDING_UNBOUND_TEMPLATES.ai-v3.json",template_inverse="PAGE_CURSOR_SOURCE_COLD_BINDING_UNBOUND_TEMPLATES.ai-v3.WHOLE_INVERSE.json",collector="COLLECT_ACTUAL_SOURCE_BINDING.ai-v3.py",collector_inverse="COLLECT_ACTUAL_SOURCE_BINDING.ai-v3.WHOLE_INVERSE.json",request="COLLECT_ACTUAL_SOURCE_BINDING.ai-v3.UNBOUND_REQUEST.json",request_inverse="COLLECT_ACTUAL_SOURCE_BINDING.ai-v3.REQUEST_WHOLE_INVERSE.json")
need(set(q["files"])==set(names.values()),"all eight files")
files={}
for n,r in q["files"].items():
 b=r["utf8"].encode();need(set(r)=={"bytes","sha256","utf8"}and pin(b)==ident(r)and not(root/n).exists(),"complete create-only file")
 if n.endswith(".py"):ast.parse(b)
 else:parse(b)
 files[n]=b
get=lambda k:files[names[k]]
ir=inverse(parse(get("inverse")),get("code"));cr=inverse(parse(get("collector_inverse")),get("collector"))
need(ir["edits"]==13 and cr["edits"]==7,"complete two code inverses")
old=whole(parse(get("inverse"))["before"]);new=get("code");mark=b"def verify(read,q):"
need(old.count(mark)==new.count(mark)==1 and old[old.index(mark):]==new[new.index(mark):],"whole original65 machine binding unchanged")
tr=metadata(parse(get("template_inverse")),get("templates"),"allowed_changes")
qr=metadata(parse(get("request_inverse")),get("request"),"allowed_changed_fields")
B=module("_stage23_prepared_binder",get("code"));C=module("_stage23_prepared_collector",get("collector"))
need(C.BINDING==pin(get("code"))and C.TEMPLATES==pin(get("templates")),"exact fixed collector controls")
mr=q["stage_manifest"];need(pin(mr["utf8"].encode())==ident(mr),"whole stage manifest");stage=parse(mr["utf8"])
required={"SOURCE_CURRENT.py":B.SOURCE,"RUN_SOURCE_CURRENT.py":B.RUNNER,"ORIGINAL_SOURCE_SUPERVISOR.py":B.SUPERVISOR,"LOCAL_STAGE_ENTRY.py":B.OBSERVER,"AI_SOURCE_IO.py":B.AI_IO,"IO_BINDINGS.json":B.AI_SETTINGS,**B.AI_MODEL_CONTROLS,**B.AI_UNIT_CONTROLS}
need(len(stage["files"])==22 and set(stage["files"])==set(required)|{"CURRENT_INPUTS.json","RUN_SOURCE_INPUTS.json"},"exact complete stage22")
for n,r in required.items():need(ident(stage["files"][n])==r,"whole current stage control")
need(B.UNIT==q["unit"]and B.AI_STAGE==str(root/"ai-source-controls-v3"),"exact stage and unit")
template=parse(get("templates"));cq=parse(get("request"))
need(template["request_template"]["ready"]is False and template["source_contract_template"]["ready"]is False and cq["source_control_manifest"]is None and cq["actual_source_handoff"]is None,"still unbound")
reads=[]
def denied(*args):reads.append(args);raise RuntimeError("unexpected external read")
def rejected(fn):
 try:fn()
 except ValueError:return
 raise AssertionError("unbound entry unexpectedly returned")
rejected(lambda:B.verify(denied,template["request_template"]));rejected(lambda:C.collect(denied,cq));need(not reads,"unbound rejects precede any read")
out.mkdir(mode=0o700);controller=put(out/"MATERIALIZE.py",sys.orig_argv[-1].encode());inputs=put(out/"INPUTS.json",request)
written={n:put(root/n,b)for n,b in files.items()}
for n,b in files.items():
 p=root/n;need(p.is_file()and not p.is_symlink()and p.stat().st_nlink==1 and p.read_bytes()==b,"all eight final reads")
report=dict(schema="r47.ai-source-stage23-binder-create-only-result.v1",status="PASS_UNBOUND_STAGE23_BINDER_COLLECTOR_MATERIALIZED_AND_CHECKED",controller=controller,request=inputs,files=written,all8_final_reads_complete=True,AST_python_controls=2,complete_JSON_documents=6,binder_whole_inverse=ir,collector_whole_inverse=cr,template_complete_relation=tr,request_complete_relation=qr,all22_stage_members_bound=True,original65_machine_binding_whole_bytes_unchanged=True,unbound_entry_controls=2,external_read_calls=0,unit=q["unit"],stage_manifest=ident(mr),SOURCE_executed=False,original32_negative_controls_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,resource=q["resource"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
row=put(out/"REPORT.json",enc(report));signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=row,files=len(written)),sort_keys=True),flush=True)
