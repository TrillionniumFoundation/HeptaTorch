"use strict";
function createPureMathSourceReplay(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function functions(raw){
  const lines=raw.split(/(?<=\n)/),found={};
  for(let i=0;i<lines.length;i++){
   const m=/^def ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(lines[i]);
   if(m){let j=i+1;while(j<lines.length&&(!lines[j].trim()||/^[ \t]/.test(lines[j])))j++;
    found[m[1]]=lines.slice(i,j).join("").trimEnd()+"\n";}
  }
  return found;
 }
 function run(inputRaw,read,capture){
  const checks=[],inputs=[],need=(v,m)=>{if(!v)throw Error("R5 replay: "+m);checks.push(m);};
  const I=JSON.parse(inputRaw);
  need(I.schema==="heptatorch.pure-math-canonical-source-fixed-input.v1","one fixed replay interface");
  need(typeof read==="function"&&typeof capture==="function","whole physical input and capture callbacks");
  function take(p,role){const raw=read(p);need(typeof raw==="string"&&eq(U.identity(raw),pin(p)),"whole "+role);inputs.push({role,pin:cp(p)});return raw;}
  const B={};
  for(const [role,p] of Object.entries(I.roles))B[role]={raw:take(p,role),pin:p};
  const pm=JSON.parse(take(I.formal_plan.manifest,"formal plan manifest"));
  need(pm.schema==="heptatorch.pure-math-six-move.complete-physical-parts.v1"
   &&pm.logical_GET_permitted===false&&pm.logical_blob_created===false
   &&pm.complete_ordered_parts.length===7&&eq(pm.whole,I.formal_plan.expected),"exact physical formal plan descriptor");
  let offset=0;const pieces=[];
  for(const p of pm.complete_ordered_parts){const raw=take(p,"formal plan part "+p.ordinal);
   need(p.ordinal===pieces.length&&p.start===offset&&p.end_exclusive===offset+U.identity(raw).bytes,"whole ordered physical formal plan part");
   pieces.push(raw);offset=p.end_exclusive;
  }
  const formalRaw=pieces.join("");need(eq(U.identity(formalRaw),I.formal_plan.expected),"complete formal plan identity without logical GET");
  B.formal_plan={raw:formalRaw,pin:I.formal_plan.expected};
  const planInverse=JSON.parse(take(I.old_plan.inverse,"complete exact formal plan inverse"));
  need(eq(planInverse.after,I.formal_plan.expected)&&eq(planInverse.before,I.old_plan.expected)&&planInverse.whole_forward_equal===true&&planInverse.whole_reverse_equal===true,"fixed exact earlier plan inverse");
  const oldPlan=JSON.parse(formalRaw);
  for(const op of planInverse.complete_operations.slice().reverse()){
   let value=oldPlan;for(const key of op.path.slice(0,-1))value=value[key];const key=op.path.at(-1);
   need(Object.hasOwn(value,key)&&eq(value[key],op.after),"each whole formal-plan after value");
   if(op.before_present)value[key]=cp(op.before);else delete value[key];
  }
  const oldRaw=encode(oldPlan);need(eq(U.identity(oldRaw),I.old_plan.expected),"entire original R4 plan byte identity");
  B.old_plan={raw:oldRaw,pin:I.old_plan.expected};
  const metadataCode=take(I.metadata_generator,"metadata generator"),consumerCode=take(I.consumer_generator,"consumer generator"),helpers=take(I.strict_python_helpers,"strict Python helpers");
  const M=new Function(metadataCode+";return createPureMathSourceMetadata;")()(U).run(B);
  const result=new Function(consumerCode+";return createPureMathSourceConsumers;")()(U).run(B,M,helpers);
  const captures=[];
  for(const f of result.files){capture(f.role+":"+f.path,f.raw);captures.push({role:f.role,path:f.path,...U.identity(f.raw)});}
  capture("metadata-checks",encode(M.complete_checks));capture("consumer-checks",encode(result.complete_checks));
  capture("complete-text-inverse",encode(result.complete_text_edits));
  need(result.files.length===I.expected_outputs.length&&result.files.length===19,"all19 complete production outputs captured before equality");
  for(let n=0;n<result.files.length;n++){
   const f=result.files[n],wanted=I.expected_outputs[n];need(f.role===wanted.role&&f.path===wanted.path&&eq(U.identity(f.raw),pin(wanted)),"exact generated output "+f.role);
   const original=take(wanted,"whole original generated "+f.role);need(original===f.raw,"complete original output byte equality "+f.role);
  }
  need(eq(result.source,I.expected_source)&&eq(result.checker,I.expected_checker)&&eq(result.lineage,I.expected_lineage),"exact three final execution identities");
  const changed={lineage:["restore_joint_placement","describe_component","complete_inverse","validate_inverse_proof"],
   checker:["validate_contract","read_source_interface","reconstruct_current_aggregate","report_dependencies","validate_complete_source_report","run"]};
  const function_rows=[];
  for(const role of ["lineage","checker"]){
   const old=functions(B[role].raw),after=functions(result.files.find(f=>f.role===(role==="checker"?"source_checker":"lineage")).raw);
   need(Object.keys(old).every(n=>Object.hasOwn(after,n)),"no original function removed "+role);
   for(const [name,raw] of Object.entries(old)){
    const same=raw===after[name];need(same===!changed[role].includes(name),"exact complete function preservation "+role+"/"+name);
    function_rows.push({role,name,before:U.identity(raw),after:U.identity(after[name]),whole_unchanged:same});
   }
  }
  const newL=functions(result.files.find(f=>f.role==="lineage").raw),oldL=functions(B.lineage.raw);
  const added=Object.keys(newL).filter(n=>!Object.hasOwn(oldL,n));
  need(eq(added,["encode_insertion","restore_pure_math_placement","validate_pure_math_sources","restore_pure_math_plan","pure_math_parent_inverse","validate_pure_math_inverse"]),"exact six strict relocation-only private Python helpers");
  const S=JSON.parse(result.files.find(f=>f.role==="source").raw),P=JSON.parse(M.plan.raw),A=JSON.parse(B.authored.raw),K=JSON.parse(B.component.raw);
  need(eq(S.complete_inverse_layers.current_to4005_scalar,{additions:0,exact_edits:26,replacements:12,unchanged_body_moves:7}),"actual full inverse census unchanged except six moves");
  need(eq(S.packing_strategy,M.metadata.packing)&&eq(S.packing_strategy.hard_limits,JSON.parse(B.source.raw).packing_strategy.hard_limits),"whole new packing strategy and original limits");
  need(eq(P.unit_roster.map(r=>r.name),S.complete_units.map(p=>p.name))
   &&eq(P.original_physical_unit_order,S.packing_strategy.complete_module_order)
   &&eq(S.packing_strategy.complete_module_order,A.complete_module_order),"one coherent exact physical module order");
  const parentRestore=cp(M.metadata.parentRestore);
  const restorePlan=new Function(metadataCode+";return createPureMathSourceMetadata;")()(U).restorePlan;
  need(encode(restorePlan(P,parentRestore))===oldRaw,"complete R4 plan inverse again uses exact original bytes");
  need(eq(K.moves.slice(1),A.moves)&&A.moves.every(m=>m.body.length===m.identity.bytes&&eq(U.identity(m.body),m.identity)),"all six complete unchanged math bodies and ABIs remain bound");
  need(S.source.bytes===13317010&&S.source.sha256===JSON.parse(B.source.raw).source.sha256,"whole aggregate unchanged");
  need(S.source_composition.optional_FMA_relocation_applied===true
   &&S.scope.optional_FMA_relocation_applied===true
   &&S.source_composition.FMA_relocation_provenance.from_unit==="main_callforward_3908_v1_15"
   &&S.source_composition.FMA_relocation_provenance.to_unit==="main_callforward_3908_v1_61"
   &&S.source_composition.FMA_relocation_provenance.historical_single_FMA15_to27_applied===false
   &&S.joint_revision.optional_FMA_relocation_applied===false,"current grouped FMA move distinguished from historical rejected15-to27 candidate");
  need(result.actual_CPython===false&&result.actual_native===false&&result.actual_compiler===false&&result.complete_graph_rerun===false,"finite metadata replay never grants actual execution");
  return {schema:"heptatorch.pure-math-canonical-source-finite-replay.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
   replay_checks:checks.length,complete_checks:checks,metadata_checks:M.checks,consumer_checks:result.checks,
   complete_input_callbacks:inputs,complete_file_captures:captures,
   metadata_check_capture:U.identity(encode(M.complete_checks)),consumer_check_capture:U.identity(encode(result.complete_checks)),
   complete_text_inverse:U.identity(encode(result.complete_text_edits)),complete_function_preservation:function_rows,
   exact_new_helpers:added,all19_whole_outputs_equal:true,
   main:result.main,probe:result.probe,cumulative_inverse:result.cumulative_inverse,
   complete_graph_rerun:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
 }
 return Object.freeze({run});
}