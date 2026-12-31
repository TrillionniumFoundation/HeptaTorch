"""Recover frozen inputs, replay complete derivations, and prepare same-head full CI.

This stage never compiles or executes a native HeptaTorch image. The enclosing
single job next runs the original source/toolchain4/fresh65/machine64/3043 stages.
"""
import argparse,ast,base64,gzip,hashlib,io,json,os,resource,signal,stat,subprocess,sys,tarfile,time,zlib
from pathlib import Path,PurePosixPath
EXPECTED_INPUTS={'bytes': 82717, 'sha256': '0f2d31aaf2cf86ebdcac980d8398afac559fb72f8ed1e38238c3e93bfc6fff4c'}
SEED='tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci_seed_v1'
ENDPOINT='current110_capacity_souget_physical_u8_bulk_io'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def unique(ps):
  d={}
  for k,v in ps:need(k not in d,'unique JSON field');d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def safe(root,name):
 p=PurePosixPath(name);need(p.parts and not p.is_absolute()and str(p)==name and all(x not in('','.','..')for x in p.parts)and '\\'not in name,'safe relative path')
 return root.joinpath(*p.parts)
def read(p,expected=None,gitsha=None):
 need(all(not x.is_symlink()for x in(p,*p.parents)),'ordinary input')
 with p.open('rb')as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),'regular input');b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size,'whole stable input read')
 if expected is not None:need(pin(b)=={k:expected[k]for k in('bytes','sha256')},'exact whole input '+str(p))
 if gitsha is not None:need(git(b)==gitsha,'exact Git input '+str(p))
 return b
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),'create-only output '+str(p))
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(read(p)==b,'whole output readback')
def run(out,name,argv,cwd):
 d=out/'processes'/name;d.mkdir(parents=True);before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic();timed=False
 with (d/'stdout.log').open('xb')as so,(d/'stderr.log').open('xb')as se,open('/dev/null','rb')as no:
  p=subprocess.Popen(argv,cwd=cwd,stdin=no,stdout=so,stderr=se,start_new_session=True)
  try:p.wait(timeout=120)
  except subprocess.TimeoutExpired:timed=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
 after=resource.getrusage(resource.RUSAGE_CHILDREN);stdout=read(d/'stdout.log');stderr=read(d/'stderr.log')
 r=dict(argv=argv,cwd=str(cwd),elapsed_seconds=time.monotonic()-start,observed_child_user_seconds=after.ru_utime-before.ru_utime,observed_child_system_seconds=after.ru_stime-before.ru_stime,exit_code=p.returncode,timed_out=timed,child_reaped=True,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr),outer_systemd_memory_max_bytes=2147483648,outer_systemd_wall_seconds=180,native_executed=False)
 put(d/'PROCESS.json',enc(r));need(p.returncode==0 and not timed,'actual bootstrap child '+name+' failed: '+stderr.decode(errors='replace'));return r
