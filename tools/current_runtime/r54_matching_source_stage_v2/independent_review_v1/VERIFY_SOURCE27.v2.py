"""Independent complete SOURCE27 identities, inverses, interfaces and genuine current64 source checks.
No H calls, no model/compiler/native, and no fabricated historical parser or delta state.
"""
import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/source/source-retry')
HERE=Path(__file__).parent
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
NAME='r54-matching-inspection-source-v2'
UNIT='heptatorch-r47-c188-'+NAME+'-followupv2.service'
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
LEDGER=dict(bytes=23072,sha256='dba8343fc7bb76eaa0769567baac3a11bd92188450c3c948d0c0e428374d126d')
LOCAL_LIMITS=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648)
BP='tools/current_runtime/build.py'
RP='tools/current_runtime/source/runtime.hepta'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k] for k in ('bytes','sha256')}
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pairs(xs):
 d={}
 for k,v in xs:need(k not in d,'unique JSON key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),'exec'),m.__dict__);return m
def full_row(path,b):return dict(path=str(path),**pin(b))
def functions(b):
 lines=b.splitlines(True);out={}
 for node in ast.parse(b).body:
  if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
   # Retain both original bind_c8fd definitions rather than collapsing same-name definitions.
   out[(node.name,node.lineno)]=b''.join(lines[node.lineno-1:node.end_lineno])
 return out
def source_inverse(v,label):
 a=v['before']['whole_utf8'].encode();z=v['after']['whole_utf8'].encode()
 need(pin(a)==ident(v['before']) and pin(z)==ident(v['after']),label+' full endpoint bytes')
 steps=v.get('edits');facts=[]
 if steps is not None:
  b=a
  for i,e in enumerate(steps):
   x=e.get('before_utf8',e.get('before')).encode();y=e.get('after_utf8',e.get('after')).encode()
   if 'input'in e:need(pin(b)==e['input'],label+' full before-step pin')
   if 'offset'in e:
    at=e['offset'];need(b[at:at+len(x)]==x,label+' exact byte offset')
   else:
    need(x and b.count(x)==1,label+' unique complete before fragment');at=b.index(x)
   before=b;b=b[:at]+y+b[at+len(x):]
   need(b[:at]+x+b[at+len(y):]==before,label+' entire immediate inverse')
   if 'output'in e:need(pin(b)==e['output'],label+' full after-step pin')
   facts.append(dict(ordinal=i+1,offset=at,before=pin(before),after=pin(b),removed=pin(x),inserted=pin(y)))
  need(b==z,label+' entire final after')
  for e,f in zip(reversed(steps),reversed(facts)):
   x=e.get('before_utf8',e.get('before')).encode();y=e.get('after_utf8',e.get('after')).encode();at=f['offset']
   need(pin(b)==f['after'] and b[at:at+len(y)]==y,label+' exact full reverse input')
   b=b[:at]+x+b[at+len(y):];need(pin(b)==f['before'],label+' exact full reverse output')
  need(b==a,label+' entire original recovered')
 else:
  # Metadata and independent producer handoffs contain both complete JSON/text endpoints.
  # Verify the claimed exact top-level diff when declared, without inventing missing step records.
  if 'changed_top_level_fields'in v:
   x,y=parse(a),parse(z);changed=sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))
   need(changed==v['changed_top_level_fields'],label+' exact complete JSON delta')
 return dict(path=label,before=pin(a),after=pin(z),full_steps=len(facts),steps=facts,metadata_or_producer_endpoints_only=steps is None)
def frozen_rows(v):
 rows={}
 def walk(x):
  if type(x)is dict:
   if {'path','bytes','sha256'}<=set(x):
    r={k:x[k]for k in ('path','bytes','sha256')}
    need(r['path']not in rows or rows[r['path']]==r,'one full identity per declared path');rows[r['path']]=r
   for y in x.values():walk(y)
  elif type(x)is list:
   for y in x:walk(y)
 walk(v);return rows

