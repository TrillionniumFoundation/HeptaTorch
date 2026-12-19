"""Verify the complete Cat4 header-binding derivation before native execution."""
from pathlib import Path
import ast
import hashlib
import json
import stat
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b''.join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def replay(before, edits):
    result = before
    for edit in edits:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(result.count(old) == 1, 'unique complete forward source edit')
        result = result.replace(old, new, 1)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated original interpreter')
    index_raw = (HERE / 'source-index.json').read_bytes()
    index = json.loads(index_raw)
    paths = {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    need(paths == set(index['files']) | {'source-index.json'}, 'closed complete source census')
    contents = {}
    for name, expected in index['files'].items():
        path = HERE / name
        metadata, raw = path.lstat(), path.read_bytes()
        need(stat.S_ISREG(metadata.st_mode) and metadata.st_nlink == 1 and not path.is_symlink()
             and stat.S_IMODE(metadata.st_mode) == 0o644 and pin(raw) == expected,
             'complete regular source bytes and mode: ' + name)
        if name.endswith('.py'):
            compile(raw, str(path), 'exec', dont_inherit=True, optimize=0)
        contents[name] = raw
    changed = {}
    for name, original_path, changed_function, count in (
            ('current_runtime270.py', 'tests/current_runtime270.py', 'make_bindings', 3),
            ('run.py', 'tests/current_runtime_cat4/run.py', 'main', 2),
            ('qualify.py', 'tests/current_runtime_cat4/qualify.py', 'qualify_cat4', 6)):
        before, after = contents['basis/' + name], contents[name]
        proof = json.loads(contents['inverses/' + name + '.json'])
        need((REPOSITORY / original_path).read_bytes() == before,
             'actual original source remains byte identical')
        need(pin(before) == proof['basis'] and pin(after) == proof['derived']
             and proof['whole_source_inverse_exact'] is True and len(proof['edits']) == count,
             'complete source identities and fixed edit census')
        need(replay(before, proof['edits']) == after, 'complete forward derivation')
        inverse = [dict(before=e['after'], after=e['before']) for e in reversed(proof['edits'])]
        need(replay(after, inverse) == before, 'entire original source inverse')
        a, b = definitions(before), definitions(after)
        need(a.keys() == b.keys() and [n for n in a if a[n] != b[n]] == [changed_function],
             'all other original functions and classes remain identical')
        changed[name] = [changed_function]
    adapter_proof = json.loads(contents['inverses/current_runtime270.py.json'])
    need(replay(contents['basis/current_runtime270.py'], adapter_proof['edits'][:2])
         == contents['basis/known-header270.py'], 'entire previously admitted header binding reused')
    need(pin(contents['basis/known-header270.py']) == dict(bytes=11858,
         sha256='a170f0aa081b2228a866db7f7cf2d10db0aa7edba128265e78611ab617565eb3'),
         'immutable known full constructor and four-partition header-domain binding')
    for name in ('packet.py', 'transport.py', 'cases.json'):
        need(contents[name] == (REPOSITORY / 'tests/current_runtime_cat4' / name).read_bytes(),
             'entire original packet, transport and fixed fixture definitions')
    for name, path in (
            ('observer.py', 'tests/current_runtime_original35/observer.py'),
            ('constructor.py', 'tools/current_runtime/successor_admission/constructor.py'),
            ('header-api.py', 'tools/current_runtime/successor_admission/state_header_domain_v1/api.py')):
        need(contents['basis/' + name] == (REPOSITORY / path).read_bytes(),
             'complete actual header-domain source dependency')
    cases = json.loads(contents['cases.json'])
    need(len(cases['cases']) == 4 and [row['name'] for row in cases['cases']] == [
         'cat-saved-list-arena-boundary', 'cat-saved-list-arena-overflow',
         'cat-256-repeated-inputs', 'stack-scalars-axis-0'], 'all four original fixed cases')
    need(cases['packet_sha256'] == pin(contents['packet.py'])['sha256']
         and cases['transport_sha256'] == pin(contents['transport.py'])['sha256'],
         'original packet and transport pins unchanged')
    for name, raw in contents.items():
        need((HERE / name).read_bytes() == raw, 'whole source bytes remain stable')
    need((HERE / 'source-index.json').read_bytes() == index_raw, 'whole source index remains stable')
    result = dict(status='PASS_CAT4_FULL_HEADER_BINDING_SOURCE_ONLY',
        source_index=pin(index_raw), changed_original_functions=changed,
        complete_original_source_inverses=True, original_packet_transport_and_cases_unchanged=True,
        full_known_header_domain_binding_reused=True, original_numerical_and_owner_predicates_retained=True,
        original_native_timeout_seconds=600, native_executed=False, Torch_executed=False,
        full_pytorch_rewrite_complete=False)
    with (HERE.parent / 'source-check.json').open('xb') as stream:
        stream.write((json.dumps(result, indent=2, sort_keys=True) + '\n').encode())
    print(json.dumps(result, sort_keys=True), flush=True)
    return result


if __name__ == '__main__':
    main()
