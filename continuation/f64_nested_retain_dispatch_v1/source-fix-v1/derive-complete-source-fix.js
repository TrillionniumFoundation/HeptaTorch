function deriveNestedRetainDispatch(I,B,H) {
 "use strict";
 const checks=[],reads=[],outputs=[];
 const encode=x=>JSON.stringify(x,null,2)+"\n", same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function need(v,m){checks.push({check:m,passed:!!v});if(!v)throw Error(m);}
 function read(p){const t=B[p.blob_sha];need(typeof t==="string"&&same(H.identity(t),ident(p)),"complete pinned input "+p.path);reads.push(p);return t;}
 function output(path,raw){const pin={path,...H.identity(raw)};outputs.push({pin,raw});return pin;}
 function parse(t) {
  const h=/^(hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n)exports\(([^\n]*)\)\n/.exec(t);need(!!h,"complete unit header");let at=h[0].length;
  const p={header:h[1],exports:h[2].split(","),defs:{},names:[],imports:[],external:{},signatures:{}};
  while(at<t.length){const f=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(t.slice(at));need(!!f,"entire function boundary");const n=f[1];need(!(n in p.signatures),"unique definition "+n);
   p.signatures[n]=[f[2]?f[2].split(",").map(x=>x.split(":")[1]):[],f[3]?f[3].split(","):[],f[4]?f[4].split(",").sort():[]];
   if(f[5]==="external()"){p.imports.push(n);p.external[n]=f[0];at+=f[0].length;}else{const end=t.indexOf("\nend\n",at+f[0].length);need(end>=0,"whole definition end "+n);p.defs[n]=t.slice(at,end+5);p.names.push(n);at=end+5;}
  }return p;
 }
 const calls=t=>[...t.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
 function changedText(before,changes) {
  let text=before;const edits=[];
  function apply(old,next,label){need(old!==next&&old.length>0,"nonempty differing exact edit "+label);const at=text.indexOf(old);need(at>=0&&text.indexOf(old,at+1)<0,"one complete edit span "+label);edits.push({label,offset_in_previous:at,before:old,after:next});text=text.slice(0,at)+next+text.slice(at+old.length);}
  apply("replacementNames.length===8","replacementNames.length===9","nine exact replaced functions");
  apply("exact reviewed eight replacements","exact reviewed nine replacements","replacement description");
  const matches=[...text.matchAll(/\b(?:45405|45413|45502|45510|31775|31782|31794|31801|3997)\b/g)].filter(m=>Object.hasOwn(changes,m[0]));
  for(const m of matches.reverse()){const old=m[0],next=String(changes[old]),at=m.index;need(text.slice(at,at+old.length)===old,"original numeric span");edits.push({label:"fixed count "+old+" to "+next,offset_in_previous:at,before:old,after:next});text=text.slice(0,at)+next+text.slice(at+old.length);}
  for(const old of Object.keys(changes))need(matches.some(m=>m[0]===old),"each fixed count found "+old);
  let restored=text;for(const e of edits.slice().reverse()){need(restored.slice(e.offset_in_previous,e.offset_in_previous+e.after.length)===e.after,"complete inverse span "+e.label);restored=restored.slice(0,e.offset_in_previous)+e.before+restored.slice(e.offset_in_previous+e.after.length);}
  need(restored===before,"whole constructor inverse");
  return {text,edits,before,after:text,inverse:restored};
 }
 function inspectFunction(body) {
  const f=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(body);need(!!f,"complete changed function header");
  const bs=[...body.matchAll(/^block (\w+)\(([^)]*)\)\n/gm)], labels=new Map(), names=new Set();
  for(const b of bs){need(!labels.has(b[1]),"unique block "+b[1]);const ps=b[2]?b[2].split(","):[];labels.set(b[1],ps);for(const a of ps){const n=a.split(":")[0];need(!names.has(n),"unique block SSA "+n);names.add(n);}}
  need(labels.has(f[5])&&labels.get(f[5]).join(",")===f[2],"function parameter names and types equal entry block");
  for(const m of body.matchAll(/^  (\w+):(\w+) = /gm)){need(!names.has(m[1]),"unique instruction SSA "+m[1]);names.add(m[1]);}
  for(const line of body.split("\n")){let targets=[];let m=/^  jump (\w+)\(([^)]*)\)$/.exec(line);if(m)targets=[[m[1],m[2]]];m=/^  branch \w+ (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m)targets=[[m[1],m[2]],[m[3],m[4]]];for(const [name,args] of targets)need(labels.has(name)&&labels.get(name).length===(args?args.split(",").length:0),"exact edge arity "+name);}
  return {function:f[1],blocks:bs.length,instructions:(body.match(/^  \w+:\w+ = /gm)||[]).length,calls:calls(body).length,ssa_names:names.size};
 }
 need(I.schema==="heptatorch.f64.nested-retain-dispatch-input.v1","fixed input schema");
 need(I.families.map(x=>x.name).join(",")==="sub,binary,depth3","exact family population");
 const S=JSON.parse(read(I.base_source)), unitPin=S.complete_units.find(p=>p.name==="main_callforward_3908_v1_56");
 need(!!unitPin&&same(ident(unitPin),ident(I.original_unit)),"original unit bound to complete base SOURCE");
 const unitBefore=read(I.original_unit), old=parse(unitBefore), edit=I.public_route_edit;
 need(edit.function==="backward_command"&&edit.offset_in_previous===0,"one public-entry header edit");
 const before=old.defs[edit.function];need(same(H.identity(before),edit.before_identity),"complete original public function");
 need(before.startsWith(edit.before)&&before.indexOf(edit.before,1)<0,"unique original header");
 const after=edit.after+before.slice(edit.before.length);need(same(H.identity(after),edit.after_identity),"complete derived public function");
 const am=inspectFunction(after),bm=inspectFunction(before);
 need(am.calls-bm.calls===7&&am.blocks-bm.blocks===6&&am.instructions-bm.instructions===23,"only seven calls six blocks and twenty-three instructions added");
 need(after.slice(edit.after.length)===before.slice(edit.before.length),"entire original public body preserved");
 need(after.includes('const() {"value":4}')&&after.includes('{"function":"f64binaryad_flat_node_valid_v1"}')&&after.includes('{"function":"f64binaryad_node_valid"}'),"explicit nested validation and error-four route");
 const familySources=I.families.map(f=>{const input=JSON.parse(read(f.input)),component=JSON.parse(read(f.component)),ctor=read(f.constructor);need(input.component.blob_sha===f.component.blob_sha,"input component identity "+f.name);const p=input.candidate_units.find(x=>x.name==="main_callforward_3908_v1_48");return {...f,input,component,ctor,provider:parse(read(p.after))};});
 const defs={...old.defs,[edit.function]:after}, extern={...old.external}, addedImports=["f64binaryad_flat_node_valid_v1","f64binaryad_node_valid"];
 for(const n of addedImports){need(!(n in old.signatures),"new external only "+n);const sig=familySources[0].provider.signatures[n];need(same(sig,[["mutbuf","u64"],["u64"],["read","trap","write"]]),"expected validator ABI "+n);for(const f of familySources)need(same(f.provider.signatures[n],sig),"all family provider ABI "+f.name+" "+n);const head=familySources[0].provider.defs[n].split("\n")[0]+"\n";extern[n]=head.replace(/entry\(\w+\)\n$/,"external()\n");need(extern[n].endsWith("external()\n"),"whole external declaration derived "+n);}
 const local=new Set(old.names), visiting=new Set(),done=new Set(),order=[];
 function visit(n){if(done.has(n))return;need(!visiting.has(n),"acyclic changed unit");visiting.add(n);for(const c of calls(defs[n]))if(local.has(c))visit(c);visiting.delete(n);done.add(n);order.push(n);}
 old.names.forEach(visit);need(order.length===old.names.length&&old.names.every(n=>order.includes(n)),"same definitions in required local dependency order");
 const imports=[...new Set(old.names.flatMap(n=>calls(defs[n])).filter(n=>!local.has(n)))].sort();
 need(same(imports,[...old.imports,...addedImports].sort()),"exactly two sorted external declarations added");
 for(const n of imports)need(typeof extern[n]==="string","complete external declaration "+n);
 const unitAfter=old.header+"exports("+old.exports.join(",")+")\n"+imports.map(n=>extern[n]).join("")+order.map(n=>defs[n]).join("");
 const unit=output(I.output_prefix+"/shared/candidate-units/main_callforward_3908_v1_56.hepta",unitAfter);
 const parsedAfter=parse(unitAfter);need(parsedAfter.names.length===old.names.length&&old.names.every(n=>parsedAfter.names.includes(n))&&same(parsedAfter.exports,old.exports),"definition and export populations preserved");
 const inverseUnit=old.header+"exports("+old.exports.join(",")+")\n"+old.imports.map(n=>old.external[n]).join("")+old.names.map(n=>n===edit.function?before:parsedAfter.defs[n]).join("");
 need(inverseUnit===unitBefore,"entire original unit inverse");
 const familyResults=[];
 for(const f of familySources){
  const C=JSON.parse(JSON.stringify(f.component));need(C.changed_functions.length===8&&!C.changed_functions.some(x=>x.name===edit.function),"existing eight changes preserved "+f.name);
  C.changed_functions.push({name:edit.function,unit:unitPin.name,before:{identity:H.identity(before),source:before},after:{identity:H.identity(after),source:after},edits:[{function:edit.function,label:"validate unsupported retain on admitted nested F64 roots",before:edit.before,after:edit.after,offset_in_previous:0}],inverse_source:before});
  for(const k of ["delta","candidate","qualification_probe"]){C.budget[k].all_calls+=7;C.budget[k].external_calls+=7;}
  C.public_retain_validation={schema:"heptatorch.f64.nested-retain-dispatch-scope.v1",function:"backward_command",state_clear_and_retain_greater_than_one:true,flat_original_validator_excluded:true,nested_validator_must_return_one_without_error:true,error_code:4,legacy_fallback_restores_original_error_word:true,retains_zero_one_and_prior_error_enter_original_start:true,existing_numerical_scope_unchanged:true,actual_native_execution:false};
  need(same(C.scope,f.component.scope)&&same(C.changed_functions.slice(0,8),f.component.changed_functions)&&same(C.added_functions,f.component.added_functions)&&same(C.moves,f.component.moves)&&same(C.whole_original_queue_bodies,f.component.whole_original_queue_bodies),"all prior scope and whole queue changes preserved "+f.name);
  const base=I.output_prefix+"/"+f.name,cp=output(base+"/complete-component.json",encode(C));
  const input=JSON.parse(JSON.stringify(f.input));input.component=cp;input.candidate_units.push({name:unitPin.name,production_path:unitPin.path,before:ident(unitPin),after:unit});
  need(input.candidate_units.length===4,"four changed units "+f.name);
  const ip=output(base+"/source-construction-input.json",encode(input));
  const map=f.name==="depth3"?{"45502":45509,"31794":31801,"45510":45517,"31801":31808,"3997":3996}:{"45405":45412,"31775":31782,"45413":45420,"31782":31789,"3997":3996};
  const cr=changedText(f.ctor,map),ctorp=output(base+"/construct-source.js",cr.text);
  const oldRestored=JSON.parse(JSON.stringify(C));oldRestored.changed_functions.pop();for(const k of ["delta","candidate","qualification_probe"]){oldRestored.budget[k].all_calls-=7;oldRestored.budget[k].external_calls-=7;}delete oldRestored.public_retain_validation;
  need(same(oldRestored,f.component),"whole semantic component inverse "+f.name);
  familyResults.push({name:f.name,component:cp,input:ip,constructor:ctorp,budget:C.budget,constructor_edit:{before_pin:f.constructor,after_pin:ctorp,edits:cr.edits,before_source:cr.before,after_source:cr.after,inverse_source:cr.inverse},prior_component:I.families.find(x=>x.name===f.name).component,prior_input:I.families.find(x=>x.name===f.name).input,prior_constructor:f.constructor,complete_previous_component_semantic_inverse:true});
 }
 return {schema:"heptatorch.f64.nested-retain-dispatch-derivation.v1",checks,checked:checks.length,reads,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,public_function:{before:H.identity(before),after:H.identity(after),before_metrics:bm,after_metrics:am,original_body_preserved:true,whole_function_inverse:true},unit:{before:I.original_unit,after:unit,whole_inverse:H.identity(inverseUnit),definitions_preserved:true,exports_preserved:true,definition_order_before:old.names,definition_order_after:order,definition_order_preserved:same(order,old.names),added_imports:addedImports},families:familyResults,outputs};
}
