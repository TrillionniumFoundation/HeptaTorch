#!/usr/bin/env python3
"""Fixed lifecycle12 plus public-error4 controls and complete original byte replay."""
import argparse
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding
import cases
import protocol


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--mode', choices=('native', 'replay'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--native', type=Path)
    parser.add_argument('--preflight', action='store_true')
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'complete isolated and unoptimized protocol controls')
    binding.need((args.mode == 'replay') == (args.native is not None), 'exact pure original root selection')
    args.output.mkdir(parents=True, exist_ok=False)
    profile, native, replay, controls, source_proof, sources = binding.configure()
    build = binding.recheck(profile, args.output / 'build-before')
    recipes = native.cases.cases()
    actual, reference = native.reader.read(profile.REFERENCE, recipes)
    by_id = {row['id']: value for row, value in zip(recipes, actual)}
    population = cases.population(recipes, controls, native.need)
    binding.need(len(population) == 16, 'all twelve original lifecycle and four fixed public-error fixtures')
    binding.save(args.output / 'source-proof.json', source_proof)
    binding.save(args.output / 'population.json', population)
    if args.preflight:
        binding.save(args.output / 'report.json', dict(status='PASS_SOURCE_AND_BUILD_PREFLIGHT_ONLY',
            build=build, source_proof=source_proof, sources=sources, reference=reference,
            cases=16, population_sha256=native.cases.digest(population), native_executed=False))
        print(json.dumps(dict(status='PASS_SOURCE_AND_BUILD_PREFLIGHT_ONLY', cases=16)))
        return
    originals = saved = None
    if args.mode == 'replay':
        args.native = args.native.resolve(strict=True)
        binding.need(not args.output.resolve().is_relative_to(args.native), 'independent pure output')
        originals = replay.inventory(args.native)
        saved = json.loads((args.native / 'report.json').read_bytes())
        binding.need(saved['status'] == 'PASS_RETAINED_PUBLIC_BOUNDARIES16'
            and saved['build'] == saved['post_execution_build'] == build
            and saved['source_proof'] == source_proof and saved['sources'] == sources
            and saved['reference'] == reference
            and saved['population_sha256'] == native.cases.digest(population),
            'whole original image, sources, protocol population and actual Torch reference')
    results, sessions, failures = [], [], []
    for index, item in enumerate(population):
        relative = 'case-%02d' % index
        directory = (args.output if args.mode == 'native' else args.native) / relative
        if args.mode == 'native':
            directory.mkdir()
            run = native.Runner(profile.BINARY, directory, owner_cas=True)
        else:
            run = replay.Replay(directory, build)
        result = dict(id=item['id'], profile=item['profile'], status='FAIL_INCOMPLETE')
        session = None
        try:
            value = by_id[item['recipe']['id']]
            if item['profile'] == 'public-protocol-boundaries':
                observed = protocol.execute(run, item, value, native, controls, cases.refusals)
            else:
                observed = controls.execute(run, item, value)
            result.update(status='PASS', observation=observed)
            if args.mode == 'replay':
                binding.need(result == saved['results'][index], 'all original numerical, identity and error observations reconstructed')
        except BaseException as error:
            result.update(status='FAIL', error_type=type(error).__name__, message=str(error),
                          traceback=traceback.format_exc(), boundary_records=getattr(run, 'boundary_records', []))
            failures.append(index)
        finally:
            if args.mode == 'native':
                try:
                    run.finish()
                    session = dict(directory=relative, frames=run.calls, owner_observations=run.owners,
                        rollback_frames=run.rollbacks, exit_code=run.session.exit_code,
                        stdout_EOF=True, stderr_EOF=True, owner_storage=run.cas.report())
                except BaseException as error:
                    result['finish_error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                    if index not in failures:
                        failures.append(index)
            elif not failures or failures[-1] != index:
                session = run.finish(saved['sessions'][index])
        results.append(result)
        sessions.append(session)
        binding.save(args.output / (relative + '.json'), dict(result=result, session=session))
        print(json.dumps(dict(completed=index + 1, planned=16, failed=len(failures)), sort_keys=True), flush=True)
    post = binding.recheck(profile, args.output / 'build-after')
    binding.need(post == build and native.reader.read(profile.REFERENCE, recipes)[1] == reference,
                 'whole source/image/products and complete actual reference unchanged after execution')
    binding.need(all(binding.identity(path) == pin for path, pin in sources.items()), 'all complete original and current producers unchanged')
    report = dict(schema='heptatorch.retained-public-boundaries16.v1',
        status=('PASS_RETAINED_PUBLIC_BOUNDARIES16' if args.mode == 'native' else 'PASS_COMPLETE_RETAINED_PUBLIC_BOUNDARIES16_RAW_REPLAY')
            if not failures else 'FAIL_RETAINED_PUBLIC_BOUNDARIES16',
        build=build, post_execution_build=post, source_proof=source_proof, sources=sources,
        reference=reference, population_sha256=native.cases.digest(population),
        cases=16, original_lifecycle_cases=12, public_protocol_cases=4, backward_calls=64,
        expected_new_public_error_rollbacks=296, internal_corrupt_rows_injected=False,
        malformed_stored_version_qualified=False, successful_readonly_query_frames=12,
        native_executed=args.mode == 'native', actual_torch_executed=False,
        additional_torch_numerical_population=False, failures=failures, results=results, sessions=sessions)
    for key in ('frames', 'owner_observations', 'rollback_frames'):
        report[key] = sum(s[key] for s in sessions if s is not None)
    if args.mode == 'replay':
        binding.need(replay.inventory(args.native) == originals, 'every complete original native file unchanged')
        report.update(original_inventory=originals, complete_original_files=len(originals),
            complete_original_bytes=sum(v['bytes'] for v in originals.values()),
            complete_owner_bytes_read=sum(s['complete_owner_bytes_read'] for s in sessions if s is not None))
    binding.save(args.output / 'report.json', report)
    binding.need(not failures and all(result['status'] == 'PASS' and result['observation']['all_owners_reclaimed']
                 for result in results), 'all fixed sixteen public and lifetime cases pass unchanged')
    print(json.dumps({k: report[k] for k in ('status', 'cases', 'frames', 'owner_observations', 'rollback_frames')}, sort_keys=True))


if __name__ == '__main__':
    main()
