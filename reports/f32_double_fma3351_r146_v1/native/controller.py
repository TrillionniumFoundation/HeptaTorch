import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
data=json.loads(sys.stdin.read())
R=Path('/dev/shm/heptatorch-native-gap-r6-double-fma3351-native16-r146-v1');R.mkdir(exist_ok=False)
OLD=Path(data['source'])
P=R/'source/tests/rankn_double_f32_probe_v1';P.mkdir(parents=True)
B=Path('/dev/shm/heptatorch-native-gap-r6-double-fma3351-cold-r146-v1/native-first')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
need({p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()}==set(data['index']),'whole frozen observer source census')
for name,wanted in data['index'].items():
 raw=read(OLD/name);need(pin(raw)==wanted,'complete frozen source '+name)
 q=P/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);q.chmod(0o644)
save(R/'source-index.json',data['index'])
source=read(B/'runtime.hepta');image=read(B/'heptatorch');build_raw=read(B/'build.json')
need(pin(source)==dict(bytes=10970992,sha256='720e838403b0d1940ae6818030e6bf510f08fd292a77c4261d25415c19130385'),'exact3351 complete source')
need(pin(image)==dict(bytes=12386304,sha256='3d21f227cf5d248db6b4f0f3e4c66cf245e0273f8c12d508750250498275b188'),'exact3351 actual ELF')
build=json.loads(build_raw)
need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==3351 and not build['objects_reused'] and build['all_inputs_unchanged']
 and build['source_sha256']==pin(source)['sha256'] and build['native_sha256']==pin(image)['sha256'],'actual independent native build only')
identity=dict(source=pin(source),native=pin(image),functions=3351);save(R/'identity3351.json',identity)
SUP=Path('/workspace/scratch/26f138161a0c/heptatorch-native-mixed3130-r121-v1/rankn-nonleaf-r126-v1/supervise.py')
sup=read(SUP);need(pin(sup)==dict(bytes=1946,sha256='0d43ddea41a4960d683e51e30c1ecefa6e545a6ea948c10b50b31693d2f3b4d9'),'whole unchanged observer supervisor')
p=P/'observer-basis/process.py'
need(pin(read(p))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole unchanged original process supervisor')
sp=importlib.util.spec_from_file_location('candidate3351_desktop_original_process',p);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
D=R/'native-process';D.mkdir()
argv=[sys.executable,'-I','-S','-B',str(SUP),'--source',str(P),'--build',str(B),'--identity',str(R/'identity3351.json'),'--output',str(R/data['output'])]
save(D/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=2400))
t=M.execute(argv,D,2400,cwd=R,mirror_stderr=False);save(D/'terminal.json',t)
obs_raw=read(R/data['output']/'actual/report.json');obs=json.loads(obs_raw)
summary=dict(schema='heptatorch.f32-double16.fma3351.frozen-observation.r146.v1',status=obs['status'],scope=data['label'],identity=identity,
 actual_process=t,observation_report=pin(obs_raw),observation_status=obs['status'],observation_failed=obs['observation_failed'],
 functionality_incomplete=obs['functionality_incomplete'],cases=obs['cases'],frames=obs['frames'],complete_Owner_endpoints=obs['complete_Owner_endpoints'],
 source_index=pin(read(R/'source-index.json')),source_observer=str(OLD),source_observer_bytes_unchanged=True,
 frozen3268_qualification_transferred=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
if data['label']=='guard48':
 refused=[g for row in obs['rows'] for g in row.get('guard_refusals',[])]
 summary['guard_refusals']=len(refused)
 summary['all48_complete_Owner_rollbacks']=len(refused)==48 and all(g['status']==7 and g['before']==g['after'] and g['complete_Owner_rollback_verified'] for g in refused)
if data['label']=='retained16':
 summary['retained16_complete']=all(row.get('forward_chain_completed') and row.get('backward',{}).get('status')==0 and row.get('second_backward',{}).get('status')==0 and row.get('after_free',{}).get('status')==0 and row['after_free']['value']==10 and row['after_free']['before']==row['after_free']['after'] and row['after_free']['complete_Owner_equal'] and row['transactional_after_free']['status']==7 for row in obs['rows'])
summary['functionality_complete_cases']=sum(not row.get('functionality_incomplete',False) and row.get('forward_chain_completed',False) and row.get('backward',{}).get('status')==0 for row in obs['rows'])
summary['baseline_only']=False
summary['literal_case_source']=data['index']['cases.json']
save(R/'actual-observation-summary.json',summary)
need(t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['running_descendants_after_cleanup'] and not t.get('timed_out'),'actual complete original observer process')
need(obs['cases']==data['cases'] and not obs['observation_failed'] and not obs['functionality_incomplete'],'all exact F32 candidate16 cases observed and complete')
if data['label']=='guard48':need(summary['all48_complete_Owner_rollbacks'],'all48 exact original guard refusals')
if data['label']=='retained16':need(summary['retained16_complete'],'all16 retained cycles and after-free rollback')
for name,wanted in data['index'].items():need(pin(read(P/name))==wanted and read(P/name)==read(OLD/name),'every frozen source byte unchanged')
need(read(B/'runtime.hepta')==source and read(B/'heptatorch')==image and read(B/'build.json')==build_raw and read(SUP)==sup,'entire actual image and supervisor unchanged')
print(json.dumps(summary,sort_keys=True),flush=True)
