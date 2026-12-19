function reviewMainOwnerRetainedInterface(input,identity){
 const checks=[],need=(v,n)=>{if(!v)throw Error(n);checks.push(n)},equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(equal(identity(input.Owner),{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"}),"complete literal retained Owner pin");
 need(equal(input.main.whole_main,{bytes:11877133,sha256:"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}),"whole main source identity supplied by frozen extraction");
 need(input.main.fixed_main_commit==="34da88afacfc5680dc3274f8082edca87be4206a","fixed main parent commit");
 need(input.main.latest_prepare_exists===false,"whole-main extraction explicitly reports prepare absent");
 function parse(raw,program){
  let at=0;const functions={},imports={},order=[];
  if(program){const m=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z0-9_]*\nexports\(step,close\)\n/.exec(raw);need(!!m,"whole Owner header and original two exports");at=m[0].length;}
  const re=/fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z0-9_]*\))\n/y;
  while(at<raw.length){re.lastIndex=at;const m=re.exec(raw);need(!!m,"complete function header at "+at);
   const name=m[1],args=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4].split(",").sort();
   need(!Object.hasOwn(functions,name)&&!Object.hasOwn(imports,name),"unique function "+name);
   need(args.every(a=>/^[A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+$/.test(a)),"full argument spelling "+name);
   const ABI=[args.map(x=>x.split(":")[1]),results,effects];
   if(m[5]==="external()"){imports[name]={body:m[0],ABI};at=re.lastIndex;}
   else{const end=raw.indexOf("\nend\n",re.lastIndex);need(end>=0,"complete body "+name);const body=raw.slice(at,end+5);functions[name]={body,ABI};at=end+5;}
   order.push(name);
  }
  need(at===raw.length,"entire source consumed");return{functions,imports,order};
 }
 const current=parse(input.Owner,true);
 need(Object.keys(current.imports).length===20&&Object.keys(current.functions).length===10,"literal Owner20 imports and10 definitions");
 const main={};for(const [name,row]of Object.entries(input.main.functions)){
  need(equal(identity(row.body),row.identity),"whole received main body "+name);
  const parsed=parse(row.body,false);need(Object.keys(parsed.functions).length===1&&!!parsed.functions[name],"one complete current body "+name);
  need(equal(parsed.functions[name].ABI,row.ABI),"complete current extracted ABI "+name);
  main[name]=parsed.functions[name];
 }
 const missing=[],matched=[];for(const [name,decl]of Object.entries(current.imports)){
  need(equal(decl.ABI,input.lock.Owner_imports[name]),"entire fixed Owner import ABI "+name);
  if(!main[name])missing.push(name);else{need(equal(decl.ABI,main[name].ABI),"current main exact imported ABI "+name);matched.push(name);}
 }
 need(equal(missing,["retainedfreed57_v1_prepare"])&&matched.length===19,"one explicit absent prepare; all19 current imports ABI equal");
 const edits=input.lock.complete_Owner_derivation.edits;
 need(edits.length===3,"exact three Owner edits");
 let original=input.Owner,coordinate=input.Owner;
 for(let i=edits.length-1;i>=0;i--){
  const e=edits[i];need(equal(identity(original),e.whole_after),"inverse whole after "+i);
  need(original.split(e.after).length===2,"one complete inverse span "+i);
  original=original.replace(e.after,e.before);
  need(coordinate.slice(e.offset,e.offset+e.after.length)===e.after,"coordinate inverse exact span "+i);
  coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);
  need(equal(identity(original),e.whole_before)&&coordinate===original,"complete two inverses "+i);
 }
 need(equal(identity(original),input.lock.original_Owner)&&identity(original).bytes===19708,"original19708 Owner fully recovered");
 let rebuilt=original;for(const [i,e]of edits.entries()){need(rebuilt.slice(e.offset,e.offset+e.before.length)===e.before,"forward exact coordinate "+i);rebuilt=rebuilt.slice(0,e.offset)+e.after+rebuilt.slice(e.offset+e.before.length);need(equal(identity(rebuilt),e.whole_after),"forward whole identity "+i);}
 need(rebuilt===input.Owner,"complete forward restored retained Owner");
 const old=parse(original,true);
 for(const [name,row]of Object.entries(old.imports))need(row.body===current.imports[name].body,"whole original import declaration preserved "+name);
 for(const [name,row]of Object.entries(old.functions))if(name!=="step_impl")need(row.body===current.functions[name].body,"whole other Owner definition unchanged "+name);
 function blocks(raw){const r={},m=[...raw.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n/gm)];for(let i=0;i<m.length;i++)r[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length-4);return r;}
 const b=blocks(current.functions.step_impl.body),ob=blocks(old.functions.step_impl.body);
 for(const name of Object.keys(ob))if(name!=="attempt")need(b[name]===ob[name],"entire original step block preserved "+name);
 const has=(name,text,label)=>need(b[name].includes(text),label);
 has("retained_prepare",'call(rf57_retained_prepare_rq,rf57_retained_prepare_loan,rf57_retained_prepare_capacity) {"function":"retainedfreed57_v1_prepare"}',"prepare receives same request, trial loan and actual output capacity");
 has("retained_prepare","_ = loan.end(rf57_retained_prepare_loan)","prepare trial loan ends before result selection");
 has("retained_prepare","compare.eq(rf57_retained_prepare_completed,rf57_retained_prepare_one)","only completed1 selects transition");
 has("retained_prepare","compare.eq(rf57_retained_prepare_error,rf57_retained_prepare_zero)","selected transition also requires trial header error0");
 has("retained_prepare","bool.and(rf57_retained_prepare_selected,rf57_retained_prepare_clean)","selection and clean-error are both required");
 has("retained_decline","branch rf57_retained_decline_dclean execute(","clean decline enters exact original entry path");
 has("retained_decline",") refusal(","prepare error enters exact original retry/refusal path");
 has("retained_commit",'const() {"value":7}',"selected retained transition returns fixed known-freed error7");
 has("retained_commit","jump semantic_header(","selected transition enters same post-state-header gate");
 has("semantic_header",'call(semantic_loan) {"function":"state_header"}',"current imported state_header runs on complete prepared trial");
 has("semantic_header","branch semantic_clean semantic_commit(","only clean post-header state is committed");
 has("semantic_commit","_ = owner.drop(cold)","successful error-commit drops original only");
 has("semantic_commit","ret(cnext,semantic_error_result)","successful error-commit returns trial and public error");
 has("failed","_ = owner.drop(trialf)","failed preparation/header discards trial");
 has("failed","ret(originalf,resultf)","ordinary failure returns original Owner");
 has("retry","_ = owner.drop(trial11)","capacity retry discards attempted trial");
 has("retry","jump attempt(s11,o11,original11,ns11,np11,rw_retry)","capacity retry starts from original committed state");
 has("execute",'call(o8) {"function":"native_targeted_grad_error_clear_reply"}',"old marker cleared before original entry");
 has("execute",'call(s8,o8,semantic_size) {"function":"native_targeted_grad_commit_error"}',"old142 marker admission remains unchanged");
 const sh=main.state_header.body;
 need(sh.includes('{"function":"default_scalar_previous_state_header"}')&&sh.includes('{"function":"runtime_default_scalar_dtype_get"}')&&sh.includes('{"function":"runtime_default_scalar_dtype_valid"}'),"main default-scalar header has allthree original callees");
 need(sh.includes("branch good size(s) previous(inherited)")&&sh.includes("ret(error)"),"main inherited header failure retained");
 need(sh.includes("branch empty done(zero2) inspect(ss)"),"main empty-owner header branch retained");
 need(sh.includes("select(accepted,zero3,seven)"),"main default-scalar dtype refusal remains7");
 need(!equal(identity(sh),input.lock.complete_retained_closure.state_header),"main header body differs from old retained closure and cannot inherit old pin");
 const marker=main.native_targeted_grad_commit_error.body;
 for(const value of ["64","6","10","142","6072914162617762865","3688536413609874504"])need(marker.includes('{"value":'+value+'}'),"full existing142 marker discriminator "+value);
 need(marker.includes('{"function":"native_targeted_grad_error_single_request"}'),"old142 request checker remains explicit direct callee");
 need(!marker.includes('{"value":57}'),"old marker is not generalized to ordinary57");
 const en=main.entry.body;
 need(en.includes('{"function":"ua_frame_family"}')&&en.includes('{"function":"ua2019_entry"}'),"main entry preserves original family preflight and execution dispatch");
 need(en.includes('{"value":4088}')&&en.includes('{"value":512}')&&en.includes("select(v55,v51,v46)"),"main entry family selector restoration stays in original code");
 const ga=main.ranknshared3230_previous_gradient_assign.body;
 need(ga.includes("compare.gt(rank,four)")&&ga.includes("compare.ne(gradient,zero_value)")&&ga.includes('{"function":"ranknmmad3128_leaf"}'),"main old gradient assign remains high-rank nonzero leaf-only");
 need(ga.includes('{"function":"rankngrad3227_previous_gradient_assign"}'),"main old assignment fallback remains actual dependency");
 return{schema:"heptatorch.main-retained-owner-interface-peer.v1",status:"PASS_BOUNDED_SOURCE_INTERFACE_REVIEW_WITH_EXPLICIT_INSTALLATION_GAPS",checks:checks.length,complete_checks:checks,main:input.main.whole_main,Owner:identity(input.Owner),original_Owner:identity(original),matched_existing_imports:matched,missing_imports:missing,original_Owner_edits:3,other_Owner_definitions_preserved:9,current_state_header:identity(sh),old_state_header:input.lock.complete_retained_closure.state_header,required_main_integration:["install exact prepare ABI and bind full four-helper/current-callee closure","preserve current default-scalar state_header and prove its three callees over new retained states","retain original142 admission/clear marker and original entry family handling","separately adapt retained setter/getter/audit/assignment paths; unchanged19 import ABI does not prove those semantics"],open_bodies:["default_scalar_previous_state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid","native_targeted_grad_error_single_request","ua_frame_family","ua2019_entry"],scope:"Only complete20 extracted main functions and exact literal Owner interface. No whole-main parse, compiler, VM, native or Torch execution; no transfer of old retained qualification.",HIA_source_changed:false,Owner_changed:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
