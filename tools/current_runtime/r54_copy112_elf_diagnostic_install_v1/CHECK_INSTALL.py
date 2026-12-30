from pathlib import Path
import ast,copy,hashlib,json,os,subprocess,tempfile
B=Path(__file__).resolve().parent;P=B/'prepared'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
raw=(P/'INSTALL.py').read_bytes();fixed=json.loads((P/'FIXED.json').read_bytes());bundle=json.loads((P/'INSTALL_BUNDLE.json').read_bytes());launch=json.loads((P/'INSTALL_LAUNCH.json').read_bytes())
assert launch['args']==['-I','-S','-B','-c',raw.decode()] and launch['stdin'].encode()==(P/'INSTALL_BUNDLE.json').read_bytes()
assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==536870912 and launch['nice']==19 and launch['env']=={}
v=json.loads((P/'WHOLE_INSTALLER_INVERSE.json').read_bytes());value=v['before']['whole_utf8'].encode()
for e in v['edits']:
 a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(value)==e['input'] and value[at:at+len(a)]==a;value=value[:at]+b+value[at+len(a):];assert pin(value)==e['output']
assert value==raw
for e in reversed(v['edits']):
 a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(value)==e['output'] and value[at:at+len(b)]==b;value=value[:at]+a+value[at+len(b):];assert pin(value)==e['input']
assert value==(B/'original/INSTALL.py').read_bytes()
fixedline=next(x for x in raw.decode().splitlines(keepends=True)if x.startswith('FIXED='))
def snapshot(path):
 if not os.path.lexists(path):return None
 if path.is_symlink():return {'symlink':os.readlink(path)}
 if path.is_file():return {'file':pin(path.read_bytes())}
 return {p.relative_to(path).as_posix():({'symlink':os.readlink(p)} if p.is_symlink() else {'dir':True} if p.is_dir() else {'file':pin(p.read_bytes())})for p in sorted(path.rglob('*'))}
