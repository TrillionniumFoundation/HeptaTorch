"""Recompute exported Owner censuses, profile arithmetic, and evidence pins."""
import hashlib, json, lzma, math, statistics, types, zlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def read(path): return json.loads(path.read_bytes())
def pin(raw): return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def verify():
    report=read(ROOT/'records/capture/REPORT.json')
    assert report['status']=='PASS_DIAGNOSTIC_FULL_OWNER_PROFILE_ONLY'
    assert report['native_exit_code']==0 and not report['cleanup_errors']
    for key,name in [('harness','profile_owner_capture.py'),('owner_observer','owner_observer.py'),('owner_client','owner_client.py')]:
        assert pin((ROOT/name).read_bytes())=={k:report[key][k] for k in ('bytes','sha256')}
    observer=types.ModuleType('original_observer');observer.__file__=str(ROOT/'owner_observer.py')
    exec(compile((ROOT/'owner_observer.py').read_bytes(),observer.__file__,'exec'),observer.__dict__)
    directory=ROOT/'records/capture/owners';index=read(directory/'index.json')
    assert len(index)==11
    snapshots=[];censuses=[]
    for row in index:
        raw=lzma.decompress((directory/row['raw']).read_bytes())
        assert pin(raw)=={'bytes':row['length'],'sha256':row['sha256']}
        census_raw=(directory/row['census']['path']).read_bytes()
        assert pin(census_raw)=={k:row['census'][k] for k in ('bytes','sha256')}
        census=json.loads(census_raw);memory=observer.Memory(raw)
        nodes={}
        for i in range(1,memory.q(8)):
            node=observer.indexed_node(memory,i)
            assert node[38] in (0,1)
            if node[38]:nodes[str(i)]=list(node)
        rebuilt={'label':row['label'],'frame':row['frame'],'slots':memory.slots,'next_node':memory.q(8),
                 'live_counts':memory.live_counts(),
                 'all_eight_live_tables':{str(k):{str(t):list(v) for t,v in observer.live_rows(memory,k).items()} for k in range(1,9)},
                 'all_live_descriptors84':nodes}
        assert rebuilt==census
        snapshots.append(raw);censuses.append(census)
    root_memory=observer.Memory(snapshots[0]);root_token=next(iter(observer.live_rows(root_memory,1)))
    root_row=root_memory.row(1,root_token)
    assert observer.descriptor_only_contract(snapshots[-1],root_row[6],root_row[2],root_row[3])
    captures=[]
    for i,case in enumerate(report['cases']):
        trio=censuses[1+3*i:4+3*i]
        normalized=[{k:v for k,v in c.items() if k!='label'} for c in trio]
        assert normalized[0]==normalized[1]==normalized[2]
        assert snapshots[1+3*i]==snapshots[2+3*i]==snapshots[3+3*i]
        assert case['all_three_full_owner_bytes_equal'] and case['complete_census_equal_except_label']
        assert case['owner_bytes']==len(snapshots[1+3*i]) and case['next_node']==trio[0]['next_node']
        assert case['slots']==64 and case['live_descriptors']==4
        captures.append({'churn':case['churn_constructions'],'owner_bytes':case['owner_bytes'],'next_node':case['next_node'],
                         'fresh_ms':case['fresh_capture']['wall_ns']/1e6,'cached_ms':case['cached_capture']['wall_ns']/1e6,
                         'standalone_compress_ms':case['standalone_original_compression_ns']/1e6})
    actions=[]
    for version,harness in [(1,'compare_query_actions.py'),(2,'compare_query_actions_v2.py'),(3,'compare_query_actions_v3.py')]:
        run=read(ROOT/('records/action-v%d/REPORT.json'%version))
        assert run['native_exit_code']==0 and not run['cleanup_errors']
        assert run['native']==report['native'] and run['observed_rlimit_as']==[4294967296]*2
        assert pin((ROOT/harness).read_bytes())==run['harness']
        assert len(run['rows'])==6 and sum(x['queries'] for x in run['rows'])==6000
        assert all(x['all_observations_true'] and x['full_owner_bytes_unchanged'] for x in run['rows'])
        if version==1:
            assert run['status']=='FAIL' and run['failure']['type']=='AssertionError'
        else:
            assert run['status']=='PASS_DIAGNOSTIC_ACTION_COST_ONLY' and run['all110_inputs_unchanged']
            assert run['after_public_release']=={'action2':False,'action3':True}
        for action in (2,3):
            rows=[x for x in run['rows'] if x['action']==action]
            item={'version':version,'action':action,'queries':3000,'native_cpu_ms_per_query':sum(x['native_cpu_seconds'] for x in rows)/3,
                  'median_wall_ms_per_query':statistics.median(x['wall_ns']/x['queries']/1e6 for x in rows)}
            if version==3:
                for row in rows:
                    assert row['native_counter_delta']=={k:row['native_counters_after'][k]-row['native_counters_before'][k] for k in row['native_counters_before']}
                    assert row['native_counter_delta']['major_faults']==0
                item['minor_faults_per_query']=sum(x['native_counter_delta']['minor_faults'] for x in rows)/3000
            actions.append(item)
    inventory_path=ROOT/'records/QUERY_WRITE_INVENTORY.json'
    raw=inventory_path.read_bytes() if inventory_path.exists() else zlib.decompress((ROOT/'records/QUERY_WRITE_INVENTORY.json.zlib').read_bytes())
    inventory=json.loads(raw);review=read(ROOT/'records/INDEPENDENT_HELPER_REVIEW.json')
    assert pin(raw)==review['inventory'] and pin((ROOT/'analyze_query_closure.py').read_bytes())==review['analyzer']
    assert inventory['closure_count']==390 and len(inventory['calls'])==7065
    assert not inventory['query_is_read_only'] and not inventory['transaction_bypass_qualified']
    assert inventory['remaining_putw_word_offsets_after_collector_pruning']==[0,4016]
    assert all(x['out_one_negative_control_reachable_putw_count']==4 for x in inventory['collector_out_zero_proofs'])
    machine=read(ROOT/'records/machine/REPORT.json')
    assert machine['native']=={k:report['native'][k] for k in ('bytes','sha256')}
    for name,entry in machine['snippets'].items():
        assert pin((ROOT/('records/machine/'+name+'.bin')).read_bytes())==entry['machine']
        assert pin((ROOT/('records/machine/'+name+'.objdump.txt')).read_bytes())==entry['disassembly']
    return {'status':'PASS_OFFLINE_PROFILE_EVIDENCE_ONLY','owner_full_censuses_recomputed':len(index),
            'captures':captures,'action_profiles':actions,'query_helper_closure':390,
            'transaction_optimization_qualified':False,'original3043_qualified':False,'full_SOURCE_qualified':False}

if __name__=='__main__': print(json.dumps(verify(),sort_keys=True,indent=2))
