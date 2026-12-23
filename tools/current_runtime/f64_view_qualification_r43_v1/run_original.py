#!/usr/bin/env python3
"""Run and independently replay the unchanged original F64 view population.

This binds a later source/image to the original comparison functions. It does
not claim that the old complete800 source admission or default35 gate passed.
The original protocol refusal remains a failure if the later image accepts it.
"""
import argparse
import ast
import hashlib
import importlib
import json
from pathlib import Path
import stat
import sys
import traceback

IMAGE = 'b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c'
SOURCE = '0e8b4039224e1e887e9ddeb027fedb8d6f65ef5e0d0244f2ed6b15aedc09f644'
ORIGINAL_REPORT = 'f3d14c1b5457de87a4c0a9bd0ef48899b2a1af25613c90467ec62fffe9ea86f0'
PINS = {
    'tests/f64_view/native.py': '8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb',
    'tests/f64_view/family_native.py': '86fd92529baac34577976829f99089f3ffa9096c97997979f6f83ca2c30314e0',
    'tests/f64_view/cases.py': 'f8086cc7db4d6bff4ea2ba5a487523d3fc76ae6f7bf6c51aa007d03160e2dfb2',
    'tests/f64_view/family_cases.py': '2ea34c8d2d5dea2f601113b970c284b9677752290783e88f7e2513c9283cca16',
    'tests/numeric_predicates/native.py': 'c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d',
    'tests/half_logical/native.py': '9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f',
}
BODIES = {
    'references': '40f1eb731232fb1daef1da7396fa4b8ef7f3c853745a629d9c5149508a6f81cf',
    'execute_plan': '89d7393f2fb4dbbcdc976d15b9969102333de9ffc161ccf0a72b2f6e97a631a3',
}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(path):
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, 'ordinary single-link input: ' + str(path))
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_uid, value.st_gid, value.st_size, value.st_mtime_ns, value.st_ctime_ns]


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        before = physical(path)
        raw = path.read_bytes()
        need(before == physical(path), 'stable physical input through read')
        need(expected is None or sha(raw) == expected, 'exact input hash: ' + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode), physical9=before)
        need(str(path) not in self.records or row == self.records[str(path)], 'unchanged repeated input')
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, row['sha256'])


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    return dict(bytes=len(raw), sha256=sha(raw))


