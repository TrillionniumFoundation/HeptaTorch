return function reviewOpcode69Native(inputs, identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
const eq=(a,b)=>canon(a)===canon(b);
const F=inputs.production_files,O=inputs.original_files,H=inputs.historical_originals;
const S="tools/current_runtime/current_f32_opcode69_view_v1/",V="tools/current_runtime/current_f32_opcode69_view_validation_v1/",C="tools/current_runtime/current_f32_opcode69_view_cold_v1/",A="tests/current_f32_opcode69_view_native_v1/";
const OS="tools/current_runtime/current_f32_small_reduce_order_v1/",OV="tools/current_runtime/current_f32_small_reduce_validation_v1/",OC="tools/current_runtime/current_f32_small_reduce_cold_v1/",OA="tests/current_f32_small_reduce_native_v1/";
const W=".github/workflows/hia-current-f32-opcode69-view-native.yml",OW=".github/workflows/hia-current-f32-small-reduce-native.yml";
const parent={bytes:10443083,sha256:"95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"},construction={bytes:10447236,sha256:"60141d498b3ec6d5f986e880650be525093235726c9530891cca2473d437f743"},candidate={bytes:10450036,sha256:"592b1b9fbe6a29170742b2850fb494fd0a79696d851a4ec1d69f5c8b7ea6c802"};
function id(raw,want,label){need(typeof raw==="string"&&eq(identity(raw),want),label);return want;}
function json(raw,label){need(typeof raw==="string",label);return JSON.parse(raw);}
function positions(s,p){need(typeof p==="string"&&p.length>0,"nonempty edit");let a=[],i=0;while((i=s.indexOf(p,i))>=0){a.push(i);i+=p.length;}return a;}
function positional(s,b,a,at){for(let i=at.length-1;i>=0;i--){const p=at[i];need(Number.isSafeInteger(p)&&p>=0&&s.slice(p,p+b.length)===b,"whole coordinate context");s=s.slice(0,p)+a+s.slice(p+b.length);}return s;}
function whole(d,label) {
 id(d.original_text,d.original,label+" original");
 let g=d.original_text,p=g;const stages=[];
 for(const e of d.edits){
  need(e.before!==e.after&&typeof e.after==="string"&&e.after.length>0,"nonempty distinct complete edit");
  id(g,e.input,label+" forward input");
  need(eq(positions(g,e.before),e.positions_before)&&e.positions_before.length===e.count,label+" before full population");
  g=g.split(e.before).join(e.after);p=positional(p,e.before,e.after,e.positions_before);
  need(g===p&&eq(positions(g,e.after),e.positions_after),label+" independent two forward results");
  id(g,e.output,label+" forward output");stages.push({label:e.label,input:e.input,output:e.output,count:e.count,positions_before:e.positions_before,positions_after:e.positions_after});
 }
 need(g===d.current_text,label+" whole current");id(g,d.current,label+" current identity");
 for(const e of [...d.edits].reverse()){
  need(eq(positions(g,e.after),e.positions_after),label+" complete inverse contexts");
  g=g.split(e.after).join(e.before);p=positional(p,e.after,e.before,e.positions_after);
  need(g===p,label+" two independent whole inverses");id(g,e.input,label+" inverse stage identity");
 }
 need(g===d.original_text&&p===d.original_text,label+" original restored twice");
 return {label,original:d.original,current:d.current,complete_stages:stages,whole_forward_global_and_coordinate_equal:true,whole_inverse_global_and_coordinate_equal:true};
}
const roster=inputs.production_roster,inventory=inputs.original_inventory;
need(roster.length===40&&Object.keys(F).length===40&&Object.keys(O).length===40,"exact forty candidate and forty fixed original files");
need(eq(roster.map(r=>r.path).sort(),Object.keys(F).sort()),"entire production population");
const production=roster.map(r=>({path:r.path,identity:id(F[r.path],r.identity,"complete production "+r.path)}));
const originals=Object.entries(inventory).sort().map(([path,pin])=>({path,identity:id(O[path],pin,"complete original "+path)}));
need(originals.length===40,"forty original inventory pins");
const source=json(F[V+"source-validation-contract.json"],"source contract"),cold=json(F[C+"contract.json"],"cold contract"),app=json(F[A+"contract.json"],"app contract");
const os=json(O[OV+"source-validation-contract.json"],"old source"),oc=json(O[OC+"contract.json"],"old cold"),oa=json(O[OA+"contract.json"],"old app");
const pro=json(F[A+"source-provenance.json"],"full new provenance"),opro=json(O[OA+"source-provenance.json"],"full old provenance");
function sameExcept(old,current,allowed,label){
 const changed=Object.keys({...old,...current}).filter(k=>!eq(old[k],current[k])).sort();
 need(eq(changed,[...allowed].sort()),label+" exact changed key population");
 return {label,changed,unchanged:Object.keys(old).filter(k=>!changed.includes(k)).sort()};
}
const contracts=[
sameExcept(os,source,["schema","local_inputs","candidate_functions","candidate_bytes","supervision_seconds","bridge_inputs","parent3205","candidate_source"],"source contract"),
sameExcept(oc,cold,["schema","local_inputs","current_inputs","candidate_source_bytes","candidate_functions","original_source_stage_seconds","candidate_source"],"cold contract"),
sameExcept(oa,app,["candidate_functions","producer_inputs","local_inputs","source_provenance","fixed_candidate_source","candidate_source_component","original_native_failure","dedicated_namespace","new_source_component_package"],"application contract"),
sameExcept(opro,pro,["whole_source_derivations","complete_opcode69_view_source_bridge"],"complete provenance")
];
need(eq(source.parent3204,parent)&&eq(source.parent3205,construction)&&eq(source.candidate_source,candidate)&&eq(cold.parent_source,parent)&&eq(cold.candidate_source,candidate)&&eq(app.fixed_candidate_source,candidate),"whole distinct source roles");
need(app.parent_source.bytes===parent.bytes&&app.parent_source.sha256===parent.sha256&&app.parent_source.functions===3204&&source.candidate_functions===3206&&cold.candidate_functions===3206&&app.candidate_functions===3206,"parent3204 and candidate3206 counts");
for(const [k,v]of Object.entries(os.supervision_seconds))need(source.supervision_seconds[k]===v,"unchanged original source timeout");
need(eq(source.supervision_seconds,{...os.supervision_seconds,candidate3206:900})&&eq(cold.original_source_stage_seconds,source.supervision_seconds),"only one exact900 second source successor");
need(eq(app.supervision_seconds,oa.supervision_seconds)&&eq(cold.supervision_seconds,oc.supervision_seconds)&&eq(cold.native_limits,oc.native_limits)&&eq(app.reference,oa.reference),"all original reference and native budgets");
need(cold.native_limits.objects===64&&cold.native_limits.link_bytes===33554432&&cold.native_limits.image_bytes===16777216&&cold.native_limits.stack_bytes===8388608,"original input32 image16 object64 stack8 limits");
const pins=[];
function pin(path,wanted,role){const raw=F[path]===undefined?O[path]:F[path];id(raw,wanted,role+" "+path);pins.push({path,identity:wanted,role});}
for(const [pre,c]of[[V,source],[C,cold],[A,app]])for(const [n,v]of Object.entries(c.local_inputs))pin(pre+n,v,"local");
for(const [n,v]of Object.entries(source.producer_inputs))pin(OS+n,v,"retained original producer");
for(const [n,v]of Object.entries(source.bridge_inputs))pin(S+n,v,"new source component");
for(const [n,v]of Object.entries(cold.current_inputs))pin(n,v,"cold current input");
for(const [n,v]of Object.entries(app.producer_inputs))pin(n,v,"native producer input");
need(Object.keys(source.bridge_inputs).length===10&&Object.keys(source.producer_inputs).length===10&&Object.keys(cold.current_inputs).length===32&&Object.keys(app.producer_inputs).length===44,"full input populations");
need(F[V+"fixed-source-inputs.json"]===O[OV+"fixed-source-inputs.json"]&&F[C+"fixed-inputs.json"]===O[OC+"fixed-inputs.json"],"whole unchanged518 and625 source inventories");
const fixedSource=json(F[V+"fixed-source-inputs.json"],"fixed source"),fixedCold=json(F[C+"fixed-inputs.json"],"fixed cold");
need(Object.keys(fixedSource.files).length===518&&Object.keys(fixedCold.files).length===625&&Object.keys(app.original_stage_inputs).length===17,"fixed source and application inventories");
need(Object.keys(app.original_stage_inputs).every(k=>!(k in fixedCold.files)),"all17 additional originals disjoint");
const baselineNames=Object.keys({...fixedCold.files,...app.original_stage_inputs}).sort();need(baselineNames.length===642,"whole642 original checkout census");
const unchanged=["common.py","cases.py","fixtures.json","failure.py","native.py","reference.py","replay.py","run.py","archive.py"].map(name=>{
 need(F[A+name]===O[OA+name],"entire unchanged native file "+name);return {path:A+name,identity:identity(F[A+name])};
});
const minimalDeltas=[
 ["stage.py",'    prefix = "tests/current_f32_small_reduce_native_v1/"','    prefix = "tests/current_f32_opcode69_view_native_v1/"'],
 ["qualify.py",'reference, reads.bind, "tests/current_f32_small_reduce_native_v1/reference.py", False)','reference, reads.bind, "tests/current_f32_opcode69_view_native_v1/reference.py", False)']
].map(([name,b,a])=>{need(positions(O[OA+name],b).length===1&&O[OA+name].replace(b,a)===F[A+name]&&F[A+name].replace(a,b)===O[OA+name],"whole minimal namespace substitution "+name);return {name,before:b,after:a};});
const obsOld=O[OA+"observer.py"],obs=F[A+"observer.py"];
const oldLiteral='        "bytes": 10447236,\n        "sha256": "60141d498b3ec6d5f986e880650be525093235726c9530891cca2473d437f743"',newLiteral='        "bytes": 10450036,\n        "sha256": "592b1b9fbe6a29170742b2850fb494fd0a79696d851a4ec1d69f5c8b7ea6c802"';
need(positions(obsOld,oldLiteral).length===1&&obsOld.replace(oldLiteral,newLiteral).replace('"complete exact current3204 or candidate3205 source"','"complete exact current3204 or candidate3206 source"')===obs,"entire observer only identity and label changes");
function between(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);need(i>=0&&j>i,"complete exact source interval");return s.slice(i+a.length,j);}
const abi=json(between(obs,"SOURCE_ABI = ","\n\nSOURCE_ABI_SOURCE_IDENTITIES").trim(),"69 ABI");
need(Object.keys(abi).length===69&&eq(abi,json(between(obsOld,"SOURCE_ABI = ","\n\nSOURCE_ABI_SOURCE_IDENTITIES").trim(),"old69 ABI")),"whole69 ABI equal");
const allowedSources=json(between(obs,"SOURCE_ABI_SOURCE_IDENTITIES = ","\n\n\ndef validate_source").trim(),"exact whitelist");
need(eq(allowedSources,[parent,candidate]),"only3204 and3206 whole source identities");
const memory=obs.slice(obs.indexOf("\n\nclass Memory:"));need(memory===obsOld.slice(obsOld.indexOf("\n\nclass Memory:")),"all Memory class bytes unchanged");
const qualifier=F[A+"qualify.py"],fields=between(qualifier,"TENSOR_FIELDS = (",")\n\n").match(/"[^"]+"/g).map(x=>JSON.parse(x));
need(eq(fields,["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"]),"original exact14 fields");
need(qualifier.includes('G.need(before != actual and after == actual, "original finite cancellation discrepancy is actually reproduced and repaired")'),"actual3204 discrepancy remains mandatory");
const appDs=pro.whole_source_derivations,supp=inputs.supplemental_derivations;
need(appDs.length===9&&supp.length===3,"full12 derivation histories");
const historical=[];
const histories=[];
for(const [index,d]of appDs.entries()){
 need(d.current_text===F[A+d.receiving_file],"whole derivation destination");
 if(d.origin_blob&&d.receiving_file!=="archive.py"){need(H[d.origin_blob]===d.original_text,"fresh whole historical donor");historical.push({blob:d.origin_blob,identity:identity(H[d.origin_blob]),file:d.receiving_file});}
 else if(d.origin){need(O[d.origin]===d.original_text,"physical whole original archive donor");}
 else{need(O[d.origin_path]===d.original_text,"physical whole current original donor");}
 if(index<6){
  const prev=opro.whole_source_derivations[index];
  need(d.original_text===prev.original_text&&eq(d.edits.slice(0,prev.edits.length),prev.edits),"all previous historical ledger stages preserved");
  let raw=d.original_text;for(const e of prev.edits)raw=raw.split(e.before).join(e.after);
  need(raw===O[OA+d.receiving_file],"historical derivation prefix equals fresh fixed current file");
 }
 histories.push(whole(d,A+d.receiving_file));
}
for(const d of supp){need(d.current_text===F[d.receiving_path]&&d.original_text===O[d.origin_path],"supplement full source binding");histories.push(whole(d,d.receiving_path));}
need(historical.length===5,"five independently reread historical donor files");
const totalStages=histories.reduce((a,d)=>a+d.complete_stages.length,0);need(totalStages===67,"complete12 histories/67 stages");
need(O[OC+"cold.py"].split("\ndef main():")[0]===F[C+"cold.py"].split("\ndef main():")[0],"all original cold helper and top-level constants byte equal");
const fixture=json(F[A+"fixtures.json"],"complete13 fixtures"),names=fixture.cases.map(x=>x.recipe.name);
need(fixture.cases.length===13&&new Set(names).size===13&&eq(fixture.cases,pro.original_thirteen_recipes),"all original recipe values and order");
const cases=fixture.cases.map((x,index)=>({index,name:x.recipe.name,selected:x.selected,refusal:"refusal"in x.recipe,nonempty_frames:1+Number(Boolean(x.recipe.strided))+("refusal"in x.recipe?1:8+(x.recipe.requires_grad&&!x.recipe.strided?5:0)),requires_grad:x.recipe.requires_grad,strided_opcode:x.recipe.strided?.opcode??null}));
const nonempty=cases.reduce((a,c)=>a+c.nonempty_frames,0),refusals=cases.filter(c=>c.refusal).length,selected=cases.filter(c=>c.selected).length;
need(nonempty===103&&refusals===3&&selected===5&&cases.filter(c=>!c.selected&&!c.refusal).length===5,"exact planned complete population");
need(eq(fixture.cases.filter(x=>"refusal"in x.recipe).map(x=>x.recipe.expected_status),[2,7,4]),"original three protocol refusal statuses");
const strided=cases.filter(c=>c.strided_opcode===69);need(strided.length===2&&strided.every(c=>c.requires_grad===false),"original view fixtures are no-grad only");
const wf=F[W],oldwf=O[OW],stepStarts=[...wf.matchAll(/^      -\n/gm)].map(m=>m.index),oldStarts=[...oldwf.matchAll(/^      -\n/gm)].map(m=>m.index);
const steps=stepStarts.map((at,i)=>wf.slice(at,stepStarts[i+1]??wf.length)),oldSteps=oldStarts.map((at,i)=>oldwf.slice(at,oldStarts[i+1]??oldwf.length));
need(steps.length===12&&oldSteps.length===12&&steps[1]===oldSteps[1]&&steps[2]===oldSteps[2],"entire original fixed checkout steps preserved");
const sparse=[...steps[1].matchAll(/^            \/([^\n]+)$/gm)].map(m=>m[1]);need(eq(sparse,baselineNames),"all642 exact baseline sparse paths");
const maps=[...wf.matchAll(/^          expected = (\{[^\n]+\})$/gm)].map(m=>json(m[1],"complete workflow map"));
const appPins=Object.fromEntries(Object.entries(app.local_inputs).map(([n,v])=>[A+n,v]));appPins[A+"contract.json"]=identity(F[A+"contract.json"]);
need(maps.length===2&&eq(maps[0],app.producer_inputs)&&eq(maps[1],appPins),"all44 producer and17 application workflow pins");
const checkoutRoots=[...steps[0].matchAll(/^            \/([^\n]+)\/$/gm)].map(m=>m[1]+"/");
need([...Object.keys(maps[0]),...Object.keys(maps[1])].every(path=>checkoutRoots.some(pre=>path.startsWith(pre))),"all physical pin inputs checked out");
need(wf.includes('"timeout-minutes": 360')&&wf.includes('"cancel-in-progress": false')&&!/^    "env":/m.test(wf),"original workflow budget and valid step-level environment");
need(steps[5].includes(V+"source.py")&&steps[6].includes(C+"cold.py")&&steps[7].includes(A+"stage.py")&&steps[7].includes(A+"run.py")&&steps[4].includes(A+"check.py"),"exact source/cold/application execution paths");
need(steps.slice(8).every(s=>s.includes('"if": "always()"'))&&steps[10].includes('"compression-level": 0')&&steps[11].includes('"compression-level": 0'),"original failure custody and both exact archive uploads");
need(source.qualification==="HOLD"&&cold.qualification==="HOLD"&&app.qualification==="HOLD"&&app.actual_native_run===null&&app.actual_reference_run===null&&app.candidate_source_sha256===null&&app.candidate_native===null,"no actual execution inferred from source draft");
return {schema:"heptatorch.opcode69.original13.independent-native-source-peer.v1",status:"PASS_COMPLETE_INDEPENDENT_NATIVE_WIRING_SOURCE_REVIEW",production_files:production,independently_received_fixed_originals:originals,independently_received_historical_originals:historical,complete_contract_deltas:contracts,complete_pin_bindings:pins,complete_source_histories:histories,whole_histories:12,whole_edit_stages:67,whole_unchanged_application_files:unchanged,whole_minimal_namespace_changes:minimalDeltas,entire69_ABI_functions_unchanged:69,entire_Memory_class:identity(memory),original_comparison_fields:fields,whole_native_parent:parent,whole_construction_parent:construction,whole_candidate:candidate,complete_original_recipes:cases,original_population:{recipes:13,selected:5,boundaries:5,refusals_per_variant:3,processes:26,nonempty_frames:2*nonempty,initial_frames:26,public_frames:2*(nonempty+13),Owner_reads:2*(nonempty+13)+4*refusals,actual_refusals:2*refusals,reference_trajectories:13},complete_workflow_steps:steps.map((s,index)=>({index,name:s.match(/"name": "([^"]+)"/)[1],identity:identity(s)})),whole_baseline_checkout_paths:baselineNames,all642_original_baseline_files_freshly_retrieved_here:false,whole_workflow:identity(wf),whole_workflow_pin_maps:maps,actual_runtime_pending:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD",new_optional_controls_executed:0};
};