"""Read complete actual new references and external process custody without executing Torch."""
import json,stat,struct
from pathlib import Path
from derive import need,identity,encoded,REFERENCE
import reference_custody,reference_environment
REFERENCE_REPO=Path('/data/heptatorch-26f138-typedrelu776-unary15-successor-v1/repository')
PREFIX=reference_environment.PREFIX
LABELS=('unsupported-F64-sqrt','unsupported-F64-detach','unsupported-F64-data-alias')
NEW3_SHA='a627efba8ffd061bd7234720b7109242938de3c0acdf8db4318d199ec5a48ac7'
def shared_wheel_alias(path,info):
    path=Path(path).absolute();wheel=PREFIX/'pytorch-reference-wheel.whl';alias=reference_environment.KNOWN_WHEEL_ALIAS
    if path not in (wheel,alias):return False
    a,b=wheel.lstat(),alias.lstat();need(not wheel.is_symlink() and not alias.is_symlink() and stat.S_ISREG(a.st_mode) and stat.S_ISREG(b.st_mode)
        and reference_environment.physical(a)==reference_environment.physical(b)==reference_environment.physical(info)
        and a.st_nlink==2 and a.st_size==209530490 and stat.S_IMODE(a.st_mode)==0o600,'only the exact preserved two-name official wheel inode')
    return True
