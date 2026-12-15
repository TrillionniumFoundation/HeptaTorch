"""Strict complete common2322 build admission for the unchanged legacy CI gates."""
from pathlib import Path
import hashlib

SOURCE = 'c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e'
NATIVE = 'e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d'
PARENT_SOURCE = '9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572'
PARENT_NATIVE = '58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521'

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def identity(path):
    h = hashlib.sha256(); size = 0
    with Path(path).open('rb') as f:
        while block := f.read(1048576):
            h.update(block); size += len(block)
    return dict(bytes=size, sha256=h.hexdigest())

def fields(report, expected, label):
    for key, value in expected.items():
        need(report.get(key) == value, label + ': ' + key)

def bind(reader):
    def keep(path, expected):
        path = Path(path).resolve(strict=True)
        actual = identity(path)
        need(all(actual[key] == expected[key] for key in ('bytes', 'sha256')),
             'complete original common-build input: ' + str(path))
        reader.inputs[str(path)] = actual
    path = reader.application / 'report.json'
    report = reader.read(path)
    fields(report, dict(status='PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY',
        functions=2322, native_sha256=NATIVE, paired_artifacts=133,
        complete_parent_inverse=True, complete_products_identical=True,
        all_inputs_unchanged=True, native_application_built=True,
        native_application_executed=False, parent_mode='reconstructed_and_cold_built_2305'),
        'entire default-history common2322 paired cold build')
    fields(report['source'], dict(bytes=7224098, sha256=SOURCE), 'complete fixed source')
    fields(report['parent'], dict(bytes=7184627, sha256=PARENT_SOURCE, functions=2305),
           'complete original shared parent source')
    fields(report['build_derivation'], dict(complete_original_inverse=True,
        native_sequence_unchanged=True,
        original_sha256='549508e11f4fc523a0ff6dfd2ff15f4eda682d646f5967ed1928e1b45f944e37'),
        'complete fixed original paired-build coordinator inverse')
    for label in ('native-first', 'native-second'):
        build = reader.read(reader.application / label / 'build.json')
        reader.common_build(build)
        fields(build, dict(status='PASS_NATIVE_BUILD_ONLY', all_inputs_unchanged=True,
            objects_reused=False, complete_core_bodies_matched=2322, native_bytes=8835072),
            label + ' all complete source bodies independently cold compiled')
        keep(reader.application / label / 'heptatorch', dict(bytes=8835072, sha256=NATIVE))
        keep(reader.application / label / 'runtime.hepta', report['source'])
    after = reader.read(reader.evidence / 'build-after.json')
    fields(after, dict(status='PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK',
        native_sha256=NATIVE, source_sha256=SOURCE, source_inverse_regenerated=True,
        parent_mode='reconstructed_and_cold_built_2305', original_reports_modified=False,
        native_executed=False, torch_executed=False,
        counts=dict(native_products=266, native_processes=86, coordinator_processes=5)),
        'complete current combined source, process streams and cold-product recheck')
    keep(path, after['reports'][str(path.resolve())])
    for bound, expected in after['inputs'].items():
        keep(bound, expected)
    parent = after['parent_result']
    fields(parent, dict(status='PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK',
        source_sha256=PARENT_SOURCE, native_sha256=PARENT_NATIVE,
        all_original_bound_inputs_streams_products_rechecked=True,
        complete_parent_and_triangle_inverses_regenerated=True,
        triangle_transitive_dependencies_byte_identical=202,
        original_reports_modified=False, native_executed=False, torch_executed=False),
        'entire original2305 historical parent build and source inverse')
    for bound, expected in parent['complete_file_inventory'].items():
        keep(bound, expected)
    return dict(status=after['status'], functions=2322, source_sha256=SOURCE,
        native_sha256=NATIVE, parent_mode=after['parent_mode'],
        counts=after['counts'], complete_files_rechecked=after['complete_files_rechecked'],
        complete_reports_rechecked=after['complete_reports_rechecked'],
        parent_status=parent['status'], parent_counts=parent['counts'],
        parent_stage_records_without_explicit_EOF_fields=parent['parent_stage_records_without_explicit_EOF_fields'],
        historical_fetch_streams_without_original_recorded_hashes=parent['historical_fetch_streams_without_original_recorded_hashes'],
        scope=parent['scope'])
