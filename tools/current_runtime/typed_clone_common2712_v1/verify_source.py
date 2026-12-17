#!/usr/bin/env python3
"""Check complete common2712 integration, collector scope and damaged inputs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error('use Python -I -S -B with assertions enabled')
    c, b = load(HERE / 'compose.py', 'common_typed_source'), load(HERE / 'bridge.py', 'common_typed_bridge')
    source, admission = c.compose(args.parent)
    parent = args.parent.read_bytes()
    before, after = b.functions(parent), b.functions(source)
    b.need(admission['source'] == dict(bytes=9029915, sha256='bb4f113a78338203bfa4e0df462c51f1af9b5219d1dd0f192bc6c3dd7fd8cacb'),
           'entire independently fixed common2750 composition')
    b.need(after['tensor_row_release'] == before['tensor_row_release'], 'complete original F64 and direct row-release implementation')
    prefix = 'typedclone2696_'
    old_graph = before['graph_collect_since']
    new_graph = after['graph_collect_since']
    old_call = b'"function":"tensor_row_release"'
    new_call = ('"function":"' + prefix + 'collector_dispatch"').encode()
    b.need(old_graph.count(old_call) == new_graph.count(new_call) == 2,
           'exactly the original two collector row-release sites')
    b.need(new_graph.replace(new_call, old_call) == old_graph, 'entire graph collector apart from two targeted calls')
    direct_callers = []
    wrapper_names = set(admission['changed_parent_functions'])
    for name, body in before.items():
        if name == 'graph_collect_since' or old_call not in body:
            continue
        retained = after[prefix + 'previous_' + name] if name in wrapper_names else after[name]
        if name in wrapper_names:
            retained = retained.replace(('fn ' + prefix + 'previous_' + name + '(').encode(), ('fn ' + name + '(').encode(), 1)
        b.need(retained == body, ('whole original direct-release caller preserved', name))
        direct_callers.append(name)
    controls = []

    def rejected(name, action, expected):
        try:
            action()
        except ValueError as error:
            b.need(expected in str(error), ('specific refusal reason', name, str(error)))
            controls.append(dict(name=name, refused=True, error=str(error)))
        else:
            raise ValueError(('damaged complete input accepted', name))

    rejected('parent_trailing_byte', lambda: b.admit(parent + b'\n', lambda p: p.read_bytes()), 'entire fixed common2712 parent')
    rejected('parent_truncated', lambda: b.admit(parent[:-1], lambda p: p.read_bytes()), 'entire fixed common2712 parent')
    rejected('parent_identity_override', lambda: c.compose(args.parent, '0' * 64), 'parent identity cannot be overridden')
    for name in b.DONOR_INPUTS:
        def changed(path, target=name):
            data = path.read_bytes()
            return data + b'\n' if path.name == target else data
        rejected('complete_donor_' + name, lambda read=changed: b.admit(parent, read), 'entire frozen donor input')
    b.need(len(controls) == 9, 'all changed complete input controls')
    again, after_admission = c.compose(args.parent)
    b.need(again == source and after_admission == admission and args.parent.read_bytes() == parent,
           'all whole source inputs stable after controls')
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(status='PASS_COMMON2750_COMPLETE_SOURCE_COLLECTOR_SCOPE_AND_DAMAGED_INPUT_CONTROLS',
                  source=admission['source'], parent=admission['parent'], functions=2750,
                  unchanged_parent_functions=2697, controls=controls,
                  direct_tensor_row_release_callers_preserved=direct_callers,
                  complete_parent_inverse=True, full_native_call_graph_acyclic=True,
                  full_readonly_structure_closure=True,
                  native_compiled=False, native_executed=False, Torch_executed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    (args.output / 'source-admission.json').write_text(json.dumps(admission, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=report['status'], controls=len(controls), functions=2750,
                          original_direct_release_callers=len(direct_callers), source=report['source']), sort_keys=True))


if __name__ == '__main__':
    main()
