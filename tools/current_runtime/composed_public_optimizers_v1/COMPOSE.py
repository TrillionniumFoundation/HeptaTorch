#!/usr/bin/env python3
"""Compose the frozen native optimizer sources and their exact public clients."""
import ast
import hashlib
import json
import os
import re
import resource
import signal
import time
import traceback
import types
import zlib
from pathlib import Path

BASE = Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT = BASE / 'root-optimizer-composition-v1'
OUT = ROOT / 'result'
AD = BASE / 'precision/adagrad-public-f32-v1/source-candidate-v1'
HALF = BASE / 'owner/adam-lowprecision-admission-v1/actual-source-v7-v1/result'
RMS = BASE / 'precision/rmsprop-public-f32-v1/reconnected-prepared-v1'
AD_CLIENT = BASE / 'precision/adagrad-public-f32-v1/client-candidate-v1/client/heptatorch'
HALF_CLIENT = BASE / 'owner/adam-lowprecision-admission-v1/client-exact-v1/heptatorch'
SOURCE = 'source82/tools/current_runtime/source/'
RUNTIME = SOURCE + 'runtime.hepta'
U26 = SOURCE + 'units/scan3920v1_26.hepta'
U16 = SOURCE + 'units/scan3920v1_16.hepta'
UMATH = SOURCE + 'units/integration3941_partition_r40_v1.hepta'


def need(ok, label):
    if not ok:
        raise AssertionError(label)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def content(raw):
    p = pin(raw)
    return {k: p[k] for k in ('bytes', 'sha256')}


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def read_exact(path, expected=None):
    need(not path.is_symlink(), 'regular pinned input: ' + str(path))
    with path.open('rb') as f:
        a = os.fstat(f.fileno())
        raw = f.read()
        b = os.fstat(f.fileno())
    physical = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(physical(a) == physical(b) and len(raw) == a.st_size, 'stable whole input: ' + str(path))
    if expected is not None:
        actual = pin(raw)
        need(all(actual[k] == v for k, v in expected.items()), 'whole input pin: ' + str(path))
    return raw, physical(a)


def snapshot(root, expected_profile):
    profile_raw, physical = read_exact(root / 'PROFILE.json', expected_profile)
    profile = json.loads(profile_raw)
    need(len(profile['files']) == 110, 'complete 110 payload population')
    rows = dict(profile['files'])
    for k in ('builder', 'stack_inspector'):
        x = profile[k]
        need(x['path'] not in rows, 'separate fixed helper')
        rows[x['path']] = {k: x[k] for k in ('bytes', 'sha256')}
    data = {'PROFILE.json': profile_raw}
    versions = {'PROFILE.json': physical}
    for name, expected in sorted(rows.items()):
        data[name], versions[name] = read_exact(root / name, expected)
    need(len(data) == 113, 'all 113 original inputs')
    return {'root': root, 'profile': profile, 'data': data, 'versions': versions}


def recheck(snapshot_value):
    for name, old in snapshot_value['data'].items():
        new, physical = read_exact(snapshot_value['root'] / name)
        need(new == old and physical == snapshot_value['versions'][name], 'final complete original reread: ' + name)


def bodies(raw):
    result = {}
    for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n', raw, re.M):
        end = raw.index(b'\nend\n', m.end()) + 5
        name = m[1].decode()
        need(name not in result, 'unique complete function: ' + name)
        result[name] = raw[m.start():end]
    return result


def externals(raw):
    return {m[1].decode(): m[0] for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]* external\(\)\n', raw, re.M)}


def replace_once(raw, before, after):
    need(raw.count(before) == 1, 'unique complete replacement')
    return raw.replace(before, after, 1)


def save(name, raw):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    need(not p.exists(), 'fresh output: ' + name)
    p.write_bytes(raw)


