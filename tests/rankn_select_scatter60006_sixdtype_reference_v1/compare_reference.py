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
    s.need(report['schema']=='heptatorch.select-scatter60006.sixdtype.reference.v1' and report['status']=='CAPTURED_PINNED_TORCH_SELECT_SCATTER356'
           and report['cases']==178 and report['calls']==356
           and report['accepted_recipes']==130 and report['accepted_lifecycles']==260
           and report['separate_control_recipes']==48 and report['separate_control_lifecycles']==96 and report['pid']==receipt['pid']
           and report['population_sha256']==cases.digest(cases.plan()) and report['native_executed'] is False,
           'own actual original130 plus48 reference population')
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
    expected={'tests/rankn_select_scatter60006_sixdtype_reference_v1/'+name for name in ('reference.py','reference_case.py','cases.py','public_arguments.py','plan.json')}
    expected|={'tests/rankn_f64_binary_v1/reference_identity.py','tests/rankn_float_copysign_v1/reference_environment.py',
        'tests/rankn_half_arithmetic_v1/private_inventory.py','tests/pinned_reference_custody.py','compatibility/pytorch-official-wheel-members.json'}
    s.need(set(report['sources'])==expected,'complete source population for actual worker')
    for rel,fact in report['sources'].items():
        inp.read(root/rel,fact);s.need(pin.file_identity(root/rel)==fact,'complete current original producer identity')
    s.need(report['environment_verifier_sha256']=='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
           and report['private_inventory_verifier_sha256']=='290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772','unchanged complete environment readers')
    raw=inp.read(directory/'observations.jsonl.gz',report['observations'])
    rows=[json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
    s.need(len(rows)==356,'every original reference lifecycle row')
    return rows,report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'reference-capture', 'production-root', 'output'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--reference-source-lock-sha256', required=True)
    a = p.parse_args()
    s = load(HERE/'support.py', 'scatter_compare_io')
    cases = load(HERE/'cases.py', 'scatter_original_cases')
    public = load(HERE/'public_arguments.py', 'scatter_public_arguments')
    numeric = load(HERE/'numeric.py', 'scatter_unchanged_numeric')
    records = load(HERE/'reference_records.py', 'scatter_actual_records')
    core = load(HERE/'comparison_core.py', 'scatter_strict_comparison')
    admission = load(HERE/'native_admission.py', 'scatter_retained_admission')
    inp = s.Inputs()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'pure strict comparison under Python -I -S -B')
    official, report = reference(a.reference_capture.resolve(strict=True), a.repository.resolve(strict=True),
                                a.reference_source_lock_sha256, inp, s, cases)
    native, frames, original = admission.admit(a.production_root, inp, s, cases)
    result = core.compare(native, official, frames, cases, public, numeric, records, report, s.need)
    inp.recheck()
    result.update(schema='heptatorch.select-scatter60006.sixdtype-strict-reference-comparison.v1',
                  native_originals=original, actual_reference_report=report, inputs=inp.rows)
    s.save(a.output, result)
    print(json.dumps({k:result[k] for k in ('status','accepted_lifecycles','separate_control_lifecycles',
        'lifecycles','snapshots','fields','relations','relation_values','shared_public_error_comparisons',
        'Version_exceptions')},sort_keys=True))
    s.need(result['complete'] and not result['differences'], 'all original17 fields, raw bits, ordered relations and shared errors')


if __name__=='__main__':main()