def main():
 started=time.monotonic_ns();cpu=time.process_time_ns()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 raw=(HERE/'FROZEN_SOURCE27_LEDGER.json').read_bytes();need(pin(raw)==LEDGER,'exact frozen SOURCE27 ledger')
 ledger=parse(raw);blobs={};files=[];syntax=[];inverse=[]
 for r in ledger['files']:
  p=ROOT/r['path'];b=p.read_bytes()
  need(pin(b)==ident(r) and gitsha(b)==r['git_blob_sha'],'entire immutable file '+r['path'])
  blobs[r['path']]=b;files.append(dict(path=r['path'],**pin(b),git_blob=r['git_blob_sha']))
  if r['path'].endswith('.py'):
   ast.parse(b,filename=r['path']);compile(b,r['path'],'exec');syntax.append(r['path'])
  if 'inverse'in r['path'].lower() and r['path'].endswith('.json'):
   v=parse(b)
   if type(v)is dict and all(k in v and type(v[k])is dict and 'whole_utf8'in v[k]for k in ('before','after')):
    inverse.append(source_inverse(v,r['path']))
 need(len(files)==ledger['file_count']==79 and sum(x['bytes']for x in files)==ledger['complete_bytes']==6912162,'all79 complete original bytes')
 stage={Path(k).name:b for k,b in blobs.items() if k.startswith('stage/')}
 manifest=parse(stage['CONTROL_MANIFEST.json']);need(set(stage)==set(manifest['files'])|{'CONTROL_MANIFEST.json'} and len(stage)==27,'complete27 exact control closure')
 for n,b in stage.items():
  if n!='CONTROL_MANIFEST.json':need(pin(b)==manifest['files'][n],'actual stage manifest '+n)
 need(manifest['resource']==RESOURCE and manifest['full_SOURCE_admission']is None,'unaltered total SOURCE resource and no qualification')
 need(stage['CURRENT_PHYSICAL_GATE.py']==(ROOT/'prepared/CURRENT_PHYSICAL_GATE.py').read_bytes(),'same installed and prepared physical gate')
 need(stage['CURRENT_TARGET_INTEGRATION.py']==(ROOT/'prepared/CURRENT_TARGET_INTEGRATION.py').read_bytes(),'same installed and prepared shared helper')
 gate_inverse=parse((ROOT/'prepared/PHYSICAL_GATE_WHOLE_INVERSE.json').read_bytes())
 before=gate_inverse['before']['whole_utf8'].encode();after=stage['CURRENT_PHYSICAL_GATE.py']
 need(len(before)==31568 and after==before+gate_inverse['append_utf8'].encode(),'all31568 original physical gate bytes are literal prefix')
 originaldefs=functions(before);all_defs=functions(after)
 need(all(all_defs[k]==b for k,b in originaldefs.items()),'every original physical function literal byte-preserved')
 # No target process starts at import; all production main guards retain __main__ checks.
 Shared=mod('_independent_source27_shared',stage['CURRENT_TARGET_INTEGRATION.py'],STAGE+'/CURRENT_TARGET_INTEGRATION.py')
 PG=mod('_independent_source27_pg',stage['CURRENT_PHYSICAL_GATE.py'],STAGE+'/CURRENT_PHYSICAL_GATE.py')
 Support=mod('_independent_source27_support',stage['CURRENT_SOURCE_SUPPORT.py'],STAGE+'/CURRENT_SOURCE_SUPPORT.py')
 Outer=mod('_independent_source27_outer',stage['RUN_SOURCE_CURRENT.py'],STAGE+'/RUN_SOURCE_CURRENT.py')
 Query=mod('_independent_source27_query',stage['PAGE_CURSOR_QUERY_INTEGRATION.py'],STAGE+'/PAGE_CURSOR_QUERY_INTEGRATION.py')
 Task=mod('_independent_source27_core_task',stage['CORE_GROUP_TASK_CURRENT.py'],STAGE+'/CORE_GROUP_TASK_CURRENT.py')
 IO=mod('_independent_source27_io',stage['AI_SOURCE_IO.py'],STAGE+'/AI_SOURCE_IO.py')
 q=parse(stage['CURRENT_STATIC_REQUEST.json']);ci=parse(stage['CURRENT_INPUTS.json']);cli=parse(stage['RUN_SOURCE_INPUTS.json']);settings=parse(stage['IO_BINDINGS.json']);core=parse(stage['CURRENT_ASSETS.json'])
 qcontract=parse((QUERY/'PRODUCER_CONTRACT.json').read_bytes());packet=parse(stage['PAGE_CURSOR_QUERY_INPUTS.json']);binding=parse(stage['QUERY_ASSET_UNIT_BINDING.json'])
 need(q['current_endpoint']==ci['current_endpoint']==settings['current_endpoint']==Outer.EP==packet['current_endpoint']==binding['current_endpoint']==qcontract['current_endpoint']==PG.MATCHING_BINDING_K['endpoint'],'all exact new matching endpoint consumers')
 need(Shared.K['source_index']==Query.K['source_index']==Outer.EP['source_index'] and Shared.K['original_index']==Query.K['original_index']==Outer.EP['original_index'],'new index and origin whole identities')
 need(Query.PRIOR_ENDPOINT_K['source_index']==PG.R54_ENDPOINT['source_index'] and Query.PRIOR_ENDPOINT_K['original_index']==PG.R54_ENDPOINT['original_index'],'all exact preserved c8fd endpoint consumers')
 need(Support.UNIT==Outer.UNIT==Task.UNIT==core['source_unit']==packet['unit']==binding['unit']==qcontract['unit']==cli['stage']['unit']==UNIT,'all exact current SOURCE unit bindings')
 need(packet['stage_name']==binding['stage_name']==qcontract['stage_name']==cli['stage']['name']==NAME,'all exact current stage names')
 need(ci['resource']==core['resource']==packet['resource']==binding['original_total_resource']==Support.RESOURCE==Outer.RESOURCE==Task.RESOURCE==RESOURCE,'all original180/2GiB resources')
 need(settings['stage_root']==STAGE and settings['source_output']==cli['proposal_output']==H+'/r54-matching-inspection-source-proposal-v2' and settings['actual_output']==H+'/r54-matching-inspection-source-actual-v2','exact stage/proposal/actual scopes')
 need(cli['stage']['timeout_seconds']==180 and cli['stage']['memory_max_bytes']==2147483648 and cli['stage']['command'][4]==STAGE+'/SOURCE_CURRENT.py','original actual SOURCE command authority')
 need(ci['source']==full_row(STAGE+'/SOURCE_CURRENT.py',stage['SOURCE_CURRENT.py']) and ci['support']==full_row(STAGE+'/CURRENT_SOURCE_SUPPORT.py',stage['CURRENT_SOURCE_SUPPORT.py']),'actual parent and support rows')
 for name,row in ci['modules'].items():
  target={'helper':'CURRENT_TARGET_INTEGRATION.py','core':'FULL_SEMANTIC_CORE_CURRENT.py','core_task':'CORE_GROUP_TASK_CURRENT.py','query':'PAGE_CURSOR_QUERY_INTEGRATION.py','query_task':'PAGE_CURSOR_QUERY_GROUP_TASK.py'}[name]
  need(ident(row)==pin(stage[target])==Outer.CONTROL_PINS[name],'whole imported module identity '+name)
 need(Outer.SOURCE_CURRENT==pin(stage['SOURCE_CURRENT.py']) and Outer.SUPPORT==pin(stage['CURRENT_SOURCE_SUPPORT.py']),'outer exact source/support')
 need(ident(ci['static_request'])==pin(stage['CURRENT_STATIC_REQUEST.json']) and q['helper']==ci['modules']['helper'] and q['physical_gate']==full_row(STAGE+'/CURRENT_PHYSICAL_GATE.py',stage['CURRENT_PHYSICAL_GATE.py']),'whole shared request and physical controller authority')
 need(Support.CORE_MANIFEST==ident(ci['core_assets'])==pin(stage['CURRENT_ASSETS.json']) and Support.QUERY_ASSET_REPORT==ident(ci['query_asset_manifest'])==pin(stage['QUERY_ASSET_UNIT_BINDING.json']),'full Core and Query manifests')
 need(IO.QUERY_PIN==pin(stage['PAGE_CURSOR_QUERY_INTEGRATION.py']) and settings['original_query']==ci['modules']['query'],'original IO loader exact current Query')
 need(pin((QUERY/'PAGE_CURSOR_QUERY_INPUTS.json').read_bytes())==pin(stage['PAGE_CURSOR_QUERY_INPUTS.json']) and pin((QUERY/'QUERY_ASSET_UNIT_BINDING.json').read_bytes())==pin(stage['QUERY_ASSET_UNIT_BINDING.json']),'independently frozen Query packet/binding entire equality')
 need(len(binding['assets'])==22 and sum(r['bytes']for r in binding['assets'].values())==592107 and qcontract['asset_total_bytes']==592107,'all22 real Query bytes')
 qrows=qcontract['all26_control_rows'];need(len(qrows)==26 and sum(r['bytes']for r in qrows)==1043317,'all26 unchanged role population complete byte sum')
 current={r['path']:r for r in settings['current_inputs']};need(len(current)==len(settings['current_inputs'])==347 and sum(r['bytes']for r in current.values())==settings['current_input_bytes']==157855999,'complete347 finite current read authority')
 for r in qrows+q['matching_revision']['endpoint_input_rows']:
  need(current.get(r['path'])==r,'exact Query/final read row in IO whitelist')
 for r in (q['matching_revision'][x]for x in ('original_request','original_helper','query_integration')):
  need(current.get(r['path'])==r,'exact additional endpoint controller in IO whitelist')
 for key in ('source_index','original_index','member_path_map','current_parent_index','current_composition'):
  need(current[Query.K[key]['path']]==Query.K[key],'all five required Support.take endpoint rows')
 need(settings['input_count']==1046 and settings['input_bytes']==249582537 and settings['directory_count']==169 and len(settings['closed_scope_counts'])==10,'all original1046 inputs and169/10 directory predicates retained')
 # Build the real236 byte fixture by executing only the already-frozen input loading prefix.
 # No parser/legacy/physical result is returned or synthesized by that prefix.
 fixture_raw=blobs['CHECK_SHARED_REBIND.v2.py'];Fixture=mod('_independent_real236_fixture',fixture_raw,ROOT/'CHECK_SHARED_REBIND.v2.py')
 body=next(n for n in ast.parse(fixture_raw).body if isinstance(n,ast.FunctionDef)and n.name=='main');prefix=[]
 for stmt in body.body:
  if isinstance(stmt,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='gr'for n in stmt.targets):break
  prefix.append(stmt)
 else:raise AssertionError('exact frozen real-byte fixture boundary')
 fn=ast.FunctionDef(name='load_real236',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=prefix+[ast.Return(value=ast.Call(func=ast.Name(id='locals',ctx=ast.Load()),args=[],keywords=[]))],decorator_list=[])
 tree=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));exec(compile(tree,'<whole real236 input prefix>','exec'),Fixture.__dict__)
 world=Fixture.load_real236();table=world['table'];reads=[]
 need(len(table)==236,'exact complete real236 fixture only')
 def read(path,row):
  need(str(path)==row['path'] and str(path)in table,'only actual full fixture bytes');b=table[str(path)];need(pin(b)==ident(row),'full original input pin');reads.append(dict(path=str(path),**pin(b)));return b
 guard_path=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py');guard_raw=guard_path.read_bytes()
 need(pin(guard_raw)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'complete original NoEffects')
 G=mod('_independent_original_noeffects',guard_raw,guard_path)
 with G.NoEffects()as guard:endpoint=Shared.load_endpoint(q,read)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','complete genuine production endpoint had no effects')
 need({r['path']:r for r in reads}=={r['path']:r for r in endpoint['matching_inspection_input_rows']},'all real production endpoint reads exact')
 need(len(endpoint['matching_inspection_input_rows'])==236 and endpoint['matching_inspection_lineage']['unchanged_members']==109 and len(endpoint['matching_inspection_lineage']['changed_members'])==1,'complete matching lineage and finite236 rows')
 need(all(current.get(r['path'])==r or r==q['physical_gate']for r in endpoint['matching_inspection_input_rows']),'actual endpoint read closure within IO or exact stage manifest')
 old=endpoint['original_current_endpoint']['after'];new=endpoint['after'];need(old['source82']==new['source82'] and len(old['source82'])==82,'all82 entire HIA/source bytes unchanged')
 # Execute the literal original builder function, not an approximate ABI-only check.
 # These are current-source checks only; no historical context is filled in.
 builder_raw=new['source82'][BP];M=mod('_independent_original18797_builder',builder_raw,Path(STAGE)/'inputs/tools/current_runtime/build.py')
 need(len(builder_raw)==18797 and dict(M.LIMITS)==dict(PG.LIMITS)==endpoint['index']['limits'],'entire original builder and all14 limits')
 manifest_name='tools/current_runtime/source/manifest.json'
 source_manifest=parse(new['source82'][manifest_name]);current_reads=[]
 virtual=HERE/'read-only-current64-source'
 def bind(path,digest):
  key='tools/current_runtime/source/'+Path(path).relative_to(virtual).as_posix();b=new['source82'][key]
  need(hashlib.sha256(b).hexdigest()==digest,'every original builder-bound complete current source');current_reads.append(dict(name=key,**pin(b)));return b
 with G.NoEffects()as guard:
  raw,units,summary=M.check_sources(source_manifest,virtual,bind)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','literal check_sources performed no writes/process/model')
 counts={k:summary[k]for k in ('functions','blocks','instructions')}
 need(counts==dict(functions=4470,blocks=44361,instructions=211340) and len(units)==64 and len(current_reads)==65,'actual whole4470 and original64 source results')
 external=sum(sum(n.decode()in p['imports']for n in M.CALL.findall(b))for e,b,p in units)
 instances=sum(len(p['definitions'])for e,b,p in units)
 need(external==26478 and instances==4498,'all actual original64 imported calls and physical instances')
 need(summary['complete_core_bodies_matched']==4470 and summary['global_exports']==4481,'all current complete body and provider population')
 # Missing local legacy roles remain explicit; no prior parser/delta fields were supplied.
 historical_rows=frozen_rows(q['construction']);available={p:pin(b)for p,b in table.items()}
 missing=[r for p,r in sorted(historical_rows.items())if p not in available or available[p]!=ident(r)]
 need(missing,'local fixture intentionally has no full historical construction authority')
 detail=dict(schema='r54.matching-inspection.independent-source27-complete-review.v1',status='PASS_EXACT_SOURCE27_INTERFACES_AND_GENUINE_CURRENT64_SOURCE_ONLY',ledger=LEDGER,all_files=files,whole_inverse_checks=inverse,AST_files=syntax,stage_files=27,stage_python_files=sum(n.endswith('.py')for n in stage),whole_original_gate_prefix=pin(before),preserved_original_physical_definitions=len(originaldefs),complete_new_gate=pin(after),matching_endpoint=Outer.EP,unit=UNIT,source_resource=RESOURCE,query_assets=dict(count=22,bytes=592107),query_final_roles=dict(count=26,bytes=1043317),IO_current_inputs=dict(count=347,bytes=157855999),IO_original_inputs=dict(count=1046,bytes=249582537,directories=169,closed_scopes=10),actual_endpoint_input_rows=endpoint['matching_inspection_input_rows'],actual_endpoint_ordered_reads=reads,actual_endpoint_unique_reads=len(table),actual_endpoint_lineage=endpoint['matching_inspection_lineage'],original_builder=dict(pin(builder_raw),function='check_sources',raw_runtime=pin(raw),actual_summary=summary,whole65_reads=current_reads,all14_limits=dict(M.LIMITS),imported_calls=external,physical_function_instances=instances,all82_old_new_source_bytes_equal=True),unavailable_historical_inputs=missing,full_old_current_physical_gate_executed=False,prior47_or_e09_context_fabricated=False,original_47_negative_control_driver_executed=False,SSA_guard_executed=False,declaration_guard_executed=False,CFG_guard_executed=False,SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,H_executed=False,full_SOURCE_admission=None,local_resource=LOCAL_LIMITS,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 output=HERE/'COMPLETE_REVIEW.v2.json';out=enc(detail)
 with output.open('xb')as f:f.write(out);f.flush();os.fsync(f.fileno())
 need(output.read_bytes()==out,'complete independent local review readback');signal.alarm(0)
 print(json.dumps(dict(status=detail['status'],files=len(files),full_inverse_files=len(inverse),full_source_inverse_steps=sum(r['full_steps']for r in inverse),stage_files=27,actual_current64=64,aggregate=counts,external=external,instances=instances,missing_historical_rows=len(missing),report=pin(out),elapsed_ns=detail['elapsed_ns'],cpu_ns=detail['cpu_ns']),sort_keys=True))
if __name__=='__main__':main()
