#!/usr/bin/env python3
"""Independently replay saved two-dtype nonempty physical-division artifacts.

No archived producer is executed. The original Memory decoder and the already
published independent wire/Owner-reader utilities are explicitly shared.
The original failed BF16 manual-layout diagnostic remains a failed diagnostic.
Only its recorded actual Torch observations supply numerical expectations.
"""
import argparse,ast,collections,hashlib,itertools,json,math,os,stat,struct,sys,textwrap,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=dict(bytes=37409,sha256='4f227341a78d304213e6726a0a760a71425c424dcf99df7c2bd3314ab5dd44a7')
FIXTURE=dict(bytes=22049,sha256='71a0d0c99dc45853f5c70e5b2bac4cf9ec3590c3d9dad287258a3543543eaaa9')
ACTUAL=dict(bytes=4856262,sha256='2937d56ec3c40cc0d7bbb8a720938fbeb9b6bf784b2f970fa6f609d3c010fcb9')
INPUTS={
 'references/bf16-physical36.json.gz':(35497,'fc402e6efb928f151fba8128fa7f06093cff04f416e31eb8def0aa727d492612'),
 'references/f16-physical36.json.gz':(35769,'14416a8630e32c7697211b61ea64883f65945176b3d4365486b3e70490c7fc71'),
 'source/owner_client.py':(9780,'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'),
 'source/owner_memory.py':(6156,'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'),
 'source/protocol.py':(4215,'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'),
 'special4_original.py':(25949,'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562')}
REFERENCES={
 5:('f16-physical36.json.gz',1600870,'a33f785669bc73d15f5617c762c01ef465250567840b253f0943eafcce96c23b','PASS_FIXED_TORCH_F16_PHYSICAL_DIVISION36_OBSERVATIONS_ONLY'),
 6:('bf16-physical36.json.gz',1596354,'46cb9b808a60b6cfef71f7ef34bbb860744b2ce3f7d2c72a4f469e0895bfaa75','FAIL')}

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,message):
 if not value:raise AssertionError(message)
def enc(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def same(a,b,message):need(enc(a)==enc(b),message)
def source_record(path):
 a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,'canonical own source');raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns');need(all(getattr(a,k)==getattr(b,k)for k in fields),'whole stable own source');return dict(**pin(raw),physical={k:getattr(a,k)for k in fields}),raw
