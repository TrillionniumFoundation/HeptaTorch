function reviewGradient51(input,B){
 const need=(x,s)=>{if(!x)throw Error(s);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const x=input.inverse,b=input.binding;
 need(eq(B.pin(x.before.text),{bytes:x.before.bytes,sha256:x.before.sha256}),"before whole pin");
 need(eq(B.pin(x.after.text),{bytes:x.after.bytes,sha256:x.after.sha256}),"after whole pin");
 let current=x.before.text;
 const stages=[];
 for(const e of x.edits){need(eq(B.pin(current),e.input),"edit input");need(current.slice(e.offset,e.offset+e.before.length)===e.before&&current.split(e.before).length===2,"unique original edit");current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);need(eq(B.pin(current),e.output),"edit output");stages.push({label:e.label,input:e.input,output:e.output});}
 need(current===x.after.text,"full forward");
 for(const e of [...x.edits].reverse()){need(current.slice(e.offset,e.offset+e.after.length)===e.after&&current.split(e.after).length===2,"unique inverse edit");current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
 need(current===x.before.text,"full inverse");
 need(x.edits.length===2&&x.edits[0].offset===8034,"exact original region");
 const p=x.edits[0].offset,tail="\nblock data(";
 need(x.before.text.slice(0,p)===x.after.text.slice(0,p),"full original prefix");
 const tb=x.before.text.slice(x.before.text.indexOf(tail)),ta=x.after.text.slice(x.after.text.indexOf(tail));
 need(tb===ta&&eq(B.pin(tb),x.unchanged_data_and_remaining_function),"all original continuation");
 need(x.edits[1].before==='  v355:bool = compare.eq(v354,v150)\n  branch v355 g31(s_g149,node_g149,p_g149,rank_g149) bad()\n',"original boundary");
 need(b.current_function.text===x.before.text&&eq({bytes:b.original_function.bytes,sha256:b.original_function.sha256},B.pin(x.before.text)),"physical whole body and original identity");
 need(b.cumulative21_patch.target_function_override_present===false&&b.cumulative21_patch.function_count===21,"current21 remains baseline for function");
 const ix=JSON.parse(b.current_source_index.whole_utf8);
 need(eq(B.pin(b.current_source_index.whole_utf8),{bytes:b.current_source_index.bytes,sha256:b.current_source_index.sha256}),"whole current index");
 need(ix.source.sha256===b.current_runtime.sha256&&ix.source.path==="runtime.hepta","current runtime index binding");
 const row=ix.files["source82/tools/current_runtime/source/runtime.hepta"];
 need(row.bytes===b.current_runtime.size&&row.sha256===b.current_runtime.sha256,"physical runtime bytes");
 const regionHeader="block g149(s_g149:mutbuf,node_g149:u64,p_g149:u64,rank_g149:u64)\n  v150:u64 = const() {\"value\":0}\n";
 const parse=raw=>{const blocks={};let block;for(const line of raw.trimEnd().split("\n")){const m=line.match(/^block (\w+)\(([^)]*)\)$/);if(m){need(!blocks[m[1]],"unique region block");block={params:m[2]?m[2].split(",").map(x=>x.split(":")):[],lines:[]};need(block.params.length<=16,"region argument limit");blocks[m[1]]=block;}else{need(block&&line.startsWith("  "),"region line");block.lines.push(line.slice(2));}}return blocks;};
 function run(raw){
  const blocks=parse(raw),calls=[],visited=[],u=n=>({type:"u64",term:String(n)}),symbol=(type,n)=>({type,term:{symbol:n}});
  const concrete=v=>v.type==="u64"&&typeof v.term==="string"&&/^\d+$/.test(v.term),sameTypes=(a,b)=>eq(a,b);
  let name="g149",values=[symbol("mutbuf","state"),symbol("u64","node"),symbol("u64","pointer"),symbol("u64","rank")],steps=0;
  while(true){need(++steps<=60,"bounded 51 loop");const q=blocks[name];need(q&&q.params.length===values.length,"block arguments");need(sameTypes(q.params.map(x=>x[1]),values.map(x=>x.type)),"block types");visited.push(name);const env=new Map(q.params.map((p,i)=>[p[0],values[i]]));let transferred=false;
   const get=n=>{need(env.has(n),"local use "+n);return env.get(n);},args=s=>s?s.split(",").map(get):[];
   for(const line of q.lines){let m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
    if(m){const[,dest,type,op,a,attrs]=m,vs=args(a);need(!env.has(dest),"local single assignment");let v;
     if(op==="const"){need(vs.length===0&&/^\{"value":(?:0|[1-9]\d*)\}$/.test(attrs),"constant");v=u(BigInt(attrs.slice(9,-1)));need(BigInt(v.term)<=18446744073709551615n,"constant u64");}
     else if(op==="call"){need(attrs==='{"function":"getw"}'&&eq(vs.map(x=>x.type),["mutbuf","u64"]),"unchanged getw ABI");calls.push({function:"getw",arguments:vs});v={type:"u64",term:{read:calls.length-1}};}
     else {need(attrs===undefined,"pure instruction attributes");
      if(op==="int.add.wrap"){need(eq(vs.map(x=>x.type),["u64","u64"]),"add types");v=vs.every(concrete)?u((BigInt(vs[0].term)+BigInt(vs[1].term))&18446744073709551615n):{type:"u64",term:{addwrap:vs.map(x=>x.term)}};}
      else if(op==="bit.or"){need(eq(vs.map(x=>x.type),["u64","u64"]),"OR types");v={type:"u64",term:{or:vs.map(x=>x.term)}};}
      else if(["bool.and","bool.or"].includes(op)){need(eq(vs.map(x=>x.type),["bool","bool"])&&vs.every(x=>typeof x.term==="boolean"),"concrete cursor predicate");v={type:"bool",term:op==="bool.and"?(vs[0].term&&vs[1].term):(vs[0].term||vs[1].term)};}
      else if(op==="select"){need(vs.length===3&&vs[0].type==="bool"&&typeof vs[0].term==="boolean"&&vs[1].type===vs[2].type,"pure select");v=vs[0].term?vs[1]:vs[2];}
      else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){need(eq(vs.map(x=>x.type),["u64","u64"]),"compare types");if(vs.every(concrete)){const a=BigInt(vs[0].term),b=BigInt(vs[1].term),fn={"compare.eq":()=>a===b,"compare.ne":()=>a!==b,"compare.lt":()=>a<b,"compare.le":()=>a<=b,"compare.gt":()=>a>b,"compare.ge":()=>a>=b};v={type:"bool",term:fn[op]()};}else v={type:"bool",term:{compare:op,arguments:vs.map(x=>x.term)}};}
      else throw Error("unknown region op "+op);
     }need(v.type===type,"assignment type");env.set(dest,v);continue;
    }
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);
    if(m){need(blocks[m[1]],"internal jump");name=m[1];values=args(m[2]);transferred=true;break;}
    m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
    need(m,"complete region instruction");const c=get(m[1]);need(c.type==="bool","branch type");
    if(typeof c.term==="boolean"){const target=c.term?m[2]:m[4],actual=args(c.term?m[3]:m[5]);need(blocks[target],"loop target");name=target;values=actual;transferred=true;break;}
    need(m[2]==="g31"&&m[4]==="bad"&&!blocks[m[2]]&&!blocks[m[4]],"original external boundary");
    return {calls,boundary:{condition:c,true:{target:m[2],arguments:args(m[3])},false:{target:m[4],arguments:args(m[5])}},blocks:visited};
   }need(transferred,"region fell through");
  }
 }
 const before=run(regionHeader+x.edits[0].before+x.edits[1].before),after=run(regionHeader+x.edits[0].after+x.edits[1].after);
 need(eq(before.calls,after.calls),"all ordered complete calls");need(eq(before.boundary,after.boundary),"all arbitrary-return OR and successor values");
 need(before.calls.length===51&&after.blocks.filter(x=>x==="gs51_loop").length===51,"exact 51 reads");
 const offsets=before.calls.map(c=>{need(c.arguments[0].term.symbol==="state"&&c.arguments[1].term.addwrap[0].symbol==="pointer","same state and base");return Number(c.arguments[1].term.addwrap[1]);});
 const expected=[24,32,40,48,56,88,208,248,256,264,272,280,288,296,312,328,360,384,392,400,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,608,616,624,632,640,648,656,664];
 need(eq(offsets,expected),"complete original 51 offset sequence");
 const used=[];function walk(t){if(t&&typeof t==="object"){if(Object.prototype.hasOwnProperty.call(t,"read"))used.push(t.read);else for(const v of Object.values(t))if(Array.isArray(v))v.forEach(walk);else walk(v);}}
 walk(before.boundary.condition.term.arguments[0]);
 const excluded=offsets.filter((_,i)=>!used.includes(i));need(eq(excluded,[208,400,416,424,432]),"exact five zero contributions");
 need(!offsets.includes(576)&&!offsets.includes(600),"original metadata gaps");
 return {schema:"r54.gradient-structure51.independent-region-review.v1",status:"PASS_COMPLETE_REGION_SYMBOLIC_AND_WHOLE_INVERSES",before:B.pin(x.before.text),after:B.pin(x.after.text),current_runtime:{path:b.current_runtime.path,bytes:b.current_runtime.size,sha256:b.current_runtime.sha256,version:b.current_runtime.version},current_source_index:{bytes:b.current_source_index.bytes,sha256:b.current_source_index.sha256,git_blob:b.current_source_index.git_blob},stages,prefix:B.pin(x.before.text.slice(0,p)),all_remaining_source:B.pin(tb),offsets,excluded,reads:51,loop_parameters:6,original_successor_arguments:true,arbitrary_u64_getw_results:true,full_trap_prefixes_equal:51,complete_read_call_sequence:before.calls,complete_symbolic_boundary:before.boundary,all_wrapped_addresses_equal:true,current21_leaf_unchanged_required:true,qualification:{native:false,original64:false,original65:false,module374:false},scope:"Complete changed region only; unchanged prefix and all remaining source are byte equal. Original callees and untouched remainder are not executed by this symbolic region replay."};
}