"use strict";
function createViewAuditScratchSourceReplay(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b)),canon=x=>encode(sort(x));
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function functions(raw){
  const lines=raw.split(/(?<=\n)/),found={};
  for(let i=0;i<lines.length;i++){const m=/^def ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(lines[i]);if(m){let j=i+1;while(j<lines.length&&(!lines[j].trim()||/^[ \t]/.test(lines[j])))j++;found[m[1]]=lines.slice(i,j).join("").trimEnd()+"\n";}}return found;
 }
 function jsonEdits(a,b,path,out){
  if(JSON.stringify(a)===JSON.stringify(b))return;
  if(Array.isArray(a)&&Array.isArray(b)){
   if(a.length===b.length){for(let i=0;i<a.length;i++)jsonEdits(a[i],b[i],path.concat(i),out);return;}
   if(a.length<b.length&&JSON.stringify(a)===JSON.stringify(b.slice(0,a.length))){out.push({kind:"append",path,before_length:a.length,items:cp(b.slice(a.length))});return;}
   out.push({kind:"replace",path,before:cp(a),after:cp(b)});return;
  }
  if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){
   const ka=Object.keys(a),kb=Object.keys(b);
   const forwardOrder=ka.filter(k=>Object.hasOwn(b,k)).concat(kb.filter(k=>!Object.hasOwn(a,k)));
   const inverseOrder=kb.filter(k=>Object.hasOwn(a,k)).concat(ka.filter(k=>!Object.hasOwn(b,k)));
   if(!eq(forwardOrder,kb)||!eq(inverseOrder,ka)){out.push({kind:"replace",path,before:cp(a),after:cp(b)});return;}
   for(const key of Object.keys(a)){if(Object.hasOwn(b,key))jsonEdits(a[key],b[key],path.concat(key),out);else out.push({kind:"remove",path:path.concat(key),before:cp(a[key])});}
   for(const key of Object.keys(b))if(!Object.hasOwn(a,key))out.push({kind:"add",path:path.concat(key),after:cp(b[key])});return;
  }
  out.push({kind:"replace",path,before:cp(a),after:cp(b)});
 }
 function applyJson(value,operations,reverse,need){
  let current=cp(value);
  for(const op of reverse?operations.slice().reverse():operations){
   let parent=current;for(const k of op.path.slice(0,-1))parent=parent[k];const k=op.path.at(-1);
   if(op.kind==="append"){
    const array=op.path.length?parent[k]:current;
    need(Array.isArray(array)&&array.length===(reverse?op.before_length+op.items.length:op.before_length),"exact JSON appended array length");
    if(reverse){need(eq(array.slice(op.before_length),op.items),"exact complete appended items before inverse");array.length=op.before_length;}else array.push(...cp(op.items));
   }else if(op.kind==="replace"){
    need(eq(op.path.length?parent[k]:current,reverse?op.after:op.before),"exact whole JSON replacement side");
    if(op.path.length)parent[k]=cp(reverse?op.before:op.after);else current=cp(reverse?op.before:op.after);
   }else if((op.kind==="add"&&!reverse)||(op.kind==="remove"&&reverse)){
    need(!Object.hasOwn(parent,k),"JSON key absent before exact addition");parent[k]=cp(op.kind==="add"?op.after:op.before);
   }else{
    need(Object.hasOwn(parent,k)&&eq(parent[k],op.kind==="add"?op.after:op.before),"JSON exact removed key body");delete parent[k];
   }
  }return current;
 }
 function run(inputRaw,read,capture){
  const checks=[],inputs=[],need=(v,m)=>{if(!v)throw Error("View audit scratch replay: "+m);checks.push(m);};
  const I=JSON.parse(inputRaw);
  need(I.schema==="heptatorch.view_audit_scratch-canonical-source-fixed-input.v1","one fixed SOURCE derivation interface");
  function take(p,role){const raw=read(p);need(typeof raw==="string"&&eq(U.identity(raw),pin(p)),"whole "+role);inputs.push({role,pin:cp(p)});return raw;}
  const B={};for(const [role,p] of Object.entries(I.roles))B[role]={raw:take(p,role),pin:p};
  function parts(d,role){
   const manifest=JSON.parse(take(d.manifest,role+" manifest"));
   need(manifest.schema===d.schema&&manifest.logical_aggregate_GET_permitted===false
    &&manifest.logical_aggregate_blob_created===false&&eq(manifest.whole,d.expected)
    &&manifest.complete_ordered_parts.length===d.parts,"strict physical parts "+role);
   let at=0;const values=[];
   for(const p of manifest.complete_ordered_parts){const raw=take(p,role+" part "+p.ordinal);
    need(p.ordinal===values.length&&p.start===at&&p.end_exclusive===at+U.identity(raw).bytes,"whole consecutive physical part "+role);
    values.push(raw);at=p.end_exclusive;
   }
   const raw=values.join("");need(eq(U.identity(raw),d.expected),"complete whole identity reconstructed "+role);return raw;
  }
  B.old_plan={raw:parts(I.parent_plan,"R7 plan"),pin:I.parent_plan.expected};
  B.composition={raw:parts(I.composition,"original complete composition result"),pin:I.composition.expected};
  const metadataCode=take(I.metadata_generator,"metadata generator"),consumerCode=take(I.consumer_generator,"consumer generator"),helpers=take(I.strict_python_helpers,"strict Python helpers");
  const Tcode=take(I.primitives.source_tools,"complete source tools");
  const T=new Function(Tcode+";return createStateCopySourceTools;")()(U);
  const metadata=new Function(metadataCode+";return createViewAuditScratchSourceMetadata;")()(U,T);
  const M=metadata.run(B),result=new Function(consumerCode+";return createViewAuditScratchSourceConsumers;")()(U).run(B,M,helpers);
  const captures=[];
  for(const f of result.files){capture(f.role+":"+f.path,f.raw);captures.push({role:f.role,path:f.path,...U.identity(f.raw)});}
  capture("metadata-checks",encode(M.complete_checks));capture("consumer-checks",encode(result.complete_checks));capture("complete-text-inverse",encode(result.complete_text_edits));
  need(result.files.length===I.expected_outputs.length&&result.files.length===17,"all17 complete production outputs captured before comparison");
  for(let n=0;n<result.files.length;n++){
   const f=result.files[n],want=I.expected_outputs[n];
   need(f.role===want.role&&f.path===want.path&&eq(U.identity(f.raw),pin(want)),"exact regenerated full output "+f.role);
   need(take(want,"whole original output "+f.role)===f.raw,"whole output byte equality "+f.role);
  }
  need(eq(result.source,I.expected_source)&&eq(result.checker,I.expected_checker)&&eq(result.lineage,I.expected_lineage),"three actual execution identities");

  const changed={lineage:["restore_parameter_reply_placement","restore_parameter_reply_plan","parameter_reply_parent_inverse","describe_component","complete_inverse","validate_inverse_proof"],
   checker:["validate_contract","read_source_interface","report_dependencies","validate_complete_source_report","run"],controls:["run"]};
  const function_rows=[];
  for(const role of ["lineage","checker","controls"]){
   const beforeRaw=B[role==="controls"?"lineage_controls":role].raw,newRole=role==="checker"?"source_checker":role==="controls"?"lineage_controls":"lineage";
   const old=functions(beforeRaw),after=functions(result.files.find(f=>f.role===newRole).raw);
   need(Object.keys(old).every(n=>Object.hasOwn(after,n)),"no original Python function removed "+role);
   for(const [name,raw] of Object.entries(old)){
    const same=raw===after[name];need(same===!changed[role].includes(name),"complete function preservation "+role+"/"+name);
    function_rows.push({role,name,before:U.identity(raw),after:U.identity(after[name]),whole_unchanged:same});
   }
  }
  const newLraw=result.files.find(f=>f.role==="lineage").raw,newL=functions(newLraw),oldL=functions(B.lineage.raw);
  const added=Object.keys(newL).filter(n=>!Object.hasOwn(oldL,n));
  need(eq(added,["restore_view_audit_scratch_placement","validate_view_audit_scratch_sources","restore_view_audit_scratch_plan","view_audit_scratch_parent_inverse","validate_view_audit_scratch_inverse"]),"exact five private strict inverse helpers");
  need(newL.restore_parameter_reply_plan===oldL.restore_parameter_reply_plan.replace(/\bBINDING\b/g,"VIEW_AUDIT_SCRATCH_PARENT_BINDING"),"whole R7 plan validator only uses fixed virtual R7 binding");
  need(newL.parameter_reply_parent_inverse===oldL.parameter_reply_parent_inverse.replace(/\bBINDING\b/g,"VIEW_AUDIT_SCRATCH_PARENT_BINDING").replace('for row in component["replacements"][12:]:','for row in restore_view_audit_scratch_placement(component)["replacements"][12:]:'),"whole R7 inverse function uses exact restored R7 binding and full replacement inventory");
  need(newL.restore_parameter_reply_placement===oldL.restore_parameter_reply_placement.replace('def restore_parameter_reply_placement(component):\n    need(identity(encode(component)) == COMPONENT_NORMALIZED','def restore_parameter_reply_placement(component):\n    component = restore_view_audit_scratch_placement(component)\n    need(identity(encode(component)) == VIEW_AUDIT_SCRATCH_PARENT_COMPONENT_NORMALIZED'),"entire original Parameter placement predicate after full R7 restoration");
  const C0=B.lineage_controls.raw,C1=result.files.find(f=>f.role==="lineage_controls").raw;
  need(C0.includes('sum(r["exact_edits"] for r in details["complete_functions"]) == 27')
   &&C1===C0.replace('sum(r["exact_edits"] for r in details["complete_functions"]) == 27','sum(r["exact_edits"] for r in details["complete_functions"]) == 29')
    .replace("actual thirteen complete component bodies and twenty-seven literal edits","actual fourteen complete component bodies and twenty-nine literal edits"),
   "strict two-literal17-control successor and complete old control inverse");
  const S=JSON.parse(result.files.find(f=>f.role==="source").raw),S0=JSON.parse(B.source.raw),P=JSON.parse(M.plan.raw),K=JSON.parse(M.component.raw),K0=JSON.parse(B.component.raw),A=JSON.parse(B.authored.raw),R=JSON.parse(B.composition.raw);
  need(eq(S.complete_inverse_layers.current_to4005_scalar,{additions:0,exact_edits:29,replacements:14,unchanged_body_moves:7}),"derived cumulative14/29/0/7");
  need(eq(S.packing_strategy,M.metadata.packing)&&eq(S.packing_strategy.hard_limits,S0.packing_strategy.hard_limits),"exact packing and all original hard limits");
  need(eq(S.complete_units.map(r=>r.name),P.original_physical_unit_order)&&eq(P.original_physical_unit_order,S0.complete_units.map(p=>p.name)),"whole original R7 module order retained");
  need(encode(metadata.restorePlan(P,M.metadata.parentRestore))===B.old_plan.raw,"entire R7 plan restored by actual metadata inverse");
  const oldK=cp(K);oldK.replacements=oldK.replacements.slice(0,13);for(const n of M.metadata.names)delete oldK.body_map[n];delete oldK.view_audit_scratch_revision;
  need(encode(oldK)===B.component.raw,"entire R7 placement restored, all prior fields and order");
  need(eq(K.moves,K0.moves)&&eq(S.pure_math_group_revision,S0.pure_math_group_revision)&&eq(S.parameter_reply_revision,S0.parameter_reply_revision)&&eq(S.parameter_reply_component,S0.parameter_reply_component)&&eq(S.parameter_reply_profile,S0.parameter_reply_profile),"complete seven moves, six-math revision and entire prior Parameter source profile retained");
  const priorRows=Object.fromEntries(JSON.parse(B.old_plan.raw).unit_roster.map(r=>[r.name,r])),unitProof=[];
  for(const name of M.metadata.revision.changed_current_units){
   const raw=B["unit:"+name].raw,original=B["parent_unit:"+name].raw,parsed=T.parse(raw,true),before=T.parse(original,true),map={};
   for(const h of parsed.rows.filter(r=>!r.external))map[h.name]=raw.slice(h.offset,h.end);
   for(const row of A.complete_replacements)if(Object.hasOwn(map,row.name)){need(map[row.name]===row.complete_after,"whole current authored body "+row.name);map[row.name]=row.complete_before;}
   const reconstructed=original.slice(0,before.first_body_offset)+before.rows.filter(r=>!r.external).map(r=>map[r.name]).join("");
   need(reconstructed===original&&eq(priorRows[name].definition_order,before.rows.filter(r=>!r.external).map(r=>r.name)),"complete actual R7 unit and original order "+name);
   unitProof.push({name,before:U.identity(original),after:U.identity(raw),whole_inverse:true});
  }
  need(S.complete_counts.changed_units===13&&S.complete_counts.whole_unchanged_units===51
   &&R.whole_unchanged_units===63&&unitProof.length===1,"exact cumulative and immediate whole-unit populations");
  const sourceRole=result.files.find(f=>f.role==="source"),interfaceRole=result.files.find(f=>f.role==="source_interface"),manifestRole=result.files.find(f=>f.role==="manifest"),reconstructionRole=result.files.find(f=>f.role==="aggregate_reconstruction");
  const documents=[
   {role:"source",before:B.source.raw,after:sourceRole.raw,canonical:true},
   {role:"interface",before:B.interface.raw,after:interfaceRole.raw,canonical:false},
   {role:"placement",before:B.component.raw,after:M.component.raw,canonical:false},
   {role:"plan",before:B.old_plan.raw,after:M.plan.raw,canonical:false},
   {role:"manifest",before:B.manifest.raw,after:manifestRole.raw,canonical:true},
   {role:"reconstruction",before:B.reconstruction.raw,after:reconstructionRole.raw,canonical:true}
  ],jsonProof=[];
  for(const doc of documents){
   const a=JSON.parse(doc.before),b=JSON.parse(doc.after),ops=[];jsonEdits(a,b,[],ops);const encodeDoc=doc.canonical?canon:encode;
   need(encodeDoc(applyJson(a,ops,false,need))===doc.after,"whole JSON forward "+doc.role);
   need(encodeDoc(applyJson(b,ops,true,need))===doc.before,"whole JSON inverse "+doc.role);
   jsonProof.push({role:doc.role,before:U.identity(doc.before),after:U.identity(doc.after),canonical:doc.canonical,complete_operations:ops,whole_forward_equal:true,whole_reverse_equal:true});
  }
  capture("complete-json-inverses",encode(jsonProof));
  need(result.actual_CPython===false&&result.actual_native===false&&result.actual_compiler===false&&result.complete_graph_rerun===false,"finite replay has no actual execution or graph rerun");
  return {schema:"heptatorch.view_audit_scratch-canonical-source-finite-replay.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
   replay_checks:checks.length,complete_checks:checks,metadata_checks:M.checks,consumer_checks:result.checks,
   complete_input_callbacks:inputs,complete_file_captures:captures,
   metadata_check_capture:U.identity(encode(M.complete_checks)),consumer_check_capture:U.identity(encode(result.complete_checks)),
   complete_text_inverse:U.identity(encode(result.complete_text_edits)),complete_JSON_inverses:U.identity(encode(jsonProof)),
   complete_function_preservation:function_rows,exact_new_helpers:added,complete_current_R7_unit_inverse:unitProof,
   all17_whole_outputs_equal:true,original17_controls_exact_two_literal_successor:true,
   main:result.main,probe:result.probe,cumulative_inverse:result.cumulative_inverse,
   complete_graph_rerun:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
 }
 return Object.freeze({run});
}
