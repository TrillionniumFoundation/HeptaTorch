"""Run the real bounded installer prefix; stop before first directory creation."""
import ast,base64,copy,hashlib,json,subprocess,sys,time,zlib
from pathlib import Path
P=Path('/tmp/heptatorch-copy-phase64-machine-prepared-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 raw=(P/'INSTALL.py').read_bytes();transport=(P/'TRANSPORT.json').read_bytes();bundle=json.loads((P/'BUNDLE.json').read_bytes())
 fixed=ast.literal_eval(ast.parse(raw).body[3].value.args[0]) if False else None
 assign=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='FIXED'for t in n.targets));fixed=json.loads(ast.literal_eval(assign.value.args[0]));line=raw.splitlines(keepends=True)[assign.lineno-1]
 boundary=b'root=ordinary(FIXED["root"])';assert raw.count(boundary)==1;prefix=raw[:raw.index(boundary)]
 suffix=b'signal.alarm(0)\nprint(json.dumps({"status":"PASS_ALL_EXACT_INSTALLER_PREWRITE_PREDICATES","files":len(files),"python":len(syntax),"no_output_created":not os.path.lexists(FIXED["root"])},sort_keys=True))\n'
 def call(code,data):
  start=time.monotonic();p=subprocess.run([sys.executable,'-I','-S','-B','-c',(code+suffix).decode()],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={},timeout=35)
  return dict(exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode(),elapsed_seconds=time.monotonic()-start,source=pin(code+suffix),input=pin(data),resource=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=268435456))
 positive=call(prefix,transport);assert positive['exit_code']==0 and positive['stderr']=='' and json.loads(positive['stdout'])['files']==12
 negatives=[]
 def rebound(name,b,edit_fixed=None,packed_suffix=b''):
  fb=copy.deepcopy(fixed);br=enc(b);pk=zlib.compress(br,9)+packed_suffix;t=enc(dict(schema='r54.copy-phase64.machine-installation.exact-zlib-transport.v1',compressed=pin(pk),decoded=pin(br),base64=base64.b64encode(pk).decode()))
  fb.update(bundle=pin(br),compressed=pin(pk),transport=pin(t))
  if edit_fixed:edit_fixed(fb,b)
  code=prefix.replace(line,('FIXED=json.loads('+repr(json.dumps(fb,separators=(',',':')))+')\n').encode(),1)
  r=call(code,t);assert r['exit_code']!=0 and 'Traceback' in r['stderr'];negatives.append(dict(name=name,complete_rebound_fixture=b,report=r))
 b=copy.deepcopy(bundle);b['files'].pop();b['file_count']-=1;rebound('missing-exact-member',b)
 rebound('single-stream-trailing-byte',copy.deepcopy(bundle),packed_suffix=b'\0')
 b=copy.deepcopy(bundle);r=next(x for x in b['files']if x['name']=='CURRENT_MACHINE_READBACK.py');r['whole_utf8']=r['whole_utf8']+'\n# unapproved\n';rebound('full-controller-byte-mutation',b)
 b=copy.deepcopy(bundle);r=next(x for x in b['files']if x['name']=='WHOLE_TARGET_INVERSE.json');v=json.loads(r['whole_utf8']);v['edits'][0]['offset']+=1;rr=enc(v);r.update(whole_utf8=rr.decode(),**pin(rr),git_blob=git(rr));b['total_bytes']=sum(x['bytes']for x in b['files'])
 def own_pin(fb,b):
  r=next(x for x in b['files']if x['name']=='WHOLE_TARGET_INVERSE.json');fb['files'][r['name']]={k:r[k]for k in('bytes','sha256','git_blob')}
 rebound('rebound-whole-inverse-wrong-offset',b,own_pin)
 assert len(negatives)==4
 out=dict(schema='r54.copy-phase64.machine-installer.real-prefix-local.v1',status='PASS_ALL_ORIGINAL_PREWRITE_PREDICATES_AND4_COMPLETE_BOUNDARY_NEGATIVES',positive=positive,negatives=negatives,complete_production_installer=pin(raw),complete_transport=pin(transport),first_mutation_boundary=boundary.decode(),production_files_written=False,H_execution=False,machine_execution=False)
 (P/'LOCAL_INSTALLER_PREFIX_CHECK.json').write_bytes(enc(out));print(json.dumps(dict(status=out['status'],positive_seconds=positive['elapsed_seconds'],negative_count=len(negatives),report=pin(enc(out))),sort_keys=True))
if __name__=='__main__':main()
