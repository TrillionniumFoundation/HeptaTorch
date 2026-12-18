#!/usr/bin/env python3
"""Recover and independently replay saved public observations; never executes HIA."""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile

ZIP={'bytes':571049,'sha256':'6ac1ebb476fa1d590a23855c38f9cba37fbb56bae5ef5ec0a80625d5a9cb0237'}
COMPARATOR={'bytes':32640,'sha256':'bf8572e29fed134428bca750d5f170612cd4c453efed1ffab38677a3dec9c23b'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__,'ordinary checked saved-data replay')
    a.repository=a.repository.resolve();a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    reports=a.repository/'reports/owned_rmsprop_default3542_public_v1';tests=a.repository/'tests/owned_rmsprop_default3542_public_v1'
    manifest_raw=(reports/'portable-observations/manifest.json').read_bytes();manifest=json.loads(manifest_raw)
    encoded=[]
    for part in manifest['parts']:
        raw=(a.repository/part['path']).read_bytes();need(pin(raw)=={key:part[key] for key in ('bytes','sha256')},'whole ordered base64 part')
        encoded.append(raw)
    joined=b''.join(encoded);need(pin(joined)==manifest['base64'],'entire original base64 archive')
    raw=base64.b64decode(joined,validate=True);need(pin(raw)==manifest['zip']==ZIP,'entire frozen portable ZIP')
    outputs={}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        need(sorted(archive.namelist())==sorted(manifest['files']) and len(set(archive.namelist()))==len(archive.namelist()),
             'every original archive entry exactly once')
        for name,want in manifest['files'].items():
            raw=archive.read(name);need(pin(raw)==want,'whole original observation '+name)
            relative=Path(name);need(not relative.is_absolute() and '..' not in relative.parts,'ordinary relative evidence name')
            target=a.output/relative;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f:f.write(raw)
            need(target.read_bytes()==raw,'entire recovered observation')
            outputs[name]=want
    comparator=tests/'comparison/compare_public.py';need(pin(comparator.read_bytes())==COMPARATOR,'actual independent saved-response decoder')
    module=importlib.util.spec_from_file_location('rmsprop_public_saved_replay',comparator)
    C=importlib.util.module_from_spec(module);module.loader.exec_module(C)
    case_raw=(tests/'native/cases.json').read_bytes();need(pin(case_raw)==C.CASE_PIN,'whole frozen public plan')
    cases=json.loads(case_raw);reference=json.loads((a.output/'public-reference-observed-v2/reference.json').read_bytes())
    native=json.loads((a.output/'public-native-observed-v1/native/report.json').read_bytes())
    original=json.loads((reports/'comparison-report.json').read_bytes())
    need(original['status']=='PASS_ALL_PUBLIC_EXACT_AND_TRANSCRIPTS' and original['difference_count']==0 and
         original['source']==C.SOURCE and original['native']==C.NATIVE,'whole original actually supervised exact join')
    need(pin((a.output/'public-reference-observed-v2/reference.json').read_bytes())==original['reference'] and
         pin((a.output/'public-native-observed-v1/native/report.json').read_bytes())==original['native_report'],
         'recovered complete reports bind the actual supervised comparison')
    def admit(path,want=None):
        raw=Path(path).read_bytes();relative=str(Path(path).relative_to(a.output))
        need(pin(raw)==outputs[relative],'whole recovered original public evidence')
        if want is not None:need(pin(raw)==want,'whole declared original public evidence')
        return raw
    prior_reference=json.loads((a.output/'prior-public29/public-reference-observed-v1/reference.json').read_bytes())
    prior_native=json.loads((a.output/'prior-public29/public-native-observed-v1/native/report.json').read_bytes())
    need(prior_reference['cases']==prior_native['cases']==29 and prior_reference['snapshots']==prior_native['snapshots']==1521,
         'complete original 29-case observations')
    differences=[];rows=[];regressions=[]
    for index,(case,ref,row) in enumerate(zip(cases['cases'],reference['rows'],native['rows'],strict=True)):
        need(case['name']==ref['name']==row['name'],'exact complete ordered public case')
        C.reported_snapshots(ref);C.scalar_contract(case,ref)
        if index<29:
            for role,old,current in (('reference',prior_reference['rows'][index],ref),('native',prior_native['rows'][index],row)):
                C.compare({k:old[k] for k in C.OLD_COMMON},{k:current[k] for k in C.OLD_COMMON},role+'/'+case['name'],regressions)
        C.compare({k:ref[k] for k in C.COMMON},{k:row[k] for k in C.COMMON},case['name'],differences)
        rows.append(C.replay(case,row,a.output/'public-native-observed-v1/native'/f'{index:02d}',admit))
    need(not differences and not regressions and rows==original['replays'],'entire saved observation replay matches the original actual result')
    result=dict(schema='heptatorch.owned-rmsprop-default3542.portable-observation-replay.v1',status='PASS_PORTABLE_OBSERVATION_REPLAY',
        cases=len(rows),cycles=cases['cycles'],snapshots=sum(x['snapshots'] for x in rows),frames=sum(x['frames'] for x in rows),
        f32_words=sum(x['f32_words'] for x in rows),f64_words=sum(x['f64_words'] for x in rows),metadata_fields=sum(x['metadata_fields'] for x in rows),difference_count=0,
        earlier_public_cases_unchanged=29,earlier_public_regression_differences=len(regressions),
        complete_torch_set_default_dtype_coverage=False,archive=ZIP,portable_manifest=pin(manifest_raw),recovered_files=len(outputs),comparator=COMPARATOR,
        only_saved_public_responses_replayed=True,new_native_executed=False,new_Torch_executed=False,
        current_remote_image_revalidated=False,original_whole_build_qualification_retained_in_reports=True)
    with (a.output/'replay-report.json').open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
