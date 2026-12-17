#!/usr/bin/env python3
"""Observe typed retained-view160 values and lifetimes after all eleven real fixed-Torch checks."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('retainedview160 actual collector cannot start a process: ' + event)
sys.addaudithook(audit)

import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import time
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON = dict(bytes=4977, sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
OBSERVE = dict(bytes=7112, sha256='c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd')
PROBE = dict(bytes=9399, sha256='6a46df59bc0bfaca87d55cf5f4bf09836b191ab85b91afd356c4b7169cfd7be1')
HELPER = dict(bytes=19646, sha256='37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd')
ANCHOR = dict(bytes=2227036, sha256='0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0')
ORIGINAL_CASES = dict(bytes=1957, sha256='6326e7dc15c6d5eaa808f82f97bb1307507f2e44d10ca214434511944c11675a')
WHEEL = dict(bytes=209530490, sha256='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3')

def need(value, message):
    if not value:
        raise AssertionError(message)

def load_common():
    path = FIXED / 'common.py'
    raw = path.read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == COMMON,
         'entire immutable fixed-CI common module')
    spec = importlib.util.spec_from_file_location('retainedview160_actual_fixed_common', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(Path(result.__file__).resolve(strict=True) == path.resolve(strict=True),
         'real complete common module path')
    return result

common = load_common()

def main(profile_path, profile_sha256):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    profile_path = Path(profile_path).resolve(strict=True)
    profile_raw = common.read(profile_path)
    need(common.bytes_pin(profile_raw)['sha256'] == profile_sha256,
         'entire caller-pinned generated physical reference profile')
    profile = json.loads(profile_raw)
    need(profile['schema'] == 'heptatorch.typed-retainedview160.new-CI-profile.v1'
         and profile['fixed_manifest_sha256'] == FIXED_MANIFEST,
         'explicit new physical environment and original source contract')
    inputs = common.source_manifest(FIXED, FIXED_MANIFEST)
    inputs.update(common.source_manifest(HERE, profile['producer_manifest_sha256']))
    inputs[str(profile_path)] = common.identity(profile_path)
    entry = Path(sys.argv[0]).resolve(strict=True)
    need(entry == Path(profile['entry_path']).resolve(strict=True),
         'actual entry retains its real generated path')
    inputs[str(entry)] = common.identity(entry)
    inputs[str(args.environment.resolve(strict=True))] = common.identity(args.environment)
    for name, row in sorted(profile['inputs'].items()):
        path = Path(name).resolve(strict=True)
        need(str(path) == name and common.identity(path) == row,
             'entire original and generated source physical identity')
        inputs[name] = row
    probe = common.module(HERE / 'observe.py', 'retainedview160_complete_original_observer', PROBE)
    helper = common.module(HERE / 'basis-reference-helper.py', 'retainedview160_complete_original_storage_helper', HELPER)
    cases_path = Path(profile['cases_path']).resolve(strict=True)
    cases = common.module(cases_path, 'retainedview160_whole_original_cases_with_explicit_path',
                          common.simple(profile['inputs'][str(cases_path)]))
    need(cases.ORIGINAL.resolve(strict=True) == Path(profile['original_cases_path']).resolve(strict=True),
         'original case identity changes only its physical location')
    common.read(cases.ORIGINAL, ORIGINAL_CASES)
    direct = common.module(HERE / 'cases.py', 'retained_view160_explicit_inputs',
        dict(bytes=3742, sha256='6b8bd8f25aa366e5d7e1b65f3f2cbdfb4355d5ce49f258cc67f1d73eb31dbdc1'))
    recipes = direct.cases(cases)
    coverage = direct.coverage(recipes)
    need(len(recipes) == 160 and coverage['clone_calls'] == 288
         and coverage['direct_view_calls'] == 160 and coverage['backward_calls'] == 640
         and coverage['clone_retain_calls'] == 576 and coverage['view_retain_calls'] == 320
         and coverage['standalone_view_backwards'] == 64 and coverage['clone_chain_backwards'] == 576
         and coverage['held_view_gradients'] == 304
         and coverage['ranks'] == [5, 64] and coverage['dtypes'] == [5, 6],
         'entire declared logical-view-gradient and retained-clone160 normal population')
    anchor_path = Path(profile['anchor_path']).resolve(strict=True)
    anchor = json.loads(common.read(anchor_path, ANCHOR))
    need(anchor['wheel']['sha256'] == WHEEL['sha256'] and len(anchor['members']) == 13337,
         'whole original official wheel member anchor')
    environment = json.loads(common.read(args.environment))
    prefix = Path(environment['private_prefix']).resolve(strict=True)
    pins = common.load_pins(FIXED)
    wheel_path = prefix / pins['wheel']['file']
    wheel_before = common.identity(wheel_path)
    need(common.simple(wheel_before) == WHEEL == helper.WHEEL,
         'entire official original wheel streamed through complete EOF')
    inputs[str(wheel_path)] = wheel_before
    sources = {path: common.simple(row) for path, row in inputs.items()}
    actual_argv = list(sys.orig_argv)
    started = time.monotonic()
    result = dict(schema='heptatorch.typed-retainedview160.actual-new-fixed-CI.v1',
        status='RUNNING', old_actual_observations_transferred=False,
        original_observe_function_reversibly_extended=True, original_probe_main_called=False,
        old_desktop_interpreter_or_flags_impersonated=False,
        expected_tensor_arithmetic_computed=False, HeptaTorch_native_executed=False,
        profile_path=str(profile_path), profile=common.bytes_pin(profile_raw),
        function_call=dict(name='main', profile_path=str(profile_path), profile_sha256=profile_sha256))
    observe = common.module(FIXED / 'observe.py', 'retainedview160_original_eleven_actual_provenance', OBSERVE)
    provenance_code = observe.main()
    numerical = output / 'retainedview160'
    try:
        need(provenance_code == 0, 'all eleven original provenance predicates actually passed in this process')
        provenance_raw = common.read(output / 'report.json')
        provenance = json.loads(provenance_raw)
        need(provenance['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and provenance['actual_process']['pid'] == os.getpid()
             and provenance['actual_process']['argv'] == actual_argv == list(sys.orig_argv)
             and provenance['actual_process']['flags'] ==
                 dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
             and provenance['environment'] == dict(bytes=len(common.read(args.environment)),
                                                  sha256=args.environment_sha256),
             'unchanged original provenance belongs to this real numerical child')
        torch = sys.modules['torch']
        need(str(torch.__version__) == helper.VERSION and torch.version.git_version == helper.GIT
             and all(getattr(torch.version, key, None) is None for key in ('cuda', 'hip', 'xpu'))
             and torch.backends.cpu.get_cpu_capability() == 'AVX2' and torch.get_num_threads() == 1,
             'same actual fixed CPU Torch module and requested dispatch')
        numerical.mkdir(exist_ok=False)
        common.save(numerical / 'population.json', recipes)
        actual = dict(status='RUNNING', population_sha256=cases.digest(recipes), sources_before=sources,
            wheel_before=WHEEL, actual_torch_executed=False, native_executed=False,
            full_pytorch_rewrite_complete=False, runtime_numerical_qualified=False,
            actual_new_CI_environment=True, original_observer_whole_source_inverse=True,
            original_main_not_executed=True, source_manifest_sha256=profile['producer_manifest_sha256'])
        try:
            before = helper.installed_members(torch, anchor)
            common.save(numerical / 'installed-before.json', before)
            library = str(Path(before['root']) / 'torch/lib/libtorch_cpu.so')
            maps = Path('/proc/self/maps').read_text()
            need(library in maps, 'complete verified original libtorch_cpu actually mapped')
            with (numerical / 'maps-before.txt').open('x') as stream:
                stream.write(maps)
            actual['process'] = dict(pid=os.getpid(), argv=list(sys.orig_argv),
                executable=str(Path(sys.executable).resolve(strict=True)),
                python=common.simple(common.identity(sys.executable)), python_version=sys.version,
                sys_path=list(sys.path), prefix=sys.prefix, flags=provenance['actual_process']['flags'],
                torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                cpu_capability=torch.backends.cpu.get_cpu_capability())
            counts = dict(cases=0, view_success=0, view_error=0, construction_success=0,
                          construction_error=0, backward_success=0, backward_error=0,
                          view_retain_success=0, view_retain_error=0)
            with gzip.open(numerical / 'cases.jsonl.gz', 'xb') as stream:
                with torch.enable_grad():
                    for recipe in recipes:
                        actual['actual_torch_executed'] = True
                        row = probe.observe(torch, helper, recipe)
                        stream.write(cases.canonical(row) + b'\n')
                        counts['cases'] += 1
                        for event in row['view_constructions']:
                            counts['view_' + event['status']] += 1
                        for event in row['view_retentions']:
                            counts['view_retain_' + event['status']] += 1
                        for event in row['constructions']:
                            counts['construction_' + event['status']] += 1
                        for event in row['backward']:
                            counts['backward_' + event['status']] += 1
            after = helper.installed_members(torch, anchor)
            common.save(numerical / 'installed-after.json', after)
            maps_after = Path('/proc/self/maps').read_text()
            need(before == after and library in maps_after,
                 'all12567 original official installed members unchanged and same actual library mapped')
            with (numerical / 'maps-after.txt').open('x') as stream:
                stream.write(maps_after)
            need(counts == dict(cases=160, view_success=160, view_error=0, construction_success=288,
                                construction_error=0, backward_success=640, backward_error=0,
                                view_retain_success=320, view_retain_error=0),
                 'all declared retained-view160 actual outcomes completed')
            common.unchanged(inputs)
            common.unchanged(provenance['inputs'])
            need(common.identity(wheel_path) == wheel_before
                 and common.read(output / 'report.json') == provenance_raw
                 and AUDIT == observe.AUDIT == dict(process_attempts=0)
                 and list(sys.orig_argv) == actual_argv,
                 'whole official wheel, original11 report, real argv and process audits remain unchanged')
            actual.update(status='PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_VIEW160',
                counts=counts, sources_after=sources, wheel_after=WHEEL,
                artifacts={name: common.simple(common.identity(numerical / name))
                    for name in ('population.json', 'cases.jsonl.gz', 'installed-before.json',
                                 'installed-after.json', 'maps-before.txt', 'maps-after.txt')})
        except BaseException as error:
            actual.update(status='FAIL_ACTUAL_PINNED_TORCH_TYPED_RETAINED_VIEW160',
                exception_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
            raise
        finally:
            actual['elapsed_seconds'] = time.monotonic() - started
            common.save(numerical / 'report.json', actual)
        result.update(status='PASS_NEW_RETAINED_VIEW160_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN',
            actual_process=provenance['actual_process'], actual_torch_module=provenance['actual_torch_module'],
            original_eleven_report=common.bytes_pin(provenance_raw),
            actual_reference_report=common.simple(common.identity(numerical / 'report.json')),
            environment=provenance['environment'], environment_path=provenance['environment_path'],
            oracle_provenance=provenance['oracle_provenance'], coverage=coverage, counts=counts,
            population_sha256=cases.digest(recipes), source_inputs=inputs,
            original_provenance_inputs=provenance['inputs'], complete_source_inputs_unchanged=True,
            audit=AUDIT, actual_original_eleven_audit=observe.AUDIT)
    except BaseException as error:
        result.update(status='FAIL_NEW_RETAINED_VIEW160_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            audit=AUDIT)
    need(output.is_dir(), 'original provenance main created its actual output directory')
    common.save(output / 'retainedview160-report.json', result)
    print(json.dumps({key: result.get(key) for key in ('status', 'coverage', 'counts', 'audit', 'error')}),
          flush=True)
    return 0 if result['status'] == 'PASS_NEW_RETAINED_VIEW160_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN' else 1

if __name__ == '__main__':
    raise SystemExit('Use the fully pinned generated entry.py and its explicit profile argument.')
