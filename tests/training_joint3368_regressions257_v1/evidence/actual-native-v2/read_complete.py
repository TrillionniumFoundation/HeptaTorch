from pathlib import Path
import hashlib,json,time
R=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
NS='tests/training_joint3368_regressions257_v1'
E=R/NS/'evidence/actual-native-v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(seq):
 out={}
 for k,v in seq:assert k not in out;out[k]=v
 return out
def read(path):return json.loads(path.read_bytes(),object_pairs_hook=pairs)
def tool(path):return json.loads(next(x['text'] for x in read(path)['content'] if x['type']=='text'),object_pairs_hook=pairs)
def put(path,raw):
 if path.exists():assert path.read_bytes()==raw
 else:path.write_bytes(raw)
started=time.monotonic()
a=tool(E/'authority.json');outer=read(E/'report.json');terminal=read(E/'terminal.json');summary=read(E/'native257/summary.json');identity=read(E/'identity.json');profile=read(E/'observed-execution-profile.json')
assert a['state']=='succeeded' and a['exit_code']==0 and a['output_complete'] and a['output_durable'] and not a['timed_out']
assert terminal==outer['actual_terminal'] and terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['timeout_seconds']==21600
assert not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
for c in ('stdout','stderr'):
 assert pin((E/'process'/('runner.'+c)).read_bytes())==dict(bytes=terminal[c+'_bytes'],sha256=terminal[c+'_sha256'])
assert terminal['stderr_bytes']==0
rawout=b'';rawerr=b'';offset=0
for i in (0,1):
 p=tool(E/('official-stream%d.json'%i));s=p['stdout'];e=p['stderr']
 b=bytes.fromhex(s['bytes_hex']);assert s['offset']==offset and s['next_offset']==offset+len(b) and s['size']==27540 and b.decode()==s['text'];offset=s['next_offset'];rawout+=b
 be=bytes.fromhex(e['bytes_hex']);assert e['offset']==0 and e['eof'] and e['size']==0 and not be;rawerr+=be
assert s['eof'] and offset==27540
for c,raw in (('stdout',rawout),('stderr',rawerr)):
 assert a['log_bytes'][c]==dict(seen=len(raw),stored=len(raw)) and a['log_synced'][c] and not a['log_truncated'][c] and a['log_errors'][c] is None
 put(E/('official.'+c),raw)
