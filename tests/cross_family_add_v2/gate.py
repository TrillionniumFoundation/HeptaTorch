#!/usr/bin/env python3
"""Explicit terminal Add92 physical scope derived from the entire original221 gate."""
import ast,types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="6dcf557df0225bf24b45bfab1b2981d1b0d7bc212ebfc47f983b13dea639bb73"
SCOPE_SHA="183dacff2590582dd32c40b73e0ce79cdbee505723fb159be9100392b2cfefde"
REPLACED=("all_owned","capture","project","observe","backward","clear_grad","release","setup","execute_case")
HELPERS=("_leaf","_view_geometry","_live_graph","_image","_physical_graph","_construction_capture","_expected_snapshots")
def part(text,name):
    start=text.index("def "+name+"(");end=text.find("\ndef ",start+1)
    return text[start:len(text)if end<0 else end+1]
def derive():
    path=HERE/"frozen/gate221.py";raw=path.read_bytes();scope=(HERE/"scope.py").read_bytes()
    support.need(support.sha(raw)==ORIGINAL_SHA and support.sha(scope)==SCOPE_SHA,"entire fixed original physical gate and exact distinct Add scope")
    tree=ast.parse(scope);support.need([x.name for x in tree.body if isinstance(x,ast.FunctionDef)]==
        ["_leaf","_view_geometry","_live_graph","all_owned","_image","capture","_physical_graph","project","observe",
         "backward","clear_grad","release","_construction_capture","setup","_expected_snapshots","execute_case"],"complete explicit scope function inventory")
    original=raw.decode();current=original;edits=[]
    for name in REPLACED:
        before=part(original,name);after=part(scope.decode(),name)
        support.need(current.count(before)==1,"one whole original physical function")
        current=current.replace(before,after,1);edits.append((before,after))
    before='"observer221.py"';after='"observer224.py"'
    support.need(current.count(before)==1,"one explicit complete Owner decoder selection");current=current.replace(before,after,1);edits.append((before,after))
    suffix="\n"+"".join(part(scope.decode(),name)for name in HELPERS);current+=suffix
    inverse=current[:-len(suffix)]
    for before,after in reversed(edits):
        support.need(inverse.count(after)==1,"one complete physical inverse context");inverse=inverse.replace(after,before,1)
    support.need(inverse.encode()==raw and path.read_bytes()==raw,"whole original physical gate inverse including all unchanged bytes")
    preserved=("framework","constructor","view_constructor","check_ack","audit_memory","witnesses","state_capture")
    # Framework differs only by the explicit decoder filename recorded above.
    for name in preserved:
        a=part(current,name);b=part(original,name)
        if name=="framework":a=a.replace('"observer224.py"','"observer221.py"')
        support.need(a==b,"whole original Owner/transport/arena/witness primitive "+name)
    proof=dict(schema="heptatorch.cross-family-terminal-add.physical-gate-adapter.v1",
        original_sha256=ORIGINAL_SHA,scope_sha256=SCOPE_SHA,derived_sha256=support.sha(current.encode()),
        whole_original_source_inverse=True,whole_original_primitives=list(preserved),
        explicit_replaced_functions=list(REPLACED),explicit_additional_helpers=list(HELPERS),
        cases=92,supported=64,native_domain_refusals=28,full17_reference_comparison_required=True,
        complete_Owner_transaction_release_reconstruction_required=True,
        original88_regression_required_separately=True,native_allocation_faults_not_claimed=True)
    return path,current.encode(),proof
path,source,ADMISSION=derive()
implementation=types.ModuleType("terminal_Add92_complete_physical_gate");implementation.__file__=str(path)
exec(compile(source,str(path)+":explicit-terminal-Add92","exec",dont_inherit=True,optimize=0),implementation.__dict__)
framework=implementation.framework
execute_case=implementation.execute_case
