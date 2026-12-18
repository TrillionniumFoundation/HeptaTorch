"""Select a fixed ELF from two metadata fixtures; never admit or run cold builds."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

def module(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        assert hashlib.sha256(raw).hexdigest() == expected
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    assert path.read_bytes() == raw
    return value

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
    package = args.package.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=False)
    P = module(package / 'basis-prior-profile.py', 'entry_source_interpreter_original_inputs',
               '1bd1f847ea24d4700155831aa54fbd1ea7191c2710697e31202741614464f560')
    I = module(package / 'source_interpreter.py', 'entry_source_interpreter_under_test')
    shared = P.Inputs()
    for path in (Path(__file__).resolve(), package / 'basis-prior-profile.py', package / 'source_interpreter.py'):
        shared.bind(path)
    executable = Path(sys.executable).resolve(strict=True)
    entire_elf = shared.bind(executable, I.PYTHON_SHA256)
    assert len(entire_elf) == I.PYTHON_BYTES
    private = args.output / 'complete-identical-python-ELF'
    private.write_bytes(entire_elf)
    private.chmod(0o755)
    shared.bind(private, I.PYTHON_SHA256)
    def record(path):
        value = P.Inputs()
        value.bind(path, I.PYTHON_SHA256)
        return dict(path=str(path), **value.records[str(path)])
    fixed_record = record(private)
    caller_record = record(executable)
    source = dict(bytes=11582524, sha256='bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8')
    profile = 'SOURCE_INTERPRETER_METADATA_CONTROL_ONLY_NO_COLD_BUILD'
    base = dict(source=source, profile=profile, python_argv0=str(private), python_executable=fixed_record)
    cases = []
    def run(name, mutate=None, *, duplicate=False, same_directory=False, missing=False, accepted=False):
        directory = args.output / name
        left, right = directory / 'first', directory / 'second'
        for root in (left, right):
            (root / 'provenance').mkdir(parents=True)
        values = [copy.deepcopy(base), copy.deepcopy(base)]
        if mutate:
            mutate(values)
        for root, value in zip((left, right), values, strict=True):
            raw = P.encoded(value)
            if duplicate and root == right:
                raw = raw.rstrip()[:-1] + b', "profile": "duplicate"}\n'
            if missing and root == right:
                continue
            (root / 'provenance/plan.json').write_bytes(raw)
        inputs = P.Inputs()
        try:
            selected, proof = I.select(inputs, left, left if same_directory else right,
                                       source=source, cold_profile=profile, parse=P.parse)
        except (ValueError, KeyError, FileNotFoundError) as error:
            assert not accepted, (name, str(error))
            result = dict(name=name, accepted=False, exception=type(error).__name__, message=str(error))
        else:
            assert accepted, ('refusal was accepted', name)
            assert selected == str(private) and selected != str(executable)
            assert proof['caller_interpreter_used_as_source_identity'] is False
            assert proof['cold_builds_admitted'] is False
            result = dict(name=name, accepted=True, selected=selected, actual_caller_executable=str(executable), proof=proof)
        inputs.recheck()
        result['whole_fixture_input_records'] = inputs.records
        result['metadata_fixtures_only'] = True
        result['ELF_executed'] = result['native_executed'] = result['Torch_executed'] = False
        (directory / 'result.json').write_bytes(P.encoded(result))
        cases.append(result)
    run('same-whole-record-selects-original-path-not-caller', accepted=True)
    run('different-source', lambda v: v[1]['source'].update(sha256='0' * 64))
    run('different-cold-profile', lambda v: v[1].update(profile='wrong'))
    run('wrong-entire-ELF-hash', lambda v: v[0]['python_executable'].update(sha256='0' * 64))
    run('wrong-entire-ELF-size', lambda v: v[0]['python_executable'].update(bytes=I.PYTHON_BYTES - 1))
    run('boolean-ELF-size', lambda v: v[0]['python_executable'].update(bytes=True))
    run('missing-original-physical-identity', lambda v: v[0]['python_executable'].pop('physical_identity'))
    run('changed-original-inode', lambda v: v[0]['python_executable']['physical_identity'].update(st_ino=fixed_record['physical_identity']['st_ino'] + 1))
    run('changed-original-mode', lambda v: v[0]['python_executable'].update(mode=0o700))
    run('nonexecutable-original-mode', lambda v: v[0]['python_executable'].update(mode=0o644))
    run('relative-original-argv0', lambda v: v[0].update(python_argv0='python3.12'))
    run('disagreeing-original-path-and-record', lambda v: v[0]['python_executable'].update(path=str(executable)))
    run('two-different-paths-even-with-identical-ELF-bytes', lambda v: v[1].update(python_argv0=str(executable), python_executable=caller_record))
    alias = args.output / 'python-symlink-alias'
    alias.symlink_to(private)
    def alias_record(values):
        values[0]['python_argv0'] = str(alias)
        values[0]['python_executable']['path'] = str(alias)
    run('symlink-original-argv0', alias_record)
    run('same-cold-directory', same_directory=True)
    run('duplicate-plan-JSON-key', duplicate=True)
    run('missing-original-plan', missing=True)
    shared.recheck()
    assert len(cases) == 17 and sum(c['accepted'] for c in cases) == 1
    report = dict(schema='heptatorch.entry3485.source-interpreter-controls.v1',
        status='PASS_ONE_SELECTOR_METADATA_ACCEPTANCE_AND_16_REFUSALS_ONLY',
        accepted=1, rejected=16, cases=cases, complete_shared_input_records=shared.records,
        complete_shared_inputs_unchanged=True, entire_fixed_ELF_compared=True,
        caller_path_distinct_from_selected_source_path=True, original_profile_inputs_unchanged=True,
        metadata_fixtures_are_not_actual_cold_plans=True, ELF_executed=False,
        native_executed=False, Torch_executed=False, actual_two_cold_admitted=False,
        original35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
    raw = P.encoded(report)
    (args.output / 'report.json').write_bytes(raw)
    print(json.dumps(dict(status=report['status'], accepted=1, rejected=16,
                         report_bytes=len(raw), report_sha256=hashlib.sha256(raw).hexdigest()), sort_keys=True))

if __name__ == '__main__':
    main()
