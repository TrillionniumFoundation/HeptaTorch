"use strict";
function createMseF64CombinedComponent(U,G){
 const json=x=>JSON.stringify(x,null,2)+"\n";
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function need(value,label){if(!value)throw Error(label);}
 function exact(raw,p,label){need(typeof raw==="string","whole string "+label);const a=identity(raw);need(a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256,"whole identity "+label);return raw;}
 function header(body){const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(body);need(!!m,"whole function ABI");return{name:m[1],parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3].split(","),effects:m[4].split(","),entry:m[5],header:m[0]};}
 function functions(raw){const rows=[...raw.matchAll(/^fn [^\n]+ entry\([^\n]*\)\n[\s\S]*?^end\n/gm)].map(m=>({body:m[0],offset:m.index,...header(m[0])}));need(rows.length>0,"whole functions present");need(new Set(rows.map(x=>x.name)).size===rows.length,"unique function names");return rows;}
 function editWhole(before,edits,after,label){let raw=before;const ledger=[];for(const e of edits){let offset;if(Object.hasOwn(e,"offset")){offset=e.offset;need(Number.isSafeInteger(offset)&&offset>=0&&raw.slice(offset,offset+e.before.length)===e.before,"exact forward coordinate "+label);}else{need(raw.split(e.before).length===2,"unique literal "+label);offset=raw.indexOf(e.before);}raw=raw.slice(0,offset)+e.after+raw.slice(offset+e.before.length);ledger.push({...e,offset});}need(raw===after,"whole after "+label);for(const e of ledger.slice().reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+label);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===before,"whole inverse "+label);return ledger;}
 async function generate(fixed,readWhole,onCapture){
  need(fixed.schema==="heptatorch.f64-mse.combined-fixed-input.v1"&&fixed.source_only===true,"fixed SOURCE scope");
  need(typeof readWhole==="function"&&typeof onCapture==="function","complete SOURCE callbacks");
  const reads=[],raws={},checks=[];
  function check(v,label){checks.push({label,pass:!!v});need(v,label);}
  async function take(role,p){const raw=exact(await readWhole(p,role),p,role);reads.push({role,pin:p});raws[role]=raw;return raw;}
  for(const [role,p]of Object.entries(fixed.inputs))await take(role,p);
  const core=new Function(raws.core_generator+";return {B:hiaBuilder,verify:verifyMseArithmeticSources};")();
  const T=new Function("U",raws.source_tools+";return createStateCopySourceTools(U);")(U);
  const profileFactory=new Function("U",raws.profile_generator+";return createMseF64ProfileDispatchComponent(U,createMseF64DispatchComponent(U));")(U);
  const profileInput=JSON.parse(raws.profile_input),profileRaw=profileFactory.generate(profileInput,raws.core_hia);
  exact(profileRaw,fixed.expected_profile,"canonical profile result");const profile=JSON.parse(profileRaw);
  const bridge=new Function("B","input",raws.bridge_generator+";return generateMseF64QueueBridge(B,input);")(core.B,JSON.parse(raws.bridge_input));
  const baseRows=functions(raws.core_hia);check(baseRows.length===23,"complete original 23-function saved/queue candidate");
  const candidate={};for(const row of baseRows)candidate[row.name]=row.body;
  for(const r of profile.core_overlay){check(candidate[r.name]===r.complete_before,"full profile before "+r.name);editWhole(r.complete_before,r.edits,r.complete_after,r.name);candidate[r.name]=r.complete_after;}
  for(const r of profile.replacements)candidate[r.name]=r.complete_after;
  for(const a of profile.additions)candidate[a.name]=a.body;
  for(const b of Object.values(bridge.functions))candidate[header(b).name]=b;
  for(const r of bridge.consumer_derivations){const name=header(r.before).name;check(candidate[name]===r.before,"whole queue consumer before "+name);editWhole(r.before,r.edits,r.after,name);candidate[name]=r.after;}
  editWhole(bridge.deposit_derivation.before,bridge.deposit_derivation.edits,bridge.deposit_derivation.after,"original rankn deposit private fork");
  const order=fixed.complete_function_order;check(order.length===34&&new Set(order).size===34&&Object.keys(candidate).length===34,"exact 34 complete functions");
  for(const name of order)check(typeof candidate[name]==="string","fixed complete function "+name);
  const hia=fixed.hia_header+"\n"+order.map(n=>candidate[n]).join("");exact(hia,fixed.expected_hia,"complete final HIA");
  const context=JSON.parse(raws.source_context),p0=JSON.parse(raws.p0_component);
  const allDeps=context.complete_direct_callees.concat(context.complete_lifecycle_followups),depNames=new Set();
  for(const d of allDeps){check(!depNames.has(d.name),"unique complete original source "+d.name);depNames.add(d.name);const id=U.identity(d.body);check(id.bytes===d.identity.bytes&&id.sha256===d.identity.sha256&&d.end-d.offset===id.bytes,"complete original source bounds "+d.name);check(header(d.body).name===d.name,"exact original source name "+d.name);}
  exact(context.owner.complete_body,context.owner.pin,"complete ordinary Owner");
  const parents={},p0parents={};
  for(const row of fixed.original_units){const raw=await take("original_"+row.name,row);parents[row.name]={pin:row,raw,rows:functions(raw)};}
  for(const row of fixed.p0_units){const raw=await take("p0_"+row.name,row);p0parents[row.name]={pin:row,raw,rows:functions(raw)};}
  const locate=(table,name)=>{const found=[];for(const p of Object.values(table))for(const row of p.rows)if(row.name===name)found.push({unit:p.pin,offset:row.offset,end:row.offset+row.body.length,body:row.body});check(found.length===1,"unique complete original function "+name);return found[0];};
  const p0r=p0.replacements[0];check(p0.replacements.length===1&&p0.additions.length===0&&p0.moves.length===1,"exact P0 single replacement and move");
  const p0old=locate(parents,p0r.name),p0new=locate(p0parents,p0r.name);
  check(p0old.body===p0r.complete_before&&p0new.body===p0r.complete_after,"P0 complete original and canonical after");
  editWhole(p0r.complete_before,p0r.edits,p0r.complete_after,"P0");
  const replacements=profile.replacements.map(r=>{
   const original=locate(parents,r.name),parent= r.name===p0r.name?p0new:original;
   check(parent.body===r.complete_before,"exact MSE replacement parent "+r.name);
   const edits=r.name===p0r.name?p0r.edits.concat(r.edits):r.edits;
   const ledger=editWhole(original.body,edits,r.complete_after,"combined "+r.name);
   const beforeABI=header(original.body),afterABI=header(r.complete_after);
   check(JSON.stringify([beforeABI.parameters,beforeABI.results,beforeABI.effects])===JSON.stringify([afterABI.parameters,afterABI.results,afterABI.effects]),"original typed ABI and effects "+r.name);
   return{name:r.name,source_unit:original.unit,offset:original.offset,end:original.end,complete_before:original.body,complete_after:r.complete_after,before_identity:identity(original.body),after_identity:identity(r.complete_after),ABI:{parameters:afterABI.parameters,results:afterABI.results,effects:afterABI.effects},edits:ledger,whole_inverse_equal:true,p0_intermediate:r.name===p0r.name?{identity:identity(parent.body),complete_body:parent.body}:null};
  });
  check(replacements.length===6&&replacements.reduce((s,r)=>s+r.edits.length,0)===8,"six original replacements and eight ordered exact edits");
  const originalNames=new Set(Object.values(parents).flatMap(p=>p.rows.map(r=>r.name))),changed=new Set(replacements.map(r=>r.name));
  const additions=order.filter(n=>!changed.has(n)).map(name=>{
   check(!originalNames.has(name),"new function absent from four complete units "+name);
   const body=candidate[name],a=header(body),placement=fixed.placements[name];check(!!placement&&!!parents[placement.unit],"explicit new function placement "+name);
   return{name,complete_body:body,identity:identity(body),ABI:{parameters:a.parameters,results:a.results,effects:a.effects},placement};
  });
  check(additions.length===28,"28 new functions");
  const moved=p0.moves[0],oldMove=locate(parents,moved.name),newMove=locate(p0parents,moved.name);
  check(oldMove.body===moved.complete_body&&newMove.body===moved.complete_body,"P0 pullback whole move no body edit");
  const moves=[{...moved,from_source:oldMove.unit,to_source:newMove.unit,original_offset:oldMove.offset,original_end:oldMove.end,canonical_offset:newMove.offset,canonical_end:newMove.end}];
  check(context.complete_direct_callees.length===76,"exact final direct-callee roster");
  const ssa=core.verify(Object.fromEntries(order.map(n=>[n,candidate[n]])),context.complete_direct_callees,T,U);
  check(ssa.counts.functions===34&&ssa.counts.checks===18871&&ssa.checks.every(x=>x.pass===true),"all final typed SSA checks");
  const component={schema:"heptatorch.f64-mse.combined-function-component.v1",source_only:true,kind:63292,parent_source:context.parent_source,parent_source_interface:context.parent_source_interface,p0_component:fixed.inputs.p0_component,profile:profile.profile,replacements,additions,moves,source_context:fixed.inputs.source_context,complete_hia:identity(hia),derivation_history:{original_saved_queue:fixed.inputs.core_hia,profile_input:fixed.inputs.profile_input,queue_bridge_input:fixed.inputs.bridge_input,profile_overlays:profile.core_overlay,queue_deposit:bridge.deposit_derivation,queue_consumers:bridge.consumer_derivations},placement_scope:"The four original unit homes are fixed. Insert definitions by the complete deterministic function DFS, preserving all original function bodies and homes except the explicit P0 pullback move. Full 64-unit graph/ABI/cap admission is pending Root composition.",local_projection:fixed.local_projection,qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,whole64_recomputed:false,public_Runtime_F64_MSE:false,fixed_wheel_ISA_threads_admitted:false,peer_new_queue_bridge:"PENDING_OR_SEPARATE_RECEIPT",original_23_body_queue:"BLOCKED_HISTORY_PRESERVED",Owner_rollback:"ORIGINAL_ORDINARY_TRIAL_NOT_EXECUTED"}};
  const artifacts={component:json(component),hia,ssa_review:json(ssa)};
  const results=[];for(const [role,raw]of Object.entries(artifacts)){await onCapture(role,raw);results.push({role,identity:identity(raw)});}
  const result=json({schema:"heptatorch.f64-mse.combined-source-generation-receipt.v1",source_only:true,read_roster:reads,checks,counts:{identity_and_component_checks:checks.length,ssa_checks:ssa.counts.checks,functions:34,replacements:6,additions:28,moves:1},complete_outputs:results,actual_CPython:false,actual_native:false,actual_Torch:false});
  await onCapture("return_before_comparison",result);return result;
 }
 return{generate};
}
