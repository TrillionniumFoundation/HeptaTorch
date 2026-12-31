from pathlib import Path
import base64,hashlib,json,gzip,os,resource,signal,subprocess,sys,time,types,itertools
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
raw=(R/'INPUTS.json').read_bytes();assert pin(raw)==dict(bytes=588113,sha256='2a81a587ea9c3b692e856a0c1386db9268078574e9ae8074137d84dbede9c277')
a=json.loads(raw);assert set(a)=={'files'} and len(a['files'])==10
inputs=[]
for f in a['files']:
 p=Path(f['name']);assert not p.is_absolute() and '..' not in p.parts
 b=f['text'].encode();assert pin(b)=={k:f[k] for k in ('bytes','sha256')} and git(b)==f['git_blob_sha']
 save(R/p,b);inputs.append({k:v for k,v in f.items() if k!='text'})
carrier=json.loads((R/'ORIGINAL_REFERENCE_COMPLETE_PAGES.json').read_bytes());source=carrier['source'];parts=[];offset=0
for page in carrier['pages']:
 b=base64.b64decode(page['data_base64'],validate=True)
 assert page['offset']==offset and page['path']==source['path'] and page['size']==source['size'] and page['version']==source['version'] and hashlib.sha256(b).hexdigest()==page['chunk_sha256']
 offset+=len(b);assert page['next_offset']==offset and page['eof']==(offset==source['size']);parts.append(b)
reference=b''.join(parts);assert pin(reference)==dict(bytes=298778,sha256='e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182')
save(R/'ORIGINAL_REFERENCE.zip',reference)
source_bytes=(R/'ACTUAL_EXECUTED_CONTROLLER.py').read_bytes();assert pin(source_bytes)==dict(bytes=19112,sha256='fd5fe581e610935634b244059d67ead6d350588db3709ec7d7a761b392a66e8d')
argv=[sys.executable,'-I','-S','-B',str(R/'ACTUAL_EXECUTED_CONTROLLER.py'),'--closure',str(R/'PURE_VALUE_CLOSURE.hepta'),'--model',str(R/'ORIGINAL_HIA_MODEL.py'),'--reference-archive',str(R/'ORIGINAL_REFERENCE.zip'),'--upstream',str(R/'upstream'),'--output',str(R/'actual-root-output')]
started=time.monotonic_ns();before=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed_out=False
try:out,err=p.communicate(timeout=60)
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
process=dict(argv=argv,controller=pin(source_bytes),exit_code=p.returncode,timed_out=timed_out,outer_capture_seconds=60,elapsed_ns=time.monotonic_ns()-started,stdout=dict(pin(out),whole_utf8=out.decode(),whole_hex=out.hex(),eof=True),stderr=dict(pin(err),whole_utf8=err.decode(),whole_hex=err.hex(),eof=True),child_reaped=p.poll() is not None,child_user_seconds=after.ru_utime-before.ru_utime,child_system_seconds=after.ru_stime-before.ru_stime,children_maxrss_before_kib=before.ru_maxrss,children_maxrss_after_kib=after.ru_maxrss)
save(R/'ROOT_PROCESS.json',(json.dumps(process,sort_keys=True,indent=2)+'\n').encode())
assert p.returncode==0 and not timed_out and err==b''
report=json.loads((R/'actual-root-output'/'REPORT.json').read_bytes());assert report==json.loads(out)
proof=gzip.decompress((R/'actual-root-output'/'COMPLETE_PROOF.json.gz').read_bytes());assert pin(proof)==dict(bytes=9736418,sha256='549997a79734b125c8d05f0fceee82e719100bde5e1dcce0354b059eaacf8e1c')
assert report['HIA_classification_full_domain_proved'] is True and report['abstract_proof_regions']==864 and report['actual_reference_rows']==7398 and report['complete_normalized_type_matrix']==3888
M=types.ModuleType('_root_full_domain_comparison_review');M.__file__=str(R/'ACTUAL_EXECUTED_CONTROLLER.py');exec(compile(source_bytes,M.__file__,'exec'),M.__dict__)
intervals=[M.U(a,b) for a in range(9) for b in range(a,9)];comparisons=0
for a,b in itertools.product(intervals,repeat=2):
 for op in ('eq','lt','ge'):
  got=M.compare(op,a,b)
  actual=frozenset((x==y if op=='eq' else x<y if op=='lt' else x>=y) for x in range(a.lo,a.hi+1) for y in range(b.lo,b.hi+1))
  assert actual<=got;comparisons+=1
volumes=M.partition(M.regions());assert sum(volumes)==1<<192
for f in a['files'] if isinstance(a,dict) else json.loads(raw)['files']:
 assert pin((R/f['name']).read_bytes())=={k:f[k] for k in ('bytes','sha256')}
result=dict(schema='heptatorch.scalar-result.root-independent-full-domain-reexecution.v1',status='PASS_EXACT_EXECUTED_CONTROLLER_AND_ENTIRE_PROOF',input_packet=pin(raw),all10_complete_input_files=inputs,reference_archive=pin(reference),original_reference_pages=len(parts),actual_process=process,complete_root_report=report,complete_decoded_proof=pin(proof),complete_decoded_proof_byte_identical_to_original=True,independent_interval_comparison_soundness_checks=comparisons,whole_partition_volume=str(sum(volumes)),native_executed=False,Torch_executed=False,formal_runtime_qualification=False,whole_CXX_frontend_or_wire_proof_claimed=False)
encoded=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();save(R/'ROOT_REVIEW.json',encoded)
print(json.dumps(dict(status=result['status'],review=pin(encoded),exit_code=p.returncode,elapsed_ns=process['elapsed_ns'],complete_proof=pin(proof),independent_comparison_checks=comparisons)))
