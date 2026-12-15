#!/usr/bin/env python3
"""Compose Saved60001 and narrow_copy60002 on the fixed main7fbd endpoint.

Only source bytes are produced. No previous cold/native/Oracle result is inherited.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import stat
import sys

MAIN = '7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88'
HEADER = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
PRODUCT = 'tools/current_runtime/typed_saved_narrow2303_main7fbd_v1'
PINS = {
    'parent2296': (7169339, '39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb', '317302cb5440a1c40785e44c04822de3d4fba1f6'),
    'parent2269': (7087677, '184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839', '48ce428be3ea809eb100e528eab0c129abf78568'),
    'narrow2276': (7105735, 'bac325283d202f6c1f65a5fdcce14d8ee56ba09c630028fcb9e5215dca0d8125', '81ffaff79af42ca9a33356026d400a38e3b56acf'),
}
SIX = ('rankn_narrow_copy_shape', 'rankn_narrow_copy_fill', 'rankn_narrow_copy_make',
       'rankn_narrow_copy_tensor', 'rankn_narrow_copy_command', 'rankn_narrow_copy_emit_response')
PREVIOUS = 'rankn_narrow_copy_previous_command'
ADDED = SIX + (PREVIOUS,)
BODY = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_nlink, s.st_mtime_ns, s.st_ctime_ns)


def read(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         'single-link ordinary complete source: ' + str(path))
    with path.open('rb') as stream:
        opened = stream.fileno()
        import os
        need(signature(os.fstat(opened)) == signature(before), 'same opened source')
        raw = stream.read()
        need(signature(os.fstat(opened)) == signature(before), 'stable opened source')
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         'stable full source through EOF')
    if pin is not None:
        row = identity(raw)
        need((row['bytes'], row['sha256'], row['git_blob_sha1']) == tuple(pin),
             'exact whole source bytes/SHA/Git: ' + str(path))
    return raw


def functions(raw):
    matches = list(BODY.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) and HEADER + b''.join(result.values()) == raw,
         'all functions, exact envelope and complete byte extent')
    return result


def renamed(raw, old, new):
    before, after = ('fn ' + old + '(').encode(), ('fn ' + new + '(').encode()
    need(raw.startswith(before) and raw.count(before) == 1, 'single function declaration rename')
    out = after + raw[len(before):]
    need(before + out[len(after):] == raw, 'whole function inverse after declaration rename')
    return out


def closure(all_functions, roots):
    pending, defined, external = list(roots), set(), set()
    while pending:
        name = pending.pop()
        if name in defined or name in external:
            continue
        if name not in all_functions:
            external.add(name)
            continue
        defined.add(name)
        pending.extend(x.decode() for x in CALL.findall(all_functions[name]))
    return dict(defined=sorted(defined), external=sorted(external))


def compose(parent_raw, narrow_raw, older_raw, registry_raw):
    p, n, older = functions(parent_raw), functions(narrow_raw), functions(older_raw)
    need((len(p), len(n), len(older)) == (2296, 2276, 2269), 'three exact independent endpoints')
    need(not (set(ADDED) & set(p)), 'seven new names have no collision')
    need(tuple(n)[-7:] == ADDED and set(n) == set(older) | set(ADDED), 'complete independent narrow additions')
    need(renamed(n[PREVIOUS], PREVIOUS, 'command') == older['command'], 'entire original2269 fallback')
    independent_inverse = HEADER + b''.join(older['command'] if name == 'command' else body
        for name, body in n.items() if name not in ADDED)
    need(independent_inverse == older_raw, 'all2269 bytes restored from independent2276')
    for name in older:
        if name != 'command':
            need(n[name] == older[name], 'independent narrow preserved function: ' + name)
    wrapper = n['command']
    need(wrapper.count(b'{"value":60002}') == 1
         and b'{"function":"rankn_narrow_copy_command"}' in wrapper
         and b'{"function":"rankn_narrow_copy_previous_command"}' in wrapper,
         'exact new60002 dispatch and complete fallback')
    previous = renamed(p['command'], 'command', PREVIOUS)
    candidate = HEADER + b''.join(wrapper if name == 'command' else body for name, body in p.items())
    candidate += b''.join(n[name] for name in SIX) + previous
    c = functions(candidate)
    need(len(c) == 2303 and tuple(c) == tuple(p) + ADDED, '2303 functions and original order')
    restored = HEADER + b''.join(renamed(c[PREVIOUS], PREVIOUS, 'command') if name == 'command' else body
        for name, body in c.items() if name not in ADDED)
    need(restored == parent_raw, 'complete new2303 to parent2296 inverse')
    preserved = {name: identity(body) for name, body in p.items() if name != 'command'}
    need(len(preserved) == 2295 and all(c[name] == p[name] for name in preserved),
         'all2295 existing bodies byte-identical including Saved/audits/weight-decay/family')
    need(all(c[name] == n[name] for name in SIX), 'six new numerical/command bodies unchanged')
    old_closure, new_closure = closure(n, SIX), closure(c, SIX)
    need(old_closure['external'] == new_closure['external'], 'no new external dependency')
    changed_callees = [dict(name=name, before=identity(n[name]) if name in n else None, after=identity(c[name]))
        for name in new_closure['defined'] if n.get(name) != c[name]]
    registry = json.loads(registry_raw)
    need(registry['audited_main'] == MAIN and registry['schema'] == 'heptatorch.extension-opcodes.registry.v1',
         'parent registration explicitly bound to fixed7fbd')
    old_entries = list(registry['extensions'])
    need(len({r['opcode'] for r in old_entries}) == len(old_entries)
         and 60001 in {r['opcode'] for r in old_entries}
         and 60002 not in {r['opcode'] for r in old_entries}, 'Saved registration retained, narrow slot absent')
    registry['extensions'].append(dict(opcode=60002, wire_version=1,
        owner='typed_saved_narrow2303_main7fbd_v1', handler='rankn_narrow_copy_command',
        operation='Tensor.narrow_copy; bounded CPU noAD copy', status='source-candidate-not-runtime-qualified',
        scope=dict(dtype_ids=[0, 1, 2, 4, 5, 6], rank_min=1, rank_max=64, autograd=False, cuda=False,
                   independent_storage=True, independent_version=True, canonical_contiguous_output=True),
        router=dict(path=PRODUCT + '/changes.hepta', function='command', body=identity(wrapper)),
        response=dict(path=PRODUCT + '/kernels.hepta', function='rankn_narrow_copy_emit_response',
                      body=identity(c['rankn_narrow_copy_emit_response']))))
    registry['scope'].append(60002)
    inverse_registry = json.loads(canonical(registry))
    inverse_registry['extensions'].pop(); inverse_registry['scope'].pop()
    need(inverse_registry == json.loads(registry_raw) and registry['extensions'][:-1] == old_entries,
         'whole semantic registry inverse, all prior claims preserved')
    inverse = dict(schema='heptatorch.saved60001-narrow60002.main2303.whole-inverse.v1', fixed_main=MAIN,
        parent2296=identity(parent_raw), independent2276=identity(narrow_raw), parent2269=identity(older_raw),
        candidate=identity(candidate), replaced=[dict(name='command', before=p['command'].decode(), after=wrapper.decode())],
        added=[dict(name=name, body=c[name].decode(), **identity(c[name])) for name in ADDED],
        original_narrow_previous_command=n[PREVIOUS].decode(),
        parent_registry_before=registry_raw.decode(), combined_registry_after=canonical(registry).decode(),
        whole_source_inverse=True, original2295_bodies_unchanged=True, six_narrow_bodies_unchanged=True,
        numerical_or_qualification_results_transferred=False)
    report = dict(schema='heptatorch.saved60001-narrow60002.main2303.source-report.v1', fixed_main=MAIN,
        source=identity(candidate), functions=2303, blocks=len(re.findall(rb'^block ', candidate, re.M)),
        instructions=candidate.count(b' = '), replaced=['command'], added=list(ADDED),
        preserved2295=preserved, parent2296_complete_inverse=True, independent2276_complete_inverse_to2269=True,
        narrow_closure=dict(original=old_closure, combined=new_closure, differing_complete_bodies=changed_callees),
        dispatch_order=['60002', '60001', 'selected-main2275-original-chain'],
        selected_endpoint_does_not_claim_every_parallel_main_package=True,
        requirements=dict(parameters=16, results=3, image_bytes=16777216, linker_input_bytes=33554432),
        actual_cold=None, actual_ELF=None, actual_native=None, actual_Torch=None,
        cold_2296_or_2276_or_independent2136_not_transferred=True)
    return dict(aggregate_hepta=candidate, kernels_hepta=b''.join(c[name] for name in SIX) + previous,
                changes_hepta=wrapper, registry_json=canonical(registry),
                whole_inverse_json=canonical(inverse), source_report_json=canonical(report))


def main():
    parser = argparse.ArgumentParser()
    for name in ('parent2296', 'parent2269', 'narrow2276', 'registry', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'run source-only composer with -I -S -B and assertions')
    sources = {name: read(getattr(args, name), pin) for name, pin in PINS.items()}
    registry = read(args.registry)
    need(identity(registry)['sha256'] == '1bd617b0019905ccde94c9562f1ac7d77e5722bdcfe60c7a792a32da67deabea',
         'whole fixed parent registry')
    outputs = compose(sources['parent2296'], sources['narrow2276'], sources['parent2269'], registry)
    out = args.output.resolve()
    need(not out.exists(), 'fresh independent source output')
    out.mkdir(parents=True)
    names = {'aggregate_hepta': 'aggregate.hepta', 'kernels_hepta': 'kernels.hepta', 'changes_hepta': 'changes.hepta',
             'registry_json': 'registry.json', 'whole_inverse_json': 'whole-inverse.json', 'source_report_json': 'source-report.json'}
    for key, raw in outputs.items():
        with (out / names[key]).open('xb') as stream:
            stream.write(raw)
    for name, raw in sources.items():
        need(read(getattr(args, name), PINS[name]) == raw, 'all whole inputs unchanged')
    need(read(args.registry) == registry, 'whole registry input unchanged')
    report = json.loads(outputs['source_report_json'])
    print(json.dumps({k: report[k] for k in ('source', 'functions', 'blocks', 'instructions')}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
