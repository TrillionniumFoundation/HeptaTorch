#!/usr/bin/env python3
"""Losslessly preserve all five original reports for the combined-image full285 run."""
import base64,gzip,hashlib,json,stat
from pathlib import Path

BASE=Path('/data/heptatorch-26f138-rankn-math-retained2479-gates-v1')
OUT=Path('/data/heptatorch-26f138-rankn-math-retained2479-complete-export-v1')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
    before=path.lstat();assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();after=path.lstat()
    assert (before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns,before.st_mode)==(after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode)
    assert len(raw)==before.st_size
    return raw

def main():
    paths={'native':BASE/'execution-v1/native/report.json','pure':BASE/'execution-v1/pure/report.json',
           'pipeline':BASE/'execution-v1/report.json','actual-reference':BASE/'reference-v1/reference/report.json',
           'reference-suite':BASE/'reference-v1/report.json'}
    raw={name:read(path) for name,path in paths.items()};values={name:json.loads(value) for name,value in raw.items()}
    n,p,flow,actual,suite=[values[k] for k in ('native','pure','pipeline','actual-reference','reference-suite')]
    assert n['status']=='PASS_COMPLETE_RANKN_F64_MATH285' and n['cases']==n['admitted_cases']==len(n['results'])==285
    assert not n['failures'] and n['constructor_boundaries']==[] and n['operations']==1995
    assert p['status']=='PASS_COMPLETE_RANKN_F64_MATH285_FULL_DOMAIN_PHYSICAL_REPLAY' and p['admitted_numerical_qualified'] is True
    assert p['counts']==n['counts']==dict(frames=3911,owner_observations=11741,rollback_bytes=204814032,readonly_bytes=0)
    assert p['original_report']==identity(raw['native']) and p['cases']==285 and not p['failures']
    assert p['complete_files_read']==10385 and len(p['initialization_Owners']['observations'])==351
    assert len({row['session'] for row in p['initialization_Owners']['observations']})==351
    assert flow['status']=='PASS_COMPLETE_ALL285_RANKN_F64_MATH_AND_PHYSICAL_REPLAY'
    assert flow['native_report']==identity(raw['native']) and flow['pure_report']==identity(raw['pure'])
    assert suite['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE'
    assert suite['private_before_after_equal'] is True and suite['reference_report']==n['reference_report']==identity(raw['actual-reference'])
    assert actual['cases']==len(actual['rows'])==285 and actual['status']=='OBSERVED_COMPLETE_FIXED_TORCH_RANKN_F64_MATH285' and not actual['failures']
    assert p['complete_actual_reference_inventory']==suite['reference_inventory']
    assert n['source_sha256']==p['complete_build']['source_sha256']=='272af636ae412874c6c41cc2c82e5906ea9aea533776af1af1685ed3f5f18aff'
    assert n['native_sha256']==p['complete_build']['native_sha256']=='2beb5273b6b6de0ee60ba8c1e1bad11126997a193eb19b3b530af665ee638eee'
    assert all(value['all_inputs_unchanged'] is True for value in values.values())
    math={}
    for result in n['results']:
        assert result['status']=='PASS' and result['result']['all_owners_reclaimed'] is True
        for row in result['result']['numerical']:
            assert row['accepted'] is True
            key=str(row['action']);total=math.setdefault(key,dict(calls=0,elements=0,failures=0))
            total['calls']+=1;total['elements']+=row['elements'];total['failures']+=len(row['mismatches'])
            for name in ('NaN_payload_differences','NaN_sign_differences','NaN_quiet_bit_differences'):
                if name in row:total[name]=total.get(name,0)+row[name]
            for name in ('reason_histogram','bitwise_histogram','ulp_histogram'):
                if name in row:
                    histogram=total.setdefault(name,{})
                    for label,count in row[name].items():histogram[label]=histogram.get(label,0)+count
            if 'legacy_bitwise_exact' in row:
                assert row['legacy_bitwise_exact'] is True;total['legacy_bitwise_exact']=True
    assert set(math)=={'1','2','3','12','13','14','15'} and all(v['calls']==285 and v['elements']==2718 and v['failures']==0 for v in math.values())
    originals=[dict(name=name,path=str(paths[name]),original=identity(content),original_status=values[name]['status'],content_utf8=content.decode()) for name,content in raw.items()]
    bundle=dict(schema='heptatorch.rankn-math-retained2479.complete-original-reports.v1',status='PASS_FIVE_COMPLETE_ORIGINAL_REPORTS',reports=originals)
    complete=encoded(bundle);compressed=gzip.compress(complete,compresslevel=9,mtime=0);transport=base64.b64encode(compressed)+b'\n'
    recovered=json.loads(gzip.decompress(base64.b64decode(transport[:-1],validate=True)))
    assert recovered==bundle and all(row['content_utf8'].encode()==raw[row['name']] for row in recovered['reports'])
    index=dict(schema='heptatorch.rankn-math-retained2479.full285.qualification.v1',
        status='PASS_COMPLETE_SAME_IMAGE285_NATIVE_AND_INDEPENDENT_PHYSICAL_REPLAY',
        source_sha256=n['source_sha256'],native_sha256=n['native_sha256'],cases=285,operations=1995,
        new_math_calls=1140,legacy_calls=855,baseline_ranks=65,baseline_refusals=260,counts=n['counts'],
        mathematical=math,comparison_contract=n['comparison_contract'],initialization_Owner_sessions=351,
        complete_files_read=p['complete_files_read'],complete_file_bytes=p['complete_file_bytes'],
        unique_complete_Owners=p['unique_complete_Owners'],unique_complete_raw_blocks=p['unique_complete_raw_blocks'],
        complete_Owner_observation_bytes=p['complete_Owner_observation_bytes'],
        complete_private_before_after_equal=True,actual_private_environment=suite['private_environment'],
        bundle=dict(filename='complete-reports.json.gz.base64',transport=identity(transport),compressed=identity(compressed),original=identity(complete)),
        complete_reports=[{k:v for k,v in row.items() if k!='content_utf8'} for row in originals],
        raw_native_evidence_path=str(BASE/'execution-v1/native'),
        source_gate_commit='afc722aea72f09e219f865227b48e10cf68b5fbf',
        previous_image_numerical_qualification_transferred=False,all285_rerun_on_combined_image=True,
        noAD_only=True,full1908_retained_grad_qualification_claimed=False,inherited4984_qualification_claimed=False,
        F64_autograd_qualification_claimed=False,whole_raw_evidence_Library_archive_complete=False,
        full_pytorch_rewrite_complete=False)
    assert all(read(paths[name])==content for name,content in raw.items())
    OUT.mkdir(exist_ok=False);(OUT/'complete-reports.json.gz.base64').write_bytes(transport);(OUT/'qualification-index.json').write_bytes(encoded(index))
    assert (OUT/'complete-reports.json.gz.base64').read_bytes()==transport
    print(json.dumps(dict(status=index['status'],original_reports=len(raw),original_report_bytes=sum(len(v) for v in raw.values()),transport_bytes=len(transport),transport_sha256=identity(transport)['sha256'],counts=index['counts'])),flush=True)

if __name__=='__main__':main()
