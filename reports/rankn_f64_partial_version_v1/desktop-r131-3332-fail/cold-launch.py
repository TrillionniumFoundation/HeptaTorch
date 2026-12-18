import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
R=Path('/data/heptatorch-native-gap-r5-partial3332-r131-v1');P=R/'source3332'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole file '+str(p))
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable entire file '+str(p));return b
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
index_raw=read(P/'source-index.json')
need(pin(index_raw)==dict(bytes=2022,sha256='c6365cb03c19b87fbabc12ce124c7b8cac591387e9a3bbed2cea1cfe6596d837'),'full frozen source index')
index=json.loads(index_raw)
need({p.name for p in P.iterdir() if p.is_file()}==set(index['files'])|{'source-index.json'},'entire fifteen producer inventory')
for name,wanted in index['files'].items():need(pin(read(P/name))==wanted,'complete source '+name)
parent=Path('/data/heptatorch-root-joint3323-r130-v2/composed/aggregate.hepta')
parent_raw=read(parent)
need(pin(parent_raw)==dict(bytes=10883846,sha256='8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c'),'exact complete source parent')
process=Path('/data/heptatorch-native-gap-r5-suffix3238-r126-v2/source/tests/rankn_nonleaf_f64_probe_v1/observer-basis/process.py')
process_raw=read(process)
need(pin(process_raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process supervisor')
sp=importlib.util.spec_from_file_location('partial3332_original_process',process);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
T=Path('/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1/native-first/toolchain')
compiler=T/'stack-module-compiler';linker=T/'stack-linker-session'
need(pin(read(compiler))==dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),'fixed native compiler')
need(pin(read(linker))==dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'),'fixed native image16 linker')
D=R/'cold-build-process';D.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(P/'build.py'),'--project','/data/heptatorch-rankn-partial3207-r125-v1/builder','--parent',str(parent),'--compiler',str(compiler),'--linker-image16',str(linker),'--output',str(R/'cold3332'),'--timeout','1800']
save(D/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=3000))
t=M.execute(argv,D,3000,cwd=R,mirror_stderr=False);save(D/'terminal.json',t)
summary=dict(schema='heptatorch.partial3332.paired-cold.actual.v1',status='FAIL_PAIRED_COLD_BUILD',actual_process=t,source_index=pin(index_raw),native_qualified=False)
save(R/'cold-build-summary.json',summary)
need(t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['running_descendants_after_cleanup'] and not t.get('timed_out'),'actual complete paired builder process')
raw=read(R/'cold3332/report.json');report=json.loads(raw)
need(report['status']=='PASS_RANKN_F64_NONLEAF_PARTIAL3332_PAIRED_COLD_BUILD_ONLY' and report['functions']==3332 and report['complete_products_identical'] and report['all_inputs_unchanged'] and report['complete_parent_inverse'] and not report['runtime_qualified'],'entire original paired predicates')
need(report['source']==dict(bytes=10917390,sha256='3cc72150bc7b06a5f8f5abb48309928db437dd21772d6b6d0813dc85b2661dbf'),'independently recomposed exact source')
chunks=[]
for i,at in enumerate(range(0,len(raw),60000)):
 p=R/('cold-report-'+str(i)+'.json.part');p.write_bytes(raw[at:at+60000]);chunks.append(dict(path=str(p),**pin(read(p))))
for name,wanted in index['files'].items():need(pin(read(P/name))==wanted,'every producer input unchanged')
need(read(P/'source-index.json')==index_raw and read(parent)==parent_raw and read(process)==process_raw,'whole immutable sources and supervisor')
summary.update(status='PASS_PAIRED_COLD_BUILD_ONLY',source=report['source'],native=pin(read(R/'cold3332/native-first/heptatorch')),whole_paired_report=pin(raw),report_chunks=chunks,units=report['builds']['native-first']['units'],paired_products=report['paired_artifacts'],complete_products_identical=True,all_inputs_unchanged=True,complete_parent_inverse=True,original_source_qualification_commit='56aae64bbb09a92c3fed024b5dce4cbdab5ae4a4',numerically_qualified=False,full_pytorch_rewrite_complete=False)
save(R/'cold-build-summary.json',summary)
print(json.dumps(summary,sort_keys=True),flush=True)
