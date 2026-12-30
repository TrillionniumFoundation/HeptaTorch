"""Real local pip 26.3 managed-prefix regression; no H, network or Torch."""
import ast,base64,csv,hashlib,io,json,os,pathlib,shutil,stat,subprocess,sys,sysconfig,tempfile,traceback,zipfile
R=pathlib.Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def entry(p):
 b=pathlib.Path(p).read_bytes();return dict(path=str(p),**pin(b))
def load_controller(kind):
 raw=(R/('PREVIOUS_CONTROLLER.py' if kind=='prior' else 'FRESH_REFERENCE_ENVIRONMENT.py')).read_bytes()
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)) or
  isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FIXED' for t in n.targets)]
 n={'__name__':'local_real_pip_regression'};exec(compile(ast.Module(body=nodes,type_ignores=[]),'full-controller-definitions','exec'),n)
 return raw,n
def fixture_wheel(p):
 name='prefix_probe_v3-1.0';di=name+'.dist-info';data=name+'.data'
 payload={
  'prefix_probe_v3/__init__.py':b'VALUE = "isolated-prefix-fixture"\n',
  di+'/METADATA':b'Metadata-Version: 2.1\nName: prefix-probe-v3\nVersion: 1.0\n\n',
  di+'/WHEEL':b'Wheel-Version: 1.0\nGenerator: HeptaTorch-local-regression\nRoot-Is-Purelib: true\nTag: py3-none-any\n',
  data+'/scripts/prefix-probe-v3':b'#!python\nprint("prefix-fixture-script")\n',
  data+'/headers/prefix-probe-v3.h':b'#define PREFIX_PROBE_V3 1\n',
  data+'/data/prefix-probe-v3-data.txt':b'complete isolated prefix data\n'}
 rows=[[n,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b'=').decode(),str(len(b))] for n,b in sorted(payload.items())]
 rows.append([di+'/RECORD','','']);buf=io.StringIO(newline='');csv.writer(buf).writerows(rows);payload[di+'/RECORD']=buf.getvalue().encode()
 with zipfile.ZipFile(p,'x',compression=zipfile.ZIP_STORED) as z:
  for name,raw in sorted(payload.items()):
   zi=zipfile.ZipInfo(name);zi.create_system=3;zi.external_attr=(stat.S_IFREG|(0o755 if '/scripts/' in name else 0o644))<<16
   z.writestr(zi,raw)
 return payload
def copy_local_runtime(prefix):
 source=pathlib.Path(sys.base_prefix);stdlib=pathlib.Path(sysconfig.get_path('stdlib'))
 assert sys.version_info[:3]==(3,12,16) and source==pathlib.Path(sys.prefix)
 (prefix/'bin').mkdir(parents=True);(prefix/'lib').mkdir()
 shutil.copy2(pathlib.Path(sys.executable).resolve(),prefix/'bin/python3.12')
 for p in sorted((source/'lib').iterdir()):
  if p.name.startswith('lib') and '.so' in p.name:
   target=prefix/'lib'/p.name
   if p.is_symlink():
    link=os.readlink(p);assert not pathlib.PurePosixPath(link).is_absolute();target.symlink_to(link)
   elif p.is_file():shutil.copy2(p,target)
 shutil.copytree(stdlib,prefix/'lib/python3.12',ignore=shutil.ignore_patterns('site-packages','__pycache__'))
 source_site=stdlib/'site-packages';target_site=prefix/'lib/python3.12/site-packages';target_site.mkdir()
 shutil.copytree(source_site/'pip',target_site/'pip',ignore=shutil.ignore_patterns('__pycache__'))
 infos=list(source_site.glob('pip-*.dist-info'));assert len(infos)==1 and infos[0].name=='pip-26.3.dist-info'
 shutil.copytree(infos[0],target_site/infos[0].name,ignore=shutil.ignore_patterns('__pycache__'))
 marker=prefix/'lib/python3.12/EXTERNALLY-MANAGED'
 assert not marker.exists(),'local fixture expects absent source marker and never edits it'
 marker.write_bytes(b'[externally-managed]\nError=HeptaTorch isolated local managed-prefix regression marker.\n')
 originals=[pathlib.Path(sys.executable).resolve(),infos[0]/'METADATA',source_site/'pip/_internal/commands/install.py',
            source_site/'pip/_internal/locations/_sysconfig.py',source_site/'pip/_internal/locations/__init__.py']
 return originals,marker
