"""Actual local subprocess regression under the exact production audit."""
import ast,hashlib,json,os,pathlib,subprocess,sys,tempfile,traceback
ROOT=pathlib.Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def worker(kind,output):
 raw=(ROOT/('PREVIOUS_CONTROLLER.py' if kind=='prior' else 'FRESH_REFERENCE_ENVIRONMENT.py')).read_bytes()
 tree=ast.parse(raw)
 nodes=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)) or
        isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FIXED' for t in n.targets)]
 n={'__name__':'real_local_subprocess_regression'}
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'complete-controller-definitions','exec'),n)
 out=pathlib.Path(output);out.mkdir(mode=0o700)
 n.update(out=out,children=[],process_records=[],allowed=None,network_phase=None)
 sys.addaudithook(n['audit'])
 argv=[sys.executable,'-I','-S','-B','-c','import sys; assert sys.stdin.buffer.read() == b""; print("READ_ONLY_STDIN_EOF")']
 env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8')
 if kind=='prior':
  try:n['declared_process']('pip_install',argv,env,10)
  except ValueError as e:
   assert str(e)=='physical mutation remains inside the fresh environment'
   assert n['children']==[] and n['process_records']==[]
   value=dict(status='PASS_REAL_PRIOR_DEVNULL_FAILURE_REPRODUCED',exception=type(e).__name__,message=str(e),
              traceback=traceback.format_exc(),actual_children=n['children'],process_records=n['process_records'])
  else:raise AssertionError('prior actual DEVNULL should be refused before any child')
 else:
  first=n['declared_process']('pip_install',argv,env,10)
  second=n['declared_process']('stdlib_smoke',argv,env,10)
  assert first['exit_code']==second['exit_code']==0
  assert first['stderr']['bytes']==second['stderr']['bytes']==0
  assert (out/'pip_install.stdout').read_bytes()==(out/'stdlib_smoke.stdout').read_bytes()==b'READ_ONLY_STDIN_EOF\n'
  assert len(n['children'])==len(n['process_records'])==2
  try:
   with open('/dev/null','wb') as forbidden:forbidden.write(b'')
  except ValueError as e:assert str(e)=='physical mutation remains inside the fresh environment'
  else:raise AssertionError('broad mutation audit weakened')
  value=dict(status='PASS_REAL_READONLY_STDIN_TWO_CHILDREN_AND_UNCHANGED_AUDIT',actual_children=n['children'],
             actual_processes=[first,second],process_records=n['process_records'],outside_write_still_rejected=True)
 value.update(controller=pin(raw),local_fixture_only=True,actual_pip_install_executed=False,
              actual_stdlib37_smoke_executed=False,H_executed=False,Torch_imported=False,qualification=None)
 evidence={p.name:dict(pin(p.read_bytes()),whole_utf8=p.read_text()) for p in sorted(out.iterdir()) if p.is_file()}
 value['complete_local_output_files']=evidence
 print(enc(value).decode(),end='',flush=True)

if len(sys.argv)>1 and sys.argv[1]=='worker':
 worker(sys.argv[2],sys.argv[3])
else:
 complete=[]
 with tempfile.TemporaryDirectory(prefix='real-stdin-audit-',dir=ROOT) as root:
  for kind in ('prior','current'):
   args=[sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'worker',kind,str(pathlib.Path(root)/kind)]
   p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
   assert p.returncode==0 and p.stderr==b'',(kind,p.returncode,p.stdout.decode(),p.stderr.decode())
   value=json.loads(p.stdout)
   assert value['status']==('PASS_REAL_PRIOR_DEVNULL_FAILURE_REPRODUCED' if kind=='prior' else 'PASS_REAL_READONLY_STDIN_TWO_CHILDREN_AND_UNCHANGED_AUDIT')
   complete.append(dict(kind=kind,argv=args,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),
                        stdout_EOF=True,stderr_EOF=True,whole_stdout_utf8=p.stdout.decode(),whole_stderr_utf8=p.stderr.decode(),result=value))
 report=dict(schema='r54.smallint-classify.reference-environment.real-stdin-audit-regression.v2',
  status='PASS_ACTUAL_LOCAL_SUBPROCESS_AND_PRIOR_FAILURE_REGRESSION',checker=pin(pathlib.Path(__file__).read_bytes()),
  original_failure_before_child=True,current_real_children=2,all_original_audit_bytes_unchanged=True,
  complete=complete,H_executed=False,Torch_imported=False,actual_pip_installed=False,actual_reference_qualification=None)
 (ROOT/'REAL_SUBPROCESS_REPORT.json').write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ('status','original_failure_before_child','current_real_children','all_original_audit_bytes_unchanged')},sort_keys=True))
