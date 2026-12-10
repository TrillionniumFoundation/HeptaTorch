#!/usr/bin/env python3
"""Recompute both complete Git tree objects and check the one release change."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TARGET = '31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457'
BUILD = 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
LOCK = 'ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944'


def need(value, message):
    if not value:
        raise ValueError(message)


def read(name):
    return json.loads((HERE / name).read_bytes())


def git_tree(value):
    need(value['truncated'] is False and len(value['tree']) == 74, 'complete original 74-entry root tree')
    rows = value['tree']
    need(len({row['path'] for row in rows}) == len(rows)
         and all('/' not in row['path'] and '\0' not in row['path'] for row in rows), 'unique complete root names')
    key = lambda row: row['path'].encode() + (b'/' if row['type'] == 'tree' else b'\0')
    need(rows == sorted(rows, key=key), 'original complete Git entry ordering')
    raw = b''.join(row['mode'].lstrip('0').encode() + b' ' + row['path'].encode() + b'\0'
                   + bytes.fromhex(row['sha']) for row in rows)
    digest = hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    need(digest == value['sha'], 'whole Git root tree identity recomputed from every mode, name and object id')
    return {row['path']: {name:row[name] for name in ('mode','type','sha')} for row in rows}


def main():
    need(hashlib.sha256((HERE / 'recorded-oracle-lock.json').read_bytes()).hexdigest() == LOCK,
         'the complete existing original oracle lock was copied byte for byte')
    lock = read('recorded-oracle-lock.json')
    release, wheel = read('release-commit.json'), read('wheel-build-commit.json')
    a, b = read('release-tree.json'), read('wheel-tree.json')
    need(release['sha'] == TARGET and wheel['sha'] == BUILD and [p['sha'] for p in release['parents']] == [BUILD]
         and release['tree']['sha'] == a['sha'] and wheel['tree']['sha'] == b['sha'],
         'both exact commits bind their root trees and the release has this sole direct parent')
    left, right = git_tree(a), git_tree(b)
    need(left.keys() == right.keys(), 'every original root name retained')
    changed = sorted(name for name in left if left[name] != right[name])
    need(changed == ['pyproject.toml'], 'only the declared release lint configuration differs')
    same = {name:row['sha'] for name,row in left.items() if row['type'] == 'tree' and row == right[name]}
    recorded = lock['release_source_equivalence']
    need(recorded['inventory_commit'] == TARGET and recorded['wheel_build_commit'] == BUILD
         and recorded['release_root_tree'] == a['sha'] and recorded['wheel_build_root_tree'] == b['sha']
         and recorded['identical_subtrees'] == same and len(same) == 23
         and recorded['changed_paths'] == changed
         and recorded['release_pyproject_blob'] == left['pyproject.toml']['sha']
         and recorded['wheel_pyproject_blob'] == right['pyproject.toml']['sha']
         and recorded['torch_git_matches_upstream_pin'] is False,
         'the current independent complete tree comparison agrees with every recorded subtree and changed blob')
    change = read('release-change.json')
    need(change['sha'] == TARGET and len(change['files']) == 1
         and change['files'][0]['filename'] == 'pyproject.toml', 'one exact release commit diff')
    patch = change['files'][0]['patch'].splitlines()
    added = [line[1:] for line in patch if line.startswith('+') and not line.startswith('+++')]
    deleted = [line[1:] for line in patch if line.startswith('-') and not line.startswith('---')]
    need(len(added) == 5 and not deleted and added[-1] == 'target-version = "py310"'
         and all(line.startswith('#') for line in added[:-1]) and ' [tool.ruff]' in patch,
         'exactly four comments and the Ruff target-version line, with no deletion')
    files = {path.name:dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
             for path in sorted(HERE.iterdir()) if path.is_file() and path.name != 'report.json'}
    result = dict(schema='heptatorch.integrated-activation1052.target-source-alignment.v1',
        status='PASS_EXACT_RELEASE_SOURCE_LINKAGE_ONLY', inventory_commit=TARGET, oracle_build_commit=BUILD,
        commits_identical=False, wheel_build_is_direct_parent=True, changed_paths=changed,
        complete_root_entry_counts=[len(left),len(right)], root_tree_objects_recomputed=True,
        release_root_tree=a['sha'], wheel_root_tree=b['sha'], identical_source_subtrees=same,
        added_lint_configuration_lines=5, deleted_lines=0, current_oracle_lock_sha256=LOCK,
        exact_official_wheel_sha256=lock['oracle']['wheel']['sha256'],
        official_wheel_custody_reexecuted_by_this_audit=False,
        native_executed=False, Torch_executed=False, full_API_numeric_equivalence_measured=False,
        qualification_transfer_to_other_builds_allowed=False,
        all_original_component_and_inherited_matrices_still_required=True,
        full_pytorch_rewrite_complete=False, inputs=files, python=sys.version)
    with (HERE / 'report.json').open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key:result[key] for key in ('status','inventory_commit','oracle_build_commit',
        'changed_paths','complete_root_entry_counts','root_tree_objects_recomputed','full_API_numeric_equivalence_measured')}))


if __name__ == '__main__':
    main()
