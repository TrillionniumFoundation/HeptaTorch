import ast,copy,hashlib,json,os,pathlib,stat,subprocess,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load_helpers():
 raw=(ROOT/'RUN_BIND_REFERENCES.py').read_bytes();tree=ast.parse(raw)
 keep=[]
 for node in tree.body:
  if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef)):keep.append(node)
  elif isinstance(node,ast.Assign) and all(isinstance(t,ast.Name) and t.id in ('FACTORY_PIN','OUTPUT_ROOT','DERIVED_OUTPUTS','OUTPUTS') for t in node.targets):keep.append(node)
 ns={'__name__':'actual_runner_helpers'};exec(compile(ast.Module(body=keep,type_ignores=[]),'whole-runner-functions','exec'),ns)
 return raw,ns
def run_audit_child(base):
 _,ns=load_helpers();out=pathlib.Path(base)/'published';ns.update(out=out,phase='derive',reads=[])
 records=[]
 def reject(name,call):
  try:call()
  except (ValueError,OSError) as e:records.append(dict(name=name,expected='reject',exception=type(e).__name__,message=str(e)))
  else:raise AssertionError(name+' did not reject')
 sys.addaudithook(ns['audit'])
 reject('actual write during derive',lambda:(pathlib.Path(base)/'outside').open('xb'))
 reject('actual process launch',lambda:subprocess.Popen([sys.executable,'-c','raise SystemExit(0)']))
 ns['phase']='publish';out.mkdir(mode=0o700)
 reject('actual write outside output',lambda:(pathlib.Path(base)/'outside').open('xb'))
 reject('actual traversal outside output',lambda:(out/'..'/'outside').open('xb'))
 reject('unknown publication name',lambda:ns['put']('UNKNOWN.json',b'{}'))
 reject('traversal publication name',lambda:ns['put']('../REPORT.json',b'{}'))
 row=ns['put']('REPORT.json',b'{"complete":true}\n')
 assert (out/'REPORT.json').read_bytes()==b'{"complete":true}\n'
 records.append(dict(name='real create-only complete publication and readback',expected='accept',row=row))
 reject('actual duplicate publication',lambda:ns['put']('REPORT.json',b'{}'))
 print(enc(dict(records=records,child_created=False,network_used=False,real_audit_hook=True)).decode(),end='')
if len(sys.argv)==3 and sys.argv[1]=='--audit-child':run_audit_child(sys.argv[2]);raise SystemExit(0)
raw,ns=load_helpers();records=[];ns['reads']=[]
def positive(name,call):
 result=call();records.append(dict(name=name,expected='accept',result=result))
def negative(name,call):
 try:call()
 except (ValueError,OSError) as e:records.append(dict(name=name,expected='reject',exception=type(e).__name__,message=str(e)))
 else:raise AssertionError(name+' did not reject')
with tempfile.TemporaryDirectory(prefix='smallint-genuine-binder-') as temporary:
 base=pathlib.Path(temporary);p=base/'whole.bin';data=b'full\x00bytes\n'+bytes(range(256));p.write_bytes(data)
 row=dict(path=str(p),**pin(data))
 def actual_whole():
  assert ns['read'](row)==data
  assert ns['reads'][-1]['before']==ns['reads'][-1]['after'] and len(ns['reads'][-1]['before'])==9
  return ns['reads'][-1]
 positive('actual entire bytes and nine-field physical identity',actual_whole)
 negative('wrong whole SHA',lambda:ns['read'](dict(row,sha256='0'*64)))
 negative('wrong whole bytes',lambda:ns['read'](dict(row,bytes=row['bytes']-1)))
 negative('extra descriptor field',lambda:ns['read'](dict(row,ignored=True)))
 negative('missing descriptor field',lambda:ns['read']({k:v for k,v in row.items() if k!='sha256'}))
 link=base/'symlink';link.symlink_to(p)
 negative('actual symlink',lambda:ns['read'](dict(row,path=str(link))))
 hard=base/'hardlink';os.link(p,hard)
 negative('actual multiple-link input',lambda:ns['read'](row));hard.unlink()
 directory=base/'directory';directory.mkdir()
 negative('actual nonregular input',lambda:ns['read'](dict(row,path=str(directory),bytes=directory.stat().st_size)))
 original=ns['identity'];calls=[0]
 def changing(path):
  value=original(path);calls[0]+=1
  if calls[0]==2:value['ctime_ns']+=1
  return value
 ns['identity']=changing
 negative('changed final physical identity',lambda:ns['read'](row));ns['identity']=original
 ns.update(out=base/'other-output',phase='derive')
 for event,args in [('socket.connect',(None,('127.0.0.1',1))),('import',('torch',)),('os.rename',(str(p),str(base/'q'))),('os.symlink',(str(p),str(base/'q')))]:
  negative('audit rejects '+event,lambda event=event,args=args:ns['audit'](event,args))
 result=subprocess.run([sys.executable,'-I','-B',str(pathlib.Path(__file__).resolve()),'--audit-child',str(base)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
 assert result.returncode==0 and result.stderr==b'',result.stderr
 child=json.loads(result.stdout);records+=child['records']
 report=dict(status='PASS_LOCAL_REAL_FILE_AND_AUDIT_BOUNDARIES_ONLY',runner=pin(raw),checker=pin(pathlib.Path(__file__).read_bytes()),
             positive=sum(r['expected']=='accept' for r in records),negative=sum(r['expected']=='reject' for r in records),records=records,
             actual_local_audit_process=dict(exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),whole_stdout_utf8=result.stdout.decode()),
             whole_remote_derive_executed=False,H_executed=False,Torch_executed=False,native_executed=False,reference_qualification=None,native_qualification=None)
 target=ROOT/'LOCAL_RUNNER_CHECK_REPORT.json'
 with target.open('xb') as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],positive=report['positive'],negative=report['negative'],report=pin(enc(report))),sort_keys=True))
