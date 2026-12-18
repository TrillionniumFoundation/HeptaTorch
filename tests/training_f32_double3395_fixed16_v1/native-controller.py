import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
data=json.loads(sys.stdin.read())
R=Path('/tmp/HeptaTorch-f32-double3395-native16-H-v1');R.mkdir(exist_ok=False)
OLD=Path(data['source'])
P=R/'source/tests/rankn_double_f32_probe_v1';P.mkdir(parents=True)
B=Path('/tmp/HeptaTorch-f32-double3395-native-H-v1/build/native-first')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
paired_reader_path=Path(__file__).resolve().with_name('paired_admission.py')
paired_reader_raw=read(paired_reader_path)
need(pin(paired_reader_raw)==data['paired_admission_pin'],'entire independently reviewed paired reader')
sp=importlib.util.spec_from_file_location('double3395_complete_native_admission',paired_reader_path)
A=importlib.util.module_from_spec(sp);sys.modules[sp.name]=A;sp.loader.exec_module(A)
expected_native=dict(bytes=12525568,sha256='692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3')
paired_before=A.admit(B.parent.parent,expected_native,read,pin,need)
save(R/'paired-before.json',paired_before)
basis_index_raw=read(Path(data['basis_index_path']))
need(pin(basis_index_raw)==dict(bytes=4453,sha256='ea8077960af888f513c9874162a5da1ef140bf96559cfda2456e8d29ce3ad001'),'entire original31 package index')
need(json.loads(basis_index_raw)==data['basis_index'],'same complete original31 index')
need({p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()}==set(data['basis_index']),'whole original31 source census')
for name,wanted in data['basis_index'].items():need(pin(read(OLD/name))==wanted,'every entire original31 file '+name)
def write_original(name,raw,wanted):
 need(not Path(name).is_absolute() and '..' not in Path(name).parts,'fixed relative capsule path')
 need(pin(raw)==wanted==data['index'][name],'whole frozen double38 file '+name)
 q=P/name;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb') as f:f.write(raw)
 q.chmod(0o644)
for row in data['copies']:
 raw=basis_index_raw if row.get('from_index') else read(OLD/row['from'])
 write_original(row['name'],raw,row['pin'])
for row in data['overrides']:
 raw=row['text'].encode()
 need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob'],'entire frozen Git object')
 write_original(row['name'],raw,row['pin'])
need({p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file()}==set(data['index']),'all exact38 frozen observer files')
save(R/'source-index.json',data['index'])
save(R/'basis-index.json',data['basis_index'])
source=read(B/'runtime.hepta');image=read(B/'heptatorch');build_raw=read(B/'build.json')
need(pin(source)==dict(bytes=11117974,sha256='efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890'),'exact3395 complete source')
need(pin(image)==dict(bytes=12525568,sha256='692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3'),'exact3395 actual ELF')
build=json.loads(build_raw)
need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==3395 and not build['objects_reused'] and build['all_inputs_unchanged']
 and build['source_sha256']==pin(source)['sha256'] and build['native_sha256']==pin(image)['sha256'],'actual independent native build only')
identity=dict(source=pin(source),native=pin(image),functions=3395);save(R/'identity3395.json',identity)
SUP=R/'supervise.py'
with SUP.open('xb') as f:f.write(data['supervisor_text'].encode())
sup=read(SUP);need(pin(sup)==dict(bytes=1946,sha256='0d43ddea41a4960d683e51e30c1ecefa6e545a6ea948c10b50b31693d2f3b4d9'),'whole unchanged observer supervisor')
p=P/'observer-basis/process.py'
need(pin(read(p))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole unchanged original process supervisor')
sp=importlib.util.spec_from_file_location('candidate3395_desktop_original_process',p);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
D=R/'native-process';D.mkdir()
argv=[sys.executable,'-I','-S','-B',str(SUP),'--source',str(P),'--build',str(B),'--identity',str(R/'identity3395.json'),'--output',str(R/data['output'])]
save(D/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=2400))
t=M.execute(argv,D,2400,cwd=R,mirror_stderr=False);save(D/'terminal.json',t)
obs_raw=read(R/data['output']/'actual/report.json');obs=json.loads(obs_raw)
summary=dict(schema='heptatorch.f32-double16.combined3395.frozen-observation.r147.v1',status=obs['status'],scope=data['label'],identity=identity,
 actual_process=t,observation_report=pin(obs_raw),observation_status=obs['status'],observation_failed=obs['observation_failed'],
 functionality_incomplete=obs['functionality_incomplete'],cases=obs['cases'],frames=obs['frames'],complete_Owner_endpoints=obs['complete_Owner_endpoints'],
 source_index=pin(read(R/'source-index.json')),source_observer=str(P),source_observer_bytes_unchanged=True,source_basis=str(OLD),original31_basis_bytes_unchanged=True,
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
paired_after=A.admit(B.parent.parent,expected_native,read,pin,need)
need(paired_after==paired_before and read(paired_reader_path)==paired_reader_raw,'entire double native pair and reader unchanged before and after execution')
save(R/'paired-after.json',paired_after)
summary.update(complete_new_double_pair_checked=True,paired_before=pin(read(R/'paired-before.json')),paired_after=pin(read(R/'paired-after.json')),paired_before_after_equal=True,paired_admission_reader=pin(paired_reader_raw))
save(R/'actual-observation-summary.json',summary)
need(t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['running_descendants_after_cleanup'] and not t.get('timed_out'),'actual complete original observer process')
need(obs['cases']==data['cases'] and not obs['observation_failed'] and not obs['functionality_incomplete'],'all exact F32 candidate16 cases observed and complete')
if data['label']=='guard48':need(summary['all48_complete_Owner_rollbacks'],'all48 exact original guard refusals')
if data['label']=='retained16':need(summary['retained16_complete'],'all16 retained cycles and after-free rollback')
for name,wanted in data['index'].items():need(pin(read(P/name))==wanted,'every frozen double38 source byte unchanged')
for name,wanted in data['basis_index'].items():need(pin(read(OLD/name))==wanted,'every original31 basis byte unchanged')
need(read(Path(data['basis_index_path']))==basis_index_raw,'entire original31 index unchanged')
need(read(B/'runtime.hepta')==source and read(B/'heptatorch')==image and read(B/'build.json')==build_raw and read(SUP)==sup,'entire actual image and supervisor unchanged')
print(json.dumps(summary,sort_keys=True),flush=True)
