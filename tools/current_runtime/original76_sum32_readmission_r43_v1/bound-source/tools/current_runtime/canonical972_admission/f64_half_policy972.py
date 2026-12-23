#!/usr/bin/env python3
"""Admit the unchanged F64 Half controls through the exact actual972 policy."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ORIGINAL="6076b895a3d2dda2c47cc17339db63bb05a664e65df993e26c92024706255bf9"
POLICY="6c3b00bb88f0a91d00df66a61964d7497f3c4ae6c5148eb883482d14ee0c0a81"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
REPLACEMENTS=(
 ("policy_path=ROOT/'tools/current_runtime/canonical927_integration/native_policy.py'",
  "policy_path=ROOT/'tools/current_runtime/canonical972_admission/source_policy972.py'"),
 ("inputs.bind(policy_path.with_name('native-policy.json'))",
  "inputs.bind(ROOT/'tools/current_runtime/canonical927_integration/native-policy.json')"),
 ("parameters=policy.verify_policy(source)",
  "parameters=policy.verify_policy(source,ROOT,inputs.bind)"),
)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def definitions(raw):
    return {node.name:ast.get_source_segment(raw.decode(),node).encode()
            for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def derive(original):
    need(sha(original)==ORIGINAL,"the complete frozen original Half control helper")
    current=original
    for before,after in REPLACEMENTS:
        need(current.count(before.encode())==1 and after.encode() not in current,
             "one exact pure source-admission metadata anchor")
        current=current.replace(before.encode(),after.encode(),1)
    restored=current
    for before,after in reversed(REPLACEMENTS):
        need(restored.count(after.encode())==1,"one complete source-admission inverse anchor")
        restored=restored.replace(after.encode(),before.encode(),1)
    need(restored==original,"every original control helper byte recovered")
    old,new=definitions(original),definitions(current)
    need(list(old)==list(new) and [name for name in old if old[name]!=new[name]]==["admit"],
         "only the pure source-admission function changes")
    wanted=old["admit"]
    for before,after in REPLACEMENTS:wanted=wanted.replace(before.encode(),after.encode(),1)
    need(wanted==new["admit"],"no unlisted admission bytes change")
    compile(current,"explicit972-f64-half-admission","exec",dont_inherit=True,optimize=0)
    return current,dict(schema="heptatorch.canonical972.f64-half-admission-derivation.v1",
        original_sha256=ORIGINAL,derived_sha256=sha(current),whole_file_inverse_exact=True,
        replacement_sites=[dict(before=a,after=b,expected_count=1) for a,b in REPLACEMENTS],
        changed_definitions=["admit"],unchanged_definition_sha256={name:sha(body) for name,body in old.items() if name!="admit"},
        original_all_numeric_owner_transport_and_lifetime_functions_byte_identical=True,
        complete_executed_pure_admission_source_utf8=current.decode(),
        native_execution_performed=False,numerical_qualification_transferred=False)
def admit(repository,inputs):
    need(not sys.flags.optimize,"original source predicates remain enabled")
    root=Path(repository).resolve(strict=True)
    need(HERE==root/"tools/current_runtime/canonical972_admission","actual companion repository source role")
    inputs.bind(Path(__file__).resolve())
    path=root/"tests/f64_half_controls/native.py"
    original=inputs.bind(path,ORIGINAL)
    inputs.bind(HERE/"source_policy972.py",POLICY)
    current,proof=derive(original)
    name="canonical972_explicit_F64_Half_source_admission"
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(current,str(Path(__file__).resolve())+":derived-original-admission","exec",
                 dont_inherit=True,optimize=0),module.__dict__)
    result=module.admit(inputs)
    need(result["source_sha256"]==SOURCE
         and result["registered_parameter_policy"]["status"]=="PASS_ACTUAL972_PARAMETER_SOURCE_POLICY_ONLY"
         and result["registered_parameter_policy"]["functions"]==972
         and result["registered_parameter_policy"]["original_parameter_admission_opcodes"]==[125,127]
         and result["old_control_slots"]==19 and result["old_unchanged_refusals"]==15
         and result["registered_conv_dtype_refusals"]==2 and result["new_explicit_Half_view_successes"]==2
         and result["original19_refusals_all_passed"] is False,
         "actual972 preserves the original nineteen positions and exact125/127 policy")
    need(inputs.bind(path,ORIGINAL)==original,"physical original helper remains unchanged")
    return dict(result,schema="heptatorch.canonical972.f64-half-control-admission.v1",
        actual_source_functions=972,physical_original_helper_sha256=ORIGINAL,
        original_helper_physical_bytes_unchanged=True,pure_admission_derivation=proof,
        native_execution_performed=False,numerical_qualification_transferred=False)
