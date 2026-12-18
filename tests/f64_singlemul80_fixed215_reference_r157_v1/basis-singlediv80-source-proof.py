#!/usr/bin/env python3
"""Full old-source inverses and literal80 single-gradient projection before actual work."""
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
 need(index["schema"]=="heptatorch.f64-singlediv80-r155.reference-source.v1","explicit independent new reference domain")
 need(set(p.name for p in here.iterdir())==set(index["files"])|{"source-index.json"},"entire closed reference source population")
 for name,want in index["files"].items():
  need(Path(name).name==name and not (here/name).is_symlink() and pin((here/name).read_bytes())==want,"whole frozen input "+name)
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
 origin=json.loads((here/"population-origin.json").read_bytes())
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
 actual_raw=(here/"cases.json").read_bytes();actual=json.loads(actual_raw)
 need(actual==expected and pin(actual_raw)==origin["effective"],"all geometry, literal physical bits, lifetimes and only declared flags/action deltas preserved")
 cases=load(here/"cases.py","div48_complete_literal_source_checks")
 need(cases.cases()==expected and cases.POPULATION_SHA256==origin["population_sha256"]
      and [cases.CASES,cases.EVENTS,cases.BACKWARDS,cases.ERRORS]==[80,240,204,20],"entire original bounded input and action checks")
 driver=load(here/"driver.py","div48_full_original_collector_inversion")
 _,collector=driver.verify();need(collector==driver.DERIVATION and collector["complete_original_collect_inverse"],"whole original collect function restored")
 need(len(collector["edits"])==3 and collector["edits"][2]==dict(before='if action in ("backward_saved_error","backward_freed_error"):',after='if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation"):',count=1) and collector["host_numeric_expected_values_computed"] is False,"only explicit operator, graph-name and unsaved-action seed routing substitutions")
 for name,want in json.loads(index_raw)["files"].items():need(pin((here/name).read_bytes())==want,"whole producer reread "+name)
 need((here/"source-index.json").read_bytes()==index_raw,"whole source manifest unchanged")
 return dict(schema="heptatorch.f64-singlediv80.reference-source-admission.r155.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES",
  source_manifest=pin(index_raw),original_basis=BASELINE,full_source_inverses=inverses,collector=collector,
  original_case_ids=origin["selected_original_ids"],population=origin["effective"],cases=80,events=240,backwards=204,errors=20,mutations=24,
  all_literal_geometry_bits_and_original_lifetimes_preserved=True,only_declared_gradient_flags_and_unsaved_action_changed=True,original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved=True,
  expected_numeric_values_Versions_or_layouts_generated=False,Torch_executed_here=False,native_executed_here=False,numerically_qualified=False)
