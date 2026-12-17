import hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stable(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary single-link input')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable entire input');return b
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated desktop bootstrap')
raw=sys.stdin.buffer.read();plan=json.loads(raw);R=Path(plan['output']);R.mkdir(parents=True,exist_ok=False)
(R/'bootstrap.py').write_text(sys.orig_argv[5]);(R/'request-inputs.json').write_bytes(raw)
records=[]
for row in plan['files']:
 rel=Path(row['relative_path']);need(not rel.is_absolute() and '..' not in rel.parts,'contained source path')
 b=row['content'].encode();need(pin(b)=={k:row[k] for k in ('bytes','sha256','blob')},'whole immutable Git input')
 p=R/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(int(row['mode'],8)&0o777)
 need(stable(p)==b,'complete new source materialization')
 records.append({k:row[k] for k in ('relative_path','bytes','sha256','blob','mode')})
S=R/'source';project=R/'project'
need(pin(stable(S/'source-index.json'))['sha256']=='adc045f4d9fac9e4d40095457bfab0900b7647d22157f77dc384dee05de739b3','frozen whole source16')
original=Path('/data/heptatorch-native-combined2806-retained160-candidate-v1/paired')
common=original/'composed/aggregate.hepta'
b=stable(common);need(len(b)==9324076 and hashlib.sha256(b).hexdigest()=='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e','exact stable desktop common2806 parent')
(R/'inputs').mkdir();(R/'inputs/common2806.hepta').write_bytes(b)
toolroot=original/'native-first/toolchain'
deps=json.loads(stable(S/'build-dependencies.json'))
for name,key in [('stack-module-compiler','compiler'),('stack-linker-session','linker_image16')]:
 actual=stable(toolroot/name);need({k:pin(actual)[k] for k in ('bytes','sha256')}==deps[key],'whole original native tool')
for name,want in deps['project_inputs'].items():need({k:pin(stable(project/name))[k] for k in ('bytes','sha256')}==want,'all eight exact portable inputs')
dump(R/'materialization.json',dict(status='PASS_ALL24_COMPLETE_SOURCE_AND_PROJECT_INPUTS',files=records,original_common_path=str(common),original_common_pin=pin(b),old_cloud_source_and_runtime_qualification_transferred=False))
process=S/'process.py';need(pin(stable(process))['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','original9586 supervisor')
sp=importlib.util.spec_from_file_location('desktop2851_actual_process',process);P=importlib.util.module_from_spec(sp);sys.modules[sp.name]=P;sp.loader.exec_module(P)
def execute(label,args,timeout):
 folder=R/label;folder.mkdir();argv=[sys.executable,'-I','-S','-B',*args]
 dump(folder/'request.json',dict(argv=argv,cwd=str(project),timeout_seconds=timeout))
 inspect.signature(P.execute).bind(argv,folder,timeout,cwd=project,mirror_stderr=True)
 r=P.execute(argv,folder,timeout,cwd=project,mirror_stderr=True)
 need(r['argv']==argv and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not r['forced_cleanup'] and not r.get('timed_out') and not r.get('execution_error') and not r.get('cleanup_errors') and not r.get('terminated_process_groups'),'actual child complete success')
 return r
try:
 predecessor=execute('f64ad2836-emission-authority',[str(S/'basis-f64-compose.py'),'--parent',str(R/'inputs/common2806.hepta'),'--output',str(R/'emitted-f64ad2836-v1')],300)
 emitted=R/'emitted-f64ad2836-v1/aggregate.hepta'
 need(pin(stable(emitted))['sha256']=='348b899231295106284697e4c811a622ba96891332acaedd93ecd65dbad86f70','whole exact reconstructed2836 source')
 need(stable(R/'emitted-f64ad2836-v1/source-admission.json')==stable(S/'basis-f64-source-admission.json'),'whole original AD source inverse report byte equality')
 paired=execute('paired-authority',[str(S/'build.py'),'--project',str(project),'--parent',str(emitted),'--compiler',str(toolroot/'stack-module-compiler'),'--linker-image16',str(toolroot/'stack-linker-session'),'--output',str(R/'paired'),'--timeout','1800'],4200)
 report=json.loads(stable(R/'paired/report.json'))
 need(report['status']=='PASS_TYPED_MATMUL2851_PAIRED_COLD_BUILD_ONLY' and report['functions']==2851 and report['complete_products_identical'] and report['all_inputs_unchanged'] and not report['runtime_qualified'],'all original paired build predicates')
 need(report['source']==dict(bytes=9495049,sha256='630c145e6e607ad4d41409c1b846369002246c1f203c01c7f610afa773484ecc') and report['native_sha256']=='cb5bbc49be70adceea81ad4e7c56c066b5d16d6384a18499e1f0b9446735ed91','whole exact2851 source and ELF')
 need(all(v['units']==54 for v in report['builds'].values()) and report['paired_artifacts']==169,'both complete54 and169')
 result=dict(status='PASS_NEW_DESKTOP_EXACT2851_TWO_COLD_BUILDS',source=report['source'],native_sha256=report['native_sha256'],units=54,products_each=169,paired_report=pin(stable(R/'paired/report.json')),predecessor_emission_receipt=pin(stable(R/'f64ad2836-emission-authority/runner.json')),paired_receipt=pin(stable(R/'paired-authority/runner.json')),new_native_or_Torch_numerical_execution=False,old_cloud_numerical_raw_recovered=False,old_qualification_transferred=False)
 dump(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 dump(R/'failure.json',dict(status='FAIL_PRESERVED_NEW_DESKTOP2851_STAGE',error=traceback.format_exc(),old_cloud_history_unchanged=True));raise
