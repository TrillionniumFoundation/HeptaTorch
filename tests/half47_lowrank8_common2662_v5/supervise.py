"""Complete original pidfd supervision of native8 and independent zero-process replay."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('half47_lowrank_supervisor_loader_v5',HERE/'loader.py')
L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--capsule',required=True)
    p.add_argument('--capsule-manifest',required=True)
    p.add_argument('--output',required=True)
    p.add_argument('--bootstrap-only',action='store_true')
    a=p.parse_args()
    bound=L.setup(a.source_manifest_sha256);c=bound.c
    process=c.module(HERE/'basis-process.py','half47_original_exact_pidfd_v5',
        dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
    out=Path(a.output).absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.Half47.exact-native8-supervisor.v5',status='RUNNING',
        actual_outer_argv=list(sys.orig_argv),bootstrap_only=a.bootstrap_only,processes=[],
        original47_qualified=False,original239_qualified=False,actual_Torch_compared=False)
    try:
        c.need(sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
               'real isolated outer controller')
        for name in ('run_native.py','replay.py'):
            directory=out/('process-'+name[:-3]);directory.mkdir()
            command=[sys.executable,'-I','-S','-B',str(HERE/name)]
            if a.bootstrap_only:
                command+=['--help']
            else:
                command+=['--source-manifest-sha256',a.source_manifest_sha256,'--capsule',str(Path(a.capsule).resolve(strict=True)),
                          '--capsule-manifest',str(Path(a.capsule_manifest).resolve(strict=True))]
                if name=='run_native.py':
                    command+=['--output',str(out/'native')]
                else:
                    native=c.identity(out/'native/report.json')
                    command+=['--native',str(out/'native'),'--native-report-sha256',native['sha256'],
                              '--output',str(out/'pure')]
            c.save(directory/'request-intent.json',dict(argv=command,cwd=str(HERE)))
            receipt=process.execute(command,directory,120 if a.bootstrap_only else 1800,
                cwd=HERE,mirror_stderr=False)
            report['processes'].append(dict(name=name,receipt=receipt))
            c.need(c.complete_receipt(receipt,command)
                   and json.loads(c.read(directory/'runner.json'))==receipt,'complete actual child argv terminal and both EOF')
            for channel in ('stdout','stderr'):
                c.need(c.simple(c.identity(directory/('runner.'+channel)))==
                    dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                    'both complete original child streams')
        c.unchanged(bound.inputs)
        report.update(status='PASS_TWO_REAL_ISOLATED_CLI_BOOTSTRAPS' if a.bootstrap_only else
            'PASS_NATIVE8_AND_COMPLETE_INDEPENDENT_OWNER_REPLAY',source_inputs=bound.inputs)
        if not a.bootstrap_only:
            report.update(native_report=c.identity(out/'native/report.json'),pure_report=c.identity(out/'pure/report.json'))
        c.save(out/'report.json',report)
        print(json.dumps(dict(status=report['status'],bootstrap_only=a.bootstrap_only,
                              actual_Torch_compared=False,original47_qualified=False,original239_qualified=False)),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_NATIVE8_SUPERVISION',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        c.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
