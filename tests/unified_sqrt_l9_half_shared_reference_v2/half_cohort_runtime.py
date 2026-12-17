"""One actual2885 Half cohort: three new producers and the immutable shared neg371."""
import ast,fcntl,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
PARENT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
ACTUAL_REPO=PARENT/'repository'
PREFIX=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
ACTUAL=Path('/data/heptatorch-26f138-negation-unified2662-v1/preflight/half_neg/execution-v1')
NEG_REFERENCE=ACTUAL/'reference'
NEG_EXECUTION=ACTUAL/'processes/actual-negation-reference'
NEG_REPORT='1591886e5cff5b371fc7144350cfd8beab1b76d4b032afec6dc7462897b7094d'
PARENT_CONFIG='d2d8c5eaf98b38da3e4e22a3e1caa4aabc1d329933a8863caffe95c6f95c2c0a'
def need(v,m):
    if not v:raise ValueError(m)
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path,expected=None):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'whole ordinary immutable input')
    raw=path.read_bytes();b=path.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable complete bytes and physical identity')
    need(expected is None or identity(raw)['sha256']==expected,'complete fixed source identity: '+str(path));return raw
def save(path,value):
    with Path(path).open('xb') as f:f.write(encoded(value))
def source_inverse():
    plan=json.loads(stable(HERE/'source-inverse.json'));original=gzip.decompress(stable(HERE/'basis-reference-cohort.py.gz'))
    raw=stable(HERE/'reference_cohort.py');text=raw.decode()
    need(identity(raw)==plan['derived'] and identity(original)==plan['original'],'whole successor and original cohort source')
    for row in reversed(plan['edits']):
        need(text.count(row['after'])==row['count'],'exact complete original cohort inverse cardinality')
        text=text.replace(row['after'],row['before'])
    need(text.encode()==original,'whole original reference cohort source recovered')
    def declarations(v):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(v).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=declarations(original),declarations(raw)
    need(set(old)==set(new) and {n for n in old if old[n]!=new[n]}=={'main'},'only explicit execution/custody/reference-origin orchestration differs')
    return plan
