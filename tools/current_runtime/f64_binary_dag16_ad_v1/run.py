"""Complete restoration, exact source reconstruction, and public-wire replay."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def physical(p):
    s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(value,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())


def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;config=json.loads((packet/'config.json').read_bytes())
    public={str(p):{'physical':physical(p),**pin(p.read_bytes())} for p in sorted(packet.rglob('*')) if p.is_file()}
    a.output.mkdir(parents=True,exist_ok=False)
    required=json.loads((packet/'archive/index.json').read_bytes())['file_bytes']+60_000_000
    space=os.statvfs(a.output);assert space.f_bavail*space.f_frsize>=required
    spec=importlib.util.spec_from_file_location('complete_dag_restore',packet/'restore.py');restore=importlib.util.module_from_spec(spec);spec.loader.exec_module(restore)
    restored=a.output/'restored';restoration=restore.restore(packet,restored)
    def mapped(path):return restored/'files'/str(path).lstrip('/')
    D=mapped(config['dag_root']);R=mapped(config['partition_root']);W=mapped(config['fill_root'])
    stages=[]
    def run(name,argv,timeout=120):
        folder=a.output/'processes'/name;folder.mkdir(parents=True,exist_ok=False)
        save(folder/'request.json',{'argv':argv,'timeout_seconds':timeout,'cwd':str(a.output),'stdin_bytes':0})
        started=time.monotonic();timed_out=False
        with (folder/'stdout.bin').open('xb') as so,(folder/'stderr.bin').open('xb') as se:
            child=subprocess.Popen(argv,cwd=a.output,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
            try:code=child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
            for stream in (so,se):stream.flush();os.fsync(stream.fileno())
        row={'name':name,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-started,
             'stdout':pin((folder/'stdout.bin').read_bytes()),'stderr':pin((folder/'stderr.bin').read_bytes()),'stdout_EOF':True,'stderr_EOF':True}
        save(folder/'terminal.json',row);stages.append(row)
        assert code==0 and not timed_out and row['stderr']['bytes']==0,(name,row)
    py=[sys.executable,'-I','-S','-B']
    request=json.loads((D/'source-request-v2.json').read_bytes());before=json.loads(json.dumps(request));changes=[]
    for kind in ('added','modified'):
        for name,row in request[kind].items():
            old=row['path'];row['path']=str(mapped(old));changes.append({'kind':kind,'name':name,'before':old,'after':row['path']})
    inverse=json.loads(json.dumps(request))
    for c in changes:inverse[c['kind']][c['name']]['path']=c['before']
    assert inverse==before
    adapted=a.output/'materialization-request.json';save(adapted,request);save(a.output/'materialization-request-inverse.json',{'changes':changes,'whole_inverse':True})
    rebuilt=a.output/'source-rebuilt'
    run('source-materialization',py+[str(D/'source/materialize.py'),'--basis',str(R/'partition-v4/candidate'),'--toolchain',str(R/'partition-v4/toolchain'),'--request',str(adapted),'--output',str(rebuilt)])
    production=[]
    for prefix in ('candidate','toolchain','delta/before','delta/after','delta/added','delta/unit-before'):
        for original in sorted((D/'materialized-v2'/prefix).rglob('*')):
            if not original.is_file():continue
            relative=original.relative_to(D/'materialized-v2');current=rebuilt/relative
            assert original.read_bytes()==current.read_bytes() and (original.stat().st_mode&0o777)==(current.stat().st_mode&0o777)
            production.append({'path':str(relative),**pin(current.read_bytes())})
    assert len(production)==config['production_files'];save(a.output/'complete-production-readback.json',{'files':production,'all_bytes_and_modes_equal':True})
    adapter=packet/'source/public_reader_adapter.py'
    run('cold-products',py+[str(adapter),'--source',str(D/'source/verify_build_products_v1.py'),'--restored',str(restored),'--config',str(packet/'config.json'),'--receipt',str(a.output/'products-adapter.json'),'--mode','products','--','--native',str(D/'cold-v1/native'),'--output',str(a.output/'cold-products')])
    run('cold-resources',py+[str(adapter),'--source',str(D/'source/verify_resources_v1.py'),'--restored',str(restored),'--config',str(packet/'config.json'),'--receipt',str(a.output/'resources-adapter.json'),'--mode','resources','--','--root',str(D),'--baseline-native',str(R/'partition-cold-v1/native'),'--output',str(a.output/'cold-resources')])
    run('dag-history',py+[str(D/'source/replay_cases_v1.py'),'--root',str(D),'--output',str(a.output/'dag-history')])
    common=['--bindings',str(W/'client-v1/bindings/python/heptatorch'),'--image',str(D/'cold-v1/native/heptatorch'),'--source',str(D/'materialized-v2/candidate/tools/current_runtime/source/runtime.hepta'),'--build',str(D/'cold-v1/native/build.json')]
    run('fill44-replay',py+[str(W/'capture_native_fill_v1.py'),*common,'--plan',str(W/'reference-plan-v1.json'),'--replay',str(D/'fill44-v1'),'--output',str(a.output/'fill44-replay')])
    run('fill44-compare',py+[str(W/'compare_fill_v2.py'),'--torch',str(W/'torch44-recovered-v1/originals/actual-v1/report.json'),'--native',str(D/'fill44-v1/report.json'),'--plan',str(W/'reference-plan-v1.json'),'--output',str(a.output/'fill44-compare')])
    run('fill21-replay',py+[str(W/'run_fill_controls_v1.py'),*common,'--matrix',str(W/'native-boundaries-v1.json'),'--replay',str(D/'fill21-v1'),'--output',str(a.output/'fill21-replay')])
    history=json.loads((a.output/'dag-history/report.json').read_bytes());assert history['sessions']==172 and history['frames']==12313
    compare_path=a.output/'fill44-compare/report.json'
    compare=json.loads(compare_path.read_bytes());assert compare['passed']==44 and compare['checks']==5334 and compare['compared_word_bytes']==42528
    fill=json.loads((a.output/'fill21-replay/report.json').read_bytes());assert fill['passed']==21 and fill['frames']==481
    preserved=json.loads((D/'original44-v1/report.json').read_bytes());failed=[r for r in preserved['results'] if r['status']=='FAIL']
    assert len(failed)==1 and failed[0]['id']=='third_layer_refusal' and failed[0]['message']=='bounded refusal was accepted'
    assert public=={str(p):{'physical':physical(p),**pin(p.read_bytes())} for p in sorted(packet.rglob('*')) if p.is_file()}
    save(a.output/'public-input-identities.json',public)
    report={'status':'PASS_COMPLETE_DAG16_PUBLIC_RESTORATION_AND_REPLAY','restored_files':restoration['files'],'restored_bytes':restoration['bytes'],
            'production_files':len(production),'stages':stages,'sessions':237,'frames':14132,'dag_populations':history['populations'],
            'fill44_fixed_Torch_comparison':{'cases':44,'checks':5334,'compared_word_bytes':42528},'fill_controls':{'cases':21,'frames':481},
            'historical_original44_remains_FAIL':True,'all_public_inputs_unchanged':True,'native_executed':False,'compiler_executed':False,'Torch_executed':False,
            'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
    save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
