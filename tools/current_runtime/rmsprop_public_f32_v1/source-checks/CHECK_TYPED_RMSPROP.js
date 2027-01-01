function CHECK_TYPED_RMSPROP(input) {
"use strict";
const need=(q,m)=>{if(!q)throw Error(m);};
const split=s=>s===""?[]:s.split(",");
const binding=s=>split(s).map(x=>{const m=/^([A-Za-z_]\w*):(u64|usize|bool|readbuf|mutbuf)$/.exec(x);need(m,"typed binding "+x);return {name:m[1],type:m[2]};});
const header=s=>{const m=/^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\(([A-Za-z_]\w*)\)|external\(\))$/.exec(s);need(m,"complete function header");return {name:m[1],params:binding(m[2]),results:split(m[3]),effects:split(m[4]),entry:m[5]||null};};
const sigs={};
for(const raw of input.provider_headers){const h=header(raw);need(!sigs[h.name]||JSON.stringify(sigs[h.name])===JSON.stringify(h),"provider duplicate");sigs[h.name]=h;}
for(const item of input.functions){const h=header(item.body.split("\n")[0]);sigs[h.name]=h;}
const proof=[];
for(const item of input.functions){
 const lines=item.body.split("\n");need(lines.pop()===""&&lines.pop()==="end","complete end/LF");
 const h=header(lines.shift());need(h.entry&&h.params.length<=16&&h.results.length<=3,"original header caps");
 const blocks=[],by={};
 let b=null;
 for(const line of lines){
  const m=/^block ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line);
  if(m){b={name:m[1],params:binding(m[2]),lines:[]};need(!by[b.name],"duplicate block");by[b.name]=b;blocks.push(b);}
  else {need(b&&line.startsWith("  "),"complete block grammar");b.lines.push(line.slice(2));}
 }
 need(blocks.length<=256&&blocks.length>0,"original per-function block cap");
 need(by[h.entry]&&JSON.stringify(by[h.entry].params)===JSON.stringify(h.params),"entry order/names/types exactly match header");
 const global=new Set(),edges=[],ops=[],calls=[];
 for(const q of blocks){
  need(q.params.length<=16&&q.lines.length>0,"original block param cap/terminator");
  const local={};for(const p of q.params){need(!global.has(p.name),"global SSA duplicate "+p.name);global.add(p.name);local[p.name]=p.type;}
  const types=names=>names.map(n=>{need(Object.hasOwn(local,n),"scope use "+h.name+"/"+q.name+"/"+n);return local[n];});
  const exact=(actual,want,label)=>need(JSON.stringify(actual)===JSON.stringify(want),label+" "+JSON.stringify(actual)+" != "+JSON.stringify(want));
  const edge=(name,args)=>{need(by[name],"edge block exists");exact(types(args),by[name].params.map(x=>x.type),"edge types");edges.push([q.name,name,args]);};
  for(let k=0;k<q.lines.length;k++){
   const line=q.lines[k],last=k===q.lines.length-1;
   let m=/^([A-Za-z_]\w*):(u64|usize|bool|readbuf|mutbuf) = ([A-Za-z_.0-9]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
   if(m){
    need(!last,"block needs terminal");const [_,name,type,op,argraw,araw]=m,args=split(argraw),at=types(args),attr=araw?JSON.parse(araw):null;
    need(!global.has(name),"global SSA duplicate "+name);let result;
    if(op==="const"){exact(at,[],"const arity");need(attr&&Object.keys(attr).length===1&&Object.hasOwn(attr,"value"),"const attrs");need(type==="u64"||type==="usize"||type==="bool","const type");if(type==="bool")need(typeof attr.value==="boolean","bool literal");else need(Number.isSafeInteger(attr.value)&&attr.value>=0,"fixed integer literal");result=type;}
    else if(op==="call"){need(attr&&Object.keys(attr).length===1&&typeof attr.function==="string","call attrs");const target=sigs[attr.function];need(target,"complete callee signature "+attr.function);exact(at,target.params.map(p=>p.type),"call types");need(target.results.length===1,"single call result");result=target.results[0];for(const e of target.effects)need(h.effects.includes(e),"caller effect superset");calls.push({block:q.name,callee:attr.function,args,signature:target});}
    else {need(attr===null,"unexpected raw attributes");if(["int.add.wrap","int.mul.wrap","int.shl.checked"].includes(op)){need(at.length===2&&at[0]===at[1]&&["u64","usize"].includes(at[0]),"integer operation types");result=at[0];}
     else if(op==="bit.or"||op==="bit.and"){need(at.length===2&&at[0]===at[1]&&["u64","usize"].includes(at[0]),"bit operation types");result=at[0];}
     else if(op==="bool.and"||op==="bool.or"){exact(at,["bool","bool"],"bool operation");result="bool";}
     else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){need(at.length===2&&at[0]===at[1]&&["u64","usize","bool"].includes(at[0]),"comparison types");result="bool";}
     else if(op==="select"){need(at.length===3&&at[0]==="bool"&&at[1]===at[2],"select types");result=at[1];}
     else throw Error("operation outside exact candidate grammar "+op);
    }
    need(type===result,"assigned result type");global.add(name);local[name]=type;ops.push({block:q.name,name,type,op,args,raw_attributes:araw||null});continue;
   }
   need(last,"terminal is last");
   if((m=/^ret\(([^)]*)\)$/.exec(line)))exact(types(split(m[1])),h.results,"return types");
   else if((m=/^jump ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line)))edge(m[1],split(m[2]));
   else if((m=/^branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^)]*)\) ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line))){exact(types([m[1]]),["bool"],"branch condition");edge(m[2],split(m[3]));edge(m[4],split(m[5]));}
   else throw Error("unsupported complete terminal "+line);
  }
 }
 const reached=new Set([h.entry]),pending=[h.entry];while(pending.length){const p=pending.pop();for(const e of edges)if(e[0]===p&&!reached.has(e[1])){reached.add(e[1]);pending.push(e[1]);}}
 need(reached.size===blocks.length,"every candidate block reachable (native prerequisite)");
 proof.push({name:h.name,header:h,blocks:blocks.map(x=>({name:x.name,params:x.params,terminal:x.lines.at(-1)})),edges,operations:ops,calls,all_blocks_reachable:true,global_ssa_names:global.size,max_block_parameters:Math.max(...blocks.map(x=>x.params.length)),counts:{blocks:blocks.length,assignment_instructions:ops.length,calls:calls.length}});
}
return {schema:"heptatorch.rmsprop-public-f32.typed-source-review.v1",status:"PASS_TYPED_SSA_AND_COMPLETE_CALLEE_SIGNATURES",functions:proof,scope:{whole_original_source64:false,native_executed:false,model_executed:false,numerical_semantics_proven:false,damaged_owner_or_malformed_wire_cases:0}};
}
