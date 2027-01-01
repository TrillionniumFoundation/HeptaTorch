"use strict";
function generatePureNanTail(input,parentUnit){
 const need=(v,m)=>{if(!v)throw Error(m);},names=["r56_sgd_shared_fill_loop_v1","r56_sgd_shared_add_loop_v1"];
 need(JSON.stringify(Object.keys(input.functions).sort())===JSON.stringify([...names].sort()),"two exact whole loops");
 const sections={};
 for(const name of names){const body=input.functions[name];need(parentUnit.split(body).length===2,"whole parent function once");const start=body.indexOf("  r46_zero:u64 = const()"),last=body.indexOf("\n  x",start);need(start>=0&&last>start,"complete contiguous pure suffix");const section=body.slice(start,last+1);need(section.includes("  r46_value:u64 = select(")&&section.trimEnd().split("\n").at(-1).startsWith("  r46_value:u64 = select("),"exact end at selected value");sections[name]={before:section,start,end:last+1};}
 const fill=sections[names[0]].before;
 const substitutions={element_dtype:"nan_dtype",element_decay:"nan_alpha",element_count:"nan_count",element_index:"nan_index",element_has_decay:"nan_enabled",x8:"nan_computed"};
 const substituted=fill.replace(/\b[A-Za-z_]\w*\b/g,n=>substitutions[n]||n);
 const helperName="r56_sgd_nan_tail_value_v1",params="nan_dtype:u64,nan_alpha:u64,nan_count:u64,nan_index:u64,nan_computed:u64,nan_enabled:u64";
 const helper="fn "+helperName+"("+params+") -> (u64) effects() entry(value)\nblock value("+params+")\n"+substituted+"  ret(r46_value)\nend\n";
 const out={[helperName]:helper},edits=[];
 for(const [index,name]of names.entries()){
  const before=input.functions[name],alpha=index===0?"element_decay":"element_alpha",computed=index===0?"x8":"x19",enabled=index===0?"element_has_decay":"r46_one";
  const replacement='  r46_one:u64 = const() {"value":1}\n  r46_value:u64 = call(element_dtype,'+alpha+',element_count,element_index,'+computed+','+enabled+') {"function":"'+helperName+'"}\n';
  out[name]=before.slice(0,sections[name].start)+replacement+before.slice(sections[name].end);
  edits.push({name,before,after:out[name],pure_section_before:sections[name].before,pure_section_after:replacement});
 }
 let candidate=parentUnit;for(const e of edits)candidate=candidate.replace(e.before,e.after);
 candidate+=helper;const ex=parentUnit.match(/^exports\(([^\n]*)\)\n/m);need(ex,"exact whole exports");
 const next="exports("+ex[1]+","+helperName+")\n";candidate=candidate.replace(ex[0],next);
 let reverse=candidate.replace(next,ex[0]);need(reverse.endsWith(helper),"exact appended helper");reverse=reverse.slice(0,-helper.length);
 for(const e of [...edits].reverse())reverse=reverse.replace(e.after,e.before);
 need(reverse===parentUnit,"whole unit inverse");
 return{schema:"heptatorch.sgd_nan_tail_source_candidate.v1",functions:out,edits,exports:{before:ex[0],after:next},candidate_unit:candidate,whole_source_inverse_equal:true,scope:{all_function_ABIs_retained:true,helper_has_no_memory_or_division:true,whole_source_proof_pending:true,native_started:false}};
}
