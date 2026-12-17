#!/usr/bin/env python3
"""Run or independently replay exact2670 native collector corruption controls."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
NATIVE_SOURCE = Path('/data/heptatorch-26f138-clone-chain2670-native-v1/source/tests/clone_chain_native_v1')
sys.path.insert(0, str(HERE))
import control_engine as engine
sys.path.insert(0, str(NATIVE_SOURCE))
import chain_binding as binding
import chain_observer as observer

ACTUAL = Path('/data/heptatorch-26f138-clone-chain168-reference-v1/actual-private-v1')
NATIVE168 = NATIVE_SOURCE.parents[2] / 'chain168-v1'


def image_binding():
    image = binding.CANDIDATE
    paths = [image / 'paired-v1' / kind / name for kind in ('native-first', 'native-second')
             for name in ('runtime.hepta', 'heptatorch')]
    records = {str(path): binding.identity(path) for path in paths}
    binding.need(all(record['sha256'] == (binding.NATIVE if Path(path).name == 'heptatorch' else binding.SOURCE)
                     for path, record in records.items()), 'both complete current source and ELF bytes equal the actual2670 cold image')
    document = json.loads((NATIVE168 / 'report.json').read_bytes())
    proof = document['build']
    binding.need(document['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
                 and document['counts']['full_agreements'] == 168 and document['failures'] == []
                 and proof == document['post_execution_build'] and proof['source_sha256'] == binding.SOURCE
                 and proof['native_sha256'] == binding.NATIVE
                 and proof['complete_build_recheck']['counts'] == dict(native_products=320, native_processes=104, coordinator_processes=4),
                 'exact original complete current2670 cold proof and full native168 terminal result')
    return dict(image='clonechain2670', source_sha256=binding.SOURCE, native_sha256=binding.NATIVE,
                current_complete_source_elf_files=records, original_complete_cold_recheck=proof,
                original_native168_report=dict(path=str(NATIVE168 / 'report.json'), **binding.identity(NATIVE168 / 'report.json')),
                cold_compilation_reexecuted_this_control=False, numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated unoptimized complete actual collector control')
    old, prior_replay, cases_module, recipes, _, reference, transport, sources = binding.configure(ACTUAL, 'chain168')
    engine.configure(old, binding.need)
    population = engine.cases(recipes)
    sources.update({str(path): binding.identity(path) for path in sorted(HERE.iterdir()) if path.is_file()})
    sources.update({str(path): binding.identity(path) for path in sorted(binding.SOURCE_PACKAGE.iterdir()) if path.is_file()})
    before = image_binding()
    original = files = None
    if args.replay is not None:
        root = args.replay.resolve(strict=True)
        files = binding.inventory(root)
        original = json.loads((root / 'report.json').read_bytes())
        binding.need(original['status'] == 'PASS_ACTUAL2670_COLLECTOR_CORRUPTION_AND_RECOVERY'
                     and original['build'] == before and original['sources'] == sources
                     and original['reference'] == reference and original['original_transport_proof'] == transport
                     and original['population_sha256'] == cases_module.digest(population)
                     and original['failures'] == [] and len(original['results']) == len(original['sessions']) == 8,
                     'entire original eight-case native control admission')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'producer').mkdir()
    for index, (path, pin) in enumerate(sorted(sources.items())):
        destination = args.output / 'producer' / ('%03d-' % index + Path(path).name)
        destination.write_bytes(Path(path).read_bytes())
        binding.need(binding.identity(destination) == pin, 'every complete actual control producer preserved')
    class Runner(old.Runner):
        native_process = True
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])
    class Replay(prior_replay.Replay):
        native_process = False
        def __init__(self, directory, build):
            self.logical_owner_bytes = 0
            super().__init__(directory, build)
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])
    results, sessions, failures = [], [], []
    logical_bytes = 0
    for index, case in enumerate(population):
        name = 'case-%04d' % index
        if original is None:
            directory = args.output / name
            directory.mkdir()
            run = Runner(binding.BINARY, directory, owner_cas=True)
        else:
            run = Replay(root / name, before)
        result = None
        try:
            result = engine.execute(run, case)
            if original is not None:
                binding.need(result == original['results'][index], 'every original fault, whole Owner and native recovery decision reproduced')
        except BaseException as error:
            failure = dict(index=index, id=case['id'], error=repr(error), traceback=traceback.format_exc())
            failures.append(failure)
            binding.save(args.output / ('failure-%04d.json' % index), failure)
        finally:
            if original is None:
                run.finish()
                session = dict(directory=name, frames=run.calls, owner_observations=run.owners, rollback_frames=run.rollbacks,
                    exit_code=run.session.exit_code, stdout_EOF=True, stderr_EOF=True, owner_storage=run.cas.report())
            else:
                session = original['sessions'][index]
                run.finish(session)
                logical_bytes += run.logical_owner_bytes
            sessions.append(session)
        if result is not None:
            results.append(result)
        print(json.dumps(dict(completed=index + 1, failures=len(failures), mode='native' if original is None else 'pure')), flush=True)
    after = image_binding()
    binding.need(after == before and all(binding.identity(path) == pin for path, pin in sources.items())
                 and binding.inventory(ACTUAL) == reference['files'], 'every complete source, image and actual reference unchanged')
    if original is not None:
        binding.need(binding.inventory(root) == files and results == original['results']
                     and logical_bytes == sum(row['owner_storage']['cumulative_raw_bytes'] for row in sessions),
                     'every original raw capture unchanged and every logical Owner byte read exactly once')
    qualified = not failures and len(results) == 8
    report = dict(schema='heptatorch.clone2670.actual-collector-corruption.v1',
        status=('PASS_ACTUAL2670_COLLECTOR_CORRUPTION_AND_RECOVERY' if original is None else 'PASS_COMPLETE2670_COLLECTOR_CORRUPTION_RAW_READBACK') if qualified else 'OPEN_ACTUAL2670_COLLECTOR_CORRUPTION',
        build=before, post_execution_build=after, sources=sources, reference=reference, original_transport_proof=transport,
        observer_derivation=observer.DERIVATION, population_sha256=cases_module.digest(population),
        results=results, sessions=sessions, failures=failures, actual_controls=8,
        frames=sum(row['frames'] for row in sessions), owner_observations=sum(row['owner_observations'] for row in sessions),
        rollback_frames=sum(row['rollback_frames'] for row in sessions),
        actual_error9_controls=sum(row['native_error'] == 9 for row in results),
        native_executed=original is None, actual_torch_executed=False, host_tensor_arithmetic=False,
        raw_captures=files, complete_owner_logical_bytes=logical_bytes if original is not None else None,
        whole_source_elf_rechecked=True, original_complete_cold_build_proof_reused=True,
        first_collector_scan_guard_covered=qualified, queue_guard_fault_injection_coverage=False,
        legacy217_220_coverage=False, full_pytorch_rewrite_complete=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'actual_controls', 'actual_error9_controls', 'frames', 'owner_observations', 'rollback_frames', 'complete_owner_logical_bytes')}, sort_keys=True), flush=True)
    if not qualified:
        sys.exit(1)


if __name__ == '__main__':
    main()
