import copy,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent;PREPARED=ROOT.parent/'smallint-reference-bindings-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(name):return json.loads((ROOT/name).read_bytes())
report=load('REPORT.json');assert report['status']=='PASS_GENUINE_ENVIRONMENT_REFERENCE_BINDING_ONLY'
assert report['factory']==pin((PREPARED/'BIND_GENUINE_REFERENCE_ENVIRONMENT.py').read_bytes())
assert set(report['files'])=={'ADDITIONAL1068_LAUNCH.json','COMPLETE_ENVIRONMENT_BINDING_PROOF.json','COMPLETE_INPUT_READBACK.json','HANDOFF.json','NATIVE_REQUEST.awaiting_references.json','ORIGINAL731_LAUNCH.json','REFERENCE_REQUESTS.ready.json','REQUEST_BINDING_WHOLE_INVERSE.json'}
small={}
for phase in ('before','after'):
 v=load('raw/SMALL_FILES.'+phase+'.MCP.json');assert v['truncated'] is False and v['encoding']=='utf-8' and v['snapshot_scope']=='independent_file'
 rows=v['files'];assert isinstance(rows,list) and len(rows)==6
 small[phase]={pathlib.PurePosixPath(r['path']).name:r for r in rows}
assert small['before']==small['after']
names=['REPORT.json']+sorted(report['files']);records=[]
for name in names:
 raw=(ROOT/name).read_bytes()
 if name in small['before']:
  before=small['before'][name];assert before['eof'] is True and before['text'].encode()==raw
 else:
  before=load('raw/'+name+'.info.before.MCP.json');after=load('raw/'+name+'.info.after.MCP.json');assert before==after
 assert pin(raw)==dict(bytes=before['size'],sha256=before['sha256'])
 if name!='REPORT.json':assert report['files'][name]==dict(path=before['path'],**pin(raw))
 records.append(dict(name=name,actual_path=before['path'],version=before['version'],whole=pin(raw),final_version_unchanged=True))
for path in sorted((PREPARED/'expected').iterdir()):assert (ROOT/path.name).read_bytes()==path.read_bytes()
readback=load('COMPLETE_INPUT_READBACK.json');assert readback['first']==readback['last'] and readback['all_complete_bytes_equal'] is True
first=readback['first'];assert len(first)==readback['complete_input_count']==len({r['path'] for r in first})
identity={};rowmap={r['path']:r for r in first};calls=report['complete_readback'];assert len(calls)==report['complete_input_read_calls']
for call in calls:
 row=call['row'];before=call['before'];after=call['after'];assert before==after and len(before)==9
 assert rowmap[row['path']]==row and before['bytes']==row['bytes'] and before['links']==1
 assert all(type(before[k]) is int for k in before)
 if row['path'] in identity:assert identity[row['path']]==before
 else:identity[row['path']]=before
assert set(identity)==set(rowmap)
assert calls[-len(first):]==[dict(row=r,before=identity[r['path']],after=identity[r['path']]) for r in first]
proof=load('COMPLETE_ENVIRONMENT_BINDING_PROOF.json');assert proof['status']=='PASS_GENUINE_ENVIRONMENT_TO_UNCHANGED_REFERENCE_REQUESTS_ONLY'
assert proof['complete_environment_decoded']==dict(bytes=63346323,sha256='4f9cc0652524b6b07288c93b50fffaa7bc181ce097fe24b7b2b9001163a14eb3')
relation=proof['environment_relation'];actual=json.loads((PREPARED/'ENVIRONMENT_ACTUAL_REPORT.json').read_bytes());assert relation['whole_report']==actual and relation['job_id']=='1a2c6478f1a-49c7-20008'
assert relation['original12567_members_checked']==12567 and relation['original11_RECORDs_checked']==11 and relation['all_original_runtime_members_checked']==5350
for name in ('start','status','streams'):
 item=relation['raw_receipts'][name];raw=(PREPARED/('ENVIRONMENT_'+name.upper()+'.json')).read_bytes();assert item['whole_utf8'].encode()==raw and {k:item[k] for k in ('bytes','sha256')}==pin(raw)
assert proof['complete_inputs']==report['files']['COMPLETE_INPUT_READBACK.json'] and proof['whole_reference_inverse']==report['files']['REQUEST_BINDING_WHOLE_INVERSE.json']
assert proof['ready']==report['files']['REFERENCE_REQUESTS.ready.json']
installation=json.loads((PREPARED/'COMPARISON_INSTALLATION.json').read_bytes());assert proof['complete92_source_files']==installation['files']
for row in installation['files'].values():assert rowmap[row['path']]==row
inverse=load('REQUEST_BINDING_WHOLE_INVERSE.json');ready=load('REFERENCE_REQUESTS.ready.json');template=json.loads((PREPARED/'REFERENCE_REQUESTS.unbound.json').read_bytes())
assert inverse['before']['whole_utf8'].encode()==(PREPARED/'REFERENCE_REQUESTS.unbound.json').read_bytes() and inverse['after']['whole_utf8'].encode()==(ROOT/'REFERENCE_REQUESTS.ready.json').read_bytes() and len(inverse['changes'])==10
back=copy.deepcopy(ready)
for i in (0,1):
 for k in ('python','wheel','pip_install','external_host_launch','ready'):back['roles'][i][k]=template['roles'][i][k]
assert enc(back)==(PREPARED/'REFERENCE_REQUESTS.unbound.json').read_bytes()
handoff=load('HANDOFF.json');assert handoff['complete_inputs']==len(first) and handoff['ready']==proof['ready'] and handoff['proof']==report['files']['COMPLETE_ENVIRONMENT_BINDING_PROOF.json']
assert handoff['native_ready'] is False and report['reference_qualification'] is report['native_qualification'] is None
assert report['resources']==dict(cpu_seconds=30,alarm_seconds=60,memory_bytes=2<<30,outer_seconds=65)
answer=dict(status='PASS_COMPLETE_ACTUAL_GENUINE_BINDING_OUTPUTS_READBACK_ONLY',files=records,recorded_complete_input_count=len(first),recorded_full_read_calls=len(calls),
            all_recorded_nine_field_before_after_and_repeated_identities_equal=True,entire_recorded_input_final_suffix_preserved=True,
            exact92_comparison_source_relations=True,original10_field_inverse=True,all5_data_products_equal_local_prepared_bytes=True,
            independent63MB_environment_proof_transport_decode_complete=False,production_binder_full_decode_record_preserved=True,
            fresh_remote_source_inputs_reread_by_this_local_verifier=False,reference_qualification=None,native_qualification=None)
out=enc(answer);(ROOT/'COMPLETE_LOCAL_OUTPUT_VERIFICATION.json').open('xb').write(out)
print(json.dumps(dict(status=answer['status'],files=len(records),inputs=len(first),read_calls=len(calls),report=pin(out)),sort_keys=True))
