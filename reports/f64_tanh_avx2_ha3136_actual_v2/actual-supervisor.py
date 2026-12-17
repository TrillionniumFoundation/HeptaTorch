#!/usr/bin/env python3
"""Run fixed original observations with their frozen full-stream supervisor."""
import hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
W=Path('/workspace/scratch/26f138161a0c/heptatorch-native-mixed3130-r121-v1')
T=Path('/tmp/heptatorch-native-r4-tanh3136-r122-v2')
BUILD=T/'paired/native-first'
def pin(p):
    raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise AssertionError(m)
def dump(p,v):
    with p.open('x') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def main():
    need(len(sys.argv)==2 and sys.argv[1] in ('fixed168-v2','mixed48-v1'),'explicit independent new scope')
    mode=sys.argv[1]
    root=T/'actual168-v2-supervision' if mode=='fixed168-v2' else Path('/dev/shm/heptatorch-native-r4-tanh3136-mixed48-r122-v1')
    need(not root.exists(),'new output root')
    sup=W/'project/tests/current_runtime_process.py'
    need(pin(sup)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged original supervisor')
    spec=importlib.util.spec_from_file_location('original_full_stream_supervisor',sup);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    root.mkdir(parents=True);stages=[];error=None
    def execute(name,cmd,timeout,cwd):
        d=root/(name+'-process');d.mkdir()
        inspect.signature(m.execute).bind(cmd,d,timeout,cwd=cwd)
        receipt=m.execute(cmd,d,timeout,cwd=cwd);stages.append(dict(name=name,receipt=receipt));dump(root/(name+'-terminal.json'),receipt)
        need(receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt['cleanup_errors'],'complete dual EOF and bounded process cleanup')
        need(receipt['exit_code']==0 and receipt['stderr_bytes']==0,'native observation process success '+name)
    try:
        if mode=='fixed168-v2':
            execute('fixed168-v2',['/usr/bin/python3','-I','-S','-B',str(W/'tanh3136-fixed168-native-v2.py')],1800,W)
        else:
            source=W/'source'
            common=['--observer',str(W/'observer'),'--project',str(W/'project'),'--reference',str(T/'fixed48-reference'),'--reference-pins',str(W/'reference-pins.json')]
            execute('native48',['/usr/bin/python3','-I','-S','-B',str(source/'native.py'),*common,'--build',str(BUILD),'--output',str(root/'native48'),'--source-sha256','3ede7d440a999e55b11259d5955ee026a811bdec5e84c1201bb5d13099cb50f6','--native-sha256','2f74f825dbd8620064fd966806b571197bd94786fbb71f4a870ce59d22002274','--functions','3136'],1800,source)
            execute('pure48',['/usr/bin/python3','-I','-S','-B',str(source/'pure.py'),*common,'--native',str(root/'native48'),'--output',str(root/'pure48')],1800,source)
    except BaseException:error=traceback.format_exc()
    report=dict(schema='heptatorch.tanh3136.original-observation.supervisor.v1',mode=mode,root=str(root),supervisor=pin(sup),controller=pin(Path(__file__)),source=pin(BUILD/'runtime.hepta'),native=pin(BUILD/'heptatorch'),build=pin(BUILD/'build.json'),stages=stages,error=error,complete_pytorch_rewrite=False)
    results={'fixed168-v2':T/'actual168-v2/report.json'} if mode=='fixed168-v2' else {n:root/n/'report.json' for n in ('native48','pure48')}
    for name,path in results.items():
        if path.is_file():
            value=json.loads(path.read_bytes());report[name]={k:v for k,v in value.items() if k not in ('rows','inputs','actual_argv')};report[name]['report']=pin(path)
    dump(root/'summary.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
