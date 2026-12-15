#!/usr/bin/env python3
"""Pure complete-custody, strict17, numeric and public-error comparison."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
def load(path,name):
    q=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m

def reference(capture,root,source_lock_sha,inp,s,cases):
    lock_raw=inp.read(HERE/'reference-source-lock.json');s.need(s.sha(lock_raw)==source_lock_sha,'exact reference code contract')
    lock=json.loads(lock_raw)
    for group,base in [('local',HERE),('repository',root)]:
        for relative,fact in lock[group].items():inp.read(base/relative,fact)
    record=json.loads(inp.read(capture/'records.json'));present=s.census(capture);present.pop('records.json')
    s.need(record['files']==present,'every original reference output byte and mode; no hidden alias or extra file')
    for rel,fact in present.items():inp.read(capture/rel,fact)
    receipt=json.loads(inp.read(capture/'runner.json'));sup=json.loads(inp.read(capture/'capture.json'))
    startup=json.loads(inp.read(capture/'inputs.json'));directory=capture/'reference'
    report=json.loads(inp.read(directory/'report.json'))
    stdout=inp.read(capture/'runner.stdout');stderr=inp.read(capture/'runner.stderr')
    s.need(sup['runner']==receipt and receipt['argv']==startup['child_argv'] and receipt['timeout_seconds']==900
           and receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
           and not stderr and receipt['stdout_bytes']==len(stdout) and receipt['stdout_sha256']==s.sha(stdout)
           and receipt['stderr_bytes']==0 and receipt['stderr_sha256']==s.sha(stderr)
           and not any(receipt.get(k) for k in ('timed_out','forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),
           'whole original child command, terminal, both raw streams and original process-tree cleanup')
    for path,fact in startup['source_inputs'].items():inp.read(path,fact)
    s.need(sup['reference_report']==dict(bytes=len(inp.read(directory/'report.json')),sha256=s.sha(inp.read(directory/'report.json'))),
           'actual producer report bound by original supervisor')
    pin=load(root/'tests/rankn_f64_binary_v1/reference_identity.py','narrow_fixed_torch_identity')
    inv=load(root/'tests/rankn_half_arithmetic_v1/private_inventory.py','narrow_original_inventory_validation')
    s.need(report['schema']=='heptatorch.slice-backward60004.reference.v1' and report['status']=='CAPTURED_PINNED_TORCH_SLICE_BACKWARD132'
           and report['cases']==132 and report['calls']==264 and report['pid']==receipt['pid']
           and report['population_sha256']==cases.digest(cases.cases()) and report['native_executed'] is False,
           'own actual fixed132 reference population')
    s.need(json.loads(stdout.splitlines()[-1])=={k:report[k] for k in ('status','cases','calls','snapshots','fields','captured_exceptions','population_sha256')},'literal complete final stdout projection')
    s.need(report['torch_version']==pin.TORCH_VERSION and report['torch_git']==pin.TORCH_GIT
           and report['cpu_capability']=='AVX2' and report['threads']==report['interop_threads']==1,
           'original official Torch commit and single-thread CPU capability')
    wheel=report['wheel'];s.need(wheel['wheel']['bytes']==pin.WHEEL_BYTES and wheel['wheel']['sha256']==pin.WHEEL_SHA,'whole immutable official wheel')
    s.need(set(wheel['members'])==set(report['package'])==set(pin.MEMBERS),'all original loaded core members')
    whole=report['environment_before'];s.need(whole==report['environment_after'] and report['complete_environment_unchanged'] is True
           and whole['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
           and whole['wheel_members']==12567 and whole['wheel_member_bytes']==751277549
           and all(whole[k] is True for k in ('public_installation_not_reused','all_regular_files','all_single_link',
               'all_private_inodes_unique','complete_wheel_member_bytes_and_modes_verified','original_immutable_member_and_installed_mode_predicates_used'))
           and whole['original_custodian_sha256']=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e',
           'full original private12567 byte/mode/inode predicates before and after')
    prefix=Path(whole['prefix'])
    s.need(report['executable']==str(prefix/'bin/python3.12') and report['private_interpreter_verified'] is True
           and report['interpreter_prefix']==str(prefix) and report['torch_package_path']==str(prefix/'lib/python3.12/site-packages/torch/__init__.py')
           and report['lock']['path']==str(prefix/'strict-oracle.lock') and report['lock']['flock']=='LOCK_EX|LOCK_NB'
           and report['lock']['held_before_torch_import'] is True,'private Python/import and original exclusive lock domain')
    for name,(size,digest) in pin.MEMBERS.items():
        s.need(wheel['members'][name]==dict(bytes=size,sha256=digest)
               and report['package'][name]['bytes']==size and report['package'][name]['sha256']==digest
               and Path(report['package'][name]['path']).is_relative_to(prefix),'exact actual loaded official member')
    names={'copied-environment-manifest.json','private-installation-before.json','private-installation-after.json'}
    s.need(set(report['private_inventory_files'])==names,'complete three actual environment inventories')
    saved={name:inp.read(directory/name,report['private_inventory_files'][name]) for name in names}
    before=inv.document(saved['private-installation-before.json']);after=inv.document(saved['private-installation-after.json'])
    s.need(before==after,'all12567 original physical identities exactly unchanged')
    inv.validate(before,saved['copied-environment-manifest.json'],whole,root)
    inv.validate(after,saved['copied-environment-manifest.json'],report['environment_after'],root)
    s.need(s.sha(saved['copied-environment-manifest.json'])==report['copied_manifest']['sha256']==whole['copied_manifest_sha256'],
           'whole original private-copy provenance')
    expected={'tests/rankn_slice_backward60004_corrected2364_reference_v1/'+name for name in ('reference.py','reference_case.py','cases.py','public_arguments.py')}
    expected|={'tests/rankn_f64_binary_v1/reference_identity.py','tests/rankn_float_copysign_v1/reference_environment.py',
        'tests/rankn_half_arithmetic_v1/private_inventory.py','tests/pinned_reference_custody.py','compatibility/pytorch-official-wheel-members.json'}
    s.need(set(report['sources'])==expected,'complete source population for actual worker')
    for rel,fact in report['sources'].items():
        inp.read(root/rel,fact);s.need(pin.file_identity(root/rel)==fact,'complete current original producer identity')
    s.need(report['environment_verifier_sha256']=='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
           and report['private_inventory_verifier_sha256']=='290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772','unchanged complete environment readers')
    raw=inp.read(directory/'observations.jsonl.gz',report['observations'])
    rows=[json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    s.need(len(rows)==264,'every original reference lifecycle row')
    return rows,report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'reference-capture', 'production-root', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--reference-source-lock-sha256', required=True)
    a = p.parse_args()
    s = load(HERE / 'support.py', 'slice_compare_io')
    cases = load(HERE / 'cases.py', 'slice_compare_cases')
    public = load(HERE / 'public_arguments.py', 'slice_compare_public_arguments')
    numeric = load(HERE / 'numeric.py', 'slice_compare_numeric')
    admission = load(HERE / 'native_admission.py', 'slice_compare_retained_native')
    inp = s.Inputs()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'pure comparison under actual Python -I -S -B')
    official, report = reference(a.reference_capture.resolve(strict=True), a.repository.resolve(strict=True),
                                a.reference_source_lock_sha256, inp, s, cases)
    native_rows, native_frames, native_admission = admission.admit(a.production_root, inp, s, cases)
    s.need(len(native_rows) == len(official) == 264
           and report['operator_schema'] == public.OPERATOR_SCHEMA,
           'exact native and official populations and public operator declaration')
    differences, domain_observations, step_domain_observations = [], [], []
    fields = snapshots = relations = empty_relations = shared_errors = 0
    numeric_summary = dict(snapshots=0, elements=0, numeric_equal=0, bitwise_equal=0,
                           nan_pairs=0, signed_zero_bit_differences=0, finite_difference_overflows=0, finite_max_abs_error=0.0)
    samples = cases.cases()
    for index, (n, t) in enumerate(zip(native_rows, official)):
        sample = samples[index // 2]
        s.need(n['input'] == t['input'] == sample
               and n['input_sha256'] == t['input_sha256'] == cases.digest(sample)
               and n['release_order'] == t['release_order'] == cases.RELEASE_ORDERS[index % 2],
               'same complete original recipe and release order')
        s.need(t['operator_schema'] == public.OPERATOR_SCHEMA, 'same public operator in every lifecycle')
        if t['status'] != 'captured':
            differences.append(dict(index=index, field='actual_reference_exception', native=n['status'], reference=t))
            continue
        s.need(len(n['observations']) == len(t['observations']) == 5
               and t['snapshots'] == n['snapshots'] == 8 and t['fields'] == n['fields'] == 136,
               'all five lifecycle stages and eight complete snapshots')
        for ns, ts in zip(n['observations'], t['observations']):
            s.need(ns['stage'] == ts['stage'] and set(ns['snapshots']) == set(ts['snapshots'])
                   and set(ts['snapshots']) == set(ts['identities']), 'exact stage and live tensor population')
            for name, nv in ns['snapshots'].items():
                tv = ts['snapshots'][name]
                s.need(set(nv) == set(tv) == set(cases.FIELDS), 'all17 actual fields without normalization')
                snapshots += 1
                for field in cases.FIELDS:
                    fields += 1
                    if nv[field] != tv[field]:
                        differences.append(dict(index=index, stage=ns['stage'], tensor=name,
                                                field=field, native=nv[field], reference=tv[field]))
                numerical = numeric.compare(nv, tv)
                numeric_summary['snapshots'] += 1
                for key in ('elements', 'numeric_equal', 'bitwise_equal', 'nan_pairs', 'signed_zero_bit_differences', 'finite_difference_overflows'):
                    numeric_summary[key] += numerical[key]
                numeric_summary['finite_max_abs_error'] = max(numeric_summary['finite_max_abs_error'],
                                                               numerical['finite_max_abs_error'])
                for delta in numerical['differences']:
                    differences.append(dict(index=index, stage=ns['stage'], tensor=name,
                                            field='numeric_value', detail=delta))
            if len(ts['identities']) == 2:
                x, y = ts['identities'].values()
                s.need(set(x) == set(y) == {'python_object', 'storage_data_ptr', 'storage_bytes'},
                       'read-only public object and storage-address observations')
                relations += 1
                if x['python_object'] == y['python_object']:
                    differences.append(dict(index=index, stage=ts['stage'], field='distinct_public_objects', reference=ts['identities']))
                if x['storage_bytes'] and y['storage_bytes']:
                    if x['storage_data_ptr'] == y['storage_data_ptr']:
                        differences.append(dict(index=index, stage=ts['stage'], field='independent_nonempty_storage', reference=ts['identities']))
                else:
                    empty_relations += 1
        expected_errors = public.recipes(sample)
        s.need(len(t['errors']) == len(expected_errors), 'all ordinary public argument observations')
        unchanged_digest = cases.digest(t['observations'][3]['snapshots'])
        for observed, wanted in zip(t['errors'], expected_errors):
            s.need(observed['input'] == wanted, 'entire original public argument recipe')
            original = None
            if wanted['relation'] == public.STEP_DOMAIN:
                s.need(wanted['native_status'] is None and 'refuse-' + wanted['name'] not in native_frames[index],
                       'the step-stride boundary has no retained native frame or invented native status')
            else:
                original = native_frames[index]['refuse-' + wanted['name']]
                s.need(original['observed_status'] == original['expected_status'] == wanted['native_status']
                       and original['complete_owner_unchanged'] is True,
                       'same original public refusal frame and unchanged whole native Owner')
            if not observed['live_tensors_unchanged'] or observed['live_before_sha256'] != unchanged_digest or observed['live_after_sha256'] != unchanged_digest:
                differences.append(dict(index=index, field='public_error_live_tensor_mutation', reference=observed))
            if wanted['relation'] == public.STEP_DOMAIN:
                step_domain_observations.append(dict(index=index, native_status=None,
                    native_frame_present=False, public_observation=observed, equivalence_claimed=False))
                continue
            if wanted['relation'] == public.DOMAIN:
                domain_observations.append(dict(index=index, native_status=original['observed_status'],
                                                public_observation=observed, equivalence_claimed=False))
                continue
            shared_errors += 1
            if observed['status'] != 'error' or observed.get('exception_type') != wanted['expected_exception']:
                differences.append(dict(index=index, field='public_error_semantics', name=wanted['name'],
                                        native_status=original['observed_status'],
                                        expected_exception=wanted['expected_exception'], actual=observed))
            s.need(observed['status'] == 'returned' or isinstance(observed.get('message'), str),
                   'original public exception text retained verbatim')
        if not t['first_public_object_released'] or not t['all_public_objects_released']:
            differences.append(dict(index=index, field='original_public_object_release', reference=t))
    coverage = public.coverage(samples)
    complete = (fields == 35904 and snapshots == 2112 and numeric_summary['snapshots'] == 2112
                and shared_errors == coverage['shared_error_observations']
                and len(domain_observations) == coverage['rank65_domain_observations']
                and len(step_domain_observations) == coverage['step_stride_domain_observations'])
    if not complete:
        differences.append(dict(field='incomplete_comparison_population', fields=fields, snapshots=snapshots,
                                shared_errors=shared_errors, rank65=len(domain_observations),
                                step_stride=len(step_domain_observations)))
    inp.recheck()
    result = dict(schema='heptatorch.slice60004.strict-reference-comparison.v1',
        status='PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON' if not differences else 'FAIL_STRICT_REFERENCE_COMPARISON',
        recipes=132, lifecycles=264, snapshots=snapshots, fields=fields, expected_fields=35904,
        shared_public_error_comparisons=shared_errors, public_argument_coverage=coverage,
        rank65_outside_native_domain=domain_observations,
        step_stride_outside_native_domain=step_domain_observations,
        public_object_relations=relations, empty_storage_relations_observed_without_pointer_claim=empty_relations,
        numeric_comparison=numeric_summary, differences=differences,
        native_originals=native_admission, actual_reference_report=report,
        Version_exceptions=0, byte_normalization=False, numeric_tolerance=0,
        native_executed=False, Torch_executed=False, original_process_rerun=False,
        derivative_implemented=False, automatic_AD_qualified=False,
        whole_declaration_qualified=False, combined2364_qualified=False, inputs=inp.rows)
    s.save(a.output, result)
    print(json.dumps({k: result[k] for k in ('status', 'recipes', 'lifecycles', 'snapshots', 'fields',
                                            'shared_public_error_comparisons', 'Version_exceptions')}, sort_keys=True))
    s.need(not differences and complete, 'complete exact17, numeric and shared public-error comparison')


if __name__ == '__main__':
    main()
