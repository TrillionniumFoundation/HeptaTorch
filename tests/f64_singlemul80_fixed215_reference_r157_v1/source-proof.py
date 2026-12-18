#!/usr/bin/env python3
"""Full old-source inverses and literal80 single-gradient multiplication projection before actual work."""
import copy,hashlib,importlib.util,json
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
BASELINE=json.loads("{\"basis-fixed215-run.py\":{\"bytes\":11388,\"sha256\":\"3524fed9bb8cbac11e39d17756fba9f1b00bed10762d04fb1dd0473dad692504\"},\"basis-fixed215-worker.py\":{\"bytes\":8594,\"sha256\":\"a28e12cef67f1efe0538487d00d982c2ce86f3f8318d4cabae85f3b1785f00d6\"},\"basis-cases96.py\":{\"bytes\":2383,\"sha256\":\"a9f354118950fe62b3c4a46b5e302b602e0de1f7861ec43c3a669592ddc19a15\"},\"basis-cases96.json\":{\"bytes\":86945,\"sha256\":\"3429ff602aaab8279ace3adfa1906f80ddb5e5ba35a1cc632d18c2eea1a6a25d\"},\"basis-f64-reference.py\":{\"bytes\":9668,\"sha256\":\"5b23a0ebb40d80ac8639bb73b55239b2684d5a18d474c0cbd51ba77c57af8f13\"},\"original-snapshot.py\":{\"bytes\":10635,\"sha256\":\"db6498310fad9bb61468efd279a4c25829934007dfd468eb7cadb6945daf97ce\"},\"original-identity.py\":{\"bytes\":5172,\"sha256\":\"cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4\"},\"runtime-profile.py\":{\"bytes\":2192,\"sha256\":\"1a31656f18440fc4e434421ceba4b1368b32276e61de02c062a413100954cbff\"}}")
def verify(here):
 here=Path(here);index_raw=(here/"source-index.json").read_bytes();index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.f64-singlemul80-r157.reference-source.v1","explicit independent new reference domain")
 need(set(p.name for p in here.iterdir())==set(index["files"])|{"source-index.json"},"entire closed reference source population")
 for name,want in index["files"].items():
  need(Path(name).name==name and not (here/name).is_symlink() and pin((here/name).read_bytes())==want,"whole frozen input "+name)
 parent_census_raw=(here/"parent-source-census.json").read_bytes();parent_census=json.loads(parent_census_raw)
 parent_index_raw=(here/"basis-singlediv80-source-index.json").read_bytes()
 need(pin(parent_index_raw)==dict(bytes=4779,sha256="24e1b17401f50920fbcd235bfec6ba086d47839242dbf1e59c45a0df4bb044cb"),"whole immutable original80 source manifest")
 parent_index=json.loads(parent_index_raw)
 need(parent_census["parent_frozen_packet"]==dict(git_blob="72df7349bf6a7d28e2060eead972695bdb07e5c4",bytes=532286,sha256="647cf8da96dddbd4ea1f3f94803889024f4d6840f1003e81b234f1ec389e6ea0")
      and len(parent_census["files"])==34 and set(parent_census["files"])==set(parent_index["files"])|{"source-index.json"},
      "all34 complete original parent sources retained")
 for name,row in parent_census["files"].items():
  wanted=pin(parent_index_raw) if name=="source-index.json" else parent_index["files"][name]
  need(Path(row["path"]).name==row["path"] and row["pin"]==wanted
       and pin((here/row["path"]).read_bytes())==wanted,"whole original80 source identity "+name)
 for name,want in BASELINE.items():need(pin((here/name).read_bytes())==want,"whole immutable original basis "+name)
 proof=json.loads((here/"whole-source-inverses.json").read_bytes());need(set(proof["files"])=={"cases.py","worker.py","run.py"},"complete exact specialization census")
 inverses={}
 for name,row in proof["files"].items():
  old=(here/row["basis"]).read_bytes();effective=(here/name).read_bytes()
  need(pin(old)==row["original"] and pin(effective)==row["effective"],"whole source inverse endpoints "+name)
  restored=effective.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"entire inverse occurrence "+name)
   restored=restored.replace(edit["after"],edit["before"])
  need(restored.encode()==old and row["complete_original_inverse"],"complete original source restored "+name);inverses[name]=row
 prior=json.loads((here/"basis-div48-source-parent-inverses.json").read_bytes())
 need(set(prior["files"])=={"cases.py","driver.py","worker.py","run.py","source-proof.py"},"all five whole inherited div48 source inverses")
 for name,row in prior["files"].items():
  before=(here/row["basis"]).read_bytes();after=(here/("basis-div48-"+name)).read_bytes()
  need(pin(before)==row["original"] and pin(after)==row["effective"],"whole inherited inverse endpoints "+name)
  restored=after.decode()
  for entry in reversed(row["edits"]):
   need(restored.count(entry["after"])==entry["count"],"whole inherited inverse occurrence "+name)
   restored=restored.replace(entry["after"],entry["before"])
  need(restored.encode()==before and row["whole_parent_inverse"],"whole inherited previous source restored "+name)
 inherited80=json.loads((here/"basis-singlediv80-source-parent-inverses.json").read_bytes())
 need(set(inherited80["files"])=={"cases.py","driver.py","worker.py","run.py","source-proof.py"},"all five whole inherited singlediv80 source inverses")
 for name,row in inherited80["files"].items():
  before=(here/row["basis"]).read_bytes();after=(here/("basis-singlediv80-"+name)).read_bytes()
  need(pin(before)==row["original"] and pin(after)==row["effective"],"whole inherited80 inverse endpoints "+name)
  restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"whole inherited80 inverse occurrence "+name)
   restored=restored.replace(edit["after"],edit["before"])
  need(restored.encode()==before and row["whole_parent_inverse"],"whole inherited80 previous source restored "+name)
 parent=json.loads((here/"source-parent-inverses.json").read_bytes())
 need(set(parent["files"])=={"cases.py","driver.py","worker.py","run.py","source-proof.py"},"all five whole immediate source inverses")
 for name,row in parent["files"].items():
  before=(here/row["basis"]).read_bytes();after=(here/name).read_bytes()
  need(pin(before)==row["original"] and pin(after)==row["effective"],"whole immediate inverse endpoints "+name)
  restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"whole immediate inverse occurrence "+name)
   restored=restored.replace(edit["after"],edit["before"])
  need(restored.encode()==before and row["whole_parent_inverse"],"whole previous source restored "+name)
 original_raw=(here/"basis-cases96.json").read_bytes();old=json.loads(original_raw)
 selected=[r for r in old if r["operation"]=="mul" and r["scope"]=="both_grad_same_shape"];need(len(old)==96 and len(selected)==48,"whole original96 and exact48 selected")
 origin=json.loads((here/"basis-singlediv80-population-origin.json").read_bytes())
 need(origin["selected_original_ids"]==[r["id"] for r in selected] and origin["original"]==pin(original_raw),"every original selected case retained")
 expected=copy.deepcopy(selected)
 for index,row in enumerate(expected):
  need(row["name"].startswith("mul/"),"original literal operation name")
  row.update(id=index,name="div/"+row["name"][4:],operation="div",operation_selector=4)
 parent_raw=(here/"basis-div48-cases.json").read_bytes()
 need(json.loads(parent_raw)==expected and pin(parent_raw)==origin["parent_div48"],"whole original-derived48 literal division population")
 retained=[r for r in expected if not r["shared_parent"]]
 need(len(retained)==40 and [r["id"] for r in expected if r["shared_parent"]]==list(range(18,26)),"exact distinct-parent projection")
 projected=[];projection=[]
 for parent_case in retained:
  for side in (0,1):
   row=copy.deepcopy(parent_case);row.update(id=len(projected),name="div/"+("left_grad/" if side==0 else "right_grad/")+parent_case["name"][4:],scope="single_grad_same_shape",requires_grad=([True,False] if side==0 else [False,True]))
   changed=side==0 and parent_case["id"] in (36,39,42,45)
   if changed:
    need(row["error_events"]==1 and row["actions"].count("backward_saved_error")==1,"one complete unsaved mutation event")
    row["actions"]=["backward_after_unsaved_mutation" if a=="backward_saved_error" else a for a in row["actions"]];row["error_events"]=0
   projection.append(dict(id=row["id"],parent_div48_id=parent_case["id"],gradient_side=side,unsaved_mutation_success=changed));projected.append(row)
 expected=projected
 need(projection==origin["projection"] and len(projection)==80,"every declared flag and unsaved-action delta")
 need([origin[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[80,240,204,20,24,12] and origin["actions_changed_only_for_original_left_grad_ids"]==[36,39,42,45] and origin["numeric_expected_values_generated"] is False,"all source population counters and exact unsaved dependency domain")
 parent80_raw=(here/"basis-singlediv80-cases.json").read_bytes()
 need(json.loads(parent80_raw)==expected and pin(parent80_raw)==origin["effective"],
      "whole original80 projection and every original field preserved")
 original80_origin=origin;origin=json.loads((here/"population-origin.json").read_bytes())
 need(origin["parent_singlediv80"]==pin(parent80_raw)
      and origin["parent_population_origin"]==pin((here/"basis-singlediv80-population-origin.json").read_bytes())
      and origin["original"]==original80_origin["original"] and origin["parent_case_ids"]==list(range(80))
      and origin["operations"]==[dict(operation="mul",operation_selector=3)],
      "complete current multiplication projection bound to original80")
 multiplied=[];projection=[]
 for parent_case in expected:
  need(parent_case["name"].startswith("div/") and parent_case["operation"]=="div"
       and parent_case["operation_selector"]==4 and parent_case["requires_grad"] in ([True,False],[False,True]),
       "exact original single-gradient operation source")
  row=copy.deepcopy(parent_case);saved=[parent_case["requires_grad"][1],parent_case["requires_grad"][0]]
  need(sum(saved)==1,"exactly the opposite operand is a Saved multiplication dependency")
  mutated=[False,False];freed=False;errors=0;changes=[];actions=[]
  row.update(name="mul/"+parent_case["name"][4:],operation="mul",operation_selector=3)
  for event,action in enumerate(parent_case["actions"]):
   if action=="mutate_left":mutated[0]=True
   if action=="mutate_right":mutated[1]=True
   dirty=any(saved[side] and mutated[side] for side in (0,1));current=action
   if action=="backward_saved_error":
    need(any(mutated),"one actual preceding mutation for a Saved expectation")
    if not dirty:
     current="backward_after_unsaved_mutation"
     changes.append(dict(event=event,original_action=action,action=current,seed_index=1,retain_graph=False));freed=True
    else:errors+=1
   elif action=="backward_after_unsaved_mutation":
    need(any(mutated) and not dirty and not freed,"all previous unsaved mutation actions remain successful");freed=True
   elif action=="backward_freed_error":
    need(freed and any(saved),"original freed-Saved error expectation retained");errors+=1
   elif action.startswith("backward_"):
    need(not dirty and not freed,"every original successful backward still has valid Saved dependencies")
    seed=0 if action=="backward_free" else int(action.rsplit("_",1)[1])
    if action=="backward_free" or seed>=2:freed=True
   actions.append(current)
  need(errors==parent_case["error_events"]-len(changes),"only opposite-gradient unsaved mutation error changes")
  row.update(actions=actions,error_events=errors)
  projection.append(dict(id=row["id"],parent_singlediv80_id=parent_case["id"],operation="mul",operation_selector=3,
   gradient_flags=row["requires_grad"],saved_operands=saved,original_actions=parent_case["actions"],actions=actions,
   original_error_events=parent_case["error_events"],error_events=errors,action_changes=changes,
   physical_inputs_unchanged=True,retained=row["retained"],shared_parent=row["shared_parent"]))
  multiplied.append(row)
 expected=multiplied
 need(origin["projection"]==projection and len(projection)==80 and sum(len(p["action_changes"]) for p in projection)==4,
      "entire80 operator, Saved dependency and unchanged-seed action projection table")
 changed=[p["id"] for p in projection if p["action_changes"]]
 need(changed==origin["actions_changed_only_for_right_grad_unsaved_cases"]==[59,65,71,77]
      and all(p["gradient_flags"]==[False,True] and "mutate_right" in p["actions"] and "mutate_left" not in p["actions"]
              for p in projection if p["action_changes"]),"only four right-gradient unsaved-right mutations change")
 need(origin["prior_unsaved_cases_preserved"]==[56,62,68,74]
      and all(projection[i]["actions"]==projection[i]["original_actions"] for i in (56,62,68,74)),
      "all four previous left-gradient unsaved-left actions unchanged")
 need(origin["both_mutation_saved_error_cases_preserved"]==[60,61,72,73]
      and all(projection[i]["actions"]==projection[i]["original_actions"] and projection[i]["error_events"]==1
              for i in (60,61,72,73)),"both-source mutations still reject through the actual Saved side")
 need(origin["freed_saved_error_cases_preserved"]==[66,67,78,79]
      and all(projection[i]["actions"]==projection[i]["original_actions"] and projection[i]["error_events"]==1
              for i in (66,67,78,79)),"all original freed-Saved errors remain")
 need([origin[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[80,240,204,16,24,12]
      and origin["mapped_unsaved_mutation_actions"]==4 and origin["numeric_expected_values_generated"] is False,
      "all current literal multiplication/action denominators")
 need(sum(len(r["actions"]) for r in expected)==240
      and sum(a.startswith("backward_") for r in expected for a in r["actions"])==204
      and sum(a.startswith("mutate_") for r in expected for a in r["actions"])==24
      and sum(a.startswith("release_") for r in expected for a in r["actions"])==12
      and sum(r["error_events"] for r in expected)==16
      and sum(a=="backward_saved_error" for r in expected for a in r["actions"])==12
      and sum(a=="backward_freed_error" for r in expected for a in r["actions"])==4,
      "all80 exact operations, twelve Saved errors and four freed errors")
 actual_raw=(here/"cases.json").read_bytes();actual=json.loads(actual_raw)
 need(actual==expected and pin(actual_raw)==origin["effective"],"all geometry, literal physical bits, lifetimes and only declared flags/action deltas preserved")
 cases=load(here/"cases.py","div48_complete_literal_source_checks")
 need(cases.cases()==expected and cases.POPULATION_SHA256==origin["population_sha256"]
      and [cases.CASES,cases.EVENTS,cases.BACKWARDS,cases.ERRORS]==[80,240,204,16],"entire original bounded input and action checks")
 driver=load(here/"driver.py","div48_full_original_collector_inversion")
 _,collector=driver.verify();need(collector==driver.DERIVATION and collector["complete_original_collect_inverse"],"whole original collect function restored")
 need(len(collector["edits"])==3 and collector["edits"][2]==dict(before='if action in ("backward_saved_error","backward_freed_error"):',after='if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation"):',count=1) and collector["host_numeric_expected_values_computed"] is False,"only explicit operator, graph-name and unsaved-action seed routing substitutions")
 for name,want in json.loads(index_raw)["files"].items():need(pin((here/name).read_bytes())==want,"whole producer reread "+name)
 need((here/"source-index.json").read_bytes()==index_raw,"whole source manifest unchanged")
 return dict(schema="heptatorch.f64-singlemul80.reference-source-admission.r157.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES",
  source_manifest=pin(index_raw),original_basis=BASELINE,full_source_inverses=inverses,collector=collector,
  original_case_ids=original80_origin["selected_original_ids"],parent_singlediv80_case_ids=origin["parent_case_ids"],
  complete_parent_source_census=pin(parent_census_raw),original_parent_source_files=34,
  population=origin["effective"],cases=80,events=240,backwards=204,errors=16,mutations=24,releases=12,
  all_literal_geometry_bits_and_original_lifetimes_preserved=True,only_declared_operation_and_unsaved_dependency_action_changed=True,original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved=True,
  expected_numeric_values_Versions_or_layouts_generated=False,Torch_executed_here=False,native_executed_here=False,numerically_qualified=False)
