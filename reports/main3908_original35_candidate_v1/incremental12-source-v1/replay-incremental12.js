async function replayMain3908IncrementalSourceReady(ready, readBlobRawString, U) {
"use strict";
const checks=[], reads=[], cache=new Map(), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function check(value,label){checks.push({label,pass:value===true});if(value!==true)throw Error(label);}
async function read(pin,label){
 check(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"complete Git locator "+label);
 let raw=cache.get(pin.blob_sha);
 if(raw===undefined){raw=await readBlobRawString(pin.blob_sha);check(typeof raw==="string","complete raw string "+label);cache.set(pin.blob_sha,raw);reads.push({blob_sha:pin.blob_sha,...U.identity(raw)});}
 const id=U.identity(raw);check(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole bytes and SHA "+label);return raw;
}
const input=JSON.parse(await read(ready.complete_input,"incremental input"));
check(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed canonical parent");
check(input.schema==="heptatorch.main3908.original35.incremental12-input.v1","exact incremental source schema");
const prior=JSON.parse(await read(input.unchanged_partial_ready,"unchanged partial32 Ready"));
check(prior.production_files.length===32,"complete earlier 32 production paths");
const priorPaths=new Set(prior.production_files.map(x=>x.path)), production=[], componentRows=[], originalRows=[];
let editCount=0, unchangedCount=0;
for(const component of input.components){
 const generator=await read(component.generator,component.name+" generator");
 const sourceInputRaw=await read(component.input,component.name+" complete input");
 const sourceInput=JSON.parse(sourceInputRaw);
 const expectedRaw=await read(component.result,component.name+" complete derivation");
 const expected=JSON.parse(expectedRaw);
 check(new RegExp("^function\\s+"+component.entry+"\\(").test(generator),"exact factory "+component.name);
 const entry=new Function(generator+"\nreturn "+component.entry+";")();
 const result=entry(sourceInput,U);
 const rendered=JSON.stringify(result,null,component.result_serialization.indent||undefined)+(component.result_serialization.trailing_newline?"\n":"");
 check(rendered===expectedRaw,"whole original derivation replay "+component.name);
 check(result.CPython_executed===false&&result.native_executed===false&&result.Torch_executed===false,"SOURCE only "+component.name);
 for(const origin of component.originals){
  const raw=await read(origin,"complete original "+component.name+"/"+origin.key);
  check(sourceInput.originals[origin.key].raw===raw,"original embedded bytes "+component.name+"/"+origin.key);
  check(origin.ref==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287"||origin.ref==="4bbc5cd757a7373c293d86bdb8204af3cb2b7ce1","explicit parent or donor "+component.name+"/"+origin.key);
  originalRows.push(origin);
 }
 for(const origin of component.donors||[]){
  const raw=await read(origin,"complete supporting donor "+component.name+"/"+origin.key);
  check(sourceInput[origin.key].raw===raw,"supporting donor embedded bytes "+component.name+"/"+origin.key);
 }
 check(same(Object.keys(result.files),component.files.map(x=>x.path)),"ordered full production inventory "+component.name);
 for(const file of component.files){
  const raw=await read(file,"production "+file.path);
  check(result.files[file.path]===raw,"entire emitted source "+file.path);
  check(!priorPaths.has(file.path),"no partial32 overwrite "+file.path);
  production.push(file);
 }
 for(const row of result.reports||result.complete_derivations||[]){
  check(row.complete_after===result.files[row.path],"derivation maps complete after "+row.path);
  let undo=row.complete_after;
  const edits=row.edits||row.complete_edits||[];
  for(const edit of [...edits].reverse()){
   check(same(U.identity(undo),edit.output),"inverse input identity "+row.path+" "+edit.kind);
   check(undo.split(edit.after).length-1===edit.count,"inverse exact count "+row.path+" "+edit.kind);
   undo=undo.split(edit.after).join(edit.before);
   check(same(U.identity(undo),edit.input),"inverse output identity "+row.path+" "+edit.kind);
  }
  check(undo===row.complete_before,"complete original inverse "+row.path);
  editCount+=edits.length;
  unchangedCount+=(row.complete_unchanged_blocks||[]).length;
 }
 componentRows.push({name:component.name,entry:component.entry,generator:component.generator,input:component.input,result:component.result,complete_result_equal:true,production_files:component.files.length,source_only:true});
}
check(production.length===36&&new Set(production.map(x=>x.path)).size===36,"36 unique new production paths");
check(editCount===164,"164 explicit source edits with complete inverses");
check(unchangedCount===144,"144 unchanged whole definition blocks");
check(same(production,input.production),"complete production roster exact");
const groups=input.groups;
check(groups.length===12&&new Set(groups.map(x=>x.name)).size===12&&groups.reduce((n,x)=>n+x.comparisons,0)===690,"12 unique groups and 690 original comparison obligations");
check(input.remaining_groups.length===5&&input.remaining_groups.reduce((n,x)=>n+x.comparisons,0)===425,"five remaining groups and 425 obligations remain open");
check(prior.scope.original35_groups_adapted===undefined||prior.scope.original35_groups_adapted===18,"earlier scope not reassigned");
for(const row of input.preserved_author_evidence)await read(row,row.path);
const owner=JSON.parse(await read(input.components.find(x=>x.name==="owner").input,"owner complete source input"));
const model=JSON.parse(owner.source_model.raw);
check(model.source.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"&&model.source.bytes===12839315,"actual main3908 source model identity");
check(model.scope.complete_dependency_closure_claimed===false&&model.scope.native_or_Torch_executed===false,"finite source model scope preserved");
const bodyNames=new Set();
for(const cut of model.complete_module_cuts){
 const moduleRaw=await read(cut.module,"source module "+cut.module.name);
 for(const [name,item]of Object.entries(cut.selected)){
  check(same(U.identity(item.body),item.identity),"complete selected body identity "+name);
  check(moduleRaw.slice(item.module_offset,item.module_offset+item.body.length)===item.body,"exact body range in complete module "+name);
  const modeled=model.complete_current_bodies[name];
  check(modeled&&modeled.body===item.body,"current body model "+name);
  bodyNames.add(name);
 }
}
check(bodyNames.size===48&&Object.keys(model.complete_current_bodies).length===48,"48 current source bodies from full bound modules");
return {schema:"heptatorch.main3908.original35.incremental12-source-replay.v1",status:"PASS_COMPLETE_INCREMENTAL12_SOURCE_REPLAY_ONLY",canonical_parent:input.canonical_parent,complete_component_replays:componentRows,complete_production_roster:production,complete_original_inputs:originalRows,original_groups:groups,original_comparisons:690,original35_total_obligations:16365,earlier18_comparison_obligations:15250,remaining_groups:input.remaining_groups,all_complete_derivation_results_byte_equal:true,explicit_source_edits:editCount,unchanged_whole_definition_blocks:unchangedCount,current_source_bodies:48,current_source_module_cuts:model.complete_module_cuts.length,complete_checks:checks,checks:checks.length,complete_reads:reads,read_unique_blobs:reads.length,read_bytes:reads.reduce((n,x)=>n+x.bytes,0),full_coordinator_complete:false,CPython_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false,full_original35_qualified:false,canonical800_modified:false,earlier_partial32_modified:false};
}