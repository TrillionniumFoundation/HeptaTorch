"""Local exact-input checks only; stop the real installer before its first write."""
import ast,base64,copy,hashlib,json,subprocess,sys,zlib
from pathlib import Path
P=Path('/tmp/heptatorch-page-stack-machine-prepared-v1')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def replay(v):
 old=v['before']['whole_utf8'].encode();new=v['after']['whole_utf8'].encode();value=old
 assert pin(old)=={k:v['before'][k]for k in('bytes','sha256')}and pin(new)=={k:v['after'][k]for k in('bytes','sha256')}
 for e in v['edits']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(value)==e['input']and value[at:at+len(a)]==a;value=value[:at]+b+value[at+len(a):];assert pin(value)==e['output']
 assert value==new
 for e in reversed(v['edits']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(value)==e['output']and value[at:at+len(b)]==b;value=value[:at]+a+value[at+len(b):];assert pin(value)==e['input']
 assert value==old
 return dict(before=pin(old),after=pin(new),edits=len(v['edits']),whole_forward=True,whole_inverse=True)
source=(P/'INSTALL.py').read_bytes();marker=b'root=ordinary(FIXED["root"]);need(not os.path.lexists(root)'
assert source.count(marker)==1
prefix=source[:source.index(marker)]
suffix=b'\nsignal.alarm(0)\nprint(json.dumps({"verified_files":len(files),"complete_AST":len(syntax),"machine_edits":len(adaptation["replacements"]),"H_executed":False,"installed":False},sort_keys=True))\n'
tree=ast.parse(source);fixed_node=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FIXED'for t in x.targets))
fixed=json.loads(ast.literal_eval(fixed_node.value.args[0]));fixed_line=source.splitlines(keepends=True)[fixed_node.lineno-1]
assert fixed['root']=='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-machine-readback-controls-v1'
assert not Path(fixed['root']).exists()
original_bundle=json.loads((P/'BUNDLE.json').read_bytes());original_transport=(P/'TRANSPORT.json').read_bytes();results=[]
def run(name,code,payload,accept,reason):
 p=subprocess.run([sys.executable,'-I','-S','-B','-c',(code+suffix).decode()],input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
 assert(p.returncode==0)is accept,(name,p.returncode,p.stderr.decode(errors='replace'))
 if reason is not None:assert reason.encode()in p.stderr,(name,p.stderr)
 results.append(dict(name=name,exit_code=p.returncode,expected_accept=accept,stderr=p.stderr.decode(),stdout=p.stdout.decode(),whole_code=pin(code+suffix),whole_stdin=pin(payload)))
run('entire_actual12_full78_and17_inverse_chain',prefix,original_transport,True,None)
def mutant(name,edit,reason,compressed_suffix=b''):
 q=copy.deepcopy(original_bundle);edit(q);files={r['name']:r['whole_utf8'].encode()for r in q['files']}
 for row in q['files']:
  b=files[row['name']];row.update(pin(b));row['git_blob']=git(b)
 q['total_bytes']=sum(map(len,files.values()));raw=enc(q);packed=zlib.compress(raw,9)+compressed_suffix
 t=enc(dict(schema='r54.page-stack.machine-installation.exact-zlib-transport.v1',compressed=pin(packed),decoded=pin(raw),base64=base64.b64encode(packed).decode()))
 f=copy.deepcopy(fixed);f.update(bundle=pin(raw),transport=pin(t),compressed=pin(packed),files={n:dict(**pin(b),git_blob=git(b))for n,b in files.items()})
 if 'REQUEST.ready.json'in files:f['machine_request']=pin(files['REQUEST.ready.json'])
 if 'LAUNCH.ready.json'in files:f['machine_launch']=pin(files['LAUNCH.ready.json'])
 line=('FIXED=json.loads('+repr(json.dumps(f,separators=(',',':')))+')\n').encode();code=prefix.replace(fixed_line,line,1)
 run(name,code,t,False,reason)
def update_file(q,name,fn):
 row=next(r for r in q['files']if r['name']==name);v=json.loads(row['whole_utf8']);fn(v);row['whole_utf8']=enc(v).decode()
def update_request_and_launch(q,fn):
 update_file(q,'REQUEST.ready.json',fn)
 raw=next(r['whole_utf8']for r in q['files']if r['name']=='REQUEST.ready.json')
 update_file(q,'LAUNCH.ready.json',lambda x:x.update(stdin=raw))
mutant('missing_exact_member',lambda q:q['files'].pop(),'all12 exact unexecuted controls')
mutant('duplicate_member',lambda q:q['files'].__setitem__(1,copy.deepcopy(q['files'][0])),'exact unique file')
mutant('wrong_native_not_relabelled',lambda q:update_request_and_launch(q,lambda x:x['native'].update(sha256='a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b')),'all14 original bounds and genuine source/native endpoint')
mutant('unbound_machine_request',lambda q:update_request_and_launch(q,lambda x:x.update(ready=False)),'all14 original bounds and genuine source/native endpoint')
mutant('changed600second_budget',lambda q:update_file(q,'LAUNCH.ready.json',lambda x:x.update(timeout_seconds=599)),'unchanged600s4GiB machine launch')
mutant('new_quota_rejected',lambda q:update_file(q,'LAUNCH.ready.json',lambda x:x.update(cpu_quota_percent=100)),'unchanged600s4GiB machine launch')
mutant('trailing_compressed_stream',lambda q:None,'one bounded complete zlib stream',b'trailing')
mutant('malformed_whole_inverse',lambda q:update_file(q,'WHOLE_TARGET_INVERSE.json',lambda x:x['edits'][0].update(offset=x['edits'][0]['offset']+1)),'complete inverse forward input')
inverses={n:replay(json.loads((P/n).read_bytes()))for n in('WHOLE_TARGET_INVERSE.json','REQUEST_WHOLE_INVERSE.json','LAUNCH_WHOLE_INVERSE.json','INSTALLER_WHOLE_INVERSE.json','ORIGINAL_INSTALLER_WHOLE_INVERSE.json','INSTALL_LAUNCH_WHOLE_INVERSE.json')}
assert not Path(fixed['root']).exists()
report=dict(schema='r54.page-stack.machine-preparation.local-complete-checks.v1',status='PASS_LOCAL_PREPARATION_ONLY',original12_complete_positive=1,bounded_rejections=8,installer_prefix=pin(prefix),installer_first_write_not_executed=True,tests=results,whole_inverses=inverses,actual65_metadata_fact=json.loads((P/'PREPARATION.json').read_bytes())['actual65_metadata_fact'],four_original_machine_blocks_unchanged=True,H_execution=None,full_machine_readback=None,native_execution=None,original24MiB_qualification=None)
(P/'LOCAL_CHECKS.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],positive=1,negative=8,report=pin(enc(report))),sort_keys=True))
