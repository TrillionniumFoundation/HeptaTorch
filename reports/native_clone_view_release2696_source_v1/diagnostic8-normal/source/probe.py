#!/usr/bin/env python3
"""Actual eight-case diagnostic; complete whole build products, no ancestor-reader qualification claim."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

SOURCE = Path('/data/heptatorch-26f138-clone-view-release2696-native-v1/source/tests/clone_view_release_native_v1')
sys.path.insert(0, str(SOURCE))
import chain_binding as binding
import chain_engine as engine
import chain_observer as observer


def bind_products():
    root = binding.CANDIDATE / 'paired-v1'
    raw = (root / 'report.json').read_bytes()
    top = json.loads(raw)
    binding.need(top['status'] == 'PASS_CLONE_VIEW_RELEASE_PAIRED_COLD_BUILD_ONLY'
        and top['source']['sha256'] == binding.SOURCE and top['native_sha256'] == binding.NATIVE
        and top['functions'] == 2696 and top['complete_products_identical'] and top['paired_artifacts'] == 166,
        'exact new2696 whole paired image and source')
    for path, expected in top['inputs'].items():
        binding.need(binding.identity(path) == expected, 'whole current build input')
    for row in top['child_reports'].values():
        binding.need(binding.identity(row['path']) == {k: row[k] for k in ('bytes', 'sha256')},
                     'whole current child build report')
    products = {}
    for label in ('native-first', 'native-second'):
        expected = top['builds'][label]
        complete = binding.inventory(Path(expected['path']))
        build_report = Path(expected['path']) / 'build.json'
        binding.need(set(complete) == set(expected['artifacts']) | {'build.json'}
            and any(row['path'] == str(build_report)
                and {k: row[k] for k in ('bytes', 'sha256')} == complete['build.json']
                for row in top['child_reports'].values()),
            'exact complete167 files with separately bound original build report')
        actual = {name: pin for name, pin in complete.items() if name != 'build.json'}
        binding.need(actual == expected['artifacts'] and len(actual) == 166 and expected['units'] == 53,
                     'each current complete53-unit166-product cold build')
        products[label] = actual
    binding.need(products['native-first'] == products['native-second'], 'every actual paired product byte identity')
    binding.need((root / 'native-first/heptatorch').read_bytes() == (root / 'native-second/heptatorch').read_bytes()
        and (root / 'native-first/runtime.hepta').read_bytes() == (root / 'native-second/runtime.hepta').read_bytes(),
        'both actual whole ELF and HIA streams identical')
    return dict(report=binding.identity(root / 'report.json'), products=products, inputs=top['inputs'],
                source_sha256=binding.SOURCE, native_sha256=binding.NATIVE,
                full_ancestor_reader_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated actual native diagnostic')
    actual_root = Path('/data/heptatorch-26f138-clone-view-clone40-reference-v1/actual-private-v1')
    old, _, cases, recipes, actual, reference, transport, sources = binding.configure(actual_root, 'mixed40')
    engine.configure(old, binding.shared_engine)
    args.output.mkdir(parents=True, exist_ok=False)
    before = bind_products()
    results, failures, sessions = [], [], []

    class Runner(old.Runner):
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])

    for index in (0, 1, 8, 9, 16, 17, 20, 21):
        directory = args.output / ('case-%04d' % index)
        directory.mkdir()
        run = Runner(binding.BINARY, directory, owner_cas=True)
        result = None
        try:
            result = engine.execute(run, recipes[index], actual[index])
            results.append(result)
            binding.save(directory / 'result.json', result)
        except BaseException as error:
            failure = dict(index=index, error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
            failures.append(failure)
            binding.save(directory / 'failure.json', failure)
        finally:
            run.finish()
        session = dict(index=index, directory=directory.name, exit_code=run.session.exit_code,
            stdout_EOF=True, stderr_EOF=True, frames=run.calls, owner_observations=run.owners,
            rollback_frames=run.rollbacks, owner_storage=run.cas.report())
        sessions.append(session)
        print(json.dumps(dict(case=index, completed=result is not None,
            mismatch_count=None if result is None else len(result['actual_differences']),
            last_failure=failures[-1] if result is None else None, session=session), sort_keys=True), flush=True)
    after = bind_products()
    binding.need(before == after and all(binding.identity(path) == pin for path, pin in sources.items())
        and binding.inventory(actual_root) == reference['files'], 'all complete source, build and actual reference bytes unchanged')
    success = not failures and len(results) == 8 and all(not row['actual_differences'] for row in results)
    report = dict(schema='heptatorch.clone2696.mixed8.actual-diagnostic.v1',
        status='DIAGNOSTIC_COMPLETE_EIGHT_ACTUAL_AGREEMENTS' if success else 'OPEN_ACTUAL_NATIVE_DIAGNOSTIC',
        image='clonerelease2696', indices=[0, 1, 8, 9, 16, 17, 20, 21], results=results, failures=failures, sessions=sessions,
        build=before, post_execution_build=after, reference=reference, sources=sources,
        original_transport_proof=transport, observer_derivation=observer.DERIVATION,
        full_ancestor_reader_executed=False, complete_population_attempted=False,
        native_executed=True, runtime_numerical_qualified=False, full_pytorch_rewrite_complete=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps(dict(status=report['status'], completed=len(results), failures=len(failures))), flush=True)
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()
