#!/usr/bin/env python3
"""Compose the corrected N-D math with the complete shared core; preserve all donor source gates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11610531, sha256='44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15')
PRIOR = dict(bytes=11813908, sha256='a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5')
SOURCE = dict(bytes=11825347, sha256='35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06')
ND_PARENT = dict(bytes=11667462, sha256='1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682')
ND_SOURCE = dict(bytes=11678901, sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
CORE_MANIFEST = dict(bytes=8325, sha256='a4310efb517c0fec2f41fe2a6ec2fce11dcc306109e44b4fe29aabf19e344358')
ND_LOCK = dict(bytes=3211, sha256='498fc9fbf00b35b6ecfa21e84d34384ea5248c91834c537ddd7d1fa67591a58d')
WRAPPED = {'softmax_group', 'softmax_forward_group', 'back_softmax_group'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         'ordinary complete source: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'stable complete source: ' + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def source_inputs():
    lock_raw = read(HERE / 'source-lock.json')
    lock = json.loads(lock_raw)
    core_manifest_raw = read(HERE / 'basis-core3670/native-source-manifest.json')
    nd_lock_raw = read(HERE / 'basis-nd3618/source-lock.json')
    need(pin(core_manifest_raw) == CORE_MANIFEST and pin(nd_lock_raw) == ND_LOCK,
         'entire original53-source and N-D22-source manifests')
    core_manifest = json.loads(core_manifest_raw)
    nd_lock = json.loads(nd_lock_raw)
    core_files = set(core_manifest['files']) | {'native-source-manifest.json'}
    nd_files = set(nd_lock['files']) | {'source-lock.json'}
    need(len(core_files) == 53 and len(nd_files) == 22, 'complete immutable donor populations')
    expected = {'basis-core3670/' + n for n in core_files} | {'basis-nd3618/' + n for n in nd_files}
    expected |= {'compose.py', 'composition.json'}
    need(lock['schema'] == 'heptatorch.combined-core3675.complete-source-lock.v4' and
         set(lock['files']) == expected, 'complete new composition source population')
    result = {'source-lock.json': lock_raw}
    for name in sorted(expected):
        raw = read(HERE / name)
        need(pin(raw) == lock['files'][name], 'whole frozen source: ' + name)
        result[name] = raw
    for name, want in core_manifest['files'].items():
        need(pin(result['basis-core3670/' + name]) == want, 'all original53 source identities')
    for name, want in nd_lock['files'].items():
        need(pin(result['basis-nd3618/' + name]) == want, 'all original22 N-D source identities')
    return result


def compose(parent):
    inputs = source_inputs()
    raw = read(parent)
    need(pin(raw) == PARENT, 'complete Saved3595 parent')
    original = module(HERE / 'basis-core3670/compose.py', 'core3675_complete_original_core')
    prior, prior_proof = original.compose(parent)
    need(pin(prior) == PRIOR and prior_proof['source'] == PRIOR and prior_proof['functions'] == 3670 and
         prior_proof['all_inputs_unchanged'] and len(prior_proof['all_eight_whole_source_inverses']) == 8 and
         all(row['complete_byte_inverse'] for row in prior_proof['all_eight_whole_source_inverses']),
         'actual complete original six-stage composer and all eight byte inverses')
    C = original.module('basis-call-checker.py')
    S = original.module('basis-source-checker.py')
    A = original.module('basis-ssa-slot-checker.py')
    B = original.module('basis-dense-builder.py')
    old = C.functions(prior.decode())
    base = C.functions(raw.decode())
    record = json.loads(inputs['composition.json'])
    need(record['source'] == SOURCE and record['previous_core'] == PRIOR and record['parent'] == PARENT and
         record['ND_parent'] == ND_PARENT and record['ND_successor'] == ND_SOURCE and
         record['functions'] == 3675 and set(record['replaced_functions']) == WRAPPED and
         len(record['added_functions']) == 5 and record['MSE_included'] is False,
         'frozen complete new composition identity and scope')

    # Reconstruct each complete stage with the unchanged original data and ordering.
    original_inputs = original.source_inputs()
    sources = {'saved3595': raw}
    for name, parent_name, size, digest, count, changed, added_count in original.STAGES:
        before = sources[parent_name]
        functions = C.functions(before.decode())
        replacements = C.functions(original_inputs['components/' + name + '/replace.hepta'].decode())
        additions_raw = original_inputs['components/' + name + '/add.hepta']
        additions = C.functions(additions_raw.decode()) if additions_raw else {}
        need(set(replacements) == changed and len(additions) == added_count, 'complete original stage function set')
        text = before.decode()
        for function, body in replacements.items():
            need(text.count(functions[function]) == 1, 'one complete original stage predecessor')
            text = text.replace(functions[function], body, 1)
        text += ''.join(additions.values())
        stage = text.encode()
        need(pin(stage) == dict(bytes=size, sha256=digest) and len(C.functions(text)) == count,
             'entire original stage source reconstructed: ' + name)
        sources[name] = stage
    need(pin(sources['nd']) == ND_PARENT, 'entire exact N-D3613 producer input')
    previous = raw.decode()
    for stage_name in ('nan', 'l1', 'adagrad', 'cumsum'):
        prefix = 'prior-core3646/l1/' if stage_name == 'l1' else 'components/' + stage_name + '/'
        replacements = C.functions(original_inputs[prefix + 'replace.hepta'].decode())
        suffix = original_inputs[prefix + 'add.hepta'].decode()
        for function, body in replacements.items():
            need(previous.count(base[function]) == 1, 'whole previous3646 predecessor')
            previous = previous.replace(base[function], body, 1)
        previous += suffix
    need(pin(previous.encode()) == original.PRIOR_CORE, 'entire previous3646 source')
    sources['prior_core3646'] = previous.encode()
    sources['prior_core3670'] = prior

    # Run the complete frozen N-D producer, its nineteen inherited controls, and
    # all sixteen new controls; every donor byte remains independently pinned.
    nd = module(HERE / 'basis-nd3618/compose.py', 'core3675_complete_ND_source')
    nd_inputs = nd.source_inputs()
    donor, donor_proof, donor_functions = nd.generate(sources['nd'])
    donor_controls = nd.negative_controls(sources['nd'], donor, donor_functions)
    need(pin(donor) == ND_SOURCE and donor_proof['whole_parent_inverse'] and
         len(donor_proof['complete_original_ND_negative_controls']) == 19 and len(donor_controls) == 16 and
         all(c['status'] == 'REJECTED' for c in donor_controls) and
         all(c['status'] == 'REJECTED' for c in donor_proof['complete_original_ND_negative_controls']),
         'complete corrected N-D donor and all original source controls actually executed')
    sources['nd_logmath3618'] = donor
    nd_old = C.functions(sources['nd'].decode())
    replaced = [n for n in nd_old if nd_old[n] != donor_functions[n]]
    added = [n for n in donor_functions if n not in nd_old]
    need(replaced == record['replaced_functions'] and added == record['added_functions'] and
         set(replaced) == WRAPPED and len(added) == 5 and not set(added).intersection(old),
         'only three complete arithmetic replacements and five fresh helpers')
    text = prior.decode()
    for name in replaced:
        need(old[name] == nd_old[name] and text.count(old[name]) == 1,
             'entire shared-core predecessor equals the donor predecessor')
        need(pin(old[name].encode()) == record['function_pairs'][name]['original'] and
             pin(donor_functions[name].encode()) == record['function_pairs'][name]['successor'],
             'both whole arithmetic function identities')
        text = text.replace(old[name], donor_functions[name], 1)
    for name in added:
        need(pin(donor_functions[name].encode()) == record['complete_added_functions'][name],
             'complete generated helper identity')
        text += donor_functions[name]
    candidate = text.encode()
    current = C.functions(text)
    need(pin(candidate) == SOURCE and len(current) == 3675 and set(current) == set(old) | set(added),
         'whole exact3675 aggregate and unique function population')
    need(all(current[n] == body for n, body in old.items() if n not in WRAPPED),
         'all3667 other complete prior functions unchanged')

    # Directly recover each complete ancestor, including the corrected standalone
    # donor, from the final source. These are actual whole-byte reversals.
    inverses = []
    for target, expected in sources.items():
        functions = C.functions(expected.decode())
        removed = [n for n in current if n not in functions]
        changed = [n for n in functions if functions[n] != current[n]]
        recovered = text
        for name in reversed(removed):
            need(recovered.count(current[name]) == 1, 'one entire extra function for direct inverse')
            recovered = recovered.replace(current[name], '', 1)
        for name in reversed(changed):
            need(recovered.count(current[name]) == 1, 'one entire changed function for direct inverse')
            recovered = recovered.replace(current[name], functions[name], 1)
        need(recovered.encode() == expected, 'every original byte recovered for ' + target)
        inverses.append(dict(name=target, source=pin(expected), functions=len(functions),
                             removed_functions=removed, restored_functions=changed,
                             complete_byte_inverse=True))
    need(len(inverses) == 10, 'all ten complete source inverses')
    dense = B.parse_source(candidate)
    need(dense['functions'] == 3675 and {n: body.decode() for n, body in dense['definitions'].items()} == current,
         'original dense parser consumes every final byte')
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, 'original SSA ceiling: ' + name)
        highest = max(highest, slot)
    calls = C.check_calls(base, current)
    controls = []

    def rejects(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status='REJECTED', error=str(error)))
        else:
            raise ValueError('corrupt final source admitted: ' + name)

    rejects('duplicate_final_ND_math_helper', lambda: B.parse_source(candidate + current[added[0]].encode()))
    missing = dict(current)
    del missing['classndlog3613_forward']
    rejects('missing_final_ND_forward_helper', lambda: C.check_calls(base, missing))
    wrong = dict(current)
    function = 'classndlog3613_backward_exp'
    match = re.search(r'call\(([^\n()]*)\) \{"function":"native_softmax_exact_exp"\}', wrong[function])
    need(match is not None and len(match.group(1).split(',')) == 2, 'actual complete ABI control target')
    wrong[function] = wrong[function].replace(match.group(0),
        'call(' + match.group(1).split(',')[0] + ') {"function":"native_softmax_exact_exp"}', 1)
    rejects('wrong_final_ND_exp_call_ABI', lambda: C.check_calls(base, wrong))
    need(len(controls) == 3 and all(c['status'] == 'REJECTED' for c in controls), 'all final integration controls')
    for name, before in inputs.items():
        need(read(HERE / name) == before, 'every whole composition input unchanged: ' + name)
    for name, before in nd_inputs.items():
        need(nd.read(nd.HERE / name) == before, 'every frozen N-D input unchanged')
    need(read(parent) == raw, 'whole Saved3595 parent unchanged')
    changed_from_base = sorted(n for n in base if base[n] != current[n])
    added_from_base = [n for n in current if n not in base]
    need(len(changed_from_base) == 17 and len(added_from_base) == 80, 'complete Saved3595 change population')
    report = dict(schema='heptatorch.combined-core3675.source.v4', status='PASS_COMPLETE_CORE3675_SOURCE_ONLY',
        parent=PARENT, previous_core=PRIOR, source=SOURCE, functions=3675,
        replaced_functions=changed_from_base, added_functions=added_from_base, unchanged_parent_functions=3578,
        new_replaced_functions=replaced, new_added_functions=added, unchanged_previous_core_functions=3667,
        whole_parent_byte_inverse=True, all_ten_whole_source_inverses=inverses,
        complete_original_core_source_proof=prior_proof, complete_corrected_ND_source_proof=donor_proof,
        complete_corrected_ND_negative_controls=donor_controls, negative_controls=controls,
        complete_original_core_composer_executed=True, complete_corrected_ND_composer_executed=True,
        original_five_core_controls_reexecuted=True, original_nineteen_ND_controls_reexecuted=True,
        all_sixteen_new_ND_controls_reexecuted=True, complete_donor_source_inputs_retained=75,
        unchanged_original_RMSprop_math_functions=16, whole_Adagrad_component_bodies_unchanged=True,
        whole_cumsum_component_bodies_unchanged=True, both_NaN_corrections_unchanged=True,
        all_eighteen_ND_predecessor_functions_unchanged=True,
        all_eight_frozen_builders_unchanged=True,
        complete_call_ABI_and_DAG=calls, dense_envelope={k: dense[k] for k in ('functions', 'blocks', 'instructions')},
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        inputs={n: pin(b) for n, b in sorted(inputs.items())}, all_inputs_unchanged=True,
        source_inputs_only=True, native_compilation_executed=False, fixed_torch_reference_executed=False,
        numerical_qualification_transferred=False, MSE_included=False,
        original_link_and_ND_numerical_failures_retained=True, full_PyTorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'invoke Python -I -S -B')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    target = args.output / 'aggregate.hepta'
    target.write_bytes(candidate)
    proof = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    (args.output / 'source-admission.json').write_bytes(proof)
    need(read(target) == candidate and read(args.output / 'source-admission.json') == proof,
         'whole new source and proof readback')
    print(json.dumps(dict(status=report['status'], source=SOURCE, functions=3675,
                         complete_source_inverses=10, source_proof=pin(proof))), flush=True)


if __name__ == '__main__':
    main()