def load_basis():
 record,raw=source_record(HERE/'basis-replay.py');same(pin(raw),BASIS,'complete published independent-reader basis')
 old="need(rank <= 64 and dtype == 5, 'whole actual Half descriptor')"
 new="need(rank <= 64 and dtype in (5, 6), 'whole actual two-byte typed descriptor')"
 text=raw.decode();need(text.count(old)==1 and new not in text,'one explicit two-dtype decoder guard extension');derived=text.replace(old,new,1)
 need(derived.replace(new,old,1).encode()==raw,'entire basis source inverse')
 defs=lambda s:{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 left,right=defs(text),defs(derived);need(set(left)==set(right)and {k for k in left if left[k]!=right[k]}=={'tensor'},'only decoded dtype guard changes; all other complete definitions retained')
 module=types.ModuleType('published_saved_wire_replay_basis');module.__file__=str(HERE/'basis-replay.py');exec(compile(derived,module.__file__,'exec'),module.__dict__)
 proof=dict(original=BASIS,derived=pin(derived.encode()),whole_inverse=True,changed_definitions=['tensor'],exact_old=old,exact_new=new,actual_dtype_checked_against_each_fixed_case=True,physical=record)
 return module,proof

def geometry(dtype,shape,strides,offset,storage):
 need(type(dtype)is int and dtype in(5,6),'explicit exact fixed-case dtype')
 return struct.pack('<'+'Q'*(4+2*len(shape)),dtype,len(shape),offset,storage,*shape,*strides)

def fixture_sources(inputs,root,c):
 actual=inputs.read(root/'physical72.py',FIXTURE).decode();raws={}
 for name,(size,sha)in INPUTS.items():raws[name]=inputs.read(root/name,dict(bytes=size,sha256=sha))
 original=raws['special4_original.py'].decode()
 def nested(text,name):
  function=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='native');found=[n for n in ast.walk(function)if isinstance(n,ast.FunctionDef)and n.name==name];need(len(found)==1,'one complete original predicate');return ast.dump(found[0],include_attributes=False)
 for name in('tensor','owner','call','create'):need(nested(actual,name)==nested(original,name),'original whole Owner predicate unchanged: '+name)
 begin='memory,raw=owner("all-public-and-graph-owned-objects-released")';old=original[original.index('            '+begin):original.index('            result=dict(case=case,status="PASS_FINITE_INLINE_VIEW_CLONE_LIFECYCLE"')];new=actual[actual.index('   # BEGIN ORIGINAL COMPLETE CLEANUP')+len('   # BEGIN ORIGINAL COMPLETE CLEANUP\n'):actual.index('   # END ORIGINAL COMPLETE CLEANUP')];need(textwrap.dedent(old)==textwrap.dedent(new),'entire original eight-table cleanup text unchanged')
 decoder=types.ModuleType('shared_original_owner_memory');exec(compile(raws['source/owner_memory.py'],str(root/'source/owner_memory.py'),'exec'),decoder.__dict__)
 reports={}
 for dtype,(name,size,sha,status)in REFERENCES.items():
  raw=c.gzip_whole(raws['references/'+name],size);same(pin(raw),dict(bytes=size,sha256=sha),'entire actual reference report');report=json.loads(raw);same(report['status'],status,'original reference verdict retained');need(len(report['cases'])==36,'all actual reference observations')
  same(report['reference']['git_version'],'d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','fixed reference revision');same(report['reference']['cpu_capability'],'AVX2','fixed AVX2');same(report['reference']['threads'],1,'fixed intraop threads');same(report['reference']['interop_threads'],1,'fixed interop threads')
  same(report['native_HIA_executed'],False,'reference never executed HIA');same(report['numerical_qualification_granted'],False,'reference report scope')
  if dtype==6:
   same(report['equalities'],dict(all_logical_and_physical_incoming_equal=True,all_logical_and_physical_leaf_grad_equal=False,all_actual_seed_and_leaf_storage_unchanged=True,all_incoming_versions_equal=True),'original failed BF16 manual-layout diagnostic preserved')
   need('complete actual fixed-source manual equality including Versions'in report['error'],'original BF16 diagnostic failure remains explicit')
  else:
   same(report['cases_count'],36,'complete actual Half reference');need(all(v is True for v in report['equalities'].values()),'complete original Half equalities')
  reports[dtype]=report
 return decoder,reports,dict(fixture=FIXTURE,shared_original_memory_decoder=INPUTS['source/owner_memory.py'],whole_original_nested_functions=['tensor','owner','call','create'],whole_original_cleanup_equal=True,reference_pins={str(k):dict(bytes=v[1],sha256=v[2],original_status=v[3])for k,v in REFERENCES.items()})

def plans(references):
 result=[]
 for dtype in(5,6):
  for index,row in enumerate(references[dtype]['cases']):
   shape,strides=row['layout']['shape'],row['layout']['stride'];positions=[sum(a*b for a,b in zip(coordinates,strides))for coordinates in itertools.product(*(range(n)for n in shape))]
   need(math.prod(shape)==row['size']==len(positions)==len(set(positions))==64,'complete finite injective input domain')
   same(row['all_relative_physical_addresses'],positions,'all actual physical addresses');same(row['physical_extent'],max(positions)+1,'full physical span including holes')
   for key in('actual_incoming_matches_manual','incoming_version_matches_manual','inputs_unchanged'):same(row[key],True,'original complete observation '+key)
   same(row['actual_incoming']['words'],row['actual_leaf_grad']['words'],'entire actual gradient value population');need(len(row['actual_retained_clone_gradients'])==2,'both actual retained gradients')
   result.append(dict(dtype=dtype,index=index,row=row,id='physical-div-d%d-row%02d'%(dtype,index),status=REFERENCES[dtype][3]))
 need(len(result)==72 and len({x['id']for x in result})==72,'entire ordered two-dtype population')
 return result

