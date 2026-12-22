"use strict";

function parseFinite(raw){
 const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);
 if(!h||!raw.endsWith("\nend\n"))throw Error("complete finite function");
 const typed=s=>s?s.split(",").map(x=>x.split(":")[0]):[];
 const ms=[...raw.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)\n/gm)],blocks={};
 for(let i=0;i<ms.length;i++){const m=ms[i],end=i+1<ms.length?ms[i+1].index:raw.length-4;blocks[m[1]]={args:typed(m[2]),raw:raw.slice(m.index,end),lines:raw.slice(m.index+m[0].length,end).split("\n").filter(Boolean)};}
 return{name:h[1],entry:h[5],args:typed(h[2]),blocks};
}
function executeFinite(main,context,fixture,entryName,entryArgs){
 const state={error:BigInt(fixture.initial_error||0),calls:[],blocks:[],steps:0};
 const funcs={...context,[main.name]:main},node=101n,memory=fixture.memory||null;
 function primitive(target,args){
  const oldError=state.error;let result;
  if(target==="main3884calls_getw_20"){if(args[1]!==0n)throw Error("resolver error offset");result=state.error;}
  else if(target==="getw"){const a=String(args[1]);if(!memory||!Object.prototype.hasOwnProperty.call(memory,a))throw Error("unbound memory "+a);result=BigInt(memory[a]);}
  else if(target==="dptr"){if(args[1]!==node)throw Error("bound node");result=4096n;}
  else if(target==="public_node"||target==="public_optional"){
   if(state.error!==0n)result=0n;
   else if(target==="public_optional"&&args[1]===0n)result=0n;
   else if(fixture.public_valid===false){state.error=1n;result=0n;}
   else result=node;
  }
  else if(target==="tensor_dtype")result=BigInt(fixture.dtype);
  else if(target==="f64ad_node_valid")result=BigInt(fixture.sum_valid===false?0:1);
  else if(target==="mse_f64_v1_operand_valid")result=BigInt(fixture.mse_valid===false?0:1);
  else if(target==="f64permview_source_v1")result=BigInt(fixture.view_valid===false?0:1);
  else if(target==="terror"){if(state.error===0n)state.error=args[1];result=0n;}
  else throw Error("undeclared boundary "+target);
  state.calls.push({callee:target,arguments:args.map(String),result:String(result),error_before:String(oldError),error_after:String(state.error)});
  return result;
 }
 function invoke(n,args){
  const f=funcs[n];if(!f)return primitive(n,args);
  let current=f.entry,values=args;
  for(;;){
   if(++state.steps>4096)throw Error("finite step bound");
   const b=f.blocks[current];if(!b||b.args.length!==values.length)throw Error("complete edge");
   const env=Object.fromEntries(b.args.map((n,i)=>[n,values[i]]));
   const get=n=>{if(!Object.prototype.hasOwnProperty.call(env,n))throw Error("unbound "+n);return env[n];};
   const av=s=>s?s.split(",").map(get):[];
   state.blocks.push(n+"/"+current);let next=null;
   for(const line of b.lines){
    if(++state.steps>4096)throw Error("finite instruction bound");
    let m;
    if((m=/^  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){next=[m[1],av(m[2])];break;}
    if((m=/^  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){next=get(m[1])?[m[2],av(m[3])]:[m[4],av(m[5])];break;}
    if((m=/^  ret\(([^)]*)\)$/.exec(line)))return get(m[1]);
    m=/^  ([A-Za-z_][A-Za-z_0-9]*):(u64|bool) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
    if(!m)throw Error("unsupported actual instruction "+line);
    const op=m[3],a=av(m[4]);let v;
    if(op==="const"){const z=/^\{"value":([0-9]+)\}$/.exec(m[5]||"");if(!z)throw Error("lexical u64");v=BigInt(z[1]);}
    else if(op==="call")v=invoke(JSON.parse(m[5]).function,a);
    else if(op==="compare.eq")v=a[0]===a[1];else if(op==="compare.ne")v=a[0]!==a[1];
    else if(op==="compare.gt")v=a[0]>a[1];else if(op==="compare.ge")v=a[0]>=a[1];
    else if(op==="compare.lt")v=a[0]<a[1];else if(op==="compare.le")v=a[0]<=a[1];
    else if(op==="bool.and")v=a[0]&&a[1];else if(op==="bool.or")v=a[0]||a[1];else if(op==="bool.not")v=!a[0];
    else if(op==="bit.and")v=a[0]&a[1];else if(op==="bit.or")v=a[0]|a[1];
    else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("checked shift");v=BigInt.asUintN(64,a[0]<<a[1]);}
    else if(op==="int.add.wrap")v=BigInt.asUintN(64,a[0]+a[1]);
    else if(op==="int.sub.wrap")v=BigInt.asUintN(64,a[0]-a[1]);
    else if(op==="int.mul.wrap")v=BigInt.asUintN(64,a[0]*a[1]);
    else if(op==="int.div.checked"){if(a[1]===0n)throw Error("checked divide");v=a[0]/a[1];}
    else if(op==="select")v=a[0]?a[1]:a[2];
    else throw Error("unsupported finite operation "+op);
    env[m[1]]=v;
   }
   if(!next)throw Error("missing terminator");current=next[0];values=next[1];
  }
 }
 const result=invoke(entryName||main.name,entryArgs||[0n,BigInt(fixture.opcode),BigInt(fixture.position),701n]);
 return{result:String(result),error:String(state.error),complete_primitive_calls:state.calls,complete_executed_blocks:state.blocks,instructions:state.steps};
}

