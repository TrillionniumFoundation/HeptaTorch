#!/usr/bin/env python3
"""Assemble and check the complete immutable2077 review and actual SOURCE bodies."""
import base64,hashlib,json,stat,sys,zlib
from pathlib import Path,PurePosixPath
KEYS=('bytes','sha256','git_blob_sha1')
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def emit(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def safe(name):
    p=PurePosixPath(name)
    assert str(p)==name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts
    return p
def main():
    manifest,parts,out=map(Path,sys.argv[1:4]);m=json.loads(manifest.read_bytes())
    assert m['schema']=='heptatorch2077.complete-review-and-actual-carrier-manifest.v1'
    assert set(m['roles'])=={'review','actual-source'} and m['part_count']==29
    decoded={};receipts=[]
    for role,spec in m['roles'].items():
        chunks=[];offset=0
        for i,row in enumerate(spec['parts']):
            assert row['index']==i and row['offset']==offset and row['encoding']=='base64'
            raw=(parts/safe(row['path'])).read_bytes();assert pin(raw)==row['carrier']
            chunk=base64.b64decode(raw,validate=True)
            assert len(chunk)==row['bytes']and hashlib.sha256(chunk).hexdigest()==row['compressed_sha256']
            assert 0<len(chunk)<=262144
            chunks.append(chunk);offset+=len(chunk)
        compressed=b''.join(chunks);assert pin(compressed)==spec['compressed']
        size=spec['raw']['bytes'];assert 0<size<=32*1024*1024
        d=zlib.decompressobj();raw=d.decompress(compressed,size+1)
        assert len(raw)==size and d.eof and not d.unconsumed_tail and not d.unused_data
        assert d.flush()==b''and pin(raw)==spec['raw']
        raw.decode('utf-8');decoded[role]=raw
        receipts.append(dict(role=role,parts=len(chunks),raw=spec['raw'],compressed=spec['compressed']))
    review=json.loads(decoded['review']);actual=json.loads(decoded['actual-source'])
    assert review['source']==m['source']and actual['schema']=='heptatorch2077.complete-local-formal-source-physical.v1'
    files=actual['files'];assert len(files)==48
    report_text=files['report.json']['text'];report=json.loads(report_text)
    assert report['status']=='PASS_FORMAL_SOURCE_ONLY'and report['source']==m['source']
    assert (report['functions'],report['blocks'],report['instructions'],report['units'])==(2077,22721,89254,38)
    assert report['changed_functions']==['tad218_create_add','tad218_backward']
    assert report['added_functions']==['tad218_add_layout_compare','tad218_add_output','tad218_leaf_edge','tad218_gradient_policy']
    assert report['unchanged_functions']==2071 and report['limits']==review['original_process_limits']
    assert report['all_inputs_and_generated_sources_rechecked']and report['predicted_units_fully_matched']
    for flag in ('compiler_executed','linker_executed','result_executable_executed','Torch_executed','runtime_qualified','historical_qualification_transferred'):
        assert report[flag]is False
    assert set(files)==set(report['complete_output_inventory'])|{'report.json'}
    original_root=actual['original_root'];records={}
    for name,row in files.items():
        safe(name);raw=row['text'].encode();record=row['record']
        assert pin(raw)=={k:record[k]for k in KEYS}
        assert record['path']==original_root+'/'+name
        phys=record['physical'];assert len(phys)==7 and all(type(x)is int for x in phys)
        assert stat.S_ISREG(phys[3])and phys[2]==len(raw)and phys[6]==1 and stat.S_IMODE(phys[3])==record['mode']
        if name!='report.json':assert record==report['complete_output_inventory'][name]
        records[record['path']]=record
    assert files['report.json']['record']==actual['report_record']
    assert actual['independent_inputs']==report['bound_input_inventory']and len(actual['independent_inputs'])==28
    for absolute,record in actual['independent_inputs'].items():
        assert absolute==record['path']and absolute.startswith(report['repository']+'/')
        relative=absolute[len(report['repository'])+1:];frozen=review['complete_inputs'][relative]
        assert {k:record[k]for k in KEYS}=={k:frozen[k]for k in KEYS}==pin(frozen['text'].encode())
    for absolute,record in report['generated_input_inventory'].items():assert records[absolute]==record
    source_path='tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta'
    source=review['complete_inputs'][source_path]['text']
    assert files['source.hepta']['text']==files['partition/runtime.hepta']['text']==source
    prediction=json.loads(review['generated_files']['tools/ci/typed_chain2077_add_layout_cold_v1/expected-partition.json']['text'])
    assert json.loads(files['partition/manifest.json']['text'])==prediction['manifest']
    assert report['actual_unit_pins']==prediction['units']
    stage=report['stages'];assert len(stage)==1 and stage[0]['timeout_seconds']==60
    bound=stage[0]['actual'];receipt=json.loads(files['processes/partition/runner.json']['text'])
    assert receipt==bound['original']and receipt['exit_code']==0 and receipt['started']
    assert receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']
    for stream in ('stdout','stderr'):
        name='processes/partition/runner.'+stream;row=files[name];raw=row['text'].encode()
        assert row['record']==bound['streams'][stream]
        assert len(raw)==receipt[stream+'_bytes']and hashlib.sha256(raw).hexdigest()==receipt[stream+'_sha256']
    assert not out.exists();out.mkdir(mode=0o700,parents=True)
    for role,raw in decoded.items():
        with(out/(role+'.json')).open('xb')as f:f.write(raw)
    result=dict(schema='heptatorch2077.full-source-carrier-assembler-result.v1',status='PASS_ALL_IMMUTABLE_BYTES_AND_ORIGINAL_SOURCE_RECORDS',
        roles=receipts,complete_output_bodies=len(files),complete_bound_inputs=28,full_generated_records=len(report['generated_input_inventory']),
        report={k:actual['report_record'][k]for k in KEYS},source=m['source'],functions=2077,blocks=22721,instructions=89254,
        partition_units=38,original_partition_process=bound,original_ns_are_integer=True,
        source_body_full=True,original_physical_records_preserved=True,current_local_inodes_not_substituted=True,
        compiler_or_candidate_executed=False,Torch_executed=False)
    raw=emit(result)
    with(out/'assembler-result.json').open('xb')as f:f.write(raw)
    print(json.dumps(dict(status=result['status'],result=pin(raw),original_files=48,parts=m['part_count']),sort_keys=True))
if __name__=='__main__':main()

