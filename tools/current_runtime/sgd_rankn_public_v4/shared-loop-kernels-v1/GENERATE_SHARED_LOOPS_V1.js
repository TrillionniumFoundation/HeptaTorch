"use strict";
function assert(v,m){if(!v)throw Error(m);}
function parse(text){
 assert(typeof text==="string"&&text.endsWith("\n"),"complete LF body");
 const ls=text.split("\n"),head=ls.shift();
 const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(head);
 assert(h,"complete function header");
 const params=s=>s?s.split(",").map(x=>{const m=/^(\w+):(readbuf|mutbuf|u64|usize|u8|bool)$/.exec(x);assert(m,"typed parameter "+x);return{name:m[1],type:m[2]};}):[];
 const f={name:h[1],params:params(h[2]),returns:h[3].split(",").filter(Boolean),effects:h[4],entry:h[5],blocks:[],text};
 let b=null,ended=false;
 for(const l of ls){
  if(l==="end"){assert(b&&!ended,"end body");ended=true;continue;}
  if(l===""){assert(ended,"no blank inside function");continue;}
  assert(!ended,"no text after end");
  const bm=/^block (\w+)\(([^)]*)\)$/.exec(l);
  if(bm){b={name:bm[1],params:params(bm[2]),ops:[],term:null};assert(!f.blocks.some(x=>x.name===b.name),"unique block");f.blocks.push(b);continue;}
  assert(b&&!b.term,"line before block or after terminator");
  const om=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(l);
  if(om){let attrs=om[5]?JSON.parse(om[5]):{};if(om[3]==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(om[5]||"");assert(c,"exact decimal constant token");attrs={value:c[1]};}b.ops.push({out:om[1],type:om[2],opcode:om[3],args:om[4]?om[4].split(","):[],attrs});continue;}
  let tm=/^  ret\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"ret",args:tm[1]?tm[1].split(","):[]};continue;}
  tm=/^  jump (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"jump",target:tm[1],args:tm[2]?tm[2].split(","):[]};continue;}
  tm=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"branch",cond:tm[1],yes:{target:tm[2],args:tm[3]?tm[3].split(","):[]},no:{target:tm[4],args:tm[5]?tm[5].split(","):[]}};continue;}
  throw Error("unsupported full line: "+l);
 }
 assert(ended&&f.blocks.length&&f.blocks.every(x=>x.term),"complete CFG");
 const e=f.blocks.find(x=>x.name===f.entry);assert(e&&JSON.stringify(e.params)===JSON.stringify(f.params),"header-entry exact tuple");
 return f;
}
function render(f){
 const pp=a=>a.map(x=>x.name+":"+x.type).join(",");
 let s="fn "+f.name+"("+pp(f.params)+") -> ("+f.returns.join(",")+") effects("+f.effects+") entry("+f.entry+")\n";
 for(const b of f.blocks){
  s+="block "+b.name+"("+pp(b.params)+")\n";
  for(const o of b.ops)s+="  "+o.out+":"+o.type+" = "+o.opcode+"("+o.args.join(",")+")"+(Object.keys(o.attrs).length?" "+(o.opcode==="const"?'{"value":'+String(o.attrs.value)+'}':JSON.stringify(o.attrs)):"")+"\n";
  const t=b.term,edge=e=>e.target+"("+e.args.join(",")+")";
  if(t.kind==="ret")s+="  ret("+t.args.join(",")+")\n";
  else if(t.kind==="jump")s+="  jump "+edge(t)+"\n";
  else s+="  branch "+t.cond+" "+edge(t.yes)+" "+edge(t.no)+"\n";
 }
 return s+"end\n";
}

