"""Bind all four actual shared reference populations without changing any producer root."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
COHORT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half-shared-reference-v2/report.json')
SOURCE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_half_shared_reference_v2')
REPO=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
PARENT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
PREFIX=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
COUNTS=dict(half_mul=312,half_neg=371,half_addsub=1006,half_div=1196)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def complete(p):
    return p['started'] is True and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 \
        and not p['forced_cleanup'] and not p.get('timed_out') and not p.get('error') and not p.get('execution_error') \
        and not p['cleanup_errors'] and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups']
def bind_actual(path,repo,prefix,inputs):
    need(Path(path).resolve(strict=True)==COHORT and Path(repo).resolve(strict=True)==REPO and Path(prefix).resolve(strict=True)==PREFIX,
        'exact actual shared cohort and original arithmetic source repository')
    report=json.loads(inputs.bind(COHORT))
    need(report['schema']=='heptatorch.shared2662.half2885.three-new-one-shared-actual-reference.v1'
        and report['status']=='PASS_ALL_FOUR_ACTUAL_REFERENCE_POPULATIONS_THREE_NEW_ONE_REUSED_AND_COMPLETE_CUSTODY'
        and report['complete_cases']==2885 and report['failures']==[] and report['reused_actual371_reexecuted'] is False
        and report['original_reference_producers_modified'] is False and report['original_reference_readers_modified'] is False
        and report['private_environment_whole_before_after_equal'] is True and report['sources_before']==report['sources_after'],
        'complete actual three-new/one-reused unchanged original reference cohort')
    for p,row in report['sources_before'].items():
        raw=inputs.bind(p,row['sha256'])
        need(pin(raw)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(Path(p).stat().st_mode)==row['mode'],
            'every complete cohort source/Python byte and mode')
    for phase in ('before','after'):
        raw=inputs.bind(COHORT.parent/('private-'+phase+'.json'),report['private_'+phase]['sha256'])
        need(pin(raw)==report['private_'+phase],'whole original actual private custody file')
    need(inputs.bind(COHORT.parent/'private-before.json')==inputs.bind(COHORT.parent/'private-after.json'),'identical complete private before/after')
    need(set(report['cohorts'])==set(COUNTS),'all four actual shared populations')
    for family,count in COUNTS.items():
        item=report['cohorts'][family];repository=Path(item['repository'])
        need(repository==(PARENT/'repository' if family=='half_neg' else REPO),'each actual producer root stays unchanged')
        need(item['status']=='PASS_COMPLETE_ACTUAL_REFERENCE_AND_UNCHANGED_READER' and item['complete_cases']==count,
             'entire original actual population')
        reference=Path(item['reference']);execution=Path(item['execution'])
        rraw=inputs.bind(reference/'report.json',item['report']['sha256']);actual=json.loads(rraw)
        process=json.loads(inputs.bind(execution/'process.json'))
        need(pin(rraw)==item['report'] and process==item['process'] and complete(process),'whole actual original reference process and report')
        need(process['argv']==[str(PREFIX/'bin/python3.12'),'-B',str(repository/'tests'/family/'reference.py'),'--output',str(reference)]
            and actual['actual_process']['argv']==process['argv'] and actual['actual_process']['pid']==process['pid'],
            'true original producer argv/PID and same physical private interpreter')
        for channel in ('stdout','stderr'):
            raw=inputs.bind(execution/('runner.'+channel),process[channel+'_sha256'])
            need(len(raw)==process[channel+'_bytes'],'whole actual original reference stream')
        p=item['complete_original_reader_report'];rr=inputs.bind(p['path'],p['sha256']);reader=json.loads(rr)
        need(pin(rr)=={k:p[k] for k in ('bytes','sha256')} and reader['status']=='PASS_COMPLETE_ORIGINAL_REFERENCE_READER_AT_ACTUAL_PRODUCER'
            and reader['original_process']==process and reader['cases']==count and reader['original_reader_modified'] is False
            and reader['process_launch_attempts']==[] and reader['all_complete_inputs_unchanged'] is True
            and reader['actual_flags']==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0),
            'entire original reference reader execution with real isolated flags')
        reader_dir=COHORT.parent/'processes'/(family+'-original-reader')
        receipt=json.loads(inputs.bind(reader_dir/'process.json'))
        need(receipt==item['reader_process']==json.loads(inputs.bind(reader_dir/'runner.json')) and complete(receipt),
            'whole independent reference-reader original process and terminals')
        command=[sys.executable,'-I','-S','-B',str(SOURCE/'reference_reader.py'),'--repository',str(repository),
            '--family',family,'--reference',str(reference),'--execution',str(execution),'--output',p['path']]
        need(receipt['argv']==command and json.loads(inputs.bind(reader_dir/'request-intent.json'))['argv']==command,
            'actual isolated reader argv and durable request')
        for channel in ('stdout','stderr'):
            raw=inputs.bind(reader_dir/('runner.'+channel),receipt[channel+'_sha256'])
            need(len(raw)==receipt[channel+'_bytes'],'whole isolated original-reader stream')
        need(reader['complete_original_reader_inputs']==item['complete_original_reader_inputs'],'complete actual reference input join')
        for p,row in reader['complete_original_reader_inputs'].items():
            raw=inputs.bind(p,row['sha256'])
            need(len(raw)==row['bytes'] and stat.S_IMODE(Path(p).stat().st_mode)==row['mode'],'every complete original row/blob/source input')
    return report
def custody(report,inputs):
    cfgpath=PARENT/'preflight/admission-config.json'
    cfg=json.loads(inputs.bind(cfgpath,'d2d8c5eaf98b38da3e4e22a3e1caa4aabc1d329933a8863caffe95c6f95c2c0a'))
    root=PARENT/'repository/tests/typedrelu776_unified2662_v1'
    for name in ('reference_custody.py','reference_environment.py','derive.py','basis-wheel-custody.py'):
        path=root/name;row=cfg['producers'][str(path)]
        need(pin(inputs.bind(path,row['sha256']))==row,'whole already qualified original complete private custodian')
    prior=list(sys.path);sys.path.insert(0,str(root))
    try:
        spec=importlib.util.spec_from_file_location('half2514_whole_actual_private_custodian',root/'reference_custody.py')
        value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
        observed=value.verify(PARENT/'repository',PREFIX)
    finally:sys.path[:]=prior
    need(observed==json.loads(inputs.bind(COHORT.parent/'private-before.json'))==json.loads(inputs.bind(COHORT.parent/'private-after.json')),
        'every actual private17481 and independent officialZIP12567 byte and mode remains unchanged')
    return observed
