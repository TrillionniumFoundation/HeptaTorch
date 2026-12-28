import cProfile,hashlib,json,pstats,re,resource,signal,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(d):
 b=Path(d["path"]).read_bytes();need(pin(b)=={k:d[k]for k in("bytes","sha256")},"whole input");return b
def module(name,d):
 b=read(d);m=types.ModuleType(name);m.__file__=d["path"];exec(compile(b,d["path"],"exec"),m.__dict__);return m,b
q=json.loads(sys.argv[1]);D=Path(q["output"]);D.mkdir(exist_ok=False)
def put(name,b):
 with (D/name).open("xb")as f:f.write(b);f.flush();__import__("os").fsync(f.fileno())
 need((D/name).read_bytes()==b,"whole diagnostic output")
 return dict(path=str(D/name),**pin(b))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
put("SOURCE.py",sys.orig_argv[5].encode());put("INPUTS.json",enc(q))
b=read(q["proof"]["compressed"]);z=zlib.decompressobj();raw=z.decompress(b,q["proof"]["decoded"]["bytes"]+1)
need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==q["proof"]["decoded"],"bounded complete original Owner proof")
F=json.loads(raw);rows=dict(F["visited_functions"]);functions={}
for alias,r in rows.items():
 need(pin(r["whole_utf8"].encode())==r["pin"]and alias==r["context"]+"__"+r["name"],"whole visited original helper")
 edges={c["name"]:c["context"]for c in r["calls"]}
 text=re.sub(r"^fn "+re.escape(r["name"])+r"\(","fn "+alias+"(",r["whole_utf8"],count=1)
 text=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+edges[m[1]]+"__"+m[1]+'"',text);functions[alias]=text
for alias,r in F["primitive_projection"]["complete_proof"]["functions"].items():
 need(pin(r["whole_original_utf8"].encode())==r["original"]and pin(r["whole_aliased_utf8"].encode())==r["aliased"],"whole original primitive relation")
 calls=[]
 for target in re.findall(r'"function":"([^"]+)"',r["whole_aliased_utf8"]):
  name=r["callee_inverse"][target];context=target[:-(len(name)+2)];calls.append(dict(name=name,context=context))
 original=dict(context=r["context"],name=r["name"],pin=r["original"],whole_utf8=r["whole_original_utf8"],calls=calls)
 if alias in rows:need(rows[alias]==original and functions[alias]==r["whole_aliased_utf8"],"same exact complete relation")
 rows[alias]=original;functions[alias]=r["whole_aliased_utf8"]
V,vr=module("PROFILE_VM",q["vm"]);L,lr=module("PROFILE_CACHE",q["cache"]);P,pr=module("PROFILE_PRIMITIVE",q["projection"])
L.install(V,vr,"bounded single-helper profile");engine=P.Engine(V,vr,functions,rows)
primitive_boundary=P.boundary(V,vr,functions,rows)
plan_raw=q["instruction_plan"]["whole_utf8"].encode();need(pin(plan_raw)==q["instruction_plan"]["pin"],"full lexical plan controller")
I=types.ModuleType("EXACT_INSTRUCTION_PLAN");I.__file__="INSTRUCTION_PLAN.py";exec(compile(plan_raw,I.__file__,"exec"),I.__dict__)
spec_raw=q["instruction_plan_spec"]["whole_utf8"].encode();need(pin(spec_raw)==q["instruction_plan_spec"]["pin"],"full lexical control relation");S=json.loads(spec_raw)
plan_boundary=I.boundary(vr,S);plan=I.Engine(V,vr,S)
r=F["results"][0];d=r["first_backward"];memory=bytes.fromhex(F["whole_memory_objects"][d["sha256"]]["hex"]);need(pin(memory)=={k:d[k]for k in("bytes","sha256")},"whole first-model snapshot")
class Fast(V.VM):
 def call(self,n,a):return engine.dispatch(self,n,a,super().call)
class Planned(V.VM):
 def call(self,n,a):return engine.dispatch(self,n,a,lambda name,args:plan.call(self,name,args))
a=Fast(functions,memory);b=Planned(functions,memory);c=Planned(functions,memory);target="runtime__normalization_cast_fp8_leaf_r47_v1";args=[1,r["construction"]["published"]["node"],1]
started=time.process_time_ns();x=a.call(target,args);original_cpu=time.process_time_ns()-started
started=time.process_time_ns();y=b.call(target,args);planned_cpu=time.process_time_ns()-started
profile=cProfile.Profile();started=time.process_time_ns();profile.enable();z=c.call(target,args);profile.disable();projected_cpu=time.process_time_ns()-started
need(x==y==z==1 and a.calls==b.calls==c.calls and a.reads==b.reads==c.reads and a.steps==b.steps==c.steps and bytes(a.memory)==bytes(b.memory)==bytes(c.memory)==memory,"complete same helper result/counts/Owner")
stats=pstats.Stats(profile);hot=[]
for (path,line,name),(cc,nc,tt,ct,callers)in sorted(stats.stats.items(),key=lambda x:-x[1][2])[:30]:
 hot.append(dict(path=path,line=line,function=name,primitive_calls=cc,total_calls=nc,own_seconds=tt,cumulative_seconds=ct))
lex=[]
for e in F["lexical_cache"]["complete_proof"]["engines"]:
 lex.append(dict(label=e["label"],regex={k:e["regex"][k]for k in("hits","misses","fallback")},regex_entries=len(e["regex"]["entries"]),attributes={k:e["attributes"][k]for k in("hits","misses","fallback")},attribute_entries=len(e["attributes"]["entries"])))
plan_proof=plan.finish();lex_end=L.finish();pp=engine.finish()
report=dict(schema="r47.fp8-single-original-helper-profile.v1",status="PASS_DIAGNOSTIC_ONLY",source_proof=q["proof"],target=target,args=args,answer=x,owner=pin(memory),calls=a.calls,steps=a.steps,reads=a.reads,v7_unprofiled_cpu_ns=original_cpu,planned_unprofiled_cpu_ns=planned_cpu,projected_profiled_cpu_ns=projected_cpu,instruction_plan_boundary=plan_boundary,instruction_plan_proof=plan_proof,primitive_boundary=primitive_boundary,hotspots=hot,original_complete_lexical_stats=lex,current_lexical_stats=[dict(label=e["label"],regex={k:e["regex"][k]for k in("hits","misses","fallback")},attributes={k:e["attributes"][k]for k in("hits","misses","fallback")})for e in lex_end["engines"]],primitive_calls=pp["fast_calls"],full_model_executed=False,source_gate_executed=False,native_executed=False)
rp=put("REPORT.json",enc(report));print(json.dumps(dict(status="PASS_DIAGNOSTIC_ONLY",report=rp,adapter_controls=len(plan_boundary["controls"]),adapter_negative_controls=len(plan_boundary["negative_controls"]),v7_unprofiled_cpu_ns=original_cpu,planned_unprofiled_cpu_ns=planned_cpu),sort_keys=True),flush=True)
