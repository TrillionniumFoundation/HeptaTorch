from pathlib import Path
import hashlib,json,stat,subprocess,sys
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary '+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')),'stable '+str(p))
 return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(raw)
 need(read(p)==raw,'whole new byte readback')
old=Path('/dev/shm/heptatorch_scope_saved60001_integration_v1')
base=Path('/dev/shm/heptatorch_root_saved60001_cross_v655');base.mkdir(mode=0o700,exist_ok=False)
out=Path('/tmp/heptatorch_root_saved60001_cross_v655');out.mkdir(mode=0o700,exist_ok=False)
full=Path('/tmp/heptatorch_root_saved60001_comparison_v655');full.mkdir(mode=0o700,exist_ok=False)
expected=json.loads("{\"inputs/original-inputs.json\":{\"bytes\":2136119,\"sha256\":\"a2de32834f66ebaa7069bcb66acd78c77c53f5e0360478d95a20e192001bfe47\",\"git_blob_sha1\":\"42cca88835eff1b59c55c507ea1fcc6d1ef0e374\"},\"inputs/native-original-manifest.json\":{\"bytes\":386111,\"sha256\":\"b2189a3aca0fb080c8f732059451991a1f79af09e2297a2af58048daff2f056c\",\"git_blob_sha1\":\"67f5cfedf2eea20ca90ef274b5ba9bac92eda0b2\"},\"inputs/native-archive-part-0.json\":{\"bytes\":437046,\"sha256\":\"a7e30335b9f670bba15c8aeb7a00168d733c3cb1fb3bf607f58985f49fc0a603\",\"git_blob_sha1\":\"27aa68d190810b7ead662708e3909b7c9b6285be\"},\"inputs/native-archive-part-1.json\":{\"bytes\":129414,\"sha256\":\"3bb91e0639ea9d98a4ae9102783cc36e1eaf22c048e805c445cfafd907678041\",\"git_blob_sha1\":\"9a2058ebebd4325dd7b69c0d66f1c088d3b5fc35\"},\"inputs/official20-observations.jsonl\":{\"bytes\":2621637,\"sha256\":\"d1079eeed12281c769a86b70a4c45b26843518e4f8080935ce5437f4023b5c99\",\"git_blob_sha1\":\"2ab4501b670cb1034e51919a70ad9b9877085f36\"},\"local-comparison/compare_saved_adleaf20.py\":{\"bytes\":28609,\"sha256\":\"86312931e11114f0ba7441cbd5c40fcab0d023dd416d3a1b8d231b1655411470\",\"git_blob_sha1\":\"3795395dcc7e00a552569efc6acbe4abe3ea8e42\"}}");drivers=json.loads("{\"restore-inputs.py\":{\"before\":{\"bytes\":3287,\"sha256\":\"8315ef63182d1466a20e98367b11de77e6640135591a8798de35ca9078f1d0dd\",\"git_blob_sha1\":\"ee54aaa586dc9a15113bee048cf351e974e4744b\"},\"after\":{\"bytes\":3282,\"sha256\":\"d3791a31ac5a705f26d38b715e553b976dd141c739356ec10638a3e2329f3a78\",\"git_blob_sha1\":\"408866f6e79660eef9d85a28b41451756d5b76a9\"},\"from\":\"ROOT=Path('/dev/shm/heptatorch_scope_saved60001_integration_v1')\",\"to\":\"ROOT=Path('/dev/shm/heptatorch_root_saved60001_cross_v655')\"},\"compare-actual-records.py\":{\"before\":{\"bytes\":3251,\"sha256\":\"92d75c835a287fed21e505805a30d195cccb3fc68b21c68ad568289e29018659\",\"git_blob_sha1\":\"ec69f6c775ca5aac94a351b7b9b76f0139b30e8d\"},\"after\":{\"bytes\":3246,\"sha256\":\"65db05777116b33e7db1c6851fd1da32b8d26286f9071c9cd9a6c144e56d0069\",\"git_blob_sha1\":\"d70c7bc984204447c7821f4979afc2fbbbf6d04e\"},\"from\":\"ROOT=Path('/dev/shm/heptatorch_scope_saved60001_integration_v1')\",\"to\":\"ROOT=Path('/dev/shm/heptatorch_root_saved60001_cross_v655')\"}}");oldreportpin=json.loads("{\"bytes\":2695615,\"sha256\":\"b42d43f336614d22a96ddace73f21a07eb0c43cacfe7a9d02db2946c4ffa3598\",\"git_blob_sha1\":\"99a8d26eb5c38959a6bbb1c493964c55c1a8f483\"}")
for name,identity in expected.items():
 raw=read(old/name)
 if name in ('inputs/native-archive-part-0.json','inputs/native-archive-part-1.json'):
  raw=json.dumps(json.loads(raw),indent=2).encode()
 need(pin(raw)==identity,'entire exact remote input bytes '+name);write(base/name,raw)
