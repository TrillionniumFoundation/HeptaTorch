"""Offline verification for the native guard-cost component."""
from pathlib import Path
import base64, hashlib, json, lzma, resource, statistics, subprocess, sys, tempfile, zlib
ROOT=Path(__file__).resolve().parent
LIMITS={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def read(relative):
    raw=(ROOT/relative).read_bytes()
    if relative.endswith('.zlib.b64'):raw=zlib.decompress(base64.b64decode(raw.strip(),validate=True))
    return raw
def data(relative):return json.loads(read(relative))
def main():
    resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    manifest=data('MANIFEST.json')
    actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and p.name!='MANIFEST.json' and '__pycache__' not in p.parts}
    assert actual==set(manifest['files']),(actual^set(manifest['files']))
    for relative,identity in manifest['files'].items():assert pin((ROOT/relative).read_bytes())==identity,relative
    report=data('records/cold/REPORT.json');index=data('records/cold/SOURCE_INDEX.json');cold=data('records/cold/build.json.zlib.b64')
    assert report['status']=='PASS_COLD_COST_PROBE_ONLY' and report['exit_code']==0
    assert report['observed_rlimit_as']==[4294967296,4294967296] and report['env']=={}
    assert report['all110_parent_inputs_unchanged'] and report['all110_candidate_inputs_unchanged']
    assert cold['status']=='PASS_NATIVE_BUILD_ONLY' and cold['limits']==LIMITS and report['limits']==LIMITS
    assert len(cold['units'])==64 and len(cold['processes'])==65 and all(x['exit_code']==0 for x in cold['processes'])
    assert cold['native_bytes']==16769024 and cold['native_bytes']<=LIMITS['image_bytes']
    assert cold['native_sha256']=='14114c46439d015bc0461844eb5f6a574863306fe6dfaefcdd7a153f810b5e2c'
    assert report['cold_build']==pin(read('records/cold/build.json.zlib.b64'))
    assert report['native']['sha256']==cold['native_sha256'] and report['native']['bytes']==cold['native_bytes']
    assert len(index['files'])==len(index['parent_files'])==110
    changed={name for name in index['files'] if index['files'][name]!=index['parent_files'][name]}
    assert changed==set(report['changed_files'])==set(index['changed_files'])=={'source82/tools/current_runtime/build.py','source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/source/units/owners.hepta'}
    for key,label in [('source82/tools/current_runtime/build.py','build.py'),('source82/tools/current_runtime/source/manifest.json','manifest.json'),('source82/tools/current_runtime/source/units/owners.hepta','owners.hepta')]:
        assert pin(read('evidence/before/'+label))==index['parent_files'][key]
        assert pin(read('evidence/after/'+label))==index['files'][key]
    old=read('evidence/before/owners.hepta').decode();new=read('evidence/after/owners.hepta').decode();guard=read('QUERY_GUARD.hepta').decode()
    call='  query_guard_probe:u64 = call(s6,m6,slots6,pool6) {"function":"query96_undo_guard_r47_v1"}\n'
    assert new.count(call)==1 and new.endswith(guard) and new.removesuffix(guard).replace(call,'',1)==old
    old_sha=pin(old.encode())['sha256'];new_sha=pin(new.encode())['sha256']
    before=read('evidence/before/build.py').decode();after=read('evidence/after/build.py').decode()
    assert before.count(old_sha)==1 and after==before.replace(old_sha,new_sha,1)
    mb=data('evidence/before/manifest.json');ma=data('evidence/after/manifest.json')
    ma['name']=mb['name']
    owners=[u for u in ma['units'] if u['name']=='owners'];assert len(owners)==1 and owners[0]['sha256']==new_sha;owners[0]['sha256']=old_sha
    assert ma==mb and ma['runtime']['sha256']=='399b8323c3473cc7abab79a7ddb3405c37d954993975787b196b6a04d1cfda71'
    summary=data('records/native/SUMMARY.json');assert summary['status']=='PASS_DIAGNOSTIC_GUARD_COST_ONLY'
    assert summary['order']==['before','guard','guard','before'] and len(summary['runs'])==4
    assert summary['harness']==pin(read('records/native/GUARD_COST_ONCE_EXECUTED.py'))
    assert summary['observed_rlimit_as']==[4294967296,4294967296]
    for run in summary['runs']:
        prefix='records/native/'+str(run['ordinal'])+'-'+run['label']+'/'
        raw=read(prefix+'REPORT.json');r=json.loads(raw)
        assert pin(raw)=={k:run['report'][k] for k in ('bytes','sha256')}
        assert run['exit_code']==0 and r['status']=='PASS_DIAGNOSTIC_ACTION_COST_ONLY'
        assert r['descriptor_only_final_contract'] and r['all_bound_inputs_unchanged']
        assert r['bound_input_count']==(110 if run['label']=='before' else 220)
        assert len(run['rows'])==6 and r['rows']==run['rows'] and [x['action'] for x in run['rows']]==[2,3,3,2,2,3]
        assert r['owner_bytes']==2271888 and r['source_guard_predicates']['expected_admission']==1 and not r['source_guard_predicates']['native_guard_return_observed']
        for which in ('basis','final'):
            packed=base64.b64decode(read(prefix+'owner-'+which+'.owner.xz.b64').strip(),validate=True)
            assert pin(packed)==r['owner_'+which+'_compressed']
            raw_owner=lzma.decompress(packed);assert len(raw_owner)==2271888
        for row in run['rows']:
            assert row['queries']==1000 and row['all_observations_true'] and row['full_owner_bytes_unchanged']
            assert row['pointer_before']==row['pointer_after'] and row['native_counter_delta']['major_faults']==0
            assert 556000<=row['native_counter_delta']['minor_faults']<=556004
    model_original=data('records/model/REMOTE_REPORT.json')
    assert model_original['status']=='PASS_MODEL_ONLY' and model_original['case_count']==37 and len(model_original['mutants'])==8
    assert model_original['guard']==pin(read('QUERY_GUARD.hepta'))
    assert model_original['harness']==pin(read('records/model/MODEL_REMOTE_EXECUTED.py'))
    with tempfile.TemporaryDirectory(prefix='heptatorch-guard-cost-model-') as temporary:
        output=Path(temporary)/'model'
        result=subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'model_guard.py'),str(output)],env={},cwd=temporary,capture_output=True,timeout=180)
        assert result.returncode==0,(result.stdout.decode(),result.stderr.decode())
        model=json.loads((output/'REPORT.json').read_text())
        assert model['status']=='PASS_MODEL_ONLY' and model['case_count']==37 and len(model['mutants'])==8
        assert model['cases']==model_original['cases'] and model['mutants']==model_original['mutants'] and model['source_checks']==model_original['source_checks']
    timing=[]
    for label in ('before','guard'):
        for action in (2,3):
            rows=[row for run in summary['runs'] if run['label']==label for row in run['rows'] if row['action']==action]
            timing.append({'label':label,'action':action,'blocks':len(rows),'cpu_ms_per_query':1000*sum(x['native_cpu_seconds'] for x in rows)/sum(x['queries'] for x in rows),'wall_ms_per_query':sum(x['wall_ns'] for x in rows)/sum(x['queries'] for x in rows)/1000000})
    print(json.dumps({'status':'PASS_GUARD_COST_COMPONENT_ONLY','files_verified':len(actual),'native_queries':24000,'model_cases':37,'mutants_killed':8,'native_image_bytes':cold['native_bytes'],'limits':LIMITS,'timing':timing,'optimization_qualified':False,'original3043_qualified':False,'full_SOURCE_qualified':False},sort_keys=True))
if __name__=='__main__':main()
