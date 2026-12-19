#!/usr/bin/env python3
"""Rebind only exact source/projection identities; preserve every original gate."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated source process')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('package', 'parent', 'candidate', 'basis', 'source-package', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), 'new output only')
    files = {p.name: p.read_bytes() for p in args.package.iterdir() if p.is_file()}
    lock = json.loads(files['source-lock.json'])
    need(len(files) == 14 and set(files) == {r['path'] for r in lock['files']} | {'source-lock.json'},
         'entire original fourteen-file package')
    need(pin(files['source-lock.json']) == dict(bytes=2889, sha256='f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d'),
         'fixed whole cumprod3844 projection lock')
    for row in lock['files']:
        need(pin(files[row['path']]) == {k: row[k] for k in ('bytes', 'sha256')}
             and stat.S_IMODE((args.package / row['path']).stat().st_mode) == 0o644,
             'whole original source and mode')
    D = module('storagegrowth3845_derivation', args.source_package / 'derive.py')
    parent, candidate = args.parent.read_bytes(), args.candidate.read_bytes()
    expected, old, current = D.derive(parent)
    need(candidate == expected, 'complete source forward and inverse')
    base = args.basis / 'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
    B = module('storagegrowth3845_original_builder', base / 'build_portable.py')
    P = module('storagegrowth3845_original_projector', args.package / 'basis-project.py')
    owners, rng = (base / 'owners.hepta').read_bytes(), (base / 'rng03.hepta').read_bytes()
    def original(raw):
        modules, definitions, edges, roots, reached = P.graph(B, raw, owners, rng)
        return raw[:raw.index(b'fn ')] + b''.join(body for name, body in modules['core']['definitions'].items()
                                                 if ('core', name) in reached)
    before, after = original(parent), original(candidate)
    policy = json.loads(files['policy.json'])
    need(pin(parent) == {k: policy['source'][k] for k in ('bytes', 'sha256')}
         and pin(before) == {k: policy['original_projection'][k] for k in ('bytes', 'sha256')},
         'entire original parent projection')
    reverse = after
    for name in current.keys() - old.keys():
        need(reverse.count(current[name]) == 1, 'each new helper reached once')
        reverse = reverse.replace(current[name], b'', 1)
    need(reverse.count(current[D.TARGET]) == 1, 'one reachable changed dispatch')
    reverse = reverse.replace(current[D.TARGET], old[D.TARGET], 1)
    need(reverse == before, 'entire original projection inverse')
    changed = json.loads(files['policy.json'])
    changed['source'] = {**pin(candidate), 'functions': 3845}
    changed['original_projection'] = {**pin(after), 'functions': B.parse_source(after)['functions']}
    text = files['policy.json'].decode()
    edits = []
    for key in ('source', 'original_projection'):
        oldblock = json.dumps(policy[key], indent=2).replace('\n', '\n  ')
        newblock = json.dumps(changed[key], indent=2).replace('\n', '\n  ')
        need(text.count(oldblock) == 1, 'one exact policy value')
        text = text.replace(oldblock, newblock, 1)
        edits.append(dict(before=oldblock, after=newblock, key=key))
    updated = text.encode()
    need(json.loads(updated) == changed and len(updated) == len(files['policy.json']), 'only two policy identities')
    serialization_before = updated.decode()
    updated = (json.dumps(changed, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    need(json.loads(updated) == changed, 'complete serialization preserves exactly two changed values')
    edits.append(dict(before=serialization_before, after=updated.decode(), key='complete_serialization'))
    text = updated.decode()
    for edit in reversed(edits):
        need(text.count(edit['after']) == 1, 'one exact policy inverse')
        text = text.replace(edit['after'], edit['before'], 1)
    need(text.encode() == files['policy.json'], 'whole policy inverse')
    oldsha, newsha = pin(files['policy.json'])['sha256'], pin(updated)['sha256']
    locktext = files['source-lock.json'].decode()
    need(locktext.count(oldsha) == 1, 'one policy source-lock row')
    newlock = locktext.replace(oldsha, newsha, 1).encode()
    need(newlock.decode().replace(newsha, oldsha, 1).encode() == files['source-lock.json'], 'whole source lock inverse')
    lock_record = json.loads(newlock)
    policy_row = next(row for row in lock_record['files'] if row['path'] == 'policy.json')
    old_git = policy_row['git_blob']
    new_git = hashlib.sha1(b'blob ' + str(len(updated)).encode() + b'\0' + updated).hexdigest()
    policy_row['git_blob'] = new_git
    newlock = (json.dumps(lock_record, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    recovered = newlock.decode().replace(newsha, oldsha, 1).replace(new_git, old_git, 1).encode()
    need(recovered == files['source-lock.json'], 'whole source lock SHA and actual Git blob inverse')
    args.output.mkdir(parents=True)
    for name, raw in {**files, 'policy.json': updated, 'source-lock.json': newlock}.items():
        D.save(args.output / name, raw)
    report = dict(status='PASS_EXACT_SOURCE_AND_PROJECTION_INVERSES_ONLY', parent=pin(parent),
                  source=pin(candidate), original_parent_projection=pin(before), original_projection=pin(after),
                  source_lock=pin(newlock), policy_inverse=dict(before=pin(files['policy.json']), after=pin(updated), edits=edits),
                  lock_inverse=dict(before=pin(files['source-lock.json']), after=pin(newlock), only_changed_row='policy.json'),
                  unchanged12_files={n: pin(b) for n, b in files.items() if n not in ('policy.json', 'source-lock.json')},
                  original_budgets_unchanged=policy['budgets'] == changed['budgets'], whole_parent_inverse=True,
                  whole_projection_inverse=True, compiler_executed=False, native_executed=False, numeric_qualification_granted=False)
    D.save(args.output.parent / (args.output.name + '-derivation.json'), (json.dumps(report, sort_keys=True, indent=2) + '\n').encode())
    need(args.parent.read_bytes() == parent and args.candidate.read_bytes() == candidate
         and all((args.package / n).read_bytes() == b for n, b in files.items()), 'all original inputs unchanged')
    print(json.dumps({k: report[k] for k in ('status', 'source', 'original_projection', 'source_lock')}, sort_keys=True))

if __name__ == '__main__':
    main()
