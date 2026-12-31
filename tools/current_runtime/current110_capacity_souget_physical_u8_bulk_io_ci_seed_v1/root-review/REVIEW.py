#!/usr/bin/env python3
"""Whole-read the delivered bulk-I/O CI candidate without running native code."""
import ast
import hashlib
import json
from pathlib import Path
import time
import zlib

ROOT = Path(__file__).resolve().parent


def strict_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('duplicate JSON key: ' + key)
        out[key] = value
    return out


def decode(raw):
    return json.loads(raw, object_pairs_hook=strict_object)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def require(test, message):
    if not test:
        raise ValueError(message)


def check(raw, expected, label):
    require(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, label)


def inverse(chain, old_key, new_key):
    first = chain['before']['whole_utf8'].encode('utf-8')
    last = chain['after']['whole_utf8'].encode('utf-8')
    check(first, chain['before'], 'whole inverse before')
    check(last, chain['after'], 'whole inverse after')
    current = first
    for step in chain['steps']:
        check(current, step['before'], 'step before')
        offset = step['offset']
        old, new = step[old_key].encode('utf-8'), step[new_key].encode('utf-8')
        require(type(offset) is int and 0 <= offset <= len(current), 'exact byte offset')
        require(current[offset:offset + len(old)] == old, 'whole old edit')
        current = current[:offset] + new + current[offset + len(old):]
        check(current, step['after'], 'step after')
    require(current == last, 'full forward equality')
    for step in reversed(chain['steps']):
        check(current, step['after'], 'reverse step before')
        offset = step['offset']
        old, new = step[old_key].encode('utf-8'), step[new_key].encode('utf-8')
        require(current[offset:offset + len(new)] == new, 'whole new edit')
        current = current[:offset] + old + current[offset + len(new):]
        check(current, step['before'], 'reverse step after')
    require(current == first, 'full reverse equality')
    return {'before': pin(first), 'after': pin(last), 'steps': len(chain['steps'])}


def whole_function(raw, name):
    source = raw.decode('utf-8')
    tree = ast.parse(source)
    found = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    require(len(found) == 1, 'exactly one function: ' + name)
    n = found[0]
    return ast.get_source_segment(source, n).encode('utf-8')


