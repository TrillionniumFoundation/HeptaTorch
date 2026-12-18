#!/usr/bin/env python3
"""Compose CPU F64 RMSprop with the complete qualified 3542 parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11479796,'sha256':'e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d'}
CHECKER={'bytes':10383,'sha256':'04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3'}
CHANGED={'owned_rmsprop_fill_group','owned_rmsprop_initialize','owned_rmsprop_audit_entry',
         'owned_rmsprop_audit_state','owned_rmsprop_apply','owned_rmsprop_element','owned_rmsprop_zero'}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,message):
    if not value:raise ValueError(message)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def compose(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'whole exact qualified 3542 parent')
    need(pin((HERE/'basis-checker.py').read_bytes())==CHECKER,'entire inherited source checker')
    C=module(HERE/'basis-checker.py','rmsprop_f64_complete_checker');E=module(HERE/'emit.py','rmsprop_f64_emitter')
    helpers,changes,aliases,derivations=E.generate(parent);original=C.functions(raw.decode())
    files={'helpers.hepta':E.HEADER+''.join(helpers.values()),'replacements.hepta':E.HEADER+''.join(changes.values()),
           'aliases.hepta':E.HEADER+''.join(aliases.values()),'derivations.json':json.dumps(derivations,sort_keys=True,indent=2)+'\n'}
    for name,text in files.items():need((HERE/name).read_bytes()==text.encode(),'whole reproducible overlay '+name)
    need(len(original)==3542 and len(helpers)==33 and len(changes)==7 and len(aliases)==7,'complete source populations')
    need(set(changes)==CHANGED,'exact declared normal API changes')
    need(not(set(helpers)|set(aliases))&set(original),'fresh additions')
    updated=dict(original,**changes,**aliases,**helpers);focus=set(changes)|set(aliases)|set(helpers)
    C.verify_hia(updated,focus)
    for name in focus:
        body=updated[name];params=re.findall(r'^block \w+\(([^)]*)\)',body,re.M);definitions=re.findall(r'^  (\w+):\w+ =',body,re.M)
        names=[part.split(':')[0] for row in params for part in row.split(',') if part]
        need(len(set(names+definitions))==len(names+definitions),'function-wide SSA '+name)
        need(all(len(row.split(','))<=16 for row in params if row),'original native block-argument limit '+name)
    actual=C.FUNCTION.sub(lambda m:updated[m[2]],raw.decode())+''.join(aliases.values())+''.join(helpers.values())
    observed=C.functions(actual);need(len(observed)==3582 and observed==updated,'complete new source population')
    inverse=C.FUNCTION.sub(lambda m:original.get(m[2],''),actual);need(inverse.encode()==raw,'complete 3542 parent byte inverse')
    for name in set(original)-set(changes):need(observed[name]==original[name],'all 3535 unaffected parent bodies')
    for name in changes:
        alias='rmsprop_f64_previous_'+name
        need(observed[alias].replace('fn '+alias+'(','fn '+name+'(',1)==original[name],'complete original alias '+name)
    for row in derivations:
        target=row.get('new_function',row['source_function']);restored=observed[target]
        for patch in reversed(row['exact_replacements']):
            need(restored.count(patch['after'])==patch['occurrences'],'complete derivation inverse count')
            restored=restored.replace(patch['after'],patch['before'])
        need(restored==original[row['source_function']],'whole original source function inverse')
    math=[name for name in original if name.startswith('rmsprop_math_')]
    need(len(math)==16 and all(observed[n]==original[n] for n in math),'all sixteen original F32 math helpers unchanged')
    scalar=[n for n in original if n.startswith('runtime_default_scalar_dtype_') or n in
            ('owned_rmsprop_default_new_step','owned_rmsprop_default_config','command','state_header')]
    need(all(observed[n]==original[n] for n in scalar),'complete existing scalar dtype selection and public routes unchanged')
    report=dict(schema='heptatorch.owned-rmsprop-parameter-f64.source.v1',status='PASS_SOURCE_STRUCTURE_ONLY',
        parent=PARENT,source=pin(actual.encode()),functions=3582,added_functions=sorted(set(helpers)|set(aliases)),
        routed_functions=sorted(changes),unchanged_parent_functions=3535,whole_parent_byte_inverse=True,
        complete_old_routes_retained=True,unchanged_math_helpers=16,unchanged_scalar_dtype_routes=scalar,
        mathematical_order='Fixed torch.optim.rmsprop._single_tensor_rmsprop at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
        F64_options_preserved=True,F64_alpha_complement_computed_in_F64=True,
        step_dtype_independent_of_parameter_dtype=True,lazy_step_uses_current_default=True,
        existing_step_uses_actual_state_dtype=True,other_factories_and_optimizers_not_extended=True,
        complete_torch_set_default_dtype_coverage=False,new_public_opcodes=[],new_optimizer_kinds=[],
        all_original_state_version_updates_unchanged=True,
        normal_state_dtype_check='scalar step F32/F64 independently; all active moment slots equal parameter dtype',
        reference_scope=dict(device='CPU',parameter_dtypes=['F32','F64'],scalar_step_dtypes=['F32','F64'],
                             foreach=False,capturable=False,differentiable=False),
        source_interfaces=dict(optimizer_kind=4,optimizer_opcodes=list(range(71,80)),
                               ambient_scalar_opcodes=[60080,60081],max_tensor_rank=64),
        changed_functions={name:{'before':pin(original[name].encode()) if name in original else None,
                                 'after':pin(updated[name].encode())} for name in sorted(focus)},
        inputs={name:pin((HERE/name).read_bytes()) for name in ('emit.py','compose.py','basis-checker.py',*files)},
        native_compilation_executed=False,numerical_tests_executed=False,public_API_qualified=False,
        full_PyTorch_rewrite_complete=False)
    return actual.encode(),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','functions','whole_parent_byte_inverse')}))
if __name__=='__main__':main()