function generateSharedLoops(input){
 const copy=x=>JSON.parse(JSON.stringify(x)),defs=Object.fromEntries(Object.entries(input.functions).map(([n,t])=>[n,parse(t)]));
 const spec=[
 ["fill","r43_sgd_fill_v2","r56_sgd_rankn_fill_v4","r56_sgd_shared_call_3_v1"],
 ["scale","r43_sgd_scale_tensor_v2","r56_sgd_rankn_scale_tensor_v4","r56_sgd_shared_call_4_v1"],
 ["add","r43_sgd_add_tensor_v2","r56_sgd_rankn_add_tensor_v4","r56_sgd_shared_call_5_v1"],
 ["add_new","r43_sgd_add_new_v2","r56_sgd_rankn_add_new_v4","r56_sgd_shared_call_6_v1"]];
 const accessors=[
 ["r56_sgd_rankn_cached_get_v4","r56_sgd_shared_mode_get_v1",[0,1,2]],
 ["r56_sgd_rankn_cached_store_v4","r56_sgd_shared_mode_store_v1",[0,1,2,3,4]],
 ["r56_sgd_rankn_overlap_v4","r56_sgd_shared_mode_overlap_v1",[0,1,2]]];
 const generated={},relations=[],replacements={},removed=[];
 const constOp=(out,value)=>({out,type:"u64",opcode:"const",args:[],attrs:{value:String(value)}});
 for(const [oldName,newName,legacyArgs]of accessors){
  const f=copy(defs[oldName]);assert(f&&f.blocks.find(b=>b.name==="old"),"original accessor old branch");
  const ps=f.params.map((p,i)=>({name:"mode_arg"+i,type:p.type}));ps.push({name:"mode_value",type:"u64"});
  const gate={name:"mode_select",params:ps,ops:[constOp("mode_four",4),{out:"mode_is_v4",type:"bool",opcode:"compare.eq",args:["mode_value","mode_four"],attrs:{}}],term:{kind:"branch",cond:"mode_is_v4",yes:{target:f.entry,args:ps.slice(0,-1).map(p=>p.name)},no:{target:"old",args:legacyArgs.map(i=>ps[i].name)}}};
  f.name=newName;f.entry=gate.name;f.params=copy(ps);f.blocks.unshift(gate);
  generated[newName]=render(f);removed.push(oldName);
  relations.push({kind:"mode_first_accessor",before:input.functions[oldName],after:generated[newName],old_name:oldName,new_name:newName,mode4_original_entry:defs[oldName].entry,legacy_original_block:"old",legacy_arguments:legacyArgs});
 }
 const accessorMap=Object.fromEntries(accessors.map(x=>[x[0],x[1]]));
 for(const [kind,oldName,newName,dispatch]of spec){
  const old=defs[oldName],modern=defs[newName];assert(old&&modern,"original loop pair");
  assert(JSON.stringify(old.params.map(p=>p.type))===JSON.stringify(modern.params.map(p=>p.type)),"loop ABI pair");
  const core=copy(modern);core.name="r56_sgd_shared_"+kind+"_loop_v1";
  for(const b of core.blocks)b.params.push({name:b.name+"_shared_mode",type:"u64"});
  core.params=copy(core.blocks.find(b=>b.name===core.entry).params);
  for(const b of core.blocks){
   const mode=b.name+"_shared_mode";
   for(const op of b.ops)if(op.opcode==="call"&&accessorMap[op.attrs.function]){op.attrs.function=accessorMap[op.attrs.function];op.args.push(mode);}
   const edge=e=>e.args.push(mode);if(b.term.kind==="jump")edge(b.term);else if(b.term.kind==="branch"){edge(b.term.yes);edge(b.term.no);}
  }
  const split=[];
  for(const b of core.blocks){
   const index=b.ops.findIndex(op=>op.opcode==="call"&&op.attrs.function==="r56_sgd_rankn_active_rank_v4");
   if(index<0)continue;
   const snapshots=b.ops.slice(index);assert(snapshots.length>=1&&snapshots.length<=3&&snapshots.every(op=>op.opcode==="call"&&op.attrs.function==="r56_sgd_rankn_active_rank_v4"),"exact snapshot suffix");
   assert(b.term.kind==="jump"&&b.term.target==="loop","snapshot then original loop");
   const saved=copy(b.term),outputs=new Set(snapshots.map(op=>op.out));
   const values=saved.args.filter(n=>!outputs.has(n));assert(new Set(values).size===values.length,"unique carried base state");
   const types=Object.fromEntries([...b.params.map(p=>[p.name,p.type]),...b.ops.map(op=>[op.out,op.type])]);
   const makeBlock=(suffix,isModern)=>{
    const name=b.name+"_"+suffix,ps=values.map((v,i)=>({name:name+"_a"+i,type:types[v]})),mapping=Object.fromEntries(values.map((v,i)=>[v,ps[i].name]));
    const ops=[];
    if(isModern)for(const [i,op]of snapshots.entries()){const c=copy(op);c.out=name+"_v"+i;c.args=c.args.map(a=>{assert(mapping[a],"snapshot carried input");return mapping[a];});mapping[op.out]=c.out;ops.push(c);}
    else{ops.push(constOp(name+"_zero",0));for(const op of snapshots)mapping[op.out]=name+"_zero";}
    return{name,params:ps,ops,term:{kind:"jump",target:saved.target,args:saved.args.map(a=>{assert(mapping[a],"full post-snapshot argument");return mapping[a];})}};
   };
   const cached=makeBlock("snapshot",true),legacy=makeBlock("legacy",false);
   b.ops=b.ops.slice(0,index);b.ops.push(constOp(b.name+"_mode_four",4),{out:b.name+"_use_cache",type:"bool",opcode:"compare.eq",args:[b.name+"_shared_mode",b.name+"_mode_four"],attrs:{}});
   b.term={kind:"branch",cond:b.name+"_use_cache",yes:{target:cached.name,args:values},no:{target:legacy.name,args:values}};
   split.push(cached,legacy);
  }
  assert(split.length===2,"one exact snapshot selection per loop");
  core.blocks.push(...split);generated[core.name]=render(core);replacements[dispatch]=core.name;removed.push(dispatch);
  for(const [name,mode]of[[oldName,2],[newName,4]]){
   const f=copy(defs[name]),ps=copy(f.params),block={name:f.entry,params:ps,ops:[constOp("shared_loop_mode",mode),{out:"shared_loop_result",type:"u64",opcode:"call",args:[...ps.map(p=>p.name),"shared_loop_mode"],attrs:{function:core.name}}],term:{kind:"ret",args:["shared_loop_result"]}};
   f.blocks=[block];generated[name]=render(f);
  }
  relations.push({kind:"complete_loop_pair",legacy:input.functions[oldName],modern:input.functions[newName],core:generated[core.name],legacy_wrapper:generated[oldName],modern_wrapper:generated[newName],kind_name:kind,original_dispatch:input.functions[dispatch],replaced_dispatch:dispatch,new_core:core.name});
 }
 const step=copy(defs.r56_sgd_shared_step_v1);let changed=0;
 for(const b of step.blocks)for(const op of b.ops)if(op.opcode==="call"&&replacements[op.attrs.function]){op.attrs.function=replacements[op.attrs.function];changed++;}
 assert(changed===6,"all six old loop dispatch calls");
 generated[step.name]=render(step);
 relations.push({kind:"complete_shared_step_replacements",before:input.functions[step.name],after:generated[step.name],callee_mapping:replacements,calls:changed});
 return{schema:"heptatorch.sgd_shared_loops_generated.v1",functions:generated,removed_functions:removed,relations,scope:{mode_first_legacy_access_has_no_added_descriptor_reads:true,new_generic_modes_not_qualified:true,native_executed:false,Owner_qualified:false}};
}
