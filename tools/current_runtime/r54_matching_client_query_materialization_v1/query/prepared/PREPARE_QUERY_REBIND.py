"""Create exact matching-inspection Query controls without executing models."""
import ast,base64,copy,hashlib,json,pathlib
HERE=pathlib.Path(__file__).parent
BASE=pathlib.Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OLD_ROOT=H+'/r54-c8fd-query-source-controls-v5'
NEW_ROOT=H+'/r54-matching-inspection-query-source-controls-v1'
SOURCE_ROOT=H+'/r54-matching-inspection-source110-v1'
STAGE='r54-matching-inspection-source-v1'
UNIT='heptatorch-r47-c188-'+STAGE+'-followupv2.service'
GROUPS=(('source82',82),('client14',14),('canonical_client14',14))
OUT=HERE/'prepared'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=str(path),**pin(b))
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def decoded(r):
 b=r['utf8'].encode()if r['encoding']=='utf-8'else base64.b64decode(r['data_base64'],validate=True)
 need(pin(b)==ident(r),'complete input envelope '+r['name']);return b
def rewrite(v,rows):
 if type(v)is dict:
  if set(v)=={'path','bytes','sha256'}and v['path']in rows:return copy.deepcopy(rows[v['path']])
  return {k:rewrite(w,rows)for k,w in v.items()}
 if type(v)is list:return [rewrite(w,rows)for w in v]
 if type(v)is str:return v.replace(OLD_ROOT,NEW_ROOT)
 return v
