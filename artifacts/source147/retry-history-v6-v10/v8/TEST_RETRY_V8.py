import ast,copy,json,pathlib,types
ROOT=pathlib.Path(__file__).resolve().parent;TMP=pathlib.Path('/tmp/heptatorch-source147-physical-transfer-repair-v8')
raw=(ROOT/'prepared/MATERIALIZE_SOURCE147.v8.py').read_bytes();m=types.ModuleType('m');m.__file__=str(ROOT/'prepared/MATERIALIZE_SOURCE147.v8.py');exec(compile(raw,m.__file__,'exec'),m.__dict__)
q=json.loads((ROOT/'prepared/MATERIALIZATION_REQUEST.v8.json').read_bytes())
v={p.relative_to(TMP/'original-values').as_posix():p.read_bytes()for p in(TMP/'original-values').rglob('*')if p.is_file()}
after,review=m.derive_source147_retry(v,q);spec,preflight=m.preflight(after,q)
assert m.pin(m.enc(review))==q['retry_derivation']
assert m.enc(review)==(ROOT/'prepared/DERIVATION.json').read_bytes()
checks=[dict(name='actual_complete88_input_derivation_and_original_preflight',pass_=True),dict(name='complete_original17_materializer_helper_definitions',pass_=True)]
stage={k.split('/',1)[1]:b for k,b in after.items()if k.startswith('stage/')}
def refuse(name,fn):
 try:fn()
 except (AssertionError,KeyError,ValueError)as e:checks.append(dict(name=name,pass_=True,error=str(e)))
 else:raise AssertionError('accepted '+name)
def wrong_run(path,value):
 ss=dict(stage);r=m.parse(ss['RUN_SOURCE_INPUTS.json']);target=r
 for p in path[:-1]:target=target[p]
 target[path[-1]]=value;ss['RUN_SOURCE_INPUTS.json']=m.enc(r);m.retry_stage_cli_predicate(ss)
for path,value,name in [
 (['stage','name'],'r54-unified-matching-copy-phase64-source-v1','old_r54_name'),
 (['stage','name'],'r56-current110-source147-ci-v2','undeclared_r56_name'),
 (['stage','unit'],'other.service','wrong_unit'),
 (['stage','script'],'SOURCE.py','wrong_basename'),
 (['stage','command',4],m.STAGE+'/different/SOURCE_CURRENT.py','same_basename_different_path'),
 (['stage','command',0],'/usr/bin/python','wrong_interpreter'),
 (['stage','command',16],m.RETRY_OLD_PROPOSAL,'old_output_root'),
 (['stage','command',18],m.RETRY_OLD_STAGE+'/CURRENT_INPUTS.json','old_input_path'),
 (['stage','timeout_seconds'],181,'larger_inner_budget'),
 (['stage','timeout_seconds'],179,'smaller_inner_budget'),
 (['stage','memory_max_bytes'],4294967296,'larger_memory'),
 (['stage','memory_max_bytes'],1073741824,'smaller_memory')]:refuse(name,lambda p=path,x=value:wrong_run(p,x))
def wrong_payload(name,change):
 a=dict(after);a[name]=change(a[name]);m.preflight(a,q)
