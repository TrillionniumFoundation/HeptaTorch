"""Freeze SOURCE27 retry installation from the exact Path-corrected installer.

No H operation or SOURCE/model execution. Every new controller edit is retained
with complete intermediate hashes and a whole inverse to the original helper.
"""
import ast,base64,copy,hashlib,json,os,zlib
from pathlib import Path
HERE=Path(__file__).parent
OUT=HERE/'install'
SOURCE=HERE.parent
TOTAL=SOURCE/'source-total'
INTEGRATION=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
OLD=INTEGRATION/'original-stage'
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
AUDIT=H+'/r54-matching-inspection-source-materialization-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=str(path),**pin(b))
def read(p):return Path(p).read_bytes()
def write(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable prepared output '+n)
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole prepared output readback');return row(p,b)
def source_defs(b):
 lines=b.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 preload_raw=read(HERE/'PRELOAD_COMPLETE_INPUTS.json');preload=json.loads(preload_raw)
 need(pin(preload_raw)==dict(bytes=959248,sha256='8978f9b2483f8bf5daded0188599e4460d97a863baa72a020babb5d4d263c4cd'),'whole frozen11 input package')
 bundle_raw=read(HERE/'SOURCE_INSTALL_BUNDLE.decoded.json');bundle=json.loads(bundle_raw)
 need(pin(bundle_raw)==preload['bundle']['decoded'],'exact frozen control bundle')
 combined=b''.join(read(HERE/'preload'/Path(e['path']).name)for e in preload['bundle']['parts'])
 need(pin(combined)==preload['bundle']['base64'],'whole ordered eight-part base64')
 compressed=base64.b64decode(combined,validate=True);need(pin(compressed)==preload['bundle']['compressed']and zlib.decompress(compressed)==bundle_raw,'full original compressed inverse')
 stage={n:s.encode()for n,s in bundle['stage'].items()};proofs=bundle['proofs'];contract_raw=bundle['query_contract'].encode();contract=json.loads(contract_raw)
 need(len(stage)==27 and len(proofs)==18,'complete27 controls and18 whole inverse artifacts')
 need(all(read(HERE/'stage'/n)==b for n,b in stage.items())and read(QUERY/'PRODUCER_CONTRACT.json')==contract_raw,'exact frozen stage and independent Query v2 contract')
 handoff=json.loads(read(HERE/'SOURCE_STAGE_HANDOFF.prepared.json'))
 need(handoff['stage']==STAGE and handoff['complete_files']==27 and handoff['current_input_bytes']==157855999,'fixed retry stage identity')
 oldm=json.loads(read(OLD/'CONTROL_MANIFEST.json'));oldnames=set(oldm['files'])|{'CONTROL_MANIFEST.json'}
 oldrows={n:row(H+'/r54-c8fd-source-controls-v5/'+n,read(OLD/n))for n in sorted(oldnames)}
 shared={'CURRENT_TARGET_INTEGRATION.py':row(H+'/R54_C8FD_CURRENT_TARGET_INTEGRATION.v1.py',read(TOTAL/'ORIGINAL_SHARED_HELPER.py')),'CURRENT_STATIC_REQUEST.json':row(H+'/R54_C8FD_CURRENT_STATIC_REQUEST.v1.json',read(INTEGRATION/'ORIGINAL_STATIC_REQUEST.json'))}
 physical=row(H+'/R54_C8FD_CURRENT_PHYSICAL_GATE.v1.py',read(HERE/'inputs/ORIGINAL_CURRENT_PHYSICAL_GATE.py'))
 actual_paths={'client_report':(TOTAL/'ACTUAL_CLIENT_REPORT.json',H+'/r54-matching-inspection-client-inputs-v1/REPORT.json'),'client_handoff':(TOTAL/'ACTUAL_CLIENT_HANDOFF.json',H+'/r54-matching-inspection-client-inputs-v1/HANDOFF.json'),'source110_report':(TOTAL/'ACTUAL_SOURCE110_REPORT.json',H+'/r54-matching-inspection-source110-v1/REPORT.json'),'source110_handoff':(TOTAL/'ACTUAL_SOURCE110_HANDOFF.json',H+'/r54-matching-inspection-source110-v1/HANDOFF.json'),'query_report':(HERE/'ACTUAL_QUERY_REPORT.json',H+'/r54-matching-inspection-query-source-controls-v2/MATERIALIZATION_REPORT.json')}
 actual={k:row(h,read(p))for k,(p,h)in actual_paths.items()}
 cr=json.loads(read(actual_paths['client_report'][0]));sr=json.loads(read(actual_paths['source110_report'][0]));qr=json.loads(read(actual_paths['query_report'][0]))
 need(pin(read(actual_paths['client_report'][0]))==dict(bytes=952263,sha256='81f8abc6d6995efbe9cb9eaf70774545ebe5c101ce796775559449046d3a04ce'),'exact actual Client report')
 need(pin(read(actual_paths['source110_report'][0]))==dict(bytes=436203,sha256='f23e4209d64370feca9b1467f795b1a90c9732042cf3920ed70d577d3a7e7f94'),'exact actual SOURCE110 report')
 need(pin(read(actual_paths['query_report'][0]))==dict(bytes=42734,sha256='cb112fada5e69471ef60344c8a34e90be7a32f89ff4aeaf0415ddc5055b64000'),'exact actual Query v2 report')
 fixed={};cache=set();local={}
 def add(r,keep=False,where=None):
  need(set(r)=={'path','bytes','sha256'},'exact fixed input row');need(r['path']not in fixed or fixed[r['path']]==r,'one immutable whole input identity');fixed[r['path']]=r
  if keep:cache.add(r['path'])
  if where is not None:need(pin(read(where))=={k:r[k]for k in('bytes','sha256')},'entire local real input '+r['path']);local[r['path']]=str(where)
 for e in contract['endpoint_read_rows']:add(e)
 for n,e in oldrows.items():add(e,True,OLD/n)
 for n,e in shared.items():add(e,True,TOTAL/'ORIGINAL_SHARED_HELPER.py'if n.endswith('.py')else INTEGRATION/'ORIGINAL_STATIC_REQUEST.json')
 add(physical,True,HERE/'inputs/ORIGINAL_CURRENT_PHYSICAL_GATE.py')
 for role,e in actual.items():add(e,True,actual_paths[role][0])
 for n,e in cr['output_rows'].items():add(e,True,SOURCE/'expected-client'/n)
 for n,e in sr['output_rows'].items():
  add(e)
  if not n.startswith('candidate/'):add(e,False,INTEGRATION/'expected'/n)
 for n,e in qr['written_files'].items():add(e,True,QUERY/n)
 binding_local=QUERY/'QUERY_ASSET_UNIT_BINDING.json';add(qr['asset_binding'],True,binding_local)
 for p,root in[(SOURCE/'CLIENT_INPUT_REQUEST.v1.json',H+'/r54-matching-inspection-client-inputs-v1'),(INTEGRATION/'PACKET.json',H+'/r54-matching-inspection-source110-v1')]:add(row(root+'/REQUEST.original.json',read(p)),False,p)
 prior_stage=H+'/r54-matching-inspection-source-controls-v1';failednames=set(json.loads(read(TOTAL/'stage/CONTROL_MANIFEST.json'))['files'])|{'CONTROL_MANIFEST.json'};failedrows={n:row(prior_stage+'/'+n,read(TOTAL/'stage'/n))for n in sorted(failednames)}
 need(len(failedrows)==26,'all original failed-stage controls')
 for n,e in failedrows.items():add(e,True,TOTAL/'stage'/n)
 failures={'report':row(H+'/r54-matching-inspection-source-proposal-v1/REPORT.json',read(HERE/'inputs/inner_REPORT.json')),'handoff':row(H+'/r54-matching-inspection-source-proposal-v1/HANDOFF.json',read(HERE/'inputs/inner_HANDOFF.json'))}
 for name,e in failures.items():add(e,True,HERE/'inputs'/('inner_'+name.upper()+'.json'))
 authority={'report':'f5b21bdd49b1f56b7ae876f1a110d5f77f2310f3','handoff':'0bd8609a48d9582dcf4e893c5a36923f45be7b45','start_raw':'2896928182bea7b57331e89c93122b9b3e96ed2f','status_raw':'58a50f4ba907b7a2b92d6c41679bfc76c996e4c6','streams_raw':'edb0d6a9d810e771e3297ab67d20010f9b41b39b'}
 for name in('START','STATUS','STREAMS'):
  e=preload['failed_source_original_MCP_copies'][name+'.raw.json'];failures[name.lower()+'_raw']=e;add(e,True,HERE/'preload'/Path(e['path']).name)
  need(read(HERE/'preload'/Path(e['path']).name)==read(HERE/'inputs'/(name+'.raw.json')),'original MCP text copied verbatim without numeric roundtrip')
 for e in preload['bundle']['parts']:add(e,False,HERE/'preload'/Path(e['path']).name)
 prior_outer_raw=read(TOTAL/'SOURCE_EXECUTION_ARGS.json');prior_outer=json.loads(prior_outer_raw)
 prior=dict(job_id='1a2c620c8cf-49c7-1f89a',stage=prior_stage,actual_output=H+'/r54-matching-inspection-source-actual-v1',proposal_output=H+'/r54-matching-inspection-source-proposal-v1',stage_name='r54-matching-inspection-source-v1',unit='heptatorch-r47-c188-r54-matching-inspection-source-v1-followupv2.service',files=failures,original_Git_blobs=authority,controls=failedrows,outer_args=prior_outer,outer_complete_bytes=pin(prior_outer_raw),raw_MCP_copies_are_verbatim=True)
 before_launch=read(TOTAL/'ORIGINAL_OUTER_LAUNCH.json');outer=json.loads(before_launch)
 outer['args'][-1]=STAGE+'/RUN_SOURCE_CURRENT.py';outer['cwd']=STAGE;outer['idempotency_key']='r54-matching-inspection-source-v2-complete-original-populations-current-getter123-CPUWeight100';outer_raw=enc(outer)
 need({k:v for k,v in outer.items()if k not in('args','cwd','idempotency_key')}=={k:v for k,v in json.loads(before_launch).items()if k not in('args','cwd','idempotency_key')},'all original outer tool resources retained')
 need(outer['timeout_seconds']==420 and outer['memory_max_bytes']==2147483648 and outer['nice']==19,'original outer execution envelope')
 write('SOURCE_EXECUTION_ARGS.json',outer_raw)
 write('SOURCE_EXECUTION_ARGS_WHOLE_INVERSE.json',enc(dict(schema='r54.matching-inspection.SOURCE-outer-whole-metadata-inverse.v2',before=dict(**pin(before_launch),whole_utf8=before_launch.decode()),after=dict(**pin(outer_raw),whole_utf8=outer_raw.decode()),changed_fields=['args','cwd','idempotency_key'],all_original_resource_fields_unchanged=True)))
 write('SOURCE_EXECUTION_ARGS_V1_V2_WHOLE_INVERSE.json',enc(dict(schema='r54.matching-inspection.SOURCE-retry-outer-whole-metadata-inverse.v2',before=dict(**pin(prior_outer_raw),whole_utf8=prior_outer_raw.decode()),after=dict(**pin(outer_raw),whole_utf8=outer_raw.decode()),changed_fields=['args','cwd','idempotency_key'],all_original_resource_fields_unchanged=True)))
 closed={H+'/r54-c8fd-source-controls-v5':sorted(oldnames),contract['query_root']:sorted(set(qr['written_files'])|{'QUERY_ASSET_UNIT_BINDING.json','MATERIALIZATION_REPORT.json'}),H+'/r54-matching-inspection-client-inputs-v1':sorted(set(cr['output_rows'])|{'REPORT.json','HANDOFF.json','REQUEST.original.json'}),H+'/r54-matching-inspection-source110-v1':sorted(set(sr['output_rows'])|{'REPORT.json','HANDOFF.json','REQUEST.original.json'}),prior_stage:sorted(failedrows),preload['directory']:preload['closed_names']}
 q=dict(schema='r54.matching-inspection.source-stage-install-request.v2',ready=True,parent=H,stage=STAGE,staging=STAGE+'.staging',audit=AUDIT,actual_output=handoff['actual_output'],proposal_output=handoff['source_output'],stage_name=handoff['stage_name'],unit=handoff['unit'],resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),SOURCE_resource=handoff['resource'],outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),outer_args=outer,outer_launch=row(AUDIT+'/SOURCE_EXECUTION_ARGS.json',outer_raw),bundle_parts=preload['bundle']['parts'],bundle_base64=preload['bundle']['base64'],bundle_compressed=preload['bundle']['compressed'],bundle_decoded=preload['bundle']['decoded'],output_pins={n:pin(b)for n,b in sorted(stage.items())},proof_pins={n:pin(s.encode())for n,s in sorted(proofs.items())},query_contract=pin(contract_raw),query_root=contract['query_root'],query_binding=qr['asset_binding'],query_written=qr['written_files'],client_outputs=cr['output_rows'],source110_outputs=sr['output_rows'],actual_reports=actual,current_endpoint=handoff['current_endpoint'],original_stage=oldrows,original_shared=shared,original_physical_gate=physical,prior_attempt=prior,fixed_inputs=[fixed[p]for p in sorted(fixed)],fixed_input_count=len(fixed),fixed_input_bytes=sum(e['bytes']for e in fixed.values()),cache_paths=sorted(cache),closed_directories=closed)
 packet=enc(dict(request=q));need(len(packet)<1048576,'unchanged original one-MiB stdin ceiling')
 old=read(TOTAL/'install-v2/MATERIALIZE_SOURCE_STAGE.v2.py');need(pin(old)==dict(bytes=56079,sha256='cd1df1fdcb8f17f117f8b159215154c95414e74e02a5376a7355ce040ac5cf5a'),'exact original Path-corrected installer')
 new=old;steps=[]
 def edit(a,b,reason):
  nonlocal new
  a=a.encode()if type(a)is str else a;b=b.encode()if type(b)is str else b;need(new.count(a)==1,'unique whole controller edit '+reason);at=new.index(a);before=pin(new);new=new[:at]+b+new[at+len(a):];steps.append(dict(ordinal=len(steps)+1,reason=reason,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=before,output=pin(new)))
 edit('def install_expand(packet):','def install_expand(packet,read_row):','read fixed complete parts through the original Reader')
 edit("set(packet)=={'request','bundle_zlib_base64'}","set(packet)=={'request'}",'retain sub-MiB exact request without embedded bundle')
 edit("q['schema']=='r54.matching-inspection.source-stage-install-request.v1'","q['schema']=='r54.matching-inspection.source-stage-install-request.v2'",'select explicit retry schema')
 edit(" packed=base64.b64decode(packet['bundle_zlib_base64'],validate=True);need(pin(packed)==q['bundle_compressed'],'entire compressed control bundle')", " parts=q['bundle_parts'];need(len(parts)==8 and len({e['path']for e in parts})==8 and all(e in q['fixed_inputs']for e in parts),'eight distinct fixed whole bundle inputs')\n values=[]\n for e in parts:\n  row(e);b=read_row(e);need(type(b)is bytes and pin(b)==ident(e),'every full base64 input part');values.append(b)\n joined=b''.join(values);need(pin(joined)==q['bundle_base64'],'one complete ordered base64 authority')\n packed=base64.b64decode(joined,validate=True);need(pin(packed)==q['bundle_compressed'],'entire compressed control bundle')",'strict ordered parts and original bounded zlib decode')
 edit("len(files)==26 and set(files)","len(files)==27 and set(files)",'complete27 source controls')
 edit("'all26 complete frozen SOURCE controls'","'all27 complete frozen SOURCE controls'",'accurate complete control count')
 edit("'all17 whole inverse artifacts'","'all18 whole inverse artifacts'",'all original shared and new physical whole inverses')
 addition=read(HERE/'INSTALL_PRIOR_FAILURE_VALIDATOR.py.txt')
 edit('def derive_install(read_row,packet):',addition+b'\ndef derive_install(read_row,packet):','preserve and verify genuine failed attempt before creation')
 edit('q,files,bundle=install_expand(packet)','q,files,bundle=install_expand(packet,read_row)','use fixed-reader expansion')
 edit(' actual=install_validate_actual(q,files,cached)',' actual=install_validate_actual(q,files,cached);prior_failure=install_validate_prior_failure(q,cached)','bind successful actual predecessors and retained failure separately')
 edit("need(set(files)==set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json'}and len(manifest['files'])==25,'original23 execution roles plus two explicit shared controls')","need(set(files)==set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(manifest['files'])==26,'original23 execution roles plus three explicit shared controls')",'add complete physical gate to closed manifest')
 edit("  else:\n   n={'shared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json'", "  elif name=='physical/PHYSICAL_GATE_WHOLE_INVERSE.json':\n   n='CURRENT_PHYSICAL_GATE.py';before=cached[q['original_physical_gate']['path']];after=files[n]\n  else:\n   n={'shared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json'",'replay full original physical gate prefix and inverse')
 edit("io['current_input_bytes']==157854904","io['current_input_bytes']==157855999",'exact cumulative Query v2 inverse bytes with unchanged347 population')
 edit("proof=dict(schema='r54.matching-inspection.source-stage-install-proof.v1',status='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY',complete_files=26,original_execution_roles=23,additional_shared_roles=2,whole_inverse_checks=checks,AST=syntax,predecessor_actuals=actual,whole_input_rows=reads,whole_reads=len(reads)","proof=dict(schema='r54.matching-inspection.source-stage-install-proof.v2',status='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY',complete_files=27,original_execution_roles=23,additional_shared_roles=3,whole_inverse_checks=checks,AST=syntax,predecessor_actuals=actual,prior_failure=prior_failure,whole_input_rows=reads,predecode_bundle_input_rows=q['bundle_parts'],ordered_whole_input_reads=q['bundle_parts']+reads,whole_reads=len(reads)+len(q['bundle_parts'])",'accurate full read and failure custody proof')
 edit('current_SOURCE_input_bytes=157854904','current_SOURCE_input_bytes=157855999','accurate current fixed-input byte population')
 edit("'closed exact26 staging before reread'","'closed exact27 staging before reread'",'accurate atomic staging population')
 edit("'complete whole26 post-publication readback'","'complete whole27 post-publication readback'",'accurate complete postpublication readback')
 edit("schema='r54.matching-inspection.source-stage-install-handoff.v1'","schema='r54.matching-inspection.source-stage-install-handoff.v2'",'explicit fresh retry handoff schema')
 edit('complete_files=26,full_SOURCE_admission=None','complete_files=27,full_SOURCE_admission=None','accurate final installation count')
 defs=source_defs(old);newdefs=source_defs(new)
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','encoded','row','relative','Reader','write','publish','closed_tree','install_inverse','install_validate_actual']
 need(all(defs[n]==newdefs[n]for n in helpers),'all16 original complete safety and actual predecessor helpers unchanged')
 need(new.count(b'closed_tree(Path(root),names)')==2,'both actual Path boundary repairs retained')
 for name,value in [('INSTALL_SPEC_PIN',pin(enc(q))),('INSTALL_PACKET_PIN',pin(packet))]:
  line=next(s for s in new.decode().splitlines()if s.startswith(name+'='));edit(line,name+'='+repr(value),'bind exact '+name)
 ast.parse(new);compile(new,'<SOURCE27-retry-installer>','exec');need(len(new)<131072,'single argument under original per-argument bound')
 inv=dict(schema='r54.matching-inspection.source27-installer-whole-source-inverse.v2',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),edits=steps,original_helpers_retained=helpers,both_Path_boundary_repairs_retained=True)
 prior_inverse=json.loads(read(TOTAL/'install-v2/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json'));need(prior_inverse['after']['whole_utf8'].encode()==old,'whole cumulative predecessor inverse authority')
 cumulative=copy.deepcopy(prior_inverse);cumulative['schema']='r54.matching-inspection.source27-installer-cumulative-whole-source-inverse.v2';cumulative['after']=inv['after'];cumulative['edits']=copy.deepcopy(prior_inverse['edits'])+[{**e,'ordinal':len(prior_inverse['edits'])+i+1}for i,e in enumerate(steps)];cumulative['Path_corrected_V2_before']=pin(old)
 for n,b in [('MATERIALIZE_SOURCE27_RETRY.v2.py',new),('SOURCE_INSTALL_REQUEST.json',enc(q)),('SOURCE_INSTALL_PACKET.json',packet),('SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json',enc(inv)),('CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json',enc(cumulative))]:write(n,b)
 old_request=read(TOTAL/'SOURCE_INSTALL_REQUEST.json');old_q=json.loads(old_request)
 write('SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json',enc(dict(schema='r54.matching-inspection.source27-request-whole-metadata-inverse.v2',before=dict(**pin(old_request),whole_utf8=old_request.decode()),after=dict(**pin(enc(q)),whole_utf8=enc(q).decode()),changed_top_level_fields=sorted(k for k in set(old_q)|set(q)if old_q.get(k)!=q.get(k)),original_materialization_SOURCE_outer_resources_equal=all(old_q[k]==q[k]for k in('resource','SOURCE_resource','outer_resource')))))
 oldargs_raw=read(TOTAL/'install-v2/SOURCE_INSTALL_EXECUTION_ARGS.v2.json');oldargs=json.loads(oldargs_raw);args=copy.deepcopy(oldargs);args['args'][-1]=new.decode();args['stdin']=packet.decode();args['idempotency_key']='r54-matching-inspection-source27-retry-v2';args_raw=enc(args)
 need({k:v for k,v in args.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in oldargs.items()if k not in('args','stdin','idempotency_key')},'all original installation H fields unchanged')
 write('SOURCE_INSTALL_EXECUTION_ARGS.json',args_raw)
 li=enc(dict(schema='r54.matching-inspection.source27-install-launch-whole-inverse.v2',before=dict(**pin(oldargs_raw),whole_utf8=oldargs_raw.decode()),after=dict(**pin(args_raw),whole_utf8=args_raw.decode()),changed_fields=['args','stdin','idempotency_key'],all_original_resource_fields_unchanged=True))
 lc=zlib.compress(li,9);write('SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.json.zlib_base64.json',enc(dict(schema='whole-bytes.zlib-base64.v1',decoded=pin(li),compressed=pin(lc),data_base64=base64.b64encode(lc).decode())))
 write('SOURCE_INSTALL_LOCAL_INPUT_MAP.json',enc(local))
 interface=dict(schema='r54.matching-inspection.source27-retry-install-interface.v2',status='PREPARED_EXACT_ACTUAL_PREDECESSORS_AND_FAILURE_BOUND_NO_H_EXECUTION',stage=STAGE,audit=AUDIT,input_root=preload['directory'],stage_closed_file_count=27,audit_files=['REQUEST.original.json','SOURCE_EXECUTION_ARGS.json','REPORT.json','HANDOFF.json'],resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],actual_predecessor_reports=actual,prior_failed_attempt=prior,whole_fixed_input_count=len(fixed),whole_fixed_input_bytes=q['fixed_input_bytes'],predecode_input_count=8,ordered_derivation_read_count=len(fixed)+8,runtime_read_count=2*len(fixed)+8,closed_input_directories=closed,complete_code_inverse_steps=len(steps),cumulative_inverse_steps=len(cumulative['edits']),whole_original_helpers_retained=helpers,whole_SOURCE_stage=handoff['files'],preload_complete_package=pin(preload_raw),full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,failure_boundary=dict(before_complete_validation='no_output_creation',prepublish_failure='fresh_staging_and_audit_retained_no_replacement',postpublish_failure='complete_atomic27_stage_retained_no_SUCCESS_claim_and_FAILURE_preserved',existing_target='refuse_without_overwrite_or_delete'))
 write('SOURCE_INSTALL_INTERFACE.json',enc(interface))
 print(json.dumps(dict(status=interface['status'],fixed_inputs=len(fixed),fixed_input_bytes=q['fixed_input_bytes'],predecode_inputs=8,runtime_read_count=interface['runtime_read_count'],packet=pin(packet),installer=pin(new),launch=pin(args_raw),whole_source_edits=len(steps),cumulative_edits=len(cumulative['edits']),outer=pin(outer_raw)),sort_keys=True))
if __name__=='__main__':main()