def main():
    start_cpu, start_wall = time.process_time(), time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.getpriority(os.PRIO_PROCESS, 0)))
    signal.alarm(90)
    OUT.mkdir(exist_ok=False)
    a = snapshot(AD / 'package', {'bytes': 146024, 'sha256': '66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7'})
    h = snapshot(HALF / 'package', {'bytes': 137751, 'sha256': 'cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f'})
    need(a['profile']['original14_limits'] == h['profile']['original14_limits'], 'same original 14 limits')
    rms_relation_raw, _ = read_exact(RMS / 'source-candidate-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',
                                    {'git_blob_sha': '00c847f745508f299ba4bb2479859b3d44bd5b09'})
    rr = json.loads(rms_relation_raw)
    recipe = rr['unit_recipe']
    first_runtime, _ = read_exact(RMS / 'source-candidate-v1/package' / RUNTIME, rr['runtime_after'])
    rms_additions = b''.join(x.encode() for x in recipe['additions'])
    need(first_runtime.endswith(rms_additions), 'complete original RMSprop additions')
    common_runtime = replace_once(first_runtime[:-len(rms_additions)], recipe['route_after'].encode(), recipe['route_before'].encode())
    need(pin(common_runtime)['sha256'] == '8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd', 'exact common runtime')
    base, ab, hb = bodies(common_runtime), bodies(a['data'][RUNTIME]), bodies(h['data'][RUNTIME])
    need(len(base) == 4540 and len(ab) == 4547 and len(hb) == 4581, 'complete parent populations')
    need(base.keys() <= ab.keys() and base.keys() <= hb.keys(), 'all original functions retained')
    ca = [n for n in base if ab[n] != base[n]]
    ch = [n for n in base if hb[n] != base[n]]
    na = [n for n in ab if n not in base]
    nh = [n for n in hb if n not in base]
    need(len(ca) == 3 and len(ch) == 10 and not set(ca) & set(ch), 'disjoint changed original functions')
    need(len(na) == 7 and len(nh) == 41 and not set(na) & set(nh), 'disjoint new function names')
    need(all(base[n].splitlines()[0] == ab[n].splitlines()[0] == hb[n].splitlines()[0] for n in base), 'all original ABI headers')
    runtime = a['data'][RUNTIME]
    for n in ch:
        runtime = replace_once(runtime, base[n], hb[n])
    new_half_bodies = b''.join(hb[n] for n in nh)
    runtime += new_half_bodies
    inverse = runtime[:-len(new_half_bodies)]
    for n in reversed(ch):
        inverse = replace_once(inverse, hb[n], base[n])
    need(inverse == a['data'][RUNTIME], 'complete runtime inverse to Adagrad parent')
    cb = bodies(runtime)
    need(len(cb) == 4588, 'complete composed function count')
    need(all(cb[n] == ab[n] for n in ca + na), 'all RMSprop and Adagrad definitions preserved')
    need(all(cb[n] == hb[n] for n in ch + nh), 'all Half Adam definitions preserved')
    need(all(cb[n] == base[n] for n in base if n not in set(ca + ch)), 'all 4527 other original bodies unchanged')

    old_a26 = a['data'][U26]
    old_h26 = h['data'][U26]
    common26 = recipe['before'].encode()
    ca26 = [n for n in ca if n in bodies(old_a26)]
    need(set(ca26) == {'adagrad_previous_owned_optimizer_command', 'adam_scalar64_previous_owned_optimizer_command'}, 'two original public dispatch routes')
    merged26 = old_h26
    for n in ca26:
        need(bodies(old_h26)[n] == base[n], 'Half parent retains complete public route')
        merged26 = replace_once(merged26, base[n], ab[n])
    need(all(n in bodies(old_a26) for n in na), 'all seven public helpers in unit26')
    appended_public = b''.join(ab[n] for n in na)
    merged26 += appended_public
    old_exports = re.search(rb'^exports\(([^)]*)\)\n', merged26, re.M)[0]
    new_exports = old_exports[:-2] + b',' + ','.join(na).encode() + b')\n'
    merged26 = replace_once(merged26, old_exports, new_exports)
    ae, be, he = externals(old_a26), externals(common26), externals(old_h26)
    need(all(ae.get(n) == declaration for n, declaration in be.items()), 'Adagrad retains every original external declaration')
    additions = []
    local = bodies(merged26)
    for name in ae:
        if name in be:
            continue
        declaration = ae[name]
        if name in he:
            need(he[name] == declaration, 'shared additional external ABI')
        elif name in local:
            expected = re.sub(rb' entry\([^)]*\)$', b' external()', local[name].splitlines()[0]) + b'\n'
            need(expected == declaration, 'relocated provider complete ABI')
        else:
            additions.append(declaration)
    new_imports = b''.join(additions)
    first_definition = re.search(rb'^fn [^\n]* entry\([^\n]*\)\n', merged26, re.M).start()
    merged26 = merged26[:first_definition] + new_imports + merged26[first_definition:]
    inv26 = merged26[:-len(appended_public)]
    if new_imports:
        inv26 = replace_once(inv26, new_imports, b'')
    inv26 = replace_once(inv26, new_exports, old_exports)
    for n in reversed(ca26):
        inv26 = replace_once(inv26, ab[n], base[n])
    need(inv26 == old_h26, 'whole unit26 inverse to Half parent')
    merged_math = replace_once(h['data'][UMATH], base['rmsprop_math_denominator'], ab['rmsprop_math_denominator'])
    need(replace_once(merged_math, ab['rmsprop_math_denominator'], base['rmsprop_math_denominator']) == h['data'][UMATH], 'whole math unit inverse')
    manifest = json.loads(a['data'][a['profile']['source_manifest']])
    for unit in manifest['units']:
        name = SOURCE + unit['path']
        if name not in (U26, U16, UMATH):
            need(a['data'][name] == h['data'][name], 'all 61 remaining unit files identical')
    changed = {RUNTIME: runtime, U26: merged26, U16: h['data'][U16], UMATH: merged_math}
    need(a['data'][a['profile']['builder']['path']] == h['data'][h['profile']['builder']['path']], 'same complete original builder')
    builder = types.ModuleType('original_builder_for_optimizer_composition')
    builder.__file__ = str(AD / 'package' / a['profile']['builder']['path'])
    exec(compile(a['data'][a['profile']['builder']['path']], builder.__file__, 'exec'), builder.__dict__)
    need(builder.LIMITS == a['profile']['original14_limits'], 'original builder limits retained')
    parsed = builder.parse_source(runtime)
    counts = {k: parsed[k] for k in ('functions', 'blocks', 'instructions')}
    counts['units_planned'] = len(manifest['units'])
    manifest['name'] = 'current4588-composed-public-optimizers-v1'
    manifest['runtime'].update({k: counts[k] for k in ('functions', 'blocks', 'instructions')}, sha256=pin(runtime)['sha256'])
    for unit in manifest['units']:
        name = SOURCE + unit['path']
        if name in changed:
            unit['sha256'] = pin(changed[name])['sha256']
        unit.pop('expected_object_sha256', None)
    manifest.pop('expected_native_sha256', None)
    changed[a['profile']['source_manifest']] = dump(manifest)
    data = dict(a['data'])
    data.update(changed)
    profile = json.loads(a['data']['PROFILE.json'])
    profile['name'] = manifest['name']
    profile['expected_native_sha256'] = None
    profile['source_counts'] = counts
    profile['source_derivation'] = {
        'schema': 'heptatorch.composed-public-optimizers.complete113.v1',
        'generator': pin(Path(__file__).read_bytes()), 'common_runtime': pin(common_runtime),
        'adagrad_parent_runtime': pin(a['data'][RUNTIME]), 'half_parent_runtime': pin(h['data'][RUNTIME]),
        'adagrad_parent_profile': pin(a['data']['PROFILE.json']), 'half_parent_profile': pin(h['data']['PROFILE.json']),
        'changed_original_functions': ca + ch, 'new_functions': na + nh,
        'all_original_ABI_headers_unchanged': True, 'all_other4527_original_bodies_unchanged': True,
        'original14_limits_unchanged': True, 'whole_runtime_and_unit_inverses': True,
        'native_qualification_inherited': False, 'full_SOURCE_admission': False,
        'whole_Owner_qualification': False, 'numerical_qualified': False,
    }
    for name in profile['files']:
        profile['files'][name] = content(data[name])
    data['PROFILE.json'] = dump(profile)
    for name, raw in data.items():
        save('package/' + name, raw)
    entry_before, _ = read_exact(AD / 'ENTRY.py')
    binding = re.search(rb'^EXPECTED_PROFILE = [^\n]*\n', entry_before, re.M)[0]
    new_binding = b'EXPECTED_PROFILE = ' + json.dumps(content(data['PROFILE.json']), separators=(',', ':')).encode() + b'\n'
    entry_after = replace_once(entry_before, binding, new_binding)
    need(replace_once(entry_after, new_binding, binding) == entry_before, 'complete original entry inverse')
    ast.parse(entry_after)
    save('ENTRY.py', entry_after)
    root = OUT / 'package'
    def bind(path, expected=None):
        name = path.relative_to(root).as_posix()
        raw = data[name]
        need(expected is None or pin(raw)['sha256'] == expected, 'composed source binding')
        return raw
    _, units, summary = builder.check_sources(manifest, root / SOURCE, bind)
    need(all(summary[k] == v for k, v in counts.items()), 'complete counts and dependency graph')

    client_relation_raw, _ = read_exact(RMS / 'client-candidate-v1/COMPLETE_CLIENT_RELATION.json',
                                       {'git_blob_sha': 'd005eef8dcc1dd943c2fbfd0ec2e29633df788ac'})
    cr = json.loads(client_relation_raw)
    client_base = cr['before']['source'].encode()
    need(pin(client_base)['sha256'] == 'c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0', 'current release optimizer prefix')
    client_a, client_h, client_final = {}, {}, {}
    for name, old_pin in cr['original14'].items():
        client_a[name], _ = read_exact(AD_CLIENT / name)
        client_h[name], _ = read_exact(HALF_CLIENT / name)
        if name != 'optim.py':
            need(client_a[name] == client_h[name], 'same complete client file: ' + name)
            need(all(pin(client_a[name])[k] == old_pin[k] for k in ('bytes', 'sha256', 'git_blob_sha')), 'original fixed client file')
            client_final[name] = client_a[name]
    need(len(client_a) == len(client_h) == 14, 'both complete actual client14 populations')
    ac, hc = client_a['optim.py'], client_h['optim.py']
    need(ac.startswith(client_base), 'entire current optimizer prefix in Adagrad client')
    suffix = ac[len(client_base):]
    final_client = hc + suffix
    need(final_client[:len(hc)] == hc and client_base + final_client[len(hc):] == ac, 'complete client composition inverse')
    old_ast, a_ast, h_ast, final_ast = map(ast.parse, (client_base, ac, hc, final_client))
    norm = lambda nodes: ast.dump(ast.Module(body=nodes, type_ignores=[]))
    need(norm(a_ast.body[:len(old_ast.body)]) == norm(old_ast.body), 'original prefix AST in public optimizers')
    need(norm(final_ast.body[:len(h_ast.body)]) == norm(h_ast.body), 'entire Half client AST preserved')
    need(norm(final_ast.body[len(h_ast.body):]) == norm(a_ast.body[len(old_ast.body):]), 'entire RMSprop and Adagrad appended AST preserved')
    client_final['optim.py'] = final_client
    for name, raw in client_final.items():
        save('client/heptatorch/' + name, raw)
    save('client/FILES.json', dump({n: pin(v) for n, v in client_final.items()}))

    relation = {
        'schema': 'heptatorch.composed-public-optimizers.complete-inverses.v1',
        'common_runtime': pin(common_runtime), 'adagrad_runtime': pin(a['data'][RUNTIME]),
        'half_runtime': pin(h['data'][RUNTIME]), 'composed_runtime': pin(runtime),
        'runtime_replacements': {n: {'before': base[n].decode(), 'after': hb[n].decode()} for n in ch},
        'runtime_appended': new_half_bodies.decode(),
        'all_original_function_rows': [{'name': n, 'common': pin(base[n]), 'composed': pin(cb[n]), 'ABI_unchanged': True} for n in base],
        'changed_units': [{'path': n, 'adagrad_before': a['data'][n].decode(), 'half_before': h['data'][n].decode(), 'after': data[n].decode()} for n in (U26, U16, UMATH)],
        'complete_adagrad_profile_before': a['data']['PROFILE.json'].decode(),
        'complete_profile_after': data['PROFILE.json'].decode(),
        'manifest_before': a['data'][a['profile']['source_manifest']].decode(),
        'manifest_after': data[a['profile']['source_manifest']].decode(),
        'entry_before': entry_before.decode(), 'entry_after': entry_after.decode(),
        'client_original_prefix': client_base.decode(), 'client_adagrad_before': ac.decode(),
        'client_half_before': hc.decode(), 'client_after': final_client.decode(),
        'all13_other_client_files': {n: pin(v) for n, v in client_final.items() if n != 'optim.py'},
    }
    relation_raw = dump(relation)
    relation_z = zlib.compress(relation_raw, 9)
    need(zlib.decompress(relation_z) == relation_raw, 'whole relation compression round trip')
    save('COMPLETE_COMPOSITION_RELATION.json.zlib', relation_z)
    recheck(a)
    recheck(h)
    for name in client_a:
        need(read_exact(AD_CLIENT / name)[0] == client_a[name], 'final whole Adagrad client reread')
        need(read_exact(HALF_CLIENT / name)[0] == client_h[name], 'final whole Half client reread')
    for name, raw in data.items():
        need(read_exact(root / name)[0] == raw, 'complete composed physical reread')
    report = {
        'schema': 'heptatorch.composed-public-optimizers.preparation.v1',
        'status': 'PASS_COMPLETE_COMPOSITION_INVERSES_AND_ORIGINAL113_SOURCE_ENVELOPE',
        'source': summary, 'runtime': pin(runtime), 'profile': pin(data['PROFILE.json']),
        'entry': pin(entry_after), 'client_optim': pin(final_client),
        'changed_original_functions': ca + ch, 'new_functions': na + nh,
        'original_body_conflicts': [], 'added_name_conflicts': [],
        'all4540_original_ABI_headers_unchanged': True, 'all4527_other_original_bodies_unchanged': True,
        'all61_other_unit_files_unchanged': True, 'all113_parent_and_candidate_inputs_fully_read': True,
        'all28_actual_parent_client_files_fully_read': True, 'all13_other_client_files_unchanged': True,
        'complete_runtime_unit_entry_and_client_inverses': True,
        'all64_module_dependencies_acyclic': True, 'original14_limits': profile['original14_limits'],
        'relation': {'decoded': pin(relation_raw), 'compressed': pin(relation_z)},
        'unit26': {k: units[[e[0]['name'] for e in units].index('scan3920v1_26')][2][k] for k in ('functions', 'blocks', 'instructions')},
        'child_CPU_seconds': time.process_time() - start_cpu, 'wall_seconds': time.monotonic() - start_wall,
        'limits': {'CPU_seconds': 60, 'wall_seconds': 90, 'AS_bytes': 2147483648, 'nice': 19},
        'source_VM_executed': False, 'native_executed': False, 'Torch_executed': False,
        'parent_numerical_failures_reclassified': False, 'full_SOURCE_admission': False,
        'whole_Owner_qualification': False, 'aggregate_cgroup_qualification': False,
        'full_pytorch_rewrite_complete': False,
    }
    save('REPORT.json', dump(report))
    print(json.dumps({k: report[k] for k in ('status', 'runtime', 'profile', 'client_optim', 'child_CPU_seconds', 'wall_seconds', 'unit26')}))


if __name__ == '__main__':
    try:
        main()
    except BaseException:
        (ROOT / 'FAILURE.txt').write_text(traceback.format_exc())
        raise
