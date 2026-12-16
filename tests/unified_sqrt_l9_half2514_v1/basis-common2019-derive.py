"""Whole-file reversible admission adaptations; original main/qualify stay exact."""
import ast
import hashlib
import json
from pathlib import Path
PINS={"half_mul":{"bytes":26457,"sha256":"57ddd2bb858ff062e6a35633ec265a44f72a03de64f091beccdf078c35d146df"},"half_addsub":{"bytes":33246,"sha256":"eeb053e4f9e3d9526693ecb80149b370000fc5ecd43ee808e5fbf2b916e9ce75"},"half_div":{"bytes":24153,"sha256":"0af272b169d22aeab9e3faf7d8b69a130b339d3b3b4dd5ea36140e30c7397454"}}
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def nodes(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive(original,family):
    need(family in PINS and len(original)==PINS[family]["bytes"]
         and sha(original)==PINS[family]["sha256"],"complete original numerical producer identity")
    text=original.decode();changes=[]
    def replace(before,after,count=1):
        nonlocal text
        need(text.count(before)==count and before!=after,"exact whole-source adaptation occurrence")
        text=text.replace(before,after);changes.append((before,after,count))
    replace("def read_reference(directory,execution,inputs):",
            "def _unchanged_original_read_reference(directory,execution,inputs):")
    if family=="half_mul":
        replace("def read_addsub_reference(directory,execution,inputs):",
                "def _unchanged_original_read_addsub_reference(directory,execution,inputs):")
    if family=="half_mul":
        replace("(125,left)","(65535,left)")
    elif family=="half_addsub":
        replace("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
                "struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)",2)
        replace("(125,left)","(65535,left)")
    else:
        replace("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
                "struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)")
        replace("(125,left)","(65535,left)")
    block="""

# Explicit actual-cohort reference-root adapter. Original arithmetic and Owner
# functions remain in this module; the original physical reference reader is
# executed from its recorded source root, with every original predicate intact.
from common2019_half_native_v1 import reference_context as _cohort_context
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
    if family=="half_mul":
        block+="""
def read_addsub_reference(directory,execution,inputs):
    inputs.bind(Path(__file__).resolve())
    return _cohort_context.invoke(ROOT,inputs,"half_mul","read_addsub_reference",directory,execution)
"""
    if family!="half_div":
        block+="\ndivision_controls=_cohort_context.DivisionReference(division_controls,ROOT)\n"
    marker="\nif __name__=='__main__':raise SystemExit(main())\n"
    replace(marker,block+marker)
    changed=text.encode()
    reverse=text
    for before,after,count in reversed(changes):
        need(reverse.count(after)==count,"exact inverse occurrence")
        reverse=reverse.replace(after,before)
    need(reverse.encode()==original,"complete original producer byte-for-byte reverse")
    old,new=nodes(original),nodes(changed)
    protected=("main","qualify","Observer","module","require")
    for name in protected:need(old[name]==new[name],"unchanged original function AST: "+name)
    # Every original check/require expression remains exact, including status4,
    # complete rollback, numerical byte checks, real limits and recovery.
    def predicates(raw):
        return [ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(raw))
                if isinstance(n,ast.Call) and
                ((isinstance(n.func,ast.Name) and n.func.id=="require")
                 or(isinstance(n.func,ast.Attribute) and n.func.attr=="check"))]
    # Added capacity require is deliberately outside original functions.
    original_calls=[]
    adapted_calls=[]
    oldtree=ast.parse(original);newtree=ast.parse(changed)
    originals={n.name:n for n in oldtree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    adapted={n.name:n for n in newtree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    for name,node in originals.items():
        mapped="_unchanged_original_"+name if name in ("read_reference","read_addsub_reference") else name
        def collect(n):
            return [ast.dump(q,include_attributes=False) for q in ast.walk(n)
                if isinstance(q,ast.Call) and((isinstance(q.func,ast.Name) and q.func.id=="require")
                or(isinstance(q.func,ast.Attribute) and q.func.attr=="check"))]
        need(collect(node)==collect(adapted[mapped]),"every original assertion exact: "+name)
    return changed,dict(schema="heptatorch.half-native.complete-producer-inverse.v1",
        family=family,original=PINS[family],adapted=dict(bytes=len(changed),sha256=sha(changed)),
        whole_source_inverse_exact=True,original_main_qualify_Observer_AST_exact=True,
        all_original_check_and_require_predicates_exact=True,
        original_reference_predicates_executed_at_actual_recorded_producer=True,
        reference_root_or_argv_overwritten=False,
        current_unknown_control_opcode=65535,historical_unknown_control_opcode=125,
        unknown_suffix_expected_status4_and_full_Owner_rollback_unchanged=True,
        unknown_suffix_sites={"half_mul":1,"half_addsub":3,"half_div":2}[family],
        original_numerical_case_or_reference_bytes_modified=False,
        added_capacity_gate_bytes=10*(1<<30),native_executed=False)