def body(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def imported_inputs(consumer, inputs):
    for module in list(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).absolute()
            if path.is_relative_to(consumer) and path.suffix == '.py' and path.is_file():
                inputs.bind(path)


def audit(event, arguments):
    if event.startswith(('subprocess.', 'os.exec', 'os.spawn')) or event in ('os.system', 'os.fork', 'os.posix_spawn'):
        raise RuntimeError('offline replay cannot execute processes')
    if event == 'import' and str(arguments[0]).split('.')[0] == 'torch':
        raise RuntimeError('offline replay cannot import Torch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('consumer', 'target', 'original-output', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--phase', choices=('execute', 'replay'), required=True)
    args = parser.parse_args()
    consumer = args.consumer.resolve(strict=True)
    target = args.target.resolve(strict=True)
    original_output = args.original_output.resolve(strict=True)
    output = args.output.absolute()
    if args.phase == 'execute':
        output.mkdir(parents=True, exist_ok=False)
    else:
        need(output.is_dir(), 'existing original execution output')
        sys.addaudithook(audit)
    inputs = Inputs()
    report = dict(schema='heptatorch.r43.original-f64-view.observation.v1', status='FAIL',
                  phase=args.phase, source_sha256=SOURCE, native_sha256=IMAGE,
                  consumer=str(consumer), target=str(target), original_output=str(original_output),
                  output=str(output), original_sessions=1175, results=[], failures=[],
                  frames=0, checks=0, owner_reads=0, mapping_reads=0,
                  native_executed=False, Torch_executed_here=False,
                  host_expected_values_computed=False, strict_reference_qualified=False,
                  original_fixture_modified=False, original_protocol_failure_relabelled=False,
                  original_complete800_profile_qualified=False, original35_qualified=False,
                  default_promoted=False, full_pytorch_rewrite_complete=False)
    try:
        need(not sys.flags.optimize, 'all assertions enabled')
        inputs.bind(Path(__file__).resolve())
        inputs.bind(target / 'native/heptatorch', IMAGE)
        inputs.bind(target / 'source/runtime.hepta', SOURCE)
        inputs.bind(target / 'native/build.json', '719ac1f92889059338109f601aa7fd738011c7c3f900d4f939b201d90786c911')
        inputs.bind(target / 'source/manifest.json', 'aa3c3d64bbb39dbe742b55323d94211b83c7799da853f4ce09f863d1fc97d8b8')
        inputs.bind(target / 'source/pair-composition.json', 'aac33b7c766029225648a1ac94a1921c79c30042a1bb1450238617579d5e2e37')
        for relative, digest in PINS.items():
            inputs.bind(consumer / relative, digest)
        run_raw = inputs.bind(consumer / 'tests/f64_view/run.py')
        for name, digest in BODIES.items():
            need(sha(body(run_raw, name)) == digest, 'complete original function unchanged: ' + name)
        sys.path.insert(0, str(consumer / 'tests'))
        run = importlib.import_module('f64_view.run')
        native = importlib.import_module('f64_view.native')
        old = json.loads(inputs.bind(original_output / 'report.json', ORIGINAL_REPORT))
        reference, families, plans = run.references(Path(old['reference_directory']),
                                                    Path(old['reference_process_directory']), inputs)
        need(len(plans) == 1175, 'complete original population')
        report.update(reference_sha256=reference['report_sha256'],
                      families_reference_sha256=families['report_sha256'],
                      strict_reference_qualified=True,
                      reference_custody=reference['custody'], original_functions=BODIES,
                      original_counts=run.COUNTS)
        wire = native.load_wire(consumer, inputs.bind)
        expected = None
        if args.phase == 'replay':
            expected = json.loads(inputs.bind(output / 'report.json'))
            need(len(expected['results']) == 1175 and expected['source_sha256'] == SOURCE
                 and expected['native_sha256'] == IMAGE, 'complete exact execution to replay')
        for index, plan in enumerate(plans):
            saved = run.execute_plan(target / 'native', output, plan, wire, inputs,
                                     args.phase == 'replay')
            if args.phase == 'replay':
                need(saved == expected['results'][index], 'exact full result dictionary replay: ' + plan[0])
            report['results'].append(saved)
            report['native_executed'] |= args.phase == 'execute' and saved['original_native_process_observed']
            report['checks'] += saved['checks']
            for field in ('frames', 'owner_reads', 'mapping_reads'):
                report[field] += saved.get('finish', {}).get(field, 0)
            if saved['status'] != 'PASS':
                report['failures'].append(plan[0])
            if (index + 1) % 128 == 0 or saved['status'] != 'PASS':
                print(json.dumps(dict(completed=index + 1, phase=args.phase, name=plan[0],
                                      status=saved['status'], failures=len(report['failures']))), flush=True)
        imported_inputs(consumer, inputs)
        inputs.recheck()
        report.update(all_inputs_unchanged=True, passed=1175 - len(report['failures']),
                      failed=len(report['failures']), all1175_original_comparisons_executed=True,
                      original_suite_passed=not report['failures'])
        if args.phase == 'replay':
            need(all(report[k] == expected[k] for k in ('frames', 'checks', 'owner_reads', 'mapping_reads', 'failures')),
                 'complete independent replay census')
            report.update(exact_dictionary_replays=1175, replay_executed_native=False,
                          status='PASS_ORIGINAL1175_EXACT_REPLAY_WITH_RETAINED_RESULTS')
        else:
            report['status'] = 'PASS_ORIGINAL1175' if not report['failures'] else 'OBSERVED_ORIGINAL1175_WITH_FAILURES'
    except BaseException as error:
        report['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    report['inputs'] = inputs.records
    filename = 'report.json' if args.phase == 'execute' else 'replay.json'
    identity = save(output / filename, report)
    summary = {key: value for key, value in report.items() if key not in ('results', 'inputs', 'reference_custody')}
    summary.update(report=identity, bound_inputs=len(inputs.records))
    save(output / (args.phase + '-summary.json'), summary)
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0 if 'error' not in report else 1


if __name__ == '__main__':
    raise SystemExit(main())
