"""Read the complete actual I64 image and derive its original entry-model basis."""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


FUNCTION = re.compile(rb'^fn (\w+)\([^\n]* entry\([^\n]*\n.*?^end\n', re.M | re.S)
CALL = re.compile(rb'\bcall\([^\n]*?\) \{"function":"([A-Za-z0-9_]+)"\}')
FIELDS = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns', 'st_mode', 'st_nlink')


def main():
    request_raw = sys.stdin.buffer.read()
    request = json.loads(request_raw)
    root = Path(request['output'])
    need(root.is_absolute() and root.resolve() == root and not root.exists(), 'fresh actual-source inspection')
    root.mkdir()
    (root / 'request.json').write_bytes(request_raw)
    (root / 'producer.py').write_bytes(Path(__file__).read_bytes())
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve() == path, 'actual canonical file path')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'unique actual regular file')
        raw = path.read_bytes()
        after = path.lstat()
        need(all(getattr(before, field) == getattr(after, field) for field in FIELDS)
             and len(raw) == before.st_size, 'whole stable physical read')
        if expected is not None:
            need((len(raw), sha(raw)) == (expected['bytes'], expected['sha256']), 'complete fixed actual pin: ' + str(path))
        record = dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode),
                      physical={field: getattr(before, field) for field in FIELDS})
        if str(path) in records:
            need(records[str(path)] == record, 'whole original physical identity unchanged')
        records[str(path)] = record
        return raw
    original_raw = read(request['original_basis_path'], request['original_basis_pin'])
    need((len(original_raw), sha(original_raw)) == (148010, 'cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63'), 'whole original classifier basis')
    original = json.loads(original_raw)
    (root / 'original-entry-classifier-basis.json').write_bytes(original_raw)
    raw = {name: read(row['path'], row) for name, row in request['actual_inputs'].items()}
    modules = {}
    for module in ('aggregate', 'owners', 'rng03'):
        found = list(FUNCTION.finditer(raw[module]))
        bodies = {m[1].decode(): m[0] for m in found}
        need(len(found) == len(bodies) and found, 'complete unique actual definitions')
        if module == 'aggregate':
            need(len(bodies) == 3395 and raw[module][:found[0].start()] + b''.join(m[0] for m in found) == raw[module], 'complete actual3395 source partition')
        modules[module] = bodies
        for name, body in bodies.items():
            need(len(CALL.findall(body)) == len(re.findall(rb' = call\(', body)), 'every complete actual callee attribute parsed: ' + module + ':' + name)
    need(len(modules['owners']) == 10 and len(modules['rng03']) == 18, 'whole actual linked module populations')
    aggregate, owners = modules['aggregate'], modules['owners']
    excluded = {'entry', 'make_trial', 'generator_step', 'mux_refuse_generator', 'mux_refuse_tensor'}
    rng_exports = re.search(rb'^exports\(([^\n]*)\)', raw['rng03'], re.M)
    need(rng_exports is not None, 'complete actual RNG export declaration')
    rng_exports = set(rng_exports[1].decode().split(','))
    queue = list(original['bodies']) + ['step']
    selected = {}
    evaluated_calls = {}
    while queue:
        name = queue.pop()
        if name in selected:
            continue
        need(name not in excluded, 'special original pre-entry boundary is not interpreted')
        hits = [(module, body[name]) for module, body in modules.items()
                if name in body and (module != 'rng03' or name in rng_exports)]
        need(len(hits) == 1, 'unambiguous actual evaluated definition: ' + name)
        module, body = hits[0]
        need(module in ('aggregate', 'owners'), 'original evaluator has no implicit RNG interpretation')
        selected[name] = (module, body)
        calls = [name.decode() for name in CALL.findall(body)]
        evaluated_calls[name] = calls
        queue.extend(name for name in calls if name not in excluded)
    basis = json.loads(original_raw)
    basis['aggregate'] = dict(bytes=len(raw['aggregate']), sha256=sha(raw['aggregate']), functions=3395)
    basis['owners_source'] = raw['owners'].decode('ascii')
    basis['owners_sha256'] = sha(raw['owners'])
    basis['bodies'] = {name: body.decode('ascii') for name, (module, body) in sorted(selected.items()) if module == 'aggregate'}
    basis['body_pins'] = {name: dict(bytes=len(body.encode()), sha256=sha(body.encode())) for name, body in basis['bodies'].items()}
    graph = {}
    for module, bodies in modules.items():
        for name, body in bodies.items():
            graph.setdefault(name, []).append(dict(source=request['actual_inputs'][module]['path'], bytes=len(body),
                sha256=sha(body), calls=[n.decode() for n in CALL.findall(body)]))
    closures = {}
    selected_graph = {}
    for first in original['no_entry']['roots']:
        queue, seen = [first], set()
        while queue:
            name = queue.pop()
            if name in seen:
                continue
            need(name != 'entry' and name in graph, 'entire actual conservative no-entry closure')
            seen.add(name)
            selected_graph[name] = graph[name]
            for definition in graph[name]:
                queue.extend(definition['calls'])
        closures[first] = sorted(seen)
    basis['no_entry'] = dict(roots=original['no_entry']['roots'], closures=closures, bodies=selected_graph,
        source_pins={row['path']: dict(bytes=len(raw[name]), sha256=sha(raw[name]))
                     for name, row in request['actual_inputs'].items() if name in modules},
        same_name_definitions_conservatively_unioned=True)
    prefix = base64.b64decode(original['startup']['constant_prefix_base64'], validate=True)
    page = raw['native'][:4096]
    holes = ((96,8),(104,8),(372,8),(875,4),(1357,4))
    need(len(prefix) == 1485 and len(page) == 4096, 'complete actual Session startup')
    need(all(a == b or any(at <= index < at+size for at,size in holes)
             for index,(a,b) in enumerate(zip(prefix,page))), 'only original linker startup patch sites')
    need(page[1485:] == bytes(4096-1485) and page[764:773] == bytes.fromhex('49c744247800001000'), 'entire original startup padding and Session capacity')
    basis['startup']['actual_prefix_base64'] = base64.b64encode(page).decode()
    proof = basis['startup']['proof']
    proof.update(native_sha256=sha(raw['native']), native_bytes=len(raw['native']), page_sha256=sha(page),
        actual_difference_offsets=[i for i,(a,b) in enumerate(zip(prefix,page)) if a != b],
        filesz=str(struct.unpack_from('<Q',page,96)[0]), memsz=str(struct.unpack_from('<Q',page,104)[0]),
        budget_word=str(struct.unpack_from('<Q',page,372)[0]))
    need(int(proof['filesz']) == len(raw['native']) and int(proof['memsz']) == len(raw['native']), 'actual startup exact executable size')
    basis_raw = encoded(basis)
    (root / 'actual-entry-classifier-basis.json').write_bytes(basis_raw)
    (root / 'actual-entry-classifier-basis.json.gz').write_bytes(gzip.compress(basis_raw, mtime=0))
    differences = {}
    for name, previous in original['bodies'].items():
        current = aggregate[name]
        if current != previous.encode():
            differences[name] = dict(original=previous, actual=current.decode(),
                original_sha256=sha(previous.encode()), actual_sha256=sha(current))
    extra = {}
    for name, row in request['complete_records'].items():
        original_record = read(row['path'], row if 'sha256' in row else None)
        destination = root / (name + '.gz')
        destination.write_bytes(gzip.compress(original_record, mtime=0))
        extra[name] = dict(source=records[row['path']], gzip=dict(path=str(destination), bytes=destination.stat().st_size, sha256=sha(destination.read_bytes())))
    for path in list(records):
        read(path)
    result = dict(schema='heptatorch.I64-full35.actual-entry-model-capture.v1', status='PASS_ACTUAL_SOURCE_CAPTURE_ONLY',
        actual_inputs=records, inputs_rechecked=True, original_basis=dict(bytes=len(original_raw),sha256=sha(original_raw)),
        actual_basis=dict(path=str(root/'actual-entry-classifier-basis.json'), bytes=len(basis_raw),sha256=sha(basis_raw)),
        actual_basis_gzip=dict(path=str(root/'actual-entry-classifier-basis.json.gz'), bytes=(root/'actual-entry-classifier-basis.json.gz').stat().st_size,sha256=sha((root/'actual-entry-classifier-basis.json.gz').read_bytes())),
        complete_evaluated_calls=evaluated_calls, evaluated_aggregate_functions=len(basis['bodies']),
        complete_no_entry_closure_sizes={name:len(rows) for name,rows in closures.items()},
        complete_changed_original_bodies=differences, original_startup_outside_patch_sites_unchanged=True,
        complete_records=extra, interpreter_model_executed=False, native_executed=False,Torch_executed=False,
        original35_qualified=False)
    result_raw=encoded(result)
    (root/'report.json').write_bytes(result_raw)
    print(json.dumps(dict(status=result['status'],actual_basis=result['actual_basis'],actual_basis_gzip=result['actual_basis_gzip'],
        changed_original_functions=sorted(differences),evaluated_aggregate_functions=len(basis['bodies']),
        complete_records=extra,report=dict(path=str(root/'report.json'),bytes=len(result_raw),sha256=sha(result_raw))),sort_keys=True))


if __name__ == '__main__':
    main()
