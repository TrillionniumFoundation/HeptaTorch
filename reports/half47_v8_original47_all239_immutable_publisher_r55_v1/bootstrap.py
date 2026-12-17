import hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'true isolated publisher bootstrap')
raw=sys.stdin.buffer.read();plan=json.loads(raw);root=Path(plan['root']);root.mkdir(parents=True,exist_ok=False);source=root/'source';source.mkdir()
need(pin(sys.orig_argv[-1].encode())==plan['bootstrap'],'entire actual bootstrap source')
(root/'bootstrap.py').write_text(sys.orig_argv[-1]);(root/'request-inputs.json').write_bytes(raw)
for name,item in plan['sources'].items():
 need(Path(name).name==name and name not in ('','.','..'),'one canonical source name')
 b=item['content'].encode();need(pin(b)=={k:item[k] for k in ('bytes','sha256','blob')},'complete frozen source')
 target=source/name
 with target.open('xb') as f:f.write(b)
 target.chmod(0o644);need(target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==0o644,'entire source and exact mode')
need(len(plan['sources'])==8 and pin((source/'source-manifest.json').read_bytes())==plan['source_manifest'],'complete source8 and external manifest')
process=source/'original-gh-process.py';need(pin(process.read_bytes())==dict(bytes=9872,sha256='526436c84839698210ea0742a3614a533f89cd4e38b9d3fa7d39eb1faf6d9789',blob='5fa10bc59194115ca061e28276ec1e6fa6fd393a'),'exact original GH supervisor')
spec=importlib.util.spec_from_file_location('actual_half47_1559_immutable_supervisor',process);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
stages=[]
def execute(label,argv,timeout,inherit):
 directory=root/(label+'-authority');directory.mkdir()
 save(directory/'request.json',dict(argv=argv,cwd=str(source),timeout_seconds=timeout,inherit_environment=inherit,environment_values_not_read=True))
 inspect.signature(P.execute).bind(argv,directory,timeout,cwd=source,mirror_stdout=True,mirror_stderr=True,inherit_environment=inherit)
 r=P.execute(argv,directory,timeout,cwd=source,mirror_stdout=True,mirror_stderr=True,inherit_environment=inherit)
 need(r==json.loads((directory/'runner.json').read_bytes()) and r['argv']==argv and r['stdout_EOF'] and r['stderr_EOF'] and r['started'] and not r['forced_cleanup'] and not r.get('execution_error') and not r.get('timed_out') and not r.get('cleanup_errors') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and r['actual_environment_inherited']==inherit,'complete authoritative process terminal')
 for c in ('stdout','stderr'):
  b=(directory/('runner.'+c)).read_bytes();need(len(b)==r[c+'_bytes'] and hashlib.sha256(b).hexdigest()==r[c+'_sha256'],'entire process stream')
 stages.append(dict(label=label,receipt=r,receipt_pin=pin((directory/'runner.json').read_bytes())))
 need(r['exit_code']==0,'actual publication stage failed '+label)
try:
 execute('preflight',[sys.executable,'-I','-S','-B',str(source/'preflight.py'),plan['source_manifest']['sha256'],str(root/'source-preflight.json')],300,False)
 execute('immutable-publish',[sys.executable,'-I','-S','-B',str(source/'publish.py'),'--source-manifest-sha256',plan['source_manifest']['sha256'],'--output',str(root/'publication')],6000,True)
 result=dict(status='PASS_SUPERVISED_HALF47_1559_IMMUTABLE_OBJECT_PUBLICATION',prepared_map=pin((root/'publication/prepared-map.json').read_bytes()),publisher_report=pin((root/'publication/report.json').read_bytes()),stages=stages,main_ref_changed=False,native_or_Torch_reexecuted=False)
 save(root/'report.json',result);print(json.dumps(result),flush=True)
except BaseException:
 save(root/'failure.json',dict(status='FAIL_PRESERVED_HALF47_1559_IMMUTABLE_PUBLICATION',error=traceback.format_exc(),stages=stages,main_ref_changed=False,native_or_Torch_reexecuted=False));raise
