"""Complete copy-phase64 source construction; original semantic models still pending."""
import hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OUT=ROOT+'/r54-smallint-copy-phase64-semantic-construction-v1'
CONTROL=ROOT+'/r54-smallint-copy-phase64-semantic-controls-v1'
SOURCE_ROOT=ROOT+'/r54-smallint-classify-source-v1'
FACTORY={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-semantic-controls-v1/COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py', 'bytes': 54235, 'sha256': '7ee05dc5700c721f991f488abe0475c8f2f6db215016e09ad1167691cc6cc8ed'}
BINDER={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-semantic-controls-v1/COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py', 'bytes': 26716, 'sha256': '6300ed34105faf7716e4d900bae0b211f24744813e8cfc9a3ec994fb058f8d74'}
READER=dict(path=ROOT+'/r54-smallint-semantic-input-recovery-controls-v1/RECOVER_COMPLETE_ORIGINAL_INPUTS.py',bytes=10082,sha256='2f0a7d192fd801f1d3368d3967e20c60e47e5047a3770705d82b1e06cd741867')
PRIOR=dict(path=ROOT+'/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json',bytes=41463,sha256='e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672')
RECOVERY=dict(path=ROOT+'/r54-smallint-semantic-input-recovery-v2/REPORT.json',bytes=12047,sha256='0113fdbb628bc33dcf76493e66bd839d23d014bc360e6d08064c458218d6a4b7')
RESOURCE=dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(items):
 d={}
 for k,v in items:
  need(k not in d,'duplicate JSON key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(name,row,raw):
 need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete executable module identity')
 m=types.ModuleType(name);m.__file__=row['path'];exec(compile(raw,m.__file__,'exec'),m.__dict__);return m
def bootstrap_reader():
 p=Path(READER['path']);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),'ordinary fixed original reader')
 raw=p.read_bytes();return module('_fixed_original_nine_field_reader',READER,raw).Reader()
def packed(F,path,value):
 b=enc(value);c=zlib.compress(b,1);d=zlib.decompressobj();r=d.decompress(c,len(b)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and r==b and d.flush()==b'','whole bounded zlib output inverse')
 return dict(compressed=F.put(path,c),decoded=pin(b))
def main(q):
 wall=time.monotonic();cpu=time.process_time()
 need(set(q)=={'schema','ready','controller','factory','physical_binder','reader','prior_index','recovery_report','output','resource'},'complete exact construction request')
 need(q['schema']=='r54.copy-phase64.complete-semantic-construction-request.v1'and q['ready']is True,'genuine fixed recovery request')
 need(type(q['controller'])is dict and set(q['controller'])=={'path','bytes','sha256'}and q['controller']['path']==CONTROL+'/RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py','one fixed running controller path')
 need(q['resource']==RESOURCE and q['output']==OUT and q['factory']==FACTORY and q['physical_binder']==BINDER and q['reader']==READER and q['prior_index']==PRIOR and q['recovery_report']==RECOVERY,'fixed original resources and every endpoint')
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 read=bootstrap_reader();read(READER);controller=read(q['controller']);need(Path(__file__).read_bytes()==controller,'entire running controller')
 F=module('_complete_smallint_semantic_factory',FACTORY,read(FACTORY))
 binder_raw=read(BINDER);B=module('_fixed_smallint_physical_binder',BINDER,binder_raw)
 report_raw=read(RECOVERY);R=parse(report_raw)
 need(R['schema']=='r54.smallint.original-semantic-input-recovery-report.v1'and R['status']=='PASS_COMPLETE_FIXED_ORIGINAL_INPUT_TRANSPORT_ONLY','genuine complete original input recovery')
 need(R['resource']==dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912)and R['requested_source_payloads']==7,'seven original payloads and original recovery limits')
 need(R['original_HIA_parser_executed']is False and R['semantic_models_executed']is False and R['compiler_linker_native_executed']is False and R['full_SOURCE_admission']is None,'recovery was only byte transport')
 need(set(R['payloads'])==set(F.SMALLINT_HISTORICAL),'all original construction inputs')
 historical={}
 for name,row in R['payloads'].items():
  need(row['decoded']==F.SMALLINT_HISTORICAL[name],'fixed complete historical identity')
  c=read(row['compressed']);d=zlib.decompressobj();b=d.decompress(c,row['decoded']['bytes']+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''and pin(b)==row['decoded'],'whole bounded original input decode')
  historical[name]=b
 metadata={name:read(dict(path=SOURCE_ROOT+'/'+name,**p))for name,p in B.METADATA.items()}
 I=parse(metadata['SOURCE_INDEX.json']);prior_raw=read(PRIOR);P=parse(prior_raw)
 prior_groups={};current_groups={}
 for g,directory,n in B.GROUPS:
  need(len(P[g])==len(I[g])==n and set(P[g])==set(I[g]),'complete two-endpoint source roles')
  prior_groups[g]={name:read(row)for name,row in P[g].items()}
  current_groups[g]={name:read(row)for name,row in I[g].items()}
 target_metadata={name:read(B.copy_row(name))for name in B.COPY_METADATA}
 T=parse(target_metadata['SOURCE_INDEX.json']);target_groups={}
 for g,directory,n in B.GROUPS:
  need(len(T[g])==len(I[g])==n and set(T[g])==set(I[g]),'complete previous and copy-phase64 source roles')
  target_groups[g]={name:read(row)for name,row in T[g].items()}
 parser_raw=prior_groups['source82']['tools/current_runtime/build.py']
 need(parser_raw==current_groups['source82']['tools/current_runtime/build.py']==target_groups['source82']['tools/current_runtime/build.py']and pin(parser_raw)==B.PARSER,'same complete original parser on all three endpoints')
 out=Path(OUT);need(not any(p.is_symlink()for p in out.parents),'ordinary fixed output parents');need(not os.path.lexists(out),'fresh isolated construction output');out.mkdir(mode=0o700)
 product=F.derive_copy_phase64(binder_raw,parser_raw,prior_groups,current_groups,target_groups,metadata,target_metadata,historical)
 counts=dict(physical={k:product['current_physical_parsed'][k]for k in('functions','blocks','instructions')},
  semantic={k:product['parsed'][k]for k in('functions','blocks','instructions')},
  owner_functions=len(product['union']['functions']),owner_helpers=len(product['union']['new_helpers']),
  original_baseline_functions=product['baseline_parsed']['functions'])
 function_names=sorted(product['parsed']['definitions'])
 physical_binding=product['copy_phase64_physical_binding']['proof']
 for k in('parsed','current_physical_parsed','baseline_parsed','prior_physical_parsed','copy_phase64_physical_binding'):del product[k]
 del prior_groups,current_groups,target_groups,metadata,target_metadata,historical,I,P,T
 need(counts['physical']==dict(functions=4470,blocks=44359,instructions=211317)and counts['semantic']['functions']==4470 and counts['original_baseline_functions']==4456 and counts['owner_helpers']==14,'whole actual construction populations')
 negatives=product['negative_controls']
 need(set(negatives)=={'original_c8fd','previous_smallint','current'}and all(n['count']==8 and len(n['controls'])==8 and all(c['rejected']is True for c in n['controls'])for n in negatives.values()),'all complete original8 plus previous8 plus current8 mutation groups')
 outputs={}
 outputs['semantic']=F.put(out/'CURRENT_SEMANTIC_VIEW.hepta',product['semantic'])
 outputs['union']=F.put(out/'OWNER_CURRENT_UNION_SPEC.json',enc(product['union']))
 outputs['previous_smallint_semantic']=F.put(out/'PRIOR_SMALLINT_SEMANTIC_RECONSTRUCTED.hepta',product['previous_semantic_raw'])
 outputs['previous_smallint_union']=F.put(out/'PRIOR_SMALLINT_OWNER_UNION_RECONSTRUCTED.json',product['previous_union_raw'])
 outputs['source_relation']=packed(F,out/'COMPLETE_CURRENT_SOURCE_RELATION.json.zlib',product['proof'])
 outputs['negative_controls']=packed(F,out/'COMPLETE_CONSTRUCTION_NEGATIVES.json.zlib',negatives)
 outputs['previous16_negative_controls']=packed(F,out/'COMPLETE_PREVIOUS16_CONSTRUCTION_NEGATIVES.json.zlib',product['previous_negative_controls'])
 outputs['physical_binding']=packed(F,out/'COMPLETE_PHYSICAL_SOURCE_BINDING.json.zlib',physical_binding)
 outputs['request']=F.put(out/'REQUEST.original.json',enc(q))
 complete_reads=read.finish()
 outputs['complete_input_readback']=F.put(out/'COMPLETE_INPUT_READBACK.json',enc(complete_reads))
 report=dict(schema='r54.copy-phase64.complete-semantic-owner-union-inputs-report.v1',
  status='PASS_COMPLETE_COPY_PHASE64_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY',
  controller=q['controller'],factory=FACTORY,physical_binder=BINDER,original_reader=READER,
  request=pin(enc(q)),genuine_recovery_report=RECOVERY,
  current_endpoint={key:B.copy_row(name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))},
  previous_smallint_endpoint={key:B.row(name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))},
  complete_source_metadata={name:B.copy_row(name)for name in B.COPY_METADATA},previous_smallint_source_metadata={name:B.row(name)for name in B.METADATA},prior_reference_index=PRIOR,
  historical_inputs={name:{key:row[key]for key in('logical','actual','compressed','decoded')}for name,row in R['payloads'].items()},
  counts=counts,full_current_function_names=function_names,
  complete_current_union_function_names=sorted(product['union']['functions']),
  complete_current_helper_names=sorted(product['union']['new_helpers']),
  current_physical_runtime=product['proof']['physical'],current_semantic_runtime=pin(product['semantic']),
  complete_original_derive_callable_reexecuted=True,full_previous_c8fd_and_smallint_outputs_reproduced_exactly=True,
  all_original70_and19_and_previous130_and132_prefixes_retained=True,all33_complete_projections_reexecuted=True,
  all14_previous_helper_rows_identical=True,all4470_physical_ABIs_and_other4468_physical_bodies_and_calls_retained=True,
  all330_original_smallint_and_current_members_read=True,changed_members=6,unchanged_members=104,changed_functions=list(B.COPY_CHANGED),
  physical_delta=product['proof']['physical_delta_counts'],
  complete_current_to_original4456_positioned_inverse=True,
  negative_controls=dict(original_c8fd=8,previous_smallint=8,current=8,total=24),outputs=outputs,
  resource=RESOURCE,elapsed_seconds=time.monotonic()-wall,cpu_seconds=time.process_time()-cpu,
  maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  stable_input_count=len(complete_reads['inputs']),complete_read_count=len(complete_reads['reads']),
  original_HIA_parser_executed=True,original64_source_parser_reexecuted=True,full_SOURCE_execution=False,
  semantic_models_executed=False,compiler_linker_native_executed=False,
  full_SOURCE_admission=None,native3043_qualification=None,full_PyTorch_qualification=None)
 report_row=F.put(out/'REPORT.json',enc(report))
 handoff=dict(schema='r54.copy-phase64.semantic-owner-inputs-handoff.v1',status=report['status'],
  report=report_row,semantic=outputs['semantic'],union=outputs['union'],counts=counts,
  source_relation=outputs['source_relation'],negative_controls=outputs['negative_controls'],
  original_semantic_model_populations_executed=False,full_SOURCE_admission=None)
 handoff_row=F.put(out/'HANDOFF.json',enc(handoff))
 print(json.dumps(dict(status=report['status'],report=report_row,handoff=handoff_row,counts=counts),sort_keys=True),flush=True)
if __name__=='__main__':main(parse(sys.stdin.buffer.read()))

