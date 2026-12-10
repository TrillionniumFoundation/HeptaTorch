#!/usr/bin/env python3
"""Complete supplemental seed-corpus admission and four real mutation refusals."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SUPPLEMENT = 'cf70e8c826ed67bd6c34c32c29aa456a3ca5ec42632f9e5fcc7596be7726bb93'


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, expected):
    path = HERE / (name + '.py')
    raw = path.read_bytes()
    need(sha(raw) == expected, 'whole source pin: ' + name)
    spec = importlib.util.spec_from_file_location('glu_extra_source_' + name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value


def verify(rows, cases, supplement):
    need(len(rows) == 432 and all(r['requires_grad'] == 1 for r in rows), 'all432 actual extra backward roles')
    need(cases.digest(rows) == supplement['additional_cases_sha256'], 'whole frozen ordered additional corpus')
    need(cases.digest(cases.cases() + rows) == supplement['combined_cases_sha256'], 'all original5914 unchanged as prefix')
    need([r['index'] for r in rows] == list(range(5914, 6346)), 'unique appended case indices')
    need({r['seed_layout'] for r in rows} == {'zero-stride-seed', 'noncontiguous-offset-seed', 'last-axis-broadcast-seed'},
         'all three required seed layout roles')


def main(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize, 'pure isolated source control process')
    raw = (HERE / 'supplement-contract.json').read_bytes()
    need(sha(raw) == SUPPLEMENT, 'complete supplemental contract')
    supplement = json.loads(raw)
    raw = (HERE / 'input-contract.json').read_bytes()
    need(sha(raw) == supplement['original_input_contract_sha256'], 'complete v2 input contract with every original positive case preserved')
    original = json.loads(raw)
    cases = load('cases', original['local_inputs']['cases.py'])
    extra = load('extra_gates', supplement['local_inputs']['extra_gates.py'])
    rows = extra.seed_cases(cases)
    verify(rows, cases, supplement)
    bad = []
    changed = copy.deepcopy(rows); changed.pop(); bad.append(('missing-seed-case', changed))
    changed = copy.deepcopy(rows); changed[0]['requires_grad'] = 0; bad.append(('disabled-seed-backward', changed))
    changed = copy.deepcopy(rows); changed[0]['seed_offset'] += 1; bad.append(('changed-seed-offset', changed))
    changed = copy.deepcopy(rows); changed[0]['seed_strides'][0] += 1; bad.append(('changed-zero-stride', changed))
    results = []
    for role, changed in bad:
        try:
            verify(changed, cases, supplement)
        except AssertionError as exc:
            results.append(dict(role=role, error=str(exc)))
        else:
            raise AssertionError('mutated additional case admitted')
    need(len(results) == 4 and 'torch' not in sys.modules, 'all four real refusal controls without Torch')
    result = dict(status='PASS_ADDITIONAL_SOURCE_CONTROLS_ONLY', cases=432, first_backwards=432,
                  combined_cases=6346, original_main_cases=5914, actual_negative_controls=4,
                  source_control_driver_sha256=sha(Path(__file__).read_bytes()),
                  supplement_contract_sha256=SUPPLEMENT, native_executed=False, Torch_executed=False,
                  actual_backward_OOM_not_yet_executed=True, numeric_qualification=False, refusals=results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args())
