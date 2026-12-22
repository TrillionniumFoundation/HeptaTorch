function auditSub18Sources(input,readWhole,H){
"use strict";
const checks=[],reads=[],R={};
function need(ok,label){if(!ok)throw Error("Sub18 finite SOURCE audit: "+label);checks.push(label);}
function canon(v){return Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;}
function same(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
function triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p){const raw=readWhole(p);need(typeof raw==="string"&&same(H.identity(raw),triple(p)),"whole physical source "+p.path);reads.push(p);return raw;}
need(input.schema==="heptatorch.f64-sub-one-sided.finite-source-input.v1","input schema");
for(const [role,pin] of Object.entries(input.roles)){need(!Object.hasOwn(R,role),"unique role "+role);R[role]=read(pin);}
const L=JSON.parse(R.derivation),plan=JSON.parse(R.plan),component=JSON.parse(R.component),protocol=JSON.parse(R.protocol);
need(L.schema==="heptatorch.f64-sub-one-sided.complete-source-derivation.v1"&&L.source_only===true,"complete actual derivation");
for(const row of L.derived){
 const before=R["parent_"+row.role],after=R[row.role];need(typeof before==="string"&&typeof after==="string","complete parent and successor "+row.role);
 need(same(input.roles[row.role],row.after)&&same(input.roles["parent_"+row.role],row.before),"exact before/after identity "+row.role);
 let value=before;
 for(const step of row.edits){
  need(step.replacements.length===step.occurrences,"complete forward edit population "+row.role);
  for(const e of step.replacements){need(value.slice(e.at,e.at+e.old.length)===e.old,"exact forward slice "+row.role);value=value.slice(0,e.at)+e.new+value.slice(e.at+e.old.length);}
 }
 need(value===after,"whole derived afterimage "+row.role);
 for(const step of row.edits.slice().reverse())for(const e of step.replacements.slice().reverse()){
  need(value.slice(e.at,e.at+e.new.length)===e.new,"exact inverse slice "+row.role);
  value=value.slice(0,e.at)+e.old+value.slice(e.at+e.new.length);
 }
 need(value===before,"whole complete original restoration "+row.role);
}
const oldBuilder=R.parent_builder,marker=";\nfunction buildF64Sub12Diagnostic",boundary=oldBuilder.indexOf(marker);
need(boundary>=0&&oldBuilder.indexOf(marker,boundary+1)<0,"original builder body boundary");
need(same(JSON.parse(oldBuilder.slice("const FIXED=".length,boundary)),L.builder.original_fixed),"entire original fixed builder inputs");
let body=oldBuilder.slice(boundary+2);const applied=[];
for(const e of L.builder.body_edits){
 const positions=[];for(let p=body.indexOf(e.old);p>=0;p=body.indexOf(e.old,p+e.old.length))positions.push(p);
 need(positions.length===e.occurrences,"all declared builder literal occurrences");
 const xs=[];let shift=0;
 for(const p of positions){const at=p+shift;body=body.slice(0,at)+e.new+body.slice(at+e.old.length);xs.push({at,old:e.old,new:e.new});shift+=e.new.length-e.old.length;}
 applied.push(xs);
}
need("const FIXED="+JSON.stringify(L.builder.current_fixed,null,2)+";\n"+body===R.builder,"whole new builder from full old code and fixed input identities");
for(const xs of applied.slice().reverse())for(const e of xs.slice().reverse()){
 need(body.slice(e.at,e.at+e.new.length)===e.new,"indexed builder inverse");
 body=body.slice(0,e.at)+e.old+body.slice(e.at+e.new.length);
}
need("const FIXED="+JSON.stringify(L.builder.original_fixed,null,2)+";\n"+body===oldBuilder,"whole original builder inverse");
const typedEnd=R.readback.indexOf("\ndef read(");
need(typedEnd>0&&R.readback.slice(0,typedEnd)===R.parent_readback.slice(0,R.parent_readback.indexOf("\ndef read(")),"complete original wire/Owner reader unchanged");
function fn(raw,name,end){const a=raw.indexOf("def "+name+"("),b=raw.indexOf("def "+end+"(",a);need(a>=0&&b>a,"complete function boundaries "+name);return raw.slice(a,b);}
need(fn(R.common,"module_source_pins","dependencies")===fn(R.parent_common,"module_source_pins","dependencies"),"original overlapping-pin and requested-path loader unchanged");
need(R.common.includes("F32_new=12,expected_refusals=4")&&R.readback.includes('len(r["payload"])==128'),"old typed population and metadata widths intact");
need(R.common.includes('component["added_functions"]==[]')&&Array.isArray(component.added_functions)&&component.added_functions.length===0,"actual component no-addition representation");
need(same(component.changed_functions,["binary","f64binaryad_node_valid","f64binaryad_backward"])&&component.complete_replacements.length===3,"three complete actual one-sided replacements");
need(R.common.includes('component["unchanged_saved_check"]["complete_body"]')&&component.unchanged_saved_check.complete_body.startsWith("fn f64binaryad_saved_check("),"unchanged Saved selector bound separately");
need(plan.schema==="heptatorch.f64-sub-one-sided.finite-cases.v1"&&plan.population===18&&plan.native_comparisons_planned===36&&plan.supervised_processes_planned===4,"independent18/36/4 population");
need(same(plan.per_backend,{subtractions:18,backwards:20,root_retain_calls:18,detach_calls:2,no_grad_copies:4,explicit_seeds:20}),"whole operation census");
need(plan.actual_CPython===false&&plan.actual_native===false&&plan.actual_Torch===false,"fixture contains no qualification");
const kinds=["scalar","signed-zero-vector","rank2","rank3","rank4","empty","repeat-backward","mutation-after-forward","detach-alias"];
const shapes=[[],[4],[2,3],[1,2,5],[1,2,1,17],[2,0],[3],[3],[3]];
let backwards=0,mutations=0,detaches=0;
const word=(words,n)=>Array.isArray(words)&&words.length===n&&words.every(w=>typeof w==="string"&&/^[0-9a-f]{16}$/.test(w));
need(Array.isArray(plan.cases)&&plan.cases.length===18,"exact complete fixed case list");
for(let i=0;i<18;i++){
 const s=plan.cases[i],kind=kinds[Math.floor(i/2)],tracked=i%2===0?"left":"right",alias=kind==="detach-alias",shape=shapes[Math.floor(i/2)],n=shape.reduce((a,b)=>a*b,1);
 need(s.id===String(i).padStart(2,"0")+"-"+tracked+"-only-"+kind&&s.case_kind===kind,"fixed case identity "+i);
 need(same(s.shape,shape)&&shape.length<=4&&n<=256,"exact bounded geometry "+i);
 need(same(s.requires_grad,[tracked==="left",tracked==="right"])&&s.tracked_operand===tracked&&s.retain_result_gradient===true,"one tracked parent and retained root "+i);
 need(s.dtype==="float64"&&s.operation==="sub"&&s.wire_opcode===2&&s.wire_binary_operation===2,"real F64 sub wire "+i);
 need(s.alias===(alias?"detached-shared-storage-distinct-node":"distinct-leaves"),"exact alias construction "+i);
 for(const side of ["left","right"])need(alias&&side!==tracked?s[side+"_words"]===null:word(s[side+"_words"],n),"complete input word population "+i+" "+side);
 need(s.seed_words.length===(kind==="repeat-backward"?2:1)&&s.seed_words.every(x=>word(x,n)),"exact explicit seed sequence "+i);
 need(same(s.retain_graph_sequence,kind==="repeat-backward"?[true,false]:[false]),"retain first/release final sequence "+i);
 need(s.mutations_after_forward.length===(kind==="mutation-after-forward"?2:0)&&s.mutations_after_forward.every((m,j)=>m.operand===(j===0?"left":"right")&&word(m.words,n)),"whole no-Saved mutation fixtures "+i);
 backwards+=s.seed_words.length;mutations+=s.mutations_after_forward.length;detaches+=Number(alias);
}
need(backwards===20&&mutations===4&&detaches===2,"aggregate fixture counts");
need(R.cases.includes('self.objects["input"].sub(self.objects["right"])')&&!R.cases.includes("import torch")&&!R.cases.includes("import numpy"),"actual existing backend performs every numerical subtraction");
need(R.cases.includes('canonical is None and label+"-gradient" not in self.objects')&&R.cases.includes('label+"-canonical" not in self.objects'),"both constant getters must return None without capabilities");
need(R.cases.includes('label+"-gradient" not in handles and label+"-canonical" not in handles')&&R.readback.includes('name=="grad" and op["result_handle"] is None'),"pure reader binds absence to exact original zero wire acknowledgement");
need(R.cases.includes('if self.native:\n                    self.check(left_before["version_identity"]==right_before["version_identity"]')&&R.cases.includes('a["version_identity"]==b["version_identity"]'),"native detached shared Version identity is checked at observation and readback");
need(R.cases.includes('self.call("detach",dict(input=tracked)')&&R.cases.includes('lambda:self.objects[tracked].detach(),constant)'),"constant alias is actually detached from tracked parent");
need(R.cases.includes('self.backward(seed,retain)')&&R.cases.includes('T.semantic(seed_before)==T.semantic(seed_after)'),"whole explicit seed preserved across actual backward");
need(R.cases.includes('T.semantic(after)==T.semantic(current[name])')&&R.cases.includes('T.semantic(self.snapshot("output-after","output"))==T.semantic(output)'),"current operand and original output bytes remain observed");
need(R.worker.includes('reference=modules["private_reference"].begin(env,out,Path(__file__))')&&R.worker.includes('modules["private_reference"].finish(reference)'),"original private reference begin/finish both retained");
need(R.run.includes('M["private_reference"].read(')&&R.readback.includes('len(report["oracle_provenance"]["checks"])==11'),"complete original eleven reference predicates remain");
need(R.run.includes('row["secondary_failures"]=[]')&&R.run.includes('stage="complete-runner-readback"')&&R.run.includes('stage="complete-process-failure-write"')&&R.run.includes('error.add_note("complete original process failure persistence also failed: "'),"new invocation preserves the original process error through both secondary observation failures");
need(R.run.includes('for label in ("reference","a","b"):')&&R.run.includes('==["SOURCE","sub18-reference","sub18-a","sub18-b"]'),"exact four isolated processes with two cold images");
need(R.run.includes('source["module_controls"]==18 and source["population_controls"]==10')&&R.check_source.includes('len(report["complete_population_controls"])==10'),"six original declaration refusals plus eighteen original loader controls plus ten new plan controls");
need(protocol.final_declaration_generated===false&&protocol.pending_declaration_is_executable===false,"no invented final diagnostic declaration");
need(same(protocol.fixed,L.builder.current_fixed)&&protocol.output_path==="tools/public_tensor_f64_sub_one_sided_v1/diagnostic.json","protocol names exact future builder and output");
const evaluate=new Function(R.builder+";return buildF64Sub18OneSidedDiagnostic;")();
need(typeof evaluate==="function","actual JS builder parses without invoking or fabricating final image inputs");
need(R.builder.includes("S.complete_counts.core_functions===4005")&&R.builder.includes("S.limits.strict_external_calls===32768")&&R.builder.includes("S.limits.stack_bytes===8388608"),"original function count and hard runtime bounds stay strict");
need(R.builder.includes('!(input.roles.native.path in basis)')&&R.common.includes('mutable current native contract is never an immutable SOURCE input'),"mutable active native contract remains outside immutable SOURCE set");
return {schema:"heptatorch.f64-sub-one-sided.finite-source-review.v1",status:"PASS_BOUNDED_SOURCE_ONLY_FINAL_IMAGE_BINDING_PENDING",
 checks,check_count:checks.length,complete_inputs:reads,
 population:{cases:18,comparisons:36,processes:4,backwards:20,mutations:4,detaches:2},
 original_population_files_changed:false,final_D_generated:false,
 actual_CPython:false,actual_native:false,actual_Torch:false,
 limitations:["No Python compiler or runtime executed here.","No Torch numerical output or HIA output was computed.","The complete final S/N/P/T/B/publication identities are not yet supplied.","Independent finite cases/reader peer remains separate from this author audit."]};
}
