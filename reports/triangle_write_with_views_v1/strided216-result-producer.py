#!/usr/bin/env python3
"""Read and bind the completed original216 gates; do not execute either runtime."""
import hashlib
import importlib.util
import json
from pathlib import Path

BASE = Path('/workspace/scratch/26f138161a0c')
HERE = Path(__file__).resolve().parent
PACKAGE = BASE / 'HeptaTorch/tests/triangle_write_with_views_strided_v1'
WORK = BASE / 'triangle_write_with_views_work'


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    spec = importlib.util.spec_from_file_location('completed_strided2350_inverse', PACKAGE / 'derive.py')
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    proofs = {name: source.derive(name)[1] for name in ('native', 'replay')}
    nd, rd = WORK / 'strided2350-native-v1', WORK / 'strided2350-replay-v1'
    native = json.loads((nd / 'report.json').read_bytes())
    replay = json.loads((rd / 'report.json').read_bytes())
    need(native['status'] == 'PASS_NATIVE_STRIDED_CONSTRUCTION216_AND_LIFETIME' and
         replay['status'] == 'PASS_COMPLETE_STRIDED_CONSTRUCTION216_RAW_READBACK', 'both complete original gates')
    need(native['build'] == native['post_execution_build'] == replay['build'] and
         native['reference'] == replay['reference'], 'same whole build and reference before and after')
    need(native['source_derivation'] == replay['original_native_source_derivation'] == proofs['native']
         and replay['source_derivation'] == proofs['replay'], 'both complete source inverses remain identical')
    counts = dict(cases=216, frames=2912, owner_observations=3269, rollback_frames=896)
    need(all(native[key] == replay[key] == value for key, value in counts.items()), 'complete original census')
    rows = [json.loads(line) for line in (nd / 'cases.jsonl').read_bytes().splitlines()]
    need(len(rows) == len({row['id'] for row in rows}) == 216, 'all original unique observations')
    fields = ('chain_root_flattened', 'root_survives_public_release', 'shared_version_mutation',
              'all_owners_reclaimed', 'actual_torch_construction_compared')
    need(all(all(row[key] is True for key in fields) and row['actual_torch_construction_differences'] == []
         and row['triangular_write_executed'] is False and row['subsequent_lifetime_actual_torch_compared'] is False
         for row in rows), 'all original construction and scoped lifetime observations')
    need(sum(row['complete_prefix_rollbacks'] for row in rows) == 432 and
         sum(row['stale_refusals'] for row in rows) == 432, 'complete per-case rollback and stale operations')
    need(replay['complete_original_files'] == 5476 and replay['complete_original_bytes'] == 11528848 and
         replay['complete_owner_bytes_read'] == 2285109456, 'complete original raw reader census')
    need(replay['original_report'] == identity(nd / 'report.json'), 'entire original native report')
    need(native['controls'] == replay['controls'] == dict(header_handle_range_refusals=12,
         geometry_refusals=8, native_geometry_lifetime_cases=42, explicit_ad_refusals=12,
         native_out_of_memory_executed=False), 'all original controls')
    executions = {}
    for name in ('native', 'replay'):
        directory = HERE / 'execution' / name
        report = json.loads((directory / 'process.json').read_bytes())
        need(report['exit_code'] == 0 and report['stderr'] == identity(directory / 'stderr')
             and report['stderr']['bytes'] == 0 and report['stdout'] == identity(directory / 'stdout'),
             'actual zero exit and complete retained process streams')
        executions[name] = dict(exit_code=0, stderr_bytes=0, elapsed_seconds=report['elapsed_seconds'],
            stdout=report['stdout'], stderr=report['stderr'], process_report=identity(directory / 'process.json'))
    proof = native['build']['complete_build_proof']
    result = dict(schema='heptatorch.triangle-write-with-views2350.strided216-results.v1',
        status='PASS_ACTUAL_JOINT2350_ORIGINAL_STRIDED216_NATIVE_AND_COMPLETE_RAW_READBACK',
        image={key: native['build'][key] for key in ('functions', 'source_sha256', 'native_sha256')},
        population_sha256=native['population_sha256'], complete_actual_reference_population=6660,
        counts=dict(**counts, creation_and_mutation_prefix_rollbacks=432, stale_handle_refusals=432,
                    native_processes=len(native['sessions'])), controls=native['controls'],
        source_adaptation=dict(complete_parent_inverse=True, native_edits=5, reader_edits=3,
            complete_native_functions_retained=sorted(proofs['native']['retained_semantics']),
            entire_original_raw_replay_region_retained=True, numerical_predicates_modified=False,
            original_sources_modified=False, native_derived=proofs['native']['derived'],
            replay_derived=proofs['replay']['derived']),
        full_source_and_product_binding=dict(before_after_identical=True, parent_mode=proof['parent_mode'],
            complete_files=proof['complete_files_rechecked'], complete_reports=proof['complete_reports_rechecked'],
            counts=proof['counts']),
        raw_readback={key: replay[key] for key in ('complete_original_files', 'complete_original_bytes',
            'complete_owner_bytes_read', 'original_evidence_modified', 'native_executed_by_reader', 'torch_executed_by_reader')},
        qualification=dict(actual_torch_construction_comparison=True,
            native_lifetime_and_shared_version_controls=True, actual_torch_executed_this_run=False,
            subsequent_lifetime_actual_torch_compared=False, triangular_write_executed=False,
            native_out_of_memory_executed=False, autograd_views_qualified=False,
            second_independent_numerical_oracle_claimed=False, full_pytorch_rewrite_complete=False),
        executions=executions,
        evidence=dict(native_report=identity(nd / 'report.json'), native_cases=identity(nd / 'cases.jsonl'),
            replay_report=identity(rd / 'report.json'), native_directory=str(nd), replay_directory=str(rd),
            native_source_inverse=identity(HERE / 'source-inverses/native.inverse.json'),
            replay_source_inverse=identity(HERE / 'source-inverses/replay.inverse.json'),
            result_producer=identity(Path(__file__))),
        published_source_files={name: identity(PACKAGE / name)
            for name in ('README.md', 'derive.py', 'edits.json', 'native.py', 'replay.py')})
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    path = HERE / 'result.json'
    with path.open('xb') as output:
        output.write(raw)
    need(path.read_bytes() == raw, 'complete final result readback')
    print(json.dumps(dict(status=result['status'], counts=result['counts'], raw_readback=result['raw_readback'],
        output=str(path), identity=identity(path)), sort_keys=True))


if __name__ == '__main__':
    main()
