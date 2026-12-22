"use strict";
function deriveOneSidedF64Sub(input,bodies,H){
 const checks=[],rows=[],headers={},declarations=[];
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,rows};throw e;}}
 function raw(p){const s=bodies[p.blob_sha];need(typeof s==="string","complete physical "+p.path);need(eq(H.identity(s),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole identity "+p.path);return s;}
 const contract=JSON.parse(raw(input.source_contract));
 need(contract.profile===input.source_profile,"exact baseline source profile");
 const unitByName={};
 for(const pin of input.units){const s=raw(pin);need(contract.complete_units.some(p=>eq(p,pin)),"exact full contract unit row "+pin.name);unitByName[pin.name]=s;
  for(const m of s.matchAll(/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\([^)]*\)|external\(\))\n/gm)){
   const abi={parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[]};
   if(headers[m[1]])need(eq(headers[m[1]],abi),"cross-unit ABI "+m[1]);
   headers[m[1]]=abi;declarations.push({name:m[1],whole_unit:pin,start:m.index,end:m.index+m[0].length,complete_header:m[0],header_identity:H.identity(m[0]),abi});
  }
 }
 function body(unit,name){const m=new RegExp("^fn "+name+"\\([^\\n]*entry\\([^\\n]*\\)\\n","m").exec(unit);need(!!m,"actual function "+name);const end=unit.indexOf("\nend\n",m.index)+5;need(end>m.index,"complete function end "+name);return{start:m.index,end,raw:unit.slice(m.index,end)};}
 for(const f of input.functions){
  const pin=input.units.find(p=>p.name===f.unit),unit=unitByName[f.unit],b=body(unit,f.name);
  need(eq(H.identity(b.raw),f.before),"exact baseline whole function "+f.name);
  let after=b.raw;
  for(const e of f.edits){need(e.before!==e.after&&after.split(e.before).length===2,"unique forward literal "+f.name+"/"+e.label);after=after.replace(e.before,e.after);}
  let inverse=after;
  for(const e of f.edits.slice().reverse()){need(inverse.split(e.after).length===2,"unique inverse literal "+f.name+"/"+e.label);inverse=inverse.replace(e.after,e.before);}
  need(inverse===b.raw,"complete function inverse "+f.name);
  rows.push({name:f.name,whole_unit:pin,start:b.start,end:b.end,before_identity:H.identity(b.raw),after_identity:H.identity(after),complete_before:b.raw,complete_after:after,literal_edits:f.edits,complete_inverse:inverse});
 }
 need(eq(rows.map(r=>r.name),["binary","f64binaryad_node_valid","f64binaryad_backward"]),"only three existing functions");
 function block(s,name){const m=new RegExp("^block "+name+"\\([^\\n]*\\)\\n","m").exec(s);need(!!m,"complete block "+name);const at=s.indexOf("\nblock ",m.index+1);return s.slice(m.index,at<0?s.length-4:at+1);}
 const R=rows[2];
 for(const name of ["start","seed_kind","implicit","explicit","preflight","seed","one","retained","operation","add","add_shared","add_left","add_right","sub_copy","sub_prepare","sub_negate_loop","sub_negate_word","sub_next","sub_shared","sub_acc_left","mul_left","mul_right","mul_kind","mul_shared","shared_leaf","mul_acc_left","mul_acc_right","release","drop","yes","zero","bad","shape"])need(block(R.complete_before,name)===block(R.complete_after,name),"entire preserved backward block "+name);
 const B=rows[0],V=rows[1],marker="block previous(";
 need(B.complete_before.slice(B.complete_before.indexOf(marker))===B.complete_after.slice(B.complete_after.indexOf(marker)),"entire original fallback/failure suffix");
 need(V.complete_before.slice(V.complete_before.indexOf("block shape("))===V.complete_after.slice(V.complete_after.indexOf("block shape(")),"entire shape/Storage/Version/Saved tail");
 need(R.complete_after.includes('sub_sign_mask:u64 = const() {"value":9223372036854775808}'),"exact lexical raw64 sign mask retained");
 const saved=body(unitByName.main_callforward_3908_v1_48,"f64binaryad_saved_check");
 need(eq(H.identity(saved.raw),input.unchanged_saved_check),"saved checker actual complete body unchanged");
 const called=[...new Set(rows.flatMap(r=>[...r.complete_after.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1])))];
 for(const n of called)need(!!headers[n],"complete current callee ABI "+n);
 const completeCallHeaders=called.map(n=>declarations.find(d=>d.name===n));
 const component={schema:"heptatorch.f64-sub-one-sided.complete-function-component.v1",status:"SOURCE_CANDIDATE_ONLY",
 basis:{source_publication_commit:input.source_publication_commit,source_contract:input.source_contract,source:contract.source,complete_source_identity:contract.complete_source_identity,parent_sub_component:input.parent_sub_component},
 changed_functions:rows.map(r=>r.name),added_functions:[],original_function_count_preserved:true,
 scope:input.scope,complete_replacements:rows,unchanged_saved_check:{whole_unit:input.units.find(p=>p.name==="main_callforward_3908_v1_48"),start:saved.start,end:saved.end,identity:H.identity(saved.raw),complete_body:saved.raw},
 complete_after_hepta:rows.map(r=>r.complete_after).join("\n"),complete_call_headers:completeCallHeaders,
 source_checks:checks,source_check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,
 qualification:"No image composition, compiler, Owner transaction, or Torch/native qualification. Original Sub12/24 and all current gates unchanged."};
 component.complete_after_hepta_identity=H.identity(component.complete_after_hepta);
 return{component,headers,complete_checks:checks,checks:checks.length};
}
