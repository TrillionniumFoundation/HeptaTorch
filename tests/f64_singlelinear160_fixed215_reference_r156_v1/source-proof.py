#!/usr/bin/env python3
"""Full old-source inverses and literal160 single-gradient add/sub projection before actual work."""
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
 need(index["schema"]=="heptatorch.f64-singlelinear160-r156.reference-source.v1","explicit independent new reference domain")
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
      and origin["operations"]==[dict(operation="add",operation_selector=1),dict(operation="sub",operation_selector=2)],
      "complete current operation projection bound to original80")
 linear=[];projection=[]
 for operation,selector in (("add",1),("sub",2)):
  for parent_case in expected:
   need(parent_case["name"].startswith("div/") and parent_case["operation"]=="div"
        and parent_case["operation_selector"]==4,"exact original operation source")
   row=copy.deepcopy(parent_case);changes=[]
   row.update(id=len(linear),name=operation+"/"+parent_case["name"][4:],operation=operation,operation_selector=selector)
   actions=[]
   for event,action in enumerate(parent_case["actions"]):
    if action in ("backward_saved_error","backward_freed_error"):
     changes.append(dict(event=event,original_action=action,action="backward_without_saved",seed_index=1,retain_graph=False))
     action="backward_without_saved"
    actions.append(action)
   need(len(changes)==parent_case["error_events"],"every original expected error action explicitly projected")
   row.update(actions=actions,error_events=0)
   projection.append(dict(id=row["id"],parent_singlediv80_id=parent_case["id"],operation=operation,
    operation_selector=selector,gradient_flags=row["requires_grad"],original_error_events=parent_case["error_events"],
    error_events=0,original_actions=parent_case["actions"],actions=actions,action_changes=changes,
    physical_inputs_unchanged=True,retained=row["retained"],shared_parent=row["shared_parent"]))
   linear.append(row)
 expected=linear
 need(origin["projection"]==projection and len(projection)==160 and sum(len(p["action_changes"]) for p in projection)==40,
      "entire160 operation and unchanged-seed action projection table")
 need([origin[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[160,480,408,0,48,24]
      and origin["mapped_without_saved_actions"]==40 and origin["numeric_expected_values_generated"] is False,
      "all current literal operation/action denominators")
 need(all(a not in ("backward_saved_error","backward_freed_error") for r in expected for a in r["actions"])
      and sum(len(r["actions"]) for r in expected)==480
      and sum(a.startswith("backward_") for r in expected for a in r["actions"])==408
      and sum(a.startswith("mutate_") for r in expected for a in r["actions"])==48
      and sum(a.startswith("release_") for r in expected for a in r["actions"])==24
      and sum(r["error_events"] for r in expected)==0,"all160 exact operations and successful action expectations")
 actual_raw=(here/"cases.json").read_bytes();actual=json.loads(actual_raw)
 need(actual==expected and pin(actual_raw)==origin["effective"],"all geometry, literal physical bits, lifetimes and only declared flags/action deltas preserved")
 cases=load(here/"cases.py","div48_complete_literal_source_checks")
 need(cases.cases()==expected and cases.POPULATION_SHA256==origin["population_sha256"]
      and [cases.CASES,cases.EVENTS,cases.BACKWARDS,cases.ERRORS]==[160,480,408,0],"entire original bounded input and action checks")
 driver=load(here/"driver.py","div48_full_original_collector_inversion")
 _,collector=driver.verify();need(collector==driver.DERIVATION and collector["complete_original_collect_inverse"],"whole original collect function restored")
 need(len(collector["edits"])==3 and collector["edits"][2]==dict(before='if action in ("backward_saved_error","backward_freed_error"):',after='if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved"):',count=1) and collector["host_numeric_expected_values_computed"] is False,"only explicit operator, graph-name and unsaved-action seed routing substitutions")
 for name,want in json.loads(index_raw)["files"].items():need(pin((here/name).read_bytes())==want,"whole producer reread "+name)
 need((here/"source-index.json").read_bytes()==index_raw,"whole source manifest unchanged")
 return dict(schema="heptatorch.f64-singlelinear160.reference-source-admission.r156.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL160_LITERAL_CASES",
  source_manifest=pin(index_raw),original_basis=BASELINE,full_source_inverses=inverses,collector=collector,
  original_case_ids=original80_origin["selected_original_ids"],parent_singlediv80_case_ids=origin["parent_case_ids"],
  complete_parent_source_census=pin(parent_census_raw),original_parent_source_files=34,
  population=origin["effective"],cases=160,events=480,backwards=408,errors=0,mutations=48,releases=24,
  all_literal_geometry_bits_and_original_lifetimes_preserved=True,only_declared_operation_and_no_saved_action_changed=True,original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved=True,
  expected_numeric_values_Versions_or_layouts_generated=False,Torch_executed_here=False,native_executed_here=False,numerically_qualified=False)
