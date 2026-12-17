import base64,hashlib,importlib.util,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
REPO=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
TARGET=ROOT/'source/tests/unified_sqrt_l9_half47_v4';OUT=ROOT/'half47-source-preflight-v4'
HISTORY=Path('/data/heptatorch-26f138-half47-original-inputs-v1')
PREFIX='tests/unified_sqrt_l9_half47_v4';REPORT='reports/unified_sqrt_l9_2662_v1/half47-source-v4'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
 with path.open('xb') as f:f.write(raw)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
 sys.modules[name]=value;spec.loader.exec_module(value);return value
payload=json.load(sys.stdin);assert len(payload['files'])==13
TARGET.mkdir(parents=True,exist_ok=False);OUT.mkdir();(OUT/'derivations').mkdir()
for name,row in payload['files'].items():
 assert Path(name).name==name;raw=base64.b64decode(row['base64'])
 assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
 if name.endswith('.py'):compile(raw,str(TARGET/name),'exec')
 save(TARGET/name,raw)
failed=payload['failed_v3'];terminal=failed['status']
assert terminal['job_id']=='1a2816a9cf8-10ced-230d2' and terminal['state']=='failed' and terminal['exit_code']==1
assert terminal['output_complete'] and terminal['output_durable'] and terminal['terminal_publication_confirmed']
assert not terminal['cancelled'] and not terminal['timed_out']
buffers={'stdout':b'','stderr':b''}
for read in failed['reads']:
 assert read['job_id']==terminal['job_id']
 for name in buffers:
  row=read[name];body=bytes.fromhex(row['bytes_hex'])
  assert body==row['text'].encode() and row['offset']==len(buffers[name]) and row['next_offset']==row['offset']+len(body)
  buffers[name]+=body
for name,body in buffers.items():
 assert failed['reads'][-1][name]['eof'] and len(body)==terminal['log_bytes'][name]['seen']==terminal['log_bytes'][name]['stored']
assert buffers['stdout']==b'' and len(buffers['stderr'])==1175 and b'only enumerated admission definitions may differ' in buffers['stderr']
preserved=OUT/'preserved-source-v3';preserved.mkdir()
save(preserved/'terminal.json',js(terminal));save(preserved/'complete-h-reads.json',js(failed['reads']))
for name,body in buffers.items():save(preserved/('actual.'+name),body)
save(preserved/'stage-source.py',payload['failed_v3_stage_source'].encode())
previous_preflight=ROOT/'half47-source-preflight-v3';partial={}
for path in sorted(previous_preflight.rglob('*')):
 assert not path.is_symlink()
 if not path.is_file():continue
 relative=path.relative_to(previous_preflight);destination=preserved/'preflight'/relative;destination.parent.mkdir(parents=True,exist_ok=True)
 body=path.read_bytes();save(destination,body);partial[str(relative)]=dict(path=str(path),mode=path.stat().st_mode&0o7777,**pin(body))
save(preserved/'complete-partial-preflight-inventory.json',js(partial))
save(OUT/'stage-source.py',payload['stage_source'].encode())
save(OUT/'local-whole-helper-source-probe.json',payload['local_probe'].encode())
sys.path.insert(0,str(TARGET));entry=load(TARGET/'entry.py','half47_actual_current_entry');image=entry.image
source_proof=entry.verify_successor.verify()
previous=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half47-qualification-v2')
previous_reports={}
for rel in ('report.json','native/report.json','pure/report.json'):
 raw=(previous/rel).read_bytes();observed=json.loads(raw)
 previous_reports[rel]=dict(path=str(previous/rel),**pin(raw),status=observed['status'])
assert previous_reports['native/report.json']['sha256']=='ba9249ce26a3437a9d6b47b59d1f49bbf41e22b4dae58731d33cbba9097343fe'
assert previous_reports['native/report.json']['status']=='FAIL'
save(OUT/'preserved-v2-native-failure-binding.json',js(dict(reports=previous_reports,original_files_modified=False,previous_PASS_transferred=False)))
assert {p.name for p in (REPO/'tests/triangle_write_views_original_half47_v1').iterdir() if p.is_file()}==set(source_proof['original_files'])
binding=load(image.CURRENT_ADMISSION/'binding.py','half47_source_preflight_inputs');inputs=binding.Inputs()
derivations={};producers={str(p):pin(p.read_bytes()) for p in sorted(TARGET.iterdir())}
for name,raw in entry.planned(REPO).items():
 path=OUT/'derivations'/name;save(path,raw);derivations[name]=dict(path=str(path),**pin(raw));producers[str(path)]=pin(raw)
print(json.dumps(dict(event='COMPLETE_LOCAL_HELPER_SOURCE_CORRECTION_INVERSES',source_files=13,derived_files=len(derivations),failed_v3_source_unchanged=True)),flush=True)
cohort=entry.shared_reference.bind_actual(entry.shared_reference.COHORT,REPO,entry.shared_reference.PREFIX,inputs)
paired=ROOT/'paired-v1/report.json';check=ROOT/'complete-build-recheck-v1.json';build=ROOT/'paired-v1/native-first'
config=dict(schema=image.CONFIG_SCHEMA,image_admission=image.KIND,original_repository=str(REPO),
 build_directory=str(build),derivations_directory=str(OUT/'derivations'),producers=producers,
 complete_build_recheck=dict(path=str(check),**pin(check.read_bytes())),
 paired_build_report=dict(path=str(paired),**pin(paired.read_bytes())),executed_derivations=derivations,
 half47_contract='original800-47-149-refusals-88-arithmetic-and2-sqrt-successors')
