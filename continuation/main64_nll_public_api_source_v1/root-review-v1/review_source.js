function createNllPublicApiRootSourceReadback() {
 "use strict";
 return async function readback(IO,H,INPUT,onProgress) {
  let checks=0,whole_reads=0,whole_bytes=0;
  const reads=[],readPaths=new Map();
  const canonical=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]))):x;
  const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const need=(ok,label)=>{checks++;if(!ok)throw Error("new NLL root SOURCE readback: "+label);};
  async function read(pin) {
   need(pin&&typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.split("/").includes(".."),"complete relative physical pin");
   need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=1048576,"physical whole-body size gate");
   const raw=await IO.read(pin);
   need(typeof raw==="string"&&same(H.identity(raw),pin),"complete physical three identities "+pin.path);
   const old=readPaths.get(pin.path);need(!old||same(old,pin),"one identity per physical path");
   readPaths.set(pin.path,pin);reads.push({path:pin.path,...identity(pin)});whole_reads++;whole_bytes+=pin.bytes;
   return raw;
  }
  async function json(pin){return JSON.parse(await read(pin));}
  async function completeEqual(carrier,expected,label) {
   need(carrier&&typeof carrier.logical_path==="string"&&same(H.identity(expected),carrier.identity),"recomputed complete logical identity "+label);
   if(carrier.whole){
    need(!carrier.parts_manifest&&!carrier.parts&&same(carrier.whole,carrier.identity),"one whole logical carrier "+label);
    need(await read(carrier.whole)===expected,"whole output byte equality "+label);return;
   }
   need(carrier.parts_manifest&&Array.isArray(carrier.parts)&&carrier.parts.length>0,"explicit complete part carrier "+label);
   const manifest=await json(carrier.parts_manifest);
   need(manifest.schema==="heptatorch.complete-utf8-parts.v1"&&manifest.logical_path===carrier.logical_path&&same(manifest.original,carrier.identity),"complete parts authority "+label);
   need(equal(manifest.parts,carrier.parts)&&manifest.part_bytes===400000,"complete ordered part roster "+label);
   const bytes=H.utf8(expected);let offset=0;
   for(let n=0;n<carrier.parts.length;n++){
    const p=carrier.parts[n];
    need(p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000,"every contiguous bounded part "+label);
    const raw=await read(p.pin),actual=H.utf8(raw);
    need(actual.length===p.pin.bytes&&offset+actual.length<=bytes.length,"part complete byte range "+label);
    let matches=true;for(let k=0;k<actual.length;k++)if(actual[k]!==bytes[offset+k]){matches=false;break;}
    need(matches,"every original output byte "+label+" part "+n);offset+=actual.length;
   }
   need(offset===bytes.length&&offset===carrier.identity.bytes,"complete EOF and length "+label);
  }
  const RI=await json(INPUT);
  need(RI.schema==="heptatorch.nll-public-api-root-source-readback-input.v1"&&RI.source_author_entry_closed===true&&equal(RI.old_entries_allowed_to_invoke,[]),"separate new root invocation");
  const I=await json(RI.construction_input),O=await json(RI.construction_output_index),D=await json(RI.complete_source_binding);
  need(O.status==="COMPLETE_NEW_HOSTED_SOURCE_CONSTRUCTION_ONLY"&&O.units_completed===64,"fixed completed source candidate");
  need(equal(O.input,RI.construction_input)&&equal(O.generator,RI.constructor)&&equal(O.driver,RI.construction_driver),"complete output authority");
  need(same(O.finding.identity,RI.expected_finding)&&O.checks===RI.expected_constructor_checks,"fixed complete author finding");
  need(O.payload.length+1===RI.physical_output_count&&RI.physical_output_count===153,"all sealed output membership");
  need(equal(D.output_index,RI.construction_output_index)&&equal(D.construction_input,RI.construction_input)&&equal(D.generator,RI.constructor),"complete binding authorities");
  need(D.production_SOURCE_program===null&&D.production_input===null&&D.qualification.transferred===false,"artifact qualification boundary");
  const constructorRaw=await read(RI.constructor);
  await read(RI.construction_driver);await read(RI.author_entry);
  const parserRaw=await read(I.authorities.parser),graphRaw=await read(I.authorities.graph_and_domain);
  const F=Function(parserRaw+";return {parseCompleteHIA};")();
  const G=Function(graphRaw+";return createSharedUASourceIntegration;")()(H,F,null);
  const K=Function(constructorRaw+";return createNllPublicApiSourceConstruction;")()(H,F,G);
  const readonlyIO={read,put:async()=>{throw Error("root source readback never creates source artifacts");}};
  // Reuse the fixed pure methods in a new read-only gate. Neither stored
  // runNllPublicApiSourceConstruction nor constructAndSealNllPublicApiSource is invoked.
  const state=await K.prepare(readonlyIO,I);
  await completeEqual(O.after_runtime,state.after_runtime,"new complete runtime");
  await completeEqual(O.after_manifest,state.after_manifest_raw,"new complete manifest");
  await completeEqual(O.after_client_inputs,state.after_client_inputs_raw,"new original-schema CLIENT_INPUTS");
  need(equal(Object.keys(O.after_units).sort(),Object.keys(state.after_units).sort()),"exact three after unit carriers");
  for(const [path,body]of Object.entries(state.after_units))await completeEqual(O.after_units[path],body,path);
  need(equal(Object.keys(O.after_clients).sort(),Object.keys(state.after_client_raw).sort()),"exact three current client carriers");
  for(const [path,body]of Object.entries(state.after_client_raw))await completeEqual(O.after_clients[path],body,path);
  const expectedPrepare={
   schema:"heptatorch.nll-public-api-source-prepare.partial.v1",status:"PARTIAL_COMPLETE_TARGET_FILES_ONLY",
   driver:O.driver,input:O.input,generator:O.generator,component:I.component.ready,parent:I.parent.ready,
   units_completed:0,full64_graph_pending:true,original52_domain_pending:true,checks:state.checks,
   runtime:O.after_runtime,manifest:O.after_manifest,client_inputs:O.after_client_inputs,units:O.after_units,clients:O.after_clients,
   source82_before:state.before_source82,source82_after:state.after_source82,client14_before:state.client14_before,client14_after:state.client14_after,
   actual_CPython_or_native_executed:false,qualification_transferred:false
  };
  need(await read(O.prepared)===JSON.stringify(expectedPrepare,null,2)+"\n","complete partial checkpoint independently agrees");
  if(onProgress)await onProgress({stage:"root-prepare-readback",units_completed:0,checks,constructor_checks:state.checks});
  need(O.unit_checkpoints.length===64,"all64 fixed checkpoint descriptors");
  for(let index=0;index<64;index++){
   const row=await K.inspectUnit(readonlyIO,state,index),stored=O.unit_checkpoints[index];
   need(stored.index===index&&stored.name===row.name,"ordered complete unit checkpoint "+index);
   await completeEqual(stored.record,JSON.stringify(row,null,2)+"\n","unit "+index+" "+row.name);
   if(onProgress)await onProgress({stage:"root-unit-readback",units_completed:index+1,checks,constructor_checks:state.checks,checkpoint:stored.record.whole??stored.record.parts_manifest});
  }
  const result=await K.finish(readonlyIO,state),finding=result.finding;
  need(finding.checks===RI.expected_constructor_checks&&equal(finding.after_counts,RI.expected_counts),"fresh complete source census/check count");
  need(equal(finding.original_object_domain_after.counts,RI.expected_domain),"fresh complete original52 domain");
  need(same(H.identity(result.artifacts.runtime),O.after_runtime.identity)&&same(H.identity(result.artifacts.manifest),O.after_manifest.identity)&&same(H.identity(result.artifacts.client_inputs),O.after_client_inputs.identity),"target files unchanged through complete global checks");
  await completeEqual(O.graph_before,result.artifacts.graph_before,"all original graph nodes and edges");
  await completeEqual(O.graph_after,result.artifacts.graph_after,"all new graph nodes and edges");
  await completeEqual(O.complete_unit_records,result.artifacts.complete_unit_records,"all complete unit records");
  const findingRaw=JSON.stringify(finding,null,2)+"\n";
  need(same(H.identity(findingRaw),RI.expected_finding),"complete author finding independently reproduced");
  await completeEqual(O.finding,findingRaw,"complete sealed author finding");
  for(const key of ["before_counts","after_counts","source82_before","source82_after","client14_before","client14_after","original14_limits","changed_source_paths","unchanged_source_files","changed_units","unchanged_units","changed_clients","unchanged_clients","changed_functions","added_functions","unchanged_original_core_functions","source_deltas","count_convention","module_plan","graph_summaries","current_complete_callers","full_logical_call_edge_changes","original_object_domain_before","original_object_domain_after","retained68","original_capsules_and_history"]){
   need(equal(D[key],finding[key]),"whole binding field "+key);
  }
  need(equal(D.client14,finding.client14_after)&&equal(D.retained_parent_runtime_input.files,state.PI.files),"complete current clients and retained parent descriptors");
  need(equal(O.counts,finding.after_counts)&&equal(O.graph_summaries,finding.graph_summaries)&&equal(O.original52_domain_counts,finding.original_object_domain_after.counts),"whole output summary equal fresh values");
  const sourceAfter=Object.fromEntries(D.complete_source82_carriers.map(r=>[r.path,r.identity]));
  const clientAfter=Object.fromEntries(D.complete_current_client14_carriers.map(r=>[r.path,r.identity]));
  need(D.complete_source82_carriers.length===82&&Object.keys(sourceAfter).length===82&&equal(sourceAfter,finding.source82_after),"complete after82 carrier authority");
  need(D.complete_current_client14_carriers.length===14&&Object.keys(clientAfter).length===14&&equal(clientAfter,finding.client14_after),"complete after14 carrier authority");
  const expectedPaths=new Map();
  for(const p of [...O.payload,RI.construction_output_index]){
   need(!expectedPaths.has(p.path),"unique full output physical path");
   expectedPaths.set(p.path,p);need(readPaths.has(p.path)&&same(readPaths.get(p.path),p),"every declared output body actually read "+p.path);
  }
  need(expectedPaths.size===RI.physical_output_count,"complete sealed output set read");
  const out={
   schema:"heptatorch.nll-public-api-new-root-source-readback.v1",
   status:"PASS_NEW_COMPLETE_HOSTED_SOURCE_READBACK_ONLY",
   input:INPUT,construction_output_index:RI.construction_output_index,complete_source_binding:RI.complete_source_binding,
   complete_finding:RI.expected_finding,complete_finding_byte_equal:true,
   constructor_checks:finding.checks,readback_checks:checks,whole_reads,whole_bytes,unique_physical_reads:readPaths.size,
   source82_complete_before_reads:82,current_client14_complete_before_reads:14,units_completed:64,complete_sealed_outputs_read:expectedPaths.size,
   before_counts:finding.before_counts,after_counts:finding.after_counts,graph_summaries:finding.graph_summaries,
   original52_domain_counts:finding.original_object_domain_after.counts,
   immutable_output_bytes_not_only_identities_checked:true,source_bodies_written_to_external_cache:false,
   old_author_entry_invoked:false,old_construction_driver_invoked:false,old4400_entry_invoked:false,
   fixed_pure_methods_reused:true,root_execution_independent_of_author_invocation:true,
   actual_CPython_executed:false,actual_compile_executed:false,actual_native_executed:false,
   physical_stack_pending:true,original252_qualification_transferred:false,qualification_transferred:false,
   completed_checks:finding.completed_checks,pending_checks:finding.pending_checks,
   complete_physical_read_roster:reads
  };
  if(onProgress)await onProgress({stage:"root-finished",units_completed:64,checks,constructor_checks:finding.checks,complete_finding_byte_equal:true});
  return out;
 };
}
