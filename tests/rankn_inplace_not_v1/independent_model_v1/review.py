#!/usr/bin/env python3
"""Pure source-semantic comparison with every already captured actual Torch event.

This executes neither Torch nor a HeptaTorch native image. It cannot confer
native, Owner, transaction or installation qualification on a new executable.
"""
import gzip
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import resource
import stat
import sys
import time
import traceback

BASE = Path('/workspace/scratch/d5c0a953b5f8/inplace-not-reference-discovery-v2')
ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
HERE = Path(__file__).resolve().parent
PINS = {
    BASE / 'observations.jsonl.gz': (46743, '896625fcdeea298653616b07460bfeaa73f3c88348541ae825440caff41ef716'),
    BASE / 'cases.json': (101995, '16302498801794b6c687f249674f2c0c17571291188c2935bfd773e0af949f2d'),
    BASE / 'producer.py': (11133, '1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd'),
    BASE / 'report.json': (198156, '61239ca80e87b9386ccd6994e60046431ccd85065f36312fc702e42c2e48a970'),
    ROOT / 'tools/current_runtime/rankn_inplace_not_v1/kernel.hepta': (11797, '209c9c29fcbf30998b89c5ab36f8ba20badeb9e932fcf77e918811953e9987d6'),
    ROOT / 'tools/current_runtime/rankn_inplace_not_v1/router.hepta': (695, '21742465c60acbadbd824af610a38639ad11b5839b7d6aea448eae553ec2b1c3'),
}
ROW_KEYS = {'id', 'operator', 'original_recipe', 'initial', 'initial_identity',
            'base_identity', 'alias_identity', 'events', 'alias_before_parent_release',
            'alias_after_parent_release'}
EVENT_COMMON = {'iteration', 'status', 'before', 'after', 'alias_before', 'alias_after',
                'same_input_identity', 'same_alias_identity', 'same_base_identity'}
ERROR = ('unsupported operation: more than one element of the written-to tensor refers '
         'to a single memory location. Please clone() the tensor before performing the operation.')


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), ('ordinary input', str(path)))
    raw = path.read_bytes()
    last = path.lstat()
    keys = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == first.st_size and all(getattr(first, k) == getattr(last, k) for k in keys),
         ('entire stable input', str(path)))
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def addresses(recipe):
    return [recipe['offset'] + sum(a * b for a, b in zip(point, recipe['strides']))
            for point in itertools.product(*(range(n) for n in recipe['shape']))]


def snapshot(recipe, physical, version):
    width = 1 if recipe['dtype'] == 1 else 8
    logical = [bytes(physical[a * width:(a + 1) * width]).hex() for a in addresses(recipe)]
    return dict(shape=recipe['shape'], strides=recipe['strides'], offset=recipe['offset'],
                numel=math.prod(recipe['shape']), element_bytes=width,
                dtype='torch.bool' if width == 1 else 'torch.int64', physical_hex=bytes(physical).hex(),
                logical_words=logical, version=version, requires_grad=False, grad_fn=None)


def transform(recipe, physical, operation):
    """Literal checked-address, typed-load/store and per-element HIA transformation."""
    locations = addresses(recipe)
    if locations and any(size > 1 and stride == 0 for size, stride in zip(recipe['shape'], recipe['strides'])):
        return False
    width = 1 if recipe['dtype'] == 1 else 8
    need(all(0 <= index * width and (index + 1) * width <= len(physical) for index in locations),
         'all original addresses are checked before any modeled write')
    for index in locations:
        at = index * width
        word = int.from_bytes(physical[at:at + width], 'little')
        value = word ^ ((1 << 64) - 1) if recipe['dtype'] == 2 and operation == 'bitwise_not_' else int(word == 0)
        physical[at:at + width] = value.to_bytes(width, 'little')
    return True


