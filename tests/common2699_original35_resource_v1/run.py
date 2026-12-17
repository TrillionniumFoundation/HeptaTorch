#!/usr/bin/env python3
"""Bound one complete unchanged common2699 original group on its output filesystem."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / 'tests/common2699_original35_v1'
ORIGINAL = ROOT / 'tests/rankn_extensions_legacy_v3/resource_tmp_v1.py'
ORIGINAL_SHA = '374ea2d47fd62bfa1674d0e7c3a8419306803b37189ca667513b2f3079eb3f0e'
UTILITY = ROOT / 'tests/triangle_integrated_original35_v1/admission.py'
UTILITY_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
STATUS = 'PASS_ORIGINAL_HISTORICAL_GROUP_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2699'
FROZEN_SHA = '80de623ce9ee15a8bc29f390c5f6ff2819cff63fd107a4a5263f93f463ce38ad'
spec = importlib.util.spec_from_file_location('common2699_original_group_resource_inverse', UTILITY)
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)
u.read(UTILITY, UTILITY_SHA)


def derive():
    raw = u.read(ORIGINAL, ORIGINAL_SHA)
    resources = b'''def resources():
    fs = os.statvfs(SELECTED_OUTPUT.parent)
    tmp = os.statvfs('/tmp')
    available = next(int(line.split()[1]) * 1024 for line in Path('/proc/meminfo').read_text().splitlines()
                     if line.startswith('MemAvailable:'))
    total = allocated = count = 0
    for root in SELECTED_OUTPUT.parent.glob('legacy2699-' + SELECTED_SUITE + '-*'):
        for path in root.rglob('*') if root.is_dir() else (root,):
            if path.is_symlink():
                raise ValueError('Unexpected symlink in owned original-group evidence: ' + str(path))
            if path.is_file():
                try:
                    row = path.stat()
                except FileNotFoundError:
                    continue
                total += row.st_size
                allocated += row.st_blocks * 512
                count += 1
    return dict(output_free_bytes=fs.f_bavail*fs.f_frsize,
                tmp_free_bytes=tmp.f_bavail*tmp.f_frsize, mem_available_bytes=available,
                total_new_logical_bytes=total, total_new_allocated_bytes=allocated, files=count)'''
    guard = b'''def guard(row, initial=False):
    if row['output_free_bytes'] < (TMP_FLOOR if initial else GLOBAL_TMP_FLOOR):
        return 'OUTPUT_FREE_BELOW_900MB_BEFORE_START' if initial else 'OUTPUT_FREE_BELOW_512MIB'
    if row['mem_available_bytes'] < (MEMORY_FLOOR if initial else RUNTIME_MEMORY_FLOOR):
        return 'MEMAVAILABLE_BELOW_2GB_BEFORE_START' if initial else 'RUNTIME_MEMAVAILABLE_BELOW_512MIB'
    if max(row['total_new_logical_bytes'], row['total_new_allocated_bytes']) >= STOP_WRITING_AT:
        return 'OUTPUT_GUARD_AT_225MIB_BEFORE_250MIB_LIMIT'
    return None'''
    edits = [
        (b"ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')", b'ROOT = SELECTED_ROOT', 1,
         'explicit fixed actual repository'),
        (b"APPLICATION = Path('/tmp/HeptaTorch-extensions2537-cli-build-v1')", b'APPLICATION = SELECTED_APPLICATION', 1,
         'actual common2699 build, without an old candidate substitution'),
        (b'HERE = Path(__file__).resolve().parent', b'HERE = SELECTED_CONTROL', 1,
         'new resource receipts outside all frozen producer files'),
        (b'TMP_FLOOR = 1_600_000_000', b'TMP_FLOOR = 900_000_000', 1,
         'explicit pre-execution900MB output-filesystem headroom for either complete group'),
        (b'GLOBAL_TMP_FLOOR = 700 * 1024 * 1024', b'GLOBAL_TMP_FLOOR = 512 * 1024 * 1024', 1,
         'explicit512MiB continuous workspace reserve for this independently budgeted group'),
        (b'BUDGET = 512 * 1024 * 1024', b'BUDGET = 250 * 1024 * 1024', 1,
         'complete group with its own cumulative250MiB evidence cap'),
        (b'STOP_WRITING_AT = 480 * 1024 * 1024', b'STOP_WRITING_AT = 225 * 1024 * 1024', 1,
         'stop the exact owned process tree before the complete cap'),
        (u.function_span(raw, 'resources'), resources, 1,
         'measure the actual output filesystem and every retained attempt for this group'),
        (u.function_span(raw, 'guard'), guard, 1,
         'new named resource profile, preserving native and Owner checks outside this supervisor'),
        (b"choices=('original76',)", b"choices=('bool27','integral24')", 1,
         'only either complete original fixed population'),
        (b"output.parent != Path('/tmp') or not output.name.startswith('HeptaTorch-legacy2537-original76-')",
         b"output != SELECTED_OUTPUT or output.parent != ROOT.parent or not output.name.startswith('legacy2699-' + a.suite + '-')", 1,
         'only the explicitly selected fresh workspace evidence root'),
        (b'Fresh owned /tmp output required', b'Fresh owned common2699 workspace output required', 1,
         'precise new output scope'),
        (b"ROOT/'tests/rankn_extensions_legacy_v3'", b"ROOT/'tests/common2699_original35_v1'", 1,
         'full frozen new core package is checked before and after execution'),
        (b'    argv=[sys.executable',
         b"    if source_files != EXPECTED_SOURCE_FILES:\n        raise ValueError('Complete frozen original-group package changed')\n"
         b'    argv=[sys.executable', 1,
         'all and only the complete nine fixed producers'),
        (b"ROOT/'tests/rankn_extensions_legacy_v3/run.py'", b"ROOT/'tests/common2699_original35_v1/run.py'", 1,
         'execute the complete unmodified new native/pure coordinator'),
        (b"          '--repository',str(ROOT),'--original-repository',str(ROOT),",
         b"          '--suite',a.suite,'--binding-config',str(SELECTED_BINDING_CONFIG),\n"
         b"          '--repository',str(ROOT),'--original-repository',str(ROOT),", 1,
         'explicit entire group and complete three-build input configuration'),
        (b'heptatorch.legacy2537.original76-resource-supervisor.v3',
         b'heptatorch.common2699.original-group-resource-supervisor.v1', 1,
         'separate resource evidence schema'),
        (b'required_tmp_free_bytes=TMP_FLOOR,global_minimum_tmp_free_bytes=GLOBAL_TMP_FLOOR,',
         b'required_output_free_bytes=TMP_FLOOR,global_minimum_output_free_bytes=GLOBAL_TMP_FLOOR,', 1,
         'record the actual receiving filesystem guards'),
        (b'original_eager_input_custody_retained=True,', b'original_complete_input_custody_retained=True,', 1,
         'retain each original group\'s exact own custody implementation'),
        (b'output_accounting_prefix="HeptaTorch-legacy2537-original76-",',
         b'output_accounting_prefix="legacy2699-" + a.suite + "-",\n'
         b'                complete_resource_wrapper=RESOURCE_WRAPPER_BINDING,', 1,
         'all retained attempts and the complete new resource-source inverse'),
        (b"minima=dict(tmp_free_bytes=before['tmp_free_bytes'],mem_available_bytes=before['mem_available_bytes'])",
         b"minima=dict(output_free_bytes=before['output_free_bytes'],mem_available_bytes=before['mem_available_bytes'])\n"
         b'    peak_owned_rss_bytes=0', 1,
         'actual workspace/memory minima and exact owned-RSS observation'),
        (b'                tree.track()\n                row=resources();samples+=1',
         b"                owned_rss=0\n                for owned_pid, owned in tree.running().items():\n"
         b"                    try:\n                        status=Path('/proc')/str(owned_pid)/'status'\n"
         b"                        rss=next((int(line.split()[1])*1024 for line in status.read_text().splitlines()\n"
         b"                                  if line.startswith('VmRSS:')),0)\n"
         b"                        actual=process_module.process_row(owned_pid)\n"
         b"                        if actual is not None and actual['start_ticks']==owned['start_ticks']:\n"
         b"                            owned_rss+=rss\n"
         b"                    except (FileNotFoundError,ProcessLookupError):\n                        pass\n"
         b"                peak_owned_rss_bytes=max(peak_owned_rss_bytes,owned_rss)\n"
         b'                row=resources();samples+=1', 1,
         'count only the same live process incarnations and keep pidfd-based ownership'),
        (b'minima=minima,peak_logical_bytes=peak,resource_samples=samples,',
         b'minima=minima,peak_logical_bytes=peak,resource_samples=samples,\n'
         b'                  peak_observed_owned_rss_bytes=peak_owned_rss_bytes,', 1,
         'actual sampled process memory is separate from an estimate'),
        (b"captured_owner_counts=top.get('captured_owner_counts')", b"complete_owner_counts=top.get('complete_owner_counts')", 1,
         'actual complete historical-group report field'),
        (b"'PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2537'", repr(STATUS).encode(), 1,
         'only the full original-group plus complete pure replay success state'),
        (b"          and max(after['total_new_logical_bytes']",
         b"          and report['native_execution_result']['actual_cases']==({'bool27':27,'integral24':24}[a.suite])\n"
         b"          and report['native_execution_result']['complete_owner_counts']['sessions']==({'bool27':36,'integral24':29}[a.suite])\n"
         b"          and max(after['total_new_logical_bytes']", 1,
         'complete cases and every original native session, never a partial result'),
    ]
    body, proof = u.edited(raw, edits, allowed_functions={'resources', 'guard', 'main'})
    proof.update(schema='heptatorch.common2699.original-group-resource-whole-inverse.v1',
                 original_file=str(ORIGINAL), complete_original_supervisor_recovered=True,
                 original_native_pure_numeric_owner_or_rollback_predicates_modified=False,
                 automatic_wait_or_start_added=False, partial_group_results_accepted=False,
                 distinct_resource_profile=True, original76_resource_profile_execution_claimed=False)
    return body, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--suite', choices=('bool27', 'integral24'), required=True)
    for name in ('build-report', 'binding-config', 'output', 'control-directory', 'frozen-package'):
        parser.add_argument('--' + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan', action='store_true')
    mode.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    u.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'isolated original assertions and no bytecode/site writes')
    outer, config = args.build_report.resolve(strict=True), args.binding_config.resolve(strict=True)
    output, control = args.output.absolute(), args.control_directory.absolute()
    u.need(output.parent == control.parent == ROOT.parent and output != control and not output.exists()
           and output.name.startswith('legacy2699-' + args.suite + '-')
           and control.name.startswith('legacy2699-' + args.suite + '-')
           and not output.is_relative_to(outer.parent), 'fresh bounded roots outside all immutable inputs')
    frozen_raw = u.read(args.frozen_package.resolve(strict=True), FROZEN_SHA)
    frozen = json.loads(frozen_raw)
    expected = {str(ROOT / row['path']): {key: row[key] for key in ('bytes', 'sha256')} for row in frozen['files']}
    u.need(len(expected) == 9 and all(Path(path).parent == CORE for path in expected), 'entire explicit nine-file core')
    for path, pin in expected.items(): u.need(u.identity(u.read(path, pin['sha256'])) == pin, 'whole frozen producer')
    body, inverse = derive()
    control.mkdir(exist_ok=False)
    (control / 'resource-derived.py').write_bytes(body)
    (control / 'resource-inverse.json').write_bytes((json.dumps(inverse, indent=2, sort_keys=True) + '\n').encode())
    own = dict(wrapper=u.identity(u.read(Path(__file__).resolve())), original=u.identity(u.read(ORIGINAL, ORIGINAL_SHA)),
               derived=u.identity(body), complete_inverse=inverse,
               frozen_package=u.identity(frozen_raw), binding_configuration=u.identity(u.read(config)))
    module = u.module(body, control / 'resource-derived.py', 'common2699_complete_resource_supervisor',
        dict(SELECTED_ROOT=ROOT, SELECTED_APPLICATION=outer.parent, SELECTED_OUTPUT=output,
             SELECTED_CONTROL=control, SELECTED_SUITE=args.suite, SELECTED_BINDING_CONFIG=config,
             EXPECTED_SOURCE_FILES=expected, RESOURCE_WRAPPER_BINDING=own))
    if args.plan:
        current = module.resources()
        plan = dict(schema='heptatorch.common2699.original-group-resource-plan.v1',
            status='PLAN_ONLY_NO_NATIVE_EXECUTION', suite=args.suite, resources=current,
            resource_blocker=module.guard(current, initial=True), source_inverse=own,
            startup_output_free_bytes=900000000, startup_MemAvailable_bytes=2000000000,
            running_output_and_memory_reserve_bytes=512 * 1024 * 1024,
            cumulative_group_output_cap_bytes=250 * 1024 * 1024,
            early_stop_bytes=225 * 1024 * 1024, automatic_wait_or_start=False,
            source_only=True, native_executed=False, Torch_executed=False,
            argv=[sys.executable, '-I', '-S', '-B', str(CORE / 'run.py'), '--suite', args.suite,
                  '--binding-config', str(config), '--repository', str(ROOT), '--original-repository', str(ROOT),
                  '--build-report', str(outer), '--output', str(output)])
        (control / 'plan.json').write_bytes((json.dumps(plan, indent=2, sort_keys=True) + '\n').encode())
        print(json.dumps({k: plan[k] for k in ('status', 'suite', 'resources', 'resource_blocker')}))
        return 0
    sys.argv = [str(control / 'resource-derived.py'), '--suite', args.suite, '--output', str(output)]
    return module.main()


if __name__ == '__main__': raise SystemExit(main())
