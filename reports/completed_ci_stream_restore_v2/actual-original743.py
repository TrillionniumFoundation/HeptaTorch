import base64,hashlib,importlib.util,json,os,resource,sys,time
from pathlib import Path
root=Path('/dev/shm/heptatorch-root-r36-ci-preserver-v2')
meta=json.loads((root/'source-and-pins.json').read_bytes())
package=root/'original743-package';package.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
for row in meta['rows']:
 name=row['path'].rsplit('/',1)[-1]
 raw=json.loads((root/'transport'/(name+'.json')).read_bytes()).encode()
 assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
 (package/name).write_bytes(raw)
source=meta['source'].encode();(root/'restore.py').write_bytes(source)
compile(source,str(root/'restore.py'),'exec',dont_inherit=True)
spec=importlib.util.spec_from_file_location('streamed_original743_restore',root/'restore.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
attempts=[];events={}
def guard(event,args):
 if event in ('subprocess.Popen','os.system','os.posix_spawn','os.fork','os.exec','pty.spawn') or event.startswith('socket.'):
  attempts.append({'event':event});raise RuntimeError('independent pure process/network refusal')
 if event=='open' and isinstance(args[0],(str,bytes)):
  p=Path(os.fsdecode(args[0])).absolute()
  if not (p==root or root in p.parents):
   attempts.append({'event':event,'path':str(p)});raise RuntimeError('original743 restore attempted a foreign path')
 events[event]=events.get(event,0)+1
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
sys.addaudithook(guard)
start=time.monotonic()
report=module.restore(package,root/'restored-original743')
assert report['files']==743 and report['logical_bytes']==210120581 and report['bounded_streaming']
assert not attempts and not any(k=='torch' or k.startswith('torch.') for k in sys.modules)
result={'schema':'heptatorch.streamed-complete-CI-restorer.actual-original743.v2','status':'PASS_REAL743_COMPLETE_RESTORE_UNDER128MiB_AS_LIMIT','actual_flags':{'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,'dont_write_bytecode':sys.flags.dont_write_bytecode,'debug':__debug__},'actual_PID':os.getpid(),'source':pin(source),'manifest':pin((package/'manifest.json').read_bytes()),'payload_index':pin((package/'payload-index.json').read_bytes()),'files':report['files'],'logical_bytes':report['logical_bytes'],'content_objects':report['all_original_content_objects'],'restore_report':pin((root/'restored-original743-restore-report.json').read_bytes()),'RLIMIT_AS_bytes':134217728,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'elapsed_seconds':time.monotonic()-start,'forbidden_attempts':attempts,'actual_children':0,'Torch_imported':False,'original_CI_jobs_rerun':False,'audit_event_counts':events}
(root/'actual-original743-report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)

