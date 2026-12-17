#!/usr/bin/env python3
"""Capture every fixed actual clone-chain event and all original native Owner bytes."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chain_binding as binding
import chain_engine as engine
import chain_observer as observer


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--actual', type=Path, required=True)
    parser.add_argument('--kind', choices=('probe2', 'chain168'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated unoptimized native differential gate')
    old, _, cases, recipes, actual, reference, transport, sources = binding.configure(args.actual, args.kind)
    engine.configure(old, binding.shared_engine)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'producer').mkdir()
    for index, (path, pin) in enumerate(sorted(sources.items())):
        raw = Path(path).read_bytes()
        target = args.output / 'producer' / ('%03d-' % index + Path(path).name)
        target.write_bytes(raw)
        binding.need(binding.identity(target) == pin, 'every entire native producer preserved before execution')
    before = binding.recheck(args.output / 'build-before.json')
    class Runner(old.Runner):
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])
    fields = ('clone_constructions', 'view_constructions', 'retention_calls', 'retention_success',
              'backward_calls', 'backward_success', 'complete_prefix_rollback_attempts',
              'gradient_getter_calls', 'stale_refusals')
    counts = dict(cases_attempted=0, cases_completed=0, full_agreements=0, actual_mismatches=0,
                  capture_failures=0, **{name: 0 for name in fields})
    sessions, failures = [], []
    with gzip.open(args.output / 'cases.jsonl.gz', 'xb') as stream:
        for index, (recipe, expected) in enumerate(zip(recipes, actual)):
            directory = args.output / ('case-%04d' % index); directory.mkdir()
            run = Runner(binding.BINARY, directory, owner_cas=True)
            counts['cases_attempted'] += 1
            result = None
            try:
                result = engine.execute(run, recipe, expected)
            except BaseException as error:
                counts['capture_failures'] += 1
                failure = dict(index=index, id=recipe['id'], error_type=type(error).__name__,
                               error=str(error), traceback=traceback.format_exc(), directory=directory.name)
                failures.append(failure); binding.save(directory / 'failure.json', failure)
            finally:
                run.finish()
            session = dict(directory=directory.name, frames=run.calls, owner_observations=run.owners,
                rollback_frames=run.rollbacks, exit_code=run.session.exit_code,
                stdout_EOF=True, stderr_EOF=True, owner_storage=run.cas.report())
            sessions.append(session)
            if result is not None:
                result.update(directory=directory.name, session=session, recipe_sha256=cases.digest(recipe),
                              actual_reference_sha256=cases.digest(expected))
                stream.write(cases.canonical(result) + b'\n')
                counts['cases_completed'] += 1
                counts['full_agreements'] += int(not result['actual_differences'])
                counts['actual_mismatches'] += len(result['actual_differences'])
                for name in fields:
                    counts[name] += result[name]
            if (index + 1) % 12 == 0 or index + 1 == len(recipes):
                print(json.dumps(dict(attempted=index + 1, counts=counts), sort_keys=True), flush=True)
    after = binding.recheck(args.output / 'build-after.json')
    binding.need(before == after and all(binding.identity(path) == pin for path, pin in sources.items())
                 and binding.inventory(args.actual) == reference['files'],
                 'all entire source, build, producer and actual reference bytes unchanged')
    qualified = not failures and counts['full_agreements'] == len(recipes)
    report = dict(schema='heptatorch.clone-chain.native-complete-differential.v1',
        status='PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL' if qualified else 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL',
        image='clonerelease2696', kind=args.kind, population_sha256=cases.digest(recipes),
        build=before, post_execution_build=after, reference=reference, sources=sources,
        original_transport_proof=transport, observer_derivation=observer.DERIVATION,
        counts=counts, sessions=sessions, failures=failures, complete_population_attempted=True,
        frames=sum(row['frames'] for row in sessions), owner_observations=sum(row['owner_observations'] for row in sessions),
        rollback_frames=sum(row['rollback_frames'] for row in sessions),
        complete_cases=binding.identity(args.output / 'cases.jsonl.gz'), native_executed=True,
        actual_torch_executed_this_process=False, runtime_numerical_qualified=qualified,
        host_tensor_arithmetic=False, previous_image_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'kind', 'counts', 'frames', 'owner_observations', 'rollback_frames')},
                     sort_keys=True), flush=True)
    if not qualified:
        sys.exit(1)


if __name__ == '__main__':
    main()
