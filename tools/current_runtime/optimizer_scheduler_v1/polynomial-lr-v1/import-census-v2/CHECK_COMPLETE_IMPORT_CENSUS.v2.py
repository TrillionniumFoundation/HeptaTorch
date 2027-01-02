#!/usr/bin/env python3
"""Read both complete64 source populations; count original-parser call occurrences."""
import hashlib,json,resource,signal,time,types
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');D=Path(__file__).resolve().parent
P=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/source-restored-v3/package')
N=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/dispatch-source-v2/result/package')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p,w):
    s=p.stat();b=p.read_bytes();assert p.stat()==s and {k:pin(b)[k]for k in w}==w;return b
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
    profiles=[]
    for root,w in [(P,dict(bytes=90867,sha256='cedeeb54a84d328d38ce5a779ab6fdffa6302f37d78aefdd0845c0be39b86bbb')),(N,dict(bytes=94666,sha256='df2ac1b3848142594e279f37cf18f61772f94e6d62335f09ffeae390eba6a652'))]:profiles.append(json.loads(read(root/'PROFILE.json',w)))
    assert profiles[0]['original14_limits']==profiles[1]['original14_limits']
    builder=N/profiles[1]['builder']['path'];raw=read(builder,dict(bytes=18797,sha256='e918a00a34f8c20adb8fad2756ec825d3c7264d35f6bd06b0561c2af5488be59'))
    assert read(P/profiles[0]['builder']['path'],dict(bytes=18797,sha256=pin(raw)['sha256']))==raw
    E=types.ModuleType('original_complete_source_parser');E.__file__=str(builder);exec(compile(raw,str(builder),'exec'),E.__dict__)
    populations=[]
    for root,profile in zip((P,N),profiles):
        mr=read(root/profile['source_manifest'],profile['files'][profile['source_manifest']]);manifest=json.loads(mr);assert len(manifest['units'])==64
        rows=[]
        for spec in manifest['units']:
            path='source82/tools/current_runtime/source/units/'+spec['path'].split('/')[-1];b=read(root/path,profile['files'][path]);assert pin(b)['sha256']==spec['sha256']
            q=E.parse_source(b,unit=True);calls=[]
            for name,body in q['definitions'].items():
                targets=E.CALL.findall(body);assert len(targets)==body.count(b' = call(')
                calls.extend(dict(caller=name,target=v.decode())for v in targets if v.decode()in q['imports'])
            rows.append(dict(path=path,content=pin(b),imports=sorted(q['imports']),exports=q['exports'],imported_call_occurrences=len(calls),complete_imported_calls=calls))
        populations.append(dict(profile=pin((root/'PROFILE.json').read_bytes()),manifest=pin(mr),units=rows,total_imported_call_occurrences=sum(r['imported_call_occurrences']for r in rows)))
    before,after=populations;assert before['total_imported_call_occurrences']==after['total_imported_call_occurrences']
    changes=[]
    for a,b in zip(before['units'],after['units']):
        assert a['path']==b['path']and a['imports']==b['imports']and a['exports']==b['exports']
        if a['content']!=b['content']:
            assert a['complete_imported_calls']==b['complete_imported_calls']
            changes.append(dict(path=a['path'],before=a['imported_call_occurrences'],after=b['imported_call_occurrences']))
        else:assert a==b
    assert len(changes)==1 and changes[0]['path'].endswith('/f64_normalization_math_r46_v1.hepta')and changes[0]['after']-changes[0]['before']==0
    proof=dict(schema='heptatorch.polynomiallr.dispatch-repair.complete64-import-census.v2',status='PASS_READONLY_ALL64_SOURCE_CALL_CENSUS',builder=pin(raw),populations=populations,changed_unit=changes,original14_limits=profiles[1]['original14_limits'],native_or_VM_Torch_executed=False)
    import zlib,base64
    body=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode();packed=zlib.compress(body,6);assert zlib.decompress(packed)==body
    carrier=dict(schema='heptatorch.complete-zlib-carrier.v1',compressed=pin(packed),decoded=pin(body),base64=base64.b64encode(packed).decode())
    out=D/'COMPLETE_IMPORT_CENSUS.zlib.json';raw=(json.dumps(carrier,sort_keys=True,indent=2)+'\n').encode()
    with out.open('xb')as f:f.write(raw)
    assert out.read_bytes()==raw
    r=dict(status=proof['status'],before=before['total_imported_call_occurrences'],after=after['total_imported_call_occurrences'],units=64,changed_unit=changes,complete_proof=pin(raw),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456),native_or_VM_Torch_executed=False)
    assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
    with(D/'IMPORT_CENSUS_REPORT.json').open('xb')as f:f.write((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r),flush=True)
if __name__=='__main__':main()
