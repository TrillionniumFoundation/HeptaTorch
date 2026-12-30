"""Freeze the next complete source-bound semantic constructor; no model execution."""
import ast,hashlib,json,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8');D=Path(__file__).resolve().parent
OLD=W/'precision-semantic-recovery-v1'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-smallint-copy-phase64-semantic-controls-v1'
OUT=H+'/r54-smallint-copy-phase64-semantic-construction-v1'
SOURCE=H+'/r54-smallint-copy-phase64-source-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def body(b):return dict(**pin(b),whole_utf8=b.decode())
def write(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing complete prepared file '+name)
 else:p.write_bytes(b)
 need(p.read_bytes()==b,'whole prepared file readback');return dict(name=name,path=str(p),**pin(b),computed_git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def append_inverse(name,before,addition):
 after=before+addition;step=dict(label='complete additive implementation with original whole prefix retained',offset=len(before),before_utf8='',after_utf8=addition.decode(),input=pin(before),output=pin(after))
 need(after[:len(before)]==before and after[len(before):]==addition,'entire additive forward and inverse')
 inv=dict(schema='r54.copy-phase64.complete-source-inverse.v1',before=body(before),after=body(after),steps=[step],whole_forward_inverse=True)
 write(name,enc(inv));return after
def main():
 oldb=(OLD/'inputs/SMALLINT_PHYSICAL_SOURCE_BINDING.py').read_bytes();oldf=(OLD/'SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py').read_bytes();oldc=(OLD/'RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py').read_bytes()
 need(pin(oldb)==dict(bytes=13335,sha256='3f0e70478900a8e884862e28235009c6c591c41ee406aebc810e391811b4f628'),'entire original binder')
 need(pin(oldf)==dict(bytes=45725,sha256='eb14c45551da7ec22356ab4c005fde7e7e757d7fd38a1c25bdcf921d973c5a4d'),'entire original smallint factory')
 need(pin(oldc)==dict(bytes=10705,sha256='e4f1c470d96d8c4f8286b28b338f1025c6115cc50641a0c5c0ab25abc07fd04e'),'entire original actual construction controller')
 Rraw=(W/'numeric-recovery-v2/materialization-v2-actual/REPORT.json').read_bytes();R=json.loads(Rraw)
 need(pin(Rraw)==dict(bytes=439825,sha256='1c79f3489c58dc971e42189412782ccb08ae9319ca682a714f1d63df71dd8ea5'),'entire actual current preparation report')
 E=Path('/tmp/heptatorch-copy-materialization-prepared-v2/expected');metadata={}
 for k,n in(('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json'),('derivation','COMPLETE110_SOURCE_RELATION.json')):
  raw=(E/n).read_bytes();need(pin(raw)=={x:R[k][x]for x in('bytes','sha256')}and R[k]['path']==SOURCE+'/'+n,'local exact prepared bytes equal actual full output '+n);metadata[n]=pin(raw)
 patch=(E/'PATCH_WITH_WHOLE_INVERSES.json').read_bytes();metadata['PATCH_WITH_WHOLE_INVERSES.json']=pin(patch);metadata['REPORT.json']=pin(Rraw)
 need(json.loads((E/'COMPLETE110_SOURCE_RELATION.json').read_bytes())['patch']==dict(path=SOURCE+'/PATCH_WITH_WHOLE_INVERSES.json',**pin(patch)),'exact full patch reference')
 header=('\n\nCOPY_ROOT='+repr(SOURCE)+'\nCOPY_RUNTIME='+repr(dict(bytes=15711275,sha256='1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'))+'\nCOPY_CHANGED='+repr(('hardswish_inplace_phase64_r46_v1','rankn_to_copy_command'))+'\nCOPY_ROOTS='+repr(('native_f32_graph_external_owner_r46_v1','native_f32_owned_graph_query_r46_v1','gradient_get_public'))+'\nCOPY_METADATA='+repr(metadata)+'\n').encode()
 b=append_inverse('COMPLETE_PHYSICAL_BINDER_INVERSE.json',oldb,header+(D/'PHYSICAL_BINDING_ADDITION.py.txt').read_bytes())
 write('COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py',b)
 fheader=('\n\nCOPY_ORIGINAL_FACTORY='+repr(pin(oldf))+'\nCOPY_PHASE64_PHYSICAL_BINDER='+repr(pin(b))+'\nCOPY_PREVIOUS_SEMANTIC='+repr(dict(bytes=15730102,sha256='40cb7bb1a8ca1835380926ff5229e9a6a01424d49a2ff745f36bdabc4752f949'))+'\nCOPY_PREVIOUS_UNION='+repr(dict(bytes=4854109,sha256='e75c50615693171e5a9d54aaf856dd7d0dc5f63da8d0cdc21c6f7997a30208e8'))+'\n').encode()
 f=append_inverse('COMPLETE_SEMANTIC_FACTORY_INVERSE.json',oldf,fheader+(D/'SEMANTIC_FACTORY_ADDITION.py.txt').read_bytes());write('COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py',f)
 source=oldc.decode();steps=[]
 def change(label,a,b):
  nonlocal source
  need(source.count(a)==1,'unique exact controller fragment '+label);at=source.index(a);before=source.encode();source=source[:at]+b+source[at+len(a):];after=source.encode();steps.append(dict(label=label,offset=at,before_utf8=a,after_utf8=b,input=pin(before),output=pin(after)))
 change('explicit new construction scope','"""Complete smallint source construction; no semantic model or native execution."""','"""Complete copy-phase64 source construction; original semantic models still pending."""')
 change('fresh output namespace',"OUT=ROOT+'/r54-smallint-semantic-construction-v1'","OUT=ROOT+'/r54-smallint-copy-phase64-semantic-construction-v1'")
 change('fresh controls namespace',"CONTROL=ROOT+'/r54-smallint-semantic-construction-controls-v1'","CONTROL=ROOT+'/r54-smallint-copy-phase64-semantic-controls-v1'")
 for var,name,raw in(('FACTORY','COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py',f),('BINDER','COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py',b)):
  line=next(x for x in source.splitlines()if x.startswith(var+'='));change('whole current '+var+' module',line,var+'='+repr(dict(path=CONTROL+'/'+name,**pin(raw))))
 change('explicit new request schema',"q['schema']=='r54.smallint.complete-semantic-construction-request.v1'","q['schema']=='r54.copy-phase64.complete-semantic-construction-request.v1'")
 change('exact running controller name',"CONTROL+'/RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py'","CONTROL+'/RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py'")
 a=" parser_raw=prior_groups['source82']['tools/current_runtime/build.py']"
 z=""" target_metadata={name:read(B.copy_row(name))for name in B.COPY_METADATA}
 T=parse(target_metadata['SOURCE_INDEX.json']);target_groups={}
 for g,directory,n in B.GROUPS:
  need(len(T[g])==len(I[g])==n and set(T[g])==set(I[g]),'complete previous and copy-phase64 source roles')
  target_groups[g]={name:read(row)for name,row in T[g].items()}
 parser_raw=prior_groups['source82']['tools/current_runtime/build.py']"""
 change('read all actual current seven metadata and110 source members',a,z)
 change('same original parser on all three endpoints',"need(parser_raw==current_groups['source82']['tools/current_runtime/build.py']and pin(parser_raw)==B.PARSER,'same complete original parser on both endpoints')","need(parser_raw==current_groups['source82']['tools/current_runtime/build.py']==target_groups['source82']['tools/current_runtime/build.py']and pin(parser_raw)==B.PARSER,'same complete original parser on all three endpoints')")
 change('whole original smallint plus current complete derive',"product=F.derive_smallint(binder_raw,parser_raw,prior_groups,current_groups,metadata,historical)","product=F.derive_copy_phase64(binder_raw,parser_raw,prior_groups,current_groups,target_groups,metadata,target_metadata,historical)")
 change('new complete physical binding proof',"physical_binding=product['smallint_physical_binding']['proof']","physical_binding=product['copy_phase64_physical_binding']['proof']")
 change('release actual parsed copy-phase64 roots',"('parsed','current_physical_parsed','baseline_parsed','prior_physical_parsed','smallint_physical_binding')","('parsed','current_physical_parsed','baseline_parsed','prior_physical_parsed','copy_phase64_physical_binding')")
 change('release full three-endpoint input groups',"del prior_groups,current_groups,metadata,historical,I,P","del prior_groups,current_groups,target_groups,metadata,target_metadata,historical,I,P,T")
 change('exact new physical parse shape',"counts['physical']==dict(functions=4470,blocks=44363,instructions=211358)","counts['physical']==dict(functions=4470,blocks=44359,instructions=211317)")
 change('retain original16 and add current original8 controls',"need(set(negatives)=={'previous','current'}and all(n['count']==8 and len(n['controls'])==8 and all(c['rejected']is True for c in n['controls'])for n in negatives.values()),'both complete original8 and current8 mutation groups')","need(set(negatives)=={'original_c8fd','previous_smallint','current'}and all(n['count']==8 and len(n['controls'])==8 and all(c['rejected']is True for c in n['controls'])for n in negatives.values()),'all complete original8 plus previous8 plus current8 mutation groups')")
 change('exact previous smallint semantic output',"outputs['previous_c8fd_semantic']=F.put(out/'PRIOR_C8FD_SEMANTIC_RECONSTRUCTED.hepta',product['previous_semantic_raw'])","outputs['previous_smallint_semantic']=F.put(out/'PRIOR_SMALLINT_SEMANTIC_RECONSTRUCTED.hepta',product['previous_semantic_raw'])")
 change('exact previous smallint union output',"outputs['previous_c8fd_union']=F.put(out/'PRIOR_C8FD_OWNER_UNION_RECONSTRUCTED.json',product['previous_union_raw'])","outputs['previous_smallint_union']=F.put(out/'PRIOR_SMALLINT_OWNER_UNION_RECONSTRUCTED.json',product['previous_union_raw'])")
 change('separate previous16 full control result output',"outputs['negative_controls']=packed(F,out/'COMPLETE_CONSTRUCTION_NEGATIVES.json.zlib',negatives)","outputs['negative_controls']=packed(F,out/'COMPLETE_CONSTRUCTION_NEGATIVES.json.zlib',negatives)\n outputs['previous16_negative_controls']=packed(F,out/'COMPLETE_PREVIOUS16_CONSTRUCTION_NEGATIVES.json.zlib',product['previous_negative_controls'])")
 change('explicit current actual report schema',"schema='r54.smallint.complete-semantic-owner-union-inputs-report.v1'","schema='r54.copy-phase64.complete-semantic-owner-union-inputs-report.v1'")
 change('construction status remains model-unqualified',"status='PASS_COMPLETE_SMALLINT_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY'","status='PASS_COMPLETE_COPY_PHASE64_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY'")
 change('current exact endpoint rows',"current_endpoint={key:B.row(name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))}","current_endpoint={key:B.copy_row(name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))},\n  previous_smallint_endpoint={key:B.row(name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))}")
 change('both entire metadata collections',"complete_source_metadata={name:B.row(name)for name in B.METADATA},prior_reference_index=PRIOR,","complete_source_metadata={name:B.copy_row(name)for name in B.COPY_METADATA},previous_smallint_source_metadata={name:B.row(name)for name in B.METADATA},prior_reference_index=PRIOR,")
 change('explicit exact previous smallint outputs reproduced',"full_previous_c8fd_outputs_reproduced_exactly=True","full_previous_c8fd_and_smallint_outputs_reproduced_exactly=True")
 change('complete previous132 prefixes retained',"all_original70_and19_and_previous130_prefixes_retained=True","all_original70_and19_and_previous130_and132_prefixes_retained=True")
 change('all330 and exact6 current changes',"all110_both_endpoints_read=True,changed_members=4,unchanged_members=106,changed_functions=list(B.CHANGED)","all330_original_smallint_and_current_members_read=True,changed_members=6,unchanged_members=104,changed_functions=list(B.COPY_CHANGED)")
 change('all24 controls counted from complete results',"negative_controls=dict(previous=8,current=8,total=16)","negative_controls=dict(original_c8fd=8,previous_smallint=8,current=8,total=24)")
 change('reexecuted original64 parser is precisely identified',"original_HIA_parser_executed=True,original64_gate_reexecuted=False,","original_HIA_parser_executed=True,original64_source_parser_reexecuted=True,full_SOURCE_execution=False,")
 change('new explicit handoff schema',"schema='r54.smallint.semantic-owner-inputs-handoff.v1'","schema='r54.copy-phase64.semantic-owner-inputs-handoff.v1'")
 c=source.encode();ast.parse(b);ast.parse(f);ast.parse(c)
 reverse=c
 for e in reversed(steps):
  a=e['before_utf8'].encode();z=e['after_utf8'].encode();at=e['offset'];need(pin(reverse)==e['output']and reverse[at:at+len(z)]==z,'complete controller inverse preimage');reverse=reverse[:at]+a+reverse[at+len(z):];need(pin(reverse)==e['input'],'complete controller inverse endpoint')
 need(reverse==oldc,'entire original controller restored')
 write('RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py',c);write('COMPLETE_CONSTRUCTION_CONTROLLER_INVERSE.json',enc(dict(schema='r54.copy-phase64.complete-construction-controller-inverse.v1',before=body(oldc),after=body(c),steps=steps,whole_forward_inverse=True)))
 C=types.ModuleType('_prepared_copy_phase64_controller');C.__file__=CONTROL+'/RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py';exec(compile(c,C.__file__,'exec'),C.__dict__)
 need(C.RESOURCE==dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),'original complete construction resources')
 request=dict(schema='r54.copy-phase64.complete-semantic-construction-request.v1',ready=True,controller=dict(path=C.__file__,**pin(c)),factory=C.FACTORY,physical_binder=C.BINDER,reader=C.READER,prior_index=C.PRIOR,recovery_report=C.RECOVERY,output=C.OUT,resource=C.RESOURCE)
 rb=enc(request);write('REQUEST.json',rb)
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',C.__file__],cwd=H,stdin=rb.decode(),timeout_seconds=95,memory_max_bytes=2147483648,nice=19,idempotency_key='r54-smallint-copy-phase64-semantic-construction-v1')
 write('EXECUTION_ARGS.json',enc(launch))
 files=[dict(row=request['controller'],whole_utf8=c.decode()),dict(row=C.FACTORY,whole_utf8=f.decode()),dict(row=C.BINDER,whole_utf8=b.decode())]
 delivery=dict(schema='r54.copy-phase64.semantic-construction-create-only-delivery.v1',control_root=CONTROL,output_root=OUT,files=files,required_file_semantics='create-only, expected absent, every whole byte read back before any execution',total_source_bytes=sum(x['row']['bytes']for x in files),execution=launch,whole_inverses=[dict(name=n,**pin((D/n).read_bytes()))for n in('COMPLETE_PHYSICAL_BINDER_INVERSE.json','COMPLETE_SEMANTIC_FACTORY_INVERSE.json','COMPLETE_CONSTRUCTION_CONTROLLER_INVERSE.json')],full_SOURCE_admission=None,Owner_current_qualification=None,native_qualification=None)
 write('EXACT_CREATE_ONLY_DELIVERY.json',enc(delivery));write('PREPARED_SUMMARY.json',enc(dict(schema='r54.copy-phase64.semantic-construction-prepared-summary.v1',status='PREPARED_ACTUAL_CURRENT110_BOUND_CONSTRUCTION_ONLY',original_binder_prefix=pin(oldb),original_factory_prefix=pin(oldf),controller_inverse_steps=len(steps),current_source_index=dict(path=SOURCE+'/SOURCE_INDEX.json',**metadata['SOURCE_INDEX.json']),physical_counts=dict(functions=4470,blocks=44359,instructions=211317),all_old16_controls_retained=True,current_original8_controls_added=True,resource=C.RESOURCE,files=[x['row']for x in files],SOURCE_executed=False,Owner_executed=False,semantic_and_union_actual_output_pins=None)))
 print(json.dumps(dict(source_bytes=delivery['total_source_bytes'],controller=pin(c),factory=pin(f),physical_binder=pin(b),controller_inverse_steps=len(steps),output=C.OUT),sort_keys=True))
if __name__=='__main__':main()
