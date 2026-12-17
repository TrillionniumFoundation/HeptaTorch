#!/usr/bin/env python3
"""Read-only independent source review; this never launches a native image or Torch."""
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path

FN = re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(rb'"function"\s*:\s*"([^"]+)"')
PUBLIC = ['leaflayout2849_geometry', 'leaflayout2849_plan', 'leaflayout2849_decode']
HELPERS = ['pentaleaf2904_unique', 'pentaleaf2904_geometry', 'pentaleaf2904_axis',
           'pentaleaf2904_plan', 'pentaleaf2904_decode']
EXPECTED = {
    'parent': (9536677, '07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6'),
    'source': (9621655, 'd902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'),
    'generate.py': (22081, 'b1fb48d52d82136f4998a3fbc224b785f10ec352f1aec50f66e8581340d50c6b'),
    'kernels.hepta': (84954, 'd215d9ccbcadbb23adc6b9d45312716d9a2225349247ea360daae5b4297cf868'),
    'compose.py': (14915, 'cd343623b284d92a866165923cdc4e3702f493a64a443e61a30d39caece06a77'),
}


def need(value, label):
    if not value:
        raise ValueError(label)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def functions(raw, expected):
    matches = list(FN.finditer(raw))
    result = {m[1].decode('ascii'): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)) == expected,
         'complete unique function population')
    return result


