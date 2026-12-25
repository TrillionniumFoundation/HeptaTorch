async function reviewSharedUABatchMaterializerBinding(IO,H,spec) {
 "use strict";
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b);
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const pin=p=>need(p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete fixed reviewer input pin");
 need(spec&&spec.schema==="heptatorch.shared-ua-batch-materializer.binding-review-input.v1","actual complete review input schema");
 need(spec.authoring.qualifier==="SOURCE_BINDING_ONLY"&&spec.authoring.run_closed_SOURCE_entries===false,"explicit limited authoring scope");
 const preimageRoles=["batch_program","batch_input","materializer_program","materializer_input","object_program","object_input","original_materializer_input","original_contract"];
 need(same(Object.keys(spec.preimages).sort(),preimageRoles.slice().sort()),"all eight complete fixed preimages");
 const outputRoles=["batch_program","batch_input","object_input","materializer_program","materializer_input"];
 need(same(Object.keys(spec.outputs).sort(),outputRoles.slice().sort()),"five complete actual binding outputs");
 const sourceRoles=["program","input","derivation","ready","manifest"];
 need(same(Object.keys(spec.actual_source).sort(),sourceRoles.slice().sort()),"all five true SOURCE authorities");
 const records=[spec.plan,spec.preparation_generator,spec.actual_generator,...preimageRoles.map(k=>spec.preimages[k]),...sourceRoles.map(k=>spec.actual_source[k]),...outputRoles.map(k=>spec.outputs[k]),spec.derivation];
 const byPath=new Map();for(const p of records){pin(p);const old=byPath.get(p.path);need(!old||same(old,p),"one complete input identity per review path");byPath.set(p.path,p);}
 const ordered=[...byPath.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 const values=await Promise.all(ordered.map(async p=>{const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),id(p)),"whole review input "+p.path);return raw;}));
 const raws=new Map(ordered.map((p,i)=>[p.path,values[i]]));
 const read=p=>{need(raws.has(p.path),"whole declared review body");return raws.get(p.path);};
 const selector=spec.generator_selector_derivation;
 need(selector.count===1&&selector.before==="python_count:SI.python_count"&&selector.after==="python_count:SI.python_files","exact actual input census field correction");
 const oldGenerator=read(spec.preparation_generator),actualGenerator=read(spec.actual_generator);
 need(oldGenerator.split(selector.before).length===2&&actualGenerator===oldGenerator.replace(selector.before,selector.after)&&actualGenerator.split(selector.after).length===2&&actualGenerator.replace(selector.after,selector.before)===oldGenerator,"entire one-literal generator forward and inverse");
 const api=Function("return "+actualGenerator)()(H,read(spec.plan));
 const preimages=Object.fromEntries(preimageRoles.map(k=>[k,read(spec.preimages[k])]));
 const source=Object.fromEntries(sourceRoles.map(k=>[k,{pin:spec.actual_source[k],raw:read(spec.actual_source[k])}]));
 source.census_paths=spec.final_census_paths;
 const result=api.derive(preimages,source);
 need(result.status==="DERIVED_FROM_COMPLETE_ACTUAL_SOURCE_AUTHORITY_NOT_EXECUTED"&&result.outputs.length===5,"actual limited derivation returned five bodies");
 for(const row of result.outputs){need(Object.hasOwn(spec.outputs,row.role)&&same(row.pin,spec.outputs[row.role])&&row.raw===read(spec.outputs[row.role]),"entire generated output equals fixed published candidate "+row.role);}
 const full=JSON.parse(read(spec.derivation));
 need(same(full.derived,result.derivation)&&same(full.authoring,spec.authoring)&&same(full.generator_selector_derivation,selector)&&same(full.preparation_generator,spec.preparation_generator)&&same(full.actual_generator,spec.actual_generator),"entire sealed binding derivation value");
 need(read(spec.derivation)===JSON.stringify(full,null,2)+"\n","complete deterministic derivation JSON bytes");
 const SI=JSON.parse(read(spec.actual_source.input)),D=JSON.parse(read(spec.actual_source.derivation)),B=JSON.parse(read(spec.outputs.batch_input)),M=JSON.parse(read(spec.outputs.materializer_input)),OI=JSON.parse(read(spec.outputs.object_input));
 need(same(result.derivation.descriptor_original_object_domain,D.original_object_domain_after),"complete all52-object descriptor domain equals true SOURCE derivation");
 need(B.stage_rows.length===9&&B.stage_rows[8].name==="shared-ua-entry"&&B.process_seconds===600&&same(B.stage_rows.slice(0,8),JSON.parse(preimages.batch_input).stage_rows),"all eight complete original rows preserved before actual ninth");
 need(B.stage_rows[8].profile===SI.profile&&same(B.stage_rows[8].program,spec.actual_source.program)&&same(B.stage_rows[8].input,spec.actual_source.input)&&same(B.stage_rows[8].ready,spec.actual_source.ready),"final actual SOURCE row identity");
 need(same(M.source82_before,SI.source82)&&same(M.client14,SI.client14)&&same(M.final_source,spec.actual_source_without_manifest)&&same(M.original_object_input,spec.outputs.object_input),"complete materializer physical SOURCE and authority binding");
 need(same(OI.source82,SI.source82)&&same(OI.source_input,spec.actual_source.input)&&same(OI.source_derivation,spec.actual_source.derivation)&&same(OI.source_ready,spec.actual_source.ready),"object input uses the true final SOURCE authority");
 const runtimeCounts=x=>({files:x.file_count,python:x.python_count,bytes:x.full_file_bytes});
 return {
  schema:"heptatorch.shared-ua-batch-materializer.binding-review.v1",
  status:"COMPLETE_SHARED_UA_BATCH_M_BINDING_SOURCE_REVIEW_ONLY",
  actual_source:spec.actual_source,actual_generator:spec.actual_generator,
  generator_one_literal_inverse:true,outputs:spec.outputs,derivation:spec.derivation,
  complete_fixed_review_inputs:ordered,whole_read_count:ordered.length,
  whole_read_bytes:ordered.reduce((n,p)=>n+p.bytes,0),
  derivation_assertion_count:result.checks.length,
  ordered_derivation_assertion_log_identity:H.identity(JSON.stringify(result.checks,null,2)+"\n"),
  original_preimages:spec.preimages,
  batch_runtime:runtimeCounts(B),materializer_runtime:runtimeCounts(M),
  original_source_python_field:"python_files",actual_source_python_files:SI.python_files,
  source_census:result.derivation.final_census,
  final_census_paths:result.derivation.final_census_paths,
  original_object_domain:result.derivation.descriptor_original_object_domain,
  exact_definition_preservation:{batch:result.derivation.programs.batch.definitions,materializer:result.derivation.programs.materializer.definitions},
  program_literal_edit_counts:{batch:result.derivation.programs.batch.edits.length,materializer:result.derivation.programs.materializer.edits.length},
  runtime_path_changes:{batch:result.derivation.inputs.batch.difference.files,materializer:result.derivation.inputs.materializer.difference.files},
  api:{batch_bind_slots:5,batch_run_read_arguments:3,materializer_bind_slots:8,materializer_run_read_arguments:10,stage_arities:[13,14,15,16,17,18,19,20,21]},
  preserved:{whole_batch_process_seconds:600,original_eight_stages:true,original_object_program:true,original_Conv_source_state:true,both_physical_SOURCE_gates:true,all82_unit64_client14:true,retained68:true,original14_limits:true,complete_SOURCE_ADMISSION_before_first_cold:true,original65process_68product_two_cold_gates:true,independent_read_after_SAVED:true},
  qualification:{actual_CPython_execution:false,actual_SOURCE_pipeline_execution:false,original_closed_SOURCE_entries_replayed:false,actual_cold_build:false,actual_native_execution:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,actual_runtime_measured:false,Actions_accessed:false,refs_written:false}
 };
}
