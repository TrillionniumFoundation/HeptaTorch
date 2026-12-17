"""Pure unchanged original33 Reference with complete new external process custody."""
import argparse,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f6448-original33-fresh-reference-v1')
FROZEN=Path('/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110')
REPO=Path('/data/heptatorch-26f138-typedrelu776-unary15-successor-v1/repository')
PREFIX=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
PACKAGE=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2/repository/tests/typedrelu776_unified2662_v1')
sys.path.insert(0,str(PACKAGE));import reference_custody
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name,pin):
    raw=path.read_bytes();need(identity(raw)['sha256']==pin,'whole original source identity')
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();out=a.output.absolute();out.mkdir(exist_ok=False)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original pure reference predicates enabled')
    attempts=[]
    def audit(event,args):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise ValueError('no native or Torch process in full fresh reference pure reader')
        if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
            attempts.append(event);raise ValueError('no Torch import in full fresh reference pure reader')
    sys.addaudithook(audit)
    result=dict(schema='heptatorch.original33.fresh-reference.complete-pure.v1',status='FAIL_INCOMPLETE',native_executed=False,Torch_executed=False,
        historical_reference_modified=False,historical_missing_argv_or_Python_reconstructed=False,new_reference_external_actual_process_custody=True,
        new_reference_report_has_embedded_PID_or_argv=False,original_Reference_code_modified=False,whole_project_status='HOLD')
    try:
        bridge=module(FROZEN/'bridge.py','fresh_original33_entire_frozen_bridge','af9707abdfe0f2982a19920991cdc30e43670b859ce442eb0950b0e9ebb3fb45')
        with bridge.original_modules() as (old,run,startup):
            inputs=old['common'].Inputs();actual=ROOT/'actual-v1';saved=json.loads(inputs.bind(actual/'report.json'))
            inputs.bind(Path(__file__).resolve());inputs.bind(FROZEN/'bridge.py','af9707abdfe0f2982a19920991cdc30e43670b859ce442eb0950b0e9ebb3fb45')
            for path,pin in startup.rows.items():inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
            for path in sorted(PACKAGE.rglob('*')):
                if path.is_file():inputs.bind(path)
            need(saved['status']=='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY','complete newly observed reference')
            before=inputs.bind(actual/'complete-private-before.json',saved['private_before']['sha256']);after=inputs.bind(actual/'complete-private-after.json',saved['private_after']['sha256'])
            need(before==after and identity(before)==saved['private_before']==saved['private_after'],'whole private before/after source and wheel equality')
            environment=reference_custody.verify(REPO,PREFIX);need(environment==json.loads(before),'all actual private bytes and official wheel members unchanged')
            for rel,pin in environment['environment']['inventory'].items():inputs.bind(PREFIX/rel,pin['sha256'],pin['bytes'],pin['mode'])
            inputs.bind(environment['anchor']['path'],environment['anchor']['sha256'],environment['anchor']['bytes'])
            inputs.bind(environment['environment']['manifest']['path'],environment['environment']['manifest']['sha256'])
            for name,pin in saved['process_inputs'].items():
                raw=inputs.bind(pin['path'],pin['sha256'],pin['bytes'],pin['mode']);snapshot=inputs.bind(actual/'process-inputs'/name,pin['sha256'],pin['bytes'],pin['mode'])
                need(raw==snapshot,'whole actual interpreter env executable producer supervisor and coordinator snapshots')
            receipt=saved['process'];execution=actual/'execution'
            need(json.loads(inputs.bind(execution/'process.json'))==json.loads(inputs.bind(execution/'runner.json'))==receipt,'complete original actual process receipts')
            request=json.loads(inputs.bind(execution/'request.json'));need(request['argv']==receipt['argv'] and request['cwd']==str(REPO) and request['timeout_seconds']==receipt['timeout_seconds']==1200,'actual argv cwd and budget')
            expected=[str(Path('/usr/bin/env')),'ATEN_CPU_CAPABILITY=avx2','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1','OPENBLAS_NUM_THREADS=1','TMPDIR='+str(ROOT/'scratch'),
                str(PREFIX/'bin/python3.12'),'-B',str(FROZEN/'frozen719/reference.py'),'--repository',str(REPO),'--candidate',str(FROZEN/'frozen-candidate719'),'--output',str(actual/'reference')]
            need(receipt['argv']==expected and receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error')
                and not receipt.get('execution_error') and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'actual original process, exact source argv and both physical EOFs')
            for channel in ('stdout','stderr'):inputs.bind(execution/('runner.'+channel),receipt[channel+'_sha256'],receipt[channel+'_bytes'])
            plan=old['corpus'].groups(inputs,json.loads(inputs.bind(FROZEN/'frozen-candidate719/original55-mapping.json')))
            report_path=actual/'reference/report.json';report_raw=inputs.bind(report_path,saved['reference_report']['sha256'],saved['reference_report']['bytes']);doc=json.loads(report_raw)
            for path,pin in doc['inputs'].items():inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
            reference=run.Reference(report_path,saved['reference_report']['sha256'],inputs,plan,bridge.PRODUCER)
            need(reference.data==doc and doc['cpu_capability']=='AVX2' and doc['num_threads']==1,'entire unchanged original Reference constructor on fresh report')
            tree={}
            for p in sorted(actual.rglob('*')):
                s=p.lstat();need(not stat.S_ISLNK(s.st_mode),'ordinary complete fresh reference evidence tree')
                if stat.S_ISDIR(s.st_mode):continue
                need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary unique raw evidence file')
                b=inputs.bind(p);tree[p.relative_to(actual).as_posix()]=dict(**identity(b),mode=stat.S_IMODE(s.st_mode))
            need(inputs.unchanged() is True and not attempts and 'torch' not in sys.modules,'all original files unchanged and pure reading only')
            result.update(status='PASS_COMPLETE_FRESH_ORIGINAL33_REFERENCE_RAW_READBACK',reference_report=identity(report_raw),original_Reference_SHA256=bridge.ORIGINAL_RUN,
                numerical_groups=len(plan),boundary_cases=len(doc['boundary_cases']),input_values=sum(g['input_values'] for g in plan),
                full_reference_evidence_inventory=tree,complete_evidence_files=len(tree),complete_evidence_bytes=sum(x['bytes'] for x in tree.values()),
                complete_bound_inputs=len(inputs.rows),inputs=inputs.rows,all_inputs_unchanged=True,official_wheel_members=12567,private_installation_members=17481,
                producer_source_sha256='5ee02afbf977dc530aa5620deee48e8ceeb17889f2ac417f6777e1d41685a91e',original_frozen_producer_namespace_preserved=True,
                old_reference_SHA256='b1dafeed270b4dd226c349dece9d7f6213c2dabd34681685d97ec13c068e9b11')
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    result['process_or_Torch_attempts']=attempts
    with (out/'report.json').open('xb') as f:f.write(js(result))
    print(json.dumps({k:result.get(k) for k in ('status','numerical_groups','boundary_cases','input_values','complete_evidence_files','complete_bound_inputs','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_FRESH_ORIGINAL33_REFERENCE_RAW_READBACK' else 1
if __name__=='__main__':raise SystemExit(main())
