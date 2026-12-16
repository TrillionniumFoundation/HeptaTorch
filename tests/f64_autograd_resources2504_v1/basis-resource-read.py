#!/usr/bin/env python3
"""Independently replay every recorded60017 resource request, whole Owner and kernel mapping."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
RUN_SHA = "3e94675fd38396e6d391573f066f24f941e0b029ddeb7913e4e5e2fb9e431242"

def load_execution():
    path = HERE / 'run.py'
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != RUN_SHA:
        raise ValueError('entire actually executed resource producer')
    spec = importlib.util.spec_from_file_location('complete_resource2436_execution', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes() != raw:
        raise ValueError('entire resource producer remains unchanged through import')
    return module

execution = load_execution()
need = execution.need

def selected(path, names):
    raw = path.read_bytes()
    functions = {node.name: ast.get_source_segment(raw.decode(), node)
                 for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                 and node.name in names}
    need(set(functions) == set(names), 'all complete frozen original reader definitions present')
    body = '\n\n'.join(functions[name] for name in names) + '\n'
    proof = dict(original=execution.identity(path),
                 whole_unchanged_definitions={name:dict(bytes=len(text.encode()),
                    sha256=hashlib.sha256(text.encode()).hexdigest()) for name,text in functions.items()})
    return body, proof

def make_reader(originals):
    native, s = execution.native, execution.s
    cas_path = native.ROOT / 'tests/rankn_views/owner_cas.py'
    original_body, original_proof = selected(originals / 'transport_replay.py',
                                           ('Replay', 'inventory', 'json_lines'))
    scope = dict(native=native, s=s, struct=struct, json=json, Path=Path,
                 cas=native.load(cas_path, 'resource2436_complete_original_cas'))
    exec(compile(original_body, str(HERE / 'unchanged-complete-transport.py'), 'exec'), scope)
    original_replay, inventory = scope['Replay'], scope['inventory']
    resource_body, resource_proof = selected(originals / 'resource_read.py',
                                            ('limits_values', 'process_stat', 'Replay'))
    kernel_scope = dict(OriginalReplay=original_replay, native=native, s=s, need=need,
                        execution=execution, json=json, Path=Path)
    exec(compile(resource_body, str(HERE / 'unchanged-complete-kernel-reader.py'), 'exec'), kernel_scope)
    resource_replay = kernel_scope['Replay']
    limits_values = kernel_scope['limits_values']

    class Replay(resource_replay):
        def __init__(self, directory, build):
            self.mapping_points = json.loads((directory / 'mapping-points.json').read_bytes())
            self.mapping_cursor = 0
            super().__init__(directory, build)

        def mapping_point(self, label):
            need(self.mapping_cursor < len(self.mapping_points), 'every actual mapping boundary exists')
            point = self.mapping_points[self.mapping_cursor]
            self.mapping_cursor += 1
            need(point['label'] == label, 'exact kernel mapping observation order')
            values, incarnation = self.kernel_files(point['complete_process_files'])
            need(point['process'] == incarnation and point['maps_sha256'] == s.sha(values['maps']),
                 'all actual complete mapping bytes and process identity independently reconstructed')
            return point

        def entry_address_space(self, label):
            need(self.active_limit is None, 'one active original transaction-entry resource control')
            event = self.event('entry_apply', label)
            before, first = self.kernel_files(event['complete_process_files_before'])
            after, second = self.kernel_files(event['complete_process_files_after'])
            need(first == second and before['maps'] == after['maps'],
                 'the limit change itself preserves every native mapping and process incarnation')
            need(limits_values(before['limits']) == event['original_limits']
                 and limits_values(after['limits']) == event['applied_limits'],
                 'both full actual kernel limit records agree with the original syscall receipts')
            need(event['hard_limit_unchanged'] is True
                 and event['applied_limits'][1] == event['original_limits'][1]
                 and event['applied_limits'][0] == event['observed_vm_size'] == first['vm_size']
                 and event['additional_mapping_allowance'] == 0
                 and event['exact_internal_instruction_instrumented'] is False,
                 'exact zero additional mapped-byte allowance, without an invented internal instruction witness')
            need(self.owners > 0 and self.witnesses[self.owners - 1]['length'] == event['observed_owner_bytes'],
                 'same complete Owner size at the recorded entry allocation boundary')
            for value in event['original_limits']:
                need(value == -1 or value >= first['vm_size'], 'original hard and soft limits permit the current mappings')
            self.active_limit = event, first
            return event

        def finish(self, expected):
            need(self.mapping_cursor == len(self.mapping_points)
                 and self.mapping_points == expected['mapping_points'],
                 'all and only the complete original before/after mapping observations consumed')
            value = super().finish(expected)
            value['mapping_observations'] = len(self.mapping_points)
            return value

    return Replay, inventory, dict(transport=original_proof, kernel_limits=resource_proof,
        owner_cas=execution.identity(cas_path), complete_original_transport_and_kernel_definitions_unchanged=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    execution.arguments(parser)
    parser.add_argument('--native', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized pure resource reader')
    native = execution.configure(args.native_producer, args.originals)
    originals = args.originals.resolve(strict=True)
    root = args.native.resolve(strict=True)
    need(not args.output.exists() and not args.output.absolute().is_relative_to(root),
         'fresh independent output outside every original native record')
    cls, inventory, derivation = make_reader(originals)
    before = inventory(root)
    report = json.loads((root / 'report.json').read_bytes())
    need(report['schema'] == 'heptatorch.chained-layout2436.resources.v1'
         and report['status'] == 'PASS_NATIVE_CHAINED_LAYOUT2436_THREE_RESOURCE_RECOVERIES'
         and report['failures'] == [] and report['native_executed'] is True
         and report['actual_Torch_executed_this_run'] is False
         and report['host_tensor_arithmetic'] is False
         and report['intermediate_gather_or_count_allocation_site_instrumented'] is False
         and report['internal_specific_allocation_instruction_qualified'] is False,
         'exact actual resource result with the explicit uninstrumented internal-site boundary')
    build = native.bind(args.runtime, args.build_report)
    need(build == report['build'] == report['post_execution_build']
         and build['source_sha256'] == execution.SOURCE and build['native_sha256'] == execution.IMAGE,
         'entire original exact2436 source, complete inputs and both cold products')
    need(execution.PROOF == report['resource_derivation']
         and execution.error_contract.verify(args.build_report) == report['allocation_contract'],
         'all actual original resource source inverses and compiled status3 allocation contract')
    current = {str(path): execution.identity(path) for path in execution.source_paths()}
    need(current == report['sources'], 'every complete current original producer and exact source population')
    for path, pin in current.items():
        saved = root / 'producers' / pin['sha256']
        need(execution.identity(saved) == pin and saved.read_bytes() == Path(path).read_bytes(),
             'all complete actual producer source snapshots')
    need({p.name for p in (root / 'producers').iterdir()} == {pin['sha256'] for pin in current.values()},
         'complete producer-object census, without unbound extras')
    recipes = native.cases.cases()
    observed, reference = native.reader.read(args.reference, recipes)
    need(len(recipes) == 1692 and native.cases.digest(recipes) == report['population_sha256'] == native.POPULATION
         and reference == report['reference'], 'entire unchanged actual1692 reference and population')
    index = {row['id']:(row, actual) for row, actual in zip(recipes, observed)}
    need(report['plan'] == [list(row) for row in execution.PLAN]
         and len(report['sessions']) == len(report['cases']) == 3
         and [item['directory'] for item in report['sessions']] == ['case-00','case-01','case-02'],
         'exact declared three-case actual native child population')
    sessions = []
    for (kind, case_id), expected, recorded in zip(execution.PLAN, report['sessions'], report['cases']):
        replay = cls(root / expected['directory'], build)
        result = execution.execute(replay, *index[case_id], kind)
        need(result == recorded and result['actual_error'] == 3,
             'every exact request, allocation refusal, complete Owner rollback and actual gradient recovery reproduces')
        sessions.append(replay.finish(expected))
    for key in ('frames', 'owner_observations', 'rollback_frames'):
        need(sum(value[key] for value in sessions) == report[key], 'all original ' + key)
    need(report['actual_allocation_refusals'] == report['identical_request_recoveries'] == 3
         and report['transaction_entry_controls'] == 1 and report['bounded_transaction_backward_cases'] == 2
         and report['cases'][2]['shared_version']['all_four_native_tensors_share_one_version'] is True
         and report['cases'][2]['shared_version']['actual_literal_mutation_executed'] is True,
         'complete entry/overlap/zero-stride/shared-Version scope derived from all original frames')
    need(native.bind(args.runtime, args.build_report) == build
         and native.reader.read(args.reference, recipes)[1] == reference,
         'whole original build and actual reference unchanged after complete replay')
    need({str(path): execution.identity(path) for path in execution.source_paths()} == current
         and inventory(root) == before, 'every original source and retained raw file unchanged')
    result = dict(schema='heptatorch.chained-layout2436.resources.complete-readback.v1',
        status='PASS_COMPLETE_NATIVE2436_RESOURCE_OWNER_MAPPING_AND_ACTUAL_GRADIENT_READBACK',
        original_report=execution.identity(root / 'report.json'), original_inventory=before,
        complete_original_files=len(before), complete_original_bytes=sum(v['bytes'] for v in before.values()),
        build=build, reference=reference, sessions=sessions, reader_derivation=derivation,
        reader_source=execution.identity(Path(__file__).resolve()),
        frames=sum(v['frames'] for v in sessions), owner_observations=sum(v['owner_observations'] for v in sessions),
        rollback_frames=sum(v['rollback_frames'] for v in sessions),
        complete_owner_bytes_read=sum(v['complete_owner_bytes_read'] for v in sessions),
        complete_kernel_process_files=sum(v['complete_process_files'] for v in sessions),
        complete_mapping_observations=sum(v['mapping_observations'] for v in sessions),
        allocation_refusals=3, identical_request_recoveries=3, transaction_entry_controls=1,
        bounded_transaction_backward_cases=2, shared_version_mutation_cases=1,
        native_executed_by_reader=False, Torch_executed_by_reader=False, prlimit_executed_by_reader=False,
        original_evidence_modified=False, internal_specific_allocation_instruction_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({k:result[k] for k in ('status','complete_original_files','frames','owner_observations',
        'rollback_frames','complete_owner_bytes_read','complete_kernel_process_files')}), flush=True)

if __name__ == '__main__':
    main()
