"use strict";
return function verifyWire219(input, pin) {
  function need(x, label) { if (!x) throw Error(label); }
  function eq(a,b,label) { need(JSON.stringify(a)===JSON.stringify(b),label); }
  function exactPin(text, p, label) {
    const a=pin(text);
    for(const k of ["bytes","sha256","git_blob_sha1"]) need(a[k]===p[k],label+":"+k);
    return a;
  }
  function split(text) {
    const matches=Array.from(text.matchAll(/^fn (\w+)\(/gm));
    need(matches.length>0,"no functions");
    const header=text.slice(0,matches[0].index), order=[], bodies={};
    for(let i=0;i<matches.length;i++){
      const n=matches[i][1],t=text.slice(matches[i].index,i+1<matches.length?matches[i+1].index:text.length);
      need(!Object.hasOwn(bodies,n),"duplicate "+n);need(t.endsWith("end\n"),"function end "+n);
      order.push(n);bodies[n]=t;
    }
    need(header+order.map(n=>bodies[n]).join("")===text,"whole split inverse");
    return {header,order,bodies};
  }
  function once(text,before,after,label){
    need(text.split(before).length===2,label+":exactly once");
    const next=text.replace(before,after);
    need(next.split(after).length===2,label+":inverse uniquely");
    need(next.replace(after,before)===text,label+":inverse");
    return next;
  }
  const {master,review,parent,candidate,owners}=input;
  exactPin(parent,review.parent,"parent");exactPin(candidate,master.aggregate,"candidate");
  const filePins=[];
  need(Object.keys(review.files).length===10&&master.files.length===10,"ten files");
  eq(Object.keys(review.files).sort(),master.files.map(x=>x.name).sort(),"file set");
  for(const f of master.files){
    const rf=review.files[f.name];need(rf.name===f.name,"file name");
    const text=f.name==="aggregate.hepta"?candidate:rf.text;
    filePins.push({name:f.name,...exactPin(text,f,"master file "+f.name)});
    exactPin(text,rf,"review file "+f.name);
  }
  const p=split(parent),c=split(candidate);
  need(p.order.length===2077&&c.order.length===2090,"function counts");
  need(p.header===c.header,"prefix");
  const changed=p.order.filter(n=>c.bodies[n]!==p.bodies[n]);
  const added=c.order.filter(n=>!Object.hasOwn(p.bodies,n));
  need(p.order.every(n=>Object.hasOwn(c.bodies,n)),"no missing parent");
  eq([...changed].sort(),[...review.exact_changed_functions].sort(),"changed set");
  eq(review.exact_changed_functions,["so_audit_records","command"],"two declared changes");
  eq(added,review.exact_added_functions,"13 additions");
  need(added.length===13,"13 count");
  const inv=review.full_inverse;
  eq(JSON.parse(review.files["whole-inverse.json"].text),inv,"entire stored inverse");
  exactPin(parent,inv.parent,"inverse parent");exactPin(candidate,inv.candidate,"inverse candidate");
  eq(inv.original_order,p.order,"parent order");
  eq(inv.added.map(x=>x.name),added,"inverse added order");
  eq(inv.replaced.map(x=>x.name),review.exact_changed_functions,"inverse replaced order");
  for(const x of inv.added)need(x.body===c.bodies[x.name],"added whole "+x.name);
  for(const x of inv.replaced){need(x.before===p.bodies[x.name],"before whole "+x.name);need(x.after===c.bodies[x.name],"after whole "+x.name);}
  const reconstructedOrder=p.order.flatMap(n=>n==="command"?[...added,n]:[n]);
  eq(c.order,reconstructedOrder,"precise insertion before command");
  const replacement=Object.fromEntries(inv.replaced.map(x=>[x.name,x]));
  const addition=Object.fromEntries(inv.added.map(x=>[x.name,x.body]));
  const forward=p.header+reconstructedOrder.map(n=>addition[n]??replacement[n]?.after??p.bodies[n]).join("");
  const reverse=c.header+p.order.map(n=>replacement[n]?.before??c.bodies[n]).join("");
  need(forward===candidate&&reverse===parent,"full two direction source");
  const unchanged=p.order.filter(n=>!changed.includes(n));
  need(unchanged.length===2075,"2075 unchanged");
  eq(review.complete_unchanged_function_census.map(x=>x.name),unchanged,"full unchanged census order");
  for(const row of review.complete_unchanged_function_census){
    need(p.bodies[row.name]===c.bodies[row.name],"unchanged whole "+row.name);
    exactPin(c.bodies[row.name],row,"unchanged pin "+row.name);
  }
  eq(Object.keys(review.complete_modified_and_added_bodies).sort(),[...changed,...added].sort(),"15 bodies set");
  for(const [n,t]of Object.entries(review.complete_modified_and_added_bodies))need(t===c.bodies[n],"full selected "+n);
  const d=inv.full_derivations;need(d.length===4,"four complete derivations");
  let maker=once(p.bodies.rankn_make_descriptor,"fn rankn_make_descriptor(","fn typed_saved219_make_descriptor(","make-name");
  maker=once(maker,'{"function":"bind_alias"}','{"function":"typed_saved219_bind"}',"make-binder");
  need(maker===c.bodies.typed_saved219_make_descriptor,"maker narrow derivation");
  let emit=once(p.bodies.tad218_emit_response,"fn tad218_emit_response(","fn typed_saved219_emit_response(","emit-name");
  emit=once(emit,'{"value":218}','{"value":219}',"emit-wire");
  need(emit===c.bodies.typed_saved219_emit_response,"emit narrow derivation");
  const oldCall='v389:u64 = call(v369,v387,v388) {"function":"private_hold"}';
  const newCall='v389:u64 = call(v369,v387,v388) {"function":"typed_saved219_audit_hold"}';
  need(once(p.bodies.so_audit_records,oldCall,newCall,"Saved audit")===c.bodies.so_audit_records,"one audit call");
  need(once(p.bodies.command,"fn command(","fn typed_saved219_previous_command(","retain command")===c.bodies.typed_saved219_previous_command,"full retained dispatcher");
  for(const x of d){
    need(x.before===p.bodies[x.parent??x.name],"derivation before "+x.name);
    need(x.after===c.bodies[x.name],"derivation after "+x.name);
    if(x.retained_as)need(x.retained_body===c.bodies[x.retained_as],"retained whole");
  }
  function moduleOf(text,require) { const module={exports:{}};new Function("module","exports","require",text)(module,module.exports,require);return module.exports; }
  const denied=n=>{throw Error("undeclared import "+n);};
  const emitter=moduleOf(review.files["hia-emitter.js"].text,denied);
  const generator=moduleOf(review.files["build-saved219.js"].text,n=>{need(n==="./hia-emitter.js","sole generator import");return emitter;});
  const generated=generator(p.bodies);
  eq(Object.keys(generated.bodies).sort(),[...changed,...added].sort(),"generator entire set");
  for(const[n,t]of Object.entries(generated.bodies))need(t===c.bodies[n],"generator full body "+n);
  eq(generated.derivations,d,"generator full four inverse");
  const typedCheck=moduleOf(review.files["typed-ssa-check.js"].text,denied);
  const typed=typedCheck(c.bodies,Object.keys(generated.bodies));
  eq(typed.errors,[],"typed structural errors");
  eq(typed.result,master.typed_structure,"typed whole results");
  const originalReport=JSON.parse(review.files["source-report.json"].text);
  eq(generated.format,originalReport.protocol,"protocol whole");
  const rebuiltReport={
    status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_OWN_EXECUTION",parent:pin(parent),candidate:pin(candidate),
    parent_functions:p.order.length,candidate_functions:c.order.length,unchanged_functions:unchanged.length,
    changed:review.exact_changed_functions,added,typed_structure:typed.result,protocol:generated.format,
    scope:"CPU noAD six public dtypes, valid nonnegative rank0..64 geometry including empty/overlap, bounded offset/storage; detached Saved snapshot only, not full autograd SavedVariable",
    owner_changes:"only exact role5 private-hold audit call accepts separately tagged full-geometry format; old 128-byte Saved behavior and all role/refcount/release logic remain",
    old_wires_46_56:"unchanged; reject new dynamic Saved holds",
    numeric_bodies:"all 2077-parent numerical functions byte-identical",
    formal_parser:null,own_cold:null,own_native:null,official_reference:null,full_contract_qualification:null
  };
  eq(rebuiltReport,originalReport,"full source report reproduction");
  const ownerPin=exactPin(owners,{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",git_blob_sha1:"7b6681a65640bdf984fa0870c093929270ca3b47"},"known complete Owner wrapper");
  const dependencyNames=[
    "saved_create","saved_release","graph_saved_check","private_hold","so_saved_live","so_saved_check",
    "so_version_retain","so_version_release","so_storage_retain","so_storage_release","hold_release",
    "rankn_views_admit","rankn_index_select_admit","rankn_geometry_count","rankn_register_geometry_hold",
    "so_audit_references","public_saved","saved_public_check","saved_public_release","saved_logical","unpack_saved",
    "tensor_row_release","tad218_previous_tensor_row_release","view_previous_tensor_row_release","mixed_original_tensor_row_release","dtype_original_tensor_row_release",
    "retained_row_release_original","rankn_previous_retained_row_release_original","rankn_drop_tensor","u1524_rankn_leaf_drop_tensor","u1542_rankn_adview_drop_tensor","rankn_geometry_hold_valid",
    "native_targeted_grad_commit_error","native_targeted_grad_error_single_request","terror","rankn_response_space","entry"
  ];
  const dependencies=dependencyNames.map(n=>{need(p.bodies[n]===c.bodies[n],"dependency unchanged "+n);return {name:n,...pin(c.bodies[n])};});
  return {schema:"heptatorch.nativeops.wire219.independent-static-result.v1",status:"PASS_STATIC_WHOLE_SOURCE_AND_TYPED_STRUCTURE",
    sources:filePins,parent:pin(parent),candidate:pin(candidate),counts:{parent:2077,candidate:2090,added:13,changed:2,unchanged:2075},
    whole_forward_and_reverse:true,complete_generated_bodies:15,full_derivations:4,typed_structure:typed.result,
    known_owners:ownerPin,unchanged_dependencies:dependencies,
    execution_boundary:{JS_source_generator:true,JS_source_structure_checker:true,HIA_interpreter:false,formal_parser:false,compiler:false,native:false,Torch:false,H:false,refs:false},
    actual_behavior_credit:"NONE; static review only"};
};
