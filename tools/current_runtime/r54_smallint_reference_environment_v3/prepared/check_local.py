"""Local source/fixture checks only: no downloads, installation, Torch or H."""
import ast,base64,copy,csv,hashlib,io,json,os,pathlib,stat,struct,tempfile,types,urllib.request,warnings,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
raw=(ROOT/'FRESH_REFERENCE_ENVIRONMENT.py').read_bytes();tree=ast.parse(raw)
nodes=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)) or
       isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FIXED' for t in n.targets)]
N={'__name__':'local_source_helpers'}
exec(compile(ast.Module(body=nodes,type_ignores=[]),'actual-controller-definitions','exec'),N)
pin,enc=N['pin'],N['enc'];F=N['FIXED'];results=[]
def yes(name,call):
 value=call();results.append(dict(name=name,expected='accepted',result=value));return value
def no(name,call):
 try:call()
 except(AssertionError,ValueError,KeyError,StopIteration,FileExistsError,FileNotFoundError,OSError,zipfile.BadZipFile) as e:
  results.append(dict(name=name,expected='rejected',exception=type(e).__name__,message=str(e)))
 else:raise AssertionError('unexpected acceptance: '+name)
D=json.loads((ROOT/'ORIGINAL_DOWNLOADS.json').read_bytes());Q=json.loads((ROOT/'ORIGINAL_ENVIRONMENT_REQUEST.json').read_bytes())
yes('all11 exact historical dependency rows',lambda:N['verify_declared_wheels'](F['wheels'],D,Q))
for key,value in [('url','https://example.invalid/other.whl'),('bytes',1),('sha256','0'*64),('version','latest'),('filename','../escape.whl')]:
 rows=copy.deepcopy(F['wheels']);rows[0][key]=value
 no('changed fixed wheel '+key,lambda r=rows:N['verify_declared_wheels'](r,D,Q))
rows=copy.deepcopy(F['wheels']);rows.append(rows[0]);no('extra dependency',lambda:N['verify_declared_wheels'](rows,D,Q))
rows=copy.deepcopy(F['wheels']);rows[0]['override']=True;no('extra wheel field',lambda:N['verify_declared_wheels'](rows,D,Q))
payload=b'complete\x00\xff'*5000
def stream_ok():
 out=io.BytesIO();v=N['exact_stream'](io.BytesIO(payload),out,pin(payload));assert out.getvalue()==payload;return v
yes('entire exact byte stream',stream_ok)
for name,data in [('short',payload[:-1]),('long',payload+b'x'),('wrong SHA',b'x'+payload[1:])]:
 no('stream '+name,lambda b=data:N['exact_stream'](io.BytesIO(b),io.BytesIO(),pin(payload)))
no('changed HTTPS redirect',lambda:N['ExactRedirects']().redirect_request(urllib.request.Request(F['wheels'][0]['url']),None,302,'Found',{},'https://example.invalid/other.whl'))
def pip():
 return dict(version='1',pip_version=F['pip_version'],install=[dict(metadata=dict(name=r['name'],version=r['version']),requested=True,is_direct=True,
  download_info=dict(url=r['url'],archive_info=dict(hashes=dict(sha256=r['sha256'])))) for r in F['wheels']])
yes('eleven original URLs in report predicate fixture',lambda:dict(count=len(N['verify_fresh_pip_report'](enc(pip()),F['wheels'])['install']),fixture_only=True))
for name,mutate in [
 ('file URL',lambda p:p['install'][0]['download_info'].__setitem__('url','file:///old/torch.whl')),
 ('changed SHA',lambda p:p['install'][0]['download_info']['archive_info']['hashes'].__setitem__('sha256','0'*64)),
 ('wrong version',lambda p:p['install'][0]['metadata'].__setitem__('version','other')),
 ('not requested',lambda p:p['install'][0].__setitem__('requested',False)),
 ('not direct',lambda p:p['install'][0].__setitem__('is_direct',False)),
 ('missing dependency',lambda p:p['install'].pop()),
 ('duplicate',lambda p:p['install'].append(copy.deepcopy(p['install'][0]))),
 ('wrong pip',lambda p:p.__setitem__('pip_version','26.2'))]:
 value=pip();mutate(value);no('pip '+name,lambda p=value:N['verify_fresh_pip_report'](enc(p),F['wheels']))
