#!/usr/bin/env python3
"""Independent whole-body/Owner-boundary static review; does not execute HIA."""
import hashlib,json,os,re,resource,signal,time
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/peer-lowrank-bridge-v1")
SOURCE=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/source-result-v1/package/source82/tools/current_runtime/source/runtime.hepta")
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);T=time.monotonic();CPU=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return pin(b)
def physical(p):
 s=p.stat();return(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
assert os.nice(0)==19
a=physical(SOURCE);raw=SOURCE.read_bytes();assert pin(raw)["sha256"]=="c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1"
starts=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M));bodies={m[1].decode():raw[m.start():(starts[i+1].start()if i+1<len(starts)else len(raw))].decode()for i,m in enumerate(starts)};assert len(bodies)==4711
pr=(ROOT/"PATCH.json").read_bytes();assert pin(pr)==dict(bytes=46397,sha256="bb495fb2eaa0f95b13cd9de668c85d5dbc55a83c4969a4f9efc15cf262a4efe2",git_blob_sha="40addc35dfedaafa5ccd17c388e8f3a364053e75");patch=json.loads(pr)
checks=[];relations=[]
def check(v,m):assert v,m;checks.append(m)
def reverse_relation(before,after,edits,name):
 t=before
 for e in edits:check(t.count(e["before"])==1,"unique forward:"+name);t=t.replace(e["before"],e["after"],1)
 check(t==after,"full forward:"+name)
 for e in reversed(edits):check(t.count(e["after"])==1,"unique reverse:"+name);t=t.replace(e["after"],e["before"],1)
 check(t==before,"full reverse:"+name)
 relations.append(dict(name=name,before=pin(before.encode()),after=pin(after.encode()),edits=edits))
check(len(patch["changed"])==1 and len(patch["new_functions"])==4 and len(patch["complete_body_derivations"])==3,"exact one+four population")
new=dict(bodies)
for x in patch["changed"]:
 check(bodies[x["name"]]==x["before"],"whole before matches actual c8:"+x["name"]);reverse_relation(x["before"],x["after"],x["edits"],x["name"]);new[x["name"]]=x["after"]
 check(x["before"].splitlines()[0]==x["after"].splitlines()[0],"unchanged backward ABI")
for d in patch["complete_body_derivations"]:
 check(bodies[d["source"]]==d["before"],"complete original clone source:"+d["source"]);reverse_relation(d["before"],d["after"],d["edits"],d["source"])
 name=re.match(r"fn ([^(]+)",d["after"])[1];check(next(x["body"]for x in patch["new_functions"]if x["name"]==name)==d["after"],"derived new body bound:"+name)
for x in patch["new_functions"]:
 check(x["name"]not in new and pin(x["body"].encode())==x["content"],"exact new body:"+x["name"]);new[x["name"]]=x["body"]
check(sum(new[k]!=v for k,v in bodies.items())==1,"all4710 other old bodies unchanged")
def calls(body):return re.findall(r'^\s+[^\n]* = call\([^)]*\) \{"function":"([^"]+)"\}',body,re.M)
graph={name:calls(body)for name,body in new.items()}
roots=[x["name"]for x in patch["new_functions"]];seen=set();missing=set();pending=list(roots)
while pending:
 name=pending.pop()
 if name in seen:continue
 seen.add(name)
 if name not in graph:missing.add(name);continue
 pending.extend(graph[name])
active=set();done=set()
def visit(name):
 if name in done or name in missing:return
 check(name not in active,"acyclic reachable call:"+name);active.add(name)
 for callee in graph[name]:visit(callee)
 active.remove(name);done.add(name)
for name in roots:visit(name)
wanted=["r45_ad_leaf_valid","strided60015_leaf_valid","strided60015_gradient_valid","strided60015_binding_valid","strided60015_add_gradient","gradient_reference_retain","r45_view_ad_target","stridedretain60025_refresh","stridedretain60025_contribution","native_gradient_layout_record_v1","version_can_bump","bump_version"]
check(all(n in bodies for n in wanted),"all requested original Owner predicates present")
selected=set(wanted)
for n in wanted:selected.update(c for c in graph[n]if c in bodies)
context=dict(schema="heptatorch.lowrank-gradient-bridge.independent-complete-original-context.v1",runtime=pin(raw),patch=pin(pr),complete_functions=[dict(name=n,body=bodies[n],content=pin(bodies[n].encode()),calls=graph[n])for n in sorted(selected)],reachable_from_new_helpers=sorted(seen),unresolved_original_external_providers=sorted(missing))
cp=put(ROOT/"COMPLETE_CONTEXT.json",enc(context))
assert SOURCE.read_bytes()==raw and physical(SOURCE)==a
used=time.process_time()-CPU;wall=time.monotonic()-T;assert used<=10 and wall<=15
report=dict(schema="heptatorch.lowrank-gradient-bridge.independent-complete-source-relation-check.v1",status="PASS_STATIC_COMPLETE_RELATION",patch=pin(pr),parent_runtime=pin(raw),checks=checks,check_count=len(checks),relations=relations,context=cp,closure_functions=len(seen),unresolved_original_external_providers=sorted(missing),limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),CPU_seconds=used,wall_seconds=wall,all_original_files_unchanged=True,VM_native_Torch_or_malformed_inputs_executed=False)
rp=put(ROOT/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rp,context=cp,closure_functions=len(seen),unresolved=sorted(missing),CPU_seconds=used,wall_seconds=wall)),flush=True)