def restore_source(repo,out,doc):
 rows=doc['source_components'];need(len(rows)==16,'complete16 source capsule components');files={}
 for row in rows:
  raw=read(safe(repo,row['install_target']),row,row['git_blob_sha']);name=row['name'].split('/',1)[1];need(name not in files,'unique complete source component');files[name]=raw
 env=parse(files['CAPSULE.envelope.json']);manifest_raw=files['CAPSULE.MANIFEST.json'];m=parse(manifest_raw)
 need(pin(manifest_raw)==env['complete_manifest'],'whole original source manifest')
 pieces=[];offset=0
 for i,row in enumerate(env['parts']):
  raw=files[row['name']];need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and git(raw)==row['git_blob_sha'],'whole ordered source transport')
  part=parse(raw);data=base64.b64decode(part['data_base64'],validate=True)
  need(part['schema']=='heptatorch.complete-capsule-part.v1'and part['index']==i and part['offset']==offset and pin(data)==part['raw'],'complete contiguous compressed source');pieces.append(data);offset+=len(data)
 packed=b''.join(pieces);need(pin(packed)==env['compressed']==doc['source_capsule']['compressed'],'whole frozen gzip')
 dec=zlib.decompressobj(31);raw=dec.decompress(packed,env['decoded_tar']['bytes']+1);need(not dec.unconsumed_tail,'bounded source tar');raw+=dec.flush()
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==env['decoded_tar']==doc['source_capsule']['decoded_tar'],'one whole gzip CRC and EOF')
 content={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
  for member in archive:
   need(member.isfile()and not member.sparse and member.name not in content,'ordinary unique source member');content[member.name]=archive.extractfile(member).read();need(len(content[member.name])==member.size,'complete source member')
 need(content.pop('MANIFEST.json')==manifest_raw and set(content)=={x['member']for x in m['files']}and len(content)==env['unique_payloads']==107,'entire closed107 source payloads')
 need(m['files_count']==env['logical_files']==len(m['files'])==118,'all118 logical source files')
 observations=[]
 for row in m['files']:
  b=content[row['member']];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole source payload')
  target=safe(out/'v5-source',row['logical']);put(target,b,stat.S_IMODE(row['version_after']['mode'])&0o777)
  observations.append(dict(logical=row['logical'],**pin(b),git_blob_sha=git(b),original_recorded_version_before=row['version_before'],original_recorded_version_after=row['version_after']))
 need(pin(read(out/'v5-source/package/PROFILE.json'))==doc['source_profile'],'entire v5 source profile')
 report=dict(status='PASS_ALL118_FIXED_SOURCE_FILES',compressed=env['compressed'],decoded_tar=env['decoded_tar'],files=observations,original_recorded_versions_not_assigned_to_new_files=True,native_executed=False)
 put(out/'SOURCE_RESTORATION.json',enc(report));return report
def derive_controls(repo,out,doc):
 seed=repo/SEED;controls=out/'controllers';derivation=doc['actual_controller_derivation'];results=[];total=0
 for row in derivation['files']:
  inv=parse(read(seed/'actual-controls'/row['inverse'],row['inverse_pin']))
  before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode();need(pin(before)==row['before']and pin(after)==row['after'],'complete parent and candidate controllers')
  value=before
  for step in inv['steps']:
   a=step['old_utf8'].encode();b=step['new_utf8'].encode();at=step['offset'];need(type(at)is int and at>=0 and pin(value)==step['before']and value[at:at+len(a)]==a,'whole original control forward input')
   value=value[:at]+b+value[at+len(a):];need(pin(value)==step['after'],'whole original control forward output')
  need(value==after==read(seed/'actual-controls'/row['name'],row['after']),'actual entire derived controller')
  for step in reversed(inv['steps']):
   a=step['old_utf8'].encode();b=step['new_utf8'].encode();at=step['offset'];need(pin(value)==step['after']and value[at:at+len(b)]==b,'whole original control inverse input');value=value[:at]+a+value[at+len(b):];need(pin(value)==step['before'],'whole original control inverse output')
  need(value==before and len(inv['steps'])==row['edits'],'whole original derivation reverse')
  value=after;relocations=[]
  mappings=[
   ('/workspace/heptatorch-root-integer-classification-v2/canonical110',str(out/'canonical110')),
   ('/workspace/heptatorch-owner-bulk-formal-v3',str(seed)),
   ('/workspace/heptatorch-physical-cursor-u8-bulk-formal-v1',str(controls)),
   ('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1',str(out/'work')),
   ('/workspace/heptatorch-physical-cursor-u8-bulk-io-v1',str(repo/'tools/current_runtime/current110_physical_cursor_u8_bulk_io_candidate_v1')),
   ('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5/package',str(out/'v5-source/package')),
   ('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/native-build-v2',str(out/'historical-native-not-restored'))]
  if row['name']=='BIND_EXISTING_BULK_DIAGNOSTIC.py':
   mappings=[(('\nSOURCE=Path('+repr(a)+')'),('\nSOURCE=Path('+repr(b)+')'))if a=='/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5/package'else(a,b)for a,b in mappings]
  for old,new in mappings:
   a=old.encode();b=new.encode();count=value.count(a)
   for _ in range(count):
    prev=value;at=prev.index(a);value=prev[:at]+b+prev[at+len(a):];need(value[:at]+a+value[at+len(b):]==prev,'complete relocation inverse')
    relocations.append(dict(offset=at,before=pin(prev),after=pin(value),old_utf8=old,new_utf8=new))
  ast.parse(value);compile(value,row['name'],'exec');put(controls/row['name'],value)
  whole=enc(dict(before=dict(pin(after),whole_utf8=after.decode()),after=dict(pin(value),whole_utf8=value.decode()),steps=relocations,scope='exact filesystem relocation only; original historical diagnostic binder is retained but not executed'))
  put(controls/('CI_RELOCATION_'+row['name'].replace('.','_')+'.json'),whole);total+=len(inv['steps'])
  results.append(dict(name=row['name'],original_derivation_steps=len(inv['steps']),original=pin(after),relocated=pin(value),relocation_steps=len(relocations)))
 need(len(results)==7 and total==124,'all seven original controllers and124 complete edits')
 for name in ['CANONICAL_FUNCTION_INVERSE.json','SOUGET_COMPLETE_FUNCTION_INVERSE.json']:put(controls/'inputs'/name,read(seed/'actual-controls/inputs'/name))
 report=dict(status='PASS_ALL_SEVEN_COMPLETE_DERIVATIONS_AND_RELOCATIONS',controllers=results,original_forward_steps=total,original_reverse_steps=total,native_executed=False,historical_diagnostic_binding_executed=False);put(out/'CONTROL_DERIVATIONS.json',enc(report));return report
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--head',required=True);args=parser.parse_args()
 repo=args.repo.resolve();out=args.output.resolve();need(not out.exists(),'fresh unique CI bootstrap output');out.mkdir(parents=True);start=time.monotonic()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
 seed=repo/SEED;manifest=read(seed/'BOOTSTRAP_INPUTS.json',EXPECTED_INPUTS);doc=parse(manifest);need(doc['schema']=='heptatorch.bulk-io.same-job-bootstrap-inputs.v1','closed bootstrap input schema')
 head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip();need(head==args.head and len(head)==40,'same checked-out Git head')
 need(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',head+':'+SEED+'/BOOTSTRAP_INPUTS.json'],timeout=10)==manifest,'same-head complete manifest')
 need(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',head+':'+SEED+'/BOOTSTRAP.py'],timeout=10)==read(Path(__file__)),'same-head complete bootstrap controller')
 read_rows=[]
 for row in doc['files']:
  raw=read(safe(repo,row['install_target']),row,row['git_blob_sha']);committed=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',head+':'+row['install_target']],timeout=10)
  need(committed==raw,'whole same-head bootstrap input '+row['install_target']);read_rows.append(dict(path=row['install_target'],**pin(raw),git_blob_sha=git(raw),whole_same_head_blob_equal=True))
 put(out/'COMPLETE_FIXED_INPUT_READS.json',enc(dict(head=head,files=read_rows)))
 source=restore_source(repo,out,doc)
 originals=parse(read(seed/'original/INPUTS.json'));need(len(originals)==18,'all18 fixed formal parent inputs')
 old={}
 for row in originals:old[row['name']]=read(seed/'original'/(row['name']+'.txt'),row,row['git_sha'])
 frozen=parse(old['frozen']);need(len(frozen['original'])==23 and frozen['population']==3043 and frozen['batches']==24 and frozen['children']==48,'all original numerical population and inputs')
 for row in frozen['original'].values():read(safe(repo,row['path']),row)
 canonical_repo=out/'canonical-repository';profile=parse(old['profile'])
 for target,b in [('tools/current_runtime/current110.py',old['entry']),('runtime/current110/PROFILE.json',old['profile']),('runtime/current110/SOURCE_TRANSPLANT.json',old['transplant']),('runtime/current110/'+profile['builder']['path'],old['activebuilder'])]:put(safe(canonical_repo,target),b)
 sr=profile['stack_inspector'];put(safe(canonical_repo,'runtime/current110/'+sr['path']),read(safe(out/'v5-source/package',sr['path']),sr))
 for row in doc['r54_inputs']:
  logical='runtime/current110_r54/'+row['name'];put(safe(canonical_repo,logical),read(safe(repo,logical),row,row['git_blob_sha']))
 processes=[run(out,'restore-original-canonical110',[sys.executable,'-I','-S','-B',str(seed/'original/restorer.txt'),'--repository',str(canonical_repo),'--output',str(out/'canonical110')],repo)]
 control=derive_controls(repo,out,doc);controls=out/'controllers';work=out/'work';work.mkdir()
 processes.append(run(out,'prepare-complete-formal25',[sys.executable,'-I','-S','-B',str(controls/'PREPARE_FORMAL_BULK_IO.py')],repo))
 prepared_raw=read(work/'formal-combined/REPORT.json');prepared=parse(prepared_raw);need(prepared['status']=='PREPARED_NATIVE_UNBOUND'and len(prepared['files'])==25,'actual complete25 endpoint prepared')
 need(prepared['source_files']==110 and prepared['all64_imported_calls']==26588 and prepared['original3043_cases_per_client']==3043 and prepared['batches_per_client']==24 and prepared['processes_per_client']==48 and prepared['worker_seconds']==1200 and prepared['outer_seconds']==1300,'unchanged full qualification population and limits')
 package=work/'formal-combined/package'
 processes.append(run(out,'finalize-complete-checker',[sys.executable,'-I','-S','-B',str(controls/'FINALIZE_FORMAL_BULK_IO.py'),'--prepared',str(work/'formal-combined'),'--originals',str(seed/'original'),'--template',str(controls/'CHECK_FORMAL_BULK_IO.template.py')],repo))
 for n in ['entry','supervisor']:
  generated=package/'tools/current_runtime'/(ENDPOINT+(''if n=='entry'else'_supervised65')+'.py')
  need(read(generated)==read(seed/'expected'/(n+'.py')),'independently fixed complete '+n+' controller')
 expected_workflow=read(seed/'EXPECTED_FORMAL_WORKFLOW.json')
 need(read(package/'.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml')==expected_workflow,'entire independently fixed formal workflow and strict supervisor pin')
 installed=[]
 for row in prepared['files']:
  raw=read(safe(package,row['path']),row,row['git_sha']);target=safe(repo,row['path']);need(read(target)==raw,'precommitted entire generated formal member '+row['path']);committed=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',head+':'+row['path']],timeout=10);need(committed==raw,'same-head generated formal member '+row['path']);installed.append(dict(path=row['path'],**pin(raw),git_blob_sha=git(raw),whole_same_head_blob_equal=True))
 checker='tests/'+ENDPOINT+'/CHECK_FORMAL.py';raw=read(safe(package,checker));need(read(safe(repo,checker))==raw,'precommitted entire regenerated checker');need(subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',head+':'+checker],timeout=10)==raw,'same-head regenerated checker');installed.append(dict(path=checker,**pin(raw),git_blob_sha=git(raw),whole_same_head_blob_equal=True))
 need(len(installed)==26,'complete25 endpoints plus complete checker')
 put(out/'ACTUAL_FORMAL_PREPARATION.json',prepared_raw)
 put(out/'ACTUAL_INSTALLED_FORMAL_FILES.json',enc(dict(head=head,files=installed,source_profile=doc['source_profile'],same_head=head,native_executed=False)))
 for row in doc['files']:read(safe(repo,row['install_target']),row,row['git_blob_sha'])
 need(subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()==head,'unchanged same head after preparation')
 report=dict(schema='heptatorch.bulk-io.same-job-bootstrap-result.v1',status='PASS_FROZEN_RECOVERY_COMPLETE_DERIVATION_AND_SAME_HEAD_FORMAL_READBACK',head=head,elapsed_seconds=time.monotonic()-start,complete_fixed_inputs=len(read_rows),complete_source_files=118,complete_formal_controllers=7,complete_controller_forward_and_reverse_steps=124,prepared_files=25,installed_files=26,actual_processes=processes,source_restoration=pin(read(out/'SOURCE_RESTORATION.json')),controller_derivations=pin(read(out/'CONTROL_DERIVATIONS.json')),preparation=pin(prepared_raw),original_local_prep_session26525_terminal='UNKNOWN',native_executed=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
 put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],head=head,elapsed_seconds=report['elapsed_seconds'],report=pin(enc(report))),sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as error:
  print(json.dumps(dict(status='FAIL_BOOTSTRAP',error_type=type(error).__name__,error=str(error)),sort_keys=True),file=sys.stderr);raise