def write(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete local create-only readback '+name)
 return row(NEW_ROOT+'/'+name,b)
def whole_record(raw):return dict(**pin(raw),whole_utf8=raw.decode())
def replay(inv,expected_before=None,expected_after=None):
 b=inv['before']['whole_utf8'].encode();need(pin(b)==ident(inv['before']),'whole inverse before')
 original=b
 if expected_before is not None:need(b==expected_before,'entire expected before')
 for e in inv['edits']:
  a=e.get('before',e.get('before_utf8')).encode();z=e.get('after',e.get('after_utf8')).encode();at=e['offset']
  need(pin(b)==e['whole_before']and b[at:at+len(a)]==a,'exact positioned whole inverse input')
  b=b[:at]+z+b[at+len(a):];need(pin(b)==e['whole_after'],'exact positioned whole inverse output')
 need(b==inv['after']['whole_utf8'].encode()and pin(b)==ident(inv['after']),'complete inverse after')
 if expected_after is not None:need(b==expected_after,'entire expected after')
 result=b
 for e in reversed(inv['edits']):
  a=e.get('before',e.get('before_utf8')).encode();z=e.get('after',e.get('after_utf8')).encode();at=e['offset']
  need(pin(b)==e['whole_after']and b[at:at+len(z)]==z,'exact positioned reverse input')
  b=b[:at]+a+b[at+len(z):];need(pin(b)==e['whole_before'],'exact positioned reverse output')
 need(b==original,'complete original source recovered')
 return result
def main():
 need(not OUT.exists(),'independent local output does not already exist')
 original_i=(BASE/'original-stage/PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes()
 original_t=(BASE/'original-stage/PAGE_CURSOR_QUERY_GROUP_TASK.py').read_bytes()
 packet_raw=(BASE/'original-stage/PAGE_CURSOR_QUERY_INPUTS.json').read_bytes()
 binding_raw=(BASE/'original-stage/QUERY_ASSET_UNIT_BINDING.json').read_bytes()
 fixed=[(original_i,48972,'a7c11b0847e7d6d6b4dee52eb9454287f1d7225e2e33cc67a2d356a9cff429d2'),
  (original_t,19255,'bb98fbd648809b112262ecca6bc6fc0576207f885d4b7ded708add4ab2a763f5'),
  (packet_raw,7024,'01346b053de63fd6db0cfb9126635e0296346c8dd941f3e703c9f3397133ccc5'),
  (binding_raw,17040,'af6a7011d4884f46f5bb3feebacf77afca711825a925d13cb84e62662c7b9132')]
 for b,n,s in fixed:need(pin(b)==dict(bytes=n,sha256=s),'fixed original Query input')
 asset_raw=(BASE/'source-inputs/QUERY_ASSETS.original.json').read_bytes()
 ancillary_raw=(BASE/'source-inputs/QUERY_ANCILLARY.original.json').read_bytes()
 need(pin(asset_raw)==dict(bytes=636810,sha256='1b9719f99a6b9b8b5ed0f57cc9f9e7db1afb8a6313198edea11f6222a1f1349b'),'whole original asset bundle')
 need(pin(ancillary_raw)==dict(bytes=430655,sha256='ff40a3315112aba0a4beef444e426a0a15af6df30baa9953108594c1bf3a3aea'),'whole original ancillary bundle')
 assets,ancillary=json.loads(asset_raw),json.loads(ancillary_raw)
 original_files={f['name']:decoded(f)for f in assets['files']}
 prior_ancillary={f['name']:decoded(f)for f in ancillary['files']}
 need(len(original_files)==22 and sum(map(len,original_files.values()))==575611,'all22 original complete bytes')
 need(original_files['query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py']==original_i
  and original_files['query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py']==original_t
  and prior_ancillary['PAGE_CURSOR_QUERY_INPUTS.json']==packet_raw,'whole matching original source files')
 constants=next(n for n in ast.parse(original_i).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K')
 oldK=json.loads(ast.literal_eval(constants.value.args[0]));K=copy.deepcopy(oldK)
 old_line=ast.get_source_segment(original_i.decode(),constants).encode()
 names={'source_index':'SOURCE_INDEX.prepared.json','original_index':'ORIGIN_SOURCE_INDEX.prepared.json',
  'member_path_map':'MEMBER_PATH_MAP.prepared.json','current_composition':'COMPLETE110_DERIVATION.json',
  'matching_patch_inverse':'CLIENT_PATCH_WHOLE_INVERSE.json','matching_patch_manifest':'MATCHING_CLIENT_CANDIDATE.json'}
 input_raw={k:(BASE/'expected'/n).read_bytes()for k,n in names.items()}
 for k,n in names.items():K[k]=row(SOURCE_ROOT+'/'+n,input_raw[k])
 K['current_parent_index']=copy.deepcopy(oldK['source_index']);K['unit']=UNIT
 iv=json.loads(input_raw['matching_patch_inverse']);composition=json.loads(input_raw['current_composition'])
 K['matching_client_before']=iv['original'];K['matching_client_after']=iv['candidate'];K['native_reference']=composition['native_target']
 priorK={k:oldK[k]for k in('source_index','original_index','member_path_map','current_parent_index','current_composition','current_counts','limits')}
 lineage=dict(schema='r54.matching-inspection.query-complete110-lineage.v1',
  current_source_index=K['source_index'],current_origin_index=K['original_index'],member_path_map=K['member_path_map'],
  prior_source_index=oldK['source_index'],complete_derivation=K['current_composition'],
  complete_client_inverse=K['matching_patch_inverse'],complete_client_manifest=K['matching_patch_manifest'],
  unchanged_members=109,changed_members=['client14/heptatorch/_tensor.py'],source82_all82_byte_identical=True,
  canonical_client_all14_byte_identical=True,matching_other13_byte_identical=True,
  original_endpoint_predicates_and_all110_reads_reexecuted=True,full_client_source_forward_reverse=True,
  all28_clients_unchanged_scope='current_target_only_model_inverse',qualification_transferred=False)
 current=original_i;edits=[]
 def change(a,z,label):
  nonlocal current
  if type(a)is str:a=a.encode()
  if type(z)is str:z=z.encode()
  need(a!=z and current.count(a)==1,'single exact source edit '+label)
  at=current.index(a);before=pin(current);current=current[:at]+z+current[at+len(a):]
  edits.append(dict(label=label,offset=at,before=a.decode(),after=z.decode(),whole_before=before,whole_after=pin(current)))
 new_line=('K=json.loads(r\'\'\''+json.dumps(K,separators=(',',':'),ensure_ascii=True)+'\'\'\')').encode()
 change(old_line,new_line,'explicit matching source rows and original SOURCE unit')
 old_header=b'def endpoint(current_endpoint,actual_groups,read):\n'
 start=original_i.index(old_header);end=original_i.index(b'def assets(',start)
 original_endpoint=original_i[start:end]
 change(old_header,'def original_endpoint(current_endpoint,actual_groups,read):\n K=PRIOR_ENDPOINT_K\n','retain complete original endpoint body under its own exact constants')
 add=('PRIOR_ENDPOINT_K=json.loads(r\'\'\''+json.dumps(priorK,separators=(',',':'))+'\'\'\')\n'
  +'MATCHING_SOURCE_LINEAGE=json.loads(r\'\'\''+json.dumps(lineage,separators=(',',':'))+'\'\'\')\n').encode()
 change(b'RP,OP,MP,TARGET=',add+b'RP,OP,MP,TARGET=','bind exact prior endpoint and current lineage constants')
 addition=(HERE/'ENDPOINT_ADDITION.py.txt').read_bytes()
 change(b'def assets(page_inputs,read):\n',addition+b'\ndef assets(page_inputs,read):\n','add full current-to-prior110 endpoint and four-step client source relation')
 change('members[("source82","tools/current_runtime/build.py")]["desktop"]["path"]',
  'members[("source82","tools/current_runtime/build.py")]["after"]["path"]','current builder uses explicit new member after row')
 change('  model=whole,page_inputs=page_inputs,all110_current_files_bound=True,full12_function_inverse=True,',
  '  model=whole,page_inputs=page_inputs,source_lineage=copy.deepcopy(MATCHING_SOURCE_LINEAGE),\n  all110_current_files_bound=True,full12_function_inverse=True,','expose the complete current110 lineage with exact scope')
 new_i=current;i_edits=copy.deepcopy(edits)
 current=original_t;edits=[]
 change(oldK['unit'],UNIT,'exact matching SOURCE unit with original followupv2 suffix')
 change('QUERY_FUNCTION=',('MATCHING_SOURCE_LINEAGE=json.loads(r\'\'\''+json.dumps(lineage,separators=(',',':'))+'\'\'\')\nQUERY_FUNCTION='),
  'pin the exact current110 lineage expected by collection')
 change(' original,current=value["original_query"],value["current_page_cursor"]\n',
  ' original,current=value["original_query"],value["current_page_cursor"]\n need(current["source_lineage"]==MATCHING_SOURCE_LINEAGE,"complete matching current110 lineage and scope")\n',
  'require exact new complete lineage in the original checked result')
 before='''  need(path_map["original_source_index"]==endpoint["source_index"]and path_map["original_origin_index"]==endpoint["original_index"],"canonical current endpoint references")
  aliases={endpoint["source_index"]["path"]:(endpoint["source_index"],path_map["original_index_bytes"]),
   endpoint["original_index"]["path"]:(endpoint["original_index"],path_map["original_origin_index_bytes"])}'''
 after='''  need(path_map["schema"]=="r54.matching-inspection.complete110-path-and-byte-relation.v1"
   and path_map["source_index"]==endpoint["source_index"]and path_map["origin_index"]==endpoint["original_index"],
   "matching canonical current endpoint references")
  aliases={endpoint["source_index"]["path"]:(endpoint["source_index"],path_map["source_index"]),
   endpoint["original_index"]["path"]:(endpoint["original_index"],path_map["origin_index"])}'''
 change(before,after,'collection binds current map fields without aliasing prior index identities')
 new_t=current;t_edits=copy.deepcopy(edits)
 inverses={}
 for name,old,new,new_edits in [('INTEGRATION',original_i,new_i,i_edits),('TASK',original_t,new_t,t_edits)]:
  prior=json.loads(prior_ancillary['WHOLE_'+name+'_INVERSE.json']);replay(prior,expected_after=old)
  direct=dict(schema='r54.matching-inspection.query-whole-source-inverse.v1',before=whole_record(old),after=whole_record(new),edits=new_edits)
  replay(direct,old,new);inverses['MATCHING_'+name+'_WHOLE_INVERSE.json']=enc(direct)
  complete=copy.deepcopy(prior);complete['after']=whole_record(new);complete['edits'].extend(new_edits)
  replay(complete,expected_after=new);inverses['WHOLE_'+name+'_INVERSE.json']=enc(complete)
 model_inverse=prior_ancillary['WHOLE_MODEL_INVERSE.json'];replay(json.loads(model_inverse),expected_after=original_files['query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py'])
 inverses['WHOLE_MODEL_INVERSE.json']=model_inverse
 need(original_endpoint.split(b'\n',1)[1]in new_i,'entire original endpoint predicate body retained')
 preserve=['factory_binding_negatives','full_inverse','reconstruct_reference_owner','owner_relation','program_relation','binding_negatives','run_whole_model']
 def function_text(raw,name):
  tree=ast.parse(raw);n=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name)
  lines=raw.splitlines(keepends=True);return b''.join(lines[n.lineno-1:n.end_lineno])
 preserved={n:pin(function_text(original_i,n))for n in preserve}
 need(all(function_text(original_i,n)==function_text(new_i,n)for n in preserve),'all seven model/owner/full-inverse functions byte exact')
 need(ast.dump(ast.parse(new_i))and ast.dump(ast.parse(new_t)),'both complete new Python ASTs')
 files=dict(original_files);files['query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py']=new_i;files['query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py']=new_t
 OUT.mkdir(parents=True,exist_ok=False)
 payload_rows={n:write(n,b)for n,b in files.items()}
 for n,b in inverses.items():write(n,b)
 prior_binding_name='PRIOR_QUERY_ASSET_UNIT_BINDING.json';payload_rows_extra={prior_binding_name:write(prior_binding_name,prior_ancillary[prior_binding_name])}
 old_to_new={f['path']:payload_rows[f['name']]for f in assets['files']}
 old_to_new.update({f['path']:row(NEW_ROOT+'/'+f['name'],inverses[f['name']])for f in ancillary['files']if f['name']in inverses})
 old_to_new[OLD_ROOT+'/'+prior_binding_name]=payload_rows_extra[prior_binding_name]
 endpoint={k:K[k]for k in('source_index','original_index','member_path_map')}
 packet=rewrite(json.loads(packet_raw),old_to_new);packet['current_endpoint']=endpoint;packet['unit']=UNIT;packet['stage_name']=STAGE
 packet_bytes=enc(packet);packet_row=write('PAGE_CURSOR_QUERY_INPUTS.json',packet_bytes)
 binding=rewrite(json.loads(binding_raw),old_to_new);binding.update(current_endpoint=endpoint,page_inputs=packet['page_inputs'],unit=UNIT,stage_name=STAGE,
  assets=payload_rows,complete_decoded_bytes=sum(map(len,files.values())),bound_inputs=packet_row)
 binding_bytes=enc(binding);binding_row=write('QUERY_ASSET_UNIT_BINDING.json',binding_bytes)
 current_assets=copy.deepcopy(assets);current_assets['output']=NEW_ROOT;current_assets['complete_decoded_bytes']=sum(map(len,files.values()))
 for f in current_assets['files']:
  b=files[f['name']];f.update(path=NEW_ROOT+'/'+f['name'],**pin(b))
  if f['encoding']=='utf-8':f['utf8']=b.decode()
  else:f['data_base64']=base64.b64encode(b).decode()
  if f['previous']is not None:f['same_bytes']=pin(b)==ident(f['previous'])
 current_ancillary=copy.deepcopy(ancillary);current_ancillary['output']=NEW_ROOT
 for f in current_ancillary['files']:
  b=packet_bytes if f['name']=='PAGE_CURSOR_QUERY_INPUTS.json'else inverses.get(f['name'],prior_ancillary[f['name']])
  f.update(path=NEW_ROOT+'/'+f['name'],**pin(b),utf8=b.decode())
 write('QUERY_ASSETS.json',enc(current_assets));write('QUERY_ANCILLARY.json',enc(current_ancillary))
 endpoint_rows={r['path']:r for r in [K[n]for n in names]+[priorK[n]for n in('source_index','original_index','member_path_map','current_parent_index','current_composition')]}
 prior_source=json.loads((BASE/'ORIGINAL_canonical_index.json').read_bytes())
 new_source=json.loads(input_raw['source_index'])
 for source in(prior_source,new_source):
  for g,_ in GROUPS:
   for r in source[g].values():
    need(r['path']not in endpoint_rows,'unique endpoint input row');endpoint_rows[r['path']]=r
 owner_rows=[oldK['owner_contract']['reference_parent']]+list(oldK['owner_contract']['specs'].values())
 controls=list(payload_rows.values())+list(payload_rows_extra.values())+[row(NEW_ROOT+'/'+n,inverses[n])for n in('WHOLE_INTEGRATION_INVERSE.json','WHOLE_TASK_INVERSE.json','WHOLE_MODEL_INVERSE.json')]
 need(len(controls)==26 and len({r['path']for r in controls})==26,'exact26 Query control rows')
 metadata_rows=[K[n]for n in names]+[priorK[n]for n in('source_index','original_index','member_path_map','current_parent_index','current_composition')]
 readset=dict(schema='r54.matching-inspection.query-finite-input-readset.v1',
  endpoint_metadata=list({r['path']:r for r in metadata_rows}.values()),
  endpoint_complete_reads=sorted(endpoint_rows.values(),key=lambda r:r['path']),
  current_control_rows=controls,packet=packet_row,binding=binding_row,owner_reconstruction_inputs=owner_rows,
  inherited_original_four_groups_fixed_inputs=163,source_or_model_executed=False,open_directory_authority=False)
 write('COMPLETE_READ_SET.json',enc(readset))
 additions=[dict(name=n,before=pin(original_files[n]),after=pin(b),same_bytes=original_files[n]==b)for n,b in files.items()]
 write('ASSET_CHANGES.json',enc(dict(files=additions,unchanged=20,changed=2,all_original22_retained=True)))
 source_records=dict(schema='r54.matching-inspection.query-source-function-preservation.v1',
  original_endpoint=pin(original_endpoint),original_endpoint_body=pin(original_endpoint.split(b'\n',1)[1]),
  original_endpoint_body_byte_exact=True,preserved_complete_functions=preserved,
  original3935_four_group_callable=K['original_query_callable'],original_model_controller=K['model_controller'],
  original_67_cases=67,original_full_descriptor_scan=65535,original_page_tails=256,
  original_factory_negatives=12,original_current_binding_negatives=6,
  original_query_populations=K['population'],original_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648))
 write('SOURCE_PRESERVATION.json',enc(source_records))
 contract=dict(schema='r54.matching-inspection.query-producer-contract.v1',prepared_only=True,
  stage_name=STAGE,unit=UNIT,query_root=NEW_ROOT,current_endpoint=endpoint,matching_source_lineage=lineage,
  modules=dict(query=payload_rows['query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'],query_task=payload_rows['query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py']),
  query_inputs=packet_row,query_asset_manifest=binding_row,
  asset_count=22,asset_total_bytes=sum(map(len,files.values())),all26_control_rows=controls,
  all26_total_bytes=sum(r['bytes']for r in controls),endpoint_read_rows=readset['endpoint_complete_reads'],
  endpoint_metadata_rows=readset['endpoint_metadata'],endpoint_signature='endpoint(current_endpoint, actual_groups, read)',
  endpoint_pure=True,endpoint_model_or_native_execution=False,
  actual_materialization=None,full_SOURCE_admission=None,resource=packet['resource'],
  original22_population_retained=True,changes_from_prior22=['query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py','query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'],
  original17_relation=dict(unchanged=14,derived=3,added=5),
  runtime_before=K['runtime_before'],runtime_after=K['runtime_after'],factory_proof=K['factory_proof'],
  expected_binding_must_only_be_materialized_after_complete_output_readback=True)
 write('PRODUCER_CONTRACT.json',enc(contract))
 outfiles=[]
 for p in sorted(OUT.rglob('*')):
  if p.is_file():outfiles.append(dict(name=p.relative_to(OUT).as_posix(),**pin(p.read_bytes())))
 print(json.dumps(dict(status='PREPARED_ONLY_NOT_H_MATERIALIZED',files=len(outfiles),total_bytes=sum(r['bytes']for r in outfiles),
  integration=pin(new_i),task=pin(new_t),packet=pin(packet_bytes),binding=pin(binding_bytes),
  asset22_bytes=contract['asset_total_bytes'],control26_bytes=contract['all26_total_bytes'],
  endpoint_reads=len(endpoint_rows),integration_edits=len(i_edits),task_edits=len(t_edits)),sort_keys=True))
 return outfiles
if __name__=='__main__':main()
