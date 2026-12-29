function deriveQueryV5(old,B,E,decodeBase64){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256,copy=x=>JSON.parse(JSON.stringify(x));
 const H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1";
 const oldRoot=H+"/r54-c8fd-query-source-controls-v4",newRoot=H+"/r54-c8fd-query-source-controls-v5";
 const oldUnit="heptatorch-r47-c188-r54-c8fd-source-v4-followupv2.service",newUnit="heptatorch-r47-c188-r54-c8fd-source-v5-followupv2.service";
 const oldName="r54-c8fd-source-v4",newName="r54-c8fd-source-v5",prefix="query-page-cursor-v1/";
 const result={},inverseRows={};
 function fullRecord(before,after,edits,schema){return {schema,before:{...B.pin(before),whole_utf8:before},after:{...B.pin(after),whole_utf8:after},edits};}
 function patch(before,changes,schema){
  let value=before;const edits=[];
  for(const [a,b,label]of changes){const at=value.indexOf(a);need(at>=0&&value.indexOf(a,at+a.length)===-1,"unique original "+label);const next=value.slice(0,at)+b+value.slice(at+a.length);need(next.indexOf(b)===at&&next.indexOf(b,at+b.length)===-1,"unique replacement "+label);edits.push({label,offset:B.utf8(value.slice(0,at)).length,before:a,after:b,whole_before:B.pin(value),whole_after:B.pin(next)});value=next;}
  return fullRecord(before,value,edits,schema);
 }
 function verifyInverse(record){
  need(same(B.pin(record.before.whole_utf8),record.before)&&same(B.pin(record.after.whole_utf8),record.after),"entire inverse endpoint pins");
  let value=record.before.whole_utf8;
  for(const e of record.edits){const a=e.before??e.before_utf8,b=e.after??e.after_utf8,at=value.indexOf(a);need(at>=0&&value.indexOf(a,at+a.length)===-1&&B.utf8(value.slice(0,at)).length===e.offset&&same(B.pin(value),e.whole_before),"complete unique forward input");value=value.slice(0,at)+b+value.slice(at+a.length);need(same(B.pin(value),e.whole_after),"complete forward output");}
  need(value===record.after.whole_utf8,"whole forward endpoint");
  for(const e of [...record.edits].reverse()){const a=e.before??e.before_utf8,b=e.after??e.after_utf8,at=value.indexOf(b);need(at>=0&&value.indexOf(b,at+b.length)===-1&&same(B.pin(value),e.whole_after),"complete unique reverse input");value=value.slice(0,at)+a+value.slice(at+b.length);need(same(B.pin(value),e.whole_before),"complete reverse output");}
  need(value===record.before.whole_utf8,"whole reverse endpoint");
  return {before:B.pin(record.before.whole_utf8),after:B.pin(record.after.whole_utf8),edits:record.edits.length,whole_forward_reverse:true};
 }
 function append(record,extra){need(record.after.whole_utf8===extra.before.whole_utf8,"prior cumulative exact endpoint");return {...record,after:extra.after,edits:[...record.edits,...extra.edits]};}
 function path(p){need(typeof p==="string"&&p.startsWith(oldRoot+"/"),"exact old query-root child");return newRoot+p.slice(oldRoot.length);}
 function rowAt(p,raw){return {path:p,...B.pin(raw)};}
 function remap(x){if(Array.isArray(x))return x.map(remap);if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,remap(v)]));if(typeof x==="string"&&x.startsWith(oldRoot+"/"))return path(x);return x;}
 function metadata(beforeRaw,afterRaw,allowed,schema){
  const a=JSON.parse(beforeRaw),b=JSON.parse(afterRaw);need(E(a)===beforeRaw&&E(b)===afterRaw,"entire metadata original encoding");
  need(Object.keys(a).sort().join("\n")===Object.keys(b).sort().join("\n"),"metadata whole key set");
  const changes=[];for(const k of Object.keys(a)){if(E(a[k])!==E(b[k])){need(allowed.includes(k),"only declared metadata field "+k);changes.push({path:[k],before:a[k],after:b[k]});}}
  let forward=copy(a);for(const c of changes){need(E(forward[c.path[0]])===E(c.before),"metadata forward before");forward[c.path[0]]=copy(c.after);}need(E(forward)===afterRaw,"entire metadata forward");
  let reverse=copy(b);for(const c of [...changes].reverse()){need(E(reverse[c.path[0]])===E(c.after),"metadata inverse after");reverse[c.path[0]]=copy(c.before);}need(E(reverse)===beforeRaw,"entire metadata reverse");
  return {schema,before:{...B.pin(beforeRaw),whole_utf8:beforeRaw},after:{...B.pin(afterRaw),whole_utf8:afterRaw},allowed_changes:allowed,changes,all_other_fields_unchanged:true,ready:false};
 }
 const iInv=patch(old["CURRENT_QUERY_INTEGRATION.py"],[[oldUnit,newUnit,"exact v5 unit identity only"]],"r54.c8fd.query-v4-v5-integration-whole-inverse.v1");
 const tInv=patch(old["CURRENT_QUERY_GROUP_TASK.py"],[[oldUnit,newUnit,"exact v5 unit identity only"]],"r54.c8fd.query-v4-v5-task-whole-inverse.v1");
 result["CURRENT_QUERY_INTEGRATION.py"]=iInv.after.whole_utf8;result["CURRENT_QUERY_GROUP_TASK.py"]=tInv.after.whole_utf8;
 result["INTEGRATION_V4_V5_UNIT_WHOLE_INVERSE.json"]=E(iInv);result["TASK_V4_V5_UNIT_WHOLE_INVERSE.json"]=E(tInv);
 const wholeI=append(JSON.parse(old["WHOLE_INTEGRATION_INVERSE.json"]),iInv),wholeT=append(JSON.parse(old["WHOLE_TASK_INVERSE.json"]),tInv);
 result["WHOLE_INTEGRATION_INVERSE.json"]=E(wholeI);result["WHOLE_TASK_INVERSE.json"]=E(wholeT);
 need(wholeI.edits.length===18&&wholeT.edits.length===6,"complete v5 cumulative history");
 inverseRows.integration=verifyInverse(wholeI);inverseRows.child=verifyInverse(wholeT);verifyInverse(iInv);verifyInverse(tInv);
 const oldAsset=JSON.parse(old["ASSETS.json"]),asset=copy(oldAsset);need(oldAsset.output===oldRoot,"original asset root");asset.output=newRoot;
 for(const f of asset.files){f.path=path(f.path);if(f.name===prefix+"PAGE_CURSOR_QUERY_INTEGRATION.py")f.utf8=result["CURRENT_QUERY_INTEGRATION.py"];else if(f.name===prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py")f.utf8=result["CURRENT_QUERY_GROUP_TASK.py"];const raw=f.encoding==="utf-8"?f.utf8:decodeBase64(f.data_base64);Object.assign(f,B.pin(raw));}
 need(asset.files.length===22&&asset.files.reduce((n,f)=>n+f.bytes,0)===575611,"complete unchanged asset population and bytes");
 const packet=remap(JSON.parse(old["PAGE_CURSOR_QUERY_INPUTS.json"]));need(packet.unit===oldUnit&&packet.stage_name===oldName,"original packet identity");packet.unit=newUnit;packet.stage_name=newName;Object.assign(packet.page_inputs.integration,B.pin(result["CURRENT_QUERY_INTEGRATION.py"]));
 result["PAGE_CURSOR_QUERY_INPUTS.json"]=E(packet);
 const extra=copy(JSON.parse(old["ANCILLARY.json"]));need(extra.output===oldRoot,"original ancillary root");extra.output=newRoot;
 for(const f of extra.files){f.path=path(f.path);if(result[f.name]!==undefined)f.utf8=result[f.name];Object.assign(f,B.pin(f.utf8));}
 const wholeM=JSON.parse(extra.files.find(f=>f.name==="WHOLE_MODEL_INVERSE.json").utf8);inverseRows.model=verifyInverse(wholeM);need(wholeM.edits.length===3,"original three identity model edits retained");
 result["ASSETS.json"]=E(asset);result["ANCILLARY.json"]=E(extra);
 const rows=Object.fromEntries([...asset.files,...extra.files].map(f=>[f.name,{path:f.path,bytes:f.bytes,sha256:f.sha256}]));
 const binding=remap(JSON.parse(old["QUERY_ASSET_BINDING.expected.json"]));
 binding.stage_name=newName;binding.unit=newUnit;binding.assets=Object.fromEntries(asset.files.map(f=>[f.name,rows[f.name]]));binding.page_inputs=packet.page_inputs;
 binding.whole_control_inverses=Object.fromEntries(["WHOLE_INTEGRATION_INVERSE.json","WHOLE_TASK_INVERSE.json","WHOLE_MODEL_INVERSE.json"].map(n=>[n,rows[n]]));
 binding.original_binding=rows["PRIOR_QUERY_ASSET_UNIT_BINDING.json"];binding.bound_inputs=rows["PAGE_CURSOR_QUERY_INPUTS.json"];
 result["QUERY_ASSET_BINDING.expected.json"]=E(binding);
 const beforeTransforms=' transforms={"PAGE_CURSOR_QUERY_INTEGRATION.py":("WHOLE_INTEGRATION_INVERSE.json",17),"PAGE_CURSOR_QUERY_GROUP_TASK.py":("WHOLE_TASK_INVERSE.json",5),"inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py":("WHOLE_MODEL_INVERSE.json",3)}';
 const afterTransforms=beforeTransforms.replace('"WHOLE_INTEGRATION_INVERSE.json",17','"WHOLE_INTEGRATION_INVERSE.json",18').replace('"WHOLE_TASK_INVERSE.json",5','"WHOLE_TASK_INVERSE.json",6');
 const beforeRule=' need(packet["stage_name"]=="r54-c8fd-source-v4"and packet["unit"]==I.K["unit"]=="heptatorch-r47-c188-r54-c8fd-source-v4-followupv2.service","exact original supervisor unit rule")';
 const afterRule=beforeRule.replaceAll(oldName,newName);
 const materializerInv=patch(old["MATERIALIZE.py"],[[beforeTransforms,afterTransforms,"whole exact cumulative inverse counts"],[beforeRule,afterRule,"exact v5 name and unit"]],"r54.c8fd.query-v4-v5-materializer-whole-inverse.v1");
 verifyInverse(materializerInv);result["MATERIALIZE.py"]=materializerInv.after.whole_utf8;result["MATERIALIZER_WHOLE_INVERSE.json"]=E(materializerInv);
 const request=copy(JSON.parse(old["REQUEST.json"]));request.output=newRoot;
 request.controller=rowAt(H+"/r54-c8fd-query-source-v5.MATERIALIZE.py",result["MATERIALIZE.py"]);
 request.asset_bundle=rowAt(H+"/r54-c8fd-query-source-v5.ASSETS.json",result["ASSETS.json"]);
 request.ancillary_bundle=rowAt(H+"/r54-c8fd-query-source-v5.ANCILLARY.json",result["ANCILLARY.json"]);
 result["REQUEST.json"]=E(request);
 const launch=copy(JSON.parse(old["LAUNCH.json"]));launch.args[3]=request.controller.path;launch.args[5]=H+"/r54-c8fd-query-source-v5.REQUEST.json";launch.args[7]=B.pin(result["REQUEST.json"]).sha256;launch.idempotency_key="r54-c8fd-query-source-materialization-v5";result["LAUNCH.json"]=E(launch);
 const contract=remap(JSON.parse(old["PRODUCER_CONTRACT.prepared.json"]));contract.schema="r54.c8fd.query-v5-producer-interface.prepared.v1";contract.query_root=newRoot;contract.stage_name=newName;contract.unit=newUnit;
 contract.integration=rows[prefix+"PAGE_CURSOR_QUERY_INTEGRATION.py"];contract.child=rows[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"];contract.packet=rows["PAGE_CURSOR_QUERY_INPUTS.json"];contract.binding_expected=rowAt(newRoot+"/QUERY_ASSET_BINDING.json",result["QUERY_ASSET_BINDING.expected.json"]);
 contract.whole_control_inverse_edits={integration:18,child:6,model:3};
 contract.final_query_inputs=[...asset.files.map(f=>rows[f.name]),...["WHOLE_INTEGRATION_INVERSE.json","WHOLE_MODEL_INVERSE.json","WHOLE_TASK_INVERSE.json","PRIOR_QUERY_ASSET_UNIT_BINDING.json"].map(n=>rows[n])];
 contract.final_query_input_bytes=contract.final_query_inputs.reduce((n,r)=>n+r.bytes,0);need(contract.final_query_inputs.length===26&&contract.final_query_input_bytes===963887,"entire exact26 final read plan");
 result["PRODUCER_CONTRACT.prepared.json"]=E(contract);
 const metas=[
 ["PAGE_CURSOR_QUERY_INPUTS.json","PACKET_WHOLE_METADATA_INVERSE.json",["page_inputs","stage_name","unit"],"packet"],
 ["QUERY_ASSET_BINDING.expected.json","BINDING_WHOLE_METADATA_INVERSE.json",["assets","page_inputs","whole_control_inverses","original_binding","bound_inputs","stage_name","unit"],"binding"],
 ["REQUEST.json","REQUEST_WHOLE_METADATA_INVERSE.json",["ancillary_bundle","asset_bundle","controller","output"],"request"],
 ["LAUNCH.json","LAUNCH_WHOLE_METADATA_INVERSE.json",["args","idempotency_key"],"launch"],
 ["PRODUCER_CONTRACT.prepared.json","PRODUCER_CONTRACT_WHOLE_METADATA_INVERSE.json",["schema","query_root","stage_name","unit","integration","child","packet","binding_expected","whole_control_inverse_edits","final_query_inputs","final_query_input_bytes"],"producer-contract"]];
 const metaSummary=[];
 for(const [name,out,allowed,label]of metas){const inv=metadata(old[name],result[name],allowed,"r54.c8fd.query-v4-v5-"+label+"-whole-metadata-inverse.v1");result[out]=E(inv);metaSummary.push({file:name,changed_fields:inv.changes.map(c=>c.path[0]),whole_forward_inverse:true});}
 const unchanged=[];
 for(let i=0;i<asset.files.length;i++){const a=oldAsset.files[i],b=asset.files[i];need(a.name===b.name&&E(a.previous)===E(b.previous)&&a.same_bytes===b.same_bytes&&a.encoding===b.encoding,"exact preserved original-role fields");if(a.name!==prefix+"PAGE_CURSOR_QUERY_INTEGRATION.py"&&a.name!==prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"){need((a.utf8??a.data_base64)===(b.utf8??b.data_base64)&&same(a,b),"every other asset full byte unchanged");unchanged.push({name:a.name,before:{bytes:a.bytes,sha256:a.sha256},after:{bytes:b.bytes,sha256:b.sha256}});}}
 need(unchanged.length===20,"twenty full assets unchanged from v4");
 const prior=JSON.parse(extra.files.find(f=>f.name==="PRIOR_QUERY_ASSET_UNIT_BINDING.json").utf8);let original17=0,same14=0;
 for(const f of asset.files){const raw=f.encoding==="utf-8"?f.utf8:decodeBase64(f.data_base64);need(same(B.pin(raw),f),"all22 full content pins");if(f.previous!==null){original17++;need(E(f.previous)===E(prior.assets[f.name]),"exact historical original17 row");if(f.same_bytes){same14++;need(same(f,f.previous),"original unchanged byte identity");}}}
 need(original17===17&&same14===14,"original14 unchanged3 derived5 added retained");
 need(E(packet.current_endpoint)===E(JSON.parse(old["PAGE_CURSOR_QUERY_INPUTS.json"]).current_endpoint),"current110 canonical/origin/map unchanged");
 const review={schema:"r54.c8fd.query-v5-static-identity-review.v1",status:"PASS_COMPLETE_STATIC_IDENTITY_DERIVATION_ONLY",before_root:oldRoot,after_root:newRoot,before_unit:oldUnit,after_unit:newUnit,only_two_code_changes:[{name:"integration",before:B.pin(old["CURRENT_QUERY_INTEGRATION.py"]),after:B.pin(result["CURRENT_QUERY_INTEGRATION.py"]),only_unique_unit_string:true},{name:"child",before:B.pin(old["CURRENT_QUERY_GROUP_TASK.py"]),after:B.pin(result["CURRENT_QUERY_GROUP_TASK.py"]),only_unique_unit_string:true}],materializer_changes:2,whole_inverse_counts:inverseRows,metadata_inverse_fields:metaSummary,full_query_asset_count:22,asset_bytes:575611,byte_identical_assets:unchanged,final_query_input_count:26,final_query_input_bytes:963887,final_query_inputs:contract.final_query_inputs,original_four_groups_unchanged:true,complete_owner_relation_unchanged:true,all67_cases65535_descriptors256_page_tails_unchanged:true,current12_factory_and6_binding_controls_unchanged:true,three_model_identity_edits_unchanged:true,original_source_resource:contract.resource,materialization_resource:request.resource,AST_executed:false,H_materialization_executed:false,model_executed:false,native_executed:false,full_SOURCE_admission:null};
 result["STATIC_IDENTITY_REVIEW.json"]=E(review);
 return {files:result,review,contract,materialization_request:request,launch};
}