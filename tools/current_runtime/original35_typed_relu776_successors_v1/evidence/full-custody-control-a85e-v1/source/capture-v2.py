"""Archive every original TypedReLU776 input and output after read-only physical replay."""
from pathlib import Path
import argparse,hashlib,importlib.util,io,json,os,stat,sys,tarfile,time,traceback
HERE=Path(__file__).resolve().parent
ORIGINAL=Path('/var/tmp/HeptaTorch-original-typedrelu776-b689-native-v1/actual-v1')
SOURCE=Path('/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v5/package')
REPOSITORY=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
BUILD=Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first')
BUILD_SHA='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'
BASELINE=Path('/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native/qualification.json')
PINS={'report.json':dict(bytes=12463512,sha256='e09b071778f670396bd24a3aba18283f9dd6f471bb5ed06a63b3fe4cbdb0737c'),'native/report.json':dict(bytes=12877282,sha256='01ad7bf747ba2de37fb5ec686fc9df87bf5e7c3cb79ac953ec7709ad3100b7ad'),'native/physical-qualification.json':dict(bytes=85018,sha256='06147bef8aa9ae3fd03d1e41a353f9220a6444eada7403cb3df90c61d76dc32a')}
PURE_ACTIVE=False
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,expected=None,physical=None):
 p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary original file '+str(p));b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable entire original file '+str(p));row=dict(path=str(p),**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s))
 if expected is not None:need(all(row[k]==v for k,v in expected.items()),'exact original bound identity '+str(p))
 if physical is not None:need(row['physical']==physical,'same original physical identity '+str(p))
 return b,row
def save(path,value):
 with path.open('xb')as f:f.write(js(value))
def file_pin(path):
 h=hashlib.sha256();n=0
 with path.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def audit(event,args):
 if not PURE_ACTIVE:return
 forbidden={'os.system','os.exec','os.fork','os.forkpty','os.posix_spawn','pty.spawn','socket.__new__','socket.connect','socket.bind','ctypes.dlopen','ctypes.dlsym','ctypes.call_function','os.mkdir','os.rmdir','os.remove','os.rename','os.link','os.symlink','os.truncate','os.chmod','os.chown','os.utime'}
 if event in forbidden or event.startswith('subprocess.'):raise RuntimeError('read-only replay forbids '+event)
 if event=='open':
  mode=args[1];flags=args[2];need(not isinstance(mode,str)or not any(c in mode for c in 'wax+'),'read-only replay open mode');need(not isinstance(flags,int)or not(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)),'read-only replay open flags')
def walk_original():
 files={};directories={}
 for root,dirs,names in os.walk(ORIGINAL,topdown=True,followlinks=False):
  p=Path(root);s=p.lstat();need(stat.S_ISDIR(s.st_mode)and not p.is_symlink(),'ordinary original directory');directories[str(p)]=ident(s)
  for name in dirs:
   q=p/name;t=q.lstat();need(stat.S_ISDIR(t.st_mode)and not q.is_symlink(),'ordinary original child directory')
  for name in names:
   q=p/name;t=q.lstat();need(stat.S_ISREG(t.st_mode)and not q.is_symlink(),'ordinary original output file');files[str(q)]=ident(t)
 return files,directories
