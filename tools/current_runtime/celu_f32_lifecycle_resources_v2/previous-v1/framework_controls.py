#!/usr/bin/env python3
"""Complete byte inverses for the separate CELU lifetime/resource supplement."""
import ast
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def reverse(raw, row, original):
    need(sha(raw) == row['derived_sha256'] and len(raw) == row['derived_bytes'], 'entire derived source identity')
    need(sha(original) == row['original_sha256'] and len(original) == row['original_bytes'], 'entire original source identity')
    restored = raw
    previous = len(raw) + 1
    for change in reversed(row['changes']):
        a, b = change['new_start'], change['new_end']
        need(0 <= a <= b < previous and restored[a:b] == bytes.fromhex(change['new_hex']),
             'each non-overlapping complete derived byte span')
        restored = restored[:a] + bytes.fromhex(change['old_hex']) + restored[b:]
        previous = a + 1
    need(restored == original, 'whole inverse is byte-identical to the entire frozen original')
    forward = original
    previous = len(original) + 1
    for change in reversed(row['changes']):
        a, b = change['old_start'], change['old_end']
        need(0 <= a <= b < previous and forward[a:b] == bytes.fromhex(change['old_hex']),
             'each non-overlapping complete original byte span')
        forward = forward[:a] + bytes.fromhex(change['new_hex']) + forward[b:]
        previous = a + 1
    need(forward == raw, 'whole forward derivation restores the complete actual new file')
    return restored


def bodies(raw):
    source = raw.decode()
    lines = source.splitlines(keepends=True)
    return {node.name: ''.join(lines[node.lineno-1:node.end_lineno]).encode()
            for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}


def verify(here, root=None):
    here = Path(here)
    record = json.loads((here / 'framework-derivation.json').read_bytes())
    need(record['schema'] == 'heptatorch.celu-lifecycle-resources.complete-byte-derivation.v1', 'one exact core derivation schema')
    need(record['native_execution_performed'] is record['old_1612_modified'] is False, 'independent source-only addition')
    sources, rows = {}, []
    for name, row in record['files'].items():
        path, old_path = here / name, here / row['template']
        raw, original = path.read_bytes(), old_path.read_bytes()
        reverse(raw, row, original)
        sources[path.resolve()] = raw
        sources[old_path.resolve()] = original
        if root is not None:
            tracked = Path(root) / row['original_repository_path']
            need(tracked.read_bytes() == original, 'entire template equals the frozen published GELU source')
            sources[tracked.resolve()] = original
        rows.append(dict(file=name, original_sha256=sha(original), derived_sha256=sha(raw),
                         complete_inverse=True, replacement_spans=len(row['changes'])))
    actual = bodies((here / 'gate.py').read_bytes())
    original = bodies((here / 'templates/gate.py').read_bytes())
    helpers = json.loads((here / 'original-helper-functions.json').read_bytes())
    need(set(helpers) == {'counter', 'compare', 'audit', 'check_result'}, 'all four fixed physical and numeric helpers')
    for name, expected in helpers.items():
        need(actual[name] == original[name] and sha(actual[name]) == expected['sha256']
             and len(actual[name]) == expected['bytes'], 'exact unchanged helper body: ' + name)
    for name in ('framework-derivation.json', 'original-helper-functions.json', 'framework_controls.py'):
        sources[(here / name).resolve()] = (here / name).read_bytes()
    return sources, dict(status='PASS_COMPLETE_SUPPLEMENT_SOURCE_INVERSES_ONLY', files=rows,
                         unchanged_helpers=helpers, native_execution_performed=False)
