"""Recover/replay native80; optionally execute the fixed image. Never samples Torch."""
import argparse,hashlib,importlib.util,json,os,shutil,signal,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ATTRS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,value):
    with path.open('xb')as f:f.write(enc(value));f.flush();os.fsync(f.fileno())
def file_pin(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode)and not path.is_symlink()
    before={k:getattr(s,k)for k in ATTRS};raw=path.read_bytes()
    assert before=={k:getattr(path.stat(),k)for k in ATTRS}
    return dict(**pin(raw),mode=stat.S_IMODE(s.st_mode),physical=before)
def verify_package():
    manifest=json.loads((ROOT/'publication-manifest.json').read_bytes())
    assert manifest['schema']=='heptatorch.conj.native80.publication.v1'
    rows=manifest['files'];assert len({r['path']for r in rows})==len(rows)
    expected={r['path']for r in rows}|{'publication-manifest.json'}
    assert {str(p.relative_to(ROOT))for p in ROOT.rglob('*')if p.is_file()}==expected
    observed={}
    for row in rows:
        p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT.resolve())
        actual=file_pin(p);assert all(actual[k]==row[k]for k in('bytes','sha256','mode'))
        observed[row['path']]=actual
    observed['publication-manifest.json']=file_pin(ROOT/'publication-manifest.json')
    return observed
def stage(output,name,argv,cwd):
    scope=output/name;scope.mkdir(exist_ok=False)
    write(scope/'request.json',dict(argv=argv,cwd=str(cwd),timeout_seconds=300,shell=False,automatic_retry=False))
    started=time.monotonic();expired=False
    with (scope/'stdout.bin').open('xb')as stdout,(scope/'stderr.bin').open('xb')as stderr:
        child=subprocess.Popen(argv,cwd=cwd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
            env={'PATH':'/usr/bin:/bin','LC_ALL':'C'},close_fds=True,start_new_session=True)
        try:code=child.wait(timeout=300)
        except subprocess.TimeoutExpired:
            expired=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
        stdout.flush();os.fsync(stdout.fileno());stderr.flush();os.fsync(stderr.fileno())
    terminal=dict(exit_code=code,child_pid=child.pid,elapsed_seconds=time.monotonic()-started,timed_out=expired,
        stdout_eof=True,stderr_eof=True,process_stopped=child.poll()is not None,
        stdout=pin((scope/'stdout.bin').read_bytes()),stderr=pin((scope/'stderr.bin').read_bytes()))
    write(scope/'terminal.json',terminal)
    assert code==0 and not expired and terminal['stderr']['bytes']==0,(name,terminal)
    return terminal
def recorded_terminal(folder,wanted):
    terminal=json.loads((folder/'terminal.json').read_bytes())
    assert terminal['exit_code']==wanted and terminal['stdout_eof']and terminal['stderr_eof']
    assert terminal['process_stopped']and not terminal['timed_out']
    for name in('stdout','stderr'):
        assert pin((folder/(name+'.bin')).read_bytes())=={k:terminal[name][k]for k in('bytes','sha256')}
    return terminal
def reader_argv(task,inputs,capture,output):
    return [sys.executable,'-I','-S','-B',str(task/'source/verify_native80_v2.py'),'--capture',str(capture),
        '--inputs',str(inputs),'--worker',str(task/'source/capture-native-v4.py'),'--output',str(output)]
