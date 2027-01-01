"use strict";
function need(x,m){if(!x)throw Error(m);}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function readFunction(text){
 need(typeof text==="string"&&text.endsWith("\n"),"whole LF function");
 const lines=text.slice(0,-1).split("\n");
 const hm=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(lines[0]);need(hm,"strict header");
 const params=s=>s===""?[]:s.split(",").map(z=>{const q=z.split(":");need(q.length===2&&/^\w+$/.test(q[0])&&["readbuf","mutbuf","u64","usize","u8","bool"].includes(q[1]),"strict typed parameter");return {name:q[0],type:q[1]};});
 const f={name:hm[1],parameters:params(hm[2]),results:hm[3].split(",").filter(Boolean),effects:hm[4],entry:hm[5],blocks:[]};let block=null;
 need(lines.pop()==="end","single final end");
 for(const line of lines.slice(1)){
  const bm=/^block (\w+)\(([^)]*)\)$/.exec(line);
  if(bm){need(!block||block.terminal,"terminated previous block");block={name:bm[1],parameters:params(bm[2]),operations:[],terminal:null};need(!f.blocks.some(b=>b.name===block.name),"unique block");f.blocks.push(block);continue;}
  need(block&&!block.terminal,"block statement position");
  const om=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
  if(om){let attributes=om[5]?JSON.parse(om[5]):{};if(om[3]==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(om[5]||"");need(c,"whole decimal integer literal");attributes={value:c[1]};}block.operations.push({result:om[1],type:om[2],operation:om[3],arguments:om[4]?om[4].split(","):[],attributes});continue;}
  const args=s=>s?s.split(","):[];
  let t=/^  ret\(([^)]*)\)$/.exec(line);
  if(t){block.terminal={op:"ret",args:args(t[1])};continue;}
  t=/^  jump (\w+)\(([^)]*)\)$/.exec(line);
  if(t){block.terminal={op:"jump",to:t[1],args:args(t[2])};continue;}
  t=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
  need(t,"strict complete statement "+line);block.terminal={op:"branch",condition:t[1],yes:{to:t[2],args:args(t[3])},no:{to:t[4],args:args(t[5])}};
 }
 need(f.blocks.length&&f.blocks.every(b=>b.terminal),"full CFG");
 need(equal(f.parameters,f.blocks.find(b=>b.name===f.entry)?.parameters),"exact header and entry parameters");
 return f;
}
function signature(f){return {parameters:f.parameters.map(p=>p.type),results:f.results,effects:f.effects};}

