#!/usr/bin/env python3
"""Check whole source inverses and the new finish lifetime on original case 0.

This is a bounded reader implementation check, not the complete numerical gate.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGE = ROOT / 'HeptaTorch/tests/typed_clone_view_common2765_v1/bounded_reader_v5'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, 'isolated unoptimized source check')
    output = HERE / 'complete-original-case0-lifetime-check'
    output.mkdir(exist_ok=False)
    adapter = load(PACKAGE / 'native96_adapter.py', 'whole_adapter')
    helper = load(PACKAGE / 'complete_report_rows.py', 'whole_rows')
    original_inputs, original_proof = adapter.check_originals()
    old_helper = (ROOT / 'observed-source/HeptaTorch_TypedView2776_BoundedPure96_SIGKILL_Failure_v4'
                  '/actual-bounded-pure-failure/source/complete_report_rows.py').read_bytes()
    need(pin(old_helper) == dict(bytes=8786,
        sha256='3bf0146f5205f8b0c31697f04a87aa26cdff7b5fd90913fe6117280e807ab881'),
        'entire previously executed v4 helper')
    new_helper = (PACKAGE / 'complete_report_rows.py').read_bytes()
    before, after = adapter.definitions(old_helper), adapter.definitions(new_helper)
    need(all(after[name] == body for name, body in before.items()),
         'all nine complete v4 reader functions and classes unchanged')
    native_root = (ROOT / 'observed-source/HeptaTorch_TypedView2776_DirectView96_Native_Complete_v3'
                   '/actual-native96-success')
    pure, inverse = adapter.pure(native_root,
        '6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb')
    need(inverse['original_complete_pure_program'] == dict(bytes=20227,
        sha256='96e7d62ce618cb1319ebb89ed33dd875ba8a1774cdfa8bc81a3e3b5a98d644a7'),
        'entire original executed native program yields the exact original pure program')
    triangle_raw = (HERE / 'original-triangle.py').read_bytes()
    cas_raw = (HERE / 'original-cas.py').read_bytes()
    need(pin(triangle_raw) == dict(bytes=12558,
        sha256='8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945'),
        'entire original underlying Replay source')
    need(pin(cas_raw) == dict(bytes=3583,
        sha256='7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b'),
        'entire original Owner CAS source')
    cas = load(HERE / 'original-cas.py', 'original_unchanged_cas')
    definitions = adapter.definitions(triangle_raw)
    scope = dict(s=types.SimpleNamespace(need=need, sha=lambda raw: hashlib.sha256(raw).hexdigest()),
                 cas=cas, Path=Path, json=json, struct=struct)
    exec(compile(definitions['json_lines'] + '\n\n' + definitions['Replay'] + '\n',
                 str(HERE / 'original-triangle.py'), 'exec'), scope)
    original = scope['Replay']
    archive = ROOT / 'checkpoints/HeptaTorch_TypedView2776_DirectView96_Native_Complete_v3.zip'
    with archive.open('rb') as stream:
        need(hashlib.file_digest(stream, 'sha256').hexdigest() ==
             '7c064b7b23cf86f761ba47e125ec3940c767d69f8d6335301faaed9fdeea6fbc',
             'entire immutable successful native archive')
    prefix = 'actual-native96-success/native96-v1/case-0000/'
    case = output / 'case-0000'
    members = {}
    with zipfile.ZipFile(archive) as zipped:
        for item in zipped.infolist():
            if not item.filename.startswith(prefix):
                continue
            relative = item.filename[len(prefix):]
            need(relative and not item.is_dir() and '..' not in Path(relative).parts,
                 'ordinary bounded original case member')
            raw = zipped.read(item)
            need(len(raw) == item.file_size, 'complete member read including ZIP CRC')
            target = case / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(raw)
            members[relative] = pin(raw)
    need(len(members) == 82, 'all original case 0 files')
    wrapped = helper.observed_replay_class(original, output)
    need(all(getattr(wrapped, name) is getattr(original, name)
             for name in ('call', 'owner', 'frame', 'memory')),
         'all complete original numerical and raw read methods inherited')
    # Prepare the real complete raw corpus for the exact original finish only.
    # This does not claim the constructor or numerical case loop ran here.
    run = object.__new__(wrapped)
    run.output = case
    run.frames = scope['json_lines'](case / 'frames.jsonl')
    run.witnesses = scope['json_lines'](case / 'owner-witnesses.jsonl')
    run.transport = json.loads((case / 'transport/transport.json').read_bytes())
    run.request_stream = (case / 'transport/requests.frames.bin').open('rb')
    run.response_stream = (case / 'transport/responses.frames.bin').open('rb')
    for _ in run.frames:
        original.frame(run.request_stream, b'HTOWNR01')
        original.frame(run.response_stream, b'HTOWNS01')
    run.reader = cas.Reader(case / 'owner-cas')
    run.calls = len(run.frames)
    run.owners = len(run.witnesses)
    run.rollbacks = sum(row['actual_status'] != 0 for row in run.frames)
    run.logical_owner_bytes = 0
    for row in run.witnesses:
        raw = run.reader.get(row['sha256'], row['length'])
        need(pin(raw) == dict(bytes=row['length'], sha256=row['sha256']),
             'every complete original physical Owner witness')
        run.logical_owner_bytes += len(raw)
    expected = dict(frames=run.calls, owner_observations=run.owners,
        rollback_frames=run.rollbacks, owner_storage=dict(actual_observations=run.owners,
        cumulative_raw_bytes=run.logical_owner_bytes, unique_owners=len(run.reader.used_owners),
        unique_blocks=len(run.reader.used_blocks), full_raw_owner_bytes_retained=True))
    cache_before = dict(run.reader.cache)
    try:
        run.finish(dict(expected, frames=run.calls + 1))
    except ValueError as error:
        need(str(error) == 'all original frames and all original Owner observations consumed exactly',
             'the original finish itself refuses incomplete input')
    else:
        raise ValueError('the original refusal must propagate')
    need(run.reader.cache == cache_before
         and not (output / 'complete-case-resource-observations.jsonl').exists(),
         'failed original finish never clears its cache or records successful completion')
    cached = sum(len(raw) for raw in run.reader.cache.values())
    del cache_before
    owners, blocks = set(run.reader.used_owners), set(run.reader.used_blocks)
    finished = run.finish(expected)
    need(run.reader.cache == {} and run.reader.used_owners == owners
         and run.reader.used_blocks == blocks, 'only checked bytes released after full original finish')
    resources = [json.loads(line) for line in
        (output / 'complete-case-resource-observations.jsonl').read_bytes().splitlines()]
    need([row['phase'] for row in resources] ==
         ['all-original-finish-predicates-passed', 'only-checked-byte-cache-released'],
         'actual finish then release resource ordering')
    need(resources[0]['complete_cached_owner_bytes'] ==
         resources[1]['released_cached_owner_bytes'] == cached,
         'every released original cached byte recorded')
    references = [dict(index=index, preserved=['complete', index]) for index in range(96)]
    consumed = helper.ConsumedReferenceRows(references)
    for index, row in enumerate(consumed):
        need(row is references[index] and row == dict(index=index, preserved=['complete', index]),
             'complete current row unchanged through original caller')
        need(all(value is None for value in references[:index])
             and all(value is not None for value in references[index:]),
             'only completed previous cases released')
    need(consumed.completed == 96 and references == [None] * 96,
         'all exactly 96 rows released only after complete traversal')
    try:
        list(consumed)
    except ValueError:
        pass
    else:
        raise ValueError('a second traversal must refuse')
    result = dict(schema='heptatorch.complete-original96.bounded-reader-v5-source-check.v1',
        status='PASS_COMPLETE_SOURCE_INVERSES_AND_ORIGINAL_CASE0_FINISH_LIFETIME_ONLY',
        original_source_inputs=original_inputs, original_source_proof=original_proof,
        original_helper=pin(old_helper), current_helper=pin(new_helper),
        unchanged_complete_helper_definitions=sorted(before),
        added_definitions=sorted(after.keys() - before.keys()),
        complete_pure_source_inverse=inverse, derived_controller=pin(pure),
        original_replay=pin(triangle_raw), original_owner_cas=pin(cas_raw),
        complete_original_case_files=members, complete_finish=finished,
        released_original_cache_bytes=cached, resource_observations=resources,
        original_finish_refusal_preserved=True, all_original_reader_methods_inherited=True,
        complete_reference_lifetime_cases=96, native_executed=False, Torch_executed=False,
        original_numerical_case_loop_executed=False, complete_pure96_qualified=False,
        SIGKILL_cause_established=False)
    (output / 'verification.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('status', 'complete_finish',
        'released_original_cache_bytes', 'complete_pure96_qualified')}, sort_keys=True))


if __name__ == '__main__':
    main()
