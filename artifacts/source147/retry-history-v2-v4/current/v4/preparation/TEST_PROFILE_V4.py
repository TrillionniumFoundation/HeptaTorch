"""Use complete genuine110 input bytes to test the exact metadata/schema repair.

Pure validation only: no SOURCE, model, compiler, interpreter, or native admission.
"""
import ast, copy, hashlib, json, pathlib, types, zipfile

ROOT=pathlib.Path(__file__).resolve().parent
V2=pathlib.Path('/workspace/heptatorch-source147-stage-repair-v2')
T2=pathlib.Path('/tmp/heptatorch-source147-stage-repair-v2/derived-values')
T3=pathlib.Path('/tmp/heptatorch-source147-profile-repair-v4/derived-values')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
def module(p):
    m=types.ModuleType(p.stem);m.__file__=str(p);exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m

def main():
    m=module(ROOT/'prepared/MATERIALIZE_SOURCE147.v4.py')
    new=module(T3/'stage/CURRENT_TARGET_INTEGRATION.py')
    old=module(T2/'stage/CURRENT_TARGET_INTEGRATION.py')
    q=json.loads((T3/'stage/CURRENT_STATIC_REQUEST.json').read_bytes())
    index=json.loads((T3/'inputs/current/SOURCE_INDEX.json').read_bytes())
    original_index=json.loads((T3/'inputs/current/ORIGIN_SOURCE_INDEX.json').read_bytes())
    profile=json.loads((T3/'inputs/current/PROFILE.json').read_bytes())
    inputs={}
    for role,filename in [('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json')]:
        row=q['current_endpoint'][role];raw=(T3/'inputs/current'/filename).read_bytes()
        assert pin(raw)==new.ident(row);inputs[row['path']]=raw
    prow=q['ci_revision']['canonical_profile'];praw=(T3/'inputs/current/PROFILE.json').read_bytes()
    assert pin(praw)==new.ident(prow);inputs[prow['path']]=praw
    source_rows=[]
    archive=pathlib.Path('/tmp/heptatorch-classification1799-run52918443892/complete.zip')
    with zipfile.ZipFile(archive)as z:
        for group,directory,count in new.GROUPS:
            assert len(index[group])==count
            for name,row in index[group].items():
                raw=z.read('native-root/restored/'+directory+'/'+name)
                assert pin(raw)==new.ident(row)
                inputs[row['path']]=raw;source_rows.append(dict(group=group,name=name,**row))
    assert len(source_rows)==110 and sum(r['bytes']for r in source_rows)==32967803
    reads=[]
    def read(path,expected=None):
        raw=inputs[str(path)]
        if expected is not None:assert pin(raw)==new.ident(expected)
        reads.append(dict(path=str(path),**pin(raw)))
        return raw
    endpoint=new.ci147_canonical_metadata(q,read)
    assert len(endpoint['complete_member_relations'])==110 and len(reads)==114
    checks=[dict(name='entire_original_canonical_metadata_definition_with_all110_actual_complete_sources',pass_=True,reads=114,source_bytes=32967803)]
    def refuse(name,fn,expected=None):
        try:fn()
        except(AssertionError,KeyError,ValueError)as e:
            if expected is not None:assert str(e)==expected,(name,str(e))
            checks.append(dict(name=name,pass_=True,error=str(e)))
        else:raise AssertionError('accepted '+name)
    refuse('v2_exact_original_definition_rejects_actual_four_count_PROFILE',lambda:old.ci147_canonical_metadata(q,read),'all actual source147 counts')
    def mutated(profile_change=None,index_change=None,origin_change=None):
        qq=copy.deepcopy(q);rr=dict(inputs)
        for role,base,change in [('source_index',index,index_change),('original_index',original_index,origin_change)]:
            if change is not None:
                obj=copy.deepcopy(base);change(obj);raw=enc(obj);row=qq['current_endpoint'][role]
                row.update(pin(raw));qq['ci_revision']['current_endpoint'][role]=dict(row);rr[row['path']]=raw
        if profile_change is not None:
            obj=copy.deepcopy(profile);profile_change(obj);raw=enc(obj);row=qq['ci_revision']['canonical_profile'];row.update(pin(raw));rr[row['path']]=raw
        def altered_read(path,expected=None):
            raw=rr[str(path)]
            if expected is not None:assert pin(raw)==new.ident(expected)
            return raw
        return new.ci147_canonical_metadata(qq,altered_read)
    for key in ['functions','blocks','instructions','units_planned']:
        refuse('wrong_PROFILE_'+key,lambda k=key:mutated(profile_change=lambda x:x['source_counts'].__setitem__(k,x['source_counts'][k]+1)),'all actual source147 counts')
    refuse('extraneous_external_calls_PROFILE_field',lambda:mutated(profile_change=lambda x:x['source_counts'].__setitem__('external_calls',26562)),'all actual source147 counts')
    for role in ['index_change','origin_change']:
        for key in ['functions','blocks','instructions','external_calls','unit_count']:
            change=lambda x,k=key:x.__setitem__(k,x[k]+1)
            refuse('wrong_'+role+'_'+key,lambda r=role,c=change:mutated(**{r:c}),'all actual source147 counts')
        refuse('missing_external_calls_'+role,lambda r=role:mutated(**{r:lambda x:x.pop('external_calls')}))
    change=lambda x:x.__setitem__('external_calls',26563)
    refuse('both_indices_same_wrong_external_count',lambda:mutated(index_change=change,origin_change=change),'all actual source147 counts')
    for name in ['CURRENT_PHYSICAL_GATE.py','FULL_SEMANTIC_CORE_CURRENT.py','CORE_GROUP_TASK_CURRENT.py','PAGE_CURSOR_QUERY_INTEGRATION.py','PAGE_CURSOR_QUERY_GROUP_TASK.py']:
        assert(T2/'stage'/name).read_bytes()==(T3/'stage'/name).read_bytes()
    assert(T2/'stage/CURRENT_TARGET_INTEGRATION.py').read_bytes()[:59166]==(T3/'stage/CURRENT_TARGET_INTEGRATION.py').read_bytes()[:59166]
    changes=m.retry_definitions((T2/'stage/CURRENT_TARGET_INTEGRATION.py').read_bytes());changed=m.retry_definitions((T3/'stage/CURRENT_TARGET_INTEGRATION.py').read_bytes())
    assert [n for n in changes if changes[n]!=changed.get(n)]==['ci147_canonical_metadata']
    checks.append(dict(name='entire_original59166_helper_prefix_and_all_unchanged_functions_and_independent_physical_gate',pass_=True))
    spec=json.loads((T3/'metadata/INSTALL_SPEC.json').read_bytes())
    def previous_read(row):
        p=row['path']
        if '/r56-current110-source147-actual-v1/'in p:local=ROOT/'inputs/actual-v1'/p.rsplit('/',1)[1]
        elif '/r56-current110-source147-actual-v2/'in p:local=V2/'actual-source'/p.split('/r56-current110-source147-actual-v2/')[1]
        elif '/r56-current110-source147-proposal-v2/'in p:local=V2/'proposal-source'/p.split('/r56-current110-source147-proposal-v2/')[1]
        elif '/r56-current110-source147-actual-v3/'in p:local=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v3/actual-source')/p.split('/r56-current110-source147-actual-v3/')[1]
        else:raise AssertionError(p)
        raw=local.read_bytes();assert pin(raw)==new.ident(row);return raw
    m.verify_previous_source147_failure(previous_read,spec)
    checks.append(dict(name='complete_actual_failed_v1_and_v2_reports_receipts_and_all_artifacts_preserved_and_validated',pass_=True))
    assert len(spec['fixed_inputs'])==2073 and len(spec['closed_directories'])==33
    report=dict(schema='heptatorch.current110.source147.profile-schema-pure-checks.v4',status='PASS_COMPLETE110_SCHEMA_REPAIR_AND_COUNT_NEGATIVES',checks=checks,check_count=len(checks),complete_actual_source_rows=source_rows,full_original_checks=json.loads((ROOT/'prepared/ACTUAL_LOCAL_CHECKS_ORIGINAL26.json').read_bytes()),SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
    (ROOT/'prepared/ACTUAL_LOCAL_CHECKS_PROFILE.json').write_bytes(enc(report))
    print(json.dumps(dict(status=report['status'],check_count=len(checks),original_checks=report['full_original_checks']['check_count'],sources=110,source_bytes=32967803)))

if __name__=='__main__':main()
