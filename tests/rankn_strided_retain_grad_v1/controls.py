#!/usr/bin/env python3
"""Retained-gradient handle lifetime and explicit old-endpoint controls."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);return v
native=load(HERE/"native.py","retained2478_lifetime_native")
need=native.need
HOLD_IDS=tuple("retain-all-rank"+rank+"-"+layout+"-v"+version
 for rank in ("05","64") for layout in ("transpose","positive-overlap") for version in ("0","1"))
PRIVATE_IDS=("retain-all-rank05-transpose-v0","retain-all-rank05-transpose-v1",
             "retain-all-rank64-positive-overlap-v0","retain-all-rank64-positive-overlap-v1")
def population(recipes):
 by_id={row["id"]:row for row in recipes}
 need(len(by_id)==1908 and all(key in by_id for key in (*HOLD_IDS,*PRIVATE_IDS)),"complete predeclared12 lifetime controls")
 return [dict(id="held-"+key,profile="held-public-gradient",recipe=by_id[key]) for key in HOLD_IDS]+[
  dict(id="private-"+key,profile="private-intermediate",recipe=by_id[key]) for key in PRIVATE_IDS]
def snapshot_gradient(memory,view,leaf):
 tensor=memory.tensor(view,require_public=False)
 node=memory.node(tensor["node"])
 return None if node[48]==0 else memory.snapshot(memory.node(node[48])[24],leaf,require_public=False)
def stable_gradient(value):
 return {key:value[key] for key in (*native.observer.VALUES,"torch_dtype","shares_storage","identity")}
def setup(run,row):
 s=native.s
 leaf=run.call([s.create(row["leaf"])],"control:plain-leaf")[0]["value"]
 run.alias=None
 if row["mutation"] is not None:
  # Create the same detached ordinary Storage alias through the existing
  # no-AD geometry constructor. No gradient is assigned by the host.
  run.alias=run.call([native.alias_command(leaf,row["leaf"])],"control:detached-alias")[0]["value"]
 run.call([(202,1,1,leaf)],"control:requires-grad")
 seeds=[r["value"] for r in run.call([s.create(g) for g in row["seeds"]],"control:seeds")]
 views=[]
 for index,geometry in enumerate(row["views"]):
  parent=leaf if not views else views[-1]
  views.append(run.call([native.view_command(parent,geometry)],"control:construct-"+str(index))[0]["value"])
 run.call([native.command(8,leaf),*[native.command(8,v) for v in views]],"control:enable-retention")
 owned=[leaf,*([] if run.alias is None else [run.alias]),*seeds,*views]
 run.memory("control:initial-owner").population(owned,owned,include_gradients=True)
 return leaf,seeds,views,owned
def mutate(run,row):
 if row["mutation"] is not None:
  run.call([(204,1,2,run.alias,2,9,0,0)],"control:shared-version-fill")
def reject_old(run,view,seed,label):
 for opcode in (60015,60016):
  status,replies=run.attempt([(opcode,1,2,view,seed,1,0,0)],label+":old-"+str(opcode))
  need(status==7 and not replies,"old endpoint explicitly refuses retained targets with full Owner rollback")
def held_case(run,item,actual):
 row=item["recipe"];leaf,seeds,views,owned=setup(run,row);public=list(owned)
 mutate(run,row)
 differences=[];held=[];snapshots=[];backward=[]
 run.call([native.command(9,leaf)],"control:leaf-retains-false")
 for index,(seed,event) in enumerate(zip(seeds,actual["outcome"]["backward"])):
  label="held:backward-"+str(index)
  before=native.state(run,row,event["before"],leaf,views,seed,owned,public,label+":before",differences)
  reject_old(run,views[-1],seed,label)
  opcode=60017 if index==1 else 60018
  request=(opcode,1,2,views[-1],seed,int(row["retain_graph"][index]),0,0)
  native.prefix(run,[request],label)
  run.call([request],label+":execute")
  after=native.state(run,row,event["after"],leaf,views,seed,owned,public,label+":after",differences)
  memory=run.memory(label+":old-gradients")
  for token,saved in zip(held,snapshots):
   need(stable_gradient(memory.snapshot(token,leaf))==saved,
        "each publicly held old nonleaf gradient keeps all bytes, metadata, Version and Tensor/Storage identities")
  gradient=run.call([native.command(3,views[-1])],label+":acquire-gradient")[0]["value"]
  need(gradient and gradient not in owned,"each retained update publishes a distinct still-live gradient Tensor")
  same=run.call([native.command(3,views[-1])],label+":second-public-reference")[0]["value"]
  need(same==gradient,"repeated gradient getter returns the same live gradient handle")
  memory=run.memory(label+":two-public-references")
  need(memory.tensor(gradient)["public_count"]==2,"full encoded public reference count is two")
  run.call([native.command(7,gradient)],label+":drop-one-reference")
  memory=run.memory(label+":one-public-reference")
  need(memory.tensor(gradient)["public_count"]==1,"dropping one handle retains the other public reference")
  held.append(gradient);owned.append(gradient);public.append(gradient)
  snapshots.append(stable_gradient(memory.snapshot(gradient,leaf)))
  memory.population(owned,public,include_gradients=True)
  step=dict(index=index,opcode=opcode,before=before,after=after,held_handles=list(held),
            held_gradients=[memory.snapshot(token,leaf) for token in held])
  if index==row["clear_gradient_after_backward"]:
   requests=[native.command(4,leaf),*[native.command(4,views[t]) for t in row["retained_view_indices"]]]
   native.prefix(run,requests,label+":clear")
   run.call(requests,label+":clear:execute")
   step["clear"]=native.state(run,row,event["clear_gradient"]["after"],leaf,views,seed,owned,public,label+":clear:after",differences)
   memory=run.memory(label+":cleared-old-gradients")
   for token,saved in zip(held,snapshots):
    need(stable_gradient(memory.snapshot(token,leaf))==saved,"assigning None never mutates a held gradient Tensor")
  backward.append(step)
 need(not differences,"all original four-backward physical/logical/Version comparisons remain exact while old gradients are held")
 run.call([native.command(4,leaf),*[native.command(4,v) for v in views],
  *[native.command(7,v) for v in reversed(views)],native.command(7,leaf),
  *([] if run.alias is None else [(147,1,5,run.alias)]),*[(147,1,5,x) for x in seeds]],"held:drop-graph-and-leaf")
 memory=run.memory("held:independent-gradients");memory.population(held,held)
 live=[]
 for token,saved in zip(held,snapshots):
  t=memory.tensor(token)
  need(all(t[k]==saved[k] for k in native.observer.VALUES),"held gradient bytes survive destruction of the entire source graph")
  need(t["gradient_references"]==t["internal_references"]==0 and t["public_count"]==1,
       "a detached held gradient has exactly its declared public owner")
  live.append(t)
 run.call([native.command(7,g) for g in held],"held:release-gradients")
 run.memory("held:all-reclaimed").population([],[])
 for g in held:run.call([native.command(5,g)],"held:stale-gradient-"+str(g),status=1)
 return dict(id=item["id"],profile=item["profile"],recipe_sha256=native.cases.digest(row),backward=backward,
  surviving_independent_gradients=live,actual_differences=differences,old_endpoint_refusals=8,
  held_gradients=4,all_owners_reclaimed=True,additional_torch_population=False)
def private_case(run,item,actual):
 row=item["recipe"];leaf,seeds,views,owned=setup(run,row);public=list(owned);first,last=views[0],views[-1]
 need(len(views)==2,"fixed private controls contain exactly one intermediate and one child")
 run.call([native.command(7,first)],"private:release-intermediate-public-handle");public.remove(first)
 memory=run.memory("private:retained-by-child");memory.population(owned,public,include_gradients=True)
 intermediate=memory.tensor(first,require_public=False)
 need(intermediate["public_count"]==0 and intermediate["internal_references"]==1
      and not intermediate["retains_grad"] and not intermediate["bound_gradient_node"],
      "released public Tensor drops weak retention while its exact incoming child edge retains geometry")
 for action in (3,5,7,8,9):
  run.call([native.command(action,first)],"private:stale-intermediate-"+str(action),status=1)
 mutate(run,row)
 steps=[]
 for index,seed in enumerate(seeds):
  request=native.command(2,last,seed,int(row["retain_graph"][index]))
  native.prefix(run,[request],"private:backward-"+str(index))
  run.call([request],"private:backward-"+str(index)+":execute")
  memory=run.memory("private:backward-owner-"+str(index))
  if index==0 and row["mutation"] is not None:
   owned.remove(first)
  memory.population(owned,public,include_gradients=True)
  if first in owned:
   value=memory.tensor(first,require_public=False)
   need(value["internal_references"]==1 and not value["retains_grad"] and not value["bound_gradient_node"],
        "private intermediate remains valid without a retained Tensor target")
  steps.append(dict(index=index,leaf=memory.snapshot(leaf,leaf),
   terminal=memory.snapshot(last,leaf),leaf_gradient=snapshot_gradient(memory,leaf,leaf),
   terminal_gradient=snapshot_gradient(memory,last,leaf),
   intermediate_live=first in owned))
  if index==1:
   run.call([native.command(4,leaf),native.command(4,last)],"private:clear-gradients")
 run.call([native.command(4,leaf),native.command(4,last),native.command(7,last),native.command(7,leaf),
  *([] if run.alias is None else [(147,1,5,run.alias)]),*[(147,1,5,x) for x in seeds]],"private:release-all")
 run.memory("private:entire-reclamation").population([],[])
 return dict(id=item["id"],profile=item["profile"],recipe_sha256=native.cases.digest(row),
  private_intermediate=intermediate,backward=steps,all_owners_reclaimed=True,
  additional_torch_population=False,private_branch_is_native_lifetime_control=True)
def execute(run,item,actual):
 return held_case(run,item,actual) if item["profile"]=="held-public-gradient" else private_case(run,item,actual)
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);native.arguments(p)
 p.add_argument("--mode",choices=("native","replay"),required=True);p.add_argument("--native",type=Path)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete isolated lifetime control")
 build=native.bind(a.runtime,a.build_report);recipes=native.cases.cases()
 actual,reference=native.reader.read(a.reference,recipes);refs={row["id"]:value for row,value in zip(recipes,actual)}
 tests=population(recipes);sources={str(p):native.identity(p) for p in set(native.producer_paths())|{Path(__file__),HERE/"replay.py"}}
 a.output.mkdir(parents=True,exist_ok=False);sessions=[];results=[]
 if a.mode=="replay":
  need(a.native is not None,"original native control root required")
  replay=load(HERE/"replay.py","retained2478_lifetime_pure");root=a.native.resolve(strict=True)
  originals=replay.inventory(root);saved=json.loads((root/"report.json").read_bytes())
  need(saved["status"]=="PASS_RETAINED_NATIVE12_HANDLE_LIFETIME_AND_ENDPOINT_CONTROLS"
       and saved["build"]==saved["post_execution_build"]==build and saved["reference"]==reference
       and saved["population_sha256"]==native.cases.digest(tests) and saved["sources"]==sources,
       "all original12 controls, complete same source/image and actual reference")
 for index,item in enumerate(tests):
  name="case-%02d"%index
  if a.mode=="native":
   directory=a.output/name;directory.mkdir();run=native.Runner(a.runtime,directory,owner_cas=True)
  else:
   run=replay.Replay(root/name,build)
  try:result=execute(run,item,refs[item["recipe"]["id"]])
  finally:
   if a.mode=="native":run.finish()
  if a.mode=="native":
   session=dict(directory=name,frames=run.calls,owner_observations=run.owners,rollback_frames=run.rollbacks,
    exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
  else:
   need(result==saved["results"][index],"all original held-gradient and private-graph observations reconstruct exactly")
   session=run.finish(saved["sessions"][index])
  sessions.append(session);results.append(result)
 post=native.bind(a.runtime,a.build_report)
 need(post==build and native.reader.read(a.reference,recipes)[1]==reference,"entire source/image and actual reference unchanged")
 need(all(native.identity(p)==pin for p,pin in sources.items()),"all complete lifetime control producers unchanged")
 report=dict(status="PASS_RETAINED_NATIVE12_HANDLE_LIFETIME_AND_ENDPOINT_CONTROLS" if a.mode=="native" else
  "PASS_COMPLETE_RETAINED12_HANDLE_LIFETIME_RAW_REPLAY",population_sha256=native.cases.digest(tests),
  build=build,post_execution_build=post,reference=reference,sources=sources,results=results,sessions=sessions,
  cases=12,held_gradient_cases=8,private_intermediate_cases=4,old_endpoint_refusals=64,
  public_held_gradients=32,backwards=48,all_owners_reclaimed=True,
  native_executed=a.mode=="native",torch_executed=False,additional_torch_numerical_population=False)
 for key in ("frames","owner_observations","rollback_frames"):report[key]=sum(v[key] for v in sessions)
 if a.mode=="replay":
  need(replay.inventory(root)==originals,"every complete original control file unchanged")
  report.update(original_inventory=originals,complete_original_files=len(originals),
   complete_original_bytes=sum(v["bytes"] for v in originals.values()),
   complete_owner_bytes_read=sum(v["complete_owner_bytes_read"] for v in sessions))
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items() if k not in ("build","post_execution_build","reference","sources","results","sessions","original_inventory")},sort_keys=True))
if __name__=="__main__":main()