function createForwardAdmissionFiniteReview(U,SSA){
 function run(componentRaw,contextRaw){
  const C=JSON.parse(componentRaw),X=JSON.parse(contextRaw),checks=[],models=[];
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,models};throw e;}}
  function bind(raw,pin,label){const got=U.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(got[k]===pin[k],label+" "+k);}
  need(C.replacements.length===1&&C.additions.length===0&&C.moves.length===0,"one complete replacement and no function additions or moves");
  const R=C.replacements[0],name="unifiedhalf2876_previous_command_argument";need(R.name===name,"exact actual argument consumer");
  bind(R.before,R.before_identity,"complete before");bind(R.after,R.after_identity,"complete after");
  need(R.edits.length===1,"one exact edit");
  function once(s,a,b){const p=s.indexOf(a);need(p>=0&&s.indexOf(a,p+a.length)<0,"unique full literal edit");return s.slice(0,p)+b+s.slice(p+a.length);}
  const e=R.edits[0];need(once(R.before,e.before,e.after)===R.after,"whole forward equality");need(once(R.after,e.after,e.before)===R.before,"whole inverse equality");
  need(R.before.split("\n")[0]===R.after.split("\n")[0],"complete function header unchanged");
  need(JSON.stringify(R.before_ABI)===JSON.stringify(R.after_ABI),"parsed ABI unchanged");
  need(R.before_range[1]-R.before_range[0]===R.before_identity.bytes,"whole actual range");
  const F={};for(const r of X.functions){need(!F[r.name],"unique source function "+r.name);bind(r.complete_body,r.identity,r.name);need(r.range[1]-r.range[0]===r.identity.bytes,r.name+" complete range");F[r.name]=r.complete_body;}
  need(F.scalar_previous_command_argument!==undefined,"complete original public-handle resolver");
  need(F.mse_f64_v1_make.includes('"function":"mse_f64_v1_operand_valid"'),"actual MSE maker requires the same complete operand predicate");
  need(F.view.includes('"function":"f64permview_source_v1"'),"actual fixed view requires the same source predicate");
  need(F.retainedfreed57_v1_request.includes('rf_header_ordinary_backward:u64 = const() {"value":57}'),"Owner semantic-error7 selector still only backward57");
  const H=Object.fromEntries(C.complete_direct_provider_bindings.map(x=>[x.name,x.ABI]));
  need(H.f64permview_source_v1&&H.mse_f64_v1_operand_valid,"both provider ABIs");
  need(C.required_new_external_declarations.length===1&&C.required_new_external_declarations[0].name==="f64permview_source_v1","exact one new external declaration");
  need(C.required_new_external_declarations[0].provider_unit==="main_callforward_3908_v1_41"&&R.unit_name==="main_callforward_3908_v1_49","earlier provider unit");
  const before=parseFinite(R.before),after=parseFinite(R.after);
  for(const n of Object.keys(before.blocks)){if(n!=="b7")need(before.blocks[n].raw===after.blocks[n].raw,"entire original block unchanged "+n);}
  need(JSON.stringify(Object.keys(after.blocks).filter(n=>!before.blocks[n]))===JSON.stringify(["mseview_forward_select","mseview_forward_kind","mseview_mse_validate","mseview_view_validate"]),"only four new blocks");
  for(const literal of ["1654574268384","5317427260","335577092"])need(R.before.split(literal).length===2&&R.after.split(literal).length===2,"unchanged operand-position mask "+literal);
  const ssa=SSA.run({[name]:R.after},H);
  const context=Object.fromEntries(["scalar_previous_command_argument","is_dense","is_contiguous","u1555_rankn_geometry_count"].map(n=>[n,parseFinite(F[n])]));
  const cases=[];function add(n,f,expectation){cases.push({name:n,scope:"EXPLICIT_NON_NATIVE_DISPATCH_MODEL",dtype:4,opcode:16,position:1,...f,expectation});}
  for(const [op,pos]of [[16,1],[16,2],[17,1]]){
   add("new-valid-"+op+"-"+pos,{opcode:op,position:pos},"new");
   add("same-predicate-refusal-"+op+"-"+pos,{opcode:op,position:pos,mse_valid:false,view_valid:false},"same");
   add("original-public-refusal-"+op+"-"+pos,{opcode:op,position:pos,public_valid:false},"same");
   add("original-prior-error-"+op+"-"+pos,{opcode:op,position:pos,initial_error:6},"same");
  }
  for(const dtype of [0,1,2,3,5,6])for(const [op,pos]of [[16,1],[16,2],[17,1]])add("unchanged-dtype-"+dtype+"-"+op+"-"+pos,{dtype,opcode:op,position:pos},"same");
  for(const [op,pos]of [[16,3],[17,2],[17,3],[2,2],[3,2],[4,2],[8,1],[9,1],[12,1],[13,1],[18,1],[19,1],[32,1],[64,1],[60121,1]])add("unchanged-op-position-"+op+"-"+pos,{opcode:op,position:pos},"same");
  add("unchanged-sum-refusal",{opcode:4,position:2,sum_valid:false},"same");
  for(const f of cases){
   const a=executeFinite(before,context,f),b=executeFinite(after,context,f);
   if(f.expectation==="new"){
    need(a.error==="7"&&a.result==="0",f.name+" original error7");
    need(b.error==="0"&&b.result==="101",f.name+" validated operand admitted");
    const target=f.opcode===16?"mse_f64_v1_operand_valid":"f64permview_source_v1";
    need(b.complete_primitive_calls.filter(x=>x.callee===target).length===1,f.name+" exact existing predicate once");
   }else{
    need(a.error===b.error&&a.result===b.result,f.name+" original result/status preserved");
    const selected=f.dtype===4&&(f.opcode===16||f.opcode===17)&&f.public_valid!==false&&!f.initial_error&&f.position<=(f.opcode===16?2:1);
    const stripped=b.complete_primitive_calls.filter(x=>x.callee!=="mse_f64_v1_operand_valid"&&x.callee!=="f64permview_source_v1");
    need(JSON.stringify(a.complete_primitive_calls)===JSON.stringify(selected?stripped:b.complete_primitive_calls),f.name+" all original primitive effects preserved");
   }
   models.push({fixture:f,before:a,after:b});
  }
  for(const n of ["is_dense","is_contiguous"]){
   const memory={"4096":"1","4104":"0","4192":"0","4224":"1"};
   const r=executeFinite(after,context,{memory},n,[0n,101n]);need(r.result==="1"&&r.error==="0","actual "+n+" explicit empty success");
   models.push({fixture:{name:"empty-"+n,scope:"EXPLICIT_NON_NATIVE_MEMORY_CONTROL"},result:r});
  }
  const g=executeFinite(after,context,{memory:{"10000":"0","10008":"1"}},"u1555_rankn_geometry_count",[0n,1n,10000n,10008n,0n,0n]);
  need(g.result==="1"&&g.error==="0","actual empty geometry count plus one");models.push({fixture:{name:"empty-geometry",scope:"EXPLICIT_NON_NATIVE_MEMORY_CONTROL"},result:g});
  return{schema:"heptatorch.f64-forward-admission.complete-finite-review.v1",status:"PASS_FINITE_SOURCE_AND_EXPLICIT_NON_NATIVE_CONTROLS",component:U.identity(componentRaw),context:U.identity(contextRaw),source_checks:checks.length,complete_source_checks:checks,complete_SSA:ssa,non_native_cases:models.length,complete_non_native_controls:models,boundary_calls_not_native_executed:["public_node","public_optional","tensor_dtype","f64ad_node_valid","mse_f64_v1_operand_valid","f64permview_source_v1"],actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_graph_not_reexecuted:true,prior_native_qualification_transferred:false};
 }
 return{run};
}
