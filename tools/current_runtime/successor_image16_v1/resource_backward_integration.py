"""Join every unchanged original backward geometry call to full raw replay.

The original geometry, allocation recipe, resource limits, rollback and recovery
assertions execute unchanged. The added source gate and raw-Owner captures are
independently consumed by both original parent readers.
"""
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
CANONICAL = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
CASE = 'backward_private_preserve_allocation_oom_recovery'
BACKWARD = 'tests/backward_private_cache_resource_review'
OWNER = 'tests/wrapped_scalar_resource_review/portable07b/owner_view05.py'
DOMAIN = 'resource_backward_mark_domain.py'
BINDING = 'resource_backward_mark_owner_binding.py'
TARGET = 'actual-backward-geometry-source-proof'


def need(value, message):
    if not value:
        raise ValueError('complete original backward source integration: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalize(value):
    return json.loads(json.dumps(value, allow_nan=False))


def encoded(value):
    return (json.dumps(normalize(value), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def same(left, right):
    return encoded(left) == encoded(right)


def load(path, bind, role):
    raw = bind(path)
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    need(bind(path) == raw, 'complete actual producer unchanged after import')
    return module


def readers(repository, bind):
    repository = Path(repository).resolve(strict=True)
    here = repository / 'tools/current_runtime/successor_image16_v1'
    need(HERE.resolve(strict=True) == here, 'one complete physical candidate repository')
    bind(Path(__file__).resolve())
    domain = load(here / DOMAIN, bind, 'original_backward_whole24_source_domain')
    reader = load(here / BINDING, bind, 'original_backward_complete_geometry_reader')
    for path in set(domain.source_paths() + reader.source_paths()):
        bind(path)
    return domain, reader


def source_record(repository, actual_path, bind):
    repository = Path(repository).resolve(strict=True)
    actual_path = Path(actual_path)
    need(actual_path.resolve(strict=True) == actual_path and not actual_path.is_symlink(),
         'the canonical complete actual HIA source path')
    paths = dict(actual=str(actual_path),
        canonical=str(repository / 'tools/current_runtime/source/runtime.hepta'),
        obligations=str(repository / BACKWARD / 'obligations.json'),
        fixture=str(repository / BACKWARD / 'driver.py'))
    raw = {role: bind(Path(path)) for role, path in paths.items()}
    need(sha(raw['actual']) == SOURCE and sha(raw['canonical']) == CANONICAL,
         'complete fixed actual and original HIA source files')
    domain, _ = readers(repository, bind)
    proof = domain.prove(raw['actual'], raw['canonical'], raw['obligations'], raw['fixture'])
    need(proof['all_original_24_obligations_and_allocation_bounds_retained'] is True
         and proof['complete_24_obligations']['function_count'] == 24
         and proof['complete_24_obligations']['byte_identical_functions'] == 21
         and proof['complete_runtime_graph_join_executed_here'] is False,
         'all original24 source obligations, with the observed graph still separately mandatory')
    record = dict(schema='heptatorch.original-backward-complete-source-record.v1', paths=paths,
        input_identities={name: dict(bytes=len(value), sha256=sha(value)) for name, value in raw.items()},
        complete_source_proof=proof)
    return normalize(record), raw


def write_result(path, result):
    raw = encoded(result)
    packed = gzip.compress(raw, compresslevel=1, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(packed)
    path.chmod(0o600)
    return dict(bytes=len(raw), sha256=sha(raw), gzip_bytes=len(packed), gzip_sha256=sha(packed))


def read_result(path, metadata, bind):
    need(set(metadata) == {'bytes','sha256','gzip_bytes','gzip_sha256'}
         and type(metadata['bytes']) is int and type(metadata['gzip_bytes']) is int,
         'all original complete-result identity fields and integer sizes')
    path = Path(path)
    need(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode) and path.stat().st_nlink == 1,
         'one complete original saved readback result')
    packed = bind(path)
    need((len(packed), sha(packed)) == (metadata['gzip_bytes'], metadata['gzip_sha256']),
         'entire original saved result gzip identity')
    with gzip.GzipFile(fileobj=io.BytesIO(packed), mode='rb') as stream:
        raw = stream.read((128 << 20) + 1)
        need(len(raw) <= 128 << 20 and stream.read(1) == b'', 'complete saved result gzip CRC and EOF')
    need((len(raw), sha(raw)) == (metadata['bytes'], metadata['sha256']), 'all uncompressed result bytes')
    result = json.loads(raw)
    need(encoded(result) == raw, 'one full canonical JSON representation, including scalar types')
    return result


class Integration:
    def __init__(self, adapter):
        self.adapter = adapter
        self.domain, self.reader = readers(adapter.repo, adapter.bind)
        self.source, self.raw = source_record(adapter.repo, adapter.build / 'runtime.hepta', adapter.bind)
        self.seen = []
        self.case = None

    def obligation(self, parsed, name, original_pin):
        need(parsed == self.adapter.hia, 'all actual parsed HIA bodies equal the complete bound source')
        rows = self.source['complete_source_proof']['complete_24_obligations']['all_original_bodies']
        need(name in rows and name not in self.seen, 'one occurrence of each original allocation obligation')
        row = rows[name]
        need(original_pin == row['original_pin'] == row['original']['sha256']
             and sha(parsed[name]) == row['actual']['sha256'],
             'original and actual complete body identities follow the explicit whole-domain proof')
        self.seen.append(name)

    def wrap_geometry(self, original_geometry):
        def geometry(case, x, y, seed, count):
            state, proof = original_geometry(case, x, y, seed, count)
            need(type(state.raw) is bytes and case.row['name'] == CASE,
                 'the unchanged original geometry returns its own full native Owner')
            need(self.case is None or self.case is case, 'only the one original backward case')
            self.case = case
            raw, before = state.raw, encoded(proof)
            arguments = dict(x=x, y=y, seed=seed, count=count)
            original_rows = [row for row in self.adapter.edits
                if row['derived_path'] == 'owner_view05.py'
                and Path(row['original_path']) == self.adapter.repo / OWNER]
            need(len(original_rows) == 1, 'one entire original backward Owner derivation')
            records = case.row.setdefault('actual_backward_geometry', [])
            index = len(records)
            root = case.out / TARGET
            captured = self.reader.capture(self.adapter.repo, root / 'captures' / ('%06d' % index),
                self.raw['actual'], self.raw['canonical'], self.raw['obligations'], self.raw['fixture'],
                raw, proof, arguments, self.adapter.bind,
                original_owner_derivation=original_rows[0], owner_directory=self.adapter.out)
            need(state.raw == raw and encoded(proof) == before,
                 'the original full state and every original geometry-return field stay unchanged')
            packed = write_result(root / 'results' / ('%06d.json.gz' % index), captured)
            records.append(dict(index=index, original_arguments=arguments, raw_owner=dict(bytes=len(raw), sha256=sha(raw)),
                original_geometry_proof_sha256=sha(before), complete_saved_result=packed))
            return state, proof
        return geometry

    def finish(self):
        obligations = self.source['complete_source_proof']['complete_24_obligations']['all_original_bodies']
        need(len(self.seen) == 24 and set(self.seen) == set(obligations), 'every unchanged original allocation-loop obligation was consumed')
        need(self.case is not None, 'the actual original backward geometry has executed')
        return readback_case(self.adapter.repo, self.case.out, self.case.row, self.source, self.adapter.bind)


def readback_case(repository, case_directory, case_row, expected_source_record, bind):
    need(case_row['name'] == CASE and case_row['status'] == 'PASS'
         and type(case_row['EOF_exit_code']) is int and case_row['EOF_exit_code'] == 0,
         'one complete successful unchanged backward recipe and original child EOF')
    case_directory = Path(case_directory)
    need(case_directory.resolve(strict=True) == case_directory and case_directory.name == CASE
         and not case_directory.is_symlink(), 'the canonical original backward case directory')
    source, _ = source_record(repository, expected_source_record['paths']['actual'], bind)
    need(same(source, expected_source_record), 'the complete original24 source proof independently reproduces in every field')
    _, reader = readers(repository, bind)
    rows = case_row['actual_backward_geometry']
    count = case_row['allocation_setup']['filler_count']
    need(type(count) is int and 0 <= count <= 24, 'the unchanged original bounded filler loop')
    expected_count = count + 3 if count < 24 else 26
    need(type(rows) is list and len(rows) == expected_count
         and all(type(row['index']) is int for row in rows)
         and [row['index'] for row in rows] == list(range(expected_count)),
         'all three original geometry sites, including every complete loop invocation')
    root = case_directory / TARGET
    need(root.resolve(strict=True) == root and not root.is_symlink()
         and {p.name for p in root.iterdir()} == {'captures', 'results'},
         'one complete capture and saved-result population')
    captures, results = root / 'captures', root / 'results'
    need(not captures.is_symlink() and not results.is_symlink()
         and {p.name for p in captures.iterdir()} == {'%06d' % i for i in range(expected_count)}
         and {p.name for p in results.iterdir()} == {'%06d.json.gz' % i for i in range(expected_count)}
         and all(not p.is_symlink() and p.is_dir() and p.resolve(strict=True) == p for p in captures.iterdir())
         and all(not p.is_symlink() and p.is_file() and p.resolve(strict=True) == p for p in results.iterdir()),
         'no missing, duplicate or additional geometry capture or result')
    replayed = []
    arguments = None
    last_geometry = None
    for index, row in enumerate(rows):
        need(set(row) == {'index','original_arguments','raw_owner','original_geometry_proof_sha256','complete_saved_result'},
             'all and only the complete original invocation record fields')
        original_arguments = row['original_arguments']
        need(set(original_arguments) == {'x','y','seed','count'}
             and all(type(v) is int for v in original_arguments.values())
             and original_arguments['count'] == 65536,
             'all four original geometry arguments with exact integer types')
        need(arguments is None or original_arguments == arguments, 'all original calls observe the same leaf/output/seed/count')
        arguments = original_arguments
        need(type(case_row['exact_backward_command']) is list
             and all(type(value) is int for value in case_row['exact_backward_command'])
             and case_row['exact_backward_command'] == [58,arguments['y'],arguments['seed'],1],
             'the original repeated backward command uses the same geometry outputs and seed')
        complete = reader.readback(captures / ('%06d' % index), bind)
        recorded = read_result(results / ('%06d.json.gz' % index), row['complete_saved_result'], bind)
        need(same(complete, recorded), 'every complete returned readback field independently matches the saved original result')
        details = complete['complete_recomputed_result']
        need(same(details['complete_original_geometry_arguments'], arguments)
             and same(row['raw_owner'], dict(bytes=complete['full_raw_Owner_bytes'],sha256=complete['full_raw_Owner_sha256']))
             and row['original_geometry_proof_sha256'] == sha(encoded(details['complete_original_returned_geometry_proof'])),
             'all raw Owner bytes, original call arguments and original returned fields join this exact invocation')
        need(same(details['complete_static_marker_proof']['complete_24_obligations'],
                  source['complete_source_proof']['complete_24_obligations']),
             'every saved observation preserves the same complete original24 source inverse')
        last_geometry = details['complete_original_returned_geometry_proof']
        replayed.append(normalize(row))
    for name, value in last_geometry.items():
        need(name in case_row['allocation_setup'] and same(value, case_row['allocation_setup'][name]),
             'the final complete original geometry is the one used by the unchanged allocation budget: ' + name)
    return normalize(dict(schema='heptatorch.original-backward-all-geometry-source-join.v1',
        status='PASS_COMPLETE_ORIGINAL_BACKWARD_GEOMETRY_SOURCE_JOIN',case=CASE,
        complete_source_record=source,original_obligations_consumed=24,
        complete_geometry_invocations=expected_count,observations=replayed,
        every_saved_complete_result_independently_recomputed=True,
        original_numeric_Owner_resource_rollback_recovery_predicates_unchanged=True,
        original7_qualified=False,full35_qualified=False,native_or_Torch_executed_by_reader=False))
