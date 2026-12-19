#!/usr/bin/env python3
"""Inventory exact named descriptor-offset writers in immutable actual3838."""
from pathlib import Path
import argparse,hashlib,json,re
SOURCE=(12576479,"59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")
INC=("binary_saved_retain_one","to_view_root_retain","dtype_mask_retain","history_accumulator_retain")
DEC=("binary_saved_release","to_view_base_release","mixed_original_mask_release","history_accumulator_release")
READERS=("graph_node_release","graph_audit","ua2019_scalar_previous_dtype_audit","ua2077_scalar_previous_dtype_audit","f64ad_global_dtype_audit","halfclone2806_global_dtype_audit")
SUPPORT=("node_retain","node_release","record_body","history_original_record","mixed_original_record","view_previous_record","binary_saved_bind","binary_saved_base","binary_saved_audit","typedclone2711_leaf_census","typedclone2711_owner_census","typedclone2711_child_view_unsupported","private_tensor","so_saved_live","to_view_base_node","saved_create","saved_base","f32savedfill3836_metadata","f32savedfill3838_incoming_valid")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
 a=argparse.ArgumentParser();a.add_argument("--source",required=True);a.add_argument("--output",required=True);a=a.parse_args()
 raw=Path(a.source).read_bytes();assert (len(raw),hashlib.sha256(raw).hexdigest())==SOURCE
 bodies={m.group(1):m.group(0) for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw.decode(),re.M|re.S)};assert len(bodies)==3838
 candidates={n:q for n,q in bodies.items() if '{"value":600}' in q and ('"function":"putw"' in q or 'buffer.store(' in q)}
 assert set(candidates)==set(INC+DEC+READERS)
 inventory=[]
 for n,q in sorted(candidates.items()):
  constants=set(re.findall(r'^  (\w+):u64 = const\(\) \{"value":600\}',q,re.M))
  addr=[]
  for dst,x,y in re.findall(r'^  (\w+):u64 = int.add.wrap\((\w+),(\w+)\)',q,re.M):
   if x in constants or y in constants:addr.append(dst)
  writes=[]
  for match in re.finditer(r'^  [^\n]*call\(([^)]*)\) \{"function":"putw"\}',q,re.M):
   args=match.group(1).split(",")
   if args[1] in addr:writes.append({"line":q[:match.start()].count("\n")+1,"statement":match.group(0)})
  assert bool(writes)==(n in INC+DEC),(n,writes)
  if n in INC:assert '"function":"node_retain"' in q
  if n in DEC:assert '"function":"node_release"' in q
  inventory.append({"function":n,**pin(q.encode()),"classification":"increment_600_and_208" if n in INC else "decrement_600_and_208" if n in DEC else "reads_600_writes_other_fields","direct_offset600_writes":writes})
 kinds=[
  {"retainer":"binary_saved_retain_one","release":"binary_saved_release","owner_locator":"32-byte private payload owned through +584/+592, two (node, incarnation) entries; Saved IDs +280/+288","counted_target_fields":{"208":1,"600":1},"required_identity":"private_tensor(node,incarnation), Saved live, exact storage/version object identity"},
  {"retainer":"to_view_root_retain","release":"to_view_base_release","owner_locator":"child +640 root node, +648 root incarnation, +656 version snapshot, +664 flags","counted_target_fields":{"208":1,"600":1},"required_identity":"root incarnation, shared storage/version object, valid view flags"},
  {"retainer":"dtype_mask_retain","release":"mixed_original_mask_release","owner_locator":"descriptor +584 mask node and +592 mask incarnation","counted_target_fields":{"208":1,"600":1},"required_identity":"private_tensor(mask,incarnation)"},
  {"retainer":"history_accumulator_retain","release":"history_accumulator_release","owner_locator":"descriptor +608 accumulator target and +624 incarnation","counted_target_fields":{"208":1,"600":1},"required_identity":"history_accumulator_target and matching incarnation"},
 ]
 selected=set(candidates)|set(SUPPORT)
 assert selected<=bodies.keys()
 report={
  "schema":"actual3838-offset600-producer-census-independent-review-v1","status":"PASS_COMPLETE_NAMED_WRITER_SOURCE_REVIEW_ONLY",
  "source":pin(raw),"whole_functions":3838,"candidate_count":14,"actual_named_increment_functions":list(INC),"actual_named_decrement_functions":list(DEC),
  "inventory":inventory,"retainer_kinds":kinds,
  "source_derived_mul_self":{"scope":"Creation-path arithmetic for a successful live tracked F32 mul-self, not a private runtime memory observation.",
   "record_body_graph_parent_node_retains":2,"history_original_record_leaf_edges":2,"binary_saved_bind_slot_retains":2,
   "predicted_descriptor_fields":{"88":2,"600":2,"208":4},"existing_rejections":["incoming requires field88==field208","metadata requires field600==0"]},
  "mixed_reference_distinction":{"source_derived_counts":{"graph_edges":2,"binary_saved_slots":2,"geometric_child_views":1,"field88":2,"field600":3,"field208":5},
   "scope":"Illustrative valid reference counts from the independent producer definitions; not an observed new native case.",
   "why_sum_is_insufficient":"field208==field88+field600 holds with an actual extra child view, mask, or accumulator retain. The new fill admission must additionally match every counted field600 reference to a permitted Saved payload identity and reject any unmatched extra retain."},
  "existing_census_limits":[
   "typedclone2711_leaf_census independently counts copy edges and view roots, expects field600==view roots, and does not admit binary Saved ownership.",
   "typedclone2711_owner_census likewise binds field600 to view roots and exact storage/version ownership; it is not a drop-in Saved census.",
   "binary_saved_audit validates both private payload slots, Saved liveness, incarnation order, storage/version object identity, storage offset, and flag56, but writes scratch field616 for its full-audit protocol.",
   "A readonly derivative must preserve those identity checks and replace the scratch accumulation with local counting.",
   "Saved version history is intentionally not required to equal the current version by binary_saved_audit; mutating under no_grad must leave the Saved backward version rejection intact.",
  ],
  "limits":[
   "This is an exhaustive scan of the exact named literal-offset600 mutation candidates in this source, with full function bodies preserved.",
   "Generic descriptor allocation/zeroing and generic byte stores are not classified as ownership retain operations.",
   "No candidate HIA repair, native execution, fixed-reference collection, or numerical qualification was performed.",
  ],
  "support":{n:pin(bodies[n].encode()) for n in sorted(selected)}
 }
 out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
 for name,b in (("report.json",enc(report)),("complete-writer-and-census-bodies.json",enc({n:bodies[n] for n in sorted(selected)}))):
  p=out/name
  with p.open("xb") as f:f.write(b)
  p.chmod(0o644);assert p.read_bytes()==b
 print(json.dumps({"status":report["status"],"report":pin((out/"report.json").read_bytes()),"complete_functions":len(selected)},sort_keys=True))
if __name__=="__main__":main()

