#!/usr/bin/env python3
"""Prove every original extension source gate and the exact actual972 observer derivations."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RUNTIME=HERE.parent
OLD_SOURCE_CONTROLS="a67663685d427784a0eb08b2b3cc8285307788477b131e092a927202758181e4"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def load(path,name,pin=None):
 raw=path.read_bytes();need(pin is None or sha(raw)==pin,"frozen source identity: "+str(path))
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def apply(original,replacements):
 value=original
 for item in replacements:
  a,b=item["before"].encode(),item["after"].encode();need(a and a!=b and value.count(a)==item["count"],"exact forward metadata site")
  value=value.replace(a,b)
 inverse=value
 for item in reversed(replacements):
  a,b=item["before"].encode(),item["after"].encode();need(inverse.count(b)==item["count"],"exact inverse metadata site")
  inverse=inverse.replace(b,a)
 need(inverse==original,"every original source byte recovered")
 return value
def definitions(raw):
 return {n.name:ast.get_source_segment(raw.decode(),n).encode() for n in ast.parse(raw).body
         if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def run(parent):
 need(not sys.flags.optimize,"all source assertions enabled")
 p=load(HERE/"project.py","c972_extensions_source_control_project")
 before=p.input_inventory()
 old=load(RUNTIME/"parameterized_threshold_integration/source_controls.py","c972_preserved_historical33_controls",OLD_SOURCE_CONTROLS)
 historical=old.run(parent)
 need(historical["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and historical["functions"]==938
      and historical["original32_source_controls_preserved"] and historical["threshold_component_source_controls"]["controls"]==454,
      "the complete original33 source-control chain remains independently required")
 candidate=p.project(parent);proof=p.verify(parent,candidate)
 need(proof["functions"]==972 and proof["source_sha256"]==p.SOURCE
      and proof["complete_fixed858_to972_source_chain_verified"] and proof["whole_source_inverse_verified"],
      "complete actual972 source, not restored historical bytes")
 declared=json.loads(p.pinned("canonical972_extensions/derivations.json"))
 transitions={};rejections=[]
 for name,item in sorted(declared["files"].items()):
  original=p.read(ROOT/item["original_path"],item["original_sha256"])
  actual=p.read(HERE/name,item["adapted_sha256"])
  need(apply(original,item["replacements"])==actual,"full observer wrapper inverse: "+name)
  compile(actual,str(HERE/name),"exec",dont_inherit=True,optimize=0)
  old_defs,new_defs=definitions(original),definitions(actual)
  unchanged={n:sha(old_defs[n]) for n in old_defs if n in new_defs and old_defs[n]==new_defs[n]}
  need(unchanged==item["unchanged_definition_sha256"],"every claimed unchanged whole definition")
  transitions[name]=dict(original_sha256=sha(original),adapted_sha256=sha(actual),
    whole_file_inverse_verified=True,replacement_sites=sum(e["count"] for e in item["replacements"]),
    changed_definitions=item["changed_definitions"],unchanged_definition_sha256=unchanged)
  prefix=original
  for at,edit in enumerate(item["replacements"]):
   damaged=prefix.replace(edit["before"].encode(),b"",1)
   try:apply(damaged,item["replacements"][at:])
   except (ValueError,AssertionError):rejections.append(dict(file=name,removed_metadata_site=at))
   else:raise AssertionError("deleted metadata site was admitted")
   prefix=prefix.replace(edit["before"].encode(),edit["after"].encode())
 adapter=load(HERE/"adapter.py","c972_extensions_original27_adapters").controls()
 need(adapter["status"]=="PASS_SOURCE_ADAPTER_CONTROLS_ONLY" and adapter["required_original_observers"]==27,
      "all original27 observer plans and original19 coordinator")
 coordinators={}
 for name in ("inherited29","inherited30","inherited31","inherited32"):
  raw,identity=load(HERE/(name+".py"),"c972_"+name).adapted_source()
  need(identity["whole_file_inverse_verified"],"complete original coordinator inverse")
  compile(raw,str(HERE/(name+".py")),"exec",dont_inherit=True,optimize=0)
  coordinators[name]=identity
 owner_parent=p.owner_parent(parent)
 owner_module=load(HERE/"owner_admission.py","c972_explicit_actual_owner")
 owner=owner_module.verify(owner_parent,candidate)
 need(owner["functions"]==owner["actual_successor_function_count"]==972
      and owner["unchanged_predecessor_functions"]==971 and owner["changed_functions"]==["half_dtype_audit"]
      and owner["whole_source_inverse_verified"] and owner["original_source_contract_function_counts_retained"]==[927,933],
      "actual972 owner repair, all original dependencies and exactly one body")
 owner_record=json.loads(p.pinned("canonical972_extensions/runner-derivation.json"))
 owner_original=p.read(ROOT/owner_record["original_path"],owner_record["original_sha256"])
 need(apply(owner_original,owner_record["replacements"])==p.read(HERE/"owner_observer.py")
      and owner_record["changed_definitions"]==["main","readers"]
      and owner_record["original140_native_and_replay_predicates_preserved"],
      "entire original140 observer numerical/reference/physical/replay code")
 successor=load(RUNTIME/"empty_saved_view_lifetime/validation/threshold_successor_v2.py","c972_threshold_fixed_successor",
                "2aa17b74d05c9f829b71dd1e629ff962b5b5592cd5834a113484eb654b91f619")
 contract=json.loads(successor.read(successor.CONTRACT))
 tail_proof=successor.verify_tail_helper(contract)
 wrapper=contract["wrapper_predecessor"]
 wrapper_original=p.read(successor.HERE/wrapper["path"],wrapper["sha256"])
 wrapper_actual=p.read(Path(successor.__file__),"2aa17b74d05c9f829b71dd1e629ff962b5b5592cd5834a113484eb654b91f619")
 need(apply(wrapper_original,[dict(row,count=1) for row in wrapper["changes"]])==wrapper_actual,
      "complete failed wrapper predecessor inverse; all original matrix predicates retained")
 cleanup_proof=dict(tail=tail_proof,wrapper_original_sha256=p.sha(wrapper_original),
  wrapper_actual_sha256=p.sha(wrapper_actual),wrapper_whole_file_inverse_exact=True,
  original3508_full_failure_preserved=True,original_control_slots=2,original9680_matrix_preserved=True,
  original158_control_positions_preserved=True,source_admission_only=True)
 derived,threshold=successor.derive(successor.read(successor.ORIGINAL),contract)
 admission=successor.native_admission(parent,candidate,p.verify)
 need(threshold["whole_file_inverse_exact"] and threshold["original_matrix_cases"]==9680
      and threshold["original_controls"]==158 and threshold["original_control_slots_replaced"]==2
      and admission["actual_source_sha256"]==p.SOURCE and admission["supplied_callback_used"] is True,
      "only the two strictly specified tail slots change; actual972 seven required bodies remain exact")
 base=p.parent_module().project(parent);a,b=p.core().bodies(base),p.core().bodies(candidate)
 preserved=("command","partial_apply_node","record_body","gradient_direct","to_original_incoming_describe",
            "native_parameterized_threshold_unary","native_parameterized_threshold",
            "native_parameterized_threshold_word","native_parameterized_threshold_backward",
            "parameterized_threshold_previous_apply_node","native_parameterized_leaky_unary")
 need(all(a[n]==b[n] for n in preserved),"all actual selector/graph routes remain complete original938 bodies")
 actual_selector=dict(source_sha256=p.SOURCE,whole_body_sha256={n:sha(b[n]) for n in preserved},
                     exact_historical938_bodies_on_actual972=True,numerical_execution_performed=False)
 wrong=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError):wrong.append(label)
  else:raise AssertionError("invalid source accepted: "+label)
 reject("appended fixed858",lambda:p.project(parent+b"\n"))
 reject("truncated actual972",lambda:p.verify(parent,candidate[:-1]))
 reject("appended actual972",lambda:p.verify(parent,candidate+b"\n"))
 reject("historical938 substituted",lambda:p.verify(parent,base))
 reject("owner unrepaired972 substituted",lambda:p.verify(parent,owner_parent))
 reject("already repaired owner parent",lambda:owner_module.verify(candidate,candidate))
 reject("unknown predecessor role",lambda:p.predecessor(parent,"unknown"))
 reject("unknown new input",lambda:p.pinned("canonical972_extensions/unknown.py"))
 need(before==p.input_inventory(),"every original and new input remains unchanged")
 return dict(schema="heptatorch.canonical972.extensions-source-controls.v1",
  status="PASS_SOURCE_CONTROLS_ONLY",functions=972,objects=21,source_sha256=p.SOURCE,
  historical938_original33_source_controls=historical,historical_source_only=True,
  original32_and_threshold454_source_controls_preserved=True,
  actual972_source_admission=proof,actual972_owner_source_admission=owner,actual972_selector_bodies=actual_selector,
  original27_adapter_controls=adapter,coordinator_adaptations=coordinators,
  observer_wrapper_derivations=transitions,deleted_metadata_sites_rejected=rejections,
  invalid_source_controls_rejected=wrong,threshold_explicit_tail_derivation=threshold,
  threshold_actual972_source_admission=admission,threshold_page_cleanup_source_successor=cleanup_proof,
  complete_input_inventory=before,all_inputs_unchanged=True,
  original33_numeric_matrices_executed=False,native_execution_performed=False,Torch_executed=False,
  numerical_qualification_transferred=False,canonical_credit=False,full_pytorch_rewrite_complete=False)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--parent-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 args=p.parse_args();need(not args.output.exists(),"new source-control output required")
 report=run(args.parent_source.read_bytes());args.output.parent.mkdir(parents=True,exist_ok=True)
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],functions=972,objects=21,
  wrapper_files=len(report["observer_wrapper_derivations"]),
  deleted_metadata_sites_rejected=len(report["deleted_metadata_sites_rejected"]),
  invalid_source_controls_rejected=len(report["invalid_source_controls_rejected"]))),flush=True)
if __name__=="__main__":main()