def rename(raw, old, new):
    before = ('fn ' + old + '(').encode('ascii')
    need(raw.startswith(before) and raw.count(before) == 1, 'whole declaration rename')
    return ('fn ' + new + '(').encode('ascii') + raw[len(before):]


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--parent', required=True, type=Path)
    p.add_argument('--producer', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    paths = {'source': a.source, 'parent': a.parent}
    paths.update({name: a.producer / name for name in ['generate.py', 'kernels.hepta', 'compose.py']})
    before = {name: path.read_bytes() for name, path in paths.items()}
    for name, raw in before.items():
        need((len(raw), hashlib.sha256(raw).hexdigest()) == EXPECTED[name], 'complete fixed input ' + name)
    old, new = functions(before['parent'], 2904), functions(before['source'], 2912)
    aliases = {name: 'pentaleaf2904_previous_' + name.removeprefix('leaflayout2849_') for name in PUBLIC}
    added = HELPERS + list(aliases.values())
    need(set(new) - set(old) == set(added), 'exact eight additions')
    need({name for name in old if old[name] != new[name]} == set(PUBLIC), 'only three changed original bodies')
    need(FN.sub(b'', before['source']) == FN.sub(b'', before['parent']), 'all nonfunction bytes unchanged')
    suffix = b''.join(new[name] for name in added)
    need(before['source'].endswith(suffix), 'entire explicit eight-function suffix')
    inverse = before['source'][:-len(suffix)]
    for name in reversed(PUBLIC):
        restored = rename(new[aliases[name]], aliases[name], name)
        need(restored == old[name], 'complete original alias ' + name)
        need(inverse.count(new[name]) == 1, 'unique inverse substitution ' + name)
        inverse = inverse.replace(new[name], restored, 1)
    need(inverse == before['parent'], 'entire fixed parent byte inverse')
    calls = {name: [x.decode('ascii') for x in CALL.findall(body)] for name, body in new.items()}
    def callers(target):
        return sorted(name for name, targets in calls.items() if target in targets)
    need(callers('pentaleaf2904_plan') == ['leaflayout2849_plan'], 'only new-plan caller')
    need(callers('leaflayout2849_plan') == ['leaflayout2849_tensor'], 'only public-plan internal caller')
    need(callers('leaflayout2849_scatter') == ['leaflayout2849_tensor'], 'only scatter caller')
    tensor = new['leaflayout2849_tensor']
    sequence = [b'"function":"leaflayout2849_admit"', b'"function":"leaflayout2849_allocate"',
                b'"function":"leaflayout2849_plan"', b'v17:u64 = const() {"value":80}',
                b'v18:u64 = call(plan_s,v17) {"function":"getw"}',
                b'"function":"multizero2831_stages"', b'"function":"leaflayout2849_scatter"',
                b'"function":"hold_release"']
    positions = [tensor.index(value) for value in sequence]
    need(positions == sorted(positions), 'whole old caller admit/allocate/save-Hold/stages/scatter/release order')
    plan = new['pentaleaf2904_plan']
    need(plan.count(b'"function":"alloc"') == 1 and plan.count(b'"function":"putw"') == 20,
         'single160-byte plan allocation and twenty stored words')
    after_allocate = plan[plan.index(b'block store('):]
    need(set(CALL.findall(after_allocate)) == {b'interleaf2876_gcd', b'putw', b'getw'},
         'no subsequent allocation or state-dependent axis read before returning plan')
    need(b'v318:u64 = const() {"value":160}' in plan, 'complete plan size')
    need(set(calls['pentaleaf2904_unique']) == {'interleaf2876_gcd', 'interleaf2876_inverse',
                                               'quadleaf2895_pair_collision'}, 'pure integer solver dependencies')
    forbidden = {'alloc', 'putw', 'put4', 'typed_store', 'memory_fill', 'hold_release', 'bump_version'}
    for name in HELPERS:
        if name != 'pentaleaf2904_plan':
            need(not (set(calls[name]) & forbidden), 'no direct write/allocation in ' + name)
    reviewed = sorted(set(PUBLIC + HELPERS + list(aliases.values()) + [
        'leaflayout2849_allocate', 'leaflayout2849_admit', 'leaflayout2849_dense',
        'leaflayout2849_tensor', 'leaflayout2849_scatter', 'leaflayout2849_gradient_valid',
        'alloc', 'hold_release', 'rankn_make_descriptor', 'rankn_i64_binary_strides',
        'interleaf2876_gcd', 'interleaf2876_inverse', 'quadleaf2895_pair_collision',
        'trileaf2885_pair_decode', 'multizero2831_stages']))
    protected = [name for name in reviewed if name in old and name not in PUBLIC]
    need(all(new[name] == old[name] for name in protected), 'entire caller/allocation/arithmetic protected bodies')
    for name, path in paths.items():
        need(path.read_bytes() == before[name], 'all complete inputs reread unchanged')
    a.output.mkdir(parents=True, exist_ok=False)
    evidence = {'functions': {name: {'pin': pin(new[name]), 'body': new[name].decode('ascii'),
                                    'callers': callers(name), 'calls': calls[name]} for name in reviewed}}
    evidence_raw = (json.dumps(evidence, sort_keys=True, indent=2) + '\n').encode('ascii')
    (a.output / 'complete-reviewed-functions.json.gz').write_bytes(gzip.compress(evidence_raw, mtime=0))
    report = {
        'schema': 'heptatorch.five-axis2912.independent-source-review.v1',
        'status': 'PASS_COMPLETE_SOURCE_INVERSE_AND_READ_ONLY_REVIEW_ONLY',
        'inputs': {name: dict(path=str(paths[name].resolve()), **pin(raw)) for name, raw in before.items()},
        'complete_parent_inverse': pin(inverse), 'functions': 2912, 'parent_functions': 2904,
        'changed_original_functions': PUBLIC, 'added_functions': added, 'unchanged_original_functions': 2901,
        'complete_original_aliases': aliases, 'all_nonfunction_bytes_unchanged': True,
        'reviewed_complete_function_count': len(reviewed), 'reviewed_functions': {n: pin(new[n]) for n in reviewed},
        'complete_reviewed_functions': pin(evidence_raw),
        'mathematical_review': {
            'sorting': 'All five extent/stride/output-weight triples move together; pair orientation moves both corresponding weights.',
            'packed_weights': 'Each active-axis target weight is in [1,count-1], count<=2^18; three18-bit fields fit below2^54 and two below2^36. No17-bit truncation.',
            'plane_bound': 'For sorted k<=l<=h<=min(m,n), (klh)^2<=(mn)^3; P^5<=count^3<=2^54, so P<2048. The2048 guard excludes no valid input under this count cap.',
            'difference_domain': 'Exactly one sign representative of every nonzero three-axis difference is enumerated; plane difference zero still goes to the pair collision solver.',
            'unsigned_arithmetic': 'The biased positive expression is below2*span<2^30. Compare before subtraction yields abs difference; pairSpan+absDifference<2^29. This is distinct from the biased-component bound.',
            'products': 'All five logical extents are division-guarded before multiplication. Loose pre-guard span<2^50; modular products<2^58; five weighted-coordinate sum<2^39.',
            'mod_inverse': 'Pair injectivity and orientation give m<=B with m>=2, so B>=2 before inverse. Decode checks g divisibility and the modular inverse identity.',
            'work_bound': 'At most2048 pair probes per decoded element; the declared full-count worst-case bound is536870912 probes. This source review does not claim a performance qualification.',
        },
        'internal_plan_provenance': {
            'sole_caller_chain': ['leaflayout2849_tensor', 'leaflayout2849_plan', 'pentaleaf2904_plan'],
            'output': 'The unchanged allocator copies exact leaf shape, preserves dense strides, otherwise builds canonical strides, creates a matching full descriptor and clears its entire typed storage.',
            'weight_validity': 'Output strides come from that unchanged matching descriptor; each active-axis stride is checked positive and strictly below the full output count before packing.',
            'lifetime': 'The plan allocates160bytes once, stores20words, makes no later allocation before returning. The unchanged caller immediately saves state[80] Hold before multizero stages may allocate, and releases that saved Hold on success.',
            'failure_boundary': 'Existing error paths rely on the original host shadow transaction rollback. This review does not establish an arbitrary corrupted private-plan validator or independently prove the host rollback implementation.',
            'zero_origin': 'The unchanged scatter zero-origin decode is an extra internal witness; it is not treated as sufficient validation of arbitrary memory.',
            'legacy': 'Old geometry/plan/decode bodies are complete aliases; all earlier markers including64/65/66/67 and old empty routes keep their original bodies.',
        },
        'native_executed_by_review': False, 'Torch_executed_by_review': False,
        'new_numerical_cases_executed_by_review': 0, 'arbitrary_memory_plan_safety_claimed': False,
        'host_shadow_rollback_independently_proved': False, 'runtime_qualified': False,
        'full_pytorch_rewrite_complete': False,
    }
    (a.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ['status', 'functions', 'unchanged_original_functions',
                                           'reviewed_complete_function_count', 'runtime_qualified']}))


if __name__ == '__main__':
    main()
