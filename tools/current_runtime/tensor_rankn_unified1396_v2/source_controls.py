#!/usr/bin/env python3
"""Whole-source corruption controls; no native execution."""
import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 spec=importlib.util.spec_from_file_location("_unified1396",HERE/"project.py");p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);return p
def run(p=None):
 p=load()if p is None else p
 raw,proof=p.compose();a=p.atoms();rows=[]
 old_empty=a["external-inverse/rankn_i64_empty_layout_v1/before/rankn_i64_default_permuted_strides.hepta"]
 variants=[
 ("whole_own_parent_instead",a["parents/own1347.hepta"]),
 ("external_symbol_variant_without_own_core",p.recover_external(raw)),
 ("missing_last_helper",raw[:-len(a["added/"+p.ADDED[-1]+".hepta"])]),
 ("duplicated_last_helper",raw+a["added/"+p.ADDED[-1]+".hepta"]),
 ("previous_public_dispatcher",raw.replace(a["after/command.hepta"],a["before/command.hepta"],1)),
 ("pre1110_empty_output_body",raw.replace(a["added/rankn_i64_default_permuted_strides.hepta"],old_empty,1)),
 ("external_copy_body_only",raw.replace(a["bridge/own-copy.hepta"],a["bridge/external-copy.hepta"],1)),
 ("external_helper_body_only",raw.replace(a["bridge/own-helper.hepta"],a["bridge/external-helper.hepta"],1)),
 ("original_unresolved_added_callee",raw.replace(a["bridge/own-compatible-layout.hepta"],a["bridge/external-layout.hepta"],1)),
 ("lost_original_constructor",raw.replace(a["own-inverse/added/rankn_wire_geometry_count.hepta"],b"",1)),
 ("old_unprotected_public_node",raw.replace(a["own-inverse/after/public_node.hepta"],a["own-inverse/before/public_node.hepta"],1)),
 ("old_slot_audit",raw.replace(a["own-inverse/after/so_audit_records.hepta"],a["own-inverse/before/so_audit_records.hepta"],1)),
 ("tail_order_swapped",raw[:-len(a["added/"+p.ADDED[-2]+".hepta"]+a["added/"+p.ADDED[-1]+".hepta"])]+a["added/"+p.ADDED[-1]+".hepta"]+a["added/"+p.ADDED[-2]+".hepta"])
 ]
 assert len({p.sha(x)for _,x in variants})==len(variants) and all(x!=raw for _,x in variants)
 for label,bad in variants:
  errs=[]
  for gate in (p.structure,p.verify_source):
   try:gate(bad)
   except (ValueError,KeyError)as e:errs.append(type(e).__name__+": "+str(e))
   else:raise ValueError("source corruption accepted: "+label)
  rows.append({"name":label,"bytes":len(bad),"sha256":p.sha(bad),"refusals":errs})
 assert p.compose()[0]==raw
 return {"schema":"heptatorch.rankn-unified1396.source-controls.v1","status":"PASS_SOURCE_CONTROLS_ONLY","source_sha256":p.SOURCE,"distinct_complete_sources":len(rows),"refusals":2*len(rows),"rows":rows,"native_executed":False,"numerical_qualification":False}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True))
