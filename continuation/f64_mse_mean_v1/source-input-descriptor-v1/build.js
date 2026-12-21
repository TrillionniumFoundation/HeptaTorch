"use strict";
function createMseSourceInputSets(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function build(fixed,readWhole,capture){
  const checks=[],inputs=[],need=(v,l)=>{if(!v)throw Error("MSE SOURCE inputs: "+l);checks.push({label:l,passed:true});};
  async function read(p,label){const raw=await readWhole(p,label);need(["blob_sha","bytes","sha256"].every(k=>id(raw)[k]===p[k]),"whole "+label);inputs.push(norm(p));return raw;}
  const M=JSON.parse(await read(fixed.reporting_interface,"final complete reporting interface"));
  const D=JSON.parse(await read(M.reporting_inputs,"complete actual bind inventory"));
  const S=JSON.parse(await read(M.source_contract,"current SOURCE descriptor"));
  const N=JSON.parse(await read(M.native_contract,"current immutable native descriptor"));
  const plan=JSON.parse(await read(S.complete_plan_manifest,"all ordered physical plan pieces"));
  const roles=["current_source_report","parent3963_source_report","parent3960_source_report","consumer_source_report"],counts=[273,248,164,24],sets={},closure=new Map();
  function add(map,p,label){
   p=norm(p);need(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&!p.path.split("/").some(x=>!x||x==="."||x==="..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete physical pin "+label);
   need(!map.has(p.path)||eq(map.get(p.path),p),"one immutable identity "+p.path);map.set(p.path,p);
  }
  function sorted(map){return[...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
  for(let i=0;i<roles.length;i++){
   const role=roles[i],item=D[role],map=new Map();for(const p of item.files){add(map,p,role);add(closure,p,"complete closure");}
   const files=sorted(map);need(files.length===item.count&&item.count===counts[i]&&eq(files,item.files.map(norm).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0))&&files.reduce((n,p)=>n+p.bytes,0)===item.bytes,"complete declared count, all exact pins, normalized Python path order and bytes "+role);
   sets[role]={files,count:files.length,bytes:item.bytes};
  }
  for(const role of roles.slice(1,3))for(const p of sets[role].files)need(sets.current_source_report.files.some(x=>eq(x,p)),"all original parent inputs retained "+role);
  const repo=new Map(),base=M.native_contract.path.slice(0,M.native_contract.path.lastIndexOf("/"));
  const direct=[M.native_contract,M.source_contract,M.source_checker,S.manifest,S.complete_plan_manifest,S.aggregate_reconstruction,S.source_interface,S.lineage,S.immediate_parent_checker,S.immediate_parent_contract,{path:base+"/portable.py",...N.local_inputs["portable.py"]},N.dependencies.probe_composer,{path:base+"/probe.hepta",...N.probe}];
  const extra=[S.reporting_successor.historical_source_contract,S.reporting_successor.parent_reporting_checker,S.reporting_successor.parent_reporting_inverse];
  for(const p of [...direct,...extra,...plan.complete_ordered_parts,...S.complete_units])add(repo,p,"actual unchanged prepare bind");
  const repository=sorted(repo);
  need(repository.length===87&&eq(repository,D.preparation.repository.files.map(norm).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0))&&D.preparation.generated_input_count===66&&D.preparation.generated_input_paths.length===66,"all87 exact repository and66 generated preparation identities");
  const files=sorted(closure);sets.complete_checkout_closure={files,count:files.length,bytes:files.reduce((n,p)=>n+p.bytes,0)};
  need(files.length===288,"complete source/native declared checkout closure");
  const descriptor={schema:"heptatorch.mse3991.complete-source-input-sets.v1",status:"SOURCE_ONLY_EXACT_DECLARED_RUNTIME_INPUTS",...sets,source_interface:fixed.reporting_interface,complete_report_provenance:M.interfaces.reporting_parent_wrapper,additional_preparation_repository_inputs:extra.map(norm),preparation_repository_inputs:repository,preparation_generated_input_paths:D.preparation.generated_input_paths,preparation_output_paths:D.preparation.complete_output_paths,actual_CPython:false,actual_native:false,actual_Torch:false,logical_aggregate_reads:0,logical_plan_reads:0,consumer_control_declaration_is_not_an_execution_report:true};
  const raw=JSON.stringify(descriptor,null,2)+"\n";
  const result={schema:"heptatorch.mse3991.complete-source-input-set-generation.v1",fixed,complete_input_pins:inputs,complete_checks:checks,checks:checks.length,after:{path:"tools/public_tensor_training_f64_mse_main3908_v1/activation/source-inputs.json",...id(raw),complete_utf8:raw},complete_source_input_counts:Object.fromEntries(Object.entries(sets).map(([k,v])=>[k,v.count])),preparation_counts:{repository:87,generated:66},new_collection_paths:["public/source.json",...D.preparation.complete_output_paths.map(p=>"native/"+p)],collection_count:75,source_only:true,actual_CPython:false,actual_native:false,refs_written:false};
  need(result.new_collection_paths.length===75&&new Set(result.new_collection_paths).size===75,"whole combined public1/native74 SOURCE artifact population");
  result.checks=checks.length;
  const out=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete-source-input-descriptor-before-return",out);return out;
 }
 return{build};
}
