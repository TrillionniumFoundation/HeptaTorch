#!/usr/bin/env python3
"""Freeze both standard-client capture domains before the joint source gate."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
PREFIX = 'tools/current_runtime/successor_admission/'
EXTRA = 'tools/current_runtime/successor_image16_v1/'
BASE = '95d30e620bec867522fa4bbe9804a3baaa98fa56f81cf46e4c6001d80607385b'
HELPERS = {
    'joint_capture_domains.py': '75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a',
    'joint_standard_process_sources.py': '1e55729d057cc666f14c99a0301ac856801bd50f7414bbc2960b5bb183c5a785',
    'full35_standard_process_sources.py': '7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666',
    'full35_standard_process_identity.py': '2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb',
    'resource_process_identity.py': 'e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b',
}


def need(value, message):
    if not value:
        raise ValueError('joint standard capture preparation: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def load(path, expected, name):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, 'complete producer source identity')
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def source_paths():
    return [Path(__file__).resolve(), HERE / 'prepare_f64_process_identity.py',
            *(HERE / name for name in HELPERS)]


def plan(candidate, policy_path, policy_sha256, config_raw, records_raw, profile_raw, inventory_raw, originals, rewrite):
    """Compute exact complete bytes; no subprocess or numerical evaluation."""
    candidate = Path(candidate).absolute()
    base = load(HERE / 'prepare_f64_process_identity.py', BASE, 'joint_original_preparation_utilities')
    config, records, profile, inventory = map(base.strict_json,
        (config_raw, records_raw, profile_raw, inventory_raw))
    need(sha(records_raw) == config['derivations_sha256']
         and sha(profile_raw) == config['actual_profile_sha256']
         and sha(inventory_raw) == base.INVENTORY,
         'whole predecessor ledger, actual profile and original205 inventory')
    need(config['all33_source_gates_executed'] is False
         and config['independently_required_family_observation'] == 'PENDING'
         and config['native_execution_performed_by_preparation'] is False,
         'the new joint source and execution gates remain open')
    adapter = load(candidate / EXTRA / 'joint_standard_process_sources.py',
                   HELPERS['joint_standard_process_sources.py'], 'joint_actual_standard_source_adapter')
    old_adapter = load(candidate / EXTRA / 'full35_standard_process_sources.py',
                       HELPERS['full35_standard_process_sources.py'], 'joint_original_standard_source_targets')
    need(set(originals) == set(old_adapter.TARGETS), 'all three actual original standard launchers')
    changed, proofs = {}, {}
    for relative, raw in originals.items():
        expected = inventory['original_files'][relative]
        previous = records['files'].get(relative)
        if previous is None:
            need(sha(raw) == expected, 'entire unchanged original launcher')
            previous = dict(original_sha256=expected, derived_sha256=expected, stages=[])
        need(previous['derived_sha256'] == sha(raw) and previous['original_sha256'] == expected,
             'same entire previously registered original source subject')
        old = raw
        for stage in reversed(previous['stages']):
            old = adapter.inverse_stage(old, stage)
        need(sha(old) == expected, 'every earlier complete source inverse remains intact')
        actual, proof = adapter.derive(raw, relative, rewrite, profile=profile,
            identity_path=candidate / EXTRA / 'full35_standard_process_identity.py',
            policy_path=policy_path, policy_sha256=policy_sha256)
        need(adapter.inverse_stage(actual, proof) == raw, 'one exact additional complete source stage')
        changed[relative], proofs[relative] = actual, proof
        records['files'][relative] = dict(previous, derived_sha256=sha(actual),
            stages=[*previous['stages'], proof])
    records_new = encoded(records)
    config['derivations_sha256'] = sha(records_new)
    for name, expected in HELPERS.items():
        relative = EXTRA + name
        need(relative not in config['helper_inputs'] or config['helper_inputs'][relative] == expected,
             'no unrelated existing whole helper replaced')
        config['helper_inputs'][relative] = expected
    policy_relative = Path(policy_path).relative_to(candidate).as_posix()
    need(policy_relative == EXTRA + 'joint-capture-policy.json'
         and policy_relative not in config['helper_inputs'], 'one newly frozen full policy')
    config['helper_inputs'][policy_relative] = policy_sha256
    original_config, original_records = base.strict_json(config_raw), base.strict_json(records_raw)
    reduced = base.strict_json(encoded(config))
    reduced['derivations_sha256'] = original_config['derivations_sha256']
    reduced['helper_inputs'] = original_config['helper_inputs']
    need(encoded(reduced) == encoded(original_config), 'every other complete configuration field unchanged')
    reduced = base.strict_json(records_new)
    for relative in originals:
        if relative in original_records['files']:
            reduced['files'][relative] = original_records['files'][relative]
        else:
            del reduced['files'][relative]
    need(encoded(reduced) == encoded(original_records), 'all other complete source derivations unchanged')
    changed[PREFIX + 'run-config.json'] = encoded(config)
    changed[PREFIX + 'derivations.json'] = records_new
    proof = dict(schema='heptatorch.full35.joint-standard-source-plan.v1',
        status='PASS_THREE_COMPLETE_STANDARD_SOURCE_PLANS_ONLY',
        sources=proofs, policy_path=str(policy_path), policy_sha256=policy_sha256,
        previous_config_sha256=sha(config_raw), actual_config_sha256=sha(changed[PREFIX+'run-config.json']),
        previous_derivations_sha256=sha(records_raw), actual_derivations_sha256=sha(records_new),
        previous_derived_files=len(original_records['files']), actual_derived_files=len(records['files']),
        original_groups=35, original_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        native_executed=False, Torch_executed=False, numerical_assertions_modified=False,
        prior_source_gate_transferred=False, new_complete_source33_required=True,
        same_new_gate_for_F64_and_all35_required=True, original35_qualified=False)
    return changed, proof


def prepare(candidate, output, *, expected_config_sha256, f64_transport, f64_capture, full35_transport, full35_capture):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated original Python3.12 predicates')
    base = load(HERE / 'prepare_f64_process_identity.py', BASE, 'joint_original_preparation_physical_reader')
    candidate = Path(candidate).absolute()
    need(candidate.resolve(strict=True) == candidate and candidate.is_dir(), 'actual complete working candidate')
    output = Path(output).absolute()
    need(output.resolve() == output and not output.exists()
         and not output.is_relative_to(candidate) and not candidate.is_relative_to(output),
         'one separate new source evidence directory')
    domains = load(HERE / 'joint_capture_domains.py', HELPERS['joint_capture_domains.py'], 'joint_policy_writer')
    policy = domains.make_policy(candidate, f64_transport=f64_transport, f64_capture=f64_capture,
                                  full35_transport=full35_transport, full35_capture=full35_capture)
    for row in policy['domains'].values():
        need(not Path(row['capture_root']).exists() and not Path(row['transport_root']).exists(),
             'all execution and observation roots are new before the joint gate')
    before = base.census(candidate)
    need(len(before) == 3483, 'the complete fixed materializer candidate before any launcher mutation')
    config_raw, _ = base.physical(candidate / PREFIX / 'run-config.json', expected_config_sha256)
    config = base.strict_json(config_raw)
    need(config['full_original35_execution_inputs_complete'] is True
         and config['full_validation2829_materialized'] is True,
         'complete physical input materialization precedes this source-only mutation')
    proof_reference = config['full35_execution_input_preparation']
    base.physical(Path(proof_reference['proof']), proof_reference['sha256'])
    output.mkdir(parents=True)
    added, producers = [], {}
    for path in source_paths():
        raw, row = base.physical(path, BASE if path.name == 'prepare_f64_process_identity.py' else HELPERS.get(path.name))
        base.save(output / 'producer' / path.name, raw, row['mode'])
        producers[path.name] = row
    for name, expected in HELPERS.items():
        raw, row = base.physical(HERE / name, expected)
        target = candidate / EXTRA / name
        if target.exists():
            need(base.physical(target, expected)[0] == raw, 'existing identical full helper')
        else:
            base.save(target, raw, row['mode'])
            added.append(EXTRA + name)
    policy_raw = encoded(policy)
    policy_path = candidate / EXTRA / 'joint-capture-policy.json'
    base.save(policy_path, policy_raw)
    added.append(EXTRA + 'joint-capture-policy.json')
    selected = {relative: base.physical(candidate / relative)[0] for relative in (
        'tests/half_logical/native.py', 'tests/logical_reductions/native.py', 'tests/public_f64_logical/native.py')}
    records_raw = base.physical(candidate / PREFIX / 'derivations.json', config['derivations_sha256'])[0]
    profile_raw = base.physical(candidate / PREFIX / 'actual-profile.json', config['actual_profile_sha256'])[0]
    inventory_raw = base.physical(candidate / PREFIX / 'original-inputs.json', base.INVENTORY)[0]
    rewrite_path = candidate / 'tools/current_runtime/canonical972_admission/metadata/rewrite.py'
    rewrite = load(rewrite_path, base.REWRITE, 'joint_frozen_complete_source_rewrite')
    changed, proof = plan(candidate, policy_path, sha(policy_raw), config_raw, records_raw,
                          profile_raw, inventory_raw, selected, rewrite)
    for relative, raw in changed.items():
        path = candidate / relative
        previous, row = base.physical(path, before[relative]['sha256'])
        base.save(output / 'before' / relative, previous, row['mode'])
        path.unlink()
        base.save(path, raw, row['mode'])
        base.save(output / 'after' / relative, raw, row['mode'])
    after = base.census(candidate)
    expected = dict(before)
    for relative, raw in changed.items():
        expected[relative] = dict(bytes=len(raw), sha256=sha(raw), mode=before[relative]['mode'])
    for relative in added:
        _, row = base.physical(candidate / relative)
        expected[relative] = {key: row[key] for key in ('bytes', 'sha256', 'mode')}
    need(encoded(after) == encoded(expected), 'every full candidate byte and mode is accounted for')
    adapter = load(candidate / EXTRA / 'joint_standard_process_sources.py',
                   HELPERS['joint_standard_process_sources.py'], 'joint_source_full_readback')
    readback = adapter.verify_sources(candidate, lambda path, expected=None: base.physical(path, expected)[0])
    for name, row in producers.items():
        base.physical(Path(row['path']), row['sha256'])
    result = dict(status='PREPARED_THREE_JOINT_STANDARD_SOURCES_ONLY', candidate=str(candidate),
        before=before, after=after, added=added, changed=sorted(changed), policy=policy,
        source_plan=proof, complete_source_readback=readback, producers=producers,
        source33_executed=False, F64_executed=False, native_executed=False, Torch_executed=False,
        old_source_gate_transferred=False, original35_qualified=False)
    base.save(output / 'report.json', encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-config-sha256', required=True)
    for name in ('f64-transport', 'f64-capture', 'full35-transport', 'full35-capture'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.candidate, args.output, expected_config_sha256=args.expected_config_sha256,
        f64_transport=args.f64_transport, f64_capture=args.f64_capture,
        full35_transport=args.full35_transport, full35_capture=args.full35_capture)
    print(json.dumps({key: result[key] for key in ('status', 'changed', 'added', 'original35_qualified')}), flush=True)


if __name__ == '__main__':
    main()
