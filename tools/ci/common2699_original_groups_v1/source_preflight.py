#!/usr/bin/env python3
"""Check complete source inputs and actual public CLI plans without tensors."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def check_resource_supervisor(ci, output):
    """Exercise normal EOF and a real bounded-output stop without native code."""
    controls = output / 'resource-controls'
    controls.mkdir()
    limits = dict(ci.resource.profile('integral24'))
    limits.update(schema='heptatorch.common2699.original-groups.source-resource-control.v1',
                  group_output_cap_bytes=65536, stop_before_group_bytes=32768,
                  sample_interval_seconds=0.02, timeout_seconds=10)
    normal = ci.resource.execute(
        [sys.executable, '-I', '-S', '-B', '-c', "print('complete-source-control')"],
        controls / 'normal', 10, controls, controls / 'normal-group', limits)
    ci.save(controls / 'normal' / 'process.json', normal)
    ci.complete_process(normal, controls / 'normal')
    ci.need(not normal.get('resource_violation'), 'ordinary full EOF process accepted')
    group = controls / 'bounded-group'
    command = ("from pathlib import Path; import time; "
               "p=Path(" + repr(str(group)) + "); p.mkdir(); "
               "(p/'bounded.bin').write_bytes(b'x'*131072); "
               "print('bounded-control-output-written', flush=True); time.sleep(5)")
    stopped = ci.resource.execute(
        [sys.executable, '-I', '-S', '-B', '-c', command],
        controls / 'bounded-stop', 10, controls, group, limits)
    ci.save(controls / 'bounded-stop' / 'process.json', stopped)
    ci.need(stopped.get('resource_violation') == 'HOSTED_GROUP_OUTPUT_BOUND'
            and stopped['forced_cleanup'] is True and stopped['exit_code'] != 0
            and stopped['stdout_EOF'] is stopped['stderr_EOF'] is True
            and stopped['stderr_bytes'] == 0 and not stopped['cleanup_errors']
            and not stopped['running_descendants_after_cleanup'],
            'real bounded-output child stopped with complete streams and exact cleanup')
    rejected = False
    try:
        ci.complete_process(stopped, controls / 'bounded-stop')
    except (ValueError, AssertionError):
        rejected = True
    ci.need(rejected, 'a resource-stopped process cannot become a complete phase')
    return dict(status='PASS_NORMAL_EOF_AND_ACTUAL_BOUNDED_OUTPUT_REFUSAL',
                positive=normal, negative=stopped, negative_qualification_rejected=True,
                native_executed=False, Torch_executed=False,
                test_only_output_limit_bytes=65536, actual_bounded_child_output_bytes=131072,
                hosted_native_resource_profiles_modified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    ci = load(HERE / 'run.py', 'original_groups_full_source_preflight')
    report = dict(schema='heptatorch.common2699.original-groups.source-preflight.v1',
                  status='RUNNING', native_executed=False, Torch_executed=False, compiler_executed=False,
                  whole_original35_qualified=False, full_PyTorch_rewrite_complete=False, processes=[])
    try:
        locks, before = ci.fixed_inputs()
        body, inverse = ci.resource.derived_process()
        ast.parse(body)
        (output / 'resource-derived.py').write_bytes(body)
        ci.save(output / 'resource-inverse.json', inverse)
        resource_controls = check_resource_supervisor(ci, output)
        plans = {}
        for group in ci.GROUPS:
            path = output / ('plan-' + group + '.json')
            argv = [sys.executable, '-I', '-S', '-B', str(HERE / 'run.py'), '--plan', '--group', group,
                    '--output', str(ROOT.parent / ('original-groups-unexecuted-' + group))]
            stderr = output / ('plan-' + group + '.stderr')
            with path.open('xb') as out, stderr.open('xb') as err:
                process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=120)
            row = dict(argv=argv, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                       stdout=ci.identity(path), stderr=ci.identity(stderr))
            report['processes'].append(row)
            ci.need(process.returncode == 0 and row['stderr']['bytes'] == 0, 'entire actual CLI plan ' + group)
            plan = json.loads(path.read_bytes())
            ci.need(len(plan['stages']) == 11 and len(plan['complete_original_shared_plan']['stages']) == 20
                    and plan['group'] == group and plan['native_executed_by_plan'] is False,
                    'whole original setup and complete selected-group plan')
            ci.need(plan['stages'][:9] == plan['complete_original_shared_plan']['stages'][:9],
                    'every original cold setup argument and timeout unchanged')
            plans[group] = ci.identity(path)
            program = ROOT / ci.GROUPS[group]['package'] / ci.GROUPS[group]['entry']
            argv = [sys.executable, '-I', '-S', '-B', str(program), '--help']
            stdout, stderr = output / ('help-' + group + '.stdout'), output / ('help-' + group + '.stderr')
            with stdout.open('xb') as out, stderr.open('xb') as err:
                process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=120)
            row = dict(argv=argv, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                       stdout=ci.identity(stdout), stderr=ci.identity(stderr))
            report['processes'].append(row)
            ci.need(process.returncode == 0 and row['stderr']['bytes'] == 0, 'actual unchanged complete group CLI ' + group)
        workflow = json.loads((ROOT / ci.WORKFLOW).read_bytes())
        job = workflow['jobs']['original_groups']
        ci.need(job['strategy']['fail-fast'] is False
                and job['strategy']['matrix']['group'] == list(ci.GROUPS), 'all four independent complete jobs')
        patterns = job['steps'][0]['with']['sparse-checkout'].splitlines()

        def covered(path):
            name = '/' + path
            return any(name == pattern or (pattern.endswith('/') and name.startswith(pattern))
                       for pattern in patterns)

        ci.need(all(covered(path) for path in before), 'every declared full source present in sparse checkout')
        shell_checks = []
        for index, step in enumerate(job['steps']):
            if 'run' not in step:
                continue
            command = step['run']
            process = subprocess.run(['bash', '-n'], input=command.encode(), capture_output=True, timeout=30)
            (output / ('shell-%02d.sh' % index)).write_text(command)
            (output / ('shell-%02d.stdout' % index)).write_bytes(process.stdout)
            (output / ('shell-%02d.stderr' % index)).write_bytes(process.stderr)
            ci.need(process.returncode == 0 and not process.stderr, 'entire workflow shell syntax')
            lines = command.splitlines()
            embedded = []
            at = 0
            while at < len(lines):
                line = lines[at]
                if "<<'" in line:
                    marker = line.split("<<'", 1)[1].split("'", 1)[0]
                    end = lines.index(marker, at+1)
                    source = '\n'.join(lines[at+1:end]) + '\n'
                    if 'python' in line:
                        tree = ast.parse(source)
                        writes = []
                        for call in ast.walk(tree):
                            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                                    and call.func.attr == 'write_text' and call.args):
                                continue
                            value = call.args[0]
                            if isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add):
                                last = value.right
                                if isinstance(last, ast.Constant) and isinstance(last.value, str):
                                    ci.need(last.value == '\n', 'inline JSON writer uses a real LF')
                                    writes.append(dict(codepoints=[ord(c) for c in last.value]))
                        (output / ('inline-%02d-%s.py' % (index, marker))).write_text(source)
                        embedded.append(dict(marker=marker, bytes=len(source.encode()),
                                             actual_write_text_suffixes=writes))
                    at = end
                at += 1
            shell_checks.append(dict(step=index, bash_exit_code=0, embedded_python=embedded))
        new_locks, after = ci.fixed_inputs()
        ci.need(before == after and locks == new_locks, 'all complete original and current producer inputs unchanged')
        report.update(status='PASS_ALL_FOUR_ACTUAL_PLANS_AND_PUBLIC_CLI_INTERFACES_SOURCE_ONLY',
                      complete_source_inputs=before, source_count=len(before), actual_plans=plans,
                      whole_resource_inverse=inverse, workflow_shell_checks=shell_checks,
                      actual_resource_controls=resource_controls,
                      sparse_checkout_patterns=len(patterns), all_inputs_unchanged=True)
    except BaseException:
        report.update(status='FAIL_SOURCE_PREFLIGHT_PRESERVED', traceback=traceback.format_exc())
        raise
    finally:
        ci.save(output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'source_count', 'sparse_checkout_patterns')}, sort_keys=True))


if __name__ == '__main__':
    main()