def comparison_argv(task,native,reader,output):
    return [sys.executable,'-I','-S','-B',str(ROOT/'source/compare_recovered_torch64.py'),'--oracle',str(ROOT/'reference/torch64-report.json'),
        '--native',str(native),'--reader',str(reader),'--fixture',str(task/'inputs/fixture.json'),'--policy',str(task/'inputs/policy.json'),'--output',str(output)]
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--run-native',action='store_true',help='Execute the archived HIA image on the unchanged 64+16 fixture, then replay all new records.')
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    before=verify_package();write(out/'public-inputs-before.json',before)
    reference_terminal=stage(out,'reference-transport-control',[sys.executable,'-I','-S','-B',str(ROOT/'source/verify_reference.py'),'--reference',str(ROOT/'reference'),'--output',str(out/'reference-transport')],out)
    spec=importlib.util.spec_from_file_location('complete_conj_capsule_recovery',ROOT/'recover.py')
    recovery=importlib.util.module_from_spec(spec);spec.loader.exec_module(recovery)
    recovered=recovery.recover(ROOT,out/'recovery');task=out/'recovery/originals'
    controls={'capture-control-v1':0,'reader-control-v1':0,'reader-control-v2':0,'reader-controls-control-v1':1,'reader-controls-control-v2':0}
    terminals={name:recorded_terminal(task/name,wanted)for name,wanted in controls.items()}
    assert terminals['capture-control-v1']['inputs_stable']
    assert (task/'capture-control-v1/inputs-before.json').read_bytes()==(task/'capture-control-v1/inputs-after.json').read_bytes()
    rejected=json.loads((task/'reader-controls-v2/report.json').read_bytes())
    assert rejected['status']=='PASS'and len(rejected['controls'])==4
    assert rejected['native_processes_started']==rejected['torch_processes_started']==0
    assert all(row['status']=='EXPECTED_REJECTION'and row['terminal']['exit_code']==1 for row in rejected['controls'])
    saved_terminal=stage(out,'saved-replay-control',reader_argv(task,task/'inputs',task/'actual-v1',out/'saved-replay'),out)
    saved=json.loads((out/'saved-replay/report.json').read_bytes())
    assert saved['sessions']==80 and saved['frames']==1964 and saved['torch_comparison_qualified']is False
    saved_comparison_terminal=stage(out,'saved-reference-comparison-control',comparison_argv(task,task/'actual-v1',out/'saved-replay',out/'saved-reference-comparison'),out)
    comparison=json.loads((out/'saved-reference-comparison/report.json').read_bytes())
    assert comparison['status']=='PASS'and comparison['fields_compared']==2720 and comparison['difference_count']==0
    assert comparison['finite_report_parity_qualified']is True
    fresh=None;fresh_terminals=[];fresh_comparison=None
    if args.run_native:
        inputs=out/'fresh-native-inputs';shutil.copytree(task/'inputs',inputs)
        old_profile=(inputs/'profile.json').read_bytes();profile=json.loads(old_profile);substitutions=[]
        for key,filename in [('image','heptatorch'),('source','runtime.hepta')]:
            old=profile[key]['path'];new=str(inputs/'native'/filename);profile[key]['path']=new
            substitutions.append(dict(before=old,after=new))
        new_profile=enc(profile);inverse=new_profile
        for change in reversed(substitutions):
            old=json.dumps(change['before']).encode();new=json.dumps(change['after']).encode()
            assert inverse.count(new)==1;inverse=inverse.replace(new,old)
        assert inverse==old_profile;(inputs/'profile.json').write_bytes(new_profile)
        write(out/'fresh-native-profile-derivation.json',dict(before=pin(old_profile),after=pin(new_profile),
            replacements=substitutions,complete_inverse=True,fixture_and_policy_unchanged=True,new_physical_identity=True))
        argv=[sys.executable,'-I','-S','-B',str(task/'source/capture-native-v4.py'),'--backend','native',
            '--fixture',str(inputs/'fixture.json'),'--policy',str(inputs/'policy.json'),'--bindings',str(inputs/'bindings/python'),
            '--profile',str(inputs/'profile.json'),'--output',str(out/'fresh-native-capture')]
        fresh_terminals.append(stage(out,'fresh-native-control',argv,out))
        fresh_terminals.append(stage(out,'fresh-native-reader-control',reader_argv(task,inputs,out/'fresh-native-capture',out/'fresh-native-replay'),out))
        fresh=json.loads((out/'fresh-native-replay/report.json').read_bytes())
        assert fresh['sessions']==80 and fresh['frames']==1964 and fresh['torch_comparison_qualified']is False
        fresh_terminals.append(stage(out,'fresh-reference-comparison-control',comparison_argv(task,out/'fresh-native-capture',out/'fresh-native-replay',out/'fresh-reference-comparison'),out))
        fresh_comparison=json.loads((out/'fresh-reference-comparison/report.json').read_bytes())
        assert fresh_comparison['status']=='PASS'and fresh_comparison['difference_count']==0 and fresh_comparison['fields_compared']==2720
        assert fresh_comparison['finite_report_parity_qualified']is True
    after=verify_package();assert after==before;write(out/'public-inputs-after.json',after)
    report=dict(schema='heptatorch.conj.native80.public-entry.v1',status='PASS',recovery=recovered,
        public_files=len(before),public_inputs_physically_unchanged=True,saved_replay=dict(sessions=80,frames=1964,
        complete_request_and_observation_replay=True,original_terminals_checked=len(terminals),reader_controls=4),
        fresh_native_executed=bool(args.run_native),fresh_native_sessions=80 if fresh is not None else 0,
        fresh_native_frames=1964 if fresh is not None else 0,old_torch_report_available=True,torch_comparison_qualified=comparison['finite_report_parity_qualified'],
        new_torch_capture=False,source33_qualified=False,original35_qualified=False,default_changed=False,
        scope='Complete fresh Primary native80 records and exact comparison with the recovered original single Torch64 report.',
        torch_cases_compared=64,fields_compared=2720,full_original_torch_capture_archive_recovered=False,
        reference_transport_terminal=reference_terminal,saved_comparison_terminal=saved_comparison_terminal,
        saved_replay_terminal=saved_terminal,fresh_native_terminals=fresh_terminals)
    write(out/'report.json',report);print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
