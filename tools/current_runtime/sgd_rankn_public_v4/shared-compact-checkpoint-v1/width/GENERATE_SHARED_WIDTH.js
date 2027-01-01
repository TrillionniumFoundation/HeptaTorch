"use strict";
function buildSharedWidth(input,parserSource){
 const parse=eval(parserSource+"\nparse"),render=eval(parserSource+"\nrender");
 function need(v,m){if(!v)throw Error(m);}
 const suffixes=["layout","reorder","permutation","compare","operand_compare","byte_stride"],names={};
 for(const s of suffixes)names["r56_sgd_rankn_f32_cached_"+s+"_v4"]="r56_sgd_rankn_shared_cached_"+s+"_v4";
 const out={},relations=[],widthBlocks={};
 for(const suffix of suffixes){
  const left="r56_sgd_rankn_f32_cached_"+suffix+"_v4",right=left.replace("_f32_","_f64_"),a=input.functions[left],b=input.functions[right];
  need(a&&b,"two whole original bodies");let counterpart=b.replaceAll("_f64_cached_","_f32_cached_");
  if(suffix==="byte_stride"){
   need(counterpart.split('  eight:u64 = const() {"value":8}\n').length===2&&counterpart.split("int.mul.wrap(elements,eight)").length===2,"exact F64 multiplier");
   counterpart=counterpart.replace('  eight:u64 = const() {"value":8}\n','  four:u64 = const() {"value":4}\n').replace("int.mul.wrap(elements,eight)","int.mul.wrap(elements,four)");
  }
  need(counterpart===a,"whole F32/F64 equality after explicit names and width");
  const f=parse(a),needed=new Set(),edges=[];
  for(const block of f.blocks){
   if(block.ops.some(o=>o.opcode==="call"&&names[o.attrs.function])||suffix==="byte_stride"&&block.name==="stride")needed.add(block.name);
   const t=block.term;if(t.kind==="jump")edges.push([block.name,t.target]);if(t.kind==="branch")edges.push([block.name,t.yes.target],[block.name,t.no.target]);
  }
  let changed;do{changed=false;for(const [from,to]of edges)if(needed.has(to)&&!needed.has(from)){needed.add(from);changed=true;}}while(changed);
  need(needed.has(f.entry),"width reaches actual use");const widthName=b=>"shared_bytes_"+b;
  const originalNames=new Set(f.blocks.flatMap(b=>[...b.params.map(p=>p.name),...b.ops.map(o=>o.out)]));
  for(const bn of needed)need(!originalNames.has(widthName(bn)),"fresh width parameter");
  if(suffix==="permutation"){
   const ex=f.blocks.find(b=>b.name==="exchange"),cp=f.blocks.find(b=>b.name==="compare_pair");
   need(ex.params.length===16&&ex.params[12].name==="ex_first_at","original16 params");
   need(cp.term.kind==="branch"&&cp.term.yes.target==="exchange"&&cp.term.yes.args[12]==="first_at","original first_at edge");
   need(JSON.stringify(edges.filter(([,t])=>t==="exchange"))===JSON.stringify([["compare_pair","exchange"]]),"sole whole predecessor");
   ex.params.splice(12,1);cp.term.yes.args.splice(12,1);
   ex.ops.unshift(
    {out:"exchange_address_word_bytes",type:"u64",opcode:"const",args:[],attrs:{value:"8"}},
    {out:"exchange_recomputed_delta",type:"u64",opcode:"int.mul.wrap",args:["ex_previous","exchange_address_word_bytes"],attrs:{}},
    {out:"ex_first_at",type:"u64",opcode:"int.add.wrap",args:["ex_perm","exchange_recomputed_delta"],attrs:{}});
  }
  for(const b of f.blocks){
   if(needed.has(b.name))b.params.push({name:widthName(b.name),type:"u64"});
   for(const o of b.ops)if(o.opcode==="call"&&names[o.attrs.function]){need(needed.has(b.name),"width at call");o.attrs={function:names[o.attrs.function]};o.args.push(widthName(b.name));}
   const edge=e=>{if(needed.has(e.target)){need(needed.has(b.name),"width on edge");e.args.push(widthName(b.name));}};
   if(b.term.kind==="jump")edge(b.term);else if(b.term.kind==="branch"){edge(b.term.yes);edge(b.term.no);}
  }
  if(suffix==="byte_stride"){
   const b=f.blocks.find(b=>b.name==="stride"),i=b.ops.findIndex(o=>o.out==="four");
   need(i>=0&&b.ops[i].opcode==="const"&&b.ops[i].attrs.value==="4","F32 original multiplier");
   b.ops.splice(i,1);const mul=b.ops.find(o=>o.out==="bytes");need(mul.opcode==="int.mul.wrap"&&mul.args[1]==="four","whole width operand");mul.args[1]=widthName("stride");
  }
  f.name=names[left];f.params=f.blocks.find(b=>b.name===f.entry).params.map(x=>({...x}));
  need(f.params.length<=16&&f.blocks.every(b=>b.params.length<=16),"original16 cap");
  const text=render(f);need(render(parse(text))===text,"complete round trip");
  out[f.name]=text;widthBlocks[f.name]=[...needed];
  relations.push({suffix,original32:left,original64:right,shared:f.name,full_original32:a,full_original64:b,full_shared:text,widths:[4,8],width_parameter_blocks:[...needed],exchange_reconstruction:suffix==="permutation"?{removed_parameter:"ex_first_at",index:12,incoming_block:"compare_pair",expression:"u64.add.wrap(ex_perm,u64.mul.wrap(ex_previous,8))"}:null});
 }
 const callers={};
 for(const [name,raw]of Object.entries(input.callers)){
  const f=parse(raw);let count=0;
  for(const b of f.blocks)for(let i=0;i<b.ops.length;i++){
   const o=b.ops[i];if(o.opcode!=="call")continue;const original=o.attrs.function,old=original.replace("_f64_cached_","_f32_cached_");if(!names[old])continue;
   const width=original.includes("_f64_cached_")?"8":"4",v="shared_call_width_"+count++;need(!raw.includes(v),"fresh caller width");
   b.ops.splice(i,0,{out:v,type:"u64",opcode:"const",args:[],attrs:{value:width}});i++;o.attrs={function:names[old]};o.args.push(v);
  }
  need(count===2,"both exact width call sites");callers[name]=render(f);need(render(parse(callers[name]))===callers[name],"whole caller round trip");
 }
 return{schema:"heptatorch.sgd.shared_cache_explicit_width_candidate.v1",functions:out,callers,relations,widthBlocks,removed_private_names:Object.keys(input.functions),new_private_names:Object.keys(out),scope:{public_wire_versions_unchanged:[1,2,3,4],preSGD_4483_names_not_removed:true,private_exports_arbitrary_width_not_qualified:true,original_profiles_preserved:true,source_proof_pending:true,native_executed:false}};
}
