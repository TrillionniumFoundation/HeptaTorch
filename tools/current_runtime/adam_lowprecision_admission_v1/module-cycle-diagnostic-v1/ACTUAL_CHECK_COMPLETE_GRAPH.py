#!/usr/bin/env python3
"""Read complete old/new64 units to locate provider cycles; no sourceVM/native execution."""
import hashlib,importlib.util,json,resource,signal,time
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
BASE=ROOT/"root-f64-adam-rank64-v1/v2/source-v1/package"
CANDIDATE=ROOT/"owner/adam-lowprecision-admission-v1/actual-source-v4/result/package"
OUTPUT=ROOT/"owner/adam-lowprecision-admission-v1/module-cycle-diagnostic-v1/REPORT.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
 bp=BASE/"tools/current_runtime/build.py";bb=bp.read_bytes();need(pin(bb)["sha256"]=="6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251","original builder")
 sp=importlib.util.spec_from_file_location("B",bp);B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
 result=dict(schema="heptatorch.adam-lowprecision.complete-module-cycle-diagnostic.v1",status="PASS_DIAGNOSED_EXISTING_SOURCE_FAILURE",builder=pin(bb),native_executed=False,source_VM_executed=False,source_gate_pass=False)
 for role,root in(("parent",BASE),("candidate",CANDIDATE)):
  mp=root/"source82/tools/current_runtime/source/manifest.json";mb=mp.read_bytes();M=json.loads(mb);units={};providers={};rows=[]
  for e in M["units"]:
   raw=(mp.parent/e["path"]).read_bytes();need(pin(raw)["sha256"]==e["sha256"],"unit source pin");p=B.parse_source(raw,unit=True);units[e["name"]]=p
   for name in p["exports"]:
    need(name not in providers,"unique provider");providers[name]=e["name"]
   rows.append(dict(name=e["name"],path=e["path"],content=pin(raw),definitions=len(p["definitions"]),declarations=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"]))
  graph={name:sorted({providers[n]for n in p["imports"]})for name,p in units.items()}
  resolved=set();layers=[]
  while True:
   ready=sorted(n for n,deps in graph.items()if n not in resolved and set(deps)<=resolved)
   if not ready:break
   layers.append(ready);resolved.update(ready)
  unresolved=set(units)-resolved;edges=[]
  for source in sorted(unresolved):
   p=units[source]
   for target in sorted(set(graph[source])&unresolved):
    imports=sorted(n for n in p["imports"]if providers[n]==target)
    users={n:sorted(fn for fn,calls in p["calls"].items()if n in calls)for n in imports}
    edges.append(dict(source=source,target=target,imports=imports,calling_functions=users))
  index=0;stack=[];on=set();indices={};low={};scc=[]
  def visit(v):
   nonlocal index
   indices[v]=low[v]=index;index+=1;stack.append(v);on.add(v)
   for w in graph[v]:
    if w not in indices:visit(w);low[v]=min(low[v],low[w])
    elif w in on:low[v]=min(low[v],indices[w])
   if low[v]==indices[v]:
    component=[]
    while True:
     w=stack.pop();on.remove(w);component.append(w)
     if w==v:break
    if len(component)>1:scc.append(sorted(component))
  for v in sorted(graph):
   if v not in indices:visit(v)
  result[role]=dict(manifest=pin(mb),all64=rows,complete_graph=graph,resolved_layers=layers,unresolved=sorted(unresolved),strongly_connected_components=sorted(scc),unresolved_edges=edges)
 need(not result["parent"]["unresolved"]and result["candidate"]["strongly_connected_components"],"exact existing cycle observed")
 result.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();OUTPUT.parent.mkdir(parents=True,exist_ok=True)
 with OUTPUT.open("xb")as f:f.write(raw)
 need(OUTPUT.read_bytes()==raw,"whole diagnostic readback")
 print(json.dumps({"report":pin(raw),"parent_resolved":len(resolved)if not result["parent"]["unresolved"]else 0,"candidate_SCC":result["candidate"]["strongly_connected_components"],"CPU_seconds":result["CPU_seconds"],"wall_seconds":result["wall_seconds"],"edges":[e for e in result["candidate"]["unresolved_edges"]if any(e["source"]in c and e["target"]in c for c in result["candidate"]["strongly_connected_components"])]},sort_keys=True))
if __name__=="__main__":main()

