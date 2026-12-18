#!/usr/bin/env python3
"""Independently enumerate the requested80-case test projection; data only."""
import argparse, collections, copy, hashlib, json
from pathlib import Path

ORIGINAL = (43245, "4a0ce85dbb3aa90a913126649ed201bec62ea62ced4c6f852292f59a7dbf77a5")
CHANGED = {36, 39, 42, 45}
def need(ok, text):
    if not ok: raise ValueError(text)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
def count(cases):
    action_counts=collections.Counter(a for r in cases for a in r["actions"])
    return dict(cases=len(cases),events=sum(action_counts.values()),
      backwards=sum(v for k,v in action_counts.items() if k.startswith("backward_")),
      errors=sum(r["error_events"] for r in cases),
      mutations=sum(v for k,v in action_counts.items() if k.startswith("mutate_")),
      releases=sum(v for k,v in action_counts.items() if k.startswith("release_")),
      actions=dict(sorted(action_counts.items())))
def main():
    p=argparse.ArgumentParser();p.add_argument("--cases",required=True);p.add_argument("--output",required=True);args=p.parse_args()
    raw=Path(args.cases).read_bytes();need((len(raw),pin(raw)["sha256"])==ORIGINAL,"whole immutable original48 literal cases")
    old=json.loads(raw);need(len(old)==48 and [r["id"] for r in old]==list(range(48)),"all original48 IDs/order")
    need(all(r["operation"]=="div" and r["operation_selector"]==4 and r["requires_grad"]==[True,True] for r in old),"unchanged original division domain")
    excluded=[r for r in old if r["shared_parent"]]
    need([r["id"] for r in excluded]==list(range(18,26)),"exact eight shared-parent cases excluded")
    kept=[r for r in old if not r["shared_parent"]];need(len(kept)==40,"forty distinct-parent cases")
    rows=[];planned=[];changed=[];constant_release=[]
    for origin in kept:
        for side,flags in (("left_only",[True,False]),("right_only",[False,True])):
            derived=copy.deepcopy(origin);derived["requires_grad"]=flags
            overrides={}
            if side=="left_only" and origin["id"] in CHANGED:
                need("mutate_left" in origin["actions"] and "mutate_right" not in origin["actions"]
                     and origin["actions"].count("backward_saved_error")==1
                     and origin["error_events"]==1,"exact original single unsaved operand mutation")
                derived["actions"]=["backward_after_unsaved_mutation" if a=="backward_saved_error" else a for a in origin["actions"]]
                derived["error_events"]-=1
                overrides["backward_after_unsaved_mutation"]=dict(seed_index=1,retain=False,
                    changed_error_expectation=True,actual_new_Torch_reference_required=True)
                changed.append(dict(original_case_id=origin["id"],gradient_side=side))
            # Identity/name/scope are intentionally kept as original metadata in
            # this independent comparison table, not an executable new case list.
            allowed={"requires_grad"}
            if overrides:allowed|={"actions","error_events"}
            need(set(derived)==set(origin),"no omitted original field")
            need(all(derived[k]==origin[k] for k in origin if k not in allowed),"all remaining literal fields preserved")
            need(derived["tensors"]==origin["tensors"],"all physical tensor bytes/layout preserved")
            if origin["id"] in (38,44):
                need(derived["error_events"]==1 and "backward_saved_error" in derived["actions"]
                     and "mutate_left" in derived["actions"] and "mutate_right" in derived["actions"],
                     "right Saved mutation still requires original error")
            for action in origin["actions"]:
                subjects = [0,1] if action=="release_both" else [0] if action=="release_left" else [1] if action=="release_right" else []
                for subject in subjects:
                    if not flags[subject]:
                        constant_release.append(dict(original_case_id=origin["id"],gradient_side=side,
                            action=action,subject=subject,reference_released_subject_remains_None=True,
                            last_native_snapshot_is_not_a_new_reference_observation=True))
            rows.append(dict(original_case_id=origin["id"],gradient_side=side,
                original_case=origin,projected_control_case=derived,explicit_backward_overrides=overrides))
            planned.append(derived)
    totals=count(planned)
    need({k:totals[k] for k in ("cases","events","backwards","errors","mutations","releases")}==
         dict(cases=80,events=240,backwards=204,errors=20,mutations=24,releases=12),"complete planned denominator")
    need(len(changed)==4 and {r["original_case_id"] for r in changed}==CHANGED,"only four intentional error changes")
    need(len(constant_release)==8,"all no-gradient released-subject positions")
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    projection=encoded(rows);(output/"complete80-projection.json").write_bytes(projection)
    report=dict(schema="heptatorch.division-single-gradient80-independent-data-projection.r155.v1",
      status="PASS_COMPLETE_LITERAL_PROJECTION_AND_PLANNED_DENOMINATORS",
      original_cases=pin(raw),original_counts=count(old),kept_counts=count(kept),
      excluded_original_ids=[r["id"] for r in excluded],planned_counts=totals,
      exact_control_changes=changed,changed_control_semantics=dict(seed_index=1,retain=False),
      released_no_gradient_subjects=constant_release,complete_projection=pin(projection),
      original_physical_tensors_and_other_fields_preserved=True,
      both_operand_mutations_in_38_44_remain_errors=True,
      newly_observed_numeric_values=False,expected_numeric_values_computed=False,
      native_executed=False,Torch_executed=False,qualification_transferred=False,
      limitations=[
        "This table is an independent projection specification, not a runnable newly identified native case list.",
        "80/240/204/20/24/12 are planned counts, not observed current-image or Torch outcomes.",
        "The four success expectations still require actual new fixed-reference execution.",
        "Original collector None for a released no-gradient subject must remain None; any native-only last-snapshot check must be explicitly separate.",
        "No current runtime, descriptor, Saved lifetime, or numerical qualification is granted."])
    (output/"report.json").write_bytes(encoded(report))
    print(json.dumps(dict(status=report["status"],planned_counts=totals,exact_control_changes=changed,
      no_gradient_released_subject_positions=len(constant_release)),sort_keys=True))
if __name__=="__main__":main()
