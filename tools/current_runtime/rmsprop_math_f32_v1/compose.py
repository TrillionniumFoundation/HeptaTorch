#!/usr/bin/env python3
"""Append RMSprop math helpers to exact 3471 HIA; retain every original byte."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = {'bytes':11316532,'sha256':'5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f'}
CHECKER = {'bytes':10383,'sha256':'04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3'}
HEADER = 'hia-asm.v1 hepta.hia.program.v8 rmsprop_math_f32_v1\n'


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def checker():
    path = HERE/'basis-checker.py'
    if pin(path.read_bytes()) != CHECKER:
        raise ValueError('complete inherited checker bytes')
    spec = importlib.util.spec_from_file_location('rmsprop_existing_hia_checker',path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compose(parent):
    raw = Path(parent).read_bytes()
    if pin(raw) != PARENT:
        raise ValueError('exact complete 3471 production source required')
    C = checker()
    original = C.functions(raw.decode())
    if len(original) != 3471 or re.search(r'rms_?prop',raw.decode(),re.I):
        raise ValueError('complete parent inventory and absence of RMSprop')
    helper_raw = (HERE/'helpers.hepta').read_bytes()
    helpers = C.functions(helper_raw.decode())
    if len(helpers) != 16 or set(original) & set(helpers):
        raise ValueError('sixteen fresh arithmetic helper names')
    suffix = ''.join(helpers.values()).encode()
    if helper_raw != HEADER.encode()+suffix:
        raise ValueError('complete overlay consists only of its declared HIA functions')
    combined = dict(original,**helpers)
    C.verify_hia(combined,set(helpers))
    for name,body in helpers.items():
        params = re.findall(r'^block \w+\(([^)]*)\)',body,re.M)
        definitions = re.findall(r'^  (\w+):\w+ =',body,re.M)
        names = [part.split(':')[0] for row in params for part in row.split(',') if part]
        if len(set(names+definitions)) != len(names+definitions):
            raise ValueError('function-wide unique SSA definitions: '+name)
        if any(len(row.split(','))>16 for row in params if row):
            raise ValueError('native block argument limit: '+name)
    candidate = raw+suffix
    observed = C.functions(candidate.decode())
    if len(observed) != 3487 or any(observed[name] != body for name,body in original.items()):
        raise ValueError('every complete production function preserved')
    if candidate[:-len(suffix)] != raw:
        raise ValueError('whole parent byte inverse')
    roots = set(helpers)
    pending = list(roots)
    selected = set()
    while pending:
        name=pending.pop()
        if name in selected:continue
        selected.add(name)
        pending.extend(re.findall(r'"function"\s*:\s*"(\w+)"',combined[name]))
    dependencies = sorted(selected-roots)
    closure = ('hia-asm.v1 hepta.hia.program.v8 rmsprop_math_source_check_v1\n'+
               ''.join(body for name,body in combined.items() if name in selected)).encode()
    report = dict(schema='heptatorch.rmsprop-math.source.v1',
        status='PASS_ADDITIVE_SOURCE_STRUCTURE_ONLY', parent=PARENT,
        source=pin(candidate),helpers=pin(helper_raw),math_closure=pin(closure),
        parent_functions=3471,functions=3487,added_functions=list(helpers),
        changed_parent_functions=[],unchanged_parent_functions=3471,
        whole_parent_byte_inverse=True,parent_RMSprop_name_matches=0,
        inherited_math_dependencies=dependencies,
        inherited_math_dependency_bodies={name:pin(original[name].encode()) for name in dependencies},
        inputs={'helpers.hepta':pin(helper_raw),'basis-checker.py':CHECKER,
                'compose.py':pin(Path(__file__).read_bytes())},
        HIA_native_compiled=False,HIA_native_executed=False,
        production_optimizer_API_integrated=False,full_PyTorch_rewrite_complete=False)
    return candidate,closure,report


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    candidate,closure,report=compose(args.parent)
    args.output.mkdir(exist_ok=False,parents=True)
    (args.output/'aggregate.hepta').write_bytes(candidate)
    (args.output/'math-closure.hepta').write_bytes(closure)
    (args.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','source','functions','whole_parent_byte_inverse')}))


if __name__=='__main__':main()
