"""Collect a new complete original33 F64 reference with actual external process custody."""
import argparse,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f6448-original33-fresh-reference-v1')
REPO=Path('/data/heptatorch-26f138-typedrelu776-unary15-successor-v1/repository')
FROZEN=Path('/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110')
PACKAGE=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2/repository/tests/typedrelu776_unified2662_v1')
sys.path.insert(0,str(PACKAGE))
import reference_custody
PREFIX=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
    with p.open('xb') as f:f.write(js(v))
def module(path,name,pin):
    raw=path.read_bytes();need(identity(raw)['sha256']==pin,'whole unchanged original module')
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def entity(path):
    path=Path(path).resolve(strict=True);s=path.lstat();raw=path.read_bytes()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(),'ordinary complete execution entity')
    after=path.stat();need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'stable original execution entity')
    return dict(path=str(path),**identity(raw),mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original reference coordinator')
    need(Path(__file__).resolve()==ROOT/'fresh_reference.py','actual saved coordinator source')
    out=ROOT/'actual-v1';out.mkdir(exist_ok=False);execution=out/'execution';execution.mkdir();snapshots=out/'process-inputs';snapshots.mkdir()
    producer=FROZEN/'frozen719/reference.py';python=PREFIX/'bin/python3.12';env=Path('/usr/bin/env')
    process_path=REPO/'tests/current_runtime_process.py'
    process=module(process_path,'fresh_original33_process','36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    need(identity(producer.read_bytes())['sha256']=='5ee02afbf977dc530aa5620deee48e8ceeb17889f2ac417f6777e1d41685a91e','whole original33 producer unchanged')
    originals={'python.bin':python,'env.bin':env,'producer.py':producer,'supervisor.py':process_path,'coordinator.py':Path(__file__)}
    entities={}
    for name,path in originals.items():
        observed=entity(path);raw=path.read_bytes();target=snapshots/name
        with target.open('xb') as f:f.write(raw)
        target.chmod(observed['mode']);need(identity(target.read_bytes())=={k:observed[k] for k in ('bytes','sha256')},'entire actual executable and producer snapshot')
        entities[name]=observed
    result=dict(schema='heptatorch.original33.fresh-reference-process-custody.v1',status='FAIL_INCOMPLETE',historical_reference_modified=False,
        historical_argv_or_Python_entity_inferred=False,original_reference_producer_modified=False,native_executed=False,whole_project_status='HOLD',process_inputs=entities,
        external_actual_process_custody=True,reference_report_has_embedded_PID_or_argv=False)
    argv=[str(env),'ATEN_CPU_CAPABILITY=avx2','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1','OPENBLAS_NUM_THREADS=1','TMPDIR='+str(ROOT/'scratch'),
        str(python),'-B',str(producer),'--repository',str(REPO),'--candidate',str(FROZEN/'frozen-candidate719'),'--output',str(out/'reference')]
    save(execution/'request.json',dict(argv=argv,cwd=str(REPO),timeout_seconds=1200))
    try:
        with (PREFIX/'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=reference_custody.verify(REPO,PREFIX);save(out/'complete-private-before.json',before)
            try:
                receipt=process.execute(argv,execution,1200,cwd=REPO);save(execution/'process.json',receipt)
            finally:
                after=reference_custody.verify(REPO,PREFIX);save(out/'complete-private-after.json',after)
                need(before==after,'all17481 private and12567 official immutable members unchanged')
        need(receipt['argv']==argv and receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
             and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('execution_error') and not receipt.get('error')
             and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'actual original producer completion and both EOFs')
        for channel in ('stdout','stderr'):
            raw=(execution/('runner.'+channel)).read_bytes();need(identity(raw)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'complete actual streams')
        need(json.loads((execution/'runner.json').read_bytes())==receipt,'entire original supervisor process receipt')
        raw=(out/'reference/report.json').read_bytes();report=json.loads(raw)
        need(report['status']=='OBSERVED' and report['torch_executed'] is True and report['native_executed'] is False and report['inputs_unchanged'] is True
             and len(report['groups'])==33 and len(report['boundary_cases'])==12 and not report['failures']
             and report['cpu_capability']=='AVX2' and report['num_threads']==1,'fresh complete original33+12 fixed-wheel observation')
        for name,path in originals.items():need(entity(path)==entities[name],'all actual execution source and interpreter identities unchanged')
        result.update(status='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY',Torch_executed=True,
            reference_report=identity(raw),process=receipt,private_before=identity(js(before)),private_after=identity(js(after)),
            fresh_numerical_groups=33,fresh_boundary_cases=12,input_values=sum(g['input_values'] for g in report['groups']),
            unchanged_original_allocation_recovery_values=True,all_inputs_unchanged=True)
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','fresh_numerical_groups','fresh_boundary_cases','input_values','error')}),flush=True)
    return 0 if result['status']=='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY' else 1
if __name__=='__main__':raise SystemExit(main())
