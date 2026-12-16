#!/usr/bin/env python3
"""Capture the entire frozen clone720 population on one explicitly selected HIA image."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import engine
import observer
import profile


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--image', choices=('baseline2611', 'candidate2625'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated unoptimized real native differential, without a Torch import')
    old, replay, cases, reader, recipes, actual, reference, proof, sources = binding.configure()
    engine.configure(old)
    args.output.mkdir(parents=True, exist_ok=False)
    before = binding.recheck(args.image, args.output / 'build-before')
    for index, (path, pin) in enumerate(sorted(sources.items())):
        source = Path(path)
        destination = args.output / 'producer' / (str(index) + '-' + source.name)
        destination.parent.mkdir(exist_ok=True)
        destination.write_bytes(source.read_bytes())
        binding.need(binding.identity(destination) == pin, 'every complete original producer copy')
    class Runner(old.Runner):
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])
    counts, sessions, failures = engine.empty_counts(), [], []
    with gzip.open(args.output / 'cases.jsonl.gz', 'xb', compresslevel=3) as output:
        for index, (recipe, original) in enumerate(zip(recipes, actual)):
            directory = args.output / ('case-%04d' % index)
            directory.mkdir()
            run = Runner(binding.binary(args.image), directory, owner_cas=True)
            counts['cases_attempted'] += 1
            try:
                result = engine.execute(run, recipe, original)
                binding.need(result['recipe_sha256'] == cases.digest(recipe), 'complete actual case identity')
                engine.count_result(counts, result)
            except BaseException as error:
                capture_error = None
                try:
                    run.owner('unexpected-clone720-failure-full-owner')
                except BaseException as capture:
                    capture_error = repr(capture)
                result = dict(id=recipe['id'], status='FAIL_CLONE720_NATIVE_CAPTURE',
                    error=repr(error), traceback=traceback.format_exc(), owner_capture_error=capture_error)
                failures.append(dict(id=recipe['id'], directory=directory.name, error=repr(error)))
                counts['capture_failures'] += 1
            run.finish()
            session = dict(directory=directory.name, frames=run.calls, owner_observations=run.owners,
                rollback_frames=run.rollbacks, exit_code=run.session.exit_code, stdout_EOF=True, stderr_EOF=True,
                owner_storage=run.cas.report())
            sessions.append(session)
            result.update(directory=directory.name, session=session, recipe_sha256=cases.digest(recipe),
                actual_reference_sha256=cases.digest(original))
            output.write(cases.canonical(result) + b'\n')
            output.flush()
            if (index + 1) % 24 == 0 or index + 1 == len(recipes):
                print(json.dumps(dict(attempted=index + 1, counts=counts), sort_keys=True), flush=True)
    after = binding.recheck(args.image, args.output / 'build-after')
    binding.need(after == before and reader.read(profile.REFERENCE, recipes)[1] == reference,
                 'entire selected image, all original products and full actual reference unchanged')
    binding.need(all(binding.identity(path) == pin for path, pin in sources.items()),
                 'every complete original native, Owner, reference and transport source unchanged')
    baseline = args.image == 'baseline2611'
    qualified = not failures and counts['full_agreements'] == 720 and counts['actual_mismatches'] == 0
    status = ('OPEN_COMPLETE_OLD2611_CLONE_RETAINED_DIFFERENTIAL' if not failures
              else 'FAIL_COMPLETE_OLD2611_CLONE_CAPTURE') if baseline else (
              'PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL' if qualified
              else 'FAIL_COMPLETE_NATIVE_CLONE720_DIFFERENTIAL')
    report = dict(schema='heptatorch.clone720.native-complete-differential.v1', status=status,
        image=args.image, build=before, post_execution_build=after, reference=reference, sources=sources,
        population_sha256=profile.POPULATION, population_coverage=cases.coverage(recipes), counts=counts,
        sessions=sessions, failures=failures, complete_cases=binding.identity(args.output / 'cases.jsonl.gz'),
        original_transport_proof=proof, observer_derivation=observer.DERIVATION,
        frames=sum(row['frames'] for row in sessions),
        owner_observations=sum(row['owner_observations'] for row in sessions),
        rollback_frames=sum(row['rollback_frames'] for row in sessions),
        complete_population_attempted=True, native_executed=True, actual_torch_differential=True,
        actual_torch_executed_this_run=False, host_tensor_arithmetic=False,
        old_refusals_relabelled_success=False, runtime_numerical_qualified=qualified and not baseline,
        all_original_images_and_sources_unchanged=True, full_pytorch_rewrite_complete=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'frames', 'owner_observations', 'rollback_frames')},
                     sort_keys=True), flush=True)
    binding.need(not failures and counts['cases_completed'] == 720, 'every fixed720 case captured without hidden harness failures')
    if not baseline:
        binding.need(qualified and counts['backward_success'] == 2880 and counts['retention_success'] == 2880
                     and counts['backward_refusals'] == counts['retention_refusals'] == 0,
                     'all720 actual cases,2880 backwards and2880 retention calls agree without changing the oracle')


if __name__ == '__main__':
    main()
