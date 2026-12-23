"""Original audit predicates plus complete current source effects and raw-domain obligations."""
from pathlib import Path
import hashlib,json
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError("complete current audit source admission: "+m)
def prove(a,h,G,C,contents,M,successor_here,actual_sha256,canonical_sha256,predicates,bind=None):
 successor_here=Path(successor_here);repo=successor_here.parents[2];inputs={}
 def read(relative,pin):
  path=repo/relative;raw=bind(path,pin)if bind is not None else path.read_bytes()
  need(sha(raw)==pin,"entire additional proof dependency "+relative)
  inputs[relative]=dict(bytes=len(raw),sha256=pin);return raw
 physical=read("tests/current_runtime_resources/resource_domain.py","778bf803ae4de5d9e5383c02ab19fb0dfa26d5b91aec1c39b32aae08b48de2ae")
 need(len(physical)==18356 and sha(physical[:16812])=="b7866ddd868660d56a8b3b116a6a02875c0a1ec554564f4d52022d2fb8dc59f5","every original raw inspector byte remains before the additional stricter guards")
 observers={
  "r4":read("tests/wrapped_scalar_resource_review/portable07b/owner_view05.py","e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501"),
  "r3":read("tests/differentiable_view_preserve_resource_review/owner_view05.py","4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f")}
 core=M["current_audit_counters"].prove(a,h,G,C,predicates)
 private=M["current_audit_private"].prove(a,h,G,C,M,successor_here,actual_sha256,canonical_sha256,bind)
 owner=C.original_owner_offset_path(a,h)
 effects=M["current_audit_effects"].prove(a,h,G,C,M["lemmas"],core,private,owner)
 view=M["current_audit_view"].prove(a,h,G,C,core,private,physical,observers)
 original=M["current_audit_structure"].prove(a,h,G,C,contents,M,predicates)
 status=M["current_audit_status"].prove(a,h,G,C)
 controls=M["current_audit_controls"].prove(a,h,G,C,M,M,predicates,core,private,owner,physical,observers)
 need(effects["formal_success_counter_identity"]["old"]==effects["formal_success_counter_identity"]["current"]and view["whole_view_scan_returns_zero"]and view["whole_view_scan_has_no_error_write"],"all successful reorder and error-prefix premises closed")
 result=dict(original)
 result.update(status="PASS_COMPLETE_CURRENT_RESOURCE_AUDIT_ORIGINAL_DOMAIN",original_full_audit_proof=original,
  additional_actual_reorder_semantics_proof_still_required=False,
  complete_current_audit_effects=dict(private=private,counters=core,scratch_effects=effects,valid_ViewInfo=view,status_and_error_writes=status,negative_controls=controls),
  complete_added_proof_inputs=inputs,
  success_composition="Valid ViewInfo changes only616; all middle statuses and metadata independent of616; (initial+view)+saved=(initial+saved)+view modulo2^64; same full cleanup",
  error_composition="Original valid ViewInfo returns0 with no error write; identical middle prefix may set only original header0; result9 absorbs arbitrary intermediate616 and complete cleanup zeros every allocated row",
  full_physical_original_resource7_obligations_required=True,actual_native_and_all_raw_replay_still_required=True,
  original_numeric_resource_and_owner_assertions_unchanged=True,native_execution_performed=False,numerical_qualification=False)
 return json.loads(json.dumps(result,default=repr))
