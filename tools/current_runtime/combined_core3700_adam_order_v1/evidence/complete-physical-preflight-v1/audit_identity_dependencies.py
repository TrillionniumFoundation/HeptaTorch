import hashlib,json
from pathlib import Path
ROOT=Path("/tmp/heptatorch-contract-gaps-adam-tail3700-v1/source-proof-readback-v1")
raw=(ROOT/"source-admission.json").read_bytes()
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
expected={"bytes":1852008,"sha256":"4aa61f33a5429ef08d848a5252c43c45b8bd967dc61fe8fa35344d131d9c4a1e"}
need(pin(raw)==expected,"entire original7261 source proof")
d=json.loads(raw);need(encode(d)==raw,"complete canonical producer serialization")
def at(path):
 v=d
 for k in path:v=v[k]
 return v
def references(v,want,path=()):
 found=[]
 if isinstance(v,dict):
  if v.get("bytes")==want["bytes"] and v.get("sha256")==want["sha256"]:
   found.append({"path":list(path),"complete_value":v})
  for k,x in v.items():found+=references(x,want,path+(k,))
 elif isinstance(v,list):
  for i,x in enumerate(v):found+=references(x,want,path+(i,))
 return found
specs=[
 ("new_partition",["complete_original_partition_report"],["partition_report_identity"]),
 ("old_mse_partition",["complete_original_common3700_source_proof","complete_MSE_source_proof","complete_original_partition_report"],
  ["complete_original_common3700_source_proof","complete_MSE_source_proof","partition_report_identity"]),
 ("old_common_partition",["complete_original_common3700_source_proof","complete_original_partition_report"],
  ["complete_original_common3700_source_proof","partition_report_identity"]),
 ("old_mse_source",["complete_original_common3700_source_proof","complete_MSE_source_proof"],
  ["complete_original_common3700_source_proof","MSE_source_proof_identity"]),
 ("old_common_source",["complete_original_common3700_source_proof"],["original_common3700_source_proof_identity"]),
 ("old_common_physical",["complete_original_common3700_physical_admission"],["original_common3700_physical_identity"]),
 ("fixed_patch",["complete_focused_patch_proof"],["focused_patch_proof_identity"])]
rows=[]
children=ROOT/"actual-embedded-children";children.mkdir(exist_ok=False)
for label,path,identity in specs:
 b=encode(at(path));wanted=pin(b);need(at(identity)==wanted,"complete actual embedded child identity "+label)
 matches=references(d,wanted);need(matches,"actual identity reference exists")
 (children/(label+".json")).write_bytes(b)
 rows.append({"label":label,"whole_subreport_path":path,"actual_complete_canonical_bytes":wanted,
  "producer_identity_path":identity,"all_exact_identity_references_in_original_source_proof":matches,
  "physical_output_reread_remains_required":True})
inventory=json.loads((ROOT/"output-path-field-inventory.json").read_bytes())
groups={}
for row in inventory["occurrences"]:
 path=tuple(row.get("parent",row.get("path",[])))
 key=json.dumps(path,separators=(",",":"));groups.setdefault(key,{"field_container":list(path),"kind":row["kind"],"count":0})["count"]+=1
report={"schema":"heptatorch.adam-order3700.actual-path-identity-analysis.v1",
 "status":"PASS_ACTUAL_COMPLETE_CHILD_IDENTITIES_ONLY","original_complete_source_proof":expected,
 "exact_output_root":inventory["output_root"],"path_occurrence_count":len(inventory["occurrences"]),
 "exact_path_field_groups":list(groups.values()),"actual_child_reports":rows,
 "fixed_unchanged_partition_stdout":[{"path":path[:-1]+["partition_stdout"],"complete_value":at(path[:-1])["partition_stdout"]}
   for label,path,identity in specs if label.endswith("_partition")],
 "is_a_comparison_allowlist":False,
 "does_not_authorize_source_object_native_or_mode_changes":True,
 "required_consumer_order":["Read and pin both complete raw reports independently.",
  "For each explicitly admitted child, first require its recorded identity equals its actual complete raw child bytes.",
  "Apply only frozen exact path fields and their demonstrated complete-child dependencies in both directions.",
  "Require every other scalar/list/dict field, source/object/image identity, mode and resource predicate unchanged.",
  "Run the original complete physical reader on both real output trees."],
 "cold_report_coverage":"PENDING_ACTUAL_NEW_COLD_REPORT","new_numeric_qualification":False}
out=ROOT/"actual-path-identity-dependencies.json";out.write_bytes(encode(report))
print(json.dumps({"status":report["status"],"report":pin(out.read_bytes()),"path_occurrences":len(inventory["occurrences"]),
 "children":[{"label":r["label"],"pin":r["actual_complete_canonical_bytes"],"identity_reference_count":len(r["all_exact_identity_references_in_original_source_proof"])} for r in rows]},sort_keys=True))
