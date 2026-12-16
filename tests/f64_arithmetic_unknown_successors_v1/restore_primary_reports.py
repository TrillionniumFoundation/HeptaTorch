#!/usr/bin/env python3
"""Restore complete arithmetic reports; execute neither Torch nor native code."""
import argparse,base64,gzip,hashlib,json,re
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('index','bundle','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();ib=a.index.read_bytes();tb=a.bundle.read_bytes();index=json.loads(ib)
    need(index['schema']=='heptatorch.exact2504.arithmetic.complete-primary-qualification.v1'
        and index['status']=='PASS_COMPLETE_ARITHMETIC_AND_INDEPENDENT_REPLAY','exact complete index')
    need(identity(tb)==index['bundle']['transport'] and tb.endswith(b'\n'),'whole transport')
    packed=base64.b64decode(tb[:-1],validate=True)
    need(base64.b64encode(packed)+b'\n'==tb and identity(packed)==index['bundle']['compressed'],'whole canonical compressed transport')
    decoded=gzip.decompress(packed);need(identity(decoded)==index['bundle']['decoded'],'whole decoded envelope')
    bundle=json.loads(decoded)
    need(bundle['schema']=='heptatorch.exact2504.arithmetic.complete-primary-originals.v1'
        and bundle['family']==index['family'],'same original population')
    records=[];raw={};paths=set()
    for row in bundle['originals']:
        role=row['role'];need(re.fullmatch(r'[A-Za-z0-9_.-]+',role) and role not in raw,'unique safe role')
        need(row['path'].startswith('/') and row['path'] not in paths,'unique absolute original path');paths.add(row['path'])
        data=row['content_utf8'].encode();need(identity(data)==row['original'],'entire original bytes: '+role)
        raw[role]=data;records.append({k:v for k,v in row.items() if k!='content_utf8'})
    need(records==index['originals'] and len(records)==index['original_files']==38
        and sum(map(len,raw.values()))==index['original_bytes'],'whole original census')
    value={role:json.loads(data) for role,data in raw.items() if not role.endswith(('.stdout','.stderr'))}
    suite,native,pure=[value[k] for k in ('suite','native','independent-pure')];reference=value['actual-reference'];inline=value['inline-physical']
    count={'public_f64_arithmetic':2541,'same_f64_arithmetic':5088}[bundle['family']]
    need(index['cases']==native['cases']==native['expected_cases']==len(native['results'])==count
        and native['status']=='PASS' and not native['failures'] and native.get('error') is None
        and all(r['status']=='PASS' and 'error' not in r for r in native['results']),'entire native population')
    need(suite['status']=='PASS_COMPLETE_EXACT2504_ARITHMETIC_AND_INDEPENDENT_REPLAY'
        and suite['numerical_qualification'] is True and suite['all_inputs_unchanged'] is True
        and suite['original_nine_failures_reclassified'] is False,'actual complete suite')
    need(suite['native_report']==identity(raw['native']) and suite['pure_report']==identity(raw['independent-pure'])
        and suite['reference_report']==identity(raw['actual-reference'])['sha256'],'whole suite report joins')
    label='PUBLIC2541' if count==2541 else 'SAME5088'
    need(pure['status']=='PASS_COMPLETE_NEW_'+label+'_U64MAX_ON_EXACT2504'
        and pure['numerical_qualification_PASS'] is True and pure['original_report']==identity(raw['native'])
        and pure['all_inputs_unchanged'] is True and not pure['original_native_failures']
        and pure['native_executed'] is False and pure['Torch_executed'] is False and not pure['process_launch_attempts'],'complete independent replay')
    need(inline==pure['original_qualifier_result']==index['original_qualifier'] and inline['physical_replay'] is True
        and pure['counts']==suite['counts']==index['counts'],'complete qualifier and counts joins')
    need(reference['cases']==len(reference['rows'])==count and reference['failures']==[]
        and identity(raw['actual-reference'])['sha256']==native['reference_sha256']==inline['reference_sha256'],'entire actual Torch reference')
    need(raw['initial-complete-build']==raw['final-complete-build'] and raw['private-before']==raw['private-after'],'whole before and after records')
    for role in ('suite','native','independent-pure','initial-complete-build','final-complete-build'):
        need(value[role]['source_sha256']==index['source_sha256'] and value[role]['native_sha256']==index['native_sha256'],'one exact source and native image')
    stages={row['stage']:row['receipt'] for row in suite['stages']}
    need(set(stages)=={'reference','private-before','private-after','native','independent-pure'},'all five original processes')
    for name,r in stages.items():
        prefix='process-'+name+'-'
        need(r==value[prefix+'process.json']==value[prefix+'runner.json'] and r['started'] and r['exit_code']==0
            and r['stdout_EOF'] and r['stderr_EOF'] and not r['forced_cleanup'] and not r.get('timed_out')
            and not r.get('error') and not r.get('execution_error') and not r['cleanup_errors']
            and not r['terminated_process_groups'] and not r['running_descendants_after_cleanup'],'whole terminal process '+name)
        for stream in ('stdout','stderr'):
            need(identity(raw[prefix+'runner.'+stream])==dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']),'complete original stream')
        need(not raw[prefix+'runner.stderr'],'complete empty original stderr')
    need(all(index[k] is False for k in ('original_failed_2350_reports_reclassified','all35_qualified','default_runtime_promotion_qualified','full_pytorch_rewrite_complete')),'finite population scope')
    a.output.mkdir(parents=True,exist_ok=False)
    for role,data in raw.items():
        target=a.output/(role+'.original')
        with target.open('xb') as f:f.write(data)
        need(target.read_bytes()==data,'complete restored literal bytes')
    need(a.index.read_bytes()==ib and a.bundle.read_bytes()==tb,'unchanged entire input files')
    result=dict(status='PASS_ALL38_COMPLETE_ORIGINAL_BYTES_AND_REPORT_PROCESS_JOINS',family=bundle['family'],
        original_files=len(raw),original_bytes=sum(map(len,raw.values())),index=identity(ib),bundle=identity(tb),
        counts=index['counts'],all_originals=records,actual_numerical_execution_repeated=False,
        raw_Owner_archive_preservation_claimed=False,full_pytorch_rewrite_complete=False)
    (a.output/'restore-verification.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:result[k] for k in ('status','family','original_files','original_bytes')}))
if __name__=='__main__':main()
