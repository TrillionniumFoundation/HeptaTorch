#!/usr/bin/env python3
"""Reexecute complete2699,2678,2671 source/native admission and retain every input.

No compiler, runtime image, Torch process, historical paired build, or old
numerical result is executed or substituted by this independent reader.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import image

u = image.base


def recheck(config_path, outer_path):
    config_path = Path(config_path).resolve(strict=True)
    config_raw = u.read(config_path)
    config = json.loads(config_raw)
    u.need(config['schema'] == image.CONFIG_SCHEMA and config['image_admission'] == image.KIND
           and config['build_inputs']['schema'] == image.BUILD_CONFIG_SCHEMA,
           'explicit independent2699 baseline and full three-build input configuration')
    roots = config['build_inputs']['outer_reports']
    u.need(set(roots) == {'2699', '2678', '2671'}, 'exact current and both fully checked prior builds')
    outer_paths = {key: Path(value).resolve(strict=True) for key, value in roots.items()}
    outer_path = Path(outer_path).resolve(strict=True)
    u.need(outer_path == outer_paths['2699'] and outer_path.parent / 'native' == Path(config['build_directory']).resolve(strict=True),
           'the explicit original-worker image belongs to the actual2699 outer build')
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = u.read(path, expected if isinstance(expected, str) else None)
        pin = u.identity(raw)
        if isinstance(expected, dict):
            u.need(pin == {k: expected[k] for k in ('bytes', 'sha256')}, 'entire declared input: ' + str(path))
        u.need(inputs.setdefault(str(path), pin) == pin, 'whole input unchanged during build admission')
        return raw

    capture(config_path)
    for path, pin in config['producers'].items(): capture(path, pin)
    producer = capture(image.BINDER_PATH, image.BINDER_SHA)
    spec = importlib.util.spec_from_file_location('original35_common2699_unmodified_nested_binder', image.BINDER_PATH)
    binder = importlib.util.module_from_spec(spec)
    exec(compile(producer, str(image.BINDER_PATH), 'exec', dont_inherit=True, optimize=0), binder.__dict__)
    for path in binder.source_paths(): capture(path)
    trees, reports, before = {}, {}, {}

    def declared(value):
        if isinstance(value, dict):
            if {'path', 'bytes', 'sha256'} <= value.keys():
                path = Path(value['path'])
                u.need(path.is_absolute(), 'declared build artifact has an absolute original path')
                capture(path, value)
            for name, item in value.items():
                if isinstance(name, str) and name.startswith('/') and isinstance(item, dict) and {'bytes', 'sha256'} <= item.keys():
                    capture(name, item)
                declared(item)
        elif isinstance(value, list):
            for item in value: declared(item)

    for label, path in outer_paths.items():
        root = path.parent
        files = sorted((p for p in root.rglob('*') if p.is_file()), key=lambda p: str(p.relative_to(root)))
        u.need(files and all(not p.is_symlink() for p in files), 'complete ordinary immutable build tree')
        trees[str(root)] = [str(p.relative_to(root)) for p in files]
        for p in files: capture(p)
        raw = capture(path)
        top = json.loads(raw)
        reports[label] = top
        before[label] = raw
        declared(top)
        declared(json.loads(capture(root / 'source-admission.json')))
        declared(json.loads(capture(root / 'native/build.json')))
    donor = Path(config['build_inputs']['donor_parent_source']).resolve(strict=True)
    capture(donor, image.DONOR_SOURCE)
    actual = reports['2699']
    proof = binder.bind(
        Path(actual['native_build']['path']), Path(actual['native']['path']), image.SOURCE,
        Path(actual['parent']['path']), donor,
        Path(reports['2678']['native_build']['path']), Path(reports['2671']['native_build']['path']))
    # Keep the entire nested return object and every declared identity; no field projection.
    declared(proof)
    profile_module = image.install(config_path)
    profile = profile_module.Profile(config_path)
    source = capture(Path(actual['source']['path']), image.SOURCE)
    restored, inverse = profile.restore_800(source, capture)
    u.need(u.sha(restored) == profile_module.ANCESTOR, 'all800 complete historical source bytes restored')
    body, derivation = image.derive()
    for path in image.producer_paths(): capture(path)
    capture(HERE / 'build_recheck.py')
    for path, pin in tuple(inputs.items()): capture(path, pin)
    for label, path in outer_paths.items():
        u.need(capture(path) == before[label], 'entire original outer report unchanged')
        root = path.parent
        u.need(sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()) == trees[str(root)],
               'no file added or removed from any complete build tree')
    u.need(capture(config_path) == config_raw, 'entire original build input configuration unchanged')
    result = dict(schema=image.RECHECK_SCHEMA, status=image.RECHECK_STATUS,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, functions=image.FUNCTIONS, units=image.UNITS,
        candidate_outer_report=str(outer_path), build_input_configuration=dict(path=str(config_path), **u.identity(config_raw)),
        complete_original2699_admission=proof, complete_original800_source_inverse=inverse,
        original_profile_whole_source_inverse=derivation, derived_profile=u.identity(body),
        complete_build_file_censuses=trees, complete_files_rechecked=len(inputs), inputs=inputs,
        all_inputs_unchanged=True, native_executed=False, Torch_executed=False,
        historical_paired_build_qualification_inherited=False, numerical_qualification_transferred=False,
        all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
    image.validate(result, outer_path, capture)
    u.need(len(inputs) == result['complete_files_rechecked'], 'validation introduces no uncaptured dependency')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('binding-config', 'build-report', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--native-sha256', required=True)
    args = parser.parse_args()
    u.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'isolated full original assertions without bytecode writes')
    u.need(args.source_sha256 == image.SOURCE and args.native_sha256 == image.IMAGE, 'exact current source and executable')
    result = recheck(args.binding_config, args.build_report)
    with args.output.open('xb') as f: f.write(image.json_bytes(result))
    print(json.dumps({k: result[k] for k in ('status', 'functions', 'units', 'complete_files_rechecked')}))
    return 0


if __name__ == '__main__': raise SystemExit(main())