def main():
 global PURE_ACTIVE
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();out=a.output.absolute();need(not out.exists(),'new capture namespace');out.mkdir(parents=True);started=time.monotonic();report=dict(schema='heptatorch.original-typedrelu776.full-custody-capture.v1',status='RUNNING',original_job='1a291021ae9-774e-a6ce',original_host='ai395',native_or_Torch_executed_here=False,reference_resampled=False,whole35_status='OPEN',all17_full_subsystems_status='OPEN_HOLD',full_pytorch_rewrite_complete=False)
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),'same exact isolated original interpreter')
  lock=(HERE/'source-lock.json').read_bytes();source_index=json.loads(lock);need(source_index['schema']=='heptatorch.original-typedrelu776.full-custody-capture-source.v1'and set(source_index)=={'schema','files'},'closed capture source schema');need({p.name for p in HERE.iterdir()}==set(source_index['files'])|{'source-lock.json'},'closed capture source population')
  for name,want in source_index['files'].items():read(HERE/name,want)
  report['capture_source_lock']=pin(lock);originals={name:read(ORIGINAL/name,want)[0]for name,want in PINS.items()};outer=json.loads(originals['report.json']);native=json.loads(originals['native/report.json']);expected_pure=json.loads(originals['native/physical-qualification.json'])
  need(outer['status']=='PASS_ALL_ORIGINAL_TYPED_RELU776_WITH_EXPLICIT_CONTROLS7'and native['status']=='PASS'and native['cases']==native['expected_cases']==len(native['results'])==776 and native['failures']==[],'unchanged full original776 result');need(outer['physical_qualification']==expected_pure and outer['all_inputs_unchanged']and native['all_inputs_unchanged'],'complete original equality');need(native['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'and native['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2','original image and HIA source')
  expected={};roles={}
  for role,table in(('outer_bound_input',outer['inputs']),('native_bound_input',native['inputs'])):
   for path,row in table.items():need(set(row)=={'bytes','sha256','mode'}and(path not in expected or expected[path]==row),'complete consistent original input identity');expected[path]=row;roles.setdefault(path,[]).append(role)
  need(len(expected)==40252 and sum(v['bytes']for v in expected.values())==3552745104,'full original input union denominator')
  baseline_raw,_=read(BASELINE,expected[str(BASELINE)]);need(pin(baseline_raw)==dict(bytes=61007102,sha256='9ecf6470e9255f8077adafe8978a1ef14109d769ab0a51ec28afca25c4510436'),'whole original35 baseline');baseline=json.loads(baseline_raw)
  inventory=dict(schema='heptatorch.original35.pinned-existing-execution-inventory.v1',source=str(BASELINE),source_identity=expected[str(BASELINE)],original_status=baseline['status'],all_suites_executed=baseline['all_suites_executed'],required_suites=baseline['required_suites'],required_cases=baseline['required_cases'],required_cases_total=baseline['required_cases_total'],executed_cases_total=baseline.get('executed_cases_total'),suites=[dict(name=r['name'],status=r['status'],qualified=r.get('qualified'),cases=r.get('cases'),runner={k:r.get('runner',{}).get(k)for k in('started','exit_code','timeout_seconds','timed_out')},original_report=r.get('original_report'),error=r.get('error'))for r in baseline['suites']],historical_inventory_only=True,new_execution_claimed=False,full_pytorch_rewrite_complete=False)
  save(out/'original35-inventory.json',inventory);print(json.dumps(dict(stage='PINNED_ORIGINAL35_INVENTORY',file=str(out/'original35-inventory.json'),suites=[{k:r[k]for k in('name','status','qualified','cases','runner')}for r in inventory['suites']]),sort_keys=True),flush=True);del baseline,baseline_raw
  preflight={}
  for path,want in sorted(expected.items()):_,row=read(path,want);preflight[path]=row
  report['original_bound_inputs']=len(expected);report['original_bound_bytes']=sum(r['bytes']for r in expected.values());print(json.dumps(dict(stage='ALL40252_ORIGINAL_INPUTS_PINNED',files=len(preflight),bytes=report['original_bound_bytes'])),flush=True)
  original_tree,original_dirs=walk_original();need(all(str(ORIGINAL/'native'/('case-%03d'%i)/'observation.json')in original_tree for i in range(776)),'every original776 observation physically present')
  sys.addaudithook(audit);PURE_ACTIVE=True
  try:
   sys.path.insert(0,str(REPOSITORY/'tests'));from numeric_predicates.run import Inputs
   inputs=Inputs();driver_path=SOURCE/'derived-typed-relu.py';need(str(driver_path)in expected,'original derived observer pinned');raw=inputs.bind(driver_path,expected[str(driver_path)]['sha256']);spec=importlib.util.spec_from_file_location('custody_original_typedrelu776_pure',driver_path);driver=importlib.util.module_from_spec(spec);sys.modules[spec.name]=driver;spec.loader.exec_module(driver);extra=driver.module(SOURCE/'successors.py','typedrelu776_explicit_source',inputs.bind);admission=extra.admit(BUILD,inputs);need(admission==native['explicit_successor_source_proof'],'same complete original source admission initializes the factory reader');got=driver.qualify(native,REPOSITORY,BUILD,BUILD_SHA,ORIGINAL/'native',inputs);need(got==expected_pure,'entire original pure physical replay result unchanged');inputs.recheck()
  finally:PURE_ACTIVE=False
  save(out/'pure-replay.json',got);save(out/'pure-replay-inputs.json',inputs.records);report['pure_replay_inputs']=len(inputs.records);report['pure_replay_exact_original_result']=True
  for path,row in inputs.records.items():need(path not in expected or expected[path]==row,'original and replay input identity equality');expected[path]=row;roles.setdefault(path,[]).append('read_only_physical_replay_input')
  after_tree,after_dirs=walk_original();need(after_tree==original_tree and after_dirs==original_dirs,'read-only replay left full output tree unchanged')
  for path,physical in original_tree.items():roles.setdefault(path,[]).append('complete_original_output_tree')
  paths=sorted(set(expected)|set(original_tree));rows=[];objects={}
  for path in paths:
   physical=preflight[path]['physical']if path in preflight else original_tree.get(path);b,row=read(path,expected.get(path),physical);row['roles']=sorted(set(roles[path]));row['object']='objects/'+row['sha256'];need(row['sha256']not in objects or objects[row['sha256']]['bytes']==row['bytes'],'unambiguous whole content object');objects.setdefault(row['sha256'],dict(path=row['object'],bytes=row['bytes'],sha256=row['sha256'],mode=0o644,exemplar=path));rows.append(row)
  report.update(all_custody_files=len(rows),all_custody_bytes=sum(r['bytes']for r in rows),original_output_files=len(original_tree),unique_objects=len(objects),unique_object_bytes=sum(r['bytes']for r in objects.values()))
  index=dict(schema='heptatorch.original-typedrelu776.complete-physical-custody-index.v1',original_job='1a291021ae9-774e-a6ce',original_root=str(ORIGINAL),native_sha256=native['native_sha256'],source_sha256=native['source_sha256'],original_reports=PINS,original_bound_inputs=40252,original_bound_bytes=3552745104,original_output_files=sorted(original_tree),original_output_directories=original_dirs,files=rows,objects=[{k:v for k,v in objects[h].items()if k!='exemplar'}for h in sorted(objects)],pure_replay=got,pure_replay_input_count=len(inputs.records),native_or_Torch_executed_during_capture=False,reference_resampled=False,archive_copies_are_new_physical_identities=True,whole35_status='OPEN',all17_full_subsystems_status='OPEN_HOLD',full_pytorch_rewrite_complete=False);index_raw=js(index)
  with(out/'custody-index.json').open('xb')as f:f.write(index_raw)
  report['custody_index']=pin(index_raw);print(json.dumps(dict(stage='READ_ONLY_PHYSICAL_REPLAY_PASS_AND_FULL_CUSTODY_INDEXED',**{k:report[k]for k in('all_custody_files','all_custody_bytes','original_output_files','unique_objects','unique_object_bytes','pure_replay_inputs')}),sort_keys=True),flush=True)
  by_path={r['path']:r for r in rows};archive=out/'complete-custody.tar.xz'
  with tarfile.open(archive,'x:xz',preset=3)as tar:
   i=tarfile.TarInfo('custody-index.json');i.size=len(index_raw);i.mode=0o644;i.mtime=0;tar.addfile(i,io.BytesIO(index_raw))
   for h in sorted(objects):
    o=objects[h];row=by_path[o['exemplar']];b,_=read(o['exemplar'],{k:row[k]for k in('bytes','sha256','mode')},row['physical']);i=tarfile.TarInfo(o['path']);i.size=len(b);i.mode=0o644;i.mtime=0;tar.addfile(i,io.BytesIO(b))
  archive.chmod(0o644);archive_pin=file_pin(archive)
  with tarfile.open(archive,'r:xz')as tar:
   ms=tar.getmembers();need(len(ms)==len(objects)+1 and ms[0].name=='custody-index.json'and ms[0].isfile()and tar.extractfile(ms[0]).read()==index_raw,'whole archive index')
   for m,h in zip(ms[1:],sorted(objects)):
    o=objects[h];need(m.isfile()and m.name==o['path']and m.mode==0o644 and pin(tar.extractfile(m).read())=={k:o[k]for k in('bytes','sha256')},'entire archived object readback')
  for row in rows:read(row['path'],{k:row[k]for k in('bytes','sha256','mode')},row['physical'])
  need(walk_original()==(original_tree,original_dirs),'complete original tree unchanged after every archive readback');need(file_pin(archive)==archive_pin,'archive unchanged after readback')
  report.update(status='PASS_ALL_ORIGINAL776_RAW_FRAMES_AND_ALL_BOUND_INPUT_CUSTODY',archive=archive_pin,archive_members=len(objects)+1,pure_replay=got,all_original_input_and_output_bytes_and_modes_unchanged=True,all_original_physical_identities_unchanged=True,full_archive_member_readback=True,full_original_output_tree_population_unchanged=True,full_raw_frame_and_bound_input_archive_complete_on_original_host=True,github_full_archive_transfer_pending=True,elapsed_seconds=time.monotonic()-started)
 except BaseException:PURE_ACTIVE=False;report.update(status='FAIL_CAPTURE_ONLY_ORIGINAL_A6CE_RESULT_UNCHANGED',error=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
 finally:save(out/'report.json',report);print(json.dumps({k:v for k,v in report.items()if k!='pure_replay'},sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
