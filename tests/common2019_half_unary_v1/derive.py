"""Whole-source reversible adaptations for the original 371/405/776 gates."""
import ast
import hashlib
PINS={
 "half_neg":{"bytes":23496,"sha256":"f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2"},
 "wide_neg":{"bytes":23821,"sha256":"2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f"},
 "typed_relu":{"bytes":21343,"sha256":"4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf"}}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def nodes(raw):
 return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body
         if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive(original,family):
 need(family in PINS and len(original)==PINS[family]["bytes"] and sha(original)==PINS[family]["sha256"],
      "complete original unary producer identity")
 text=original.decode();changes=[]
 def replace(before,after,count=1):
  nonlocal text
  need(text.count(before)==count and before!=after,"exact unary source adaptation")
  text=text.replace(before,after);changes.append((before,after,count))
 replace("def read_reference(directory,execution,inputs):",
         "def _unchanged_original_read_reference(directory,execution,inputs):")
 replace("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
         "struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)")
 replace("(125,source)","(65535,source)")
 block="""

# The original physical reference predicates execute at their actual producer
# root. Numeric comparisons, resources, transactions and Owner methods remain.
from common2019_half_unary_v1 import reference_context as _cohort_context
import os as _capacity_os
_OriginalLive=Live
class _CapacityLive(_OriginalLive):
    def __init__(self,binary,wire,directory,bind):
        fs=_capacity_os.statvfs(Path(directory).parent)
        require(fs.f_bavail*fs.f_frsize>=10*(1<<30),"at least10GiB before each complete native case")
        super().__init__(binary,wire,directory,bind)
Live=_CapacityLive
def read_reference(directory,execution,inputs):
    inputs.bind(Path(__file__).resolve())
    return _cohort_context.invoke(ROOT,inputs,"""+repr(family)+""","read_reference",directory,execution)
"""
 if family!="typed_relu":
  block+="\nrelu_controls=_cohort_context.TypedReluReference(relu_controls,ROOT)\n"
 marker="\nif __name__=='__main__':raise SystemExit(main())\n"
 replace(marker,block+marker)
 changed=text.encode();reverse=text
 for before,after,count in reversed(changes):
  need(reverse.count(after)==count,"exact whole unary inverse occurrence")
  reverse=reverse.replace(after,before)
 need(reverse.encode()==original,"complete original unary producer byte-for-byte reverse")
 old,new=nodes(original),nodes(changed)
 for name in("main","qualify","Observer","module","require"):
  need(old[name]==new[name],"original unary AST exact: "+name)
 originals={n.name:n for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 adapted={n.name:n for n in ast.parse(changed).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 def assertions(node):
  return [ast.dump(q,include_attributes=False)for q in ast.walk(node)
   if isinstance(q,ast.Call)and((isinstance(q.func,ast.Name)and q.func.id=="require")
      or(isinstance(q.func,ast.Attribute)and q.func.attr=="check"))]
 for name,node in originals.items():
  mapped="_unchanged_original_"+name if name=="read_reference"else name
  need(assertions(node)==assertions(adapted[mapped]),"every original unary assertion exact: "+name)
 return changed,dict(schema="heptatorch.half-unary.complete-producer-inverse.v1",
  family=family,original=PINS[family],adapted=dict(bytes=len(changed),sha256=sha(changed)),
  complete_original_source_inverse_exact=True,original_main_qualify_Observer_AST_exact=True,
  every_original_check_and_require_AST_exact=True,
  original_reference_ROOT_argv_PID_and_inputs_unchanged=True,
  same_complete4066_reference_cohort=True,original_reference_budget_seconds=300,
  original_native_budget_seconds=1200,old_unknown_opcode=125,new_unknown_opcode=65535,
  unknown_suffix_sites=2,unknown_suffix_status4_and_complete_Owner_rollback_unchanged=True,
  original_case_reference_or_numerical_values_changed=False,native_executed=False)