def worker(kind,outname):
 raw,n=load_controller(kind);out=pathlib.Path(outname);out.mkdir(mode=0o700)
 prefix=out/'prefix';originals,marker=copy_local_runtime(prefix);before=[entry(p) for p in originals]
 marker_before=marker.read_bytes();site=prefix/'lib/python3.12/site-packages';py=prefix/'bin/python3.12'
 for name in ('home','tmp'): (out/name).mkdir()
 wheel=out/'prefix_probe_v3-1.0-py3-none-any.whl';payload=fixture_wheel(wheel)
 report_path=out/'fresh-pip-install.json'
 argv=[str(py),'-I','-B','-m','pip','--disable-pip-version-check','--no-input','--no-cache-dir','install',
       '--no-index','--no-deps','--no-compile','--only-binary=:all:','--progress-bar','off']
 if kind=='current':argv+=['--prefix',str(prefix)]
 argv+=['--report',str(report_path),wheel.as_uri()+'#sha256='+pin(wheel.read_bytes())['sha256']]
 env=dict(PATH=str(prefix/'bin')+':/usr/bin:/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',HOME=str(out/'home'),TMPDIR=str(out/'tmp'),
          PIP_CONFIG_FILE='/dev/null',PYTHONHASHSEED='0')
 n.update(out=out,children=[],process_records=[],allowed=None,network_phase=None)
 sys.addaudithook(n['audit'])
 if kind=='prior':
  try:n['declared_process']('pip_install',argv,env,30)
  except ValueError as e:
   assert str(e)=='original declared child exit zero and empty stderr: pip_install'
   assert len(n['children'])==len(n['process_records'])==1
   process=json.loads((out/'pip_install.PROCESS.json').read_bytes())
   assert process['exit_code']==1 and process['stdout']['bytes']==0 and process['child_wait_complete']
   assert b'externally-managed-environment' in (out/'pip_install.stderr').read_bytes()
   assert not report_path.exists() and not (site/'prefix_probe_v3').exists()
   value=dict(status='PASS_REAL_MANAGED_PREFIX_REJECTION_REPRODUCED',process=process,
              exception=type(e).__name__,message=str(e),actual_pip_failed_before_install=True)
  else:raise AssertionError('pip without a destination must reject the preserved managed marker')
 else:
  pip_process=n['declared_process']('pip_install',argv,env,30)
  pip_report=json.loads(report_path.read_bytes())
  assert pip_report['pip_version']=='26.3' and len(pip_report['install'])==1
  item=pip_report['install'][0];assert item['metadata']['name']=='prefix-probe-v3' and item['metadata']['version']=='1.0'
  assert item['requested'] is True and item['is_direct'] is True
  assert item['download_info']['archive_info']['hashes']['sha256']==pin(wheel.read_bytes())['sha256']
  probe=out/'probe.py'
  probe.write_bytes(b'''import importlib,json,pathlib,sys,sysconfig,pip
from pip._internal.locations import get_scheme
assert sys.flags.isolated and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16)
prefix=pathlib.Path(sys.argv[1]);assert sys.prefix==sys.base_prefix==str(prefix)
assert pip.__version__=="26.3"
scheme=get_scheme("prefix-probe-v3",isolated=True,prefix=str(prefix))
actual={k:getattr(scheme,k) for k in ("purelib","platlib","headers","scripts","data")}
assert actual["purelib"]==actual["platlib"]==str(prefix/"lib/python3.12/site-packages")
assert actual["scripts"]==str(prefix/"bin") and actual["data"]==str(prefix)
assert pathlib.Path(actual["headers"]).is_relative_to(prefix)
names=("unicodedata","_decimal","termios","_asyncio","_statistics","_lsprof","_posixshmem","_ssl","cmath","_queue","mmap","_multiprocessing","grp","_heapq","_pickle","_contextvars","_ctypes","_posixsubprocess","_datetime","array","select","_socket","_sha2","_random","_csv","binascii","_bisect","_lzma","_bz2","zlib","_struct","_json","_blake2","_hashlib","fcntl","math","_opcode")
for name in names:importlib.import_module(name)
assert len(names)==37 and "torch" not in sys.modules
import prefix_probe_v3
assert prefix_probe_v3.VALUE=="isolated-prefix-fixture"
print(json.dumps({"prefix":sys.prefix,"base_prefix":sys.base_prefix,"scheme":actual,"sysconfig_paths":sysconfig.get_paths(),"pip_version":pip.__version__,"stdlib37_imported":list(names),"fixture_module":prefix_probe_v3.__file__,"Torch_imported":False},sort_keys=True),flush=True)
''')
  smoke=n['declared_process']('stdlib_smoke',[str(py),'-I','-B',str(probe),str(prefix)],env,30)
  scheme_result=json.loads((out/'stdlib_smoke.stdout').read_bytes());scheme=scheme_result['scheme']
  expected=[site/'prefix_probe_v3/__init__.py',prefix/'bin/prefix-probe-v3',pathlib.Path(scheme['headers'])/'prefix-probe-v3.h',prefix/'prefix-probe-v3-data.txt']
  assert expected[0].read_bytes()==payload['prefix_probe_v3/__init__.py']
  assert expected[1].read_bytes()==b'#!'+str(py).encode()+b'\nprint("prefix-fixture-script")\n'
  assert expected[2].read_bytes()==payload['prefix_probe_v3-1.0.data/headers/prefix-probe-v3.h']
  assert expected[3].read_bytes()==payload['prefix_probe_v3-1.0.data/data/prefix-probe-v3-data.txt']
  metadata=n['distribution_metadata'](site)
  record=n['verify_installed_records'](prefix,site,metadata,[dict(name='prefix-probe-v3',version='1.0',
           url=wheel.as_uri(),sha256=pin(wheel.read_bytes())['sha256'])])
  assert {r['actual_path'] for r in record['prefix-probe-v3']['entries']} >= {str(p) for p in expected}
  assert len(n['children'])==len(n['process_records'])==2
  value=dict(status='PASS_REAL_EXPLICIT_PREFIX_INSTALL_AND_COMPLETE_SCHEME',pip_process=pip_process,probe_process=smoke,
             actual_pip_report=pip_report,actual_prefix_scheme=scheme_result,complete_installed_fixture_RECORD=record,
             exact_installed_targets=[entry(p) for p in expected],actual_fixture_wheel_installed=True,
             no_break_system_packages=True,source_marker_retained=True)
 assert marker.read_bytes()==marker_before
 assert [entry(p) for p in originals]==before
 try:
  with open('/dev/null','wb') as forbidden:forbidden.write(b'')
 except ValueError as e:assert str(e)=='physical mutation remains inside the fresh environment'
 else:raise AssertionError('production mutation audit was relaxed')
 files={p.name:dict(pin(p.read_bytes()),whole_utf8=p.read_text()) for p in sorted(out.iterdir()) if p.is_file() and p.suffix!='.whl'}
 value.update(controller=pin(raw),actual_children=n['children'],process_records=n['process_records'],
              marker=dict(pin(marker_before),whole_utf8=marker_before.decode(),unchanged_after=True),
              source_inputs_unchanged=before,complete_fixture_wheel=dict(pin(wheel.read_bytes()),hex=wheel.read_bytes().hex()),
              complete_local_output_files=files,broad_mutation_audit_unchanged=True,outside_write_still_rejected=True,
              H_executed=False,network_executed=False,Torch_installed=False,Torch_imported=False,
              original_production37_smoke_executed=False,actual_reference_qualification=None)
 print(enc(value).decode(),end='',flush=True)
