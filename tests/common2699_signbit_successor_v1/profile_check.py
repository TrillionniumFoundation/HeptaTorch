#!/usr/bin/env python3
"""Execute the complete original profile and actual three-build reader, without HIA or Torch.

The repository is required to contain only declared source inputs when invoked
by the isolated closure preparation. Original build reports may still name the
original physical source root; those reads must match the same declared bytes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import binding as b
import derive

WORKFLOW = '.github/workflows/hia-common2699-signbit97-successor.yml'
RUNTIME_INPUTS = {
    'build/pytorch-reference-wheel.whl': {
        'bytes': 209530490,
        'sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
    },
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('build-report', 'base-build-report', 'common-build-report', 'donor-parent-source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--bound-source-root', type=Path)
    a = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'complete original predicates in an isolated interpreter')
    out = a.output.resolve();out.mkdir(parents=True, exist_ok=False)
    (out / 'derivations').mkdir()
    paths = json.loads(b.read(ROOT / WORKFLOW))['on']['push']['paths']
    b.need(isinstance(paths, list) and paths and len(paths) == len(set(paths))
           and all(isinstance(n, str) and not Path(n).is_absolute() and '..' not in Path(n).parts
                   and not any(c in n for c in '*?[') for n in paths),
           'the final actual workflow declares individual ordinary input files')
    declared = {n: b.identity(b.read(ROOT / n)) for n in sorted(paths)}
    declared_raw = (json.dumps(declared, sort_keys=True, indent=2) + '\n').encode()
    (out / 'declared-inputs-before.json').write_bytes(declared_raw)
    # The original profile reads this complete official archive through the
    # original custody.source_files(). The preceding hosted reference stages
    # create it; it is an explicit immutable runtime input, never a Git file.
    runtime_before = {n: b.identity(b.read(ROOT / n)) for n in sorted(RUNTIME_INPUTS)}
    b.need(runtime_before == RUNTIME_INPUTS, 'complete exact original generated runtime inputs')
    b.dump(out / 'declared-runtime-inputs-before.json', runtime_before)
    admitted_inputs = dict(declared, **runtime_before)
    source_roots = [ROOT.resolve()]
    if a.bound_source_root is not None:
        physical = a.bound_source_root.resolve(strict=True)
        b.need(physical != ROOT.resolve(), 'an external source root must be distinct')
        source_roots.append(physical)
    outer, parent, common, donor = [p.resolve(strict=True) for p in
        (a.build_report, a.base_build_report, a.common_build_report, a.donor_parent_source)]
    build_roots = [p.parent for p in (outer, parent, common)]
    read_paths = set()
    child_requests = []
    active = True
    old_cache_prefix = sys.pycache_prefix
    absent_cache_prefix = out / 'absent-bytecode-cache'
    b.need(not absent_cache_prefix.exists(), 'fresh absent bytecode cache namespace')
    # -B prohibits writes but can still read an existing .pyc at the original
    # build source root. An absent explicit prefix forces the original loader
    # to read the complete declared .py source instead.
    sys.pycache_prefix = str(absent_cache_prefix)

    def audit(event, arguments):
        if not active:
            return
        if event in ('subprocess.Popen', 'os.exec', 'os.posix_spawn', 'os.system'):
            child_requests.append(dict(event=event, arguments=repr(arguments)))
            raise RuntimeError('profile closure must not execute HIA, Torch, or another child')
        if event != 'open' or not arguments or not isinstance(arguments[0], (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(arguments[0])).absolute()
        if any(path.is_relative_to(root) for root in build_roots):
            return
        for root in source_roots:
            if not path.is_relative_to(root):
                continue
            relative = str(path.relative_to(root))
            # Importlib may first look for a .pyc which does not exist under -B.
            if '__pycache__' in path.parts and path.suffix == '.pyc' and not path.exists():
                return
            b.need(relative in admitted_inputs, 'undeclared actual repository read: ' + relative)
            mode = arguments[1] if len(arguments) > 1 else None
            flags = arguments[2] if len(arguments) > 2 else 0
            b.need(not (isinstance(mode, str) and any(c in mode for c in 'wax+'))
                   and not (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)),
                   'the actual profile must not write any frozen source input')
            read_paths.add(str(path))

    sys.addaudithook(audit)
    report = dict(schema='heptatorch.common2699.signbit97.complete-profile-closure.v1',
                  status='FAIL', source_sha256=b.SOURCE, native_sha256=b.IMAGE,
                  native_executed=False, Torch_executed=False, compiler_executed=False,
                  numerical_qualification_granted=False, original_expected4_predicates_modified=False)
    started = time.monotonic()
    try:
        source_check_path = HERE / 'check.py'
        source_check = b.s.module(b.read(source_check_path), source_check_path,
                                 'signbit97_complete_original_source_checks')
        saved_arguments = sys.argv[:]
        try:
            sys.argv[:] = [str(source_check_path), '--output', str(out / 'source-inverses')]
            source_check.main()
        finally:
            sys.argv[:] = saved_arguments
        before = b.source_census()
        b.need(all(str(Path(p).relative_to(ROOT)) in declared for p in before),
               'the full current and historical source census belongs to the declared workflow input set')
        config = b.make_build_config(out, outer, parent, common, donor)
        # Original portable receipts contain the original absolute producer
        # paths. Execute that unchanged reader at its actual source location;
        # the audit hook still requires every read to equal a declared file.
        build_source_root = a.bound_source_root.resolve(strict=True) if a.bound_source_root else ROOT
        path = build_source_root / 'tests/common2699_original35_v1/build_recheck.py'
        rechecker = b.s.module(b.read(path), path, 'signbit97_actual_complete_build_reader')
        b.need(rechecker.image.ROOT.resolve() == build_source_root,
               'the entire original build reader retains its actual physical producer root')
        proof = rechecker.recheck(config, outer)
        before_path = out / 'complete-build-before.json'
        b.dump(before_path, proof)
        context_path = out / 'context.json'
        b.dump(context_path, dict(schema='heptatorch.common2699.signbit97.context.v1',
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, producers=b.source_census(),
            outer_build_report=dict(path=str(outer), **b.identity(b.read(outer))),
            complete_build_before=dict(path=str(before_path), **b.identity(b.read(before_path))),
            build_inputs=dict(path=str(config), **b.identity(b.read(config)))))
        context = b.Context(context_path)
        native_raw = b.read(context.build / 'build.json')
        expected = json.loads(native_raw)
        profiles = []
        for name in ('original', 'original127', 'successor'):
            gate, derivation = derive.load(context, name)
            inputs = gate.Inputs()
            actual = gate.profile(ROOT, context.build, b.sha(native_raw), inputs)
            b.need(actual == expected and actual['source_sha256'] == b.SOURCE
                   and actual['native_sha256'] == b.IMAGE,
                   'the complete original profile returns the actual fully admitted2699 build')
            inputs.recheck()
            entry = dict(profile=name, complete_original_profile_returned=True,
                         whole_runner_inverse=derivation, complete_original_inputs=inputs.records,
                         actual_native_build=dict(path=str(context.build/'build.json'), **b.identity(native_raw)))
            b.dump(out / (name + '-complete-profile.json'), entry)
            profiles.append(entry)
        b.need(b.source_census() == before and not child_requests,
               'every source unchanged and no child execution during actual profile checks')
        b.need(not absent_cache_prefix.exists(), 'no cached Python producer read or written')
        for path_name in sorted(read_paths):
            path = Path(path_name)
            root = next(root for root in source_roots if path.is_relative_to(root))
            relative = str(path.relative_to(root))
            b.need(b.identity(b.read(path)) == admitted_inputs[relative],
                   'every actual repository read is the complete declared source bytes')
        after = {n: b.identity(b.read(ROOT / n)) for n in sorted(paths)}
        b.need(after == declared, 'the entire final declared repository is unchanged')
        runtime_after = {n: b.identity(b.read(ROOT / n)) for n in sorted(RUNTIME_INPUTS)}
        b.need(runtime_after == runtime_before, 'every complete original runtime input is unchanged')
        b.dump(out / 'declared-runtime-inputs-after.json', runtime_after)
        manifest = json.loads(b.original('tools/current_runtime/source/manifest.json'))
        b.need(manifest['runtime']['functions'] == 800
               and manifest['runtime']['sha256'] == b.image.base.ANCESTOR,
               'the original profile manifest remains the exact historical800 source dependency')
        report.update(status='PASS_COMPLETE_ORIGINAL_PROFILE_AND_ACTUAL_THREE_BUILD_ADMISSION',
            complete_profile_calls=3, profiles=[dict(profile=p['profile'],
                report=dict(path=str(out/(p['profile']+'-complete-profile.json')),
                            **b.identity(b.read(out/(p['profile']+'-complete-profile.json'))))) for p in profiles],
            complete_three_build_admission=dict(path=str(before_path), **b.identity(b.read(before_path))),
            actual_complete_build_files=proof['complete_files_rechecked'],
            declared_source_files=len(declared), all_declared_sources_unchanged=True,
            declared_runtime_inputs=runtime_before, all_declared_runtime_inputs_unchanged=True,
            generated_runtime_inputs_are_original_fixed_reference_bytes=True,
            declared_source_census_sha256=b.sha(declared_raw), actual_repository_reads=sorted(read_paths),
            actual_repository_read_count=len(read_paths), source_roots=[str(p) for p in source_roots],
            whole_original_build_reader_source_root=str(build_source_root),
            whole_original_build_receipt_path_predicates_preserved=True,
            original_loader_used_complete_python_sources=True,
            bytecode_cache_read_or_written=False,
            historical800_manifest_is_dependency_only=True, historical800_new_runtime_qualification=False,
            no_native_or_reference_process_executed=True)
    except BaseException as error:
        report['error'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        report['actual_repository_reads_before_failure'] = sorted(read_paths)
        raise
    finally:
        active = False
        sys.pycache_prefix = old_cache_prefix
        report['forbidden_child_requests'] = child_requests
        report['elapsed_seconds'] = time.monotonic() - started
        b.dump(out / 'report.json', report)
        print(json.dumps({k: report.get(k) for k in ('status', 'complete_profile_calls', 'actual_complete_build_files', 'error')}, sort_keys=True), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
