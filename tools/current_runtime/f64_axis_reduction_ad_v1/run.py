"""One offline entry for the complete axis122 implementation and its history.

The frozen observers and comparers are replayed against complete recorded wire
streams. No native image, compiler, linker, or Torch reference is executed.
Expected historical failures are reproduced; they are not converted to passes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

PACKAGE=Path(__file__).resolve().parent
FIXTURE_SHA='de46620f735f3f2868bd62c11362a566f79d60281989ed01a17de9f2d2010beb'
POPULATIONS=[
    ('baseline-v1','frozen-v1/baseline-bindings/heptatorch','baseline-comparison-v1',9,None,5553),
    ('candidate-v4','client-v1/heptatorch','candidate-v4-comparison',95,None,18203),
    ('candidate-v6','client-v2/heptatorch','candidate-v6-original-comparison',97,98,16866),
    ('candidate-v8','client-v2/heptatorch','candidate-v8-original-comparison',120,121,18237),
    ('candidate-v9','client-v2/heptatorch','candidate-v9-original-comparison',120,121,18269),
    ('candidate-v10r1','client-v2/heptatorch','candidate-v10r1-original-comparison',121,122,18269),
]

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encoded(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def save(p,x):write(p,encoded(x))
def read(p):return json.loads(p.read_bytes())
def identity(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    return {**pin(p.read_bytes()),'mode':stat.S_IMODE(s.st_mode),
            'physical_decimal':[str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]}
def without(obj,keys):return {k:v for k,v in obj.items() if k not in keys}
def equal_report(new,old,ignore=()):
    n=read(new);o=read(old)
    assert without(n,ignore)==without(o,ignore),(str(new),str(old),'report changed')
    return n

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();out=a.output.resolve();assert not out.exists() and PACKAGE not in out.parents
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out.mkdir(parents=True);started=time.monotonic()
    frozen=read(PACKAGE/'EXECUTION_INPUTS.json');assert frozen['schema']=='heptatorch.axis.public-entry-inputs.v2'
    before={};expected=set()
    for row in frozen['files']:
        rel=row['path'];assert rel not in expected;expected.add(rel)
        target=PACKAGE/rel;target.resolve().relative_to(PACKAGE)
        info=identity(target);assert {k:info[k] for k in ('bytes','sha256','mode')}=={k:row[k] for k in ('bytes','sha256','mode')},rel
        before[rel]=info
    assert {'run.py','restore.py','capsule-index.json','source/rebuild_source.py','source/python_only.py'}<=expected
    before['EXECUTION_INPUTS.json']=identity(PACKAGE/'EXECUTION_INPUTS.json')
    save(out/'public-inputs-before.json',before);stages=[]
    def child(name,script,args,wanted=0,timeout=600):
        directory=out/'processes'/name;directory.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,'-I','-S','-B',str(PACKAGE/'source/python_only.py'),str(script),*map(str,args)]
        request={'argv':argv,'cwd':str(out),'timeout_seconds':timeout,'expected_exit':wanted,
                 'native_execution_forbidden':True,'torch_import_forbidden':True}
        save(directory/'request.json',request);t=time.monotonic()
        proc=subprocess.Popen(argv,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        save(directory/'launched.json',{'pid':proc.pid,'time_ns':time.time_ns()});timed=False
        try:stdout,stderr=proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed=True;os.killpg(proc.pid,15)
            try:stdout,stderr=proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(proc.pid,9);stdout,stderr=proc.communicate()
        write(directory/'stdout.bin',stdout);write(directory/'stderr.bin',stderr)
        term={'exit_code':proc.returncode,'seconds':time.monotonic()-t,'process_stopped':True,
              'stdout_EOF':True,'stderr_EOF':True,'timed_out':timed,'stdout':pin(stdout),'stderr':pin(stderr),
              'expected_exit':wanted,'reader_only':True}
        save(directory/'terminal.json',term);stages.append({'name':name,**term})
        assert not timed and proc.returncode==wanted and not stderr,(name,term,stderr.decode(errors='replace'))
    restored=out/'restored'
    child('restore',PACKAGE/'restore.py',['--output',restored])
    rr=read(restored/'report.json');assert rr['status']=='PASS_ALL_COMPLETE_LOGICAL_BYTES_AND_MODES'
    root=restored/'work';results=out/'readers';results.mkdir()
    assert (PACKAGE/'evidence/input-closure-v2.json').read_bytes()==(restored/'recovery/input-closure-v2.json').read_bytes()
    child('source',PACKAGE/'source/rebuild_source.py',['--root',root,'--output',results/'source'])
    source=read(results/'source/report.json');assert source['status']=='PASS_ORIGINAL_MATERIALIZER_AND_WHOLE_INVERSES'
    child('products',PACKAGE/'source/verify_final_products_v1.py',['--root',root,'--output',results/'products'])
    products=equal_report(results/'products/report.json',root/'final-products-verification-v1/report.json',
                          ('inputs','read_root','original_physical_currently_matched'))
    assert products['product_count']==66 and products['tool_count']==32 and products['external_calls']==32717
    # Verify complete controller terminals and their streams. Their nonzero
    # statuses remain data: only the final original cold/source must be zero.
    history=[]
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or not directory.name.startswith(('source-control-','cold-v','candidate-control-','baseline-control-')):continue
        terminal=directory/'terminal.json'
        if not terminal.is_file():continue
        t=read(terminal);assert t['stdout_EOF'] and t['stderr_EOF'] and t['process_stopped']
        for stream in ('stdout','stderr'):
            b=(directory/(stream+'.bin')).read_bytes()
            if stream+'_bytes' in t:assert len(b)==t[stream+'_bytes']
            elif stream in t:assert pin(b)=={k:t[stream][k] for k in ('bytes','sha256')}
        history.append({'directory':directory.name,'exit_code':t['exit_code'],'terminal':pin(terminal.read_bytes())})
    assert next(x for x in history if x['directory']=='cold-v10r1')['exit_code']==0
    assert next(x for x in history if x['directory']=='source-control-v10r1')['exit_code']==0
    save(out/'original-controller-terminals.json',history)
    axis=[]
    for capture,bindings,oldcomp,original_pass,successor_pass,frames in POPULATIONS:
        target=results/capture;target.mkdir()
        common=['--fixture',root/'frozen-v1/cases.json','--fixture-sha256',FIXTURE_SHA,
                '--native',root/capture,'--reference',root/'torch-v1/actual-v1']
        child(capture+'-binding',root/'source/verify_population_binding_v1.py',common+['--output',target/'binding'])
        child(capture+'-wire',root/'source/replay.py',
              ['--fixture',root/'frozen-v1/cases.json','--fixture-sha256',FIXTURE_SHA,'--capture',root/capture,
               '--bindings',root/bindings,'--output',target/'wire'])
        wire=read(target/'wire/report.json');assert wire['status']=='PASS' and wire['cases']==122 and wire['frames']==frames
        child(capture+'-original-policy',root/'source/compare.py',common+['--output',target/'original-policy'],wanted=1)
        assessment=equal_report(target/'original-policy/report.json',root/oldcomp/'report.json')
        assert assessment['passed']==original_pass and assessment['status']=='FAIL'
        assert (target/'original-policy/case-comparisons.json').read_bytes()==(root/oldcomp/'case-comparisons.json').read_bytes()
        item={'capture':capture,'sessions':122,'frames':frames,'original_policy_passed':original_pass,
              'original_policy_exit':1,'all_complete_wire_replayed':True}
        if successor_pass is not None:
            status=0 if successor_pass==122 else 1
            child(capture+'-policy093-correction',root/'source/compare_policy_v2.py',common+['--output',target/'successor-policy'],wanted=status)
            assessment=equal_report(target/'successor-policy/report.json',root/(capture+'-successor-policy-comparison')/'report.json')
            assert assessment['passed']==successor_pass
            assert (target/'successor-policy/case-comparisons.json').read_bytes()==(root/(capture+'-successor-policy-comparison')/'case-comparisons.json').read_bytes()
            item.update(successor_policy_passed=successor_pass,successor_policy_exit=status)
        axis.append(item)
    assert sum(x['sessions'] for x in axis)==732 and sum(x['frames'] for x in axis)==95397
    required=root/'required-regressions-v10r1';regressions=[]
    suites=[('dag64','source/replay_cases_v2.py',64,8363),
            ('reduction65','source/replay_reduction_new_identity_v1.py',65,5030),
            ('rng18','source/replay_v2.py',18,1358)]
    for name,script,cases,frames in suites:
        sr=required/name;argv=['--root',sr,'--output',results/(name+'-wire')]
        if name=='rng18':argv+=['--actual',sr/'native-v1']
        child(name+'-wire',sr/script,argv)
        replay=equal_report(results/(name+'-wire')/'report.json',sr/'replay-v1/report.json')
        assert replay['sessions']==cases and replay['frames']==frames
        regressions.append({'suite':name,'sessions':cases,'frames':frames,'complete_wire_replayed':True})
    rng=required/'rng18'
    child('rng18-comparison',rng/'source/compare.py',['--root',rng,'--native',rng/'native-v1','--torch',rng/'reference-v1','--output',results/'rng18-comparison'])
    rngcompare=equal_report(results/'rng18-comparison/report.json',rng/'comparison-v1/report.json',('inputs',))
    assert rngcompare['passed']==18 and rngcompare['raw_word_tolerance']==0
    target=root/'targeted-regressions-v10r1'
    for name,cases,frames in [('old8',8,410),('old6',6,207),('linear2',2,164)]:
        child(name+'-wire',PACKAGE/'source/replay_targeted_restored_v2.py',
              ['--root',target,'--suite',name,'--image',root/'cold-v10r1/native/heptatorch','--output',results/(name+'-wire')])
        rep=equal_report(results/(name+'-wire')/'report.json',target/(name+'-replay-v1')/'report.json',('inputs_before','inputs_after'))
        assert rep['status']=='PASS' and rep['sessions']==cases and rep['frames']==frames
        regressions.append({'suite':name,'sessions':cases,'frames':frames,'complete_wire_replayed':True})
    linear=target/'linear2-r1'
    child('linear2-comparison',linear/'source/compare_linear2_v1.py',
          ['--native',linear/'actual-v1/report.json','--reference',linear/'original/reference-report.json',
           '--plan',linear/'original/frozen-plan-v1.json','--output',results/'linear2-comparison'])
    lc=equal_report(results/'linear2-comparison/report.json',linear/'comparison-v1/report.json',('inputs_before','inputs_after'))
    assert lc['passed']==2 and lc['comparison_nodes']==316
    assert sum(x['sessions'] for x in regressions)==163 and sum(x['frames'] for x in regressions)==15532
    after={k:identity(PACKAGE/k) for k in before};assert before==after;save(out/'public-inputs-after.json',after)
    report={'schema':'heptatorch.axis.public-offline-entry.v2','status':'PASS_COMPLETE_REPRODUCTION_OF_RECORDED_RESULTS',
            'seconds':time.monotonic()-started,'packet':2,'archive':read(PACKAGE/'capsule-index.json')['archive'],
            'restored':rr,'source':without(source,('products',)),'cold_products':66,'original_cold_tools':32,
            'functions':3838,'external_calls':32717,'original_limits_unchanged':True,
            'axis_histories':axis,'required_regressions':regressions,
            'total_recorded_native_sessions':895,'total_recorded_native_frames':110929,
            'final_axis_successor_policy':{'passed':122,'cases':122,'frames':18269,'original_policy_passed':121},
            'final_necessary_regressions':{'passed':163,'cases':163,'frames':15532},
            'policy093_correction_is_not_implementation_progress':True,
            'historical_refusals_and_nonzero_comparers_preserved':True,
            'old_publication_unexecuted_and_not_recovered':True,'restored_physical_identity_is_new':True,
            'unique_original_Torch_reference_reused':True,'public_inputs_unchanged':True,
            'compiler_executed':False,'native_executed':False,'Torch_executed':False,
            'source33_qualified':False,'original35_qualified':False,'default_promoted':False,
            'child_processes':stages}
    save(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','seconds','total_recorded_native_sessions','total_recorded_native_frames',
                                           'final_axis_successor_policy','final_necessary_regressions','compiler_executed','native_executed','Torch_executed')},sort_keys=True))

if __name__=='__main__':main()
