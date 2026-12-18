from pathlib import Path
import hashlib,json,time
ROOT=Path('/run/HeptaTorch-joint3368-pure-evidence-v1/repository')
q=json.loads(Path('/run/HeptaTorch-joint3368-strided56-pure-publication-payload.json').read_bytes());E=ROOT/q['evidence']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.is_file() and not p.is_symlink() and p.read_bytes()==b
 else:
  with p.open('xb') as f:f.write(b)
def read(p):return json.loads(p.read_bytes())
def tool(p):return json.loads(next(x['text'] for x in read(p)['content'] if x['type']=='text'))
started=time.monotonic()
for f in q['files']:put(E/f['path'],f['content'].encode())
a=tool(E/'authority.json');s=tool(E/'official-stream.json');receipt=tool(E/'complete-outer-read.json');o=read(E/'outer.json');p=o['process'];req=read(E/'original-request.json')
assert a['job_id']==s['job_id']=='1a2870aa9fa-774e-405e'
assert a['state']=='succeeded' and a['exit_code']==0 and a['output_complete'] and a['output_durable'] and not a['timed_out'] and not a['cancelled']
assert len(receipt['files'])==1 and not receipt['truncated'] and receipt['snapshot_scope']=='independent_file'
f=receipt['files'][0];outer=(E/'outer.json').read_bytes()
assert f['eof'] and f['path']=='/tmp/HeptaTorch-current3368-strided56-pure-v1/report.json' and f['text'].encode()==outer
assert pin(outer)==dict(bytes=2674,sha256='fc243fb505803d12ed89405185d6e77ff44ad4a42fea62490ee0262718db0e74')==dict(bytes=f['size'],sha256=f['sha256'])
rawout=bytes.fromhex(s['stdout']['bytes_hex']);rawerr=bytes.fromhex(s['stderr']['bytes_hex'])
for channel,raw in [('stdout',rawout),('stderr',rawerr)]:
 v=s[channel];assert v['offset']==0 and v['eof'] and v['next_offset']==v['size']==len(raw) and v['text'].encode()==raw
 assert a['log_bytes'][channel]==dict(seen=len(raw),stored=len(raw)) and a['log_synced'][channel] and not a['log_truncated'][channel] and a['log_errors'][channel] is None
 put(E/('official.'+channel),raw)
assert len(rawout)==370 and not rawerr
assert o['status']=='PASS_56_NATIVE_F64_STRIDED_SGD_CASES_FULL_RAW_REPLAY' and o['mode']=='replay' and o['all_inputs_unchanged']
assert o['report']==dict(bytes=42215161,sha256='74c1256a079db625e2f873e25572915a2a6bbf265594acc673e796c299712c98')
assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['timeout_seconds']==3600 and p['stderr_bytes']==0
assert not any(p.get(k) for k in ('timed_out','resource_violation','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
assert p['termination_method']=='exact-PID-starttime-and-pidfd-signals'
assert p['argv'][:4]==['/usr/bin/python3','-I','-S','-B'] and p['argv'][4]==req['args'][3].replace('/gate_stage.py','/run.py')
def flags(v):
 assert len(v)%2==0
 r=dict(zip(v[::2],v[1::2]));assert len(r)*2==len(v)
 return r
wanted=flags(req['args'][4:]);wanted['--output']+='/execution'
assert flags(p['argv'][5:])==wanted and wanted['--mode']=='replay' and wanted['--evidence']=='/tmp/HeptaTorch-current3368-strided56-native-v3/execution'
assert wanted['--execution-lock-sha256']=='c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35'
assert req['timeout_seconds']==3900 and req['memory_max_bytes']==4294967296 and req['cpu_quota_percent']==100 and req['nice']==10
child=rawout[:p['stdout_bytes']];assert pin(child)==dict(bytes=p['stdout_bytes'],sha256=p['stdout_sha256']);put(E/'child-from-durable-stream.stdout',child)
lines=[json.loads(line) for line in rawout.splitlines()];assert len(lines)==2
assert lines[0]==dict(status=o['status'],cases=56,failed_cases=0,frames=12254,owner_reads=33516)
assert lines[1]=={k:o[k] for k in ('status','mode','report','elapsed_seconds')}
n=read(E/'actual-native-complete-readback.json');assert all(n[k]==lines[0][k] for k in ('cases','frames','owner_reads')) and n['failed']==0
r=o['final_resource'];assert r['disk_free_bytes']>=2<<30 and r['memory_available_bytes']>=2<<30 and r['group_allocated_bytes']<1408<<20
result=dict(schema='heptatorch.training-joint3368.strided56.actual-pure-primary-readback.v1',status='PASS_COMPLETE_ORIGINAL56_FULL_RAW_REPLAY_SMALL_EVIDENCE',cases=56,failed=0,frames=12254,owner_reads=33516,complete_outer=pin(outer),official_stdout=pin(rawout),official_stderr=pin(rawerr),full_numeric_report_retained_at_original_H_path=o['report'],full_numeric_report_downloaded_by_this_reader=False,original_native_all56_pass_and_same_counts=True,entire_original_raw_replay_gate_passed=True,all_original_Model_lifetime_reference_and_resource_predicates_unchanged=True,actual_elapsed_seconds=o['elapsed_seconds'],new_native_or_Torch_executed_here=False,final_resource=r,independent_readback_elapsed_seconds=time.monotonic()-started)
put(E/'complete-readback.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode());put(E/'read_complete.py',Path(__file__).read_bytes())
rows=[]
for p in sorted(E.iterdir()):
 if p.name=='publication-manifest.json':continue
 b=p.read_bytes();rows.append(dict(path=str(p.relative_to(ROOT)),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),content=b.decode()))
m=dict(schema='heptatorch.training-joint3368.strided56.actual-pure-publication.v1',scope='Complete original56 native and raw replay actual PASS on exact3368 image. Whole outer and durable streams independently joined; large complete numerical report remains at original H path.',files=[{k:v for k,v in x.items() if k!='content'} for x in rows])
b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode();put(E/'publication-manifest.json',b);rows.append(dict(path=q['evidence']+'/publication-manifest.json',**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),content=b.decode()))
print(json.dumps(dict(result=result,files=rows)))