if len(sys.argv)>1 and sys.argv[1]=='worker':worker(sys.argv[2],sys.argv[3])
else:
 complete=[]
 with tempfile.TemporaryDirectory(prefix='heptatorch-managed-prefix-v3-',dir='/tmp') as temporary:
  for kind in ('prior','current'):
   argv=[sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'worker',kind,str(pathlib.Path(temporary)/kind)]
   with open('/dev/null','rb') as stdin:
    p=subprocess.run(argv,stdin=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,check=False)
   if p.returncode!=0 or p.stderr!=b'':
    folder=pathlib.Path(temporary)/kind
    evidence={x.name:dict(pin(x.read_bytes()),whole_utf8=x.read_text()) for x in sorted(folder.iterdir()) if x.is_file() and x.suffix!='.whl'}
    failed=dict(status='FAIL_LOCAL_REAL_PREFIX_REGRESSION',kind=kind,checker=pin(pathlib.Path(__file__).read_bytes()),
                argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),whole_stdout_utf8=p.stdout.decode(),
                whole_stderr_utf8=p.stderr.decode(),actual_files=evidence,H_executed=False,qualification=None)
    (R/'LOCAL_PREFIX_FAILURE.json').write_bytes(enc(failed))
    raise AssertionError((kind,p.returncode,p.stdout.decode(),p.stderr.decode()))
   value=json.loads(p.stdout);complete.append(dict(kind=kind,argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),
        stdout_EOF=True,stderr_EOF=True,whole_stdout_utf8=p.stdout.decode(),whole_stderr_utf8=p.stderr.decode(),result=value))
 report=dict(schema='r54.smallint-classify.reference-environment.real-managed-prefix-regression.v3',
  status='PASS_REAL_PIP_MANAGED_MARKER_AND_EXPLICIT_PREFIX_REGRESSION',checker=pin(pathlib.Path(__file__).read_bytes()),
  complete=complete,prior_real_pip_children=1,current_real_pip_children=1,current_real_scheme_children=1,
  all_production_functions_unchanged=True,H_executed=False,network_executed=False,Torch_installed=False,
  complete12567_production_gate_executed=False,actual_reference_qualification=None)
 (R/'REAL_PREFIX_REPORT.json').write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ('status','prior_real_pip_children','current_real_pip_children','current_real_scheme_children')},sort_keys=True))