results=[]
with tempfile.TemporaryDirectory(prefix='copy112-elf-install-local-')as tmp:
 base=Path(tmp)
 def run(name,mutate=None,expected=None,setup=None,bind_bundle=True):
  target=base/name/'controls';target.parent.mkdir()
  f=copy.deepcopy(fixed);q=copy.deepcopy(bundle);f['root']=str(target)
  for row in q['files']:row['path']=str(target/row['name'])
  el=json.loads(q['execution_launch_whole_utf8']);el['args'][-1]=str(target/'DIAGNOSE_COMPLETE128.py');el['cwd']=str(target.parent);q['execution_launch_whole_utf8']=enc(el).decode();f['execution_launch']=pin(enc(el))
  if setup:setup(target)
  if mutate:mutate(q,f)
  qb=enc(q)
  if bind_bundle:f['bundle']=pin(qb)
  code=raw.decode().replace(fixedline,'FIXED=json.loads('+repr(json.dumps(f,sort_keys=True,separators=(',',':')))+')\n',1)
  assert code.replace(next(x for x in code.splitlines(keepends=True)if x.startswith('FIXED=')),fixedline,1)==raw.decode()
  before=snapshot(target)
  r=subprocess.run(['/usr/bin/python3','-I','-S','-B','-c',code],input=qb,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=target.parent,env={},timeout=35)
  after=snapshot(target)
  if expected is None:
   assert r.returncode==0,(name,r.stderr.decode());report=json.loads((target/'MATERIALIZATION_REPORT.json').read_bytes());assert report['status']=='PASS_EXACT_TWO_CONTROLS_AND_ONE_SYNTAX_ONLY'
   assert set(after)=={'DIAGNOSE_COMPLETE128.py','REQUEST.json','ORIGINAL_BUNDLE.json','MATERIALIZATION_REPORT.json'}
   for row in q['files']:
    p=target/row['name'];assert p.read_bytes()==row['whole_utf8'].encode() and p.stat().st_mode&0o777==0o400
   assert all(report[k]is False for k in ('compiler_executed','linker_executed','native_executed','source_binding_executed','diagnostic_executed'))
  else:
   assert r.returncode!=0 and expected in r.stderr.decode(),(name,r.returncode,r.stderr.decode());assert before==after,(name,before,after)
  results.append(dict(name=name,returncode=r.returncode,expected_error=expected,stdout_whole_utf8=r.stdout.decode(),stderr_whole_utf8=r.stderr.decode(),before=before,after=after,controller_fixture_pin=pin(code.encode()),bundle_fixture_pin=pin(qb),only_fixed_input_bindings_mapped=True,production_helpers_and_main_body_unchanged=True))
 run('positive')
 run('transport_pin',expected='entire frozen bundle',bind_bundle=False)
 run('unknown_bundle_key',lambda q,f:q.update(extra=1),'exact two-file unexecuted bundle')
 run('wrong_scope_flag',lambda q,f:q.update(diagnostic_executed=True),'exact two-file unexecuted bundle')
 run('missing_file',lambda q,f:q['files'].pop(),'exact two-file unexecuted bundle')
 run('duplicate_file',lambda q,f:q['files'].__setitem__(1,copy.deepcopy(q['files'][0])),'exact unique file')
 run('unknown_file',lambda q,f:q['files'][0].update(name='../escape'),'exact unique file')
 run('wrong_payload_sha',lambda q,f:q['files'][0].update(sha256='0'*64),'whole file pin')
 run('wrong_payload_git',lambda q,f:q['files'][0].update(git_blob='0'*40),'exact Git blob identity')
 run('wrong_payload_path',lambda q,f:q['files'][0].update(path=q['files'][0]['path']+'.else'),'fixed complete path')
 run('wrong_execution_pin',lambda q,f:q.update(execution_launch_whole_utf8=q['execution_launch_whole_utf8']+' '),'entire unchanged execution launch')
 def alter_launch(q,f,key,value):
  x=json.loads(q['execution_launch_whole_utf8']);x[key]=value;q['execution_launch_whole_utf8']=enc(x).decode();f['execution_launch']=pin(enc(x))
 run('execution_path',lambda q,f:alter_launch(q,f,'args',['-I','-S','-B','/bad.py']),'exact unchanged diagnosis request and executable path')
 run('execution_stdin',lambda q,f:alter_launch(q,f,'stdin','{}'),'exact unchanged diagnosis request and executable path')
 run('execution_budget',lambda q,f:alter_launch(q,f,'memory_max_bytes',536870913),'unchanged readonly diagnosis outer budget and environment')
 run('execution_env',lambda q,f:alter_launch(q,f,'env',{'PATH':'/tmp'}),'unchanged readonly diagnosis outer budget and environment')
 def alter_payload(q,f,name,transform):
  row=next(x for x in q['files']if x['name']==name);b=transform(row['whole_utf8'].encode());row.update(whole_utf8=b.decode(),**pin(b),git_blob=blob(b));f['files'][name]=dict(pin(b),git_blob=blob(b))
 run('invalid_python',lambda q,f:alter_payload(q,f,'DIAGNOSE_COMPLETE128.py',lambda b:b'!'+b[1:]),'SyntaxError')
 run('existing_directory',expected='fresh create-only root',setup=lambda p:p.mkdir())
 run('existing_regular_file',expected='fresh create-only root',setup=lambda p:p.write_bytes(b'preserve-me'))
 run('symlink_root',expected='ordinary absolute path',setup=lambda p:p.symlink_to('/tmp'))
 def ancestor_link(p):
  p.parent.rmdir();safe=base/'real-parent';safe.mkdir(exist_ok=True);p.parent.symlink_to(safe,target_is_directory=True)
 run('symlink_parent',expected='ordinary absolute path',setup=ancestor_link)
report=dict(schema='r54.copy112.complete128.installer.local-check.v1',status='PASS_COMPLETE_MAIN_ONE_POSITIVE_NINETEEN_REFUSALS',production_controller=pin(raw),production_launch=pin((P/'INSTALL_LAUNCH.json').read_bytes()),whole_edits_replayed_forward_and_reverse=len(v['edits']),preserved_helpers=v['preserved_complete_helpers'],cases=results,local_only=True,actual_remote_installation=None,compiler_executed=False,linker_executed=False,native_executed=False,diagnostic_executed=False)
assert len(results)==20
(P/'LOCAL_INSTALL_CHECK.json').write_bytes(enc(report))
print(json.dumps({k:v for k,v in report.items()if k not in ('cases','preserved_helpers')},sort_keys=True))
