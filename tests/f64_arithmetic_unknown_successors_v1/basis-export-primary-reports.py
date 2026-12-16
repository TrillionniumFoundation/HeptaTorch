#!/usr/bin/env python3
"""Preserve complete primary reports, all suite process records and complete streams."""
import argparse,base64,gzip,hashlib,json,stat
from pathlib import Path
BASE=Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1')
SOURCE='f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
IMAGE='f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'
COUNTS={'public_f64_arithmetic':2541,'same_f64_arithmetic':5088}
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary unique complete report')
    raw=p.read_bytes();b=p.lstat();fields=lambda r:(r.st_dev,r.st_ino,r.st_mode,r.st_size,r.st_mtime_ns,r.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'whole stable immutable original report');return raw
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--family',choices=tuple(COUNTS),required=True)
    args=p.parse_args();family=args.family;count=COUNTS[family];root=BASE/'preflight'/family;execution=root/'execution-v1'
    roles={'suite':execution/'report.json','native':execution/'native/report.json',
        'inline-physical':execution/'native/physical-qualification.json','independent-pure':execution/'pure/report.json',
        'actual-reference':execution/'reference/report.json','source-preflight':root/'source-preflight.json',
        'admission-config':root/'admission-config.json','initial-complete-build':BASE/'preflight/complete-build-before.json',
        'final-complete-build':execution/'complete-build-after.json','private-before':execution/'private-before.json',
        'private-after':execution/'private-after.json',
        'driver-inverse':root/'derivations'/(family+'-source-inverse.json'),
        'reader-inverse':root/'derivations'/(family+'-reader-inverse.json')}
    raw={name:read(path) for name,path in roles.items()};v={name:json.loads(b) for name,b in raw.items()}
    suite,native,inline,pure,reference=[v[k] for k in ('suite','native','inline-physical','independent-pure','actual-reference')]
    need(suite['status']=='PASS_COMPLETE_EXACT2504_ARITHMETIC_AND_INDEPENDENT_REPLAY'
        and suite['numerical_qualification'] is True and suite['original_nine_failures_reclassified'] is False
        and suite['private_before_after_equal'] is True and suite['fresh_actual_Torch_reference'] is True
        and suite['complete_current_build_unchanged'] is True and suite['all_inputs_unchanged'] is True,'complete actual pipeline')
    need(suite['native_report']==identity(raw['native']) and suite['pure_report']==identity(raw['independent-pure'])
        and suite['reference_report']==identity(raw['actual-reference'])['sha256'],'whole actual report bindings')
    need(native['status']=='PASS' and native['group']==family and native['cases']==native['expected_cases']==len(native['results'])==count
        and native['all_inputs_unchanged'] is True and not native['failures'] and native.get('error') is None
        and native['native_executed'] is True and native['Torch_executed'] is True and native['host_expected_values_computed'] is False,
        'complete original mathematical and resource population')
    need(all(row['status']=='PASS' and 'error' not in row for row in native['results']),'all original cases complete')
    label='PUBLIC2541' if count==2541 else 'SAME5088'
    need(pure['status']=='PASS_COMPLETE_NEW_'+label+'_U64MAX_ON_EXACT2504'
        and pure['numerical_qualification_PASS'] is True and not pure['original_native_failures']
        and pure['original_report']==identity(raw['native']) and pure['all_inputs_unchanged'] is True
        and pure['native_executed'] is False and pure['Torch_executed'] is False and not pure['process_launch_attempts'],
        'whole separate pure reader')
    need(inline==pure['original_qualifier_result'] and inline['physical_replay'] is True
        and inline['cases']==inline['native_sessions']==count and inline['native_executed_by_qualifier'] is False
        and inline['Torch_executed_by_qualifier'] is False,'entire original independent qualifier agrees')
    need(pure['counts']==suite['counts'] and pure['counts']['cases']==pure['counts']['passed_cases']==count
        and pure['counts']['failed_cases']==0 and pure['counts']['frames']==native['frames']
        and pure['counts']['owner_snapshots']==native['owner_reads'] and pure['counts']['assertions']==native['checks'],
        'all measured physical counts agree')
    need(reference['cases']==len(reference['rows'])==count and reference['failures']==[]
        and identity(raw['actual-reference'])['sha256']==native['reference_sha256']==inline['reference_sha256'],
        'entire actual fixed-wheel reference is bound')
    need(raw['private-before']==raw['private-after'] and raw['initial-complete-build']==raw['final-complete-build'],
        'complete source build and reference environment before-after bytes equal')
    need(all(v[k]['source_sha256']==SOURCE and v[k]['native_sha256']==IMAGE for k in ('suite','native','independent-pure','initial-complete-build','final-complete-build')),
        'only the exact actually executed image')
    processes=[('reference',execution/'reference-execution')]+[(stage,execution/'processes'/stage)
        for stage in ('private-before','private-after','native','independent-pure')]
    stage_receipts={row['stage']:row['receipt'] for row in suite['stages']}
    need(set(stage_receipts)=={name for name,_ in processes},'complete original suite process population')
    for name,directory in processes:
        for filename in ('request.json','process.json','runner.json','runner.stdout','runner.stderr'):
            role='process-'+name+'-'+filename;roles[role]=directory/filename;raw[role]=read(roles[role])
        receipt=json.loads(raw['process-'+name+'-process.json'])
        need(receipt==stage_receipts[name]==json.loads(raw['process-'+name+'-runner.json']) and receipt['exit_code']==0
            and receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
            and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error')
            and not receipt['cleanup_errors'] and not receipt['terminated_process_groups'] and not receipt['running_descendants_after_cleanup'],
            'actual clean terminal process '+name)
        for stream in ('stdout','stderr'):
            b=raw['process-'+name+'-runner.'+stream]
            need(identity(b)==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'complete process stream '+name)
        need(not raw['process-'+name+'-runner.stderr'],'complete empty actual stderr')
    originals=[dict(role=role,path=str(roles[role]),original=identity(b),content_base64=base64.b64encode(b).decode()) for role,b in raw.items()]
    decoded=encoded(dict(schema='heptatorch.exact2504.arithmetic.complete-primary-originals.v1',family=family,originals=originals))
    zipped=gzip.compress(decoded,compresslevel=9,mtime=0);transport=base64.b64encode(zipped)+b'\n'
    recovered=json.loads(gzip.decompress(base64.b64decode(transport[:-1],validate=True)))
    need(all(base64.b64decode(row['content_base64'],validate=True)==raw[row['role']] for row in recovered['originals']),
        'lossless entire original bytes roundtrip')
    need(all(read(roles[role])==b for role,b in raw.items()),'all original files unchanged after full capture')
    index=dict(schema='heptatorch.exact2504.arithmetic.complete-primary-qualification.v1',
        status='PASS_COMPLETE_ARITHMETIC_AND_INDEPENDENT_REPLAY',family=family,cases=count,
        source_sha256=SOURCE,native_sha256=IMAGE,counts=pure['counts'],original_qualifier=inline,
        complete_files_read=pure['complete_files_read'],complete_file_bytes=pure['complete_file_bytes'],
        complete_Owner_archives=pure['complete_captured_Owner_archives'],
        complete_Owner_logical_bytes=pure['complete_captured_Owner_logical_bytes'],
        complete_reference_file_count=len(pure['complete_reference_file_inventory']),
        complete_private_before_after_equal=True,complete_build_before_after_equal=True,
        old_unknown_opcode=125,new_unknown_opcode=(1<<64)-1,unknown_expected_status=4,
        original_failed_2350_reports_reclassified=False,arithmetic_expected_values_and_resource_predicates_unchanged=True,
        source_gate_commit='cc2167748374f0c17d0560af4e6cd276ffb27582',
        originals=[{k:v for k,v in row.items() if k!='content_base64'} for row in originals],
        original_files=len(originals),original_bytes=sum(len(b) for b in raw.values()),
        bundle=dict(filename='complete-primary-originals.json.gz.base64',transport=identity(transport),compressed=identity(zipped),decoded=identity(decoded)),
        raw_native_files_path=str(execution/'native'),raw_reference_path=str(execution/'reference'),
        scope='All listed primary report/config/inverse bytes and all five suite process records/streams are included. Per-case raw Owner/request/response files and installed private wheel members remain at their bound execution paths; this envelope does not claim their raw-byte archival.',
        all35_qualified=False,default_runtime_promotion_qualified=False,full_pytorch_rewrite_complete=False)
    out=BASE/('complete-export-'+family+'-v1');out.mkdir(exist_ok=False)
    (out/'complete-primary-originals.json.gz.base64').write_bytes(transport);(out/'qualification-index.json').write_bytes(encoded(index))
    print(json.dumps(dict(status=index['status'],family=family,original_files=len(originals),original_bytes=index['original_bytes'],
        transport=identity(transport),index=identity(encoded(index)))),flush=True)
if __name__=='__main__':main()
