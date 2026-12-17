"""Supervise the full original public192 native gate and complete independent pure replay."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from derive import need,identity,encoded
def main():
    p=argparse.ArgumentParser();p.add_argument('--admission-config',type=Path,required=True);a=p.parse_args()
    cfg=json.loads(a.admission_config.read_bytes());repo=Path(cfg['repository']);build=Path(cfg['build_directory'])
    path=repo/'tests/current_runtime_process.py';raw=path.read_bytes()
    need(identity(raw)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','frozen process supervisor')
    spec=importlib.util.spec_from_file_location('public192_suite_supervisor',path);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    cli=['--repository',str(repo),'--build-directory',str(build),'--expected-build-sha256',identity((build/'build.json').read_bytes())['sha256'],
         '--reference',cfg['reference_report'],'--expected-reference-sha256','fa7e876bad6c7ade4d096bf8819f1d5cbb0482dc8f81388f458c35ab88d44610',
         '--reference-execution',cfg['reference_execution'],'--expected-execution-sha256','7f236625bae0da2a06109a53682a769d031a5f716b77f24b3434fde44fd4e25c',
         '--f64-view-reference',cfg['view_reference'],'--f64-view-reference-execution',cfg['view_reference_execution']]
    execution=Path(cfg['execution_directory']);execution.mkdir(parents=True,exist_ok=False)
    argv=[sys.executable,'-I','-S','-B',str(HERE/'entry.py'),'--admission-config',str(a.admission_config),
          '--mode','qualify',*cli,'--output',str(execution/'qualification')]
    native=s.execute(argv,execution,1200,cwd=repo)
    pure_execution=Path(cfg['pure_directory']).with_name('pure-execution-v1');pure_execution.mkdir(parents=True,exist_ok=False)
    pure=s.execute([sys.executable,'-I','-S','-B',str(HERE/'read.py'),'--admission-config',str(a.admission_config),
                    '--output',cfg['pure_directory']],pure_execution,1200,cwd=repo)
    outcome=dict(status='PASS' if native['exit_code']==pure['exit_code']==0 else 'FAIL',native=native,pure=pure,
                 full_project_status='HOLD',source_sha256='f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0',
                 native_sha256='2226d7758eb6f025c7513e53d03bbc211a85c9851cd1590bddfe1dfa0f6f0519')
    (repo.parent/'suite-report.json').write_bytes(encoded(outcome));print(json.dumps({'status':outcome['status'],'native_exit':native['exit_code'],'pure_exit':pure['exit_code']}))
    return 0 if outcome['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
