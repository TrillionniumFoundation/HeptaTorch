#!/usr/bin/env python3
"""Read only exact publication paths against unchanged parent trigger lists."""
import argparse, fnmatch, hashlib, json
from pathlib import Path
import yaml

def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

def need(value,message):
    if not value:raise AssertionError(message)

def match(path,patterns):
    selected=False
    matches=[]
    for pattern in patterns:
        negative=pattern.startswith('!')
        raw=pattern[1:] if negative else pattern
        if fnmatch.fnmatchcase(path,raw):
            selected=not negative
            matches.append(dict(pattern=pattern,selected_after=selected))
    return dict(selected=selected,matching_rules=matches)

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();raw=a.input.read_bytes();v=json.loads(raw)
    need(v['base_commit']=='6202f49570df013c7faea48a6a603585fac56370','actual211 parent')
    manifest_raw=v['formal15_manifest']['raw_text'].encode()
    need(pin(manifest_raw)==v['formal15_manifest']['identity'],'exact actual publication manifest')
    m=json.loads(manifest_raw);files=m['files']
    names=list(files) if isinstance(files,dict) else [x['path']for x in files]
    need(set(names)==set(v['publication_paths']) and len(names)==15,'complete actual15 publication paths')
    need(sum(x.startswith('tools/ci/f64_view2077_successor_v1/')for x in names)==14
         and '.github/workflows/f64-view2077-original1124.yml' in names
         and not any(x.startswith('tests/')for x in names),'no published test directory')
    reports={}
    for path,row in v['parents'].items():
        before=row['before'];after=row['after']
        need(before==after and row['edits']==[] and pin(before.encode())==row['identity'],'entire parent unchanged')
        doc=yaml.load(before,Loader=yaml.BaseLoader);result={}
        need(isinstance(doc['jobs'],dict)and doc['jobs'],'complete existing jobs')
        for event in ('push','pull_request'):
            event_body=doc['on'].get(event)
            if event_body is None:continue
            patterns=event_body['paths']
            need(patterns[-1]=='!tests/typed_saved219_v1/**'
                 and patterns[-2]=='!tests/successor2044_owned_sgd_v1/**','unchanged last two exact exclusions')
            rows={name:match(name,patterns)for name in names}
            need(not any(x['selected']for x in rows.values()),'actual15 zero intersection')
            need(match('tests/f64_view/run.py',patterns)['selected'],'original baseline F64 tests still selected')
            need(not match('tests/typed_saved219_v1/native36/qualify.py',patterns)['selected'],'existingSaved exclusion retained')
            need(match(path,patterns)['selected'],'own workflow remains selected')
            result[event]=dict(complete_patterns=patterns,published_rows=rows,selected_publication_paths=[],
                              original_baseline_f64_selected=True,existing_saved_exclusion_retained=True,
                              own_workflow_selected=True)
        reports[path]=dict(parent=row['identity'],entire_before_after_equal=True,
                           jobs_text_equal=before[before.index('\njobs:'):]==after[after.index('\njobs:'):],
                           events=result)
    result=dict(schema='heptatorch.f64-formal15.actual-trigger-footprint-result.v1',
                status='PASS_NO_NEW_EXCLUSION_REQUIRED_FOR_EXACT15_PUBLISHED_PATHS',
                input=pin(raw),manifest=v['formal15_manifest']['identity'],base_commit=v['base_commit'],
                publication_paths=names,publication_files=15,publication_test_files=0,
                workflows=reports,mutations=0,refs_written=False,workflow_dispatched=False,
                classification='Runtime staging tests/f64_view is not a repository publication path.',
                boundary='This finite path check does not claim that a commit changing other shared inputs cannot trigger an old workflow.')
    b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb')as f:f.write(b)
    print(json.dumps(dict(status=result['status'],result=pin(b),workflows=len(reports),events=sum(len(x['events'])for x in reports.values()),published_files=15,selected_files=0,workflow_mutations=0),sort_keys=True))
if __name__=='__main__':main()
