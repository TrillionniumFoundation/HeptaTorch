#!/usr/bin/env python3
"""Recover all 109 frozen files and replay the combined3595 public63 observation.

This program reads saved bytes only. It never executes Torch or a HIA image.
"""
import argparse,base64,gzip,hashlib,importlib.util,io,json
from pathlib import Path
import zipfile
MANIFEST={'bytes':4523,'sha256':'d22050e595aa3204a8e8f5249526ed05167728cb3ad9894861b14549d0b929b5'}
ZIP={'bytes':1093810,'sha256':'73539c1d41d17a530ca68a3b0b6457ad04d7e2ed555f3a0f395bd46499442d6e'}
PREFIX='reports/weighted_rmsprop3595_public63_v1'
TESTS='tests/weighted_rmsprop3595_public63_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def save(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    need(p.read_bytes()==raw,'whole recovered bytes')
def module(path,name,want):
    need(pin(path.read_bytes())==want,'complete original actual comparator')
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and not a.output.exists(),'fresh checked saved-data replay');a.output.mkdir(parents=True)
    raw=(a.bundle/'transport-manifest.json').read_bytes();need(pin(raw)==MANIFEST,'whole original complete-file transport manifest');m=json.loads(raw);parts=[]
    for row in m['parts']:
        raw=(a.bundle/'transfer'/row['path']).read_bytes();need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole transport part');parts.append(raw)
    encoded=b''.join(parts);need(pin(encoded)==m['base64'],'whole transport base64')
    packed=base64.b64decode(encoded,validate=True);need(pin(packed)==m['gzip'],'whole transport gzip')
    raw=gzip.decompress(packed);need(pin(raw)==m['payload'],'whole complete-file payload')
    content=json.loads(raw);index=content['index'];files=content['files']
    need(len(files)==index['file_count']==109 and set(files)==set(index['files']),'all staged files exactly once')
    repository=a.output/'repository'
    for name,text in files.items():
        q=Path(name);need(not q.is_absolute() and '..' not in q.parts,'ordinary relative source name');raw=text.encode();want=index['files'][name]
        need(pin(raw)=={k:want[k] for k in ('bytes','sha256')} and
             hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==want['git_blob_sha1'],'every whole file and Git blob')
        save(repository/q,raw)
    inventory=dict(schema='heptatorch.public63.complete-underlying-files.v1',file_count=109,bytes=index['bytes'],
                   files={n:{k:v[k] for k in ('bytes','sha256','git_blob_sha1')} for n,v in index['files'].items()})
    save(a.output/'underlying-files-manifest.json',(json.dumps(inventory,sort_keys=True,separators=(',',':'))+'\n').encode())
    reports=repository/PREFIX;tests=repository/TESTS
    portable_raw=(reports/'portable-observations/manifest.json').read_bytes();portable=json.loads(portable_raw);parts=[]
    for row in portable['parts']:
        raw=(repository/row['path']).read_bytes();need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole original observation part');parts.append(raw)
    encoded=b''.join(parts);need(pin(encoded)==portable['base64'],'whole original observation base64')
    raw=base64.b64decode(encoded,validate=True);need(pin(raw)==portable['zip']==ZIP,'whole original observation ZIP')
    observed=a.output/'observations';outputs={}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        need(len(set(archive.namelist()))==len(archive.namelist()) and sorted(archive.namelist())==sorted(portable['files']),'complete archive population')
        for name,want in portable['files'].items():
            q=Path(name);need(not q.is_absolute() and '..' not in q.parts,'ordinary relative observation')
            raw=archive.read(name);need(pin(raw)==want,'every complete archived observation')
            save(observed/q,raw);outputs[name]=want
    need(len(outputs)==556,'all complete portable observations')
    def admit(path,want=None):
        raw=Path(path).read_bytes();name=str(Path(path).relative_to(observed))
        need(pin(raw)==outputs[name],'complete replay input')
        if want is not None:need(pin(raw)==want,'complete declared replay input')
        return raw
    cases=json.loads((tests/'native/cases.json').read_bytes())
    reference_raw=(observed/'fixed-reference/public-reference-observed-v1/reference.json').read_bytes();reference=json.loads(reference_raw)
    oldref=json.loads((observed/'prior-public31/public-reference-observed-v2/reference.json').read_bytes())
    oldnative=json.loads((observed/'prior-public31/public-native-observed-v1/native/report.json').read_bytes())
    results={}
    specs=[('combined3595',tests/'comparison/compare_public.py',{'bytes':33389,'sha256':'ccd1cb3341cecccad822ddb7d31b631e34c1584d028d399273470e735f68f167'},
            observed/'current/public-native-observed-v1/native',reports/'comparison-report.json',0)]
    for label,path,want,native_path,comparison_path,count in specs:
        C=module(path,'saved_'+label,want);actual=json.loads(comparison_path.read_bytes())
        native_raw=(native_path/'report.json').read_bytes();native=json.loads(native_raw)
        need(pin((tests/'native/cases.json').read_bytes())==C.CASE_PIN and len(cases['cases'])==63 and cases['cycles']==314,'whole unchanged original63 plan')
        need(actual['source']==C.SOURCE and actual['native']==C.NATIVE and actual['reference']==pin(reference_raw) and
             actual['native_report']==pin(native_raw) and actual['difference_count']==count,'whole actual supervised report bindings')
        differences=[];regressions=[];rows=[]
        for i,(case,ref,row) in enumerate(zip(cases['cases'],reference['rows'],native['rows'],strict=True)):
            need(case['name']==ref['name']==row['name'],'ordered complete cases')
            C.reported_snapshots(ref);C.scalar_contract(case,ref)
            if i<31:
                for role,previous,current in (('reference',oldref['rows'][i],ref),('native',oldnative['rows'][i],row)):
                    C.compare({k:previous[k] for k in C.COMMON},{k:current[k] for k in C.COMMON},role+'/'+case['name'],regressions)
            C.compare({k:ref[k] for k in C.COMMON},{k:row[k] for k in C.COMMON},case['name'],differences)
            rows.append(C.replay(case,row,native_path/f'{i:02d}',admit))
        need(not regressions and differences==actual['differences'] and len(differences)==count and rows==actual['replays'],
             'every original exact value and raw replay reproduces the complete actual result')
        results[label]=dict(cases=len(rows),cycles=314,snapshots=sum(x['snapshots'] for x in rows),frames=sum(x['frames'] for x in rows),
            metadata_fields=sum(x['metadata_fields'] for x in rows),f32_words=sum(x['f32_words'] for x in rows),f64_words=sum(x['f64_words'] for x in rows),
            difference_count=len(differences),previous31_regression_difference_count=0,comparison=pin(comparison_path.read_bytes()),comparator=want,source=C.SOURCE,native=C.NATIVE)
        need((results[label]['cases'],results[label]['snapshots'],results[label]['frames'],results[label]['metadata_fields'],results[label]['f32_words'],results[label]['f64_words'])==
             (63,3660,16119,40260,5908,5390),'complete actual replay population')
    result=dict(schema='heptatorch.weighted-rmsprop3595.public63.complete-saved-replay.v1',status='PASS_COMPLETE_RECOVERY_AND_EXACT_SAVED_REPLAY',
        files_recovered=109,observations_recovered=556,whole_all_file_and_Git_blob_identities_equal=True,results=results,portable_zip=ZIP,
        complete_payload=m['payload'],complete_transport_manifest=MANIFEST,original_math_cases_unchanged=26,
        only_saved_public_responses_replayed=True,new_native_executed=False,new_Torch_executed=False,
        original_failed_collection_receipt_retained=True,current_remote_image_revalidated=False,full_PyTorch_rewrite_complete=False)
    save(a.output/'replay-report.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(result,sort_keys=True),flush=True)
    print(json.dumps(dict(underlying_manifest=pin((a.output/'underlying-files-manifest.json').read_bytes()))),flush=True)
if __name__=='__main__':main()
