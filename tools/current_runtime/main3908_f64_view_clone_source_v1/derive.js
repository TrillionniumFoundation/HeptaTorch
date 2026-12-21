"use strict";
function createF64ViewCloneReuse(U,T){
 function derive(I,P,raws){
  const checks=[],changed=[],added=[],headers={},donors=[],parents=[],seenRaw=new Set();
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,changed,added,donors,parents};throw e;}}
  function identity(raw){return U.identity(raw);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function pin(raw,want,label){const got=identity(raw);need(got.bytes===want.bytes&&got.sha256===want.sha256&&(!want.blob_sha||got.blob_sha===want.blob_sha),label+" full identity");return got;}
  function get(row){need(typeof raws[row.path]==="string","whole source present "+row.path);const raw=raws[row.path];pin(raw,row,row.path);if(!seenRaw.has(row.path)){seenRaw.add(row.path);(row.ref?donors:parents).push({path:row.path,whole:identity(raw)});}return raw;}
  function abi(raw){const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);need(h&&raw.endsWith("\nend\n"),"complete entry body");return{name:h[1],parameters:h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],results:h[3]?h[3].split(","):[],effects:h[4]?h[4].split(",").sort():[]};}
  function sig(a){return{parameters:a.parameters,results:a.results,effects:a.effects};}
  function bind(name,a){if(headers[name])need(same(headers[name],sig(a)),"complete shared ABI "+name);else headers[name]=sig(a);}
  need(I.schema==="heptatorch.f64-view-clone-reuse.component-input.v1"&&I.no_actual===true,"fixed SOURCE component interface");
  need(I.main_ref==="d0256238ad1bfcdb74e3a1b572975f4e2e4bc780","fixed main SOURCE anchor");
  need(P.complete_function_count===3940&&P.total_native_defined_functions===3968&&same(P.source,I.parent_source),"exact finite3940 parent");
  const originals=new Map(),unitDefs={},known=new Set(P.unit_roster.flatMap(r=>r.complete_defined_function_order));
  for(const unit of P.unit_roster)for(const [name,a]of Object.entries(unit.imports))bind(name,{parameters:a[0],results:a[1],effects:[...a[2]].sort()});
  for(const row of I.parent_units){
   const raw=get(row),parsed=T.parse(raw),want=P.unit_roster.find(x=>x.name===parsed.name);need(want,"exact parent unit name");
   need(same({bytes:identity(raw).bytes,sha256:identity(raw).sha256},want.source),"whole parent unit tied to complete plan "+parsed.name);
   const defs=parsed.rows.filter(x=>!x.external);
   need(same(defs.map(x=>x.name),want.complete_defined_function_order),"all parent definitions in original order "+parsed.name);
   unitDefs[parsed.name]=new Map();
   for(const r of defs){const body=T.body(raw,r);need(!originals.has(r.name),"unique selected parent definition "+r.name);originals.set(r.name,{raw:body,unit:parsed.name});unitDefs[parsed.name].set(r.name,body);bind(r.name,r.ABI);}
  }
  const sourceRows=new Map(I.main_sources.map(r=>[r.path,r])),mainBodies=new Map();
  for(const row of I.main_sources){
   const raw=get(row),p=T.parse("hia-asm.v1 hepta.hia.program.v8 donor\n"+raw,false),m=new Map();
   for(const r of p.rows){need(!r.external,"donor provides complete implementation "+r.name);m.set(r.name,T.body("hia-asm.v1 hepta.hia.program.v8 donor\n"+raw,r));}
   mainBodies.set(row.path,m);
  }
  function main(path,name){need(sourceRows.has(path)&&mainBodies.get(path).has(name),"complete named donor "+path+"/"+name);return mainBodies.get(path).get(name);}
  function once(raw,before,after,label){need(before!==after&&before.length>0&&raw.split(before).length===2,label+" exact before occurrence");const out=raw.replace(before,after);need(after.length>0&&out.split(after).length===2&&out.replace(after,before)===raw,label+" exact whole reverse");return out;}
  function rename(raw,from,to){return once(raw,"fn "+from+"(","fn "+to+"(","whole header rename "+from);}
  function forwarder(name,unit){
   if(name===null)return;
   const raw=unitDefs[unit].get(name);
   const wanted="fn "+name+'(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n';
   need(raw===wanted,"complete original typed getw forwarding body "+name);
   need(same(headers[name],headers.getw),"exact original getw forwarding ABI "+name);
  }
  function norm(raw,shim){return shim?raw.split('{"function":"'+shim+'"}').join('{"function":"getw"}'):raw;}
  function adapt(raw,shim){return shim?raw.split('{"function":"getw"}').join('{"function":"'+shim+'"}'):raw;}
  function mainDelta(old,after){
   const a=old.match(/[^\n]*\n/g)||[],b=after.match(/[^\n]*\n/g)||[];let start=0,end=0;
   while(start<a.length&&start<b.length&&a[start]===b[start])start++;
   while(end<a.length-start&&end<b.length-start&&a[a.length-1-end]===b[b.length-1-end])end++;
   need(start>0&&end>0,"single whole-line donor delta");
   return{before:a.slice(start,a.length-end).join(""),after:b.slice(start,b.length-end).join(""),before_line:start,after_line:start};
  }
  for(const a of I.actions){
   const parent=originals.get(a.name);need(parent&&parent.unit===a.parent_unit,"exact current before "+a.name);forwarder(a.forwarder,a.parent_unit);
   const before=parent.raw,canonical=norm(before,a.forwarder);let candidate=null,steps=[],stage=canonical;
   if(a.kind==="replace"){
    for(const [i,x]of (a.pre_main_edits||[]).entries()){const after=once(stage,x.before,x.after,a.name+" original main precursor "+i);steps.push({kind:"literal",before:stage,after,edit:x});stage=after;}
    for(const c of a.chain){const old=main(c.old,a.name),after=main(c.after,a.name);need(stage===old,"entire predecessor equals fixed donor "+a.name+"/"+c.old);need(old!==after,"actual donor change "+a.name);steps.push({kind:"whole-main",old_path:c.old,new_path:c.after,before:old,after});stage=after;}
    candidate=adapt(stage,a.forwarder);
   }else if(a.kind==="single_main_delta"){
    need(a.chain.length===1,"one exact donor edit");
    const c=a.chain[0],old=main(c.old,a.name),after=main(c.after,a.name),edit=mainDelta(old,after);
    need(once(old,edit.before,edit.after,"complete main delta")===after,"complete donor edit inverse");
    candidate=once(before,edit.before,edit.after,"parent delta preserving 63291");
    need(candidate.includes('{"value":63291}')&&candidate.includes('{"function":"linear_f64_bias_preflight"}'),"own 63291 preflight branch preserved");
    steps.push({kind:"single-donor-edit",old_path:c.old,new_path:c.after,donor_before:old,donor_after:after,edit});
   }else{
    need(a.kind==="preserve_by_alias"&&a.name==="f64ad_node_valid"&&a.alias==="f64leafviewad_previous_node_valid_v1","explicit own validator preservation");
    candidate=adapt(main(a.chain[0].after,a.name),a.forwarder);
    need(I.added.some(x=>x.kind==="alias_parent"&&x.name===a.alias&&x.original===a.name),"whole prior predicate separately retained");
    need(candidate.includes('original:u64 = call(start_s,start_node) {"function":"'+a.alias+'"}'),"first main predicate invokes complete own validator");
    steps.push({kind:"complete-own-alias-first",alias:a.alias,main_after_path:a.chain[0].after});
   }
   need(candidate!==before,"nonempty complete component delta "+a.name);
   const A=abi(before),B=abi(candidate);need(A.name===B.name&&same(sig(A),sig(B)),"complete old ABI preserved "+a.name);
   need(!changed.some(x=>x.name===a.name),"single change per original "+a.name);
   changed.push({name:a.name,original_unit:a.parent_unit,before,after:candidate,before_identity:identity(before),after_identity:identity(candidate),complete_steps:steps,original_getw_forwarder:a.forwarder,whole_inverse:{replace_after_with_complete_before:true,after_occurrences:1,before_occurrences:1}});
  }
  for(const a of I.added){
   need(!known.has(a.name)&&!added.some(x=>x.name===a.name),"new function absent from entire fixed3940 plan "+a.name);
   let raw,origin;
   if(a.kind==="alias_parent"){
    const parent=originals.get(a.original);need(parent&&parent.unit===a.parent_unit,"exact alias parent "+a.name);
    raw=rename(parent.raw,a.original,a.name);origin={kind:"complete-original-name-only",original:a.original,unit:a.parent_unit,complete_before:parent.raw,complete_after:raw,whole_inverse:true};
    need(raw.includes('{"function":"linear_f64_bias_node_valid"}'),"complete original affine63291 predicate retained");
   }else{
    need(a.kind==="add_exact_main","exact fixed donor addition");raw=main(a.path,a.name);origin={kind:"whole-main-body",path:a.path,identity:identity(raw)};
   }
   const A=abi(raw);need(A.name===a.name,"new header name");bind(a.name,A);
   added.push({name:a.name,body:raw,identity:identity(raw),origin});
  }
  for(const row of changed)bind(row.name,abi(row.after));
  const bodies={};for(const r of changed)bodies[r.name]=r.after;for(const r of added)bodies[r.name]=r.body;
  const missing=[],callRows=[];let beforeCalls=0,afterCalls=0;
  for(const r of changed)beforeCalls+=(r.before.match(/ = call\(/g)||[]).length;
  for(const [name,raw]of Object.entries(bodies)){
   const calls=[...raw.matchAll(/ = call\([^)]*\) \{"function":"([^"]+)"\}/g)].map(x=>x[1]);
   need(calls.length===(raw.match(/ = call\(/g)||[]).length,"all direct calls parsed "+name);afterCalls+=calls.length;
   for(const callee of calls)if(!headers[callee]||(!known.has(callee)&&!bodies[callee]))missing.push({caller:name,callee});
   callRows.push({name,calls,complete_body:identity(raw)});
  }
  need(missing.length===0,"all reused function names and complete ABI dependencies present");
  need(changed.length===21&&added.length===16,"complete coherent component census");
  for(const row of changed){const restored=once(row.after,row.after,row.before,"full function inverse "+row.name);need(restored===row.before,"full prior function restored");}
  return{schema:"heptatorch.f64-view-clone-reuse.complete-component.v1",status:"PASS_FUNCTION_SOURCE_DERIVATION_PENDING_UNIT_COMPOSITION",source_only:true,main_anchor:I.main_ref,parent_publication:I.finite_parent_publication,parent_source:P.source,parent_core_functions:3940,component_core_functions:3956,changed_count:changed.length,new_count:added.length,complete_changes:changed,complete_new_functions:added,complete_body_order:Object.keys(bodies),complete_direct_calls:callRows,complete_call_headers:headers,all_known_original_import_ABIs_preserved:true,parent_calls:43937,component_calls_before_placement:43937-beforeCalls+afterCalls,external_calls:null,complete_checks:checks,checks:checks.length,complete_read_sources:{main:donors,parent:parents},retained_current_affine_63291:true,required_before_production:["complete64unit placement and module DAG","original65/1000/3600 packing and256signature cap","strict external calls below32768 including complete probe","complete current aggregate inverse and SSA","own native image ELF stack Owner and numerical qualification"],actual_CPython:false,actual_native:false,actual_Torch:false,full_F64_DAG_qualified:false,placement_qualified:false};
 }
 return{derive};
}
