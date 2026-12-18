#!/usr/bin/env python3
"""Compose a separate finite-math fixture through the frozen full source gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compose


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','builder','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    original=a.parent.read_bytes()
    candidate,math,source_proof=compose.compose(a.parent)
    lock=json.loads((HERE/'native-builder-lock.json').read_bytes())
    for name,want in lock['builder_pins'].items():
        if pin((a.builder/name).read_bytes())!=want:raise ValueError('entire frozen builder '+name)
    path=a.builder/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py'
    spec=importlib.util.spec_from_file_location('rmsprop_original_builder',path)
    B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
    original_parsed=B.parse_source(original)
    arithmetic=B.parse_source(math)
    transport_raw=(HERE/'native-fixture-driver.hepta').read_bytes()
    transport=B.parse_source(transport_raw)
    support=a.builder/'tools/current_runtime/integrated_is_set_to1317_v1'
    owners=B.parse_source((support/'owners.hepta').read_bytes(),unit=True)
    rng=B.parse_source((support/'rng03.hepta').read_bytes(),unit=True)
    pending=set(owners['imports'])-{'entry'}
    selected=set();external=set(rng['exports'])
    while pending:
        name=pending.pop()
        if name in selected or name in external:continue
        if name=='entry':raise ValueError('fixture owner closure must not enter production dispatcher')
        selected.add(name);pending.update(original_parsed['calls'][name])
    bodies={name:body for name,body in original_parsed['definitions'].items() if name in selected}
    for name,body in arithmetic['definitions'].items():
        if name in bodies and bodies[name]!=body:raise ValueError('shared body mismatch')
        bodies[name]=body
    if set(bodies)&set(transport['definitions']):raise ValueError('fresh fixture names')
    bodies.update(transport['definitions'])
    checker=compose.checker()
    checker.verify_hia({n:b.decode() for n,b in bodies.items()},set(transport['definitions']))
    for name,body in transport['definitions'].items():
        text=body.decode()
        params=re.findall(r'^block \w+\(([^)]*)\)',text,re.M)
        names=[part.split(':')[0] for row in params for part in row.split(',') if part]
        names+=re.findall(r'^  (\w+):\w+ =',text,re.M)
        if len(names)!=len(set(names)):raise ValueError('unique fixture SSA '+name)
    raw=b'hia-asm.v1 hepta.hia.program.v8 rmsprop_finite_native_fixture_v1\n'+b''.join(bodies.values())
    parsed=B.parse_source(raw)
    if len(parsed['definitions'])!=len(bodies):raise ValueError('whole fixture source')
    for name,body in arithmetic['definitions'].items():
        if parsed['definitions'][name]!=body:raise ValueError('complete arithmetic body preservation')
    for name in selected:
        if parsed['definitions'][name]!=original_parsed['definitions'][name]:raise ValueError('complete owner dependency preservation')
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw)
    report=dict(schema='heptatorch.rmsprop-math.finite-fixture-source.v1',status='PASS_FINITE_FIXTURE_SOURCE_ONLY',
        fixture_source=pin(raw),functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],
        production_parent=pin(original),separate_production_3487_candidate=pin(candidate),helpers=source_proof['helpers'],
        complete_math_closure=pin(math),unchanged_math_function_count=32,unchanged_new_math_helper_count=16,
        unchanged_owner_dependency_count=len(selected),unchanged_owner_dependencies=sorted(selected),
        math_function_bodies={n:pin(b) for n,b in arithmetic['definitions'].items()},
        fixture_transport=pin(transport_raw),fixture_transport_functions=sorted(transport['definitions']),
        original_owners_and_rng_unchanged=True,fixture_only=True,production_entry_replaced_in_fixture_only=True,
        whole_3487_runtime_qualified=False,public_RMSprop_API_qualified=False,HIA_native_executed=False)
    (a.output/'source-admission.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:report[k] for k in ('status','fixture_source','functions','blocks','instructions')}))


if __name__=='__main__':main()