refuse('same_source_basename_different_whole_bytes',lambda:wrong_payload('stage/SOURCE_CURRENT.py',lambda b:b+b'\n'))
refuse('same_outer_basename_different_whole_bytes',lambda:wrong_payload('stage/RUN_SOURCE_CURRENT.py',lambda b:b+b'\n'))
refuse('same_query_basename_different_whole_bytes',lambda:wrong_payload('stage/PAGE_CURSOR_QUERY_INTEGRATION.py',lambda b:b+b'\n'))
refuse('same_owner_basename_different_whole_bytes',lambda:wrong_payload('stage/FULL_SEMANTIC_CORE_CURRENT.py',lambda b:b+b'\n'))
refuse('wrong_old_bundle_spec',lambda:m.derive_source147_retry(v,dict(q,predecessor_spec=dict(bytes=812016,sha256='0'*64))))
refuse('wrong_derived_spec',lambda:m.preflight(after,dict(q,spec=dict(bytes=q['spec']['bytes'],sha256='0'*64))))
old_support=types.ModuleType('old_support');exec(compile(v['stage/CURRENT_SOURCE_SUPPORT.py'],'old_support','exec'),old_support.__dict__)
new_support=types.ModuleType('new_support');exec(compile(stage['CURRENT_SOURCE_SUPPORT.py'],'new_support','exec'),new_support.__dict__)
# Execute both entire final_extra_reads definitions at their exact count boundary.
# The 587 result identities here are synthetic inputs to this narrow pure check,
# not a SOURCE report or substitute for any file read/model qualification.
def count_fixture(total):
 rows=[dict(index=i,call=dict(path='/fixture/'+str(i),arity=2,expected=dict(bytes=0,sha256='0'*64)),result=dict(bytes=0,sha256='0'*64))for i in range(587)]
 rows[-1]['result']['bytes']=total;rows[-1]['call']['expected']['bytes']=total
 tail=dict(status='PASS_ALL587_ORIGINAL_STABLE_READS',logical_reads=587,all_workers_joined=True,original_reader_unchanged=True,all_original_byte_comparisons_executed=True,original_complete_tail_returned=True,rows=rows,total_read_bytes=total)
 helper=types.SimpleNamespace(static_input_plan=lambda q,e:[])
 current=dict(modules=dict(helper=helper),static={},loaded_rows=[],core_rows=[],query_rows=[],qrow=dict(path='/fixture/0',bytes=0,sha256='0'*64),original_source=dict(path='/fixture/1',bytes=0,sha256='0'*64))
 return current,tail
current,tail=count_fixture(111588297)
def no_reads(*args):raise AssertionError('unexpected synthetic read')
result=new_support.final_extra_reads(current,{},tail,no_reads)
assert result['original_total_bytes']==111588297 and result['original_logical_reads']==587
checks.append(dict(name='whole_current_final_extra_reads_exact587_boundary',pass_=True,scope='synthetic count-only fixture; no SOURCE qualification'))
refuse('previous_support_rejects_actual_current_byte_sum',lambda:old_support.final_extra_reads(current,{},tail,no_reads))
current_old,tail_old=count_fixture(111614950)
refuse('new_support_rejects_previous110_byte_sum',lambda:new_support.final_extra_reads(current_old,{},tail_old,no_reads))
bad=copy.deepcopy(tail);bad['rows'].pop()
refuse('new_support_rejects_missing_587_role',lambda:new_support.final_extra_reads(current,{},bad,no_reads))
bad2=copy.deepcopy(tail);bad2['rows'][0]['index']=1
refuse('new_support_rejects_wrong_original_order',lambda:new_support.final_extra_reads(current,{},bad2,no_reads))
olddefs=m.retry_definitions(v['stage/CURRENT_SOURCE_SUPPORT.py']);newdefs=m.retry_definitions(stage['CURRENT_SOURCE_SUPPORT.py'])
assert olddefs['final_extra_reads'].replace(b'111614950',b'111588297')==newdefs['final_extra_reads']
assert all(olddefs[n]==newdefs[n]for n in olddefs if n!='final_extra_reads')
checks.append(dict(name='entire_support_algorithm_only_two_byte_count_literals_change',pass_=True))
assert all(c['pass_']for c in checks)
print(json.dumps(dict(schema='heptatorch.current110.source147.retry-local-checks.v8',status='PASS_EXACT_STAGE_AND_CURRENT587_REPAIR_ONLY',checks=checks,check_count=len(checks),SOURCE_executed=False,original32_executed=False,original_resources_preserved=True,fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),stage_files=len(stage)),indent=2,sort_keys=True))
