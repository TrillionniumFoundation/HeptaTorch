import ast,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;P=ROOT/'prepared';O=ROOT/'original/v2/materialization'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
bundle_raw=(P/'COMPLETE_CONTROL_BUNDLE.json').read_bytes();bundle=json.loads(bundle_raw)
fixed=dict(root=bundle['root'],bundle=pin(bundle_raw),files={r['name']:{k:r[k]for k in ('bytes','sha256','git_blob')}for r in bundle['files']})
original=(O/'code.py').read_bytes();current=original;steps=[]
def edit(label,a,b):
 global current
 a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
 assert current.count(a)==1,label
 at=current.index(a);after=current[:at]+b+current[at+len(a):]
 steps.append(dict(label=label,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(current),output=pin(after)));current=after
edit('complete-file-count','Install exactly six frozen original65 controls and parse complete syntax.','Install exactly eight frozen smallint original65 controls and parse complete syntax.')
old_fixed=next(n for n in ast.parse(current).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FIXED'for t in n.targets))
lines=current.splitlines(keepends=True);raw=b''.join(lines[old_fixed.lineno-1:old_fixed.end_lineno])
edit('all-eight-fixed-inputs',raw,b'FIXED=json.loads('+repr(json.dumps(fixed,sort_keys=True,separators=(',',':'))).encode()+b')\n')
edit('eight-inputs','need(len(q["files"])==6,"all six")','need(len(q["files"])==8,"all eight")')
edit('eight-closed-inputs','need(set(files)==set(FIXED["files"]),"closed six files")','need(set(files)==set(FIXED["files"]),"closed eight files")')
edit('nine-source-edits','need(cur==old and len(inv["edits"])==13,"whole thirteen inverses")','need(cur==old and len(inv["edits"])==9,"whole nine inverses")')
edit('result-schema','schema="r54.c8fd.supervised65.control-materialization.v1"','schema="r54.smallint-classify.supervised65.control-materialization.v1"')
edit('result-status','status="PASS_EXACT_SIX_CONTROLS_SYNTAX_AND_WHOLE_INVERSES_ONLY"','status="PASS_EXACT_EIGHT_CONTROLS_SYNTAX_AND_WHOLE_INVERSES_ONLY"')
edit('result-inverse-count','whole_controller_inverse_steps=13','whole_controller_inverse_steps=9')
edit('complete-ten-file-output','"closed eight-file root"','"closed ten-file root"')
after=current
for e in reversed(steps):
 a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(current)==e['output']and current[at:at+len(b)]==b;current=current[:at]+a+current[at+len(b):];assert pin(current)==e['input']
assert current==original
ast.parse(after);compile(after,'smallint-installer','exec')
inv=dict(schema='r54.smallint-classify.installer-whole-source-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=steps,whole_forward_equal=True,whole_inverse_equal=True)
(P/'INSTALL.py').write_bytes(after);(P/'COMPLETE_INSTALLER_INVERSE.json').write_bytes(enc(inv))
oldlaunch_raw=(O/'launch.json').read_bytes();oldlaunch=json.loads(oldlaunch_raw);launch=dict(oldlaunch)
launch.update(args=['-I','-S','-B','-c',after.decode()],stdin=bundle_raw.decode(),idempotency_key='r54-smallint-classify-supervised65-controls-install-v1')
assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and 'cpu_quota_percent'not in launch
original_envelope={k:v for k,v in oldlaunch.items()if k not in('args','stdin','idempotency_key')};current_envelope={k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')};assert original_envelope==current_envelope
(P/'INSTALL_LAUNCH.json').write_bytes(enc(launch))
newlaunch_raw=enc(launch)
li=dict(schema='r54.smallint-classify.installer-launch-full-inverse.v1',before=dict(**pin(oldlaunch_raw),whole_utf8=oldlaunch_raw.decode()),after=dict(**pin(newlaunch_raw),whole_utf8=newlaunch_raw.decode()),edits=[dict(path=[k],before=oldlaunch[k],after=launch[k])for k in ('args','stdin','idempotency_key')],whole_text_inverse=dict(offset=0,before_side='before',after_side='after',input=pin(oldlaunch_raw),output=pin(newlaunch_raw)),whole_forward_equal=True,whole_inverse_equal=True,unchanged_envelope=original_envelope,original_JSON_whitespace_and_key_order_preserved=True)
(P/'COMPLETE_INSTALL_LAUNCH_INVERSE.json').write_bytes(enc(li))
assert after.count(b'root=ordinary(FIXED["root"])')==1
prefix=after.split(b'root=ordinary(FIXED["root"])',1)[0]
prefix+=b'print(json.dumps(dict(status="PASS_LOCAL_ORIGINAL_INSTALLER_PREFLIGHT_PREFIX_ONLY",files=len(files),python_files=len(syntax),controller_edits=len(inv["edits"]),native_executed=False,H_executed=False,filesystem_publication_executed=False),sort_keys=True))\n'
local=subprocess.run([sys.executable,'-I','-S','-B','-c',prefix.decode()],input=bundle_raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
report=dict(schema='r54.smallint-classify.installer-local-preflight.v1',original=pin(original),current=pin(after),complete_inverse_steps=len(steps),complete_original_launch_envelope_preserved=True,actual_exit_code=local.returncode,stdout=local.stdout.decode(),stderr=local.stderr.decode(),stdout_pin=pin(local.stdout),stderr_pin=pin(local.stderr),executed_prefix=pin(prefix),cut_before_first_directory_creation=True,filesystem_publication_executed=False,H_executed=False,native_executed=False)
(P/'LOCAL_INSTALLER_PREFLIGHT.json').write_bytes(enc(report));assert local.returncode==0 and not local.stderr
print(json.dumps(report,sort_keys=True))
