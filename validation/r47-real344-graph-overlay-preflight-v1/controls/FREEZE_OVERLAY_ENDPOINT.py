"""Freeze an explicit graph-client overlay onto the completed original65 endpoint; no native execution."""
import ast,hashlib,json,os,pathlib,sys,types
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert a.st_nlink==1 and all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)==ident(e),str(p);return b
def entry(p):return dict(path=str(p),**pin(P(p).read_bytes()))
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;return e
def body(b,name):
 ns=[n for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name];assert len(ns)==1;n=ns[0]
 return b"".join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def transform(old,edits):
 s=old
 for e in edits:assert s.count(e["before"])==1;s=s.replace(e["before"],e["after"],1)
 back=s
 for e in reversed(edits):assert back.count(e["after"])==1;back=back.replace(e["after"],e["before"],1)
 assert back==old;return s
q=json.loads(P(sys.argv[1]).read_bytes());G=P(q["root"]);F=G/"overlay-prepared-v1";assert not F.exists()
A=json.loads(read(q["source_index"]));assert pin(read(q["source_index"]))==dict(bytes=37315,sha256="7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238")
matH=json.loads((G/"client-proposal-v1/HANDOFF.json").read_bytes());mr=json.loads(read(matH["report"]))
mh=json.loads((G/"lifecycle-model-v1/HANDOFF.json").read_bytes());model=json.loads(read(mh["report"]));proof=json.loads(read(model["proof"]))
assert mr["status"]=="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_CORRECTION"and mr["source_parent_index"]==q["source_index"]
assert model["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and model["comparison_count"]==40 and len(model["negative_controls"])==4
assert len(proof["cases"])==40 and len(proof["negative_controls"])==4 and all(r["rejected"]for r in proof["negative_controls"])
actual=[]
for output,name in[("actual-materialize-v1","real344-graph-sync-materialize-v1"),("actual-model-v1","real344-graph-sync-lifecycle-v1")]:
 rp=entry(G/output/"receipts"/name/"RECEIPT.json");r=json.loads(read(rp))
 assert r["exit_code"]==0 and r["output_complete"]and r["observation_check"]and not r["supervisor_timeout"]and r["error"]is None
 assert r["timeout_seconds"]==180 and r["memory_max_bytes"]==2147483648
 for k in("request","launch","unit_before","unit_after","stdout","stderr","observed_cgroup"):read(r[k])
 assert read(r["stderr"])==b""
 obs=json.loads(read(r["observed_cgroup"]));assert obs["actual_command"]==r["command"]and obs["runtime_max_seconds"]==180 and obs["memory_max"]=="2147483648"
 actual.append(rp)
I={**A,"schema":"r47.graph-owner-request-sync.static-source-index.v1","status":"PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_SOURCE_ONLY","parent_index":q["source_index"],**mr["client_files"]}
assert enc(I)==q["prospective_index"]["whole_utf8"].encode()and pin(enc(I))==ident(q["prospective_index"]["pin"])
pairs={};unchanged=0
for g in("client14","canonical_client14"):
 assert len(I[g])==len(A[g])==14 and set(I[g])==set(A[g]);pairs[g]={}
 for n,e in I[g].items():
  old=read(A[g][n]);new=read(e);ast.parse(new,n);compile(new,n,"exec")
  if n!="heptatorch/_tensor.py":assert old==new;unchanged+=1
  pairs[g][n]=dict(before=A[g][n],after=e,before_utf8=old.decode(),after_utf8=new.decode())
assert unchanged==26
for rel,s in q["parent_files"].items():
 p=G/rel;put(p,s.encode())
for e in q["parent_pins"].values():read(e)
ip=put(F/"STATIC_SOURCE_INDEX.json",enc(I));assert ip==q["prospective_index"]["pin"]
full28=put(F/"COMPLETE28_FILE_INVERSE.json",dict(schema="r47.real344.graph-overlay.complete28-inverse.v1",before_index=q["source_index"],after_index=ip,groups=pairs,whole28_forward_inverse=True))
endpoint=dict(schema="r47.graph-owner-request-sync.source-cold-client-endpoint.v1",parent_binding=q["parent_pins"]["binding"],parent_endpoint=q["parent_pins"]["endpoint"],source_index=ip,cold_source_index=q["source_index"],native=q["native"],cold_report=json.loads(q["parent_files"]["parent-prepared-v1/ENDPOINT.json"])["cold_report"],materialization=matH["report"],patch_spec=mr["patch_spec"],model_report=mh["report"],actual_receipts=actual,new196_qualification=None,prior196_qualification_inherited=False,new344_qualification=None,prior344_qualification_inherited=False)
old=q["original_graph_binding"]["whole_utf8"];assert pin(old.encode())==ident(q["original_graph_binding"])
edits=[
 dict(before='{"bytes":95932,"sha256":"4e2a66a1182b120d2b9048b22f80589fc53598deca64610ce149afc73aae36df"}',after='{"bytes":114519,"sha256":"388d4b1d22f8132ef4760ebaa17b0a75a497f7616d1acd84bf7dfaa16fa10bd0"}'),
 dict(before='"_original196_source_cold_binding"',after='"_real344_source_cold_binding"'),
 dict(before='"new318_qualification":None,"prior318_qualification_inherited":False}',after='"new318_qualification":None,"prior318_qualification_inherited":False,"new344_qualification":None,"prior344_qualification_inherited":False}'),
 dict(before=old[old.index("FROZEN_ENDPOINT=json.loads("):],after="FROZEN_ENDPOINT=json.loads("+repr(json.dumps(endpoint,sort_keys=True,separators=(",",":")))+")\n")]
new=transform(old,edits);assert body(old.encode(),"overlay")==body(new.encode(),"overlay");compile(new,"overlay_binding","exec")
bp=put(F/"SOURCE_COLD_CLIENT_BINDING.py",new.encode());ep=put(F/"ENDPOINT.json",endpoint)
bi=put(F/"COMPLETE_OVERLAY_BINDING_INVERSE.json",dict(schema="r47.real344.graph-overlay.complete-binding-inverse.v1",before=pin(old.encode()),after=pin(new.encode()),whole_before_utf8=old,whole_after_utf8=new,exact_edits=edits,original_overlay_function_unchanged=True))
worker=q["worker"].encode();oldworker=q["original_worker"].encode();assert pin(oldworker)==q["original_worker_pin"]
assert transform(oldworker.decode(),[q["worker_edit"]]).encode()==worker
inv=q["worker_full_inverse"];assert transform(inv["whole_before_utf8"],inv["exact_edits"]).encode()==worker and inv["whole_after_utf8"].encode()==worker
assert worker[worker.index(b"batch_size=128;expected_native_sessions="):]==oldworker[oldworker.index(b"batch_size=128;expected_native_sessions="):]
for name,e in inv["original_functions"].items():assert body(worker,name)==body(oldworker,name)==body(inv["whole_before_utf8"].encode(),name)and pin(body(worker,name))==e
wp=put(F/"NATIVE_ORIGINAL344.py",worker);wi=put(F/"COMPLETE_CONTROLLER_FORWARD_INVERSE.json",inv)
oi=put(F/"COMPLETE_OPERATOR_FORWARD_INVERSE.json",q["operator_inverse"])
op={}
for name,s in q["operator"].items():
 e=q["operator_inverse"]["files"][name];assert transform(e["whole_before_utf8"],e["edits"])==s==e["whole_after_utf8"]
 assert pin(s.encode())==ident(e["after"]);ast.parse(s);compile(s,name,"exec");op[name]=put(G/"operator-controls-v2"/name,s.encode())
runner=q["operator"]["RUN_LOCAL_TASK.py"];verifier=q["operator"]["OPERATOR_RECORDS.py"]
assert json.dumps(ident(op["LOCAL_TASK_STAGE_ENTRY.py"]),separators=(",",":"))in runner and json.dumps(ident(op["OPERATOR_RECORDS.py"]),separators=(",",":"))in runner
assert json.dumps(ident(op["LOCAL_TASK_STAGE_ENTRY.py"]),separators=(",",":"))in verifier
assert pin(read(q["interpreter"]))==ident(q["interpreter"])
requests={};launches={};commands={}
for role,oldtext in q["templates"].items():
 t=json.loads(oldtext);e={**t,"worker":wp,"controller_inverse":wi,"current_binding":bp,"endpoint":ep,"output":str(G/"native-v1"/role),"ready":True,"purpose":"Frozen original344 on native82b and explicit graph request sync two-client overlay; "+role+"; no inherited qualification"}
 assert e["client_kind"]==role and e["original_resources"]==dict(timeout_seconds=1200,memory_max_bytes=4294967296,cwd="/home/qq/HeptaTorch-work",env=dict(PYTHONHASHSEED="0"),batch_size=128,native_timeout_seconds=30,replay_timeout_seconds=10)
 qr=enc(e);qp=put(F/role/"REQUEST.json",qr);requests[role]=qp
 delta=put(F/role/"COMPLETE_REQUEST_FORWARD_INVERSE.json",dict(before=pin(oldtext.encode()),after=pin(qr),whole_before_utf8=oldtext,whole_after_utf8=qr.decode(),changed_keys=sorted(k for k in t if t[k]!=e[k]),original_population_and_resources_unchanged=True))
 L=dict(executable=q["interpreter"]["path"],args=["-I","-S","-B",wp["path"]],cwd="/home/qq/HeptaTorch-work",env=dict(PYTHONHASHSEED="0"),stdin=qr.decode(),timeout_seconds=1200,memory_max_bytes=4294967296,nice=0,cpu_quota_percent=None)
 lp=put(F/role/"LAUNCH.json",L);launches[role]=lp
 base=["/usr/bin/python3","-I","-S","-B",op["RUN_LOCAL_TASK.py"]["path"],"--launch",lp["path"],"--launch-sha256",lp["sha256"],"--controller",wp["path"],"--controller-sha256",wp["sha256"],"--task-kind","native344","--unit","heptatorch-r47-real344-graph-sync-"+role+"-v1.service"]
 commands[role]=dict(prepare=base+["--output",str(G/"operator-prepared-v1"/role)],execute=base+["--output",str(G/"operator-native-v1"/role),"--execute"])
put(F/"DECLARED_EXECUTION.json",commands)
R=dict(status="PASS_FROZEN_REAL344_GRAPH_OVERLAY_CONTROL_ONLY",source_index=ip,cold_source_index=q["source_index"],native=q["native"],parent=q["parent_pins"],binding=bp,endpoint=ep,full28_inverse=full28,binding_inverse=bi,worker=wp,worker_inverse=wi,operator_inverse=oi,operators=op,original14_functions_unchanged=True,original_numerical_owner_replay_tail_unchanged=True,requests=requests,launches=launches,declared_commands=commands,materialization=matH["report"],model=mh["report"],actual_source_receipts=actual,complete_native_endpoint_preflight=None,native_executed=False,compiler_executed=False)
rp=put(F/"REPORT.json",R);hp=put(F/"HANDOFF.json",dict(status=R["status"],report=rp,endpoint=ep,source_index=ip,native=q["native"],actual344=None))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
