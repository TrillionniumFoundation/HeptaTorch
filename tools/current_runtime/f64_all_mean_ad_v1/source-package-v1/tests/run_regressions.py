"""Run the unchanged four pre-mean matrices on the explicit fresh image."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--binary', required=True, type=Path)
    p.add_argument('--sha256', required=True)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    assert hashlib.sha256(a.binary.read_bytes()).hexdigest() == a.sha256
    a.output.mkdir(parents=True, exist_ok=False)
    specifications = json.loads((root/'frozen/regression-inputs.json').read_bytes())
    rows = []
    for spec in specifications:
        script = Path(spec['path'])
        assert hashlib.sha256(script.read_bytes()).hexdigest() == spec['sha256']
        name = spec['name']
        output, receipt = a.output/name, a.output/(name+'-process')
        argv = [sys.executable, '-I', '-S', '-B', str(root/'execute_command.py'),
                '--output', str(receipt), '--cwd', str(root), '--timeout', '600', '--',
                sys.executable, '-I', '-S', '-B', str(script),
                '--binary', str(a.binary), '--sha256', a.sha256,
                '--bindings', str(root/'frozen/bindings/python'), '--output', str(output)]
        with (a.output/(name+'-controller.stdout')).open('xb') as out, \
             (a.output/(name+'-controller.stderr')).open('xb') as err:
            code = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=err, check=False).returncode
        terminal = json.loads((receipt/'terminal.json').read_bytes())
        report = json.loads((output/'report.json').read_bytes())
        complete = terminal['process_stopped'] and not terminal['timed_out'] and terminal['all_inputs_unchanged']
        row = dict(name=name, source_sha256=spec['sha256'], native_sha256=a.sha256,
                   status=report['status'], passed=report['passed'], total=report['total'],
                   expected_total=spec['expected_total'], process_exit_code=code,
                   process_complete=complete, output=str(output), receipt=str(receipt))
        assert hashlib.sha256(script.read_bytes()).hexdigest() == spec['sha256']
        rows.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    success = all(r['status']=='PASS' and r['passed']==r['total']==r['expected_total']
                  and r['process_exit_code']==0 and r['process_complete'] for r in rows)
    assert hashlib.sha256(a.binary.read_bytes()).hexdigest() == a.sha256
    result = dict(status='PASS' if success else 'FAIL', rows=rows,
                  total=sum(r['total'] for r in rows), passed=sum(r['passed'] for r in rows),
                  native_sha256=a.sha256, original_test_assertions_unchanged=True,
                  source33_qualified=False, original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    (a.output/'report.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key:result[key] for key in ('status','passed','total')}),flush=True)
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())
