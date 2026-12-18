"""Deterministic source controls for the actual twelve-stage argument proof.

These mutate in-memory source bodies and preserve every rejected original and
mutant. They do not run tensor kernels or replace any original numerical gate.
"""
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import types

def need(value,message):
    if not value:
        raise ValueError("argument source controls: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def load(path):
    raw=path.read_bytes()
    module=types.ModuleType("_argument_controls_target")
    module.__file__=str(path)
    sys.modules[module.__name__]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,raw

def mutate(original,edits):
    current=original
    for before,after in edits:
        before,after=before.encode(),after.encode()
        need(before!=after and current.count(before)==1,"one complete exact edit")
        current=current.replace(before,after,1)
    inverse=current
    for before,after in reversed(edits):
        before,after=before.encode(),after.encode()
        need(inverse.count(after)==1,"one exact inverse edit")
        inverse=inverse.replace(after,before,1)
    need(inverse==original,"whole mutant-body inverse")
    return current

def main():
    import argparse
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--module",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--canonical",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    m,producer=load(a.module)
    paths=[a.source,a.canonical,Path(__file__).resolve(),*m.source_paths()]
    before={str(x):m.snapshot(x) for x in paths}
    source,canonical=a.source.read_bytes(),a.canonical.read_bytes()
    need(m.sha(source)==m.SOURCE and m.sha(canonical)==m.CANONICAL,"entire fixed source inputs")
    actual,old=m.functions(source),m.functions(canonical)
    need(len(actual)==3485 and len(old)==800,"whole actual/canonical function populations")
    positive=m.command_argument_domain(actual,old,object())
    need(positive["actual_arguments"]["complete_cases"]==4964
         and len(positive["complete_original_scalar_roles"])==600
         and positive["retained_typed"]["original480_predicate"]["complete_cases"]==480,
         "complete positive chain, all roles, untouched old480 predicate")
    with (a.output/"positive-report.json.gz").open("xb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as zipped:
            with io.TextIOWrapper(zipped,encoding="utf-8",newline="\n") as text:
                json.dump(positive,text,sort_keys=True,indent=2)
                text.write("\n")
    positive_summary=dict(status=positive["status"],complete_argument_cells=4964,
        original_role_cells=600,original_typed_guard_cells=480,
        integration_API="command_argument_domain(actual,old,basis)",
        caller_supplied_untrusted_basis_ignored=True)
    del positive
    root="command_argument"
    original_branch=('  branch original_rank_extended graph(original_rank_s,original_rank_opcode,'
        'original_rank_position,original_rank_handle,original_rank_node) previous(original_rank_s,'
        'original_rank_opcode,original_rank_position,original_rank_handle)\n')
    root_call='  v12:u64 = call(previous_s,previous_opcode,previous_position,previous_handle) {"function":"ranknf64legacy3_previous_command_argument"}\n'
    mutations=[
        ("rank_guard_removed_enters_error_writing_graph",root,[(original_branch,
            '  jump graph(original_rank_s,original_rank_opcode,original_rank_position,original_rank_handle,original_rank_node)\n')]),
        ("new_lookup_of_original_raw_field",root,[('  v1:u64 = const() {"value":3}\n','  v1:u64 = const() {"value":0}\n')]),
        ("new_lookup_of_original_optional_null",root,[
            ('  v1:u64 = const() {"value":3}\n','  v1:u64 = const() {"value":15}\n'),
            ('  v3:u64 = const() {"value":2}\n','  v3:u64 = const() {"value":3}\n')]),
        ("new_lookup_for_full_position4_to_max",root,[
            ('  v3:u64 = const() {"value":2}\n','  v3:u64 = const() {"value":4}\n'),
            ('  v4:bool = compare.eq(start_position,v3)\n','  v4:bool = compare.ge(start_position,v3)\n')]),
        ("retry_original_failed_lookup",root,[
            ('  branch v8 original_rank(lookup_s,lookup_opcode,lookup_position,lookup_handle,v6) zero()\n',
             '  branch v8 original_rank(lookup_s,lookup_opcode,lookup_position,lookup_handle,v6) previous(lookup_s,lookup_opcode,lookup_position,lookup_handle)\n')]),
        ("failed_lookup_returns_one",root,[('  v13:u64 = const() {"value":0}\n','  v13:u64 = const() {"value":1}\n')]),
        ("forwarded_original_handle_changed",root,[(root_call,root_call.replace('previous_position,previous_handle)','previous_position,previous_position)'))]),
        ("arbitrary_original_return_discarded",root,[('  ret(v12)\n','  control_zero:u64 = const() {"value":0}\n  ret(control_zero)\n')]),
        ("new_state_write_before_original_resolver",root,[(root_call,
            '  control_zero:u64 = const() {"value":0}\n  control_write:u64 = call(previous_s,control_zero,control_zero) {"function":"putw"}\n'+root_call)]),
        ("old_dtype_admitted_to_f64_geometry","f64ad_geometry",[
            ('  f64_geometry_dtype__fg_f64:u64 = const() {"value":4}\n','  f64_geometry_dtype__fg_f64:u64 = const() {"value":0}\n')]),
        ("old_dtype_admitted_to_half_selector","halfclone2806_selected",[
            ('  v19:u64 = const() {"value":5}\n','  v19:u64 = const() {"value":0}\n')]),
        ("old_dtype_admitted_to_sgd_selector","f64sgd2971_selected",[
            ('  v4:u64 = const() {"value":4}\n','  v4:u64 = const() {"value":0}\n')]),
        ("node_validator_accepts_rejected_geometry","f64ad_node_valid",[
            ('  v3:bool = compare.eq(v1,v2)\n','  v3:bool = compare.ne(v1,v2)\n')]),
        ("detach_uses_error_writing_validation","rankndetach3227_candidate",[
            ('"function":"f64ranknfill3219_readonly_rankn_previous_valid"','"function":"rankn_previous_valid"')]),
        ("public_visibility_inverse_changed","rankn_previous_public_node",[
            ('  v88:bool = compare.eq(public_count,v87)\n','  v88:bool = compare.ne(public_count,v87)\n')]),
        ("write_hidden_in_read_closure","getw",[
            ('  v3:u64 = const() {"value":0}\n',
             '  v3:u64 = const() {"value":0}\n  control_write:u64 = call(v0,v3,v3) {"function":"putw"}\n')]),
        ("original_scalar_raw_identity_changed",m.SCALAR,[
            ('  ret(v108)\n','  control_zero:u64 = const() {"value":0}\n  ret(control_zero)\n')]),
        ("original480_typed_guard_changed",m.RETAINED,[
            ('  typed_detach_opcode:u64 = const() {"value":19}\n','  typed_detach_opcode:u64 = const() {"value":18}\n')]),
        ("original_error_zero_return_changed","terror",[
            ('  v13:u64 = const() {"value":0}\n','  v13:u64 = const() {"value":1}\n')]),
        ("original_optional_null_guard_changed","public_optional",[
            ('  v2:u64 = const() {"value":0}\n','  v2:u64 = const() {"value":1}\n')]),
        ("extra_lookup_after_retained_error_or_result",root,[(root_call,
            root_call+'  control_lookup:u64 = call(previous_s,previous_handle) {"function":"rankn_previous_public_node"}\n')]),
    ]
    rows=[]
    for index,(name,function,edits) in enumerate(mutations,1):
        original=actual[function]
        changed=mutate(original,edits)
        altered=dict(actual)
        altered[function]=changed
        d=a.output/f"{index:02d}-{name}"
        d.mkdir()
        (d/"original.hepta").write_bytes(original)
        (d/"mutated.hepta").write_bytes(changed)
        row=dict(name=name,function=function,original=identity(original),mutated=identity(changed),
                 edits=[dict(before=x,after=y) for x,y in edits],whole_inverse=True,
                 outer_full_source_pin_bypassed=True,whole_semantic_reader_executed=True)
        try:
            m.command_argument_domain(altered,old,object())
        except ValueError as exc:
            row.update(status="EXPECTED_REJECTION",error_type=type(exc).__name__,error=str(exc))
        else:
            row.update(status="UNEXPECTED_ACCEPTANCE")
            (d/"result.json").write_text(json.dumps(row,sort_keys=True,indent=2)+"\n")
            raise AssertionError("source mutation admitted: "+name)
        (d/"result.json").write_text(json.dumps(row,sort_keys=True,indent=2)+"\n")
        rows.append(row)
    for name,current,previous in (("whole_current_source_drift",source+b"\n",canonical),
                                  ("whole_canonical_source_drift",source,canonical+b"\n")):
        try:
            m.prove(current,previous)
        except ValueError as exc:
            rows.append(dict(name=name,status="EXPECTED_REJECTION",error_type=type(exc).__name__,error=str(exc),
                             actual_source=identity(current),canonical_source=identity(previous),
                             whole_source_pin_enforced=True))
        else:
            raise AssertionError("whole source drift admitted: "+name)
    after={str(x):m.snapshot(x) for x in paths}
    need(before==after and a.module.read_bytes()==producer,"complete physical source inputs unchanged")
    report=dict(schema="heptatorch.f64-factory3485.argument-source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY",positive=positive_summary,
        positive_cases=1,semantic_rejections=len(mutations),whole_source_rejections=2,
        rejected_total=len(rows),results=rows,whole_inputs_before=before,whole_inputs_after=after,
        all_inputs_unchanged=True,native_executed=False,Torch_executed=False,
        synthetic_controls_not_original_numeric_cases=True)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ('status','positive_cases','semantic_rejections','whole_source_rejections','rejected_total')},sort_keys=True))

if __name__=="__main__":
    main()