def make_case_class(c):
 class Case(c.ReplayCase):
  def __init__(self,inputs,actual,index,plan,saved,decoder):
   self.inputs,self.actual,self.index,self.plan,self.saved,self.decoder=inputs,actual,index,plan,saved,decoder;self.dtype=plan['dtype'];self.directory=actual/('case-%04d'%index)
   self.events=inputs.json(self.directory/'events.json');self.requests=c.frames(inputs.read(self.directory/'transport/requests.frames.bin'),b'HTOWNR01');self.responses=c.frames(inputs.read(self.directory/'transport/responses.frames.bin'),b'HTOWNS01');same(len(self.requests),22,'all22 complete requests');same(len(self.responses),22,'all22 complete responses')
   same(inputs.json(self.directory/'result.json'),saved,'whole original per-case and aggregate result equality');self.position=self.frame=0;self.owner_records=[];self.frame_records=[];self.cache={};self.owner_inputs={};self.last_owner=None
  def observe(self,token):
   value=super().observe(token);same(value['descriptor_words'][72],self.dtype,'actual dtype equals the independently fixed case');return value
  def create(self,label,shape,strides,offset,raw):
   geo=geometry(self.dtype,shape,strides,offset,len(raw)//2);value=self.call(label,(147,1,1,geo,len(geo),raw,len(raw),0));c.exact_int(value,1);return value
  def check_tensor(self,actual,expected,label):
   same(actual['descriptor_words'][72],self.dtype,label+' dtype');same(actual['shape'],expected['shape'],label+' shape');same(actual['strides'],expected['stride'],label+' strides');same(actual['physical_offset'],expected['storage_offset'],label+' offset')
   same(actual['hex'],c.pack_words(expected['words']).hex(),label+' every logical word');same(actual['full_storage_hex'],c.pack_words(expected['physical_words']).hex(),label+' every physical word');same(len(bytes.fromhex(actual['full_storage_hex'])),expected['storage_bytes'],label+' storage extent');same(actual['version'],expected['version'],label+' original actual Version')
  def run(self):
   planned,saved,expected=self.plan,self.saved,self.plan['row'];same(saved['id'],planned['id'],'complete fixed case names/order');same(saved['dtype'],self.dtype,'exact saved dtype');same(saved['population'],self.dtype,'original population');same(saved['original_reference_row'],planned['index'],'original row index');same(saved['original_reference_status'],planned['status'],'original reference verdict including FAIL');same(saved['reference'],expected,'entire actual reference row, all manual diagnostics preserved');same(saved['status'],'PASS_PHYSICAL_DIVISION_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE','original case status')
   layout=expected['layout'];shape,strides,offset=layout['shape'],layout['stride'],layout['offset'];leaf_spec=expected['leaf'];leaf_raw=c.pack_words(leaf_spec['physical_words']);leaf=self.create('leaf',shape,strides,offset,leaf_raw);original_leaf=self.observe(leaf);self.check_tensor(original_leaf,leaf_spec,'whole original leaf including holes')
   seed_spec=expected['seed'];seed_raw=c.pack_words(seed_spec['physical_words']);seed=self.create('holey-seed',seed_spec['shape'],seed_spec['stride'],seed_spec['storage_offset'],seed_raw);original_seed=self.observe(seed);self.check_tensor(original_seed,seed_spec,'whole original holey seed')
   self.call('enable-grad',(202,1,1,leaf));geo=geometry(self.dtype,shape,strides,offset,len(leaf_raw)//2);view=self.call('nonempty-direct-view',(211,1,1,leaf,geo,len(geo),0,0));c.exact_int(view,1);initial_view=self.observe(view);self.check_tensor(initial_view,leaf_spec,'complete original nonempty alias')
   current=view;clones=[];clone_values=[];readonly=[]
   for depth in range(2):
    current=self.call('clone-%d'%depth,(60020,1,1,current,0,0,0,0));c.exact_int(current,1);clones.append(current);value=self.observe(current);same(value['hex'],original_leaf['hex'],'complete actual clone values');same(value['shape'],shape,'complete clone axes');clone_values.append(value)
    self.call('retain-%d'%depth,(60025,1,8,current,0,0,0,0));start=len(self.owner_records);same(self.call('retained-query-%d'%depth,(60025,1,9,current,0,0,0,0)),1,'original retained flag query')
    before,after=self.owner_records[start:];same({k:before[k]for k in('sha256','bytes')},{k:after[k]for k in('sha256','bytes')},'all original Owner bytes unchanged by retained query');readonly.append(dict(before=before,after=after))
   same(self.call('backward',(60025,1,2,current,seed,1,0,0)),1,'original actual retained backward reply')
   observed=[];held=[];wanted=[expected['actual_leaf_grad'],*expected['actual_retained_clone_gradients']]
   for gradient_index,target in enumerate([leaf,*clones]):
    family=60020 if gradient_index==0 else 60025;token=self.call('gradient-%d'%gradient_index,(family,1,3,target,0,0,0,0));c.exact_int(token,1);held.append(token);actual=self.observe(token);self.check_tensor(actual,wanted[gradient_index],'full actual gradient %d'%gradient_index);observed.append(actual)
   same(observed,saved['gradients'],'complete three gradient Owner descriptor/object results')
   final_leaf=self.observe(leaf);self.check_tensor(final_leaf,leaf_spec,'whole unchanged leaf');same(final_leaf,saved['final_leaf'],'all final leaf Owner fields')
   final_seed=self.observe(seed);self.check_tensor(final_seed,seed_spec,'whole unchanged seed');same(final_seed,saved['final_seed'],'all final seed Owner fields')
   final_view=self.observe(view);self.check_tensor(final_view,leaf_spec,'whole unchanged view');same(final_view,saved['final_view'],'all final view Owner fields')
   for i,token in enumerate(reversed(held)):self.call('release-held-%d'%i,(147,1,5,token,0,0,0,0))
   for i,token in enumerate(reversed(clones)):self.call('release-clone-%d'%i,(60025,1,7,token,0,0,0,0))
   self.call('release-view',(211,1,4,view,0,0,0,0));self.call('release-leaf',(211,1,4,leaf,0,0,0,0));self.call('release-seed',(147,1,5,seed,0,0,0,0));final=self.owner('all-public-and-graph-owned-objects-released');counts,pages=c.cleanup(final,self.decoder)
   same(counts,saved['final_live_object_counts'],'all eight complete object tables');same(pages,saved['final_descriptor_arena_pages'],'complete descriptor page ownership');same(saved['all_public_and_autograd_objects_released'],True,'original complete cleanup');same(saved['actual_native_executed'],True,'original actual execution indicator');same(saved['frames'],22,'original complete frame count')
   need(self.position==len(self.events)==78 and self.frame==22 and len(self.owner_records)==56,'exact full event/frame/Owner populations')
   ledger=self.inputs.json(self.directory/'transport/transport.json');c.exact_int(ledger['pid'],1);same(ledger['executable_sha256'],c.NATIVE['sha256'],'same exact original native image');same(ledger['exit_code'],0,'original native exit');same(ledger['frames'],22,'all original ledger frames');same(ledger['responses_before_stdin_eof'],True,'original response-before-EOF property')
   same(ledger['rows'],[dict(frame=i+1,pid=ledger['pid'],response_bytes=len(raw),stdin_open=True)for i,raw in enumerate(self.responses)],'whole ordered original transport ledger')
   need({p.name for p in self.directory.iterdir()}=={'events.json','result.json','transport'}and {p.name for p in(self.directory/'transport').iterdir()}=={'requests.frames.bin','responses.frames.bin','transport.json'},'bidirectional complete successful case file population')
   return dict(id=planned['id'],dtype=self.dtype,reference_row=planned['index'],original_reference_status=planned['status'],entire_reference_row=pin(enc(expected)),frames=self.frame_records,owner_observations=self.owner_records,owner_inputs=self.owner_inputs,original_leaf=original_leaf,final_leaf=final_leaf,original_seed=original_seed,final_seed=final_seed,initial_view=initial_view,final_view=final_view,clone_values=clone_values,readonly_owner_checks=readonly,gradients=observed,cleanup_counts=counts,descriptor_arena_pages=pages,original_pid=ledger['pid'],logical_gradient_words=sum(len(v['words'])for v in wanted),physical_gradient_words=sum(len(v['physical_words'])for v in wanted),all_complete_fields_equal=True)
 return Case

def run(inputs,root,c,decoder,references):
 native=root/'native';base=native/'full72';actual=base/'actual';report=inputs.json(actual/'report.json',ACTUAL);bound=inputs.json(base/'report.json');request=inputs.json(base/'request.json');terminal=inputs.json(base/'terminal.json')
 same(bound['original_request'],request,'entire original bound request');same(bound['terminal'],terminal,'entire original bound terminal');same(request['population'],'full72','original full population');same(request['child_timeout_seconds'],3600,'original whole deadline')
 expected_argv=['/usr/bin/python3','-I','-S','-B',request['fixture'],'--population','full72','--binary',request['binary'],'--output',request['output']+'/actual'];same(request['argv'],expected_argv,'full reconstructed original argv');same(terminal['argv'],expected_argv,'full original executed argv');need(request['fixture'].endswith('/source/fixture/physical72.py')and request['binary']==request['cold']+'/native/heptatorch','original executable/source paths')
 for k,v in(('exit_code',0),('timed_out',False),('stdout_EOF',True),('stderr_EOF',True)):same(terminal[k],v,'original terminal '+k)
 for name in('stdout','stderr'):same(pin(inputs.read(base/name)),terminal[name],'complete original '+name)
 same(terminal['stderr']['bytes'],0,'original stderr empty');before=inputs.read(base/'binding-before.json',c.BINDING);after=inputs.read(base/'binding-after.json',c.BINDING);need(before==after,'entire original cold binding unchanged');same(bound['binding_before'],c.BINDING,'whole before binding pin');same(bound['binding_after'],c.BINDING,'whole after binding pin');same(bound['whole_binding_equal'],True,'original complete binding equality')
 same(bound['native'],c.NATIVE,'bound exact original native image');same(report['native'],c.NATIVE,'actual exact original native image');same(bound['report'],ACTUAL,'whole actual report identity');same(report['source'],FIXTURE,'whole actually executed fixture');same(bound['status'],'PASS_BOUND_FULL72_NATIVE_REFERENCE_GATE','original bound verdict');same(report['status'],'PASS_FULL72_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE','original actual verdict')
 for k,v in(('cases',72),('planned_cases',72),('planned_backward_calls',72),('frames',1584),('owner_snapshots',4032),('complete_owner_files',1381),('complete72_reference_population_passed',True)):same(report[k],v,'original finite denominator/scope '+k)
 same(bound['cases'],72,'bound case denominator');same(bound['complete72_qualified'],True,'bound exact population scope');same(report['reference_populations'],{'5':36,'6':36},'both original dtype populations');same(report['failures'],[],'no omitted original failed cases')
 for k in('whole_original_owner_predicates_preserved','all_unique_owner_payloads_completely_reread','actual_native_executed'):same(report[k],True,'original complete field '+k)
 for k in('Torch_executed','original_special4_replaced','original876_or_joint35_qualification_granted','complete_fixed_reference_environment_verified_here','full_pytorch_rewrite_complete'):same(report[k],False,'original qualification boundary '+k)
 need(set(report['inputs'])==set(INPUTS),'all original source/reference inputs')
 for name,(size,sha)in INPUTS.items():
  row=report['inputs'][name];actual_input=inputs.records[str((native/'source/fixture'/name).relative_to(root))];same({k:row[k]for k in('bytes','sha256','mode')},{k:actual_input[k]for k in('bytes','sha256','mode')},'all restored original source bytes and modes');same({k:row[k]for k in('bytes','sha256')},dict(bytes=size,sha256=sha),'complete original fixed source pin');need(row['physical']['st_size']==size and row['physical']['st_nlink']==1 and stat.S_IMODE(row['physical']['st_mode'])==row['mode'],'original physical source metadata')
 plan=plans(references);need(len(report['results'])==72,'all original result rows');need({p.name for p in actual.iterdir()}=={'case-%04d'%i for i in range(72)}|{'owners','report.json','progress.json','owner-snapshots.json'},'complete actual root file population')
 cls=make_case_class(c);results=[];snapshots=[];owners={}
 for index,(planned,saved)in enumerate(zip(plan,report['results'])):
  case=cls(inputs,actual,index,planned,saved,decoder);proof=case.run();results.append(proof);snapshots.extend(case.owner_records)
  for key,value in case.owner_inputs.items():
   if key in owners:same(owners[key],value,'whole duplicate Owner input')
   else:owners[key]=value
  del case
 same(snapshots,inputs.json(actual/'owner-snapshots.json'),'all original4032 Owner records in exact order');need({p.name for p in(actual/'owners').iterdir()}=={k+'.bin.gz'for k in owners},'all and only actual Owner payload files');same(len(owners),1381,'all actual unique Owner payloads');same(sum(v['raw']['bytes']for v in owners.values()),964653120,'all original unique decoded Owner bytes');same(sum(r['bytes']for r in snapshots),report['owner_logical_bytes'],'all observed Owner byte counts');same(inputs.json(actual/'progress.json'),dict(cases_completed=72,failures=[],frames=1584),'complete original progress')
 return dict(cases=72,original_backwards=72,wire_frames=1584,owner_observations=len(snapshots),owner_observed_bytes=sum(r['bytes']for r in snapshots),unique_owner_files=len(owners),unique_owner_payload_bytes=sum(v['raw']['bytes']for v in owners.values()),logical_gradient_words=sum(x['logical_gradient_words']for x in results),physical_gradient_words=sum(x['physical_gradient_words']for x in results),original_reference_verdicts={str(k):REFERENCES[k][3]for k in(5,6)},original_failed_BF16_manual_layout_diagnostic_preserved=True,actual_Torch_gradient_observations_used_in_full=True,cases_replayed=results)

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure readback with assertions');a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 own,own_raw=source_record(Path(__file__).resolve())
 def audit(event,values):
  need(event not in('subprocess.Popen','os.fork','os.forkpty','os.exec','os.posix_spawn','os.system'),'no child/native execution in saved replay')
  if event=='import':need(str(values[0]).split('.')[0]not in('torch','numpy'),'no numerical reference import')
 sys.addaudithook(audit);c,basis_proof=load_basis();inputs=c.Inputs(a.archive_root);decoder,references,source_proof=fixture_sources(inputs,a.archive_root/'native/source/fixture',c);result=run(inputs,a.archive_root,c,decoder,references);inputs.recheck();same(source_record(Path(__file__).resolve())[0],own,'own executed source unchanged');same(source_record(HERE/'basis-replay.py')[0],basis_proof['physical'],'whole published reader basis unchanged')
 report=dict(schema='heptatorch.typed-physical72.independent-saved-replay.v1',status='PASS_COMPLETE_72_INDEPENDENT_SAVED_PHYSICAL_AND_PROTOCOL_REPLAY',archive_root=str(a.archive_root),native_identity=c.NATIVE,actual_report=ACTUAL,original_complete_binding=c.BINDING,source_proof=source_proof,shared_reader_basis=basis_proof,executed_reader=own,result=result,complete_checked_inputs=inputs.records,complete_input_reads=inputs.reads,all_input_bytes_modes_physical_identities_unchanged=True,native_or_Torch_reexecuted=False,shared_original_owner_byte_decoder=True,shared_published_wire_replay_utilities=True,independent_numerical_oracle=False,saved_actual_reference_is_numerical_expectation=True,elapsed_seconds=time.monotonic()-start)
 raw=json.dumps(report,sort_keys=True,indent=2,allow_nan=False).encode()+b'\n';(a.output/'report.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],report=pin(raw),checked_files=len(inputs.records),elapsed_seconds=report['elapsed_seconds'],cases=72,frames=1584,owners=len(result['cases_replayed'])*56),sort_keys=True),flush=True)
if __name__=='__main__':main()
