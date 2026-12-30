"""Check the exact unbound production factory without fabricating source success."""
import ast,copy,hashlib,json,os,re,runpy,subprocess,sys,time
from pathlib import Path
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 started=time.monotonic();F=runpy.run_path(str(W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'))
 assets={n:(W/'factory-inputs'/n).read_bytes()for n in F['INPUT_PINS']}
 files,contract=F['derive'](assets);P=W/'unbound'
 assert set(files)=={p.relative_to(P).as_posix()for p in P.rglob('*')if p.is_file()}
 assert all((P/n).read_bytes()==b for n,b in files.items())
 q=json.loads(files['REQUEST.unbound.json']);launch=json.loads(files['LAUNCH.unbound.json'])
 assert q['ready']is False and q['source_index']is None and q['source_preparation_report']is None and q['actual_source_job']is None
 assert contract['actual_cold']is None and contract['actual_native']is None and contract['original112_native_qualification']is None
 assert launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==0 and launch['env']=={}
 failures=[]
 def reject(name,call):
  try:call()
  except(AssertionError,ValueError,KeyError,TypeError,UnicodeError)as e:
   failures.append(dict(name=name,type=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted '+name)
 for n in assets:
  altered=dict(assets);altered[n]=altered[n]+b'\n';reject('complete pinned factory input changed: '+n,lambda a=altered:F['derive'](a))
 missing=dict(assets);del missing['PARENT_SUPERVISED_ORIGINAL65.py'];reject('missing complete original controller',lambda:F['derive'](missing))
 extra=dict(assets);extra['unexpected']=b'';reject('extra factory input',lambda:F['derive'](extra))
 reject('partial actual evidence cannot bind',lambda:F['derive'](assets,{'report':b'{}'}))
 reject('empty six-record evidence cannot bind',lambda:F['derive'](assets,{k:b''for k in('report','handoff','source_index','start','status','streams')}))
 SB=runpy.run_path(str(P/'COMPLEX_COPY_SOURCE_BINDING.py'));reads=[];inventories=[]
 def no_read(e):reads.append(e);raise AssertionError('unexpected external read')
 def no_inventory(*args):inventories.append(args);raise AssertionError('unexpected directory observation')
 for key,value in [('ready',False),('ready',True),('source_index',json.loads(assets['CURRENT_SOURCE_INDEX.json']))]:
  bad=copy.deepcopy(q);bad[key]=value;before=len(failures)
  reject('unbound source gate before IO: '+key+'/'+str(value)[:5],lambda b=bad:SB['verify_inputs'](no_read,b,no_inventory))
  assert len(failures)==before+1 and failures[-1]['message']=='genuine complete complex-copy preparation must be bound before any read'
 assert not reads and not inventories
 inv=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json']);original=assets['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];current=files['SUPERVISED_ORIGINAL65.py']
 F['verify_cumulative'](original,current,copy.deepcopy(inv));assert len(inv['edits'])==71
 parent=json.loads(assets['PARENT_COMPLETE_CONTROLLER_INVERSE.json']);assert inv['edits'][:61]==parent['edits']
 for label,change in [('offset',lambda x:x['edits'][-1].update(offset=x['edits'][-1]['offset']+1)),('original_body',lambda x:x['edits'][0].update(before_utf8=x['edits'][0]['before_utf8']+' ')),('core_block',lambda x:x['preserved_blocks'][1].update(whole_utf8=x['preserved_blocks'][1]['whole_utf8']+' '))]:
  b=copy.deepcopy(inv);change(b);reject('cumulative inverse rejects '+label,lambda b=b:F['verify_cumulative'](original,current,b))
 assert files['COMPLEX_COPY_SOURCE_BINDING.py'].startswith(assets['PARENT_SOURCE_BINDING.py'])
 assert files['TOOL_AUTHORITY.py']==assets['TOOL_AUTHORITY.py']
 protected=[]
 for b in inv['preserved_blocks']:
  raw=b['whole_utf8'].encode();assert original.count(raw)==current.count(raw)==1 and pin(raw)==b['identity'];protected.append(dict(identity=pin(raw),original_offset=original.index(raw),current_offset=current.index(raw)))
 source_actual=W.parent.parent/'precision-copy112-supervised65-v1/actual-source/REPORT.json'
 actual_raw=source_actual.read_bytes();oldq=json.loads(assets['PARENT_REQUEST.ready.json']);assert pin(actual_raw)=={k:oldq['source_preparation_report'][k]for k in('bytes','sha256')}
 actual=json.loads(actual_raw);extra={'materialization_resource','runtime_input_readback','all_outputs_whole_readback','output_rows'};proof={k:v for k,v in actual.items()if k not in extra}
 old_actual_check=SB['verify_actual_complex_copy_preparation'](actual,proof,actual['output_rows'])
 variants=[]
 bad=copy.deepcopy(actual);bad['runtime_input_readback'].pop();variants.append(('missing actual read',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][0]['version']['st_size']+=1;variants.append(('file extent changed',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][0]['version']['st_ino']=True;variants.append(('boolean inode',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][-1]['version']['st_ctime_ns']+=1;variants.append(('terminal version changed',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][0],bad['runtime_input_readback'][1]=bad['runtime_input_readback'][1],bad['runtime_input_readback'][0];variants.append(('read order changed',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][0]['result']['sha256']='0'*64;variants.append(('read whole SHA changed',bad))
 bad=copy.deepcopy(actual);bad['materialization_resource']['cpu_seconds']+=1;variants.append(('budget changed',bad))
 bad=copy.deepcopy(actual);bad['full_SOURCE_admission']=True;variants.append(('qualification invented',bad))
 bad=copy.deepcopy(actual);bad['output_rows'].pop(next(iter(bad['output_rows'])));variants.append(('output removed',bad))
 for label,bad in variants:reject('actual-read validator: '+label,lambda b=bad:SB['verify_actual_complex_copy_preparation'](b,proof,actual['output_rows']))
 before_exists=os.path.lexists(q['output'])
 result=subprocess.run([sys.executable,'-I','-S','-B',str(P/'SUPERVISED_ORIGINAL65.py')],input=files['REQUEST.unbound.json'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5,check=False)
 assert result.returncode==1 and not result.stdout and b'AssertionError'in result.stderr and os.path.lexists(q['output'])==before_exists
 assert b'assert q["ready"]is True'in result.stderr
 (W/'UNBOUND_CONTROLLER.stdout').write_bytes(result.stdout);(W/'UNBOUND_CONTROLLER.stderr').write_bytes(result.stderr)
 patch=json.loads((W.parent/'logical-not-complex-copy-source110-v1/prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
 function_changes=[]
 for name,r in sorted(patch['functions'].items()):
  a=r['before_utf8'].encode();b=r['after_utf8'].encode();assert pin(a)==r['before']and pin(b)==r['after']
  before=dict(blocks=len(re.findall(rb'^block ',a,re.M)),instructions=a.count(b' = '));after=dict(blocks=len(re.findall(rb'^block ',b,re.M)),instructions=b.count(b' = '))
  function_changes.append(dict(name=name,owner='scan3920v1_08',before=r['before'],after=r['after'],before_counts=before,after_counts=after,delta={k:after[k]-before[k]for k in before}))
 assert sum(x['delta']['instructions']for x in function_changes)==29 and sum(x['delta']['blocks']for x in function_changes)==2
 capacity=dict(schema='r54.complex-copy.source-capacity-scope.v1',source_functions=4470,source_blocks=44425,source_instructions=211740,whole_function_changes=function_changes,whole_file_changes=[dict(path=n,before=r['before'],after=r['after'])for n,r in sorted(patch['files'].items())],parent_copy112_native_size=None,original_image_limit=16777216,last_f7ec_native_bytes=16773120,last_f7ec_headroom_bytes=4096,new_machine_code_size=None,new_native_image_size=None,actual_new65_required=True,code_size_inferred_from_IR=False,original14_limits=q['limits'])
 (W/'CAPACITY_SCOPE.json').write_bytes(enc(capacity))
 report=dict(schema='r54.complex-copy.original65-unbound-local-check.v1',status='PASS_COMPLETE_UNBOUND_FACTORY_AND_ORIGINAL_PREDICATES',factory=pin((W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py').read_bytes()),inputs={n:pin(b)for n,b in assets.items()},outputs={n:pin(b)for n,b in files.items()},original_source_verifier_prefix=pin(assets['PARENT_SOURCE_BINDING.py']),all_original61_edits_retained=True,cumulative71_edits_replayed=True,complete_original_compute_blocks=protected,tool_authority_whole_bytes_unchanged=True,original64_compiler_one_linker_block_unchanged=True,original14_limits=q['limits'],negative_count=len(failures),negative_results=failures,unbound_gate_external_reads=0,unbound_gate_directory_observations=0,exact_controller_unbound_process=dict(argv=[sys.executable,'-I','-S','-B',str(P/'SUPERVISED_ORIGINAL65.py')],exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),output_directory_state_unchanged=True),actual_read_validator_positive_scope='Existing genuine copy112 parent only; no current complex-copy actual report was fabricated or supplied.',actual_read_validator_parent=oldq['source_preparation_report'],actual_read_validator_parent_result=old_actual_check,current_source_actual_bound=False,new_source_index=None,new_source_report=None,new_source_job=None,new_cold=None,new_native=None,original112_native_qualification=None,H_operations=0,compiler_linker_native_processes=0,elapsed_seconds=time.monotonic()-started)
 (W/'LOCAL_UNBOUND_CHECK.json').write_bytes(enc(report));print(json.dumps({k:report[k]for k in('status','negative_count','unbound_gate_external_reads','current_source_actual_bound','elapsed_seconds')},sort_keys=True))
if __name__=='__main__':main()
