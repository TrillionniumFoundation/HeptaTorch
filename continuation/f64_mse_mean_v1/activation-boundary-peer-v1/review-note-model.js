function reviewMseNoteProjection(source, evidence) {
 const a=source.indexOf("def mse_profile_traceback("),b=source.indexOf("\ndef mse_profile_note_suffix(",a);
 const fn=source.slice(a,b),begin=fn.indexOf("templates = ")+12,end=fn.indexOf("\n    producers =",begin);
 const templates=JSON.parse(fn.slice(begin,end).trim());
 const original=evidence.complete_actual_case_value;
 const root="/home/runner/work/HeptaTorch/HeptaTorch",fresh=root+"/.optimizer";
 const secondary=original.complete_retained.secondary;
 const rows=[];
 function need(ok,label){if(!ok)throw new Error(label);}
 function repr(s){
  need(typeof s==="string"&&!/[^\x20-\x7E\n\r\t]/.test(s)&&!s.includes("'"),"MODEL_SIMPLE_ACTUAL_ASCII_REPR_ONLY");
  return "'"+s.replace(/\\/g,"\\\\").replace(/\n/g,"\\n").replace(/\r/g,"\\r").replace(/\t/g,"\\t")+"'";
 }
 function notes(sec){
  need(Array.isArray(sec)&&sec.length===2,"BOTH_ORDERED_MSE_RESTORATION_SECONDARY_ERRORS");
  return sec.map((r,i)=>{
   need(r.stage===["default-dtype","threads"][i]&&Object.keys(r).sort().join(",")==="complete_error,stage","EXACT_MSE_RESTORATION_STAGE_ORDER");
   const e=r.complete_error;
   need(Object.keys(e).sort().join(",")==="complete_traceback,message,type","ENTIRE_MSE_SECONDARY_ERROR_STRINGS");
   return "reference restoration also failed: {'stage': "+repr(r.stage)+", 'complete_error': {'type': "+repr(e.type)+", 'message': "+repr(e.message)+", 'complete_traceback': "+repr(e.complete_traceback)+"}}\n";
  }).join("");
 }
 function trace(s,prefix,label){
  const expected=templates[label].replaceAll("<source-root>",prefix),normalized=templates[label].replaceAll("<source-root>","<repository>");
  need(!s.startsWith(normalized),"MSE_PROFILE_TRACEBACK_CANNOT_ALREADY_BE_PROJECTED");
  return s.startsWith(expected)?normalized+s.slice(expected.length):s;
 }
 function copy(v){return JSON.parse(JSON.stringify(v));}
 function project(v,prefix){
  const old=v.complete_primary.complete_traceback,suffix=notes(v.secondary);
  need(old.endsWith(suffix),"ORIGINAL_MSE_PRIMARY_NOTES_MATCH_BOTH_COMPLETE_SECONDARIES");
  const body=old.slice(0,-suffix.length),out=copy(v);
  for(const row of out.secondary)row.complete_error.complete_traceback=trace(row.complete_error.complete_traceback,prefix,row.stage);
  out.complete_primary.complete_traceback=trace(body,prefix,"original")+notes(out.secondary);
  return out;
 }
 const originalTail=notes(secondary),originalBody=original.complete_retained.complete_primary.complete_traceback.slice(0,-originalTail.length);
 need(original.complete_retained.complete_primary.complete_traceback.endsWith(originalTail),"ACTUAL_NOTES_MATCH");
 need(templates.original.replaceAll("<source-root>",root)===originalBody,"ACTUAL_PRIMARY_PREFIX_EXACT");
 for(const row of secondary)need(templates[row.stage].replaceAll("<source-root>",root)===row.complete_error.complete_traceback,"ACTUAL_SECONDARY_PREFIX_EXACT_"+row.stage);
 function atRoot(to){
  const out=copy(original.complete_retained);
  for(const row of out.secondary)row.complete_error.complete_traceback=templates[row.stage].replaceAll("<source-root>",to);
  out.complete_primary.complete_traceback=templates.original.replaceAll("<source-root>",to)+notes(out.secondary);
  return out;
 }
 function compare(name,left,right,wanted){
  let l,r,error=null;
  try{l=project(left,root);r=project(right,fresh);}
  catch(e){error={name:e.name,message:e.message,stack:e.stack};}
  const equal=!error&&JSON.stringify(l)===JSON.stringify(r);
  rows.push({name,classification:"EXPLICIT_NON_NATIVE_ACTUAL_PREFIX_AND_NOTE_ORDER_MODEL",complete_prior:left,complete_fresh:right,complete_projected_prior:l??null,complete_projected_fresh:r??null,complete_model_error:error,expected_equal:wanted,actual_equal:equal});
  need(equal===wanted,"MODEL_RESULT_"+name);
 }
 const left=atRoot(root),right=atRoot(fresh);
 compare("actual-case13-exact-source-prefixes-and-ordered-notes",left,right,true);
 let changed=copy(right);changed.secondary.reverse();
 compare("secondary-order",left,changed,false);
 changed=copy(right);changed.secondary.pop();
 compare("missing-secondary",left,changed,false);
 changed=copy(right);changed.secondary[0].complete_error.message="CHANGED";
 compare("unmatched-secondary-note-message",left,changed,false);
 changed=copy(right);changed.complete_primary.complete_traceback=templates.original.replaceAll("<source-root>",fresh);
 compare("missing-note-tail",left,changed,false);
 for(const [label,suffix]of [
  ["File",'\n  File "{root}/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py", line 999, in message_not_frame\n'],
  ["Traceback",'\nTraceback (most recent call last):\n  File "{root}/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py", line 999, in message_not_frame\n']
 ]){
  const l=copy(left),r=copy(right);
  l.secondary[0].complete_error.complete_traceback+=suffix.replaceAll("{root}",root);
  r.secondary[0].complete_error.complete_traceback+=suffix.replaceAll("{root}",fresh);
  l.complete_primary.complete_traceback=templates.original.replaceAll("<source-root>",root)+notes(l.secondary);
  r.complete_primary.complete_traceback=templates.original.replaceAll("<source-root>",fresh)+notes(r.secondary);
  compare("different-opaque-secondary-tail-"+label,l,r,false);
  r.secondary[0].complete_error.complete_traceback=r.secondary[0].complete_error.complete_traceback.replace(suffix.replaceAll("{root}",fresh),suffix.replaceAll("{root}",root));
  r.complete_primary.complete_traceback=templates.original.replaceAll("<source-root>",fresh)+notes(r.secondary);
  compare("same-opaque-secondary-tail-"+label,l,r,true);
 }
 return {schema:"heptatorch.mse-note-finite-independent-string-model.v1",actual_Python:false,actual_native:false,actual_fresh_report_received:false,
  scope:"Only fixed actual case13 and the three exact templates; no Python public-report validator execution.",
  complete_literal_templates:templates,complete_actual_case:original,complete_model_rows:rows};
}
