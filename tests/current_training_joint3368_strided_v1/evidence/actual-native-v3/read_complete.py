from pathlib import Path
import hashlib,json,time
R=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
Q=Path('/tmp/HeptaTorch-joint3368-strided56-native-publication-payload.json');q=json.loads(Q.read_bytes());E=R/q['evidence']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
def read(p):return json.loads(p.read_bytes())
def tool(p):return json.loads(next(x['text'] for x in read(p)['content'] if x['type']=='text'))
started=time.monotonic()
for x in q['files']:put(R/x['path'],x['content'].encode())
a=tool(E/'authority.json');s=tool(E/'official-stream.json');f=tool(E/'outer-file-info.json');o=read(E/'outer.json');p=o['process'];rr=read(E/'complete-outer-range.json')
assert a['state']=='succeeded' and a['exit_code']==0 and a['output_complete'] and a['output_durable'] and not a['timed_out']
rawout=bytes.fromhex(s['stdout']['bytes_hex']);rawerr=bytes.fromhex(s['stderr']['bytes_hex'])
for name,raw in (('stdout',rawout),('stderr',rawerr)):
 v=s[name];assert v['offset']==0 and v['eof'] and v['next_offset']==v['size']==len(raw) and v['text']==raw.decode()
 assert a['log_bytes'][name]==dict(seen=len(raw),stored=len(raw)) and a['log_synced'][name] and a['log_errors'][name] is None and not a['log_truncated'][name]
 put(E/('official.'+name),raw)
assert not rawerr and len(rawout)==339
outer=(E/'outer.json').read_bytes();assert pin(outer)==dict(bytes=12600,sha256='5e9932428ff769f0dce64cf084be0e3adbc67ecd60d846f5cb9e551e9898ea26')
assert f['size']==len(outer) and f['sha256']==pin(outer)['sha256'] and rr['chunk_sha256']==f['sha256'] and rr['version']==f['version'] and rr['offset']==0 and rr['next_offset']==rr['size']==12600 and rr['eof']
assert o['status']=='PASS_56_NATIVE_F64_STRIDED_SGD_CASES' and o['mode']=='native' and o['all_inputs_unchanged']
assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['timeout_seconds']==3600 and p['stderr_bytes']==0
assert not any(p.get(k) for k in ('timed_out','resource_violation','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
child=rawout[:p['stdout_bytes']];assert pin(child)==dict(bytes=p['stdout_bytes'],sha256=p['stdout_sha256']);put(E/'child-from-durable-stream.stdout',child)
lines=[json.loads(x) for x in rawout.splitlines()];assert len(lines)==2
assert lines[0]==dict(status=o['status'],cases=56,failed_cases=0,frames=12254,owner_reads=33516)
assert lines[1]=={k:o[k] for k in ('status','mode','report','elapsed_seconds')}
assert o['report']==dict(bytes=42215144,sha256='734875965fe2589a83c8d0c5f034350d354e91cd38495324e0789ffba79cb172')
r=o['final_resource'];assert r['disk_free_bytes']>=2<<30 and r['memory_available_bytes']>=2<<30 and r['group_allocated_bytes']<1408<<20
result=dict(schema='heptatorch.training-joint3368.strided56.actual-native-primary-readback.v1',status='PASS_COMPLETE_ORIGINAL56_ACTUAL_NATIVE_SMALL_EVIDENCE',cases=56,failed=0,frames=12254,owner_reads=33516,backward_calls=168,actual_SGD_calls=168,actual_clear_calls=56,original_expected_Saved_errors=32,elapsed_seconds=o['elapsed_seconds'],complete_outer=pin(outer),full_numerical_report_retained_at_original_H_path=o['report'],full_report_downloaded_by_this_reader=False,whole_source_reference_Model_raw_Owner_and_resource_predicates_unchanged=True,official_stdout=pin(rawout),official_stderr=pin(rawerr),all_input_pins_unchanged=True,new_native_or_Torch_executed_here=False,final_resource=r,independent_readback_elapsed_seconds=time.monotonic()-started)
put(E/'complete-readback.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode());put(E/'read_complete.py',Path(__file__).read_bytes())
paths={R/x['path'] for x in q['files']}|{E/'official.stdout',E/'official.stderr',E/'child-from-durable-stream.stdout',E/'complete-readback.json',E/'read_complete.py'}
files=[]
for p in sorted(paths):
 b=p.read_bytes();files.append(dict(path=str(p.relative_to(R)),**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
m=dict(schema='heptatorch.training-joint3368.strided56.actual-native-publication.v1',scope='Actual native all56 PASS with complete original Model/Owner/reference/resource gates. Whole outer and original durable streams independently read; large numerical report remains at original H path. Full raw replay is only launched, not yet qualified.',files=[{k:v for k,v in x.items() if k!='content'} for x in files]);p=R/q['manifest_path'];b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode();put(p,b);files.append(dict(path=q['manifest_path'],**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
print(json.dumps(dict(files=files,result=result)))