def run():
    start = time.monotonic()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, 'isolated unchanged assertion execution')
    need('torch' not in sys.modules, 'no imported Torch')
    before = {str(path): identity(path) for path in PINS}
    need(all(before[str(path)] == dict(bytes=size, sha256=digest) for path, (size, digest) in PINS.items()),
         'every whole actual reference and HIA source equals its fixed identity')
    source = Path(__file__).read_bytes()
    report = json.loads((BASE / 'report.json').read_bytes())
    recipes = json.loads((BASE / 'cases.json').read_bytes())
    scope = dict(__name__='independent_original_recipe_reader', __file__=str(BASE / 'producer.py'))
    exec(compile((BASE / 'producer.py').read_bytes(), str(BASE / 'producer.py'), 'exec',
                 dont_inherit=True, optimize=0), scope)
    need(scope['cases']() == recipes and len(recipes) == 289 and len({r['id'] for r in recipes}) == 289,
         'entire unchanged actual recipe population and order')
    need(report['status'] == 'PASS_COMPLETE_ACTUAL_DISCOVERY_CAPTURE' and
         report['loaded_members_before'] == report['loaded_members_after'] and
         report['torch_version'] == '2.15.0+cpu' and report['torch_git'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
         'whole recorded actual fixed reference provenance, without claiming live installation revalidation')
    count = success = refused = compared_physical_bytes = modeled_stores = release_checks = 0
    unique = set()
    errors = []
    population = []
    with gzip.open(BASE / 'observations.jsonl.gz', 'rt', encoding='utf-8') as stream:
        for number, line in enumerate(stream):
            row = json.loads(line)
            recipe = recipes[number // 2]
            operator = ('logical_not_', 'bitwise_not_')[number % 2]
            label = (recipe['id'], operator)
            need(set(row) == ROW_KEYS and row['id'] == recipe['id'] and row['operator'] == operator and
                 row['original_recipe'] == recipe and label not in unique, ('exact complete row', label))
            unique.add(label)
            physical = bytearray.fromhex(recipe['physical_hex'])
            version = 0
            current = snapshot(recipe, physical, version)
            need(row['initial'] == current and len(row['events']) == 2, ('entire initial observation', label))
            identity_keys = {'tensor_impl', 'storage_impl', 'data_pointer', 'storage_pointer'}
            identities = [row[k] for k in ('initial_identity', 'base_identity', 'alias_identity')]
            need(all(set(i) == identity_keys for i in identities) and
                 len({i['tensor_impl'] for i in identities}) == 3 and
                 len({i['storage_impl'] for i in identities}) == 1 and
                 len({i['storage_pointer'] for i in identities}) == 1,
                 ('complete actual source/base/detach alias identity relationship', label))
            need(row['initial_identity']['data_pointer'] == row['alias_identity']['data_pointer'],
                 ('alias uses the same actual offset data pointer', label))
            row_success = row_refused = 0
            for iteration, event in enumerate(row['events'], 1):
                count += 1
                need(event['iteration'] == iteration and event['before'] == current == event['alias_before'],
                     ('complete before/alias state', label, iteration))
                need(event['same_input_identity'] is event['same_base_identity'] is event['same_alias_identity'] is True,
                     ('all actual tensor/storage identity witnesses', label, iteration))
                old = bytes(physical)
                applied = transform(recipe, physical, operator)
                if applied:
                    success += 1; row_success += 1; modeled_stores += len(addresses(recipe)); version += 1
                    need(set(event) == EVENT_COMMON | {'result', 'result_identity', 'return_is_self'} and
                         event['status'] == 'success' and event['return_is_self'] is True and
                         event['result_identity'] == row['initial_identity'], ('same actual returned tensor', label, iteration))
                    current = snapshot(recipe, physical, version)
                    need(event['result'] == current, ('complete actual result state', label, iteration))
                else:
                    refused += 1; row_refused += 1
                    need(bytes(physical) == old and set(event) == EVENT_COMMON | {'error_type', 'message'} and
                         event['status'] == 'error' and event['error_type'] == 'RuntimeError' and
                         event['message'] == ERROR, ('full actual rejection and unchanged data/version', label, iteration))
                need(event['after'] == current == event['alias_after'], ('entire after/alias bytes and geometry', label, iteration))
                compared_physical_bytes += len(physical) * (5 if applied else 4)
            need(row['alias_before_parent_release'] == current == row['alias_after_parent_release'],
                 ('complete actual alias state after releasing parent/source', label))
            release_checks += 1
            compared_physical_bytes += len(physical) * 3
            if row_refused:
                errors.append(dict(id=row['id'], operator=operator,
                                   events=[e for e in row['events'] if e['status'] == 'error']))
            population.append(dict(id=row['id'], operator=operator, successful_events=row_success,
                                   refused_events=row_refused, final_version=version))
    need(len(unique) == release_checks == len(population) == 578 and count == 1156 and success == 1140 and refused == 16,
         'entire gzip EOF, population, success and refusal census')
    need(errors == report['errors'] and
         (report['cases'], report['observation_rows'], report['actual_Torch_calls'], report['successful_calls'], report['failed_calls'])
         == (289, 578, 1156, 1140, 16), 'all whole summary and cross-row rejection predicates')
    need('torch' not in sys.modules and Path(__file__).read_bytes() == source, 'no Torch execution and unchanged reviewer')
    after = {str(path): identity(path) for path in PINS}
    need(before == after, 'all complete original bytes unchanged after reading every gzip row')
    result = dict(schema='heptatorch.inplace-not.independent-full-actual-semantic-model.v1',
        status='PASS_ALL_578_ROWS_1156_ACTUAL_EVENTS_AGAINST_LITERAL_HIA_MODEL',
        cases=289, rows=578, actual_recorded_events=1156, successful_events=1140,
        rejected_events=16, parent_release_alias_checks=release_checks,
        modeled_typed_stores=modeled_stores, compared_physical_bytes=compared_physical_bytes,
        complete_row_order_and_unique_population=True, complete_gzip_EOF=True,
        complete_snapshot_keys_and_values=True, original_input_bytes_unchanged=True,
        new_Torch_calls=0, native_executed=False, native_qualification_transferred=False,
        live_Torch_installation_revalidated=False, full_pytorch_rewrite_complete=False,
        inputs=before, producer=dict(path=str(Path(__file__)),bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
        population=population, elapsed_seconds=time.monotonic()-start,
        maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    (HERE/'report.json').write_bytes(raw)
    print(json.dumps(dict(status=result['status'],report=dict(path=str(HERE/'report.json'),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
        counts={k:result[k] for k in ('cases','rows','actual_recorded_events','successful_events','rejected_events','parent_release_alias_checks','modeled_typed_stores','compared_physical_bytes')},
        maxrss_kib=result['maxrss_kib'],elapsed_seconds=result['elapsed_seconds']),sort_keys=True))


if __name__ == '__main__':
    try:
        run()
    except BaseException:
        (HERE/'failure.json').write_text(json.dumps(dict(status='FAIL_INDEPENDENT_SOURCE_MODEL',traceback=traceback.format_exc(),
            native_executed=False,new_Torch_calls=0),sort_keys=True,indent=2)+'\n')
        raise
