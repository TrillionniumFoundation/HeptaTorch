"""Full previous/current FE closure inventory with reversible whole bodies."""
import hashlib,json
CHANGED=[
 "dtype_original_graph_node_release","dtype_width","gradient_binding","gradient_unbind",
 "graph_collect_since","graph_node_release","retained_publish_original",
 "retained_row_release_original","scalar_previous_typed_from_wire","storage_capacity",
 "tensor_row_release","tget","to_view_base_release","typed_descriptor","typed_from_wire",
 "typed_load","typed_store","valid"]
CONSTRUCTORS={"typed_descriptor","scalar_previous_typed_descriptor","typed_from_wire","scalar_previous_typed_from_wire"}
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def row(body,S):return dict(identity(body),signature=body.splitlines()[0].decode(),calls=S.calls(body))
def closure(bodies,roots,S):
 todo=list(roots);seen=set()
 while todo:
  name=todo.pop()
  if name in seen:continue
  assert name in bodies,("all callee declarations retained",name)
  seen.add(name);todo.extend(S.calls(bodies[name]))
 return seen
def reconstruct(old,new,part):
 assert part["original"]==identity(old) and part["actual"]==identity(new)
 rebuilt=old.decode()
 for edit in part["edits"]:
  assert rebuilt.count(edit["old"])==1
  rebuilt=rebuilt.replace(edit["old"],edit["new"],1)
 assert rebuilt.encode()==new
 for edit in reversed(part["edits"]):
  assert rebuilt.count(edit["new"])==1
  rebuilt=rebuilt.replace(edit["new"],edit["old"],1)
 assert rebuilt.encode()==old
def prove(actual,canonical,previous,linked,owner,requested,manifest,S):
 assert len(actual)==3950 and len(canonical)==800 and len(previous)==3632 and len(linked)==18
 selected=sorted(set(requested)-S.LEAVES)
 assert len(selected)==97
 old_changed=sorted(n for n in selected if previous[n]!=canonical[n])
 new_changed=sorted(n for n in selected if actual[n]!=canonical[n])
 assert old_changed==S.CHANGED and new_changed==CHANGED
 assert len(set(selected)-set(new_changed))==79
 previous_edits={n:S.whole_edits(canonical[n],previous[n])for n in old_changed}
 assert {n:len(previous_edits[n]["edits"])for n in
   ("retained_publish_original","scalar_previous_typed_from_wire","to_view_base_release")}=={
   "retained_publish_original":2,"scalar_previous_typed_from_wire":1,"to_view_base_release":1}
 assert manifest["selected_original_variants"]==old_changed
 assert manifest["selected_current_variants"]==new_changed
 assert manifest["previous_selected_body_edits"]==previous_edits
 for n in new_changed:
  reconstruct(canonical[n],actual[n],manifest["selected_current_body_edits"][n])
 assert set(manifest["selected_current_body_edits"])==set(new_changed)
 external={name:linked[name]for name in S.LEAVES}
 old_bodies=dict(previous,**external);new_bodies=dict(actual,**external)
 assert not(S.LEAVES&set(previous))and not(S.LEAVES&set(actual))
 old_closure=closure(old_bodies,requested,S);new_closure=closure(new_bodies,requested,S)
 assert len(old_closure)==459,"complete original459 closure preserved as a separate basis"
 assert not old_closure-new_closure,"no old closure name discarded"
 assert manifest["original_closure"]=={n:row(old_bodies[n],S)for n in sorted(old_closure)}
 assert manifest["current_closure"]=={n:row(new_bodies[n],S)for n in sorted(new_closure)}
 additions=new_closure-old_closure
 assert additions==set(manifest["added_declarations"])
 assert manifest["added_declarations"]=={n:row(new_bodies[n],S)for n in sorted(additions)}
 changed=sorted(n for n in old_closure if old_bodies[n]!=new_bodies[n])
 assert set(manifest["changed_existing_closure_whole_edits"])==set(changed)
 for n in changed:
  reconstruct(old_bodies[n],new_bodies[n],manifest["changed_existing_closure_whole_edits"][n])
 pure={}
 for root,original in owner["pure_subtrees_without_descriptor_constructors"].items():
  historical=set(original)|({"rankn_previous_valid"}if "valid"in original else set())
  old_scope=closure(old_bodies,[root],S)
  assert old_scope==historical
  current=closure(new_bodies,[root],S)
  extra={"resize_inplace_geometry_admit_v1"}if "valid"in original else set()
  assert current==historical|extra
  assert not current&CONSTRUCTORS
  assert manifest["pure_subtrees"][root]==dict(
    previous=sorted(old_scope),current=sorted(current),added=sorted(extra))
  pure[root]=dict(original=sorted(old_scope),current=sorted(current),
    explicit_additional_no_constructor_geometry_guard=sorted(extra),
    all_callee_declarations_recursively_checked=True,no_constructor_or_wire_constructor_reachable=True)
 assert set(manifest["pure_subtrees"])==set(pure)
 return dict(schema="heptatorch.fe97-joint-v6-complete-source-closure.v1",
    original_selected_functions=99,original_aggregate_functions=97,original_linked_leaves=2,
    original_selected_variants=old_changed,current_selected_variants=new_changed,
    unchanged_selected_current_bodies={n:identity(actual[n])for n in selected if n not in new_changed},
    original459_closure=manifest["original_closure"],current_complete_closure=manifest["current_closure"],
    explicit_new_declarations=manifest["added_declarations"],
    all_new_declarations_transitively_bound_to_full_actual_source=True,
    all_changed_existing_closure_body_inverses=manifest["changed_existing_closure_whole_edits"],
    all18_current_selected_body_inverses=manifest["selected_current_body_edits"],
    all9_previous_selected_body_inverses=previous_edits,
    pure_constructor_free_closures=pure,original_closure_not_relabelled_as_current=True,
    unknown_names_discarded=False,original_native_predicates_still_required=True,
    source_scope_is_exact_original_two_FE_frames=True,numerical_qualification_transferred=False)
