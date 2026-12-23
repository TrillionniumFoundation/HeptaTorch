"""Explicit complete current audit block inventory; pending effect reorder proof."""
import sys,types,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("original resource actual audit: "+m)
def prove(a,h,G,C,contents,M,predicates=None):
 raw=contents["audit.py"];need(sha(raw)=="e72342c9af4ae293a1fc585163c68ffc9b5bfe2f7150f5e988893265f544e2d6","entire original audit proof")
 edits=[
  ("['strict_leaf','genuine_leaf_view']","['strict_leaf','genuine_leaf_view','component_leaf_view','tracked_leaf_view','legacy_leaf_view','history_leaf']"),
  ("['b17'],['f64ad_legacy','strict_leaf']","['b7','b14','b15','b17'],['f64ad_legacy','strict_leaf','final_view_audit','final_count_cleanup']")]
 derived=raw
 for before,after in edits:
  x,y=before.encode(),after.encode();need(derived.count(x)==1,"one full original audit inventory");derived=derived.replace(x,y,1)
 inverse=derived
 for before,after in reversed(edits):
  x,y=before.encode(),after.encode();need(inverse.count(y)==1,"unique original audit inventory inverse");inverse=inverse.replace(y,x,1)
 need(inverse==raw,"entire original audit proof preserved with all its predicates")
 module=types.ModuleType("_s4_entire_original_audit_current_inventory");module.__file__="<whole-original-audit-inventory>";sys.modules[module.__name__]=module;exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 if predicates is None:predicates=M["current_audit"].prove(a,h,G,contents)
 result=module.prove(a,h,G,C,C.functions(contents["basis/half-geometry-v2.hepta"])["half_dtype_audit"],predicates)
 result["status"]="PASS_ORIGINAL_AUDIT_STRUCTURE_AND_PARTITIONS_PENDING_REORDER"
 result["complete_original_proof_inverse"]=dict(original_bytes=len(raw),original_sha256=sha(raw),derived_bytes=len(derived),derived_sha256=sha(derived),edits=[dict(before=x,after=y)for x,y in edits],whole_file_inverse_exact=True,old_predicates_and_domains_retained=True)
 result["additional_actual_reorder_semantics_proof_still_required"]=True
 result["additional_actual_dependency_scope"]={n:dict(bytes=len(a[n]),sha256=sha(a[n]),canonical_same=n in h and a[n]==h[n])for n in("history_audit","to_view_audit","binary_saved_audit","to_view_base_node","rankn_adview_common_private_base","private_tensor","tversion")}
 return result