def main():
    started = time.monotonic()
    ledger_raw = (ROOT / 'DELIVERY_LEDGER.json').read_bytes()
    check(ledger_raw, {'bytes': 98132, 'sha256': 'e08f2ccb9af75a22766ad586b7dd66ce382834f7d36d1e395f99e1b90df81c12'}, 'frozen ledger')
    ledger = decode(ledger_raw)
    table = {}
    for item in ledger['files']:
        target = item['install_target']
        require(target not in table and not Path(target).is_absolute() and '..' not in Path(target).parts, 'unique safe target')
        p = Path(item['path'])
        require(str(p).startswith(('/workspace/heptatorch-', '/tmp/heptatorch-')) and p.is_file() and not p.is_symlink(), 'whole local regular file')
        before = p.stat()
        raw = p.read_bytes()
        after = p.stat()
        require((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), 'stable read')
        check(raw, item, target)
        git = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(git == item['git_blob_sha'], 'full Git blob identity')
        table[target] = raw
    require(len(table) == 131 and sum(map(len, table.values())) == 15607088, 'complete delivery population')
    seed = 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci_seed_v1/'
    controls = []
    for target, raw in table.items():
        if target.startswith(seed + 'actual-controls/COMPLETE_') and target.endswith('_DERIVATION.json'):
            chain = decode(raw)
            row = inverse(chain, 'old_utf8', 'new_utf8')
            row['name'] = chain['output']
            require(table[seed + 'actual-controls/' + chain['output']] == chain['after']['whole_utf8'].encode(), 'delivered exact controller')
            controls.append(row)
    require(len(controls) == 7 and sum(x['steps'] for x in controls) == 124, 'seven complete controller chains')
    gz_path = 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/COMPLETE_OVERLAY_INVERSES.json.gz'
    compressed = table[gz_path]
    decoder = zlib.decompressobj(31)
    decoded = decoder.decompress(compressed, 16 * 1024 * 1024)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, 'single complete bounded gzip')
    require(len(decoded) == 8750137, 'whole decoded inverse archive')
    overlay = decode(decoded)
    chains = []
    for chain in overlay['files']:
        row = inverse(chain, 'before_utf8', 'after_utf8')
        row['name'] = chain['name']
        chains.append(row)
    require(len(chains) == 14 and len({x['name'] for x in chains}) == 14 and sum(x['steps'] for x in chains) == 61, 'complete fourteen overlay chains')
    outer_name = '.github/workflows/current110-capacity-souget-physical-u8-bulk-io-from-frozen.yml'
    inner_name = '.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml'
    outer, inner = decode(table[outer_name]), decode(table[inner_name])
    require(inner['on'] == {'workflow_dispatch': {}}, 'inner is manual only')
    require(outer['on'] == {'push': {'branches': ['main'], 'paths': [outer_name]}, 'workflow_dispatch': {}}, 'one automatic outer entry')
    require(outer['concurrency']['cancel-in-progress'] is False, 'retain existing runs')
    oj, ij = outer['jobs']['cold-build'], inner['jobs']['cold-build']
    require(len(outer['jobs']) == len(inner['jobs']) == 1 and oj['timeout-minutes'] == ij['timeout-minutes'] == 150, 'one original-budget job')
    preserved = []
    for step in ij['steps']:
        candidates = [x for x in oj['steps'] if x.get('id') == step['id']] if 'id' in step else [x for x in oj['steps'] if x.get('name') == step.get('name')]
        require(len(candidates) == 1, 'one matching stage')
        current = candidates[0]
        if step.get('uses', '').startswith('actions/checkout@'):
            expected = dict(current)
            expected['with'] = dict(current['with'])
            expected['with']['sparse-checkout'] = step['with']['sparse-checkout']
            require(expected == step and current['with']['sparse-checkout'].startswith(step['with']['sparse-checkout']), 'only append sparse input roots')
        else:
            require(current == step, 'complete stage equality: ' + step['name'])
        preserved.append(step.get('id', step['name']))
    require(len(oj['steps']) == len(ij['steps']) + 1, 'one added bootstrap stage')
    added = next(x for x in oj['steps'] if x.get('id') == 'prepare-bulk')
    for literal in ['MemoryMax=2147483648', 'RuntimeMaxSec=180s', 'LimitCPU=120', 'Nice=19', 'KillMode=control-group']:
        require(literal in added['run'], 'bootstrap aggregate limit: ' + literal)
    before_bind = whole_function(table[seed + 'original/ci.txt'], 'bind')
    current_bind = whole_function(table['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci.py'], 'bind')
    require(before_bind == current_bind, 'original whole same-head bind function')
    check(current_bind, {'bytes': 890, 'sha256': 'e3814e76fa2fe6a7c22d76b000478e3529efed54aa5f68e42ac4f5227a08dccb'}, 'original bind identity')
    manifest = decode(table[seed + 'BOOTSTRAP_INPUTS.json'])
    precommit = decode(table[seed + 'proof/PRECOMMIT_DELIVERY_V3.json'])
    require(len(manifest['precommitted_formal_endpoints']) == len(precommit['files']) == 26, 'all precommitted endpoints')
    for item in manifest['precommitted_formal_endpoints']:
        check(table[item['install_target']], item, 'precommitted endpoint')
    for item in precommit['files']:
        check(table[item['install_target']], item, 'actual precommit endpoint')
    processes = []
    for name in ['precommit-generate-formal25', 'precommit-finalize-checker', 'precommit-source-preflight']:
        prefix = seed + 'proof/precommit-v3/processes/' + name + '/'
        process = decode(table[prefix + 'PROCESS.json'])
        require(process in precommit['actual_processes'], 'actual process equality')
        require(process['exit_code'] == 0 and process['child_reaped'] and process['stdout_EOF'] and process['stderr_EOF'] and not process['timed_out'] and process['native_executed'] is False, 'complete successful source-only process')
        check(table[prefix + 'stdout.log'], process['stdout'], 'whole stdout')
        check(table[prefix + 'stderr.log'], process['stderr'], 'whole stderr')
        processes.append(process)
    preflight = decode(table[seed + 'proof/precommit-v3/ACTUAL_SOURCE_PREFLIGHT.json'])
    require(preflight['machine_entry_condition_rehearsal']['positive']['components'] == [True] * 4, 'all positive conjuncts')
    negatives = preflight['machine_entry_condition_rehearsal']['negative_controls']
    require(len(negatives) == 26 and all(x['result']['accepted'] is False for x in negatives), 'all strict admission negatives')
    require(len(preflight['negative_controls']) == 8 and preflight['full_native_or_original3043_qualification'] is None, 'inverse controls and no native claim')
    for target, raw in table.items():
        if target.endswith('.py'):
            ast.parse(raw, filename=target)
    report = {
        'schema': 'heptatorch.root.bulk-io-ci-whole-read.v1',
        'status': 'PASS_COMPLETE_DELIVERY_INVERSES_AND_SINGLE_WORKFLOW_RELATION',
        'ledger': pin(ledger_raw),
        'whole_local_files': len(table),
        'whole_local_bytes': sum(map(len, table.values())),
        'whole_git_identity_files': len(table),
        'controller_inverses': controls,
        'overlay_gzip': pin(compressed),
        'overlay_decoded': pin(decoded),
        'overlay_inverses': chains,
        'preserved_original_stages': preserved,
        'same_head_bind_function': pin(current_bind),
        'precommitted_endpoints': 26,
        'actual_precommit_processes': processes,
        'actual_precommit_elapsed_seconds': precommit['elapsed_seconds'],
        'preflight': pin(table[seed + 'proof/precommit-v3/ACTUAL_SOURCE_PREFLIGHT.json']),
        'positive_conjuncts': 4,
        'admission_negative_controls': 26,
        'inverse_negative_controls': 8,
        'root_elapsed_seconds': time.monotonic() - started,
        'native_or_model_executed_by_this_review': False,
        'fresh65_qualification': None,
        'machine64_qualification': None,
        'original3043_qualification': None,
        'full_pytorch_rewrite_complete': False,
    }
    output = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    (ROOT / 'REPORT.json').write_bytes(output)
    print(json.dumps({'status': report['status'], 'report': pin(output), 'files': len(table), 'seconds': report['root_elapsed_seconds']}))


if __name__ == '__main__':
    main()