function checkDeadParameters(original,candidate){
 function bodies(unit){const out={};for(const m of unit.matchAll(/^fn (\w+)\([^\n]+ entry\([^\n]+\)\n[\s\S]*?\nend\n/gm)){need(!out[m[1]],"unique unit definition");out[m[1]]=m[0];}return out;}
 function chunks(body){const ms=[...body.matchAll(/^block (\w+)\([^\n]*\)\n/gm)],out={};for(let i=0;i<ms.length;i++)out[ms[i][1]]=body.slice(ms[i].index,i+1<ms.length?ms[i+1].index:body.length-4);return out;}
 function edges(t){return t.op==="branch"?[t.yes,t.no]:t.op==="jump"?[{to:t.to,args:t.args}]:[];}
 const old=bodies(original),after=bodies(candidate),proof=[];need(Object.keys(old).length===96&&equal(Object.keys(old),Object.keys(after)),"all96 original full bodies and order");
 let restoredUnit=candidate,removedTotal=0;
 for(const [name,source]of Object.entries(old)){
  const derived=after[name];need(restoredUnit.split(derived).length===2,"unique complete inverse source body");restoredUnit=restoredUnit.replace(derived,source);
  if(source===derived){proof.push({name,unchanged_whole_body:true});continue;}
  const f=readFunction(source),g=readFunction(derived),oldBlocks=Object.fromEntries(f.blocks.map(b=>[b.name,b])),newBlocks=Object.fromEntries(g.blocks.map(b=>[b.name,b])),aChunks=chunks(source),bChunks=chunks(derived);
  need(equal(f.parameters,g.parameters)&&equal(signature(f),signature(g))&&f.entry===g.entry,"complete original function ABI and entry");
  need(equal(f.blocks.map(b=>b.name),g.blocks.map(b=>b.name)),"whole original block census/order");
  const positions={},removed={};
  for(const b of g.blocks){
   const ob=oldBlocks[b.name];let prior=-1;
   positions[b.name]=b.parameters.map(p=>{const i=ob.parameters.findIndex(q=>equal(p,q));need(i>prior,"ordered exact original parameter subsequence");prior=i;return i;});
   const used=new Set(positions[b.name]);removed[b.name]=ob.parameters.map((p,i)=>used.has(i)?null:{index:i,...p}).filter(x=>x!==null);
   need(b.parameters.length<=16,"original parameter cap");
  }
  need(removed[g.entry].length===0,"no original entry/ABI parameter removed");
  let recovered=derived;const blocks=[],globalNames=new Set();
  for(const b of g.blocks){
   const ob=oldBlocks[b.name];need(equal(ob.operations,b.operations),"every ordered operation/call/operand/type/literal byte semantics retained");
   const alines=aChunks[b.name].split("\n"),blines=bChunks[b.name].split("\n");
   need(alines.at(-1)===""&&blines.at(-1)===""&&alines.slice(1,-2).join("\n")===blines.slice(1,-2).join("\n"),"all original operation lines are byte-identical");
   need(recovered.split(bChunks[b.name]).length===2,"whole unique block inverse");recovered=recovered.replace(bChunks[b.name],aChunks[b.name]);
   const a=ob.terminal,z=b.terminal;need(a.op===z.op,"same complete terminal kind");
   if(a.op==="ret")need(equal(a,z),"exact original return");
   if(a.op==="branch")need(a.condition===z.condition,"same original branch condition");
   const ae=edges(a),ze=edges(z);need(ae.length===ze.length,"same edge count");
   for(let i=0;i<ae.length;i++){
    need(ae[i].to===ze[i].to&&oldBlocks[ae[i].to]&&ae[i].args.length===oldBlocks[ae[i].to].parameters.length,"same declared original edge");
    need(equal(ze[i].args,positions[ae[i].to].map(index=>ae[i].args[index])),"only exact corresponding dead destination slots removed");
   }
   const env={};function declare(n,t){need(!globalNames.has(n),"globally unique retained SSA");globalNames.add(n);env[n]=t;}
   for(const p of b.parameters)declare(p.name,p.type);
   for(const o of b.operations){for(const arg of o.arguments)need(Object.hasOwn(env,arg),"removed parameter not read by any original operation");declare(o.result,o.type);}
   if(z.op==="branch")need(env[z.condition]==="bool","original branch input retained");
   if(z.op==="ret")need(equal(z.args.map(n=>env[n]),g.results),"all original returned values remain defined/typed");
   for(const e of ze)need(equal(e.args.map(n=>env[n]),newBlocks[e.to].parameters.map(p=>p.type)),"all new edge operands remain defined and exactly typed");
   const count=removed[b.name].length;removedTotal+=count;blocks.push({block:b.name,original_parameters:ob.parameters,kept_parameters:b.parameters,removed:removed[b.name],complete_ordered_operations:b.operations,original_terminal:a,derived_terminal:z,all_original_operation_lines_byte_identical:true});
  }
  need(recovered===source,"whole original function reconstructed byte-for-byte");
  proof.push({name,unchanged_whole_body:false,full_before:source,full_after:derived,blocks,whole_inverse_equal:true});
 }
 need(restoredUnit===original,"complete original unit including all imports/exports reconstructed exactly");
 return {schema:"heptatorch.complete_dead_block_parameters_source_proof.v1",status:"PASS_ALL96_FULL_SOURCE_RELATIONS_ONLY",counts:{functions:96,changed_functions:proof.filter(p=>!p.unchanged_whole_body).length,removed_parameters:removedTotal},proof,scope:{all_original_operations_and_order_and_first_trap_inputs_preserved:true,all_original_ABIs_entry_parameters_returns_conditions_preserved:true,no_extra_memory_or_host_cut:true,new_native_stack_and_image_not_qualified:true,whole_Owner_not_qualified:true}};
}
