function constructFloat32OwnerRepair(I,B,H){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const identity=raw=>H.identity(raw);
 const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function read(p){need(p&&typeof p.path==="string"&&p.path.length>0,"complete physical pin");const raw=B[p.blob_sha];need(typeof raw==="string","whole input "+p.path);need(same(identity(raw),p),"whole identity "+p.path);return raw;}
 function parse(raw){
  const exports=raw.match(/^exports\(([^)]*)\)$/m);need(exports,"exports");
  const params=s=>s?s.split(",").map(x=>{const a=x.split(":");need(a.length===2&&a[0]&&a[1],"typed parameter");return {name:a[0],type:a[1]};}):[];
  const re=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([^)]*)\))$/gm;
  const starts=[...raw.matchAll(re)],signatures={},definitions={},blocks={};
  for(let k=0;k<starts.length;k++){
   const x=starts[k],n=x[1],text=raw.slice(x.index,starts[k+1]?.index??raw.length);need(!signatures[n],"unique function");
   signatures[n]={args:params(x[2]),returns:x[3]?x[3].split(","):[],effects:x[4].split(","),external:x[5]==="external()",entry:x[6]||null};
   if(signatures[n].external)continue;
   need(text.endsWith("end\n"),"complete definition "+n);definitions[n]=text;blocks[n]={};
   const bb=[...text.matchAll(/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/gm)];
   for(let j=0;j<bb.length;j++){const y=bb[j];need(!blocks[n][y[1]],"unique block");blocks[n][y[1]]={params:params(y[2]),body:text.slice(y.index+y[0].length+1,bb[j+1]?.index??text.length-4)};}
   need(blocks[n][signatures[n].entry],"entry exists");
  }
  return {signatures,definitions,blocks,exports:exports[1]?exports[1].split(","):[]};
 }
 function auditOwners(p){
  const out={functions:0,blocks:0,instructions:0,calls:0,edges:0,SSA_values:0,new_block_parameters:0,new_conservative_argument_slots:0,loans:0};
  for(const [fn,cfg]of Object.entries(p.blocks)){out.functions++;
   for(const [bn,block]of Object.entries(cfg)){
    out.blocks++;const env=new Map(block.params.map(x=>[x.name,x.type])),loans=new Map();let terminal=false;
    need(block.params.length<=I.limits.maximum_block_parameters,"block bound");
    if(bn.startsWith("readonly_query_")){out.new_block_parameters=Math.max(out.new_block_parameters,block.params.length);out.new_conservative_argument_slots=Math.max(out.new_conservative_argument_slots,block.params.reduce((s,x)=>s+(["buffer","readbuf","mutbuf"].includes(x.type)?3:1),0));}
    const atypes=s=>s?s.split(",").map(x=>{need(env.has(x),"defined "+fn+"/"+bn+"/"+x);return env.get(x);}):[];
    const edge=(target,args)=>{need(cfg[target],"target "+target);need(JSON.stringify(atypes(args))===JSON.stringify(cfg[target].params.map(x=>x.type)),"edge ABI");out.edges++;};
    for(const line of block.body.split("\n").filter(Boolean)){
     need(!terminal,"no statement after terminal");
     let m=line.match(/^  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/);
     if(m){need(env.get(m[1])==="bool","branch bool");edge(m[2],m[3]);edge(m[4],m[5]);terminal=true;continue;}
     m=line.match(/^  jump ([A-Za-z0-9_]+)\(([^)]*)\)$/);if(m){edge(m[1],m[2]);terminal=true;continue;}
     m=line.match(/^  ret\(([^)]*)\)$/);if(m){need(JSON.stringify(atypes(m[1]))===JSON.stringify(p.signatures[fn].returns),"return ABI");terminal=true;continue;}
     m=line.match(/^  (.*?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/);need(m,"instruction "+line);out.instructions++;
     const lhs=m[1]==="_"?[]:m[1].split(",").map(x=>{const [name,type]=x.split(":");need(name&&type&&!env.has(name),"SSA definition");return {name,type};});
     const args=m[3]?m[3].split(","):[],types=atypes(m[3]),op=m[2];
     if(op==="call"){const target=p.signatures[JSON.parse(m[4]).function];need(target,"declared call");need(JSON.stringify(types)===JSON.stringify(target.args.map(x=>x.type)),"call arguments");need(JSON.stringify(lhs.map(x=>x.type))===JSON.stringify(target.returns),"call result");out.calls++;}
     else if(op==="borrow.mut"||op==="borrow.read"){need(types.length===1&&types[0]==="buffer"&&lhs.length===1&&lhs[0].type===(op==="borrow.mut"?"mutbuf":"readbuf"),"borrow ABI");loans.set(lhs[0].name,args[0]);out.loans++;}
     else if(op==="loan.end"){need(lhs.length===0&&args.length===1&&loans.has(args[0]),"paired loan end");loans.delete(args[0]);}
     else if(op==="owner.drop"){need(types.length===1&&types[0]==="buffer"&&lhs.length===0&&!Array.from(loans.values()).includes(args[0]),"drop owned without loans");}
     else if(op==="buffer.load"){need(types.length===2&&["readbuf","mutbuf"].includes(types[0])&&types[1]==="usize"&&lhs.length===1&&lhs[0].type==="u8","buffer load ABI");}
     else if(op==="buffer.len"){need(types.length===1&&["buffer","readbuf","mutbuf"].includes(types[0])&&lhs[0]?.type==="usize","buffer length ABI");}
     else if(op==="buffer.try_new"){need(types.length===1&&types[0]==="usize"&&JSON.stringify(lhs.map(x=>x.type))==='["buffer","bool"]',"allocation ABI");}
     else if(op.startsWith("compare.")){need(types.length===2&&types[0]===types[1]&&lhs.length===1&&lhs[0].type==="bool","compare ABI");}
     else if(op.startsWith("bool.")){need(types.every(x=>x==="bool")&&lhs.length===1&&lhs[0].type==="bool","boolean ABI");}
     else if(op==="select"){need(types.length===3&&types[0]==="bool"&&types[1]===types[2]&&lhs[0]?.type===types[1],"select ABI");}
     else if(op==="const"){need(types.length===0&&lhs.length===1,"constant ABI");}
     else if(op==="int.cast"){need(types.length===1&&lhs.length===1,"cast ABI");}
     else if(op.startsWith("int.")||op.startsWith("bit.")){need(types.length===2&&types[0]===types[1]&&lhs.length===1&&lhs[0].type===types[0],"integer ABI");}
     else throw Error("unhandled owner operation "+op);
     lhs.forEach(x=>env.set(x.name,x.type));out.SSA_values+=lhs.length;
    }
    need(terminal&&loans.size===0,"terminated block with closed local loans");
   }
  }
  return out;
 }
 const original=read(I.parent_owner),expected=read(I.candidate_owner),oldU=JSON.parse(read(I.parent_complete_unit_inputs));
 let candidate=original;
 for(const e of I.ordered_literal_edits){const at=e.offset_in_current_before_bytes;need(candidate.slice(at,at+e.before.length)===e.before,"literal forward "+e.role);need(candidate.indexOf(e.before)===at&&candidate.indexOf(e.before,at+1)<0,"unique literal");candidate=candidate.slice(0,at)+e.after+candidate.slice(at+e.before.length);}
 need(candidate===expected,"whole forward endpoint");
 let restored=candidate;
 for(const e of I.ordered_literal_edits.slice().reverse()){const at=e.offset_in_current_after_bytes;need(restored.slice(at,at+e.after.length)===e.after,"literal inverse "+e.role);restored=restored.slice(0,at)+e.before+restored.slice(at+e.after.length);}
 need(restored===original,"whole inverse endpoint");
 const oldOwner=parse(original),newOwner=parse(candidate),parsed={},raws={},providers={},nodes={},resources=[];
 let unchanged=0,totalBytes=0;
 need(oldU.complete_units.length===64,"whole64 population");
 for(const row of oldU.complete_units){
  const old=read(row.candidate),raw=row.name==="owners"?candidate:old;
  if(old===raw)unchanged++;totalBytes+=raw.length;raws[row.name]=raw;parsed[row.name]=parse(raw);
  const p=parsed[row.name];need(Object.keys(p.signatures).length<=I.limits.maximum_unit_signatures,"unit signature bound");
  const rr={unit:row.name,signatures:Object.keys(p.signatures).length,definitions:Object.keys(p.definitions).length,exports:p.exports.length,maximum_blocks:0,maximum_instructions:0,maximum_block_parameters:0};
  for(const [fn,cfg]of Object.entries(p.blocks)){
   const cc=Object.values(cfg),instructions=cc.reduce((s,b)=>s+b.body.split("\n").filter(Boolean).length,0);
   rr.maximum_blocks=Math.max(rr.maximum_blocks,cc.length);rr.maximum_instructions=Math.max(rr.maximum_instructions,instructions);rr.maximum_block_parameters=Math.max(rr.maximum_block_parameters,...cc.map(b=>b.params.length));
   need(cc.length<=I.limits.maximum_function_blocks&&instructions<=I.limits.maximum_function_instructions&&cc.every(b=>b.params.length<=I.limits.maximum_block_parameters),"unchanged source resource limits");
  }
  if(row.name.startsWith("main_callforward_"))need(JSON.stringify([...p.exports].sort())===JSON.stringify(Object.keys(p.definitions).sort()),"all core definitions exported");
  for(const name of p.exports){need(p.definitions[name]&&!providers[name],"unique defined export");providers[name]={unit:row.name,signature:p.signatures[name]};}
  resources.push(rr);
 }
 need(unchanged===63,"only owners changed");
 const signature=s=>JSON.stringify([s.args.map(x=>x.type),s.returns,s.effects]);
 const counts={units:64,definitions:0,exports:Object.keys(providers).length,signatures:0,calls:0,external_declarations:0,external_calls:0,complete_source_bytes:totalBytes,unchanged_units:unchanged};
 for(const [unit,p]of Object.entries(parsed)){
  counts.definitions+=Object.keys(p.definitions).length;counts.signatures+=Object.keys(p.signatures).length;
  for(const [name,s]of Object.entries(p.signatures))if(s.external){counts.external_declarations++;need(providers[name]&&signature(s)===signature(providers[name].signature),"exact external ABI "+unit+"/"+name);}
  for(const [name,raw]of Object.entries(p.definitions)){
   const id=unit+"::"+name;nodes[id]=[];
   for(const m of raw.matchAll(/"function":"([^"]+)"/g)){const s=p.signatures[m[1]];need(s,"declared global call");counts.calls++;if(s.external)counts.external_calls++;nodes[id].push((s.external?providers[m[1]].unit:unit)+"::"+m[1]);}
  }
 }
 const colors={};function dfs(n){need(colors[n]!==1,"acyclic global call graph");if(colors[n]===2)return;need(nodes[n],"complete global callee");colors[n]=1;nodes[n].forEach(dfs);colors[n]=2;}Object.keys(nodes).forEach(dfs);counts.global_DFS_visited=Object.keys(colors).length;
 const retainedFunctions=Object.entries(oldOwner.definitions).filter(([n])=>n!=="step_impl").map(([name,raw])=>{need(raw===newOwner.definitions[name],"whole preserved definition "+name);return {name,identity:identity(raw)};});
 need(retainedFunctions.length===9,"nine unchanged owner definitions");
 const retainedBlocks=Object.entries(oldOwner.blocks.step_impl).filter(([name])=>name!=="readonly_query_descriptor").map(([name,bb])=>{need(JSON.stringify(bb)===JSON.stringify(newOwner.blocks.step_impl[name]),"whole preserved original block "+name);return {name,parameters:bb.params,body_identity:identity(bb.body)};});
 const local=auditOwners(newOwner),newBlocks=Object.keys(newOwner.blocks.step_impl).filter(n=>n.startsWith("readonly_query_"));need(newBlocks.length===13,"thirteen retained query blocks");
 const readonlyRoots=["state_header","getr","getw","so_uget","so_slot_lookup","dptr"];
 const readonlyClosures=readonlyRoots.map(root=>{
  const todo=[providers[root].unit+"::"+root],seen=new Set();
  while(todo.length){const id=todo.pop();if(seen.has(id))continue;seen.add(id);const [unit,name]=id.split("::"),raw=parsed[unit].definitions[name];need(!/\bbuffer\.(?:store|fill_range|copy_range)\(|owner\.drop\(|buffer\.try_new\(/.test(raw),"read-only provider body "+id);nodes[id].forEach(x=>todo.push(x));}
  return {root,functions:Array.from(seen).sort().map(id=>{const [unit,name]=id.split("::");return {name,unit,provider:oldU.complete_units.find(x=>x.name===unit).candidate,complete_function_identity:identity(parsed[unit].definitions[name])};})};
 });
 const U={schema:"heptatorch.float32-metadata-owner-preservation.complete-64-unit-inputs.v1",status:"SOURCE_CANDIDATE_NATIVE_PENDING",parent_complete_unit_inputs:I.parent_complete_unit_inputs,owner_source_derivation:{before:I.parent_owner,after:I.candidate_owner},core_component:oldU.core_component,complete_units:oldU.complete_units.map(row=>{
  const r=JSON.parse(JSON.stringify(row));r.parent_current=r.candidate;r.changed_from_current=r.name==="owners";
  if(r.changed_from_current){r.candidate={...I.candidate_owner,name:"owners"};r.changed_from_typed=true;r.changed_from_mean=true;r.changed_from_union=true;}
  return r;
 }),full_population:counts,core_sources_unchanged:true,core_aggregate_unchanged:true};
 return {owners_source:candidate,complete_unit_inputs:JSON.stringify(U,null,2)+"\n",audit:{whole_forward_inverse:true,counts,local,resources,retained_functions:retainedFunctions,retained_step_blocks:retainedBlocks,new_blocks:newBlocks,readonly_closures:readonlyClosures,before_step:identity(oldOwner.definitions.step_impl),after_step:identity(newOwner.definitions.step_impl),actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false}};
}
