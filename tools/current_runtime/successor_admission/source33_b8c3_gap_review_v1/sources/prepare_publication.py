"""Assemble a data-only source33 gap review from already read immutable inputs."""
from pathlib import Path
import argparse,base64,hashlib,json,stat

def sha(raw):return hashlib.sha256(raw).hexdigest()
def oid(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
    before=path.lstat();raw=path.read_bytes();after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and fields(before)==fields(after)
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    path.chmod(0o644);assert read(path)==raw

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--originals',type=Path,required=True)
    p.add_argument('--capsule',type=Path,required=True)
    p.add_argument('--publication',type=Path,required=True)
    a=p.parse_args();W=a.originals;T=a.capsule;P=a.publication
    report=json.loads(read(W/'inspection-v1/originals/source33-complete-report-v2.json'))
    assert sha(read(W/'inspection-v1/originals/source33-complete-report-v2.json'))=='ad430545b89d808213e15044922c89a03cf790a57d1f7dd07cac84d7962e69a0'
    assert report['status']=='FAIL_SOURCE_PREFLIGHT' and len(report['stages'])==33 and len(report['failures'])==5 and len(report['inputs'])==2137
    review=json.loads(read(P/'sources/review-seed.json'))
    expected_names=[r['name']for r in review['per_failure']]
    assert expected_names==report['failures']
    for failure in review['per_failure']:
        row=report['stages'][failure['zero_based_stage']]
        assert row['name']==failure['name'] and row['status']=='FAIL'
        failure['complete_original_traceback']=row['traceback']
    review['original_stage_results']=report['stages']
    comparison=json.loads(read(W/'inspection-v1/legacy-input-index-comparison.json'))
    recovered=json.loads(read(W/'inspection-v1/observer-source-reconstruction.json'))['recovered']
    assert comparison['old_input_count']==2137 and comparison['same_bytes_and_mode']==2074 and len(recovered)==48
    assert len({r['original_path']for r in recovered})==48
    metadata=json.loads(read(W/'metadata-recovery-v1/report.json'))['recovered']
    extra=json.loads(read(P/'recovered-reference-inputs.json'))['files']
    assert len(extra)==11
    extra_by_pin={(r['bytes'],r['sha256'],r['mode']):r for r in extra}
    assert len(extra_by_pin)==11
    recovered_by_path={r['original_path']:r for r in recovered}
    new_rows=[];unresolved=[]
    for row in comparison['rows']:
        if row['same_bytes_and_mode_index_matches']:continue
        resolved=None
        if row['original_path']in recovered_by_path:
            item=recovered_by_path[row['original_path']]
            assert (item['bytes'],item['sha256'],item['mode'])==(row['bytes'],row['sha256'],row['mode'])
            resolved=dict(kind='exact_whole_observer_source_reconstruction',path='originals/inspection-v1/recovered-v2-observers/'+item['relative'])
        else:
            for name,item in metadata.items():
                if (item['bytes'],item['sha256'],item['mode'])==(row['bytes'],row['sha256'],row['mode']):
                    resolved=dict(kind='exact_whole_metadata_reconstruction',path='originals/metadata-recovery-v1/'+name)
            item=extra_by_pin.get((row['bytes'],row['sha256'],row['mode']))
            if item:
                assert resolved is None
                raw=read(P/'recovered-reference-inputs'/item['path'])
                assert (len(raw),sha(raw),oid(raw),stat.S_IMODE((P/'recovered-reference-inputs'/item['path']).stat().st_mode))==(item['bytes'],item['sha256'],item['git_blob_sha1'],item['mode'])
                resolved=dict(kind='whole_Git_blob_verified',path='recovered-reference-inputs/'+item['path'],git_blob_sha1=item['git_blob_sha1'],ref=item['ref'])
        row={k:row[k]for k in('original_path','bytes','sha256','mode')}
        if resolved:
            row['recoverable_from']=resolved;row['historical_physical_identity_restored']=False;new_rows.append(row)
        else:unresolved.append(row)
    assert len(new_rows)==61 and len(unresolved)==2
    assert {r['bytes']for r in unresolved}=={32185208,209530490}
    coverage=dict(schema='heptatorch.source33.input-recoverability-map.v1',
        old_registered_inputs=2137,index_matches_only=2074,exact_extra_recoverable_inputs=61,
        mapped_content_and_mode=2135,whole_physical_input_closure_restored=False,
        unresolved_in_this_review=unresolved,additional_recovery_rows=new_rows,
        index_comparison='originals/inspection-v1/legacy-input-index-comparison.json',
        original_report_sha256=review['original_report']['sha256'],
        scope='Index matches are not physical rereads. The interpreter/runtime, wheel, all12567 installed members and every absolute binding still require explicit current preparation.',
        source33_qualified=False,proof_helpers_executed=False,native_executed=False,Torch_executed=False)
    write(P/'INPUT_COVERAGE.json',enc(coverage))
    review['input_recovery']={k:coverage[k]for k in('old_registered_inputs','index_matches_only','exact_extra_recoverable_inputs','mapped_content_and_mode','whole_physical_input_closure_restored','unresolved_in_this_review','scope')}
    census=json.loads(read(W/'inspection-v1/source-census.json'))
    review['byte_census']['previous_source']=census['previous'];review['byte_census']['current_source']=census['current']
    review['byte_census']['complete_census']='originals/inspection-v1/source-census.json'
    m=json.loads(read(W/'inspection-v1/originals/b8c3-manifest.json'))
    b=json.loads(read(W/'inspection-v1/originals/b8c3-build.json'))
    assert len(m['units'])==31 and sum('expected_object_sha256'in r for r in m['units'])==30
    assert [r['name']for r in m['units']if'expected_object_sha256'not in r]==['scan3920v1_04']
    assert 'expected_native_sha256'not in m
    assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['source_sha256']==review['current_source'] and b['native_sha256']==review['current_native'] and len(b['limits'])==14
    review['current_build']['limits']=b['limits']
    review['current_manifest']['measured_unit04_object']=[r for r in b['units']if r['name']=='scan3920v1_04'][0]
    write(P/'REVIEW.json',enc(review))
    manifest=read(T/'manifest.json');sealed=read(T/'seal-report.json');seal=json.loads(sealed)
    assert (len(manifest),sha(manifest))==(50117,'8734a2a0e8e15b8d490a74b08dec4ee7e364b4b5386d09543e9950fe65d01e4c')
    packed=read(T/'originals.tar.gz')
    assert (len(packed),sha(packed))==(1312496,'24efd63d15d942782de49c2ec8c7017873b542d2f997f299a44cd998cf8e56a8')
    write(P/'originals-manifest.json',manifest);write(P/'archive-seal.json',sealed)
    parts=[]
    for index,offset in enumerate(range(0,len(packed),48000)):
        raw=packed[offset:offset+48000];encoded=base64.b64encode(raw)+b'\n';name='transport/part-%04d.b64'%index
        write(P/name,encoded)
        assert base64.b64decode(read(P/name).rstrip(b'\n'),validate=True)==raw
        parts.append(dict(path=name,offset=offset,raw_bytes=len(raw),raw_sha256=sha(raw),
                          bytes=len(encoded),sha256=sha(encoded),git_blob_sha1=oid(encoded),mode=0o644))
    assert len(parts)==28
    archive=dict(schema='heptatorch.source33.static-capsule-transport.v1',parts=parts,
       manifest=seal['manifest'],gzip=seal['gzip'],tar=seal['tar'],
       logical_files=seal['logical_files'],logical_bytes=seal['logical_bytes'],
       archive_scope='Complete84 files from this static analysis; not a source33 candidate installation.',
       proof_helpers_executed=False,source33_executed=False,native_executed=False,Torch_executed=False)
    write(P/'archive-index.json',enc(archive))
    print(json.dumps(dict(status='COMPLETE_STATIC_PUBLICATION_ASSEMBLED',originals=84,extra_Git_sources=11,
        transport_parts=28,original_report_failures=5,current_source33_qualified=False,native_executed=False,Torch_executed=False),sort_keys=True))

if __name__=='__main__':main()
