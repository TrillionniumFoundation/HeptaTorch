#!/usr/bin/env python3
"""Recover all 155 frozen files and replay the Saved-geometry3595 public63 observation.

This program reads saved bytes only. It never executes Torch or a HIA image.
"""
import argparse,base64,gzip,hashlib,importlib.util,io,json,lzma
from pathlib import Path
import zipfile
MANIFEST={'bytes':9204,'sha256':'ad47b9f5cb16103b7fce106c302675067fdc5de3c6bc5526f13c9bf69a803d4e'}
ZIP={'bytes':1094516,'sha256':'40a7593c8f56418ced5d4d8cba732f059f8380acbbca309d47cc37f82ef26c91'}
PREFIX='reports/weighted_rmsprop_saved_geometry3595_public63_v1'
TESTS='tests/weighted_rmsprop_saved_geometry3595_public63_v1'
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
    need(len(files)==index['file_count']==155 and set(files)==set(index['files']),'all staged files exactly once')
    repository=a.output/'repository'
    for name,text in files.items():
        q=Path(name);need(not q.is_absolute() and '..' not in q.parts,'ordinary relative source name');raw=text.encode();want=index['files'][name]
        need(pin(raw)=={k:want[k] for k in ('bytes','sha256')} and
             hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==want['git_blob_sha1'],'every whole file and Git blob')
        save(repository/q,raw)
    inventory=dict(schema='heptatorch.public63.complete-underlying-files.v1',file_count=155,bytes=index['bytes'],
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
    # Both actual custody files were completely read at collection time. Their
    # identical representation is stored once, then recovered as two files.
    custody_manifest=json.loads((reports/'complete-reference-custody/manifest.json').read_bytes())
    custody_pin={'bytes':12636109,'sha256':'0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92'}
    custody_names=['fixed-reference/public-reference-observed-v1/custody-before.json',
                   'fixed-reference/public-reference-observed-v1/custody-after.json']
    need(custody_manifest['both_original_files_completely_read_and_equal'] and
         custody_manifest['representation_deduplication_only'] and
         custody_manifest['decoded']==custody_pin and
         custody_manifest['files']=={name:custody_pin for name in custody_names},
         'the two complete original equal custody files')
    parts=[]
    for row in custody_manifest['parts']:
        raw=(repository/row['path']).read_bytes()
        need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole custody part')
        parts.append(raw)
    need(len(parts)==30,'all complete original shared custody parts')
    encoded=b''.join(parts);need(pin(encoded)==custody_manifest['base64'],'whole custody base64')
    packed=base64.b64decode(encoded,validate=True);need(pin(packed)==custody_manifest['xz'],'whole custody XZ')
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1<<28)
    raw=decoder.decompress(packed)
    need(decoder.eof and not decoder.unused_data and pin(raw)==custody_pin,
         'complete single custody XZ stream and decoded bytes')
    for name in custody_names:
        need(name not in outputs,'separate original custody file')
        save(observed/name,raw);outputs[name]=custody_pin
    need(len(outputs)==558 and (observed/custody_names[0]).read_bytes()==
         (observed/custody_names[1]).read_bytes(),'both whole original custody files recovered')
    durable_jobs={'build':'1a289e2d0f8-774e-5c84','runtime-source':'1a289e143a9-774e-5c73',
        'reference':'1a289979825-774e-59d2','observer-source':'1a289f17fe3-774e-5d0b',
        'native':'1a289f3141f-774e-5d1b','comparison':'1a289f60665-774e-5d38'}
    for label,job in durable_jobs.items():
        directory=reports/'durable'/label
        terminal=json.loads((directory/'exit.json').read_bytes())
        need(terminal['job_id']==job and terminal['exit_code']==0 and
             terminal['output_complete'] and terminal['output_durable'] and
             not terminal['timed_out'] and not terminal['cancelled'] and
             not any(terminal['log_errors'].values()) and not any(terminal['log_truncated'].values()) and
             all(terminal['log_synced'].values()),'all unchanged actual durable job predicates')
        for stream in ('stdout','stderr'):
            need(len((directory/(stream+'.log')).read_bytes())==terminal['log_bytes'][stream]['seen']==
                 terminal['log_bytes'][stream]['stored'],'all durable stream bytes retained')
    fence_raw=(reports/'durable/comparison-original-fenced/launch.json').read_bytes()
    fence=json.loads(fence_raw)
    need(pin(fence_raw)=={'bytes':820,'sha256':'c21090e151b6a8e3a9a62edbbb751bb9e4a3f2ef495b3aa3449679a70a85240c'} and
         fence['historical_execution_outcome']=='unknown' and fence['original_request_must_not_be_replayed'] and
         fence['request_digest']=='34785c9611547cbb2ef716abd523187548165344ea304ccf3963d315bc208988',
         'complete formal future-launch fence with historical UNKNOWN preserved')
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
    specs=[('saved_geometry3595',tests/'comparison/compare_public.py',{'bytes':33389,'sha256':'a3cdd8c129dd3ea11d4beed7e2d46b949ec3bc7bd124b66c7f8592df14fac8fb'},
            observed/'current/public-native-observed-v1/native',reports/'comparison-report.json',0)]
    for label,path,want,native_path,comparison_path,count in specs:
        C=module(path,'saved_'+label,want);actual=json.loads(comparison_path.read_bytes())
        native_raw=(native_path/'report.json').read_bytes();native=json.loads(native_raw)
        fixed_output=observed/'fixed-reference/public-reference-observed-v1'
        custody=json.loads(admit(fixed_output/'report.json'))
        need(custody['status']=='PASS_FIXED_REFERENCE_CUSTODY_AND_FINITE_OBSERVATION' and
             custody['entire_before_after_custody_equal'] and custody['lock_released'] and
             custody['custody_before']==custody['custody_after']==custody_pin,
             'whole original fixed-reference custody gate')
        need(admit(fixed_output/'custody-before.json',custody_pin)==
             admit(fixed_output/'custody-after.json',custody_pin),'both actual complete custody bytes')
        need(pin(reference_raw)==custody['reference'],'complete actual fixed-reference report')
        C.complete_process(custody['process'],fixed_output/'process',admit)
        need(reference['status']=='PASS_ALL_FIXED_PUBLIC_REFERENCE_OBSERVATIONS' and not reference['failed_cases'] and
             reference['torch_version']=='2.15.0+cpu' and reference['torch_build']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and
             reference['inventory_commit']=='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457' and
             reference['cpu_capability']=='avx2' and reference['threads']==1 and reference['fields']==list(C.FIELDS) and
             reference['cases_file']==C.CASE_PIN,'actual fixed reference profile')
        outer=json.loads(admit(native_path.parent/'report.json'))
        need(outer['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and outer['source']==C.SOURCE and
             outer['native']==C.NATIVE and outer['native_report']==pin(native_raw) and outer['only_public_protocol_used'] and
             not outer['process_memory_accessed'] and outer['original_resource_limits_unchanged'] and
             outer['whole_original_supervisor_preserved'],'actual new-image public native resource gate')
        C.complete_process(outer['process'],native_path.parent/'control',admit)
        need(json.loads(admit(native_path.parent/'control/terminal.json'))==outer['process'],
             'complete original actual native process receipt')
        resources=json.loads(admit(native_path.parent/'control/resource-report.json',outer['resource_report']))
        need(resources['sample_count']>0 and resources['actual_process_resource_violation'] is None and
             resources['final_resource_violation'] is None,'all actual public resource observations')
        for directory,filename,want_manifest in (
             (tests/'reference','reference-source-manifest.json',custody['reference_source_manifest']),
             (tests/'native','native-source-manifest.json',outer['native_manifest'])):
            source_manifest_raw=(directory/filename).read_bytes()
            need(pin(source_manifest_raw)==want_manifest,'complete actually admitted observer source manifest')
            for filename,identity in json.loads(source_manifest_raw)['files'].items():
                need(pin((directory/filename).read_bytes())==identity,'every complete observer source file')
        need(pin((tests/'reference/reference.py').read_bytes())==reference['producer'],'actual fixed producer identity')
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
    result=dict(schema='heptatorch.weighted-rmsprop-saved-geometry3595.public63.complete-saved-replay.v1',status='PASS_COMPLETE_RECOVERY_AND_EXACT_SAVED_REPLAY',
        files_recovered=155,observations_recovered=558,portable_observations_recovered=556,complete_custody_files_recovered=2,whole_all_file_and_Git_blob_identities_equal=True,results=results,portable_zip=ZIP,
        complete_payload=m['payload'],complete_transport_manifest=MANIFEST,original_math_cases_unchanged=26,
        only_saved_public_responses_replayed=True,new_native_executed=False,new_Torch_executed=False,
        original_unknown_comparison_and_formal_future_launch_fence_retained=True,original_comparison_historical_outcome='UNKNOWN',
        durable_jobs=durable_jobs,complete_reference_custody=custody_pin,complete_custody_XZ=custody_manifest['xz'],current_remote_image_revalidated=False,full_PyTorch_rewrite_complete=False)
    save(a.output/'replay-report.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(result,sort_keys=True),flush=True)
    print(json.dumps(dict(underlying_manifest=pin((a.output/'underlying-files-manifest.json').read_bytes()))),flush=True)
if __name__=='__main__':main()
