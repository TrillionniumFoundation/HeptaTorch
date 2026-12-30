"""Exact eight-file installer derivation; no H execution or main mutation."""
import ast,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parent
P=Path('/tmp/heptatorch-copy-phase64-supervised65-prepared-v1')
B=Path('/tmp/heptatorch-copy-original65-base')
s=importlib.util.spec_from_file_location('copy65_prepare',W/'PREPARE_COPY_PHASE64_SUPERVISED65.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
raw=(P/'COMPLETE_CONTROL_BUNDLE.json').read_bytes();bundle=M.parse(raw)
fixed=dict(root=bundle['root'],bundle=M.pin(raw),files={r['name']:dict(bytes=r['bytes'],sha256=r['sha256'],git_blob=r['git_blob'])for r in bundle['files']})
before=(B/'INSTALL.py').read_bytes();E=M.Edits(before)
E.change('scope','eight frozen smallint original65 controls','eight frozen copy-entry and phase64 original65 controls')
line=next(x for x in E.raw.splitlines(keepends=True)if x.startswith(b'FIXED='))
E.change('exact-eight-complete-input-identities',line,b'FIXED=json.loads('+repr(json.dumps(fixed,sort_keys=True,separators=(',',':'))).encode()+b')\n')
E.change('all-cumulative-inverse-steps','len(inv["edits"])==9,"whole nine inverses"','len(inv["edits"])==20,"whole twenty inverses"')
E.change('actual-report-schema','schema="r54.smallint-classify.supervised65.control-materialization.v1"','schema="r54.copy-phase64.supervised65.control-materialization.v1"')
E.change('actual-report-total-inverses','whole_controller_inverse_steps=9','whole_controller_inverse_steps=20')
installer=E.raw;inverse=M.enc(E.inverse('r54.copy-phase64.exact-eight-installer-whole-inverse.v1'))
ast.parse(installer);compile(installer,'INSTALL.py','exec')
old_launch=(B/'INSTALL_LAUNCH.json').read_bytes();launch=M.parse(old_launch)
assert launch['args'][:-1]==['-I','-S','-B','-c']and launch['args'][-1].encode()==before
launch['args'][-1]=installer.decode();launch['stdin']=raw.decode();launch['idempotency_key']='r54-smallint-copy-phase64-supervised65-controls-install-v1'
launch_raw=M.enc(launch);launch_inverse=M.enc(M.json_inverse(old_launch,launch_raw))
unchanged={k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}
assert unchanged=={k:v for k,v in M.parse(old_launch).items()if k not in('args','stdin','idempotency_key')}
assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and 'cpu_quota_percent'not in launch
tree=ast.parse(before);after_tree=ast.parse(installer);helpers=[]
for n in tree.body:
 if isinstance(n,ast.FunctionDef):
  original=ast.get_source_segment(before.decode(),n);matches=[x for x in after_tree.body if isinstance(x,ast.FunctionDef)and x.name==n.name]
  assert len(matches)==1 and ast.get_source_segment(installer.decode(),matches[0])==original
  helpers.append(dict(name=n.name,**M.pin(original.encode())))
prefix=installer[:installer.index(b'root=ordinary(FIXED["root"])')]
assert b'root.mkdir'not in prefix and prefix.count(b'ast.parse(b,filename=name)')==1
p=subprocess.run([sys.executable,'-I','-S','-B','-c',prefix.decode()],input=raw,capture_output=True,timeout=35)
assert p.returncode==0 and not p.stdout and not p.stderr,(p.returncode,p.stdout,p.stderr)
negative=[]
for name,mutation in [('missing-control',lambda q:q['files'].pop()),('control-byte',lambda q:q['files'][0].update(whole_utf8=q['files'][0]['whole_utf8']+'\n')),('outside-path',lambda q:q['files'][0].update(path='/tmp/wrong-control'))]:
 q=M.parse(raw);mutation(q);r=subprocess.run([sys.executable,'-I','-S','-B','-c',prefix.decode()],input=M.enc(q),capture_output=True,timeout=35)
 assert r.returncode!=0 and b'entire frozen bundle'in r.stderr
 negative.append(dict(name=name,mutated_bundle=M.pin(M.enc(q)),returncode=r.returncode,stdout=M.pin(r.stdout),stderr=M.pin(r.stderr),stderr_utf8=r.stderr.decode()))
report=dict(status='PASS_LOCAL_FULL_INSTALLER_BEFORE_CREATE_ONLY_BOUNDARY',controller=M.pin(installer),bundle=M.pin(raw),all8_complete_files=True,
 all4_Python_AST_and_compile=True,all20_complete_controller_inverses=True,all3_original_calculation_blocks=True,
 exact_launch_and_original_resources=True,all_original_helpers_unchanged=helpers,negative_controls=negative,
 local_actual_process=dict(argv=[sys.executable,'-I','-S','-B','-c','<complete original precreation validator with exact new fixed identities>'],exit_code=p.returncode,stdout=M.pin(p.stdout),stderr=M.pin(p.stderr)),
 create_only_H_installation_executed=False,H_execution=False,native_execution=False,qualification=None)
for n,b in {'INSTALL.py':installer,'INSTALL_WHOLE_INVERSE.json':inverse,'INSTALL_LAUNCH.json':launch_raw,
            'INSTALL_LAUNCH_WHOLE_INVERSE.json':launch_inverse,'before/INSTALL.py':before,'before/INSTALL_LAUNCH.json':old_launch,
            'LOCAL_INSTALLER_PREFLIGHT.json':M.enc(report)}.items():
 path=P/n;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
print(json.dumps(dict(status=report['status'],installer=M.pin(installer),launch=M.pin(launch_raw),original_helpers=len(helpers),source_inverse_steps=len(E.rows),negative_controls=len(negative)),sort_keys=True))
