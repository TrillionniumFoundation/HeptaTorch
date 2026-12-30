"""Freeze the complete create-only SOURCE26 installation and unchanged outer launch."""
import ast,base64,copy,hashlib,json,os,zlib
from pathlib import Path
HERE=Path(__file__).parent
SOURCE=HERE.parent
INTEGRATION=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
OLD=INTEGRATION/'original-stage'
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v1'
AUDIT=H+'/r54-matching-inspection-source-materialization-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=str(path),**pin(b))
def read(p):return Path(p).read_bytes()
def write(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable prepared output '+n)
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'entire prepared readback');return row(p,b)
def main():
 stage={p.name:p.read_bytes()for p in (HERE/'stage').iterdir()if p.is_file()};need(len(stage)==26,'complete SOURCE26')
 proofs={'stage/'+p.name:p.read_text()for p in (HERE/'inverses').glob('*.json')}
 for n in ('SHARED_HELPER_WHOLE_SOURCE_INVERSE.json','STATIC_REQUEST_WHOLE_METADATA_INVERSE.json'):proofs['shared/'+n]=(HERE/'prepared'/n).read_text()
 need(len(proofs)==17,'all stage/shared17 inverse records')
 contract_raw=read(QUERY/'PRODUCER_CONTRACT.json');contract=json.loads(contract_raw)
 bundle=enc(dict(stage={n:b.decode()for n,b in sorted(stage.items())},proofs=proofs,query_contract=contract_raw.decode()));compressed=zlib.compress(bundle,9)
 handoff=json.loads(read(HERE/'SOURCE_STAGE_HANDOFF.prepared.json'))
 oldm=json.loads(read(OLD/'CONTROL_MANIFEST.json'));oldnames=set(oldm['files'])|{'CONTROL_MANIFEST.json'}
 oldrows={n:row(H+'/r54-c8fd-source-controls-v5/'+n,read(OLD/n))for n in sorted(oldnames)}
 shared={'CURRENT_TARGET_INTEGRATION.py':row(H+'/R54_C8FD_CURRENT_TARGET_INTEGRATION.v1.py',read(HERE/'ORIGINAL_SHARED_HELPER.py')),'CURRENT_STATIC_REQUEST.json':row(H+'/R54_C8FD_CURRENT_STATIC_REQUEST.v1.json',read(INTEGRATION/'ORIGINAL_STATIC_REQUEST.json'))}
 actual_paths={'client_report':('ACTUAL_CLIENT_REPORT.json',H+'/r54-matching-inspection-client-inputs-v1/REPORT.json'),'client_handoff':('ACTUAL_CLIENT_HANDOFF.json',H+'/r54-matching-inspection-client-inputs-v1/HANDOFF.json'),'source110_report':('ACTUAL_SOURCE110_REPORT.json',H+'/r54-matching-inspection-source110-v1/REPORT.json'),'source110_handoff':('ACTUAL_SOURCE110_HANDOFF.json',H+'/r54-matching-inspection-source110-v1/HANDOFF.json'),'query_report':('ACTUAL_QUERY_REPORT.json',H+'/r54-matching-inspection-query-source-controls-v1/MATERIALIZATION_REPORT.json')}
 actual={k:row(h,read(HERE/n))for k,(n,h)in actual_paths.items()}
 cr=json.loads(read(HERE/'ACTUAL_CLIENT_REPORT.json'));sr=json.loads(read(HERE/'ACTUAL_SOURCE110_REPORT.json'));qr=json.loads(read(HERE/'ACTUAL_QUERY_REPORT.json'))
 need(pin(read(HERE/'ACTUAL_CLIENT_REPORT.json'))==dict(bytes=952263,sha256='81f8abc6d6995efbe9cb9eaf70774545ebe5c101ce796775559449046d3a04ce'),'exact actual Client raw report')
 need(pin(read(HERE/'ACTUAL_QUERY_REPORT.json'))==dict(bytes=42718,sha256='8834676cf88f58d62d7a81d34decb7bb37818efdd4d6a3169bb22e4927cba811'),'exact actual Query raw report')
 need(pin(read(HERE/'ACTUAL_SOURCE110_REPORT.json'))==dict(bytes=436203,sha256='f23e4209d64370feca9b1467f795b1a90c9732042cf3920ed70d577d3a7e7f94'),'exact actual SOURCE110 raw report')
 fixed={};cache=set();local={}
 def add(r,keep=False,where=None):
  need(set(r)=={'path','bytes','sha256'},'exact fixed input row');need(r['path']not in fixed or fixed[r['path']]==r,'single immutable input authority');fixed[r['path']]=r
  if keep:cache.add(r['path'])
  if where is not None:need(pin(read(where))=={k:r[k]for k in ('bytes','sha256')},'entire local real input');local[r['path']]=str(where)
 for e in contract['endpoint_read_rows']:add(e)
 for n,e in oldrows.items():add(e,True,OLD/n)
 for n,e in shared.items():add(e,True,HERE/'ORIGINAL_SHARED_HELPER.py'if n.endswith('.py')else INTEGRATION/'ORIGINAL_STATIC_REQUEST.json')
 for role,e in actual.items():add(e,True,HERE/actual_paths[role][0])
 for n,e in cr['output_rows'].items():add(e,True,SOURCE/'expected-client'/n)
 for n,e in sr['output_rows'].items():
  add(e)
  if not n.startswith('candidate/'):add(e,False,INTEGRATION/'expected'/n)
 for n,e in qr['written_files'].items():add(e,True,QUERY/n)
 binding_local=next(p for p in QUERY.glob('*.json')if pin(read(p))=={k:qr['asset_binding'][k]for k in ('bytes','sha256')})
 add(qr['asset_binding'],True,binding_local)
 for p,root in [(SOURCE/'CLIENT_INPUT_REQUEST.v1.json',H+'/r54-matching-inspection-client-inputs-v1'),(INTEGRATION/'PACKET.json',H+'/r54-matching-inspection-source110-v1')]:add(row(root+'/REQUEST.original.json',read(p)),False,p)
 before_launch=read(HERE/'ORIGINAL_OUTER_LAUNCH.json');outer=json.loads(before_launch)
 outer['args'][-1]=STAGE+'/RUN_SOURCE_CURRENT.py';outer['cwd']=STAGE;outer['idempotency_key']='r54-matching-inspection-source-v1-complete-original-populations-current-getter123-CPUWeight100'
 outer_raw=enc(outer);need({k:v for k,v in outer.items()if k not in ('args','cwd','idempotency_key')}=={k:v for k,v in json.loads(before_launch).items()if k not in ('args','cwd','idempotency_key')},'all original outer tool resources preserved')
 need(outer['timeout_seconds']==420 and outer['memory_max_bytes']==2147483648 and outer['nice']==19,'original actual outer envelope')
 write('SOURCE_EXECUTION_ARGS.json',outer_raw)
 outer_inverse=dict(schema='r54.matching-inspection.SOURCE-outer-whole-metadata-inverse.v1',before=dict(**pin(before_launch),whole_utf8=before_launch.decode()),after=dict(**pin(outer_raw),whole_utf8=outer_raw.decode()),changed_fields=['args','cwd','idempotency_key'],all_original_resource_fields_unchanged=True)
 write('SOURCE_EXECUTION_ARGS_WHOLE_INVERSE.json',enc(outer_inverse))
 closed={H+'/r54-c8fd-source-controls-v5':sorted(oldnames),H+'/r54-matching-inspection-query-source-controls-v1':sorted(set(qr['written_files'])|{'QUERY_ASSET_UNIT_BINDING.json','MATERIALIZATION_REPORT.json'}),H+'/r54-matching-inspection-client-inputs-v1':sorted(set(cr['output_rows'])|{'REPORT.json','HANDOFF.json','REQUEST.original.json'}),H+'/r54-matching-inspection-source110-v1':sorted(set(sr['output_rows'])|{'REPORT.json','HANDOFF.json','REQUEST.original.json'})}
 q=dict(schema='r54.matching-inspection.source-stage-install-request.v1',ready=True,parent=H,stage=STAGE,staging=STAGE+'.staging',audit=AUDIT,actual_output=handoff['actual_output'],proposal_output=handoff['source_output'],stage_name=handoff['stage_name'],unit=handoff['unit'],resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),SOURCE_resource=handoff['resource'],outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),outer_args=outer,outer_launch=row(AUDIT+'/SOURCE_EXECUTION_ARGS.json',outer_raw),bundle_compressed=pin(compressed),bundle_decoded=pin(bundle),output_pins={n:pin(b)for n,b in sorted(stage.items())},proof_pins={n:pin(s.encode())for n,s in sorted(proofs.items())},query_contract=pin(contract_raw),query_root=contract['query_root'],query_binding=qr['asset_binding'],query_written=qr['written_files'],client_outputs=cr['output_rows'],source110_outputs=sr['output_rows'],actual_reports=actual,current_endpoint=handoff['current_endpoint'],original_stage=oldrows,original_shared=shared,fixed_inputs=[fixed[p]for p in sorted(fixed)],fixed_input_count=len(fixed),fixed_input_bytes=sum(e['bytes']for e in fixed.values()),cache_paths=sorted(cache),closed_directories=closed)
 packet=enc(dict(request=q,bundle_zlib_base64=base64.b64encode(compressed).decode()))
 need(len(packet)<1048576,'original one-MiB stdin maximum')
 old=read(INTEGRATION/'MATERIALIZE_SOURCE110.v2.py');guard=b'if __name__=="__main__":main()\n';need(old.count(guard)==1,'entire original materializer main gate')
 addition=read(HERE/'SOURCE_INSTALL_ADDITION.py.txt')+b'\nINSTALL_SPEC_PIN='+repr(pin(enc(q))).encode()+b'\nINSTALL_PACKET_PIN='+repr(pin(packet)).encode()+b'\n'
 at=old.index(guard);first=old[:at]+addition+old[at:];new=first.replace(guard,b'if __name__=="__main__":install_main()\n');need(len(new)<131072,'single exec argument bound')
 steps=[dict(ordinal=1,reason='add complete SOURCE26 installer; original helper/source remains whole',offset=at,before_utf8='',after_utf8=addition.decode(),input=pin(old),output=pin(first)),dict(ordinal=2,reason='only select new materializer main at the existing process entry',offset=at+len(addition),before_utf8=guard.decode(),after_utf8='if __name__=="__main__":install_main()\n',input=pin(first),output=pin(new))]
 inv=dict(schema='r54.matching-inspection.source-installer-additive-whole-source-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),edits=steps,original_materializer_algorithms_retained=True,original_main_executed=False)
 ast.parse(new);compile(new,'<SOURCE26-installer>','exec')
 write('MATERIALIZE_SOURCE_STAGE.v1.py',new);write('SOURCE_INSTALL_REQUEST.json',enc(q));write('SOURCE_INSTALL_PACKET.json',packet);write('SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json',enc(inv));write('SOURCE_INSTALL_BUNDLE.decoded.json',bundle)
 oldargs_raw=read(INTEGRATION/'MATERIALIZATION_EXECUTION_ARGS.v2.json');oldargs=json.loads(oldargs_raw);args=copy.deepcopy(oldargs);args['args'][-1]=new.decode();args['stdin']=packet.decode();args['idempotency_key']='r54-matching-inspection-source-stage-materialize-v1';args_raw=enc(args)
 need({k:v for k,v in args.items()if k not in ('args','stdin','idempotency_key')}=={k:v for k,v in oldargs.items()if k not in ('args','stdin','idempotency_key')},'all original installation H fields retained')
 write('SOURCE_INSTALL_EXECUTION_ARGS.json',args_raw)
 li=enc(dict(schema='r54.matching-inspection.source-install-launch-whole-inverse.v1',before=dict(**pin(oldargs_raw),whole_utf8=oldargs_raw.decode()),after=dict(**pin(args_raw),whole_utf8=args_raw.decode()),changed_fields=['args','stdin','idempotency_key'],all_original_resource_fields_unchanged=True))
 write('SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.json.zlib_base64.json',enc(dict(schema='whole-bytes.zlib-base64.v1',decoded=pin(li),compressed=pin(zlib.compress(li,9)),data_base64=base64.b64encode(zlib.compress(li,9)).decode())))
 write('SOURCE_INSTALL_LOCAL_INPUT_MAP.json',enc(local))
 interface=dict(schema='r54.matching-inspection.complete-source-install-interface.v1',status='PREPARED_EXACT_ACTUAL_PREDECESSORS_BOUND_NO_H_EXECUTION',stage=STAGE,audit=AUDIT,stage_closed_file_count=26,audit_files=['REQUEST.original.json','SOURCE_EXECUTION_ARGS.json','REPORT.json','HANDOFF.json'],resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],actual_predecessor_reports=actual,whole_fixed_input_count=len(fixed),whole_fixed_input_bytes=q['fixed_input_bytes'],complete_code_inverse_steps=2,original_helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','encoded','row','relative','Reader','write','publish','closed_tree'],prior_SOURCE347_inputs_remain_freshly_checked_by_SOURCE=True,whole_SOURCE_stage=handoff['files'],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,failure_boundary=dict(before_complete_validation='no_output_creation',prepublish_failure='fresh_staging_and_audit_retained_no_replacement',postpublish_failure='complete_atomic26_stage_retained_no_SUCCESS_claim_and_FAILURE_preserved',existing_target='refuse_without_overwrite_or_delete'))
 write('SOURCE_INSTALL_INTERFACE.json',enc(interface));print(json.dumps(dict(fixed_inputs=len(fixed),fixed_input_bytes=q['fixed_input_bytes'],bundle=pin(bundle),packet=pin(packet),installer=pin(new),launch=pin(args_raw),outer=pin(outer_raw),status=interface['status']),sort_keys=True))
if __name__=='__main__':main()