config_path=OUT/'admission-config.json';save(config_path,js(config));context=entry.install(config_path)
source=HISTORY/'source'
reference=context.wrapper.bind_reference(REPO,HISTORY/'reference',source,inputs)
refs={family:dict(root=Path(item['reference']),execution=Path(item['execution'])) for family,item in cohort['cohorts'].items()}
bridge=context.wrapper.current_bridge(REPO,source,refs['half_mul'],refs['half_neg'],refs['half_addsub'],refs['half_div'])
with bridge.original_modules() as (originals,old_run,startup):
 original_inputs=originals['common'].Inputs();adapter=bridge.Adapter(originals,old_run,startup)
 assert adapter.bind_package(original_inputs)==context.wrapper.READER
 assert original_inputs.unchanged() is True
 for path,row in original_inputs.rows.items():
  raw=inputs.bind(path,row['sha256']);assert len(raw)==row['bytes'] and Path(path).stat().st_mode&0o7777==row['mode']
 assert adapter.half_neg_successor.reference['report_sha256']==cohort['cohorts']['half_neg']['report']['sha256']
 proofs=dict(multiplication=adapter.half_mul_successor.proof,negation=adapter.half_neg_successor.proof,
  addsub=adapter.half_addsub_successor.proof,division=adapter.half_div_successor.proof,sqrt=adapter.half_sqrt_successor.proof)
 assert proofs['sqrt']['selected_original_sqrt_requests']==2 and proofs['sqrt']['retained_refusals']==149
 assert proofs['sqrt']['reference_sha256']=='57c5219bdce46fad05ce0120f042798f39baf926c89b496d3833bc1745687781'
save(OUT/'source-inverse-report.json',js(source_proof));save(OUT/'all-five-actual-reference-admission.json',js(proofs))
print(json.dumps(dict(event='WHOLE_ORIGINAL4_CURRENT13_GATE_AND_FIVE_ACTUAL_REFERENCE_ROUTES_WITH_SQRT2',status=source_proof['status'],historical_source_files=146,historical_reference_files=134)),flush=True)
built=context.profile.admit_build(build,inputs.bind,image.EXPECTED_BUILD_SHA)
restored,inverse=context.profile.restore_800(inputs.bind(build/'runtime.hepta',image.SOURCE),inputs.bind)
assert inverse['whole_inverse_exact'] and inverse['complete_successor_roundtrip'] and built['functions']==2662 and len(built['units'])==51
assert 'torch' not in sys.modules and not inputs.recheck() and entry.verify_successor.verify()==source_proof
result=dict(schema='heptatorch.common2662.half47.source-preflight.v1',
 status='PASS_WHOLE_ORIGINAL4_CURRENT13_GATE_FULL20_FULL800_AND_FIVE_TRUE_REFERENCE_ROUTES_WITH_SQRT2',
 source_inverse=source_proof,source_sha256=image.SOURCE,native_sha256=image.IMAGE,inputs=inputs.records,
 actual_reference_bindings=proofs,complete_original800_inverse=inverse,
 historical_original_source=str(HISTORY/'source'),historical_original_reference=str(HISTORY/'reference'),
 historical_reference_terminal_or_argv_receipt_inferred=False,native_executed=False,Torch_executed=False,
 current47_runtime_qualified=False,previous_native_PASS_transferred=False)
save(OUT/'report.json',js(result));print(json.dumps(dict(event='FRESH_COMPLETE20_FULL800_AND_HALF47_SOURCE_ADMISSION',status=result['status'],inputs=len(inputs.records))),flush=True)
gh=shutil.which('gh');assert gh;attempts=[]
def api(argv,stdin=None):
 for attempt in range(4):
  r=subprocess.run([gh,'api',*argv],input=stdin,capture_output=True,timeout=240)
  if r.returncode==0:return r.stdout
  attempts.append(dict(argv=argv,attempt=attempt,exit_code=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode()))
  if attempt==3 or not any(str(code).encode() in r.stderr for code in (429,500,502,503,504)):raise RuntimeError(r.stderr.decode(errors='replace'))
  time.sleep((1,3,9)[attempt])
def publish(path,dest):
 raw=path.read_bytes();digest=json.loads(api(['--method','POST','repos/TrillionniumFoundation/HeptaTorch/git/blobs','--input','-'],js(dict(encoding='base64',content=base64.b64encode(raw).decode()))))['sha']
 got=json.loads(api(['repos/TrillionniumFoundation/HeptaTorch/git/blobs/'+digest]))
 assert got['size']==len(raw) and got['encoding']=='base64' and base64.b64decode(got['content'])==raw
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==digest
 return dict(path=dest,desktop_path=str(path),git_sha=digest,blob_sha=digest,
  encoding='base64' if path.suffix=='.gz' else 'utf-8',complete_git_readback_equal=True,**pin(raw))
rows=[publish(p,PREFIX+'/'+p.name) for p in sorted(TARGET.iterdir())]
rows += [publish(p,REPORT+'/'+p.relative_to(OUT).as_posix()) for p in sorted(OUT.rglob('*')) if p.is_file()]
assert not inputs.recheck() and entry.verify_successor.verify()==source_proof
mapping=dict(status='PASS_COMPLETE_HALF47_SOURCE_GIT_FULL20_FULL800_AND_FIVE_ACTUAL_REFERENCE_ROUTES_WITH_SQRT2',
 files=rows,source_sha256=image.SOURCE,native_sha256=image.IMAGE,failed_api_attempts=attempts,
 native_executed=False,Torch_executed=False,numerical_qualification_inferred=False,git_ref_modified=False)
path=ROOT/'half47-source-publication-map-v4-sqrt2.json';save(path,js(mapping));row=publish(path,REPORT+'/publication-map.json')
print(json.dumps(dict(event='COMPLETE_SOURCE_PUBLICATION_MAP',files=len(rows),map=row)),flush=True)