for name,change in drivers.items():
 before=read(old/name);need(pin(before)==change['before'],'whole original driver')
 text=before.decode();need(text.count(change['from'])==1,'one explicit harness root')
 after=text.replace(change['from'],change['to']).encode();need(pin(after)==change['after'] and after.decode().replace(change['to'],change['from']).encode()==before,'whole source inverse, only harness root')
 write(base/name,after)
runs=[]
for name in ('restore-inputs.py','compare-actual-records.py'):
 command=[sys.executable,'-I','-S','-B',str(base/name)]
 result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 runs.append(dict(command=command,exit_code=result.returncode,stdout=result.stdout.decode(),stderr=result.stderr.decode()))
 with (out/'processes.json').open('w') as f:json.dump(runs,f,sort_keys=True,indent=2);f.write('\n')
 need(result.returncode==0,'original bounded record step '+name+' '+result.stderr.decode())
resultdir=base/'actual-native20-reference20-readonly-v1'
raw=read(resultdir/'report.json');current=json.loads(raw)
prior_raw=read(old/'actual-native20-reference20-readonly-v1/report.json');need(pin(prior_raw)==oldreportpin,'complete unchanged original comparison result')
prior=json.loads(prior_raw);need(set(prior)==set(current),'same complete report fields')
need({k:v for k,v in prior.items() if k!='all_original_inputs'}=={k:v for k,v in current.items() if k!='all_original_inputs'},'all complete comparison fields identical except explicit new physical input metadata')
need(current['status']=='PASS_FINITE_RAW_SAVED_ADLEAF20' and current['difference_count']==0 and current['new_products_executed'] is False,'actual finite full comparison')
need(read(resultdir/'differences.json')==b'[]\n','complete zero differences body')
write(full/'report.json',raw)
restore=json.loads(read(base/'restore-native20-report.json'));native=json.loads(read(resultdir/'native-proof.json'))
need((restore['files'],restore['bytes'])==(823,28030727),'all original823 files reconstructed')
for name,identity in expected.items():need(pin(read(base/name))==identity,'all full starting inputs unchanged')
for name,change in drivers.items():need(pin(read(base/name))==change['after'],'complete harness bytes unchanged')
summary=dict(schema='heptatorch.root.saved60001-original235.complete-record-comparison.v655',status='PASS_FINITE_COMPLETE_ORIGINAL_RECORDS',starting_inputs=expected,complete_driver_root_only_derivations=drivers,actual_original_commands=runs,archive_reconstruction=restore,complete_original_native_proof=native,original_report=oldreportpin,new_complete_report=pin(raw),all_complete_comparison_fields_equal_except_explicit_new_physical_inputs=True,counts=current['counts'],gradient_counts=current['gradient_counts'],difference_count=current['difference_count'],new_physical_input_count=len(current['all_original_inputs']),source_or_same_run_qualification_transferred=False,original_reference_custody_replayed_separately_by_ROOT=True,original_reference_custody_replayed_inside_comparison=False,private12567_installation_bodies_locally_recovered=False,Torch_executed=False,native_executed=False)
body=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode();write(out/'report.json',body)
print(json.dumps(dict(status=summary['status'],summary=pin(body),complete_result=pin(raw),differences=0,inputs=summary['new_physical_input_count'],product=False),sort_keys=True))