class Reader:
    def __init__(self,profile):self.profile=profile;self.private=None
    def custody(self,kind,inputs):
        cfg=self.profile.config['references'][kind];root=Path(cfg['root']).resolve(strict=True);actual=root/'actual-v1'
        physical={p.relative_to(actual).as_posix():p for p in actual.rglob('*') if p.is_file() or p.is_symlink()}
        need(set(physical)==set(cfg['inventory']),'entire exact actual reference evidence population')
        rawfiles={}
        for name,path in sorted(physical.items()):
            pin=cfg['inventory'][name];rawfiles[name]=inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
            need(path.lstat().st_nlink==1 and not path.is_symlink(),'ordinary uniquely owned actual reference output')
        collector=json.loads(rawfiles['report.json']);expected=('PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY' if kind=='original33'
            else 'PASS_FRESH_ORIGINAL87_NEW3_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY')
        need(collector['status']==expected and collector['external_actual_process_custody'] is True and collector['native_executed'] is False
            and not collector['historical_reference_modified'] and not collector['historical_argv_or_Python_entity_inferred'],'actual completed external custody, original historical gap remains')
        before,after=rawfiles['complete-private-before.json'],rawfiles['complete-private-after.json']
        need(before==after and identity(before)==collector['private_before']==collector['private_after'],'complete private installation and official wheel before/after equality')
        if self.private is None:self.private=reference_custody.verify(REFERENCE_REPO,PREFIX)
        need(json.loads(before)==self.private,'all actual installed bytes/modes and official immutable wheel members unchanged')
        for rel,pin in self.private['environment']['inventory'].items():inputs.bind(PREFIX/rel,pin['sha256'],pin['bytes'],pin['mode'])
        inputs.bind(self.private['anchor']['path'],self.private['anchor']['sha256'],self.private['anchor']['bytes'])
        inputs.bind(self.private['environment']['manifest']['path'],self.private['environment']['manifest']['sha256'])
        for name,pin in collector['process_inputs'].items():
            raw=inputs.bind(pin['path'],pin['sha256'],pin['bytes'],pin['mode'])
            need(raw==rawfiles['process-inputs/'+name],'whole actual interpreter, env wrapper, producer, supervisor and coordinator snapshots')
        process=collector['process'];request=json.loads(rawfiles['execution/request.json'])
        need(process==json.loads(rawfiles['execution/process.json'])==json.loads(rawfiles['execution/runner.json'])
            and process['started'] is True and type(process['pid']) is int and process['pid']>0 and process['exit_code']==0
            and process['stdout_EOF'] and process['stderr_EOF'] and not process['stderr_bytes'] and not process['forced_cleanup']
            and not process.get('timed_out') and not process.get('error') and not process.get('execution_error')
            and not process['cleanup_errors'] and not process['running_descendants_after_cleanup'] and not process['terminated_process_groups'],'actual complete clean producer process and physical EOFs')
        producer=(Path('/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110/frozen719/reference.py') if kind=='original33' else root/'new3_reference.py')
        prefix=['/usr/bin/env','ATEN_CPU_CAPABILITY=avx2','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1','OPENBLAS_NUM_THREADS=1','TMPDIR='+str(root/'scratch'),str(PREFIX/'bin/python3.12'),'-B',str(producer)]
        options=(['--repository',str(REFERENCE_REPO),'--candidate','/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110/frozen-candidate719'] if kind=='original33' else [])
        expected_argv=prefix+options+['--output',str(actual/'reference')]
        need(request==dict(argv=expected_argv,cwd=str(REFERENCE_REPO),timeout_seconds=1200) and process['argv']==expected_argv and process['timeout_seconds']==1200,'exact actual reference argv, cwd and declared budget')
        for channel in ('stdout','stderr'):
            need(identity(rawfiles['execution/runner.'+channel])==dict(bytes=process[channel+'_bytes'],sha256=process[channel+'_sha256']),'both complete actual process streams')
        report_raw=rawfiles['reference/report.json'];need(identity(report_raw)==collector['reference_report'] and identity(report_raw)['sha256']==cfg['report_sha256'],'entire new exact reference report identity')
        report=json.loads(report_raw)
        for path,pin in report['inputs'].items():inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
        proof=dict(root=str(root),reference_sha256=cfg['report_sha256'],collector_sha256=identity(rawfiles['report.json'])['sha256'],
            complete_reference_files=len(physical),actual_external_process_receipt=process,private_files=17481,official_immutable_wheel_members=12567,
            original_historical_reference_modified=False,historical_missing_argv_inferred=False,native_executed=False,Torch_executed=False,all_complete_inputs_bound=True)
        return root,report,proof
    def original33(self,path,expected,inputs,plan,producer_manifest,original_run):
        root,report,proof=self.custody('original33',inputs)
        need(Path(path).resolve(strict=True)==root/'actual-v1/reference/report.json' and expected==REFERENCE
            and original_run.Reference.__init__.__globals__['SOURCE']=='e2eedf870e306572672817cfc98bcf49d9aeacc0657c04dbaf50e5e6f5ceb66d','exact fresh report with unchanged original719 Reference namespace')
        value=original_run.Reference(path,expected,inputs,plan,producer_manifest)
        need(value.data==report and report['cpu_capability']=='AVX2' and report['num_threads']==1,'entire unchanged original33 Reference constructor')
        self.original33_proof=proof;return value
    def new3(self,inputs):
        root,report,proof=self.custody('new3',inputs);reference=root/'actual-v1/reference'
        need(report['status']=='OBSERVED_ORIGINAL87_THREE_NEW_SUCCESSORS' and report['cases']==report['expected_cases']==len(report['rows'])==3
            and report['Torch_executed'] is True and report['native_executed'] is False and report['all_inputs_unchanged']
            and not report['failures'] and report['cpu_capability']=='AVX2' and report['num_threads']==1
            and report['torch_version']=='2.15.0+cpu' and report['torch_git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','all exact new3 actual Torch observations')
        need(report['oracle_provenance']['status']=='PASS' and len(report['oracle_provenance']['checks'])==11 and all(report['oracle_provenance']['checks'].values()),'all unchanged original fixed-wheel predicates')
        process=json.loads(inputs.bind(root/'actual-v1/execution/process.json'))
        need(report['actual_process']['pid']==process['pid'] and report['actual_process']['argv']==process['argv'][6:]
            and report['actual_process']['python']==dict(path=str(PREFIX/'bin/python3.12'),bytes=len(inputs.bind(PREFIX/'bin/python3.12')),sha256=identity(inputs.bind(PREFIX/'bin/python3.12'))['sha256'],mode=stat.S_IMODE((PREFIX/'bin/python3.12').stat().st_mode)),
            'embedded actual interpreter argv and PID match the retained env-wrapper process')
        def blob(item):
            need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','complete canonical raw reference blob')
            return inputs.bind(reference/item['path'],item['sha256'],item['bytes'])
        need(len(blob(report['rng']))==5056,'complete fixed reference RNG')
        literal=struct.pack('<2Q',0x3ff0000000000000,0x8000000000000000)
        for i,(row,label) in enumerate(zip(report['rows'],LABELS)):
            need(row==json.loads(inputs.bind(reference/('case-%03d.json'%i))) and row['index']==i and row['label']==label
                and row['original_words']==[0x3ff0000000000000,0x8000000000000000] and row['accepted'] and row['fresh_tensor'] and row['input_unchanged'] and row['rng_unchanged'],'each entire independently observed exact original request')
            need((row['operation'],row['opcode'],row['action'])==(('sqrt',3,11),('detach',19,None),('data',55,None))[i], 'only original sqrt detach data requests')
            for side in ('input','result'):
                value=row[side]
                need(value['dtype']=='torch.float64' and value['shape']==[2] and value['strides']==[1] and value['element_size']==8 and value['numel']==2
                    and value['storage_bytes']==16 and value['storage_offset']==0 and value['version']==0 and not value['requires_grad']
                    and value['is_leaf'] and not value['is_view'] and not value['history_present'] and not value['retains_grad'],'complete original two-element no-AD geometry')
                need(blob(value['logical'])==blob(value['storage']) and len(blob(value['logical']))==16,'whole physical and logical reference values')
            need(blob(row['input']['logical'])==literal,'all original input bits, including negative zero')
            probe=row['version_probe'];need(probe['before_versions']==[0,0] and probe['after_result_write_versions']==([1,1] if i==1 else [0,1])
                and probe['result_version_advanced'] and probe['separate_probe_original_input_untouched']
                and row['shared_storage']==(i!=0) and row['shared_version_observed_by_separate_write']==probe['original_version_advanced']==(i==1), 'actual separate storage and Version sharing observations')
            for side in ('source_after','result_after'):
                need(blob(probe[side]['logical'])==blob(probe[side]['storage']),'all complete actual version-probe bytes')
        return dict(report=report,blob=blob,report_sha256=NEW3_SHA,root=reference,custody=proof)
