#!/usr/bin/env python3
"""Check the exact workflow environment repair against the unchanged CI controller."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
NEW = 'tools/current_runtime/scalar_result_contract_v1/valid_scalar_frontend_v1/private-native-diagnostic-v1/fresh-parent-proof-v3/native-close-entry-v1'
WORKFLOW = '.github/workflows/scalar-private-typemeta-once-v1.yml'
CONTROLLER = {'bytes': 20212, 'sha256': '41baf7a4b2f11e76d23aa48800306f41ba57b4d60e2efa6ff6af1dd4608c7c1f'}
EXPECTED_FIRST_RUN = "set -euo pipefail\nprintf 'HEPTA_PRIVATE27=%s/heptatorch-private27-%s-%s\\n' \"$RUNNER_TEMP\" \"$GITHUB_RUN_ID\" \"$GITHUB_RUN_ATTEMPT\" >> \"$GITHUB_ENV\"\n"

def pin(body):
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def put(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == body, 'whole create-only write')

def check_job_environment(workflow):
    allowed = {'github', 'needs', 'strategy', 'matrix', 'vars', 'secrets', 'inputs'}
    for job in workflow['jobs'].values():
        for value in job.get('env', {}).values():
            for expression in re.findall(r'\$\{\{(.*?)\}\}', str(value)):
                contexts = re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\.', expression)
                need(set(contexts) <= allowed, 'documented job.env context availability')

def main():
    started = time.monotonic()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError('15-second local preparation')))
    signal.alarm(15)
    source = (ROOT / 'INPUT_BUNDLE.json').read_bytes()
    b = json.loads(source)
    original = {k: json.loads(v) for k, v in b['old'].items()}
    candidate = {k: json.loads(v) for k, v in b['candidate'].items()}
    for role, text in b['candidate'].items():
        need(pin(text.encode()) == b['pin'][role], 'whole candidate ' + role)
    w = copy.deepcopy(original['workflow'])
    job = w['jobs']['private28-complete-once']
    need(job['env'].pop('HEPTA_PRIVATE27') == b['removed_job_environment'], 'exact unsupported old environment')
    step = b['inserted_first_step']
    need(step == dict(name='Set fresh per-run private28 output', shell='bash', run=EXPECTED_FIRST_RUN), 'exact safe initialization')
    job['steps'].insert(0, step)
    need(w == candidate['workflow'], 'all old workflow fields and steps retained')
    reverse = copy.deepcopy(candidate['workflow'])
    removed = reverse['jobs']['private28-complete-once']['steps'].pop(0)
    reverse['jobs']['private28-complete-once']['env']['HEPTA_PRIVATE27'] = b['removed_job_environment']
    need(removed == step and reverse == original['workflow'], 'complete structural inverse')
    t = copy.deepcopy(original['trigger'])
    t['workflow'] = b['pin']['workflow']
    need(t == candidate['trigger'], 'only trigger workflow pin changed')
    p = copy.deepcopy(original['profile'])
    p['trigger'] = t
    need(p == candidate['profile'], 'only profile trigger copy changed')
    check_job_environment(candidate['workflow'])
    rejected = False
    try:
        check_job_environment(original['workflow'])
    except AssertionError:
        rejected = True
    need(rejected, 'original unsupported context rejected')
    syntax = []
    for item in job['steps']:
        if 'run' in item:
            result = subprocess.run(['/usr/bin/bash', '-n'], input=item['run'].encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3)
            need(result.returncode == 0 and result.stdout == result.stderr == b'', 'whole unchanged or new shell syntax')
            syntax.append(dict(name=item['name'], script=pin(item['run'].encode()), exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True))
    probe = ROOT / 'space containing environment probe'
    probe.mkdir()
    envfile = probe / 'github.env'
    put(envfile, b'')
    environment = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'RUNNER_TEMP': str(probe), 'GITHUB_RUN_ID': '53073962323', 'GITHUB_RUN_ATTEMPT': '1', 'GITHUB_ENV': str(envfile)}
    actual = subprocess.run(['/usr/bin/bash', '--noprofile', '--norc', '-e', '-o', 'pipefail', '-c', step['run']], env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3)
    expected = ('HEPTA_PRIVATE27=' + str(probe) + '/heptatorch-private27-53073962323-1\n').encode()
    need(actual.returncode == 0 and actual.stdout == actual.stderr == b'' and envfile.read_bytes() == expected, 'actual first-step full environment output')
    repo = ROOT / 'exact-entry-repository'
    put(repo / WORKFLOW, b['candidate']['workflow'].encode())
    put(repo / NEW / 'TRIGGER.json', b['candidate']['trigger'].encode())
    put(repo / NEW / 'PROFILE.json', b['candidate']['profile'].encode())
    ci = b['unchanged_controller_utf8'].encode()
    need(pin(ci) == CONTROLLER, 'complete unchanged original controller')
    put(repo / NEW / 'RUN_PRIVATE_CI.py', ci)
    spec = importlib.util.spec_from_file_location('original_private28_context_check', repo / NEW / 'RUN_PRIVATE_CI.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    binding = module.checked_entry(repo)
    need(binding['binding']['controller'] == CONTROLLER and binding['binding']['workflow'] == b['pin']['workflow'], 'actual unchanged checked_entry accepts exact new bindings')
    trigger = repo / NEW / 'TRIGGER.json'
    wrong = copy.deepcopy(candidate['trigger'])
    wrong['workflow'] = pin(b['old']['workflow'].encode())
    trigger.write_bytes(encode(wrong))
    refused = False
    try:
        module.checked_entry(repo)
    except AssertionError:
        refused = True
    finally:
        trigger.write_bytes(b['candidate']['trigger'].encode())
    need(refused and module.checked_entry(repo)['bodies']['trigger'] == trigger.read_bytes(), 'stale actual workflow binding refused and restored')
    need((ROOT / 'INPUT_BUNDLE.json').read_bytes() == source, 'complete preparation inputs unchanged')
    report = dict(schema='heptatorch.private28.runner-environment-repair-check.v1', status='PASS_EXACT_ENVIRONMENT_FIX_AND_ORIGINAL_ENTRY_BINDING', original_zero_job_run=b['original_failed_run'], original_zero_job_head=b['original_failed_head'], original_job_environment_rejected=True, complete_workflow_inverse=True, whole_trigger_only_workflow_pin_changed=True, whole_profile_only_trigger_copy_changed=True, all_existing_steps_and_source_controls_unchanged=True, complete_Bash_programs=syntax, actual_environment_bytes=expected.decode(), actual_environment_stdout_EOF=True, actual_environment_stderr_EOF=True, actual_environment_exit_code=actual.returncode, unchanged_controller=CONTROLLER, actual_original_checked_entry_accepts_candidate=True, actual_original_checked_entry_refuses_stale_workflow=True, complete_candidate_pins=b['pin'], original_resources_unchanged=True, formal_CI_executed=False, formal_GitHub_workflow_validation=False, source_models_executed=False, native_executed=False, runtime_qualified=False, cpu_seconds=10, alarm_seconds=15, address_space_bytes=268435456, elapsed_seconds=time.monotonic()-started)
    put(ROOT / 'REPORT.json', encode(report))
    signal.alarm(0)
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