with tempfile.TemporaryDirectory(prefix='full-fixtures-',dir=ROOT) as t:
 base=pathlib.Path(t);src=base/'source';src.mkdir();(src/'bin').mkdir();(src/'lib').mkdir()
 (src/'bin/python3.12').write_bytes(b'fixture executable');(src/'bin/python3.12').chmod(0o700)
 (src/'lib/runtime.py').write_bytes(b'# runtime\n');(src/'lib/runtime.py').chmod(0o600)
 (src/'bin/python3').symlink_to('python3.12');inv=N['walk_tree'](src,30,1024)
 def fullcopy():
  copied=N['copy_prefix'](src,base/'copied',inv)
  assert N['content_projection'](copied)==N['content_projection'](inv) and N['walk_tree'](src,30,1024)==inv
  return dict(original=inv,copied=copied,fixture_only=True)
 yes('complete prefix copy, modes and relative symlink',fullcopy)
 no('existing prefix',lambda:N['copy_prefix'](src,base/'copied',inv))
 no('entry bound',lambda:N['walk_tree'](src,2,1024));no('byte bound',lambda:N['walk_tree'](src,30,1))
 outside=base/'outside';outside.write_bytes(b'outside');link=src/'escape';link.symlink_to('../outside')
 no('outside relative symlink',lambda:N['walk_tree'](src,30,1024));link.unlink();link.symlink_to(str(outside))
 no('absolute symlink',lambda:N['walk_tree'](src,30,1024));link.unlink()
 os.link(src/'bin/python3.12',src/'hard');no('shared hardlink',lambda:N['walk_tree'](src,30,1024));(src/'hard').unlink()
 os.mkfifo(src/'fifo');no('FIFO before reading',lambda:N['walk_tree'](src,30,1024));(src/'fifo').unlink()
 inv=N['walk_tree'](src,30,1024);(src/'lib/runtime.py').write_bytes(b'changed')
 no('source changed after full census',lambda:N['copy_prefix'](src,base/'stale',inv))
 row=dict(path=str(outside),**pin(outside.read_bytes()));yes('whole stable fixed input',lambda:pin(N['input_bytes'](row)))
 no('fixed input digest',lambda:N['input_bytes'](dict(row,sha256='0'*64)))
 no('fixed input extra field',lambda:N['input_bytes'](dict(row,override=True)))
 def archive(name,items):
  p=base/name
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',UserWarning)
   with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_STORED) as z:
    for path,content,mode in items:
     i=zipfile.ZipInfo(path);i.create_system=3;i.external_attr=mode<<16;z.writestr(i,content)
  return p
 entries=[('pkg/',b'',stat.S_IFDIR|0o755),('pkg/a.py',b'payload-one',stat.S_IFREG|0o644),('pkg/b.py',b'payload-two',stat.S_IFREG|0o755)]
 good=archive('good.whl',entries);yes('all wheel member bytes modes CRC',lambda:N['zip_census'](good))
 for name,items in [('traversal',[('../escape',b'x',stat.S_IFREG|0o644)]),('absolute',[('/escape',b'x',stat.S_IFREG|0o644)]),
  ('backslash',[('pkg\\escape',b'x',stat.S_IFREG|0o644)]),('symlink',[('pkg/link',b'../escape',stat.S_IFLNK|0o777)]),
  ('duplicate',[entries[1],entries[1]]),('alias',[('pkg/',b'',stat.S_IFDIR|0o755),('pkg',b'x',stat.S_IFREG|0o644)]),
  ('directory payload',[('pkg/',b'x',stat.S_IFDIR|0o755)]),('directory mode',[('pkg',b'x',stat.S_IFDIR|0o755)])]:
  path=archive(name+'.whl',items);no('wheel '+name,lambda p=path:N['zip_census'](p))
 b=bytearray(good.read_bytes());b[b.index(b'payload-one')]^=1;p=base/'crc.whl';p.write_bytes(b)
 no('wheel CRC corruption',lambda:N['zip_census'](p))
 b=bytearray(good.read_bytes())
 for marker,offset in [(b'PK\x03\x04',6),(b'PK\x01\x02',8)]:
  k=b.index(marker)+offset;struct.pack_into('<H',b,k,struct.unpack_from('<H',b,k)[0]|1)
 p=base/'encrypted.whl';p.write_bytes(b);no('encrypted member',lambda:N['zip_census'](p))
 prefix=base/'record-prefix';site=prefix/'lib/python3.12/site-packages';site.mkdir(parents=True);di=site/'demo-1.dist-info';di.mkdir()
 wheel=dict(name='demo',version='1',url='https://files.pythonhosted.org/demo-1.whl',sha256='a'*64)
 contents={'demo.py':b'fixture\n','demo-1.dist-info/METADATA':b'Name: demo\nVersion: 1\n\n','demo-1.dist-info/INSTALLER':b'pip\n',
  'demo-1.dist-info/direct_url.json':enc(dict(url=wheel['url'],archive_info=dict(hashes=dict(sha256=wheel['sha256']))))}
 for name,data in contents.items():(site/name).write_bytes(data)
 rows=[[name,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode(),str(len(data))] for name,data in sorted(contents.items())]
 rows.append(['demo-1.dist-info/RECORD','',''])
 def set_record(v):
  stream=io.StringIO(newline='');csv.writer(stream).writerows(v);(di/'RECORD').write_bytes(stream.getvalue().encode())
 def check_record():return N['verify_installed_records'](prefix,site,N['distribution_metadata'](site),[wheel])
 set_record(rows);yes('complete local installed RECORD and empty self row',check_record)
 set_record(rows[:-1]);no('missing RECORD self',check_record)
 set_record([]);no('empty RECORD',check_record)
 set_record(rows+[rows[0]]);no('duplicate RECORD',check_record)
 altered=copy.deepcopy(rows);altered[0][1]='sha256='+'A'*43;set_record(altered);no('RECORD full SHA',check_record)
 altered=copy.deepcopy(rows);altered[0][2]='1';set_record(altered);no('RECORD exact size',check_record)
 altered=copy.deepcopy(rows);altered.append(['../../../../outside','','']);set_record(altered);no('RECORD outside prefix',check_record)
 set_record(rows);(di/'direct_url.json').write_bytes(enc(dict(url='file:///old',archive_info=dict(hashes=dict(sha256=wheel['sha256'])))))
 no('changed actual direct URL',check_record)
 N['out']=base/'evidence';N['out'].mkdir();N['allowed']=None;N['children']=[];N['network_phase']=None
 yes('whole compression roundtrip and u64',lambda:N['compressed_proof']('fixture.json.zlib',dict(integer=(1<<64)-1,values=[True,None,'完整'],fixture_only=True)))
 yes('confined mutation audit',lambda:N['audit']('open',(str(N['out']/'new'),'xb',os.O_CREAT|os.O_WRONLY)))
 for name,event,args in [('outside','open',(str(base/'outside-write'),'wb',os.O_CREAT|os.O_WRONLY)),
  ('parent traversal','open',(str(N['out']/'../outside-write'),'wb',os.O_CREAT|os.O_WRONLY)),
  ('child','subprocess.Popen',('x',['x'],str(N['out']),{})),('network','socket.connect',(None,('127.0.0.1',443))),
  ('Torch','import',('torch',)),('shell','os.system',('anything',)),('rename','os.rename',(str(N['out']/'in'),str(base/'out')))]:
  no('audit '+name,lambda e=event,a=args:N['audit'](e,a))
 (N['out']/'escape').symlink_to(base,target_is_directory=True)
 no('symlink mutation escape',lambda:N['audit']('open',(str(N['out']/'escape/outside'),'wb',os.O_WRONLY)))
 decl=dict(name='stdlib_smoke',argv=['fixture-python','-I','-S','-B'],cwd=str(N['out']),env={'LANG':'C.UTF-8'},timeout_seconds=120);N['allowed']=decl
 yes('exact child declaration fixture',lambda:N['audit']('subprocess.Popen',('fixture-python',decl['argv'],decl['cwd'],decl['env'])))
 assert N['children']==[decl]
 no('child environment changed',lambda:N['audit']('subprocess.Popen',('fixture-python',decl['argv'],decl['cwd'],{})))
