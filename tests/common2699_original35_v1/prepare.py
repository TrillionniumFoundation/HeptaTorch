#!/usr/bin/env python3
"""Freeze the independent2699 profile and the first complete original-group routes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import image
import derive
import audit

FILES = ('image.py', 'build_recheck.py', 'derive.py', 'entry.py', 'run.py', 'read.py',
         'prepare.py', 'audit.py', 'README.md')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('build-report', 'base-build-report', 'common-build-report', 'donor-parent-source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    u = image.base
    u.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'isolated source-only preparation with all original assertions')
    output = args.output.resolve()
    u.need(not output.is_relative_to(image.ROOT), 'new evidence outside the frozen repository')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'producers').mkdir()
    (output / 'derivations').mkdir()
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = u.read(path, expected)
        pin = u.identity(raw)
        u.need(inputs.setdefault(str(path), pin) == pin, 'complete source input remains unchanged')
        return raw

    result = dict(schema='heptatorch.common2699.original35-source-prepare.v1', status='RUNNING',
                  source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                  native_executed=False, Torch_executed=False, compiler_executed=False,
                  runtime_qualification_transferred=False, all35_groups_qualified=False)
    try:
        for name in FILES:
            (output / 'producers' / name).write_bytes(capture(HERE / name))
        for path in image.producer_paths(): capture(path)
        binder_raw = capture(image.BINDER_PATH, image.BINDER_SHA)
        spec = importlib.util.spec_from_file_location('prepare2699_complete_nested_binding', image.BINDER_PATH)
        binder = importlib.util.module_from_spec(spec)
        exec(compile(binder_raw, str(image.BINDER_PATH), 'exec', dont_inherit=True, optimize=0), binder.__dict__)
        for path in binder.source_paths(): capture(path)
        outer_paths = {'2699': args.build_report.resolve(strict=True),
                       '2678': args.base_build_report.resolve(strict=True),
                       '2671': args.common_build_report.resolve(strict=True)}
        expected = {'2699': (image.SOURCE, image.IMAGE, 2699, 52),
                    '2678': (image.PARENT_SOURCE, '738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23', 2678, 51),
                    '2671': (image.COMMON_SOURCE, '94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8', 2671, 51)}
        for label, path in outer_paths.items():
            value = json.loads(capture(path))
            source, native, count, units = expected[label]
            u.need(value['status'] == 'PASS_COMPLETE_NATIVE_BUILD_ONLY'
                   and (value['source']['sha256'], value['native']['sha256'], value['functions'], value['units']) ==
                       (source, native, count, units), 'actual outer build header, not yet complete artifact admission')
        donor = args.donor_parent_source.resolve(strict=True)
        capture(donor, image.DONOR_SOURCE)
        profile_body, profile_inverse = image.derive()
        bodies = {'exact2699-derived-profile.py': profile_body,
                  'exact2699-profile-inverse.json': image.json_bytes(profile_inverse)}
        bodies.update(derive.profile_files())
        # Original historical setup plans every complete profile, driver, final qualifier and Owner reader.
        spec = importlib.util.spec_from_file_location('prepare2699_complete_historical_entry', HERE / 'entry.py')
        entry = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(entry)
        bodies.update(entry.planned(image.ROOT))
        derived = {}
        for name, body in sorted(bodies.items()):
            path = output / 'derivations' / name
            path.write_bytes(body)
            derived[name] = dict(path=str(path), **u.identity(capture(path)))
        source_producers = dict(inputs)
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
            original_repository=str(image.ROOT), build_directory=str(outer_paths['2699'].parent / 'native'),
            derivations_directory=str(output / 'derivations'), producers=source_producers,
            executed_derivations=derived, original_profiles={'historical': entry.HISTORICAL},
            build_inputs=dict(schema=image.BUILD_CONFIG_SCHEMA,
                outer_reports={key: str(path) for key, path in outer_paths.items()},
                donor_parent_source=str(donor)))
        config_path = output / 'binding-inputs.json'
        config_path.write_bytes(image.json_bytes(config))
        capture(config_path)
        module = image.install(config_path)
        profile = module.Profile(config_path)
        source = capture(outer_paths['2699'].parent / 'aggregate.hepta', image.SOURCE)
        restored, inverse = profile.restore_800(source, capture)
        u.need(u.sha(restored) == module.ANCESTOR, 'every old source byte restored and current source roundtripped')
        (output / 'complete2699-original800-inverse.json').write_bytes(image.json_bytes(inverse))
        catalogue = audit.build_audit()
        (output / 'all35-migration.json').write_bytes(image.json_bytes(catalogue))
        for path, pin in tuple(inputs.items()):
            u.need(u.identity(u.read(path, pin['sha256'])) == pin, 'every source-prepare input unchanged')
        result.update(status='PASS_COMPLETE2699_SOURCE_INVERSE_AND_FULL_ORIGINAL_BOOL_INTEGRAL_WRAPPERS',
            functions=2699, original_functions=800, unchanged_original_functions=710,
            changed_original_functions=90, added_functions=1899, removed_original_functions=0,
            binding_configuration=dict(path=str(config_path), **u.identity(u.read(config_path))),
            original_profile_inverse=profile_inverse, original800_inverse=inverse,
            complete_executed_derivations=derived, all35_group_inventory=35,
            all35_original_cases=16365, full_groups_with_executable_source_routes=['bool27', 'integral24'],
            completed_original_group_runs=[], complete_build_reader_executed=False,
            actual_native_or_Torch_execution_by_this_source_check=False, all_inputs_unchanged=True)
    except BaseException as error:
        result.update(status='FAIL_SOURCE_PREPARATION', error=dict(type=type(error).__name__,
                      message=str(error), traceback=traceback.format_exc()))
    result['inputs'] = inputs
    (output / 'report.json').write_bytes(image.json_bytes(result))
    print(json.dumps({k: result[k] for k in ('status', 'error', 'functions', 'all35_group_inventory', 'all35_original_cases') if k in result}))
    return 0 if result['status'].startswith('PASS_') else 1


if __name__ == '__main__': raise SystemExit(main())
