"""Original complete Owner verifier on exact smallint132+14 union; diagnostic only."""
import copy,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"schema\":\"r54.smallint.original-owner-current132-diagnostic-input.v1\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-original-owner-complete-v1\",\"files\":{\"source\":{\"bytes\":46957,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-static-inputs-v1/files/control00.bin\",\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"baseline\":{\"bytes\":15614669,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_BASELINE.original.hepta\",\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"union\":{\"bytes\":4854109,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/OWNER_CURRENT_UNION_SPEC.json\",\"sha256\":\"e75c50615693171e5a9d54aaf856dd7d0dc5f63da8d0cdc21c6f7997a30208e8\"},\"semantic\":{\"bytes\":15730102,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/CURRENT_SEMANTIC_VIEW.hepta\",\"sha256\":\"40cb7bb1a8ca1835380926ff5229e9a6a01424d49a2ff745f36bdabc4752f949\"},\"delta\":{\"bytes\":2685224,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/COMPLETE_CURRENT_SOURCE_RELATION.json.zlib\",\"sha256\":\"8815230247eeaea894f364e0f926e5fbff20db465652843d3fc59cc73a0a738d\"},\"projection\":{\"bytes\":75067,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/EXACT_CURRENT_QUERY_GETTER_PROJECTION.json\",\"sha256\":\"31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103\"},\"report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/REPORT.json\",\"bytes\":173701,\"sha256\":\"a7367b30c1e5c32b57067b59c6e88dbe821e71148acaead54315eb92a3de723f\"},\"factory\":{\"bytes\":45725,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-controls-v1/SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py\",\"sha256\":\"eb14c45551da7ec22356ab4c005fde7e7e757d7fd38a1c25bdcf921d973c5a4d\"},\"OWNER_MODEL.py\":{\"bytes\":30908,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/OWNER_MODEL.py\",\"sha256\":\"65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e\"},\"SOURCE_MODEL.original.py\":{\"bytes\":16098,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/SOURCE_MODEL.original.py\",\"sha256\":\"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3\"},\"ACTUAL_CASE991_SNAPSHOT.json\":{\"bytes\":24010,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_CASE991_SNAPSHOT.json\",\"sha256\":\"9940a27088e92f5a6f087e4b54c5bfa2bc77ceb42d8b03fa1577e5e44bfe9a56\"},\"ACTUAL_CASE991_WIRE.json\":{\"bytes\":29797,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_CASE991_WIRE.json\",\"sha256\":\"ddfba64799abf0472113308b43e52bf20fa7f9861cb19e9786dd9650c550c239\"},\"ACTUAL_NAMED_CASES.json\":{\"bytes\":55359,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_NAMED_CASES.json\",\"sha256\":\"d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214\"},\"old_owner\":{\"bytes\":454608,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original-owner-complete-v1/COMPLETE_CURRENT_OWNER.json.zlib\",\"sha256\":\"c88213f45469a30369728547bac20d73db15031cf8530bbd8a68946d4606608b\",\"decoded\":{\"bytes\":3032256,\"sha256\":\"f28786004fa05e5f090e797b230b039dc3c4ba5a5ed0db3cd519d6f6c1c0e63c\"}},\"factory_request\":{\"bytes\":2067,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/REQUEST.original.json\",\"sha256\":\"2782ea0cfd3dbfc48f2afaeb918d34a6272bdcc2d7e7039cfdf6c41ba00d749c\"},\"construction_controller\":{\"bytes\":10705,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-controls-v1/RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py\",\"sha256\":\"e4f1c470d96d8c4f8286b28b338f1025c6115cc50641a0c5c0ab25abc07fd04e\"},\"physical_binder\":{\"bytes\":13335,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-controls-v1/SMALLINT_PHYSICAL_SOURCE_BINDING.py\",\"sha256\":\"3f0e70478900a8e884862e28235009c6c591c41ee406aebc810e391811b4f628\"},\"original_reader\":{\"bytes\":10082,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-input-recovery-controls-v1/RECOVER_COMPLETE_ORIGINAL_INPUTS.py\",\"sha256\":\"2f0a7d192fd801f1d3368d3967e20c60e47e5047a3770705d82b1e06cd741867\"},\"recovery_report\":{\"bytes\":12047,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-input-recovery-v2/REPORT.json\",\"sha256\":\"0113fdbb628bc33dcf76493e66bd839d23d014bc360e6d08064c458218d6a4b7\"},\"prior_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"previous_union\":{\"bytes\":4818497,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/PRIOR_C8FD_OWNER_UNION_RECONSTRUCTED.json\",\"sha256\":\"4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a\"},\"previous_semantic\":{\"bytes\":15728856,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/PRIOR_C8FD_SEMANTIC_RECONSTRUCTED.hepta\",\"sha256\":\"901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998\"},\"negative_controls\":{\"bytes\":175595,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/COMPLETE_CONSTRUCTION_NEGATIVES.json.zlib\",\"sha256\":\"255c234fb0dc044caf3f37602b59af066231a9bdd49ec80e15b9cdf8672da317\"},\"physical_binding_proof\":{\"bytes\":14934,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-semantic-construction-v1/COMPLETE_PHYSICAL_SOURCE_BINDING.json.zlib\",\"sha256\":\"1e47f8f5735f6831d212e3230e5fda030e74a7d1daf9be004a4634302d32271b\"},\"aliases\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/READ_ALIASES.json\",\"bytes\":871023,\"sha256\":\"1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442\"}},\"resources\":{\"wall_alarm_seconds\":120,\"cpu_seconds\":115,\"memory_max_bytes\":2147483648},\"original_owner_verifier_retained\":true,\"source_qualification\":null,\"delta_decoded\":{\"bytes\":23020290,\"sha256\":\"d0c005d3d6d1842c345f96d9f306ebe61258d9386e9fba4679a3dff1cc4a849f\"},\"current_endpoint\":{\"member_path_map\":{\"bytes\":89542,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/MEMBER_PATH_MAP.json\",\"sha256\":\"3f30d586a52f9e082f88811d23c7d7cff13e5767a9b591ad0757aea3333ea86f\"},\"original_index\":{\"bytes\":41584,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/ORIGIN_SOURCE_INDEX.json\",\"sha256\":\"69ad00da8164295449b10c6d1b3215b4e6ae2e3540474a2a9b40c96ec64c64ab\"},\"source_index\":{\"bytes\":41581,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/SOURCE_INDEX.json\",\"sha256\":\"31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313\"}},\"current_union_counts\":{\"functions\":132,\"helpers\":14},\"original_population_and_resource_unchanged\":true,\"negative_decoded\":{\"bytes\":1429596,\"sha256\":\"8e32dc865749ec99dbd1645f3011627839f82a7bdadb15f28cd453553da74d7a\"},\"physical_binding_decoded\":{\"bytes\":113423,\"sha256\":\"9ef0c559a3961a7b2a36c319013a97797660fd3eaf25ba2a80f2ae7abceb0dcb\"},\"owner_logical_rows\":{\"ACTUAL_CASE991_SNAPSHOT.json\":{\"bytes\":24010,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_CASE991_SNAPSHOT.json\",\"sha256\":\"9940a27088e92f5a6f087e4b54c5bfa2bc77ceb42d8b03fa1577e5e44bfe9a56\"},\"ACTUAL_CASE991_WIRE.json\":{\"bytes\":29797,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_CASE991_WIRE.json\",\"sha256\":\"ddfba64799abf0472113308b43e52bf20fa7f9861cb19e9786dd9650c550c239\"},\"ACTUAL_NAMED_CASES.json\":{\"bytes\":55359,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/ACTUAL_NAMED_CASES.json\",\"sha256\":\"d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214\"},\"OWNER_MODEL.py\":{\"bytes\":30908,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/OWNER_MODEL.py\",\"sha256\":\"65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e\"},\"SOURCE_MODEL.original.py\":{\"bytes\":16098,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/query_core/SOURCE_MODEL.original.py\",\"sha256\":\"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3\"}},\"changed_functions\":[\"rankn_typed_classify_common_tensor\",\"rankn_typed_classify_layout\"]}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def bounded(raw,p):
 z=zlib.decompressobj();b=z.decompress(raw,p["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==ident(p),"complete bounded decompression");return b
def prepare_smallint_owner(Q,inputs,F,R,current_reader):
 C=module('_actual_smallint_construction_controller',inputs['construction_controller'],Q['files']['construction_controller']['path'])
 B=module('_actual_smallint_physical_binding',inputs['physical_binder'],Q['files']['physical_binder']['path'])
 for name,row in Q['files'].items():need(current_reader({k:row[k]for k in('path','bytes','sha256')})==inputs[name],'entire stable smallint Owner input '+name)
 need(C.FACTORY==Q['files']['factory']and C.BINDER==Q['files']['physical_binder']and C.READER==Q['files']['original_reader']and C.PRIOR==Q['files']['prior_index']and C.RECOVERY==Q['files']['recovery_report'],'complete actual construction executable identities')
 fq=C.parse(inputs['factory_request']);fr=C.parse(inputs['report'])
 need(set(fq)=={'schema','ready','controller','factory','physical_binder','reader','prior_index','recovery_report','output','resource'},'complete original construction request')
 need(fq['schema']=='r54.smallint.complete-semantic-construction-request.v1'and fq['ready']is True and fq['controller']==Q['files']['construction_controller']and fq['factory']==C.FACTORY and fq['physical_binder']==C.BINDER and fq['reader']==C.READER and fq['prior_index']==C.PRIOR and fq['recovery_report']==C.RECOVERY and fq['output']==C.OUT and fq['resource']==C.RESOURCE,'genuine whole construction request binding')
 need(fr['schema']=='r54.smallint.complete-semantic-owner-union-inputs-report.v1'and fr['status']=='PASS_COMPLETE_SMALLINT_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY','actual complete smallint construction status')
 need(fr['controller']==Q['files']['construction_controller']and fr['factory']==C.FACTORY and fr['physical_binder']==C.BINDER and fr['original_reader']==C.READER and fr['request']==pin(inputs['factory_request']),'actual construction process source identities')
 need(fr['current_endpoint']==Q['current_endpoint']and fr['resource']==C.RESOURCE and fr['counts']==dict(physical=dict(functions=4470,blocks=44363,instructions=211358),semantic=dict(functions=4470,blocks=44456,instructions=211686),owner_functions=132,owner_helpers=14,original_baseline_functions=4456),'all actual source and union counts and original construction resource')
 need(fr['semantic_models_executed']is False and fr['full_SOURCE_admission']is None and fr['negative_controls']==dict(previous=8,current=8,total=16),'input construction is separate from original Owner execution')
 for key,name in(('semantic','semantic'),('union','union'),('previous_c8fd_union','previous_union'),('previous_c8fd_semantic','previous_semantic')):need(fr['outputs'][key]==Q['files'][name],'every whole observed construction output')
 need(fr['outputs']['source_relation']==dict(compressed=Q['files']['delta'],decoded=Q['delta_decoded'])and fr['outputs']['negative_controls']==dict(compressed=Q['files']['negative_controls'],decoded=Q['negative_decoded'])and fr['outputs']['physical_binding']==dict(compressed=Q['files']['physical_binding_proof'],decoded=Q['physical_binding_decoded']),'all complete observed construction proofs')
 aliases=R.validated_aliases(inputs['aliases']);five=[]
 for name,logical in Q['owner_logical_rows'].items():
  need(logical['path']in aliases,'one fixed original Owner logical input')
  row=aliases[logical['path']]
  need(row['logical']==logical and row['actual']==Q['files'][name]and ident(logical)==pin(inputs[name]),'entire original Owner logical and actual file relationship')
  five.append(dict(name=name,logical=logical,actual=row['actual'],complete_bytes_equal=True))
 recovery=C.parse(inputs['recovery_report'])
 need(recovery['schema']=='r54.smallint.original-semantic-input-recovery-report.v1'and recovery['status']=='PASS_COMPLETE_FIXED_ORIGINAL_INPUT_TRANSPORT_ONLY'and recovery['resource']==dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912)and recovery['requested_source_payloads']==7,'genuine complete original seven-input recovery')
 need(recovery['original_HIA_parser_executed']is False and recovery['semantic_models_executed']is False and recovery['compiler_linker_native_executed']is False and recovery['full_SOURCE_admission']is None,'recovery remains transport only')
 need(set(recovery['payloads'])==set(F.SMALLINT_HISTORICAL),'all fixed historical source payloads')
 historical={}
 for name,row in recovery['payloads'].items():
  need(row['decoded']==F.SMALLINT_HISTORICAL[name]and {k:row[k]for k in('logical','actual','compressed','decoded')}==fr['historical_inputs'][name],'complete recovered historical identity and recorded construction input')
  need(row['logical']['path']in aliases and aliases[row['logical']['path']]['logical']==row['logical']and aliases[row['logical']['path']]['actual']==row['actual'],'explicit historical logical and physical relationship')
  historical[name]=bounded(current_reader(row['compressed']),row['decoded'])
 need(historical['baseline']==inputs['baseline']and historical['projection']==inputs['projection'],'original complete baseline and projection bytes')
 metadata={name:current_reader(B.row(name))for name in B.METADATA}
 need(fr['complete_source_metadata']=={name:B.row(name)for name in B.METADATA},'all seven current endpoint metadata rows')
 I=C.parse(metadata['SOURCE_INDEX.json']);P=C.parse(inputs['prior_index']);prior_groups={};current_groups={}
 for group,directory,count in B.GROUPS:
  need(len(P[group])==len(I[group])==count and set(P[group])==set(I[group]),'entire old and new source group populations')
  prior_groups[group]={name:current_reader(row)for name,row in P[group].items()}
  current_groups[group]={name:current_reader(row)for name,row in I[group].items()}
 parser=prior_groups['source82']['tools/current_runtime/build.py']
 need(parser==current_groups['source82']['tools/current_runtime/build.py']and pin(parser)==B.PARSER,'same whole original18797 parser')
 prepared=F.derive_smallint(inputs['physical_binder'],parser,prior_groups,current_groups,metadata,historical)
 need(prepared['semantic']==inputs['semantic']and F.enc(prepared['union'])==inputs['union']and F.enc(prepared['proof'])==bounded(inputs['delta'],Q['delta_decoded']),'whole current4470 semantic,132+14 union and complete original source relation recomputed')
 need(prepared['previous_semantic_raw']==inputs['previous_semantic']and prepared['previous_union_raw']==inputs['previous_union'],'whole original c8fd semantic and130+14 union recomputed')
 need(F.enc(prepared['negative_controls'])==bounded(inputs['negative_controls'],Q['negative_decoded']),'both complete original8 and current8 controls reexecuted exactly')
 need(F.enc(prepared['smallint_physical_binding']['proof'])==bounded(inputs['physical_binding_proof'],Q['physical_binding_decoded']),'entire actual110 physical source binding recomputed')
 need(tuple(B.CHANGED)==tuple(Q['changed_functions'])and len(prepared['union']['functions'])==132 and len(prepared['union']['new_helpers'])==14,'the actual two classifiers and132+14 union')
 source_binding=dict(current_endpoint=Q['current_endpoint'],semantic=pin(inputs['semantic']),union=pin(inputs['union']),complete_relation=Q['delta_decoded'],physical_function_count=4470,semantic_function_count=4470,owner_functions=132,owner_helpers=14,all220_prior_and_current_members_read=True,original70_and19_complete_prefixes_retained=True,previous130_complete_prefixes_retained=True,whole_positioned_inverse=True,original_alias_catalog=Q['files']['aliases'],original_five_aliases=five,previous_c8fd_semantic=pin(inputs['previous_semantic']),previous_c8fd_union=pin(inputs['previous_union']),complete_original16_rejections_reexecuted=True,full_SOURCE_admission=None)
 return prepared['parsed']['definitions'],source_binding

def complete_source_metadata_relation(previous,current,previous_raw,current_raw,old_spec_raw,current_spec_raw,changed_functions):
 old_spec=json.loads(old_spec_raw);new_spec=json.loads(current_spec_raw)
 need(enc(previous)==previous_raw and enc(current)==current_raw,'both whole canonical original Owner results')
 need(previous['status']==current['status']=='PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT','both complete original Owner populations passed')
 need(previous['runtime']==current['runtime']==ident(old_spec['parent_runtime'])==ident(new_spec['parent_runtime']),'one whole original4456 runtime')
 need(previous['spec']==pin(old_spec_raw)and current['spec']==pin(current_spec_raw),'both exact full Owner specifications')
 need(len(old_spec['functions'])==130 and len(new_spec['functions'])==132 and set(new_spec['functions'])-set(old_spec['functions'])==set(changed_functions),'only the two complete classifier source rows are newly included')
 need(all(new_spec['functions'][name]==row for name,row in old_spec['functions'].items()),'all original130 function rows exactly preserved')
 need(old_spec['new_helpers']==new_spec['new_helpers']and len(new_spec['new_helpers'])==14,'all original14 complete helper rows preserved')
 def inverses(spec):return {name:dict(before=ident(row['before']),after=ident(row['after']),whole_inverse=True)for name,row in spec['functions'].items()}
 old_inverse=inverses(old_spec);new_inverse=inverses(new_spec)
 need(previous['full_function_inverses']==old_inverse and current['full_function_inverses']==new_inverse,'both entire actual model source inverse tables')
 expected=copy.deepcopy(previous);expected['spec']=pin(current_spec_raw);expected['full_function_inverses']=new_inverse
 need(enc(expected)==current_raw,'all other original Owner functional, call, step, memory and lifetime fields exactly identical')
 inverse=json.loads(current_raw);inverse['spec']=pin(old_spec_raw);inverse['full_function_inverses']=old_inverse
 need(enc(inverse)==previous_raw,'entire current Owner result inverse to prior130 original observation')
 return dict(schema='r54.smallint.complete-original-owner132-to130-source-metadata-relation.v1',previous_result=pin(previous_raw),current_result=pin(current_raw),previous_spec=pin(old_spec_raw),current_spec=pin(current_spec_raw),whole_forward_inverse=True,exact_fields_changed=['spec','full_function_inverses'],original130_inverse_rows=old_inverse,current132_inverse_rows=new_inverse,exact_two_additional_source_rows={name:new_spec['functions'][name]for name in changed_functions},all_original14_helpers_identical=True,all_other_result_fields_identical=True,all_call_and_step_fields_retained=True,original_complete_model_reexecuted=True,full_SOURCE_admission=None,native_qualification=None)

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
 sr=Path(Q["files"]["source"]["path"]).read_bytes();need(pin(sr)==ident(Q["files"]["source"]),"whole frozen SOURCE reader")
 S=module("_frozen_original_source",sr,Q["files"]["source"]["path"]);read=S.read;put=S.put
 need(read(Q["files"]["source"]["path"],Q["files"]["source"])==sr,"stable exact SOURCE controller")
 self_raw=read(Path(__file__));inputs={n:read(p["path"],p)for n,p in Q["files"].items()}
 result=dict(schema="r54.smallint.exact-original-owner-current132-diagnostic.v1",status="FAIL_SMALLINT_CURRENT_OWNER_DIAGNOSTIC",started_ns=started,controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),inputs=Q["files"],original_resource=Q["resources"],original_owner_callable_unmodified=True,original_model_population_unmodified=True,SOURCE_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
 current_reader=None
 try:
  F=module("_actual_smallint132_factory",inputs["factory"],Q["files"]["factory"]["path"])
  R=module("_original_nine_field_reader",inputs["original_reader"],Q["files"]["original_reader"]["path"]);current_reader=R.Reader()
  actual_definitions,source_binding=prepare_smallint_owner(Q,inputs,F,R,current_reader)
  result["current_source_binding"]=source_binding
  transport=dict(schema="r54.smallint.complete-current132-union-utf8-transport.v1",files={n:dict(pin=Q["files"][n],utf8=inputs[n].decode())for n in("union","projection","report","factory")})
  transport["files"]["delta"]=dict(compressed=Q["files"]["delta"],decoded=Q["delta_decoded"],utf8=bounded(inputs["delta"],Q["delta_decoded"]).decode())
  traw=enc(transport);packed=zlib.compress(traw,6);need(zlib.decompress(packed)==traw,"whole transport inverse")
  result["union_transport"]=dict(compressed=put(out/"COMPLETE_UNION.json.zlib",packed),decoded=pin(traw))
  put(out/"UNION_TRANSPORT_HANDOFF.json",result["union_transport"])
  previous=json.loads(bounded(inputs["old_owner"],Q["files"]["old_owner"]["decoded"]))
  owner=module("_unchanged_original_owner",inputs["OWNER_MODEL.py"],Q["files"]["OWNER_MODEL.py"]["path"])
  model_clock=time.monotonic_ns();model_cpu=time.process_time_ns()
  current=owner.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])
  result["owner_wall_ns"]=time.monotonic_ns()-model_clock;result["owner_cpu_ns"]=time.process_time_ns()-model_cpu
  returned=enc(current);rp=zlib.compress(returned,1);need(zlib.decompress(rp)==returned,"whole returned Owner record even on model failure")
  result["returned_owner"]=dict(compressed=put(out/"COMPLETE_OWNER_RETURNED_RESULT.json.zlib",rp),decoded=pin(returned))
  need(current["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","original complete Owner status")
  for name,row in current["complete_real_helpers"].items():
   need(row["whole_utf8"].encode()==actual_definitions[name]and ident(row)==pin(actual_definitions[name]),"every executed helper equals full current semantic body")
  U=json.loads(inputs["union"])
  need(current["full_function_inverses"]=={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in U["functions"].items()}and current["new_helpers"]=={n:ident(r)for n,r in U["new_helpers"].items()},"all132 complete inverse and14 helper identities")
  result["actual_executed_helper_count"]=len(current["complete_real_helpers"])
  cr=enc(current);cp=zlib.compress(cr,1);need(zlib.decompress(cp)==cr,"whole current Owner compression inverse")
  result["current_owner"]=dict(compressed=put(out/"COMPLETE_CURRENT_OWNER.json.zlib",cp),decoded=pin(cr))
  diffs=[]
  def compare(a,b,path):
   if type(a)is dict and type(b)is dict:
    ka={str(k):k for k in a};kb={str(k):k for k in b};need(len(ka)==len(a)and len(kb)==len(b),"unambiguous JSON key normalization")
    for k in sorted(set(ka)|set(kb)):
     if k not in ka:diffs.append(dict(path=path+"/"+k,kind="added",after=b[kb[k]]))
     elif k not in kb:diffs.append(dict(path=path+"/"+k,kind="removed",before=a[ka[k]]))
     else:compare(a[ka[k]],b[kb[k]],path+"/"+k)
   elif type(a)is list and type(b)is list and len(a)==len(b):
    for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i))
   elif type(a)is not type(b)or a!=b:diffs.append(dict(path=path,kind="changed",before=a,after=b))
  compare(previous,current,"")
  dr=enc(dict(schema="r47.current47.complete-old-new-owner-field-difference.v1",old=Q["files"]["old_owner"],new=result["current_owner"],all_fields_recursively_compared=True,only_json_integer_key_serialization_normalized=True,differences=diffs))
  dp=zlib.compress(dr,6);need(zlib.decompress(dp)==dr,"whole difference compression inverse")
  result["complete_difference"]=dict(compressed=put(out/"COMPLETE_OWNER_DIFFERENCE.json.zlib",dp),decoded=pin(dr))
  result["difference_count"]=len(diffs);result["difference_paths"]=[d["path"]for d in diffs]
  relation=complete_source_metadata_relation(previous,current,bounded(inputs["old_owner"],Q["files"]["old_owner"]["decoded"]),cr,inputs["previous_union"],inputs["union"],Q["changed_functions"])
  relation_raw=enc(relation);relation_compressed=zlib.compress(relation_raw,1)
  need(bounded(relation_compressed,pin(relation_raw))==relation_raw,"whole strict current132-to130 result relation inverse")
  result["current132_to_prior130_relation"]=dict(compressed=put(out/"COMPLETE_CURRENT132_TO_PRIOR130_OWNER_RELATION.json.zlib",relation_compressed),decoded=pin(relation_raw))
  result["complete_original_model_reexecuted"]=True
  result["all_other_functional_call_step_memory_lifetime_fields_identical"]=True
  result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"
 except BaseException as error:
  result["error"]=type(error).__name__+": "+str(error);result["traceback"]=traceback.format_exc()
 finally:
  if current_reader is not None:result["current_source_input_readback"]=put(out/"COMPLETE_CURRENT_SOURCE_INPUT_READBACK.json",current_reader.finish())
  unchanged=[]
  for n,b in inputs.items():need(read(Q["files"][n]["path"],Q["files"][n])==b,"complete final unchanged diagnostic input "+n);unchanged.append(n)
  need(read(Path(__file__),pin(self_raw))==self_raw,"complete controller unchanged");result["final_unchanged_inputs"]=unchanged
  result["elapsed_ns"]=time.monotonic_ns()-clock;result["cpu_ns"]=time.process_time_ns()-cpu;result["maxrss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
  receipt=put(out/"REPORT.json",result);print(json.dumps(dict(status=result["status"],report=receipt),sort_keys=True),flush=True);signal.alarm(0)
 return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
