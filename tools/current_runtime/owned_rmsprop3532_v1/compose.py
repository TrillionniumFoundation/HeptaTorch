#!/usr/bin/env python3
"""Compose the complete public kind-4 optimizer with an exact whole-parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11334645,'sha256':'46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe'}
CHECKER={'bytes':10383,'sha256':'04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3'}
HEADER='hia-asm.v1 hepta.hia.program.v8 owned_rmsprop_f32_v1\n'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

def compose(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'entire exact parent source')
    check_raw=(HERE/'basis-checker.py').read_bytes();need(pin(check_raw)==CHECKER,'complete inherited checker')
    C=module(HERE/'basis-checker.py','rmsprop_public_inherited_checker')
    E=module(HERE/'emit.py','rmsprop_public_emitter')
    helpers,wrappers,aliases,derivations=E.generate(parent)
    expected={'helpers.hepta':helpers,'wrappers.hepta':HEADER+''.join(wrappers.values()),
              'aliases.hepta':HEADER+''.join(aliases.values()),
              'derivations.json':json.dumps(derivations,sort_keys=True,indent=2)+'\n'}
    for filename,text in expected.items():need((HERE/filename).read_bytes()==text.encode(),'complete reproducible overlay '+filename)
    original=C.functions(raw.decode());new=C.functions(helpers)
    need(len(original)==3487 and len(new)==43 and len(aliases)==2,'complete function populations')
    need(set(wrappers)=={'owned_optimizer_command','optimizer_audit_record'},'only two routed existing functions')
    need(not(set(new)&set(original)) and not(set(aliases)&(set(original)|set(new))),'fresh namespace')
    need(helpers==HEADER+''.join(new.values()),'no undeclared overlay text')
    updated=dict(original,**wrappers,**aliases,**new)
    C.verify_hia(updated,set(wrappers)|set(aliases)|set(new))
    for name in set(new)|set(wrappers)|set(aliases):
        body=updated[name];params=re.findall(r'^block \w+\(([^)]*)\)',body,re.M)
        definitions=re.findall(r'^  (\w+):\w+ =',body,re.M)
        names=[part.split(':')[0] for row in params for part in row.split(',') if part]
        need(len(set(names+definitions))==len(names+definitions),'function-wide SSA '+name)
        need(all(len(row.split(','))<=16 for row in params if row),'native argument limit '+name)
    actual=C.FUNCTION.sub(lambda m:updated[m[2]],raw.decode())+''.join(aliases.values())+''.join(new.values())
    observed=C.functions(actual)
    need(len(observed)==3532 and observed==updated,'entire composed source population')
    inverse=C.FUNCTION.sub(lambda m:original.get(m[2],''),actual)
    need(inverse.encode()==raw,'entire exact parent byte inverse')
    preserved=[n for n in original if n not in wrappers]
    need(all(observed[n]==original[n] for n in preserved),'all 3485 untouched parent bodies')
    for old in wrappers:
        alias='rmsprop_previous_'+old
        need(observed[alias].replace('fn '+alias+'(','fn '+old+'(',1)==original[old],
             'complete original route body retained '+old)
    need(all(observed[n]==original[n] for n in original if n.startswith('rmsprop_math_')),
         'all sixteen qualified mathematical helpers unchanged')
    report=dict(schema='heptatorch.owned-rmsprop-f32.source.v1',status='PASS_SOURCE_STRUCTURE_ONLY',
        parent=PARENT,source=pin(actual.encode()),functions=3532,added_functions=sorted(set(aliases)|set(new)),
        routed_functions=sorted(wrappers),unchanged_parent_functions=3485,complete_old_routes_retained=True,
        whole_parent_byte_inverse=True,unchanged_math_helpers=16,optimizer_kind=4,
        command_opcodes=list(range(71,80)),
        options=['lr_f64','alpha_f64','eps_f64','weight_decay_f64','momentum_f64','centered','maximize','reserved_zero'],
        option_override_mask=127,alpha_complement='F32(F64(1)-alpha_F64)',
        blob_layout=dict(header=96,group=80,occurrence=96,tag_offset=24,tag=96),
        state_fields={'1':'step','2':'square_avg','3':'grad_avg','4':'momentum_buffer'},
        state_masks=[0,6,14,22,30],state_inventory_bytes=80,optional_slots_independently_audited=True,
        lazy_state_on_none=True,defined_zero_updates=True,
        per_present_step_versions={'parameter':1,'step':1,'square_avg':2,'grad_avg_if_centered':1,'momentum_buffer_if_enabled':2},
        reference_scope=dict(device='CPU',parameter_dtype='F32',default_scalar_step_dtype='F32',
             foreach=False,capturable=False,differentiable=False),
        changed_functions={n:{'before':pin(original[n].encode()) if n in original else None,
            'after':pin(updated[n].encode())} for n in sorted(set(wrappers)|set(aliases)|set(new))},
        inputs={n:pin((HERE/n).read_bytes()) for n in ('emit.py','compose.py','basis-checker.py',*expected)},
        native_compilation_executed=False,numerical_tests_executed=False,public_API_qualified=False,
        full_PyTorch_rewrite_complete=False)
    return actual.encode(),report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(source)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','functions','whole_parent_byte_inverse')}))

if __name__=='__main__':main()
