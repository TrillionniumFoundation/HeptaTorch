"""One complete function inverse, explicit complete input SHA, no new helpers."""
from pathlib import Path
import argparse,hashlib,json
from build_delta import replacement
from validate_hia import index_functions,signatures,validate
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(root,name,raw):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as stream:stream.write(raw)
    return dict(path=name,**pin(raw))
def main():
    assert __debug__
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source',required=True,type=Path)
    parser.add_argument('--source-sha256',required=True)
    parser.add_argument('--output',required=True,type=Path)
    a=parser.parse_args();raw=a.source.read_bytes();assert pin(raw)['sha256']==a.source_sha256
    text=raw.decode();functions=index_functions(text);lock_raw=(ROOT/'source-lock.json').read_bytes();lock=json.loads(lock_raw)
    assert not {'scangrad_v1_generic_bound','scangrad_v1_gradient'}.intersection(functions), 'restore original binding/getter and remove speculative helpers first'
    originals={}
    for name,expected in lock['functions'].items():
        body=(ROOT/'original-functions'/(name+'.hepta')).read_bytes()
        assert pin(body)==expected and functions[name].encode()==body,name
        originals[name]=body.decode()
    name='scanad3845_basic';old=originals[name];new,edit=replacement(old)
    assert text.count(old)==1
    candidate=text.replace(old,new,1);new_functions=index_functions(candidate)
    assert set(new_functions)==set(functions)
    assert all(new_functions[n]==(new if n==name else b) for n,b in functions.items())
    assert candidate.count(new)==1 and candidate.replace(new,old,1).encode()==raw
    static=validate(new,signatures(new_functions))
    assert 'buffer.store' not in new and '"function":"putw"' not in new
    a.output.mkdir(parents=True,exist_ok=False)
    members=[save(a.output,'scanad3845_basic.old.hepta',old.encode()),save(a.output,'scanad3845_basic.new.hepta',new.encode())]
    inverse=dict(function=name,old=members[0],new=members[1],edits=[edit],whole_body_inverse=True)
    members.append(save(a.output,'source-change.json',(json.dumps(inverse,sort_keys=True,indent=2)+'\n').encode()))
    output=save(a.output,'runtime.hepta',candidate.encode())
    report=dict(schema='heptatorch.f32.scan-generic-epoch.source.v1',status='PASS_WHOLE_ONE_BODY_SOURCE_INVERSE',
        input=dict(path=str(a.source),**pin(raw),functions=len(functions)),output=dict(**output,functions=len(new_functions)),
        source_lock=pin(lock_raw),existing_functions_changed=[name],new_functions=[],new_functions_count=0,
        whole_source_inverse=True,all_other_functions_unchanged=True,resource_limits_unchanged=True,
        native_memory_writes_added=0,error_clearing_added=False,epoch_clearing_added=False,allocations_added=0,
        semantic_domain='F32 rank0..4 tracked scan 63320/63321; completed generic epoch 0<node168<=header24; no pending generic workspace; current error0',
        original_geometry_owner_version_binding_Saved_checks_preserved=True,
        speculative_retained_helpers_included=False,
        native_executed=False,native_qualification='PENDING_COLD_BUILD_AND_UNCHANGED_ORIGINAL22',static_hia=static,members=members)
    report_raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();save(a.output,'source-report.json',report_raw)
    assert a.source.read_bytes()==raw
    print(json.dumps(dict(status=report['status'],source=report['output'],report=pin(report_raw)),sort_keys=True))
if __name__=='__main__':main()
