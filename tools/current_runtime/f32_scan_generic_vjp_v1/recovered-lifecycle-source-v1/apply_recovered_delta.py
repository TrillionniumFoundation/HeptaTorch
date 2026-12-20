"""Apply exact recovered epoch/view-root bodies against an explicit source SHA."""
from pathlib import Path
import argparse,hashlib,json,re
from validate_hia import index_functions,signatures,validate
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(root,name,raw):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    return dict(path=name,**pin(raw))
def main():
    assert __debug__
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--source-sha256',required=True)
    p.add_argument('--stage',choices=['epoch','view600','both'],required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=a.source.read_bytes();assert pin(raw)['sha256']==a.source_sha256
    original=raw.decode();functions=index_functions(original)
    assert not {'scangrad_v1_generic_bound','scangrad_v1_gradient'}.intersection(functions)
    for name,sha in {'scanad3845_binding':'eb69a3a7e7e1575a95d10097a8f2d0ae3e51504cb931cf3e4c96d9db5d2796f1','scanad3845_previous_gradient_get_public':'0298c80f6884e123f49382016695b3c22568e25857007717160fb4c241853a14'}.items():
        assert pin(functions[name].encode())['sha256']==sha,name
    stages=['epoch','view600'] if a.stage=='both' else [a.stage]
    current=original;inverses=[]
    for stage in stages:
        folder=ROOT/'source'/stage;inv=json.loads((folder/'source-change.json').read_bytes())
        old=(folder/inv['old']['path']).read_bytes();new=(folder/inv['new']['path']).read_bytes()
        assert pin(old)=={k:inv['old'][k] for k in ['bytes','sha256']}
        assert pin(new)=={k:inv['new'][k] for k in ['bytes','sha256']}
        before=old.decode();after=new.decode();temporary=before
        for edit in inv['edits']:
            assert temporary.count(edit['before'])==edit['count']==1
            temporary=temporary.replace(edit['before'],edit['after'],1)
        assert temporary==after
        for edit in reversed(inv['edits']):
            assert temporary.count(edit['after'])==1
            temporary=temporary.replace(edit['after'],edit['before'],1)
        assert temporary==before
        assert index_functions(current)[inv['function']]==before and current.count(before)==1
        current=current.replace(before,after,1);inverses.append((before,after))
    candidate=index_functions(current);assert set(candidate)==set(functions)
    changed=[name for name in functions if candidate[name]!=functions[name]]
    assert changed==['scanad3845_basic'],changed
    restored=current
    for before,after in reversed(inverses):
        assert restored.count(after)==1;restored=restored.replace(after,before,1)
    assert restored.encode()==raw
    static=validate(candidate['scanad3845_basic'],signatures(candidate))
    closure=set();todo=['scanad3845_basic']
    while todo:
        name=todo.pop()
        if name in closure:continue
        closure.add(name);body=candidate[name]
        assert 'buffer.store' not in body and '"function":"putw"' not in body and '"function":"terror"' not in body,name
        todo+=re.findall(r'"function":"([^"]+)"',body)
    a.output.mkdir(parents=True,exist_ok=False)
    out=save(a.output,'runtime.hepta',current.encode())
    report=dict(schema='heptatorch.recovered-lifecycle-source.apply.v1',status='PASS_SOURCE_ONLY_COMPLETE_BODY_INVERSES',stages=stages,
        input=dict(path=str(a.source),**pin(raw),functions=len(functions)),output=dict(**out,functions=len(candidate)),
        changed_functions=changed,new_functions=[],whole_source_inverse=True,all_other_functions_unchanged=True,
        readonly_call_closure=sorted(closure),static_hia=static,resource_limits_unchanged=True,
        native_qualification='PENDING_NEW_NATIVE_BUILD_AND_ORIGINAL22',historical_qualification_transferred=False,
        missing_old_run_originals=True,retired_scangrad_helpers_present=False)
    rp=save(a.output,'source-report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    assert a.source.read_bytes()==raw
    print(json.dumps(dict(status=report['status'],output=report['output'],report=rp),sort_keys=True))
if __name__=='__main__':main()
