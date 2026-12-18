import ast,hashlib,importlib.util,json,pathlib,shutil,stat,sys
ROOT=pathlib.Path('/tmp/heptatorch-public2939-original876-c10d-v1')
OLD=pathlib.Path('/tmp/heptatorch-view-countdiv2937-original876-c10d-v1')
ORIGINAL=pathlib.Path('/tmp/heptatorch-readonly2929-original876-c10d-v2')
COLD=pathlib.Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v3')
PYTHON=pathlib.Path('/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix/bin/python3.12')
WHEEL=pathlib.Path('/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl')
REPO=ROOT/'repository';TEST='tests/typed_view_public_state2939_v1/inherited';BINDING='tests/typed_view_public_state2939_v1/binding.py';BUILDER='tools/current_runtime/typed_view_public_state2937_v1/build.py'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 p=pathlib.Path(p);a=p.stat()
 with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 b=p.stat();need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),'whole physical file unchanged')
 return dict(bytes=a.st_size,sha256=d)
def save(p,x):
 with p.open('x')as f:json.dump(x,f,sort_keys=True,indent=2);f.write('\n')
def load(p,name):
 before=pin(p);sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);need(pin(p)==before,'whole loaded source unchanged');return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
need(shutil.disk_usage(ROOT.parent).free>=20*(1<<30),'original desktop20GiB floor')
raw=sys.stdin.buffer.read();need(hashlib.sha256(raw).hexdigest()=='95a4690e72c5f7c1dbe0bfed8afddaaecdca1c9b93c39054a8cd439380914f31','entire fixed34 source payload');payload=json.loads(raw);need(len(payload)==34,'exact34 new files')
oldlock=OLD/'source-lock.json';need(pin(oldlock)==dict(bytes=31678,sha256='27fe9016a85d82db6b3c7f576e20508a10d84982dd7f8fd93f363eecc98d35af'),'exact old876 lock')
oldpins=json.loads(oldlock.read_bytes())['files'];need(len(oldpins)==170,'all original170 files')
ROOT.mkdir(exist_ok=False);REPO.mkdir();sourcepins=dict(oldpins)
for n,identity in oldpins.items():
 need(not pathlib.PurePosixPath(n).is_absolute()and '..'not in pathlib.PurePosixPath(n).parts,'safe fixed path')
 src=OLD/'repository'/n;dst=REPO/n;need(src.is_file()and not src.is_symlink()and pin(src)==identity,'whole original file')
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 need(pin(src)==identity==pin(dst)and stat.S_IMODE(src.stat().st_mode)==stat.S_IMODE(dst.stat().st_mode),'whole copy SHA and mode')
 need((src.stat().st_dev,src.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),'independent inode')
for n,row in payload.items():
 need(not pathlib.PurePosixPath(n).is_absolute()and '..'not in pathlib.PurePosixPath(n).parts and n not in oldpins,'new exclusive path')
 b=row['text'].encode('ascii');identity={k:row[k]for k in ['bytes','sha256']};need(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==identity,'exact payload file')
 p=REPO/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);need(pin(p)==identity,'whole new physical source');sourcepins[n]=identity
for n in sourcepins:
 if n.endswith('.py'):ast.parse((REPO/n).read_bytes(),filename=n)
preparer=load(REPO/TEST/'original816/prepare-inputs.py','actual2939_complete_immutable816_preparer')
builder=load(REPO/BUILDER,'actual2939_original_process_capture')
basis=ORIGINAL/'original2848-basis';manifest=ORIGINAL/'original-manifest.jsonl.gz';inputs=ROOT/'current2939-inputs';admission=ROOT/'complete-input-source-admission.json'
terminal=builder.run([sys.executable,'-I','-S','-B',str(REPO/TEST/'original816/prepare-inputs.py'),'--basis',str(basis),'--manifest',str(manifest),'--binding',str(REPO/BINDING),'--output',str(inputs),'--report',str(admission)],ROOT/'input-preparation-process',300)
prepared=preparer.verify(basis,manifest,REPO/BINDING,inputs);need(prepared==json.loads(admission.read_bytes())and prepared['original_files']==158 and prepared['unchanged_original_files']==154,'whole original158/154 source inverse')
lock=ROOT/'source-lock.json';save(lock,dict(schema='heptatorch.actual2939.complete-original876-source-lock.v1',files=sourcepins,file_count=len(sourcepins),source_sha256='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44',native_sha256='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b',native_cases_planned=876,original158_files=158,unchanged_original_numeric_observer_reference_files=154,complete_original_population_timeouts_unchanged=True,prior_numeric_qualification_transferred=False,old170_sources_preserved_in_new_namespace=True,old_lock_identity=pin(oldlock)))
argv=[sys.executable,'-I','-S','-B',str(REPO/TEST/'run-all.py'),'--repository',str(REPO),'--source-lock',str(lock),'--source-lock-sha256',pin(lock)['sha256'],'--basis',str(basis),'--manifest',str(manifest),'--inputs',str(inputs),'--admission',str(admission),'--build',str(COLD/'cold-v1'),'--python',str(PYTHON),'--wheel',str(WHEEL),'--output',str(ROOT/'source-plan-v1'),'--plan']
plan_terminal=builder.run(argv,ROOT/'source-plan-process',1800)
plan=json.loads((ROOT/'source-plan-v1/plan.json').read_bytes());need(plan['status']=='PASS_COMPLETE2939_INHERITED876_SOURCE_AND_ACTUAL_COLD_ADMISSION_ONLY'and plan['planned_native_cases']==876 and not plan['actual_Torch_executed']and not plan['actual_native_application_executed'],'full source and actual cold admission only')
need({n:pin(OLD/'repository'/n)for n in oldpins}==oldpins and {n:pin(REPO/n)for n in sourcepins}==sourcepins and pin(oldlock)==dict(bytes=31678,sha256='27fe9016a85d82db6b3c7f576e20508a10d84982dd7f8fd93f363eecc98d35af'),'all old and new sources unchanged')
native_argv=argv[:-1];native_argv[-1]=str(ROOT/'actual-v1')
save(ROOT/'native-command.json',dict(argv=native_argv,new_native_started=False,planned_cases=876,original_900_14400_deadlines_unchanged=True))
report=dict(status='PASS_COMPLETE2939_ORIGINAL876_SOURCE_PLAN_ONLY',source_files=len(sourcepins),old_files=170,new_files=len(payload),all_original170_files_preserved=True,source_lock=pin(lock),plan=plan,source_preparation_terminal=terminal,source_plan_terminal=plan_terminal,new_native_started=False,new_Torch_started=False,old_unknown_jobs_restarted=False)
save(ROOT/'preparation-report.json',report);print(json.dumps({k:report[k]for k in ['status','source_files','old_files','new_files','source_lock','new_native_started']},sort_keys=True),flush=True)
