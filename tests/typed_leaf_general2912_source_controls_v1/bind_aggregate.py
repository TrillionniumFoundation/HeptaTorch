#!/usr/bin/env python3
"""Bind all interpreted HIA bodies to the complete frozen 2925-function source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
EXTERNAL = {'getw', 'putw', 'alloc', 'hold_release', 'dptr', 'rankn_shape_base',
            'rankn_stride_base', 'tensor_dtype', 'leaflayout2849_available'}


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(ok, message):
    if not ok:
        raise ValueError(message)


def run(aggregate, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'assertion-enabled isolated Python -I -S -B')
    need(not output.exists(), 'new complete source-binding result')
    origins_raw = (HERE / 'source-origins.json').read_bytes()
    origins = json.loads(origins_raw)
    selected_raw = (HERE / 'selected-original-hia.hepta').read_bytes()
    before = aggregate.stat()
    raw = aggregate.read_bytes()
    need(aggregate.stat() == before, 'whole aggregate physically unchanged during complete read')
    need(pin(raw) == {k: origins['aggregate'][k] for k in ('bytes', 'sha256')}, 'fixed complete v3 aggregate')
    need(pin(selected_raw) == origins['selected_hia'], 'complete selected HIA bytes')
    all_matches = list(FUNCTION.finditer(raw))
    all_functions = {m[1].decode('ascii'): m[0] for m in all_matches}
    need(len(all_matches) == len(all_functions) == 2925, 'all 2925 unique complete HIA functions')
    selected_matches = list(FUNCTION.finditer(selected_raw))
    selected = {m[1].decode('ascii'): m[0] for m in selected_matches}
    need(len(selected_matches) == len(selected) == 29 and set(selected) == set(origins['selected_functions']),
         'all 29 unique selected functions')
    for name, body in selected.items():
        need(all_functions[name] == body and pin(body) == origins['selected_functions'][name],
             'entire interpreted function is exactly in the full emitted aggregate: ' + name)
        calls = set(re.findall(rb'\{"function":"(\w+)"\}', body))
        need(all(c.decode('ascii') in selected or c.decode('ascii') in EXTERNAL for c in calls),
             'every actual call belongs to complete HIA closure or explicit synthetic contracts')
    need(aggregate.stat() == before and (HERE / 'source-origins.json').read_bytes() == origins_raw
         and (HERE / 'selected-original-hia.hepta').read_bytes() == selected_raw,
         'all complete source bindings remain unchanged')
    report = dict(status='PASS_ALL_29_INTERPRETED_BODIES_IN_EXACT_FULL2925_SOURCE',
        aggregate_path=str(aggregate), aggregate=pin(raw), full_function_count=len(all_functions),
        selected=pin(selected_raw), selected_functions=origins['selected_functions'],
        origins=pin(origins_raw), physical={k: getattr(before, k) for k in
            ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')},
        native_executed=False, Torch_executed=False, original880_qualified=False)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(dict(status=report['status'], full_functions=2925, selected_functions=29)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--aggregate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.aggregate, args.output)
