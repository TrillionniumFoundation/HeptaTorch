#!/usr/bin/env python3
"""Ordinary local Git checks for complete owned objects and preserved base trees."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parent
raw = (root / 'actual-v5-program.py').read_bytes()
assert len(raw) == 16238 and hashlib.sha256(raw).hexdigest() == 'e2b3d400fea417c5bc30111f300d0b2923a1da9aabc2ee117221675a9c7dfa91'
tree = ast.parse(raw)
helpers = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('parse_git_tree', 'verify_local_blobs')]
assert len(helpers) == 2
scope = {}
exec(compile(ast.Module(body=helpers, type_ignores=[]), '<complete-actual-v5-helpers>', 'exec'), scope)
parse, verify = scope['parse_git_tree'], scope['verify_local_blobs']
out = root / 'v5-local-partial-object-controls-v2'
out.mkdir(exist_ok=False)
repo = out / 'git'
git = shutil.which('git')
assert git
commands = []


def run(args, data=None, success=True):
    argv = [git, '--git-dir=' + str(repo), *args]
    p = subprocess.run(argv, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    commands.append(dict(argv=argv, exit_code=p.returncode, stdout=base64.b64encode(p.stdout).decode(), stderr=base64.b64encode(p.stderr).decode(), stdout_EOF=True, stderr_EOF=True))
    (out / 'commands.json').write_text(json.dumps(commands, sort_keys=True, indent=2) + '\n')
    if success:
        assert p.returncode == 0, (argv, p.stderr)
    return p


run(['init', '--bare', '--template=', str(repo)])
old_data = b'fixed untouched original bytes\0\n' * 3
old_sha = run(['hash-object', '-w', '--stdin'], old_data).stdout.decode().strip()
run(['read-tree', '--empty'])
run(['update-index', '--add', '--cacheinfo', '100644,' + old_sha + ',fresh/legacy.bin'])
base = run(['write-tree']).stdout.decode().strip()
old_listing = run(['ls-tree', '-r', '-z', '--full-tree', base]).stdout
existing = parse(old_listing)
old_object = repo / 'objects' / old_sha[:2] / old_sha[2:]
assert old_object.is_file() and old_object.stat().st_nlink == 1
old_object.unlink()
uploads = {'fresh/binary.bin': b'new complete\0payload\nwith line breaks\xff', 'fresh/empty.bin': b''}
entries = []
for path, data in uploads.items():
    sha = run(['hash-object', '-w', '--stdin'], data).stdout.decode().strip()
    assert sha == hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    entries.append(dict(path=path, sha=sha, mode='100644', type='blob'))
    run(['update-index', '--add', '--cacheinfo', '100644,' + sha + ',' + path])
batch = ('\n'.join(row['sha'] for row in entries) + '\n').encode()
whole = run(['cat-file', '--batch'], batch).stdout
assert verify(whole, entries, uploads) is True
ordinary = run(['write-tree'], success=False)
assert ordinary.returncode != 0
candidate = run(['write-tree', '--missing-ok']).stdout.decode().strip()
actual_tree = parse(run(['ls-tree', '-r', '-z', '--full-tree', candidate]).stdout)
wanted = dict(existing)
wanted.update({row['path']: (row['mode'], row['type'], row['sha']) for row in entries})
assert actual_tree == wanted and existing['fresh/legacy.bin'][2] == old_sha
rejected = []


def reject(name, callback):
    try:
        callback()
    except (AssertionError, ValueError, IndexError):
        rejected.append(name)
    else:
        raise AssertionError('control accepted: ' + name)


reject('trailing-output-bytes', lambda: verify(whole + b'extra', entries, uploads))
reject('changed-object-header', lambda: verify(b'x' + whole[1:], entries, uploads))
first_end = whole.index(b'\n') + 1
reject('changed-complete-payload', lambda: verify(whole[:first_end] + bytes([whole[first_end] ^ 1]) + whole[first_end + 1:], entries, uploads))
reject('duplicate-tree-path', lambda: parse(old_listing + old_listing))
missing = entries[-1]['sha']
missing_object = repo / 'objects' / missing[:2] / missing[2:]
assert missing_object.is_file() and missing_object.stat().st_nlink == 1
missing_object.unlink()
incomplete = run(['cat-file', '--batch'], batch).stdout
reject('actually-missing-owned-object', lambda: verify(incomplete, entries, uploads))
assert len(rejected) == 5
report = dict(status='PASS_LOCAL_PARTIAL_OBJECT_TREE_AND_COMPLETE_OWNED_PAYLOAD_CONTROLS', positive=['all_owned_objects_whole_payload_readback', 'all_base_paths_modes_types_and_ids_preserved'], rejected=rejected, original_write_tree_exit=ordinary.returncode, original_write_tree_stderr=ordinary.stderr.decode(), complete_tree_entries=len(actual_tree), commands=commands, network_used=False, GitHub_ref_changed=False, source408_or_owner311_gate_executed=False, native_executed=False, Torch_executed=False, scope='Local bounded object-store behavior only; this does not reproduce or claim the remote120-second timeout.')
(out / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ('status', 'positive', 'rejected', 'original_write_tree_exit', 'complete_tree_entries', 'network_used', 'GitHub_ref_changed')}))
