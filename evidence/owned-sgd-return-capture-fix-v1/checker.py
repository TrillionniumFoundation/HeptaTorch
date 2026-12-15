#!/usr/bin/env python3
"""Check every changed source and reversible JSON field against full parents."""
import copy
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent

def pin(text):
    raw=text.encode()if isinstance(text,str)else text
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def differences(old,new,path=()):
    if isinstance(old,dict)and isinstance(new,dict):
        result=[]
        for key in sorted(set(old)|set(new)):
            if key not in old or key not in new:
                result.append(dict(path=list(path+(key,)),before_present=key in old,after_present=key in new,
                    before=old.get(key),after=new.get(key)))
            else:result+=differences(old[key],new[key],path+(key,))
        return result
    if old!=new:return [dict(path=list(path),before_present=True,after_present=True,before=old,after=new)]
    return []

def apply(value,edits,reverse=False):
    value=copy.deepcopy(value)
    for e in reversed(edits)if reverse else edits:
        parent=value
        for key in e['path'][:-1]:parent=parent[key]
        key=e['path'][-1]
        a,b=('after','before')if reverse else('before','after')
        assert (key in parent)==e[a+'_present']
        if e[a+'_present']:assert parent[key]==e[a]
        if e[b+'_present']:parent[key]=e[b]
        else:del parent[key]
    return value

def main():
    path=BASE/'complete-reference-fix-review.json';review=json.loads(path.read_bytes())
    source=review['files'];json_count=0;text_count=0
    for name,row in source.items():
        old,new=row['before']['text'],row['after']['text']
        assert pin(old)=={k:row['before'][k]for k in pin(old)}
        assert pin(new)=={k:row['after'][k]for k in pin(new)}
        assert (BASE/'repository'/name).read_text()==new
        if name not in review['changed']:assert old==new;continue
        if name.endswith('.json'):
            a,b=json.loads(old),json.loads(new);edits=differences(a,b)
            assert apply(a,edits)==b and apply(b,edits,True)==a
            row['JSON_field_inverses']=edits;json_count+=len(edits)
        else:
            edits=review['workflow_edits']if name.endswith('.yml')else row['edits']
            s=old
            for edit in edits:
                assert s.count(edit['before'])==edit['count'];s=s.replace(edit['before'],edit['after'])
            assert s==new
            for edit in reversed(edits):
                assert s.count(edit['after'])==edit['count'];s=s.replace(edit['after'],edit['before'])
            assert s==old;text_count+=len(edits)
    assert len(source)==19 and len(review['changed'])==6 and len(review['unchanged'])==13
    assert source['tests/successor2044_owned_sgd_reference_v1/reference-original.py']['before']==source['tests/successor2044_owned_sgd_reference_v1/reference-original.py']['after']
    assert source['tests/successor2044_owned_sgd_reference_v1/reference_schedule5.py']['before']==source['tests/successor2044_owned_sgd_reference_v1/reference_schedule5.py']['after']
    review['complete_inverse_verification']=dict(text_edits=text_count,JSON_fields=json_count,
        source_files=19,changed_files=6,unchanged_files=13,status='PASS_FULL_SOURCE_INVERSES')
    target=BASE/'sealed-reference-fix-review.json'
    assert not target.exists();target.write_text(json.dumps(review,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status='PASS_FULL_SOURCE_INVERSES',text_edits=text_count,JSON_fields=json_count,
        sources=19,changed=6,unchanged=13,review=pin(target.read_bytes()),Torch_executed=False,native_executed=False),sort_keys=True))

if __name__=='__main__':main()
