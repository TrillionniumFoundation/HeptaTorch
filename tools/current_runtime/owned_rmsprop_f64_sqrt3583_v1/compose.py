#!/usr/bin/env python3
"""Route RMSprop F64 sqrt through the existing public F64 arithmetic profile.

Source transformation only. The complete previous 3582 source is recovered by
an exact whole-file inverse; numerical qualification is a separate operation.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11553514,'sha256':'bfaa9c93aa329266fa5e6e13e3816650cbfd610949eb582ad84f99a821d38bf6'}
CHECKER={'bytes':10383,'sha256':'04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3'}
NAME='rmsprop_f64_math_denominator'
ALIAS='rmsprop_f64_sqrt_previous_denominator'
BODY={'bytes':723,'sha256':'10a20b0165b1a94107c05597164ff1e786ee4641b67ceca8d194b40255a214d8'}
BEFORE='  square_root:u64 = call(rs) {"function":"native_f64_sqrt_word"}'
AFTER='  square_root:u64 = call(rs) {"function":"l9_f64_sqrt_word"}'
HEADER='hia-asm.v1 hepta.hia.program.v8 owned_rmsprop_f64_sqrt3583_overlay\n'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def derive(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'whole exact 3582 parent')
    need(pin((HERE/'basis-checker.py').read_bytes())==CHECKER,'whole inherited source checker')
    C=module(HERE/'basis-checker.py','rmsprop_sqrt_complete_checker')
    original=C.functions(raw.decode());need(len(original)==3582,'complete parent function population')
    old=original[NAME];need(pin(old.encode())==BODY and old.count(BEFORE)==1 and AFTER not in old,'exact original denominator')
    need(ALIAS not in original,'fresh retained-original function name')
    changed=old.replace(BEFORE,AFTER)
    alias=old.replace('fn '+NAME+'(','fn '+ALIAS+'(',1)
    need(changed.replace(AFTER,BEFORE)==old,'whole denominator operation inverse')
    need(alias.replace('fn '+ALIAS+'(','fn '+NAME+'(',1)==old,'whole retained original body inverse')
    public=original['native_f64_sqrt']
    need(public.count('value:u64 = call(word) {"function":"l9_f64_sqrt_word"}')==1,'existing public F64 sqrt source route')
    files={'replacements.hepta':HEADER+changed,'aliases.hepta':HEADER+alias,
           'derivations.json':json.dumps(dict(source_function=NAME,source=BODY,changed=pin(changed.encode()),
            alias_function=ALIAS,alias=pin(alias.encode()),exact_replacements=[dict(before=BEFORE,after=AFTER,occurrences=1)],
            complete_old_function_inverse=True),sort_keys=True,indent=2)+'\n'}
    return raw,C,original,changed,alias,files

def compose(parent):
    raw,C,original,changed,alias,files=derive(parent)
    for name,text in files.items():need((HERE/name).read_bytes()==text.encode(),'whole reproducible overlay '+name)
    updated=dict(original);updated[NAME]=changed;updated[ALIAS]=alias
    C.verify_hia(updated,{NAME,ALIAS})
    for name in (NAME,ALIAS):
        body=updated[name];params=re.findall(r'^block \w+\(([^)]*)\)',body,re.M);definitions=re.findall(r'^  (\w+):\w+ =',body,re.M)
        names=[part.split(':')[0] for row in params for part in row.split(',') if part]
        need(len(set(names+definitions))==len(names+definitions),'function-wide SSA '+name)
        need(all(len(row.split(','))<=16 for row in params if row),'unchanged native block-argument limit '+name)
    actual=C.FUNCTION.sub(lambda m:updated[m[2]],raw.decode())+alias
    observed=C.functions(actual);need(len(observed)==3583 and observed==updated,'complete new source population')
    inverse=C.FUNCTION.sub(lambda m:original.get(m[2],''),actual)
    need(inverse.encode()==raw,'whole 3582 parent byte inverse')
    for name in set(original)-{NAME}:need(observed[name]==original[name],'all 3581 unaffected parent bodies')
    math=[name for name in original if name.startswith('rmsprop_math_')]
    need(len(math)==16 and all(observed[n]==original[n] for n in math),'all sixteen original F32 helpers unchanged')
    scalar=[n for n in original if n.startswith('runtime_default_scalar_dtype_') or n in
            ('owned_rmsprop_default_new_step','owned_rmsprop_default_config','command','state_header')]
    need(all(observed[n]==original[n] for n in scalar),'all scalar selection and public routes unchanged')
    report=dict(schema='heptatorch.owned-rmsprop-f64-sqrt3583.source.v1',status='PASS_SOURCE_STRUCTURE_ONLY',
        parent=PARENT,source=pin(actual.encode()),functions=3583,added_functions=[ALIAS],routed_functions=[NAME],
        unchanged_parent_functions=3581,whole_parent_byte_inverse=True,complete_old_routes_retained=True,
        complete_denominator_inverse=True,changed_functions_call_and_typed_CFG_checked=2,complete_function_population_checked=3583,
        unchanged_math_helpers=16,unchanged_scalar_dtype_routes=scalar,
        mathematical_change='Use the same existing l9_f64_sqrt_word as public native_f64_sqrt; epsilon addition remains after sqrt.',
        public_sqrt_implementation_unchanged=True,generic_exact_sqrt_implementation_unchanged=True,
        F64_options_preserved=True,F64_alpha_complement_computed_in_F64=True,
        step_dtype_independent_of_parameter_dtype=True,all_original_state_version_updates_unchanged=True,
        other_factories_and_optimizers_not_extended=True,complete_torch_set_default_dtype_coverage=False,
        new_public_opcodes=[],new_optimizer_kinds=[],
        reference_scope=dict(device='CPU',parameter_dtypes=['F32','F64'],scalar_step_dtypes=['F32','F64'],
                             foreach=False,capturable=False,differentiable=False),
        changed_functions={NAME:{'before':BODY,'after':pin(changed.encode())},ALIAS:{'before':None,'after':pin(alias.encode())}},
        unchanged_public_sqrt=pin(original['native_f64_sqrt'].encode()),
        unchanged_sqrt_word=pin(original['l9_f64_sqrt_word'].encode()),
        inputs={name:pin((HERE/name).read_bytes()) for name in ('compose.py','basis-checker.py',*files)},
        native_compilation_executed=False,numerical_tests_executed=False,public_API_qualified=False,
        prior3582_exact_comparison=dict(status='FAIL_PUBLIC_DIFFERENCES',difference_count=2,
            report={'bytes':198396,'sha256':'f483e1a107a2dd29b3a982b7b73c7905a915788a5941b1c59999e3e9cb967417'}),
        full_PyTorch_rewrite_complete=False)
    return actual.encode(),report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','functions','whole_parent_byte_inverse')}))
if __name__=='__main__':main()