q=json.loads((ROOT/'REQUEST.json').read_bytes());launch=json.loads((ROOT/'LAUNCH.json').read_bytes());real_sys=N['sys']
N['sys']=types.SimpleNamespace(orig_argv=[launch['executable']]+launch['args'],version_info=(3,12,16),flags=types.SimpleNamespace(isolated=1,no_site=1,dont_write_bytecode=1))
yes('whole request and argv fixture',lambda:dict(controller=N['checked_request'](enc(q))['controller'],mocked_platform_only=True))
for name,mutate in [('extra field',lambda x:x.__setitem__('override',True)),('destination',lambda x:x['fixed'].__setitem__('output','/tmp/other')),
 ('controller',lambda x:x.__setitem__('program',x['program']+'\n'))]:
 v=copy.deepcopy(q);mutate(v);no('request '+name,lambda x=v:N['checked_request'](enc(x)))
N['sys'].orig_argv[0]='/other/python';no('actual interpreter locator',lambda:N['checked_request'](enc(q)));N['sys']=real_sys
inv=json.loads((ROOT/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes());current=inv['original']['whole_utf8']
for s in inv['steps']:
 assert pin(current.encode())==s['before'];i=s['offset'];assert current[i:i+len(s['old'])]==s['old']
 current=current[:i]+s['new']+current[i+len(s['old']):];assert pin(current.encode())==s['after']
assert current.encode()==raw
for s in reversed(inv['steps']):
 i=s['offset'];assert current[i:i+len(s['new'])]==s['new'];current=current[:i]+s['old']+current[i+len(s['new']):]
assert current.encode()==(ROOT/'ORIGINAL_PREFIX_CONTROLLER.py').read_bytes()
report=dict(schema='r54.smallint-classify.fresh-reference-environment.local-fixtures.v1',status='PASS_LOCAL_COMPLETE_HELPERS_AND_BOUNDARY_FIXTURES_ONLY',
 controller=pin(raw),checker=pin(pathlib.Path(__file__).read_bytes()),source_inverse_steps=len(inv['steps']),preserved_original_helpers=7,
 positive=sum(x['expected']=='accepted' for x in results),negative=sum(x['expected']=='rejected' for x in results),cases=results,
 network_executed=False,subprocess_executed=False,H_executed=False,Torch_imported=False,complete_12567_actual_verification_executed=False,
 reference_qualification=None,native_qualification=None)
(ROOT/'LOCAL_FIXTURE_REPORT.json').write_bytes(enc(report))
print(json.dumps({k:report[k] for k in ('status','positive','negative','controller')},sort_keys=True))
