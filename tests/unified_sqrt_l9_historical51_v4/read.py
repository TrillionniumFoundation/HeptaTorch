"""Complete isolated raw custody and original Bool/Integral result/control replay."""
import sys
attempts=[]
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'):
        attempts.append(event);raise RuntimeError('no process in complete historical51 raw reader')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('no Torch in original51 replay')
sys.addaudithook(audit)
import argparse,hashlib,json,stat,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import common_admission as admission
import run,verify_successor
def dump(path,value):
    with path.open('x') as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write('\n')
class Inputs:
    def __init__(self):self.rows={}
    def bind(self,path,expected=None):
        path=Path(path).resolve(strict=True);before=path.lstat()
        run.require(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'unique whole original file')
        raw=path.read_bytes();after=path.lstat()
        fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        row=dict(bytes=len(raw),sha256=run.sha(raw),mode=stat.S_IMODE(after.st_mode))
        run.require(fields(before)==fields(after) and len(raw)==before.st_size and (expected is None or row['sha256']==expected),'stable entire input')
        run.require(str(path) not in self.rows or self.rows[str(path)]==row,'original input unchanged')
        self.rows[str(path)]=row;return raw
    def recheck(self):
        for name,row in list(self.rows.items()):self.bind(name,row['sha256'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--record',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    run.require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated flags')
    record=a.record.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    inputs=Inputs();report=dict(status='FAIL',native_executed=False,Torch_executed=False,independent_full_Owner_semantic_replay=False);code=1
    try:
        source=verify_successor.verify();config=json.loads(inputs.bind(record/'worker-config.json'))
        run.require(Path(config['original_output'])==record/'original' and Path(config['output'])==record,'exact original output route')
        before=admission.admit_build(Path(config['build_directory']),inputs.bind,config['expected_build_sha256'])
        outer=json.loads(inputs.bind(record/'report.json'));original=json.loads(inputs.bind(record/'original/report.json'))
        run.require(outer['status']=='PASS_COMMON2662_COMPARISONS_WITH_ORIGINAL_FAILURES_RETAINED' and outer['native_executed'] is True,'complete actual original51 producer required')
        receipt=json.loads(inputs.bind(record/'original-runner.json'))
        run.require(receipt==outer['original_runner'] and receipt['exit_code']==1 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and 'error' not in receipt,'original expected FAIL exit1 preserved with complete clean EOF')
        for stream in ('stdout','stderr'):
            raw=inputs.bind(record/('original-runner.'+stream),receipt[stream+'_sha256'])
            run.require(len(raw)==receipt[stream+'_bytes'],'whole actual original stream')
        run.require(receipt['stderr_bytes']==0,'no unaccounted original stderr')
        facts=(run.qualify_bool if config['suite']=='bool27' else run.qualify_integral)(original,config)
        transport=run.native_transports(record/'original',36 if config['suite']=='bool27' else 29)
        for name,row in original['inputs'].items():
            raw=inputs.bind(name,row['sha256']);run.require(len(raw)==row['bytes'] and stat.S_IMODE(Path(name).stat().st_mode)==row['mode'],'all original input bytes and modes retained')
        files={}
        for path in sorted(record.rglob('*')):
            run.require(not path.is_symlink(),'ordinary complete actual record tree')
            if path.is_file():
                raw=inputs.bind(path);files[path.relative_to(record).as_posix()]=dict(bytes=len(raw),sha256=run.sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
        after=admission.admit_build(Path(config['build_directory']),inputs.bind,config['expected_build_sha256'])
        run.require(before==after and verify_successor.verify()==source and not attempts and 'torch' not in sys.modules,'full20 unchanged and no process or Torch')
        inputs.recheck();report.update(status='PASS_COMPLETE_ORIGINAL51_RESULT_CONTROL_WIRE_AND_PHYSICAL_CUSTODY',suite=config['suite'],original_report_status='FAIL',facts=facts,transport=transport,
            complete_files=files,complete_file_count=len(files),complete_file_bytes=sum(r['bytes'] for r in files.values()),source_inverse=source,
            whole_build_before_and_after_equal=True,scope='Original numerical assertions execute in the actual native run. This reader reexecutes the unchanged complete case/result/control predicates and every wire/Owner-journal binding, reads every physical original byte and mode, and preserves original FAIL records. It does not claim independent semantic replay of each complete heap transition.')
        code=0
    except BaseException as error:report.update(error=repr(error),traceback=traceback.format_exc())
    report.update(inputs=inputs.rows,process_launch_attempts=attempts);dump(out/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','suite','complete_file_count','complete_file_bytes','error')}),flush=True);return code
if __name__=='__main__':raise SystemExit(main())
