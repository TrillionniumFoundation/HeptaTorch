#!/usr/bin/env python3
"""Rejoin the complete HIA source and replay its exact original composition."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INDEX_SHA = '41526f31a17dca0b1a8dcae4f3fd400f3432364876cef02583caac142ade87eb'
SOURCE = {'bytes': 9195082, 'sha256': '2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'}
PARENT = {'bytes': 9091888, 'sha256': '012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'}
PACKAGE = 'tools/current_runtime/typed_clone_view2774_v3/'
ORIGINALS = {
    PACKAGE+'compose.py': '6da0d6d8c8cadd5bf95b70d39efbd12799327654fcb81482f7aed4dddd90be8d',
    PACKAGE+'basis-hia-dsl.py': '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77',
    PACKAGE+'tools/current_runtime/typed_view_retained2743_v2/basis-source-checker.py': '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7',
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary source file: '+str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, 'source changed while reading: '+str(path))
    return raw

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'use Python -I -S -B with assertions')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inputs = {}

    def bind(path, expected=None):
        path = path.resolve(strict=True)
        raw = read(path)
        actual = pin(raw)
        if isinstance(expected, str):
            need(actual['sha256'] == expected, 'SHA-256 mismatch: '+str(path))
        elif expected is not None:
            need(actual == expected, 'complete source mismatch: '+str(path))
        previous = inputs.get(str(path))
        need(previous is None or previous == actual, 'bound source changed: '+str(path))
        inputs[str(path)] = actual
        return raw

    bind(Path(__file__))
    index = json.loads(bind(HERE/'source-index.json', INDEX_SHA))
    need(index['schema'] == 'heptatorch.complete-hia-source-parts.v1'
         and index['source'] == SOURCE and index['functions'] == 2774
         and index['original_parent'] == PARENT, 'complete frozen source index')
    parts = index['parts']
    need(len(parts) == 60 and [p['path'] for p in parts] ==
         ['source/part-%03d.hepta' % n for n in range(60)], 'all ordered source parts')
    payload = []
    for item in parts:
        raw = bind(HERE/item['path'], {key: item[key] for key in ('bytes', 'sha256')})
        need(len(re.findall(rb'^fn ', raw, re.M)) == item['functions'], 'part function count')
        payload.append(raw)
    source = b''.join(payload)
    need(pin(source) == SOURCE and sum(p['functions'] for p in parts) == 2774,
         'entire original HIA source')
    for relative, digest in ORIGINALS.items():
        bind(ROOT/relative, digest)
    composer_path = ROOT/(PACKAGE+'compose.py')
    spec = importlib.util.spec_from_file_location('clone2774_original_composer', composer_path)
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    bodies = composer.functions(source)
    matches = list(composer.FUNCTION.finditer(source))
    need(len(bodies) == len(matches) == 2774 and len(composer.WRAPPERS) == 18,
         'whole current source function census')
    annex = matches[2748:]
    need(len(annex) == 26 and all(m[1].startswith(composer.PREFIX.encode()) for m in annex)
         and all(not m[1].startswith(composer.PREFIX.encode()) for m in matches[:2748]),
         'exact original parent and complete appended helper boundary')
    parent = source[:annex[0].start()]
    for name in composer.WRAPPERS:
        alias = composer.PREFIX+'previous_'+name
        original = bodies[alias].replace(('fn '+alias+'(').encode(), ('fn '+name+'(').encode(), 1)
        need(parent.count(bodies[name]) == 1, 'unique whole wrapper inverse: '+name)
        parent = parent.replace(bodies[name], original, 1)
    need(pin(parent) == PARENT and len(composer.functions(parent)) == 2748,
         'entire exact parent recovered from current HIA source')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    parent_path = output/'recovered-parent2748.hepta'
    parent_path.write_bytes(parent)
    emitted, kernels, original_report = composer.compose(parent_path)
    need(emitted == source and original_report['complete_parent_inverse']
         and original_report['whole_native_callgraph_acyclic']
         and original_report['all_new_blocks_reachable']
         and original_report['all_new_direct_call_arities_verified'],
         'complete original composition and all original source gates')
    for filename, expected in inputs.items():
        need(pin(read(Path(filename))) == expected, 'composition input changed: '+filename)
    need(read(parent_path) == parent, 'recovered parent changed')
    report = dict(original_report)
    report.update(snapshot_source_rejoined_exactly=True, original_composer_reexecuted=True,
                  snapshot_parts=len(parts), inputs=inputs,
                  parent_inputs={str(parent_path): PARENT},
                  snapshot_original_commit=index['original_source_commit'])
    (output/'aggregate.hepta').write_bytes(source)
    (output/'kernels.hepta').write_bytes(kernels)
    (output/'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2)+'\n')
    print(json.dumps({key: report[key] for key in ('status', 'functions', 'source_sha256',
          'complete_parent_inverse', 'snapshot_source_rejoined_exactly', 'original_composer_reexecuted')}, sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