assert outer['status']=='PASS_COMPLETE_CURRENT_IMAGE_ORIGINAL257' and outer['all_complete_inputs_unchanged']
assert all(outer[k] is True for k in ('complete_original_controller_inverse','complete_original_generic_controller_unchanged','complete_original_fixture_and_reference_predicates_unchanged'))
assert not outer['prior_image_qualification_transferred'] and not outer['full_pytorch_rewrite_complete']
assert pin((E/'native257/summary.json').read_bytes())==outer['report']
assert summary['status']=='PASS_COMPLETE_ORIGINAL257' and summary['cases']==summary['full_population']==257 and summary['frames']==23901 and summary['complete_owner_endpoints']==47802
assert summary['all_original_cases_observers_and_comparisons_unchanged'] and summary['all_complete_inputs_unchanged'] and summary['actual_native_executed']
assert not summary['Torch_reexecuted'] and not summary['full_pytorch_rewrite_complete'] and not summary['prior_image_qualification_transferred']
assert identity==outer['identity'] and identity['functions']==summary['functions']==3368 and identity['math_profile']==summary['math_profile']=='avx2_ha'
assert summary['source']==profile['source']==dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c')
assert summary['native']==profile['native']==dict(bytes=12451840,sha256='8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee')
assert identity['native_sha256']==summary['native']['sha256'] and identity['source_sha256']==summary['source']['sha256']
assert pin((E/'observed-execution-profile.json').read_bytes())==dict(bytes=1202,sha256='c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35')
before=(E/'complete-cold-before.json').read_bytes();after=(E/'complete-cold-after.json').read_bytes()
assert before==after and pin(before)==outer['complete_cold_before']==outer['complete_cold_after']
cold=json.loads(before,object_pairs_hook=pairs);assert cold['source']==summary['source'] and cold['native']==summary['native'] and cold['units_per_build']==28 and cold['products_per_build']==91
assert cold['execution_profile']==pin((E/'observed-execution-profile.json').read_bytes()) and not cold['cold_builds_repeated']
compare=cold['comparison'];assert compare['status']=='PASS_TWO_ACTUAL_COLD_BUILDS_ALL_PRODUCTS_IDENTICAL' and compare['units']==28 and compare['products']==91
assert len(compare['builds'])==2 and len(compare['builds'][0]['artifacts'])==91 and compare['builds'][0]['artifacts']==compare['builds'][1]['artifacts']
inputs=read(E/'complete-source-inputs.json');assert len(inputs)==24
actual_source_root=Path('/tmp/HeptaTorch-training-joint3368-regressions257-source-v1/repository')
for path,expected in inputs.items():assert pin((R/Path(path).relative_to(actual_source_root)).read_bytes())==expected
assert (E/'controller.py').read_bytes()==(R/NS/'run.py').read_bytes()
argv=read(E/'original257-argv.json');assert argv['timeout_seconds']==21600 and argv['argv']==terminal['argv']
assert read(E/'resource-before.json')['disk_free']>=2*1024**3
runner=(E/'process/runner.stdout').read_bytes();assert rawout.startswith(runner)
assert json.loads(rawout[len(runner):],object_pairs_hook=pairs)=={k:outer[k] for k in ('status','identity','report')}
lines=[json.loads(x,object_pairs_hook=pairs) for x in runner.splitlines()];assert lines[-1]==summary
pos=0;group_cases=[]
for group,count in zip(summary['groups'],(92,153,12)):
 assert group['cases']==group['expected_cases']==count and group['status']=='PASS' and group['process_exit_code']==0 and group['failed']==[]
 cases=lines[pos:pos+count];pos+=count
 assert len(cases)==count and [x['index'] for x in cases]==list(range(count)) and all(x['status']=='PASS' and x['differences']==0 and x['error'] is None for x in cases)
 got=lines[pos];pos+=1;assert got=={k:group[k] for k in ('status','cases','failed','frames','complete_owner_endpoints')}
 group_cases.append(dict(group=group['group'],count=count,full_actual_case_statuses=cases,complete_original_group_report=group['report']))
assert pos==len(lines)-1 and sum(x['frames'] for x in summary['groups'])==23901 and sum(x['complete_owner_endpoints'] for x in summary['groups'])==47802
result=dict(schema='heptatorch.training-joint3368.original257.actual-primary-readback.v1',status='PASS_ALL_ORIGINAL257_ACTUAL_NATIVE_RECORDS',cases=257,failed=0,frames=23901,complete_owner_endpoints=47802,groups=group_cases,original_generic_process_elapsed_seconds=terminal['elapsed_seconds'],source=summary['source'],native=summary['native'],whole_cold_before_and_after_equal=pin(before),complete_dense_products_per_build=91,source_inputs=24,official_stdout=pin(rawout),official_stderr=pin(rawerr),complete_original_case_output_lines_read=True,all_three_group_case_indexes_checked=True,all_numeric_cases_and_original_reference_preserved=True,large_original_group_reports_retained_at_H_not_downloaded_by_this_reader=True,new_native_or_Torch_executed_here=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
put(E/'complete-readback.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode());put(E/'read_complete.py',Path(__file__).read_bytes())
files=[]
for p in sorted(E.rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=str(p.relative_to(R)),**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
manifest=dict(schema='heptatorch.training-joint3368.original257.actual-native-publication.v1',scope='Actual3368 original257 native passed all92+153+12 cases. Whole original terminal, all257 case-output lines, full source census and complete cold before/after were independently joined. Full large group reports remain at original H paths; no new native or Torch ran in this reader.',files=[{k:v for k,v in x.items() if k!='content'} for x in files])
p=E/'publication-manifest.json';b=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();put(p,b);files.append(dict(path=str(p.relative_to(R)),**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
print(json.dumps(dict(files=files,result={k:result[k] for k in ('status','cases','failed','frames','complete_owner_endpoints','source','native')})))
