#!/usr/bin/env python3
"""Shared byte and source utilities for the bounded CELU lifecycle/resource qualification."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STRICT = '83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539'
HELPERS = '9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7'
PROFILE = '6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55'
CUSTODY = 'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
ALPHAS = (('alpha-one', 0x3ff0000000000000), ('alpha-half', 0x3fe0000000000000))
FIXED = {'tools/current_runtime/parameterized_elu_layout_f32/qualify.py': STRICT,
         'tools/current_runtime/empty_saved_view_lifetime/qualify.py': HELPERS,
         'tools/current_runtime/successor_admission/profile.py': PROFILE,
         'tests/pinned_reference_custody.py': CUSTODY}


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def load(path, name, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(expected is not None and sha(raw) == expected, 'complete source pin: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def input_contract():
    result = json.loads((HERE / 'input-contract.json').read_bytes())
    need(result['schema'] == 'heptatorch.celu-lifecycle-resources.premeasurement-inputs.v1', 'one CELU lifecycle/resource input contract')
    for relative, expected in result['local_inputs'].items():
        path = HERE / relative
        need(path.is_file() and not path.is_symlink() and sha(path.read_bytes()) == expected,
             'frozen premeasurement source: ' + relative)
    need(result['shared_sources'] == FIXED, 'unchanged strict source, custody and cold helpers')
    return result


def source_capture(output):
    snapshots = output / 'source-inputs'
    snapshots.mkdir()
    sources = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        digest = sha(raw)
        need(expected is None or digest == expected, 'bound full source bytes: ' + str(path))
        row = dict(bytes=len(raw), sha256=digest, snapshot='source-inputs/' + digest + '.bin',
                   mode=path.stat().st_mode & 0o777)
        need(str(path) not in sources or sources[str(path)] == row, 'one stable actual source identity')
        target = output / row['snapshot']
        if target.exists():
            need(target.read_bytes() == raw, 'complete duplicate source snapshot')
        else:
            with target.open('xb') as stream:
                stream.write(raw)
            target.chmod(0o400)
        sources[str(path)] = row
        return raw
    return bind, sources


def runtime_guard():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd().resolve() == ROOT,
         'fresh isolated unoptimized CPython3.12 in the repository before Torch import')


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate_specifications(controls, expected):
    rows = controls.specifications()
    need(len(rows) == 86 and [row['index'] for row in rows] == list(range(86)), 'complete 86 lifecycle cases')
    need([row['original_role'] for row in rows] == list(range(43)) * 2, 'both complete 43-role sequences')
    need([row['alpha_word'] for row in rows] == [ALPHAS[0][1]] * 43 + [ALPHAS[1][1]] * 43,
         'both exact raw64 alpha encodings in fixed order')
    need(digest(rows) == expected['lifecycle_specifications_sha256'], 'entire frozen lifecycle specification bytes')
    need(expected['lifecycle_cases'] == 86 and expected['resource_reference_cases'] == 4,
         'one bounded independent supplement denominator')
    return rows
