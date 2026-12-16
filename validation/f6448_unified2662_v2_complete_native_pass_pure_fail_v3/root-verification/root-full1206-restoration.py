import hashlib,importlib.util,json,pathlib,sys
SOURCE=pathlib.Path("/data/heptatorch-26f138-root-f643-matrix-half-source199-readback-v1/repository/validation/f6448_unified2662_v2_complete_native_pass_pure_fail_v3")
OUT=pathlib.Path('/data/heptatorch-26f138-root-f64v2-full1206-restoration-v1')
OUT.mkdir(mode=0o700,parents=True,exist_ok=False)
attempts=[]
def audit(event,args):
 if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:attempts.append(event);raise RuntimeError('zero processes during original failure restoration')
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):attempts.append('torch');raise RuntimeError('zero Torch imports')
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  p=pathlib.Path(args[0]).absolute()
  if str(p).startswith('/data/heptatorch-26f138-f6448-unified2662-v2/'):attempts.append(str(p));raise RuntimeError('original failure corpus forbidden during Git-only restoration')
sys.addaudithook(audit)
raw=(SOURCE/'restore.py').read_bytes()
assert len(raw)==6289 and hashlib.sha256(raw).hexdigest()=='8c521cf9dded1430f1cc5a9e2aa93fa80a51bddd41d7f49cfa2a73814cddbfc9'
spec=importlib.util.spec_from_file_location('root_original_complete_failed_f64v2_restore',SOURCE/'restore.py')
m=importlib.util.module_from_spec(spec);exec(compile(raw,str(SOURCE/'restore.py'),'exec',dont_inherit=True,optimize=0),m.__dict__)
result=m.restore(SOURCE,OUT/'originals')
assert result['files']==1206 and result['payload_bytes']==311188250 and result['owner_archives']==639 and result['owner_logical_bytes']==712491632
assert result['native_status']=='PASS' and result['suite_status']=='FAIL' and result['pure_status']=='FAIL_PHYSICAL_F64_48' and result['failure_reclassified'] is False
assert not attempts
proof=dict(status='PASS_ROOT_GIT_ONLY_ALL1206_FILES_AND639_COMPLETE_OWNER_RESTORED',restoration=result,original_corpus_read_attempts=attempts,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
(OUT/'root-complete-restoration.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(proof),flush=True)
