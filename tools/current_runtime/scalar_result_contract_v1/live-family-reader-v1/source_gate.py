"""Complete immutable producer/reference/input admission before semantic review."""
import ast,copy,io,zipfile
from pathlib import PurePosixPath
from common import need,pin,gitsha,document,member_name
SOURCES={
 'observer.py':{'bytes':21678,'sha256':'74c4603b4c9cf55348992175fcb4fe94b3315950325c06bf7fa1941e51b84b2b'},
 'supervisor.py':{'bytes':8049,'sha256':'2a5a42e46259f51c5e33cc10b06052c6d8a3625ff963d0f9dd1a078532ef7a03'},
 'scalar-basis.py':{'bytes':12482,'sha256':'544a1f85803ece01dc940fd8074b93c36557dfc99643e579119f9a35cda67d2b'},
 'population.py':{'bytes':4613,'sha256':'f9414f008ac4699c9e88e451c16e58140d8b5395c82a59e799ecf8c5eac54eee'},
 'family-overlay.py':{'bytes':16409,'sha256':'200f2eee0bc02b685033ae348dd21332149be40f4082967c7b58e2a24577bd54'},
 'reference.zip':{'bytes':298778,'sha256':'e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182'},
 'heptatorch':{'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}}
INDICES={'original-observer':{'bytes':2285,'sha256':'af0020952028e89c1c0a0940cc5570c53dcf054a3fce0779c35d72328d48032b'},'owner-root':{'bytes':3773,'sha256':'8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'}}
CASE={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
ORACLE={'bytes':2163109,'sha256':'3716a101299f752ebe07323f0f60f0873143acc51e87a3443d360b5c88c250bb'}

def admit_sources(cap):
 request=cap.json('output/REQUEST.json');terminal=cap.json('output/TERMINAL.json')
 need(request['schema']=='heptatorch.scalar-result.live-family-actual-request.v1'and request['inner_seconds']==1500 and request['outer_seconds']==1800 and request['nice']==19 and request['aggregate4GiB_required']is True and request['local_address_space_limit_substitution']is False,'original formal1500/1800/aggregate4GiB/nice19 producer request')
 need(request['archive_cap']==12582912 and request['reserve']==4194304 and request['persistent_space_before']>=16777216 and request['stdin']=='closed /dev/null','unchanged original complete archive/disk/stdin controls')
 need(terminal['returncode']==0 and terminal['reaped']is True and terminal['EOF']=={'stdout':True,'stderr':True}and terminal['failure']is None and terminal['termination_actions']==[]and terminal['actual_inner_seconds']==1500 and terminal['actual_outer_seconds']==1800 and terminal['aggregate4GiB_required']is True and terminal['native_or_Torch_results_inherited']is False,'actual successful whole producer terminal and both stream EOFs')
 for name in('stdout','stderr'):
  raw=cap.get('output/'+name+'.bin',terminal['stream_pins'][name]);need(len(raw)==terminal['stream_bytes'][name],'whole original observer stream extent')
  if name=='stderr':need(not raw,'original observer stderr empty')
 inputs=request['inputs'];need(len(inputs)==46 and set(inputs)=={n for n in cap.census if n.startswith('inputs/')},'all and only46 complete actual producer inputs');paths={}
 for name,row in inputs.items():
  member_name(name);raw=cap.get(name,{k:row[k]for k in('bytes','sha256')});p=PurePosixPath(row['path']);need(p.is_absolute()and str(p)==row['path']and '..'not in p.parts,'canonical actual input path')
  need(row['path']not in paths and len(row['physical'])==5 and all(type(x)is int for x in row['physical'])and row['physical'][2]==len(raw),'distinct complete original physical input identities');paths[row['path']]={k:row[k]for k in('bytes','sha256')}
 for name,want in SOURCES.items():cap.get('inputs/'+name,want)
 for root,want in INDICES.items():
  prefix='inputs/'+root+'/';index=document(cap.get(prefix+'source-index.json',want));expected={prefix+'source-index.json'}|{prefix+member_name(n)for n in index['files']}
  need({n for n in inputs if n.startswith(prefix)}==expected and len(expected)==(14 if root=='original-observer'else 25),'entire original indexed closure with no missing or additional files')
  for name,identity in index['files'].items():cap.get(prefix+name,identity)
 watched=cap.json('output/native/INPUTS.json');need(watched=={row['path']:{k:row[k]for k in('bytes','sha256')}for name,row in inputs.items()if name not in('inputs/observer.py','inputs/supervisor.py')},'entire inner44 input map joins actual outer46 fixed inputs')
 arg=request['argv'];need(isinstance(arg[0],str)and PurePosixPath(arg[0]).is_absolute(),'actual absolute Python process entry');expected=arg[:1]+['-I','-S','-B',inputs['inputs/observer.py']['path']]
 for option,key in [('original-observer','original-observer/source-index.json'),('owner-root','owner-root/source-index.json'),('scalar-basis','scalar-basis.py'),('population','population.py'),('family-overlay','family-overlay.py'),('reference-archive','reference.zip'),('binary','heptatorch')]:
  path=inputs['inputs/'+key]['path'];path=str(PurePosixPath(path).parent)if option in('original-observer','owner-root')else path;expected+=['--'+option,path]
 expected+=['--output',str(PurePosixPath(request['cwd'])/'native'),'--require-aggregate-memory-max'];need(arg==expected,'whole real observer argv and every input role')
 need(request['environment_overrides']=={k:'1'for k in('PYTHONDONTWRITEBYTECODE','OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},'all original six exact environment overrides')
 return request,terminal
def reference(cap,proof):
 raw=cap.get('inputs/reference.zip',SOURCES['reference.zip']);members={}
 with zipfile.ZipFile(io.BytesIO(raw))as archive:
  for info in archive.infolist():
   name=member_name(info.filename);need(name not in members,'unique original reference members');body=archive.read(info);need(len(body)==info.file_size,'entire original reference member CRC/EOF');members[name]={'path':name,**pin(body),'git_blob_sha':gitsha(body),'CRC32':info.CRC};proof.add('whole-fixed-reference-member',members[name])
  need(len(members)==97,'all97 original actual reference members');a=archive.read('attempt-v3/EXPLICIT_CPP_CASES.json');b=archive.read('attempt-v3/CPP_OBSERVATIONS.json');need(pin(a)==CASE and pin(b)==ORACLE,'whole7398 original request and real C10 observation identities');cases,oracle=document(a),document(b)
 need(len(cases['rows'])==len(oracle['rows'])==7398 and cases['type_class_rows']==3888 and cases['payload_boundary_rows']==3510 and oracle['complete_EOF']is True and oracle['symbolic_value_evaluations']==0,'full real C10 population/EOF/zero symbolic evaluations');return cases,oracle
def explicit_boundary_plan(cap):
 original=cap.json('inputs/original-observer/cases.json');current=copy.deepcopy(original);boundary=current['protocol_boundaries'][-1]
 need(boundary=={'id':'unknown_opcode_61102','words':['61102','1','6','6','0','0','0','0'],'declared_protocol':{'status':4,'records':0}},'exact original pre-registration boundary')
 boundary['declared_protocol']={'status':0,'error':0,'value':6,'payload_bytes':0}
 expected={'original_full_plan':original,'current_full_plan':current,'exact_original_command_retained':boundary['words'],'old_R53_registry_and_plan_files_unchanged':True,'new_registration_range':[61102,61104],'new_unknown_refusal_command':[61105,1,6,6,0,0,0,0],'historical_boundary_identifier_retained':True,'all_original_25_per_family_Owner_refusals_unchanged':True}
 need(cap.json('output/native/EXPLICIT_CURRENT_SCALAR_BOUNDARY_PROFILE.json')==expected,'entire explicit current boundary plan including whole original inverse')
 need(current['family_controls']['selected']==[[5,5,217],[5,5,220]]and current['family_controls']['insert_before_labels']==['unselected-enable-leaf','first-gradient-data','modern-view-read']and len(current['interleaved_semantics'])==12 and len(current['protocol_boundaries'])==39,'unchanged original fixture denominator/insertions');return current
def source_relations(cap):
 original=cap.get('inputs/original-observer/native.py').decode();overlay=cap.get('inputs/family-overlay.py',SOURCES['family-overlay.py']).decode();observer=cap.get('inputs/observer.py',SOURCES['observer.py']).decode();tree=ast.parse(observer)
 edits=[node for node in tree.body if isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='EDITS'for t in node.targets)];need(len(edits)==1,'one source-defined original complete overlay relation');edits=ast.literal_eval(edits[0].value);back=overlay
 for before,after in reversed(edits):need(back.count(after)==1,'one exact full inverse site');back=back.replace(after,before)
 need(back==original and len(edits)==3,'whole original native observer recovered by all three declared edits')
 scalar=cap.get('inputs/scalar-basis.py',SOURCES['scalar-basis.py']).decode();population=cap.get('inputs/population.py',SOURCES['population.py']).decode();hs=scalar.index(' def exchange(commands,label):\n');he=scalar.index(' try:\n  Session=',hs);bs=scalar.index("  for q in cases['rows']:\n",he);be=scalar.index(' except BaseException:failure=',bs);helpers=scalar[hs:he];body=scalar[bs:be];moved='\n'.join(line[1:]if line.startswith(' ')else line for line in body.split('\n'))
 prefix="def complete_population(session,O,cases,DEADLINE):\n observed=[];settings=[];refusals=[];rollback=[];transitions=[];d=6\n O.population_state.update({'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals})\n"
 suffix=" return {'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals,'whole_protocol_definitions':protocol,'frames_observed_at_finish':len(session.trace)}\n";need(population==prefix+helpers+moved+suffix,'whole original population and helpers retain all source bytes except one explicit indentation level')
 expected={'original_native_utf8':original,'overlay_utf8':overlay,'edits':[[a,b]for a,b in edits],'whole_original_inverse':True,'original_population_utf8':body,'original_helpers_utf8':helpers,'complete_extracted_population_utf8':population,'complete_population_forward_inverse':True,'original_main_not_executed':True,'capture_parser_explicitly_bound_to_original_complete_Scalar_parser':SOURCES['scalar-basis.py']}
 need(cap.json('output/native/COMPLETE_SOURCE_RELATIONS.json')==expected,'whole observed producer source relation independently reconstructed')
def producer_report(cap):
 n=cap.json('output/native/REPORT.json');need(n['status']=='PASS_COMPLETE_NATIVE_SCALAR_BOTH_ORIGINAL_LIVE_FAMILIES'and n['error']is None and len(n['families'])==2,'both complete original live fixtures succeeded')
 expected={'native':SOURCES['heptatorch'],'source_overlay':SOURCES['family-overlay.py'],'complete_population':SOURCES['population.py'],'original_observer_index':INDICES['original-observer'],'original_Owner_index':INDICES['owner-root'],'original_scalar_capture_basis':SOURCES['scalar-basis.py'],'original_reference':SOURCES['reference.zip'],'original_cases':CASE,'actual_inner_deadline_seconds':1500,'aggregate4GiB_required':True,'address_space_limit_substitution_used':False,'diagnostic_only':False,'native_executed':True,'Torch_executed':False,'runtime_qualified':False,'production_registry_changed':False,'current_profile_old61102_boundary_now_registered_success':True,'new_unknown61105_refusals_per_family':3,'R53_original_profile_unchanged':True}
 need(all(n[k]==v for k,v in expected.items()),'whole source/reference/native/resource report roles and original profile preserved')
 for key in('resource_start','resource_end'):
  need(n[key]['nice']==19 and n[key].get('memory.max')=='4294967296','actual observer reports exact nice19 and aggregate MemoryMax4GiB')
 need(cap.json('output/native/START_LIMITS.json')==n['resource_start'],'whole start resource observation bound to report');return n
