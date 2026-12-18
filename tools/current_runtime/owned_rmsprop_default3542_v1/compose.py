#!/usr/bin/env python3
"""Compose normal default-F32/F64 RMSprop state with the whole parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}
CHECKER={'bytes':10383,'sha256':'04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3'}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def compose(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'entire exact 3532 parent')
    need(pin((HERE/'basis-checker.py').read_bytes())==CHECKER,'whole inherited source checker')
    C=module(HERE/'basis-checker.py','default_scalar_full_source_checker');E=module(HERE/'emit.py','default_scalar_emitter')
    helpers,changes,aliases,derivations=E.generate(parent);original=C.functions(raw.decode())
    files={'helpers.hepta':E.HEADER+''.join(helpers.values()),'replacements.hepta':E.HEADER+''.join(changes.values()),
           'aliases.hepta':E.HEADER+''.join(aliases.values()),'derivations.json':json.dumps(derivations,sort_keys=True,indent=2)+'\n'}
    for name,text in files.items():need((HERE/name).read_bytes()==text.encode(),'whole reproducible overlay '+name)
    need(len(original)==3532 and len(helpers)==6 and len(changes)==4 and len(aliases)==4,'entire function populations')
    need(set(changes)=={'command','state_header','owned_rmsprop_initialize','owned_rmsprop_apply'},'only declared normal API changes')
    need(not(set(helpers)|set(aliases))&set(original),'fresh additions')
    updated=dict(original,**changes,**aliases,**helpers);focus=set(changes)|set(aliases)|set(helpers)
    C.verify_hia(updated,focus)
    for name in focus:
        body=updated[name];params=re.findall(r'^block \w+\(([^)]*)\)',body,re.M);definitions=re.findall(r'^  (\w+):\w+ =',body,re.M)
        names=[part.split(':')[0] for row in params for part in row.split(',') if part]
        need(len(set(names+definitions))==len(names+definitions),'function-wide SSA '+name)
        need(all(len(row.split(','))<=16 for row in params if row),'original native block-argument limit '+name)
    actual=C.FUNCTION.sub(lambda m:updated[m[2]],raw.decode())+''.join(aliases.values())+''.join(helpers.values())
    observed=C.functions(actual);need(len(observed)==3542 and observed==updated,'entire new source population')
    inverse=C.FUNCTION.sub(lambda m:original.get(m[2],''),actual);need(inverse.encode()==raw,'complete 3532 parent byte inverse')
    for name in set(original)-set(changes):need(observed[name]==original[name],'all 3528 unaffected parent bodies')
    for name in changes:
        alias='default_scalar_previous_'+name
        need(observed[alias].replace('fn '+alias+'(','fn '+name+'(',1)==original[name],'complete original source alias '+name)
    math=[name for name in original if name.startswith('rmsprop_math_')]
    need(len(math)==16 and all(observed[name]==original[name] for name in math),'all sixteen qualified mathematical helpers unchanged')
    report=dict(schema='heptatorch.owned-rmsprop-default-scalar.source.v1',status='PASS_SOURCE_STRUCTURE_ONLY',
        parent=PARENT,source=pin(actual.encode()),functions=3542,added_functions=sorted(set(helpers)|set(aliases)),
        routed_functions=sorted(changes),unchanged_parent_functions=3528,whole_parent_byte_inverse=True,
        complete_old_routes_retained=True,unchanged_math_helpers=16,
        normal_public_setting_opcodes={'set':60080,'get':60081},state_header_field=4072,
        whole_parent_literal_occupancy_checked=[4072,60080,60081],
        default_dtype_codes={'F32':0,'F64':4},setting_scope='Ambient scalar-state dtype; currently consumed only by RMSprop lazy scalar step initialization.',
        complete_torch_set_default_dtype_coverage=False,other_factories_and_optimizers_not_extended=True,
        lazy_state_uses_current_setting=True,existing_state_uses_its_own_actual_dtype=True,
        initial_default_is_F32_by_unchanged_whole_state_zero_initialization=True,
        all_existing_math_option_precision_and_state_version_updates_unchanged=True,
        reference_scope=dict(device='CPU',parameter_dtype='F32',default_scalar_step_dtypes=['F32','F64'],
                             foreach=False,capturable=False,differentiable=False),
        changed_functions={name:{'before':pin(original[name].encode()) if name in original else None,'after':pin(updated[name].encode())}
                           for name in sorted(focus)},
        inputs={name:pin((HERE/name).read_bytes()) for name in ('emit.py','compose.py','basis-checker.py',*files)},
        native_compilation_executed=False,numerical_tests_executed=False,public_API_qualified=False,full_PyTorch_rewrite_complete=False)
    return actual.encode(),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','functions','whole_parent_byte_inverse')}))
if __name__=='__main__':main()