def run(original):
    import argparse
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated host coordinator')
    output=a.output.absolute();output.mkdir(parents=True,exist_ok=False);(output/'processes').mkdir()
    inverse=source_inverse();executable=PREFIX/'bin/python3.12';lock=PREFIX/'strict-oracle.lock'
    cfgpath=PARENT/'preflight/admission-config.json';cfg=json.loads(stable(cfgpath,PARENT_CONFIG))
    custroot=ACTUAL_REPO/'tests/typedrelu776_unified2662_v1'
    custody_files=[custroot/n for n in ('reference_custody.py','reference_environment.py','derive.py','basis-wheel-custody.py')]
    for path in custody_files:
        need(identity(stable(path,cfg['producers'][str(path)]['sha256']))==cfg['producers'][str(path)],'whole already qualified private custodian source')
    sys.path.insert(0,str(custroot));custodian=original.module(custroot/'reference_custody.py','shared_half_actual_private_custodian')
    supervisor=REPO/'tests/current_runtime_process.py';need(original.pin(supervisor)['sha256']==original.SUPERVISOR,'complete original process supervisor')
    process=original.module(supervisor,'shared_half_original_process')
    paths={cfgpath,supervisor,Path(__file__).resolve(),HERE/'reference_cohort.py',HERE/'reference_reader.py',
           HERE/'source-inverse.json',HERE/'basis-reference-cohort.py.gz',executable,
           ACTUAL_REPO/'compatibility/pytorch-official-wheel-members.json',*custody_files}
    for repository,families in ((REPO,('half_mul','half_addsub','half_div','numeric_predicates')),
                               (ACTUAL_REPO,('half_neg','numeric_predicates'))):
        paths.update(repository/n for n in ('tests/pytorch_oracle.py','tests/current_runtime_typed_relu_controls.py',
            'compatibility/pytorch-oracle-lock.json','compatibility/upstream-lock.json','build/pytorch-install.json'))
        for family in families:paths.update((repository/'tests'/family).glob('*.py'))
    paths.add(REPO/'tests/current_runtime_half_div_controls.py')
    paths.update(path for path in HERE.iterdir() if path.is_file())
    before={str(path):dict(**identity(stable(path)),mode=stat.S_IMODE(path.stat().st_mode)) for path in sorted(paths)}
    report=dict(schema='heptatorch.shared2662.half2885.three-new-one-shared-actual-reference.v1',status='RUNNING',
        output=str(output),private_prefix=str(PREFIX),sources_before=before,cohorts={},failures=[],
        expected_cases=2885,fresh_collector_groups=['half_mul','half_addsub','half_div'],
        reused_actual_collector_groups=['half_neg'],source_inverse=inverse,
        original_reference_producers_modified=False,original_reference_readers_modified=False,
        native_executed=False,Torch_executed=False,prior_native_PASS_transferred=False,
        reused_actual371_reexecuted=False,private_lock=dict(path=str(lock),mode='LOCK_EX'))
    def execute(name,command,budget):
        directory=output/'processes'/name;directory.mkdir()
        save(directory/'request-intent.json',dict(argv=command,cwd=str(REPO),timeout_seconds=budget))
        receipt=process.execute(command,directory,budget,cwd=REPO,mirror_stderr=False)
        save(directory/'process.json',receipt)
        need(receipt['argv']==command and original.complete(receipt),'whole actual child argv/exit/streams/no cleanup: '+name)
        for channel in ('stdout','stderr'):
            raw=stable(directory/('runner.'+channel),receipt[channel+'_sha256'])
            need(len(raw)==receipt[channel+'_bytes'],'complete actual retained stream: '+name)
        need(json.loads(stable(directory/'runner.json'))==receipt,'entire original persisted terminal receipt')
        return directory,receipt
    def custody(phase):
        value=custodian.verify(ACTUAL_REPO,PREFIX)
        need(value['status']=='PASS_COMPLETE_FIXED_PRIVATE17481_AND_OFFICIAL_WHEEL12567'
             and value['official_member_count']==12567 and value['environment']['files']==17481,'complete private original and independent wheel population')
        parent_before=stable(PARENT/'execution-v1/complete-private-before.json')
        parent_after=stable(PARENT/'execution-v1/complete-private-after.json')
        need(parent_before==parent_after and json.loads(parent_before)==value,'same whole actual private installation as shared776/unary15')
        save(output/('private-'+phase+'.json'),value);report['private_'+phase]=identity(encoded(value))
        report['parent_complete_private_before']=identity(parent_before);report['parent_complete_private_after']=identity(parent_after)
    try:
        print(json.dumps(dict(status='WAITING_FOR_EXISTING_PRIVATE_REFERENCE_LOCK',path=str(lock))),flush=True)
        with lock.open('rb') as locked:
            fcntl.flock(locked.fileno(),fcntl.LOCK_EX);custody('before')
            for family,(count,expected) in original.EXPECTED.items():
                repository=ACTUAL_REPO if family=='half_neg' else REPO
                producer=repository/'tests'/family/'reference.py';need(original.pin(producer)['sha256']==expected,'complete unchanged original collector')
                if family=='half_neg':
                    reference,execution=NEG_REFERENCE,NEG_EXECUTION
                    need(identity(stable(reference/'report.json',NEG_REPORT))['bytes']==961522,'whole fixed shared actual371 report')
                    receipt=json.loads(stable(execution/'process.json'))
                    need(original.complete(receipt) and receipt['pid']==4169293,'actual shared371 original process')
                    origin='REUSED_FIXED_ACTUAL371_WITH_COMPLETE_UNCHANGED_READER'
                else:
                    reference=output/family/'reference';reference.parent.mkdir()
                    command=[str(executable),'-B',str(producer),'--output',str(reference)]
                    execution,receipt=execute(family+'-actual-reference',command,1200)
                    origin='FRESH_ACTUAL_REFERENCE_WITH_COMPLETE_UNCHANGED_READER';report['Torch_executed']=True
                reader_path=output/(family+'-complete-reader.json')
                command=[sys.executable,'-I','-S','-B',str(HERE/'reference_reader.py'),
                    '--repository',str(repository),'--family',family,'--reference',str(reference),
                    '--execution',str(execution),'--output',str(reader_path)]
                _,reader_process=execute(family+'-original-reader',command,1200)
                reread=json.loads(stable(reader_path))
                need(reread['status']=='PASS_COMPLETE_ORIGINAL_REFERENCE_READER_AT_ACTUAL_PRODUCER'
                     and reread['cases']==count and reread['original_process']==receipt,'whole complete original reader and actual process join')
                item=dict(status='PASS_COMPLETE_ACTUAL_REFERENCE_AND_UNCHANGED_READER',origin=origin,
                    repository=str(repository),reference=str(reference),execution=str(execution),
                    process=receipt,reader_process=reader_process,complete_cases=count,
                    report=identity(stable(reference/'report.json')),case_sha256=reread['case_sha256'],
                    complete_original_reader_report=dict(path=str(reader_path),**identity(stable(reader_path))),
                    complete_original_reader_inputs=reread['complete_original_reader_inputs'],
                    no_host_expected_values_computed=True)
                report['cohorts'][family]=item
                print(json.dumps(dict(family=family,status=item['status'],origin=origin,cases=count)),flush=True)
            custody('after')
            need(stable(output/'private-before.json')==stable(output/'private-after.json'),'entire private environment unchanged')
        after={str(path):dict(**identity(stable(path)),mode=stat.S_IMODE(path.stat().st_mode)) for path in sorted(paths)}
        need(after==before,'all complete sources/Python bytes and modes unchanged')
        report.update(sources_after=after,all_complete_original_inputs_unchanged=True,private_environment_whole_before_after_equal=True)
        need(len(report['cohorts'])==4 and sum(x['complete_cases'] for x in report['cohorts'].values())==2885,'entire actual4 reference population')
        report.update(status='PASS_ALL_FOUR_ACTUAL_REFERENCE_POPULATIONS_THREE_NEW_ONE_REUSED_AND_COMPLETE_CUSTODY',complete_cases=2885)
    except BaseException as error:
        report.update(status='FAIL_SHARED_HALF2885_ACTUAL_REFERENCE_COHORT',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        report['failures'].append(dict(type=type(error).__name__,error=str(error)))
    save(output/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','complete_cases','failures','error')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
