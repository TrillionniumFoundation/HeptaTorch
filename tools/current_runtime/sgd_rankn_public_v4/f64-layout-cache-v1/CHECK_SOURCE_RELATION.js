"use strict";
function checkF64CacheSources(inputs,derived,metadata,abiTexts) {
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b,m)=>need(a===b,m);
 function once(s,a,b,m){need(s.split(a).length===2,m+" uniqueness");return s.replace(a,b);}
 const names=derived.names,old=Object.fromEntries(Object.entries(inputs.original_functions).map(([n,r])=>[n,r.source]));
 const split=s=>s?s.split(","):[];
 const params=s=>split(s).map(v=>{const m=/^([A-Za-z_]\w*):(mutbuf|readbuf|buf|buffer|usize|u64|u32|u16|u8|bool)$/.exec(v);need(m,"typed parameter "+v);return{name:m[1],type:m[2]};});
 function header(line){const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\((\w+)\)|external\(\))$/.exec(line);need(m,"function header");return{name:m[1],params:params(m[2]),results:split(m[3]),entry:m[6]||null};}
 function parse(text){
  need(text.endsWith("end\n"),"complete function terminator");
  const lines=text.split("\n"),f=header(lines[0]);need(f.entry,"defined function");
  f.blocks=[];let b=null;
  for(let i=1;i<lines.length-2;i++){
   const line=lines[i],bm=/^block (\w+)\(([^)]*)\)$/.exec(line);
   if(bm){b={name:bm[1],params:params(bm[2]),assigns:[],term:null};f.blocks.push(b);continue;}
   need(b&&!b.term,"instruction location");
   const am=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
   if(am){b.assigns.push({name:am[1],type:am[2],op:am[3],args:split(am[4]),attrs:am[5]?JSON.parse(am[5]):{},text:line});continue;}
   let tm=/^  jump (\w+)\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"jump",edges:[{label:tm[1],args:split(tm[2])}],text:line};continue;}
   tm=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"branch",condition:tm[1],edges:[{label:tm[2],args:split(tm[3])},{label:tm[4],args:split(tm[5])}],text:line};continue;}
   tm=/^  ret\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"ret",args:split(tm[1]),edges:[],text:line};continue;}
   throw Error("unsupported complete instruction: "+line);
  }
  need(f.blocks.length>0&&new Set(f.blocks.map(b=>b.name)).size===f.blocks.length,"distinct blocks");return f;
 }
 const abis={};
 function addABI(text){for(const line of text.split("\n"))if(line.startsWith("fn ")){
  const h=header(line),sig=JSON.stringify([h.params.map(p=>p.type),h.results]);
  if(abis[h.name])same(abis[h.name].sig,sig,"whole input ABI agreement "+h.name);else abis[h.name]={...h,sig};
 }}
 abiTexts.forEach(addABI);
 [...Object.values(derived.functions),...Object.values(derived.callers),...Object.values(metadata.functions).map(r=>r.source)].forEach(addABI);
 const scalar=new Set(["u64","u32","u16","u8","usize"]);
 function typecheck(f){
  need(f.params.length<=16&&f.results.length<=3,"original function ABI limits "+f.name);
  need(f.blocks.length<=256,"original per-function block limit "+f.name);
  const map=Object.fromEntries(f.blocks.map(b=>[b.name,b]));need(map[f.entry],"entry exists "+f.name);
  same(JSON.stringify(map[f.entry].params.map(p=>p.type)),JSON.stringify(f.params.map(p=>p.type)),"entry ABI "+f.name);
  same(JSON.stringify(map[f.entry].params),JSON.stringify(f.params),"entry parameter identity "+f.name);
  let assignments=0,maxParams=f.params.length;
  for(const b of f.blocks){
   need(b.params.length<=16&&b.term,"block limit/terminal "+f.name+"/"+b.name);maxParams=Math.max(maxParams,b.params.length);
   const env={};for(const p of b.params){need(!(p.name in env),"unique block params");env[p.name]=p.type;}
   const t=x=>{need(x in env,"bound SSA "+f.name+"/"+b.name+"/"+x);return env[x];};
   for(const a of b.assigns){
    need(!(a.name in env),"unique SSA "+f.name+"/"+b.name+"/"+a.name);
    const ts=a.args.map(t),op=a.op;
    if(op==="call"){const h=abis[a.attrs.function];need(h,"complete call ABI "+a.attrs.function);same(JSON.stringify(ts),JSON.stringify(h.params.map(p=>p.type)),"call arguments "+f.name+"/"+a.attrs.function);same(JSON.stringify([a.type]),JSON.stringify(h.results),"call results");}
    else if(op==="const"){need(a.args.length===0&&("value" in a.attrs)&&(scalar.has(a.type)||a.type==="bool"),"constant type");}
    else if(op.startsWith("compare.")){need(["compare.lt","compare.le","compare.eq","compare.ne","compare.ge","compare.gt"].includes(op)&&ts.length===2&&ts[0]===ts[1]&&a.type==="bool","comparison type");}
    else if(op.startsWith("bool.")){need(["bool.and","bool.or"].includes(op)&&ts.length===2&&ts.every(x=>x==="bool")&&a.type==="bool","boolean type");}
    else if(op.startsWith("bit.")){need(["bit.and","bit.or","bit.xor"].includes(op)&&ts.length===2&&ts.every(x=>x===a.type)&&scalar.has(a.type),"bit type");}
    else if(op==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===a.type&&ts[2]===a.type,"select type");}
    else if(op==="int.cast"){need(ts.length===1&&scalar.has(ts[0])&&scalar.has(a.type)&&a.attrs.mode==="wrap","cast type");}
    else if(op.startsWith("int.")){need(["int.add.wrap","int.sub.wrap","int.mul.wrap","int.shr.checked","int.shl.checked"].includes(op)&&ts.length===2&&ts.every(x=>x===a.type)&&scalar.has(a.type),"integer type "+op);}
    else if(op==="buffer.load"){need(ts.length===2&&["mutbuf","readbuf","buf","buffer"].includes(ts[0])&&ts[1]==="usize"&&a.type==="u8","load type");}
    else throw Error("unreviewed operation "+op);
    env[a.name]=a.type;assignments++;
   }
   if(b.term.op==="branch")same(t(b.term.condition),"bool","branch bool");
   if(b.term.op==="ret")same(JSON.stringify(b.term.args.map(t)),JSON.stringify(f.results),"return type");
   for(const e of b.term.edges){need(map[e.label],"edge destination "+e.label);same(JSON.stringify(e.args.map(t)),JSON.stringify(map[e.label].params.map(p=>p.type)),"edge ABI "+f.name+"/"+b.name+" to "+e.label);}
  }
  const seen=new Set(),visit=n=>{if(seen.has(n))return;seen.add(n);for(const e of map[n].term.edges)visit(e.label);};visit(f.entry);
  need(seen.size===f.blocks.length,"complete reachable blocks "+f.name);
  return{function:f.name,blocks:f.blocks.length,assignments,max_parameters:maxParams,all_blocks_reachable:true,all_calls_typed:true};
 }
 const parsed=Object.fromEntries(Object.entries(derived.functions).map(([n,s])=>[n,parse(s)]));
 const typed=Object.values(parsed).map(typecheck).concat(Object.values(derived.callers).map(s=>typecheck(parse(s))));
 const relations=[];
 function unrename(s){for(const [a,b]of Object.entries(names))s=s.replaceAll(b,a);return s;}
 function exactOld(n,s,kind){same(s,old[n],"whole inverse "+n);relations.push({function:n,kind,whole_source_equal:true,restored_source:s});}
 exactOld("rankn_f64_binary_layout",unrename(derived.functions[names.rankn_f64_binary_layout]),"callee names only");
 exactOld("rankn_f64_binary_reorder",unrename(derived.functions[names.rankn_f64_binary_reorder]),"callee names only; allocation/status/write/release unchanged");
 let p=derived.functions[names.rankn_f64_binary_permutation];
 const suffix=p.indexOf("block position(");need(suffix>0,"permutation block partition");
 let ph=p.slice(0,suffix),pt=p.slice(suffix);
 for(const q of ["po","pr","cp","ex","bg","ad"]){
  pt=pt.replaceAll(["lrank","lshape","lstrides","rrank","rshape","rstrides"].map(x=>q+"_"+x+":u64").join(","),q+"_left:u64,"+q+"_right:u64");
  pt=pt.replaceAll(["lrank","lshape","lstrides","rrank","rshape","rstrides"].map(x=>q+"_"+x).join(","),q+"_left,"+q+"_right");
 }
 const originalBegin="block begin_sort(be_s:mutbuf,be_left:u64,be_right:u64,be_rank:u64,be_shape:u64,be_perm:u64)\n  be_one:u64 = const() {\"value\":1}\n  jump position(be_s,be_left,be_right,be_rank,be_shape,be_perm,be_one)\n";
 need(ph.includes("block begin_sort("),"original initialize boundary");
 const beforeBegin=ph.slice(0,ph.indexOf("block begin_sort("));
 exactOld("rankn_f64_binary_permutation",unrename(beforeBegin+originalBegin+pt),"all original sorting operations/edges restored by six-value projection");
 const pf=parsed[names.rankn_f64_binary_permutation],pb=Object.fromEntries(pf.blocks.map(b=>[b.name,b]));
 const begin=pb.begin_sort,snapshot=pb.snapshot;
 same(begin.assigns.length,2,"only rank guard added");
 same(begin.assigns[0].text,'  be_one:u64 = const() {"value":1}',"rank guard one");
 same(begin.assigns[1].text,"  needs_comparison:bool = compare.gt(be_rank,be_one)","rank guard equivalence to 1 < rank");
 same(begin.term.text,"  branch needs_comparison snapshot(be_s,be_left,be_right,be_rank,be_shape,be_perm,be_one) done()","no metadata reads for rank 0/1");
 const snapshotCalls=[
  ["left_descriptor","dptr",["sp_s","sp_left"]],
  ["left_rank","getw",["sp_s","left_descriptor"]],
  ["left_shape","rankn_shape_base",["sp_s","sp_left"]],
  ["left_strides","rankn_stride_base",["sp_s","sp_left"]],
  ["right_descriptor","dptr",["sp_s","sp_right"]],
  ["right_rank","getw",["sp_s","right_descriptor"]],
  ["right_shape","rankn_shape_base",["sp_s","sp_right"]],
  ["right_strides","rankn_stride_base",["sp_s","sp_right"]]
 ];
 same(snapshot.assigns.length,8,"exact metadata snapshot size");
 snapshot.assigns.forEach((a,i)=>same(JSON.stringify([a.name,a.op,a.type,a.attrs.function,a.args]),JSON.stringify([snapshotCalls[i][0],"call","u64",snapshotCalls[i][1],snapshotCalls[i][2]]),"snapshot role "+i));
 same(snapshot.term.text,"  jump position(sp_s,left_rank,left_shape,left_strides,right_rank,right_shape,right_strides,sp_rank,sp_shape,sp_perm,sp_position)","snapshot role ordering");
 const cachedBlocks=new Set(["position","prior","compare_pair","exchange","break_gate","advance"]),propagation=[];
 for(const b of pf.blocks)if(cachedBlocks.has(b.name)){
  const cache=b.params.slice(1,7).map(p=>p.name);
  for(const e of b.term.edges)if(cachedBlocks.has(e.label)){same(JSON.stringify(e.args.slice(1,7)),JSON.stringify(cache),"immutable cache edge "+b.name+" to "+e.label);propagation.push({from:b.name,to:e.label,args:e.args.slice(1,7)});}
  if(b.name==="compare_pair"){const c=b.assigns.find(a=>a.attrs.function===names.rankn_f64_binary_compare);need(c,"cached comparator call");same(JSON.stringify(c.args.slice(1,7)),JSON.stringify(cache),"same six comparator values");}
 }
 let c=unrename(derived.functions[names.rankn_f64_binary_compare]);
 c=c.replaceAll("left_rank:u64,left_shape:u64,left_strides:u64,right_rank:u64,right_shape:u64,right_strides:u64","left:u64,right:u64")
 .replaceAll("left_rank,left_shape,left_strides","left").replaceAll("right_rank,right_shape,right_strides","right")
 .replaceAll("ot_rank_value:u64,ot_shape_value:u64,ot_strides_value:u64","ot_right:u64").replaceAll("ot_rank_value,ot_shape_value,ot_strides_value","ot_right");
 exactOld("rankn_f64_binary_compare",c,"left-first short circuit exactly restored");
 let o=unrename(derived.functions[names.rankn_f64_binary_operand_compare]);
 o=o.replaceAll("node_rank:u64,node_shape:u64,node_strides:u64","node:u64").replaceAll("node_rank,node_shape,node_strides","node");
 exactOld("rankn_f64_binary_operand_compare",o,"both byte reads, zero ambiguity, signed order, size tie and return codes unchanged");
 let bs=unrename(derived.functions[names.rankn_f64_binary_byte_stride]);
 bs=bs.replaceAll("node_rank:u64,node_shape:u64,node_strides:u64","node:u64");
 bs=once(bs,"  shift:u64 = int.sub.wrap(orank,node_rank)\n",'  p:u64 = call(s,node) {"function":"dptr"}\n  rank:u64 = call(s,p) {"function":"getw"}\n  shift:u64 = int.sub.wrap(orank,rank)\n',"restore rank query");
 bs=once(bs,"input_axis(s,node_shape,node_strides,oshape,axis,shift)","input_axis(s,node,oshape,axis,shift)","input edge");
 bs=once(bs,"in_shape:u64,in_strides:u64","in_node:u64","input block");
 bs=once(bs,"  shape_at:u64 = int.add.wrap(in_shape,input_delta)\n",'  shape:u64 = call(in_s,in_node) {"function":"rankn_shape_base"}\n  shape_at:u64 = int.add.wrap(shape,input_delta)\n',"restore shape query");
 bs=once(bs,"stride(in_s,in_strides,input_delta)","stride(in_s,in_node,input_delta)","stride edge");
 bs=once(bs,"st_strides:u64","st_node:u64","stride block");
 bs=once(bs,"  at:u64 = int.add.wrap(st_strides,st_delta)\n",'  strides:u64 = call(st_s,st_node) {"function":"rankn_stride_base"}\n  at:u64 = int.add.wrap(strides,st_delta)\n',"restore stride query");
 exactOld("rankn_f64_binary_byte_stride",bs,"metadata query substitution only; all arithmetic/branch/read order remains");
 const callerRelations=[];
 for(const [n,t]of Object.entries(derived.callers)){
  const restored=once(t,'{"function":"'+names.rankn_f64_binary_layout+'"}','{"function":"rankn_f64_binary_layout"}',"private caller "+n);
  same(restored,inputs.v4_callers[n].source,"whole original v4 caller "+n);callerRelations.push({function:n,whole_inverse:true,restored_source:restored});
 }
 same(Object.keys(derived.functions).length,6,"exact six additions");same(Object.keys(derived.callers).length,2,"exact two v4 modifications");
 const metadataFacts=[],completeMetadata=new Set(Object.keys(metadata.functions));
 for(const [n,r]of Object.entries(metadata.functions)){
  const f=parse(r.source),stat=typecheck(f);let reads=0;const calls=[];
  for(const b of f.blocks){const constants={};for(const a of b.assigns){
   if(a.op==="const")constants[a.name]=a.attrs.value;
   if(a.op==="call"){need(completeMetadata.has(a.attrs.function),"metadata closure no foreign call "+a.attrs.function);calls.push(a.attrs.function);}
   else if(a.op==="buffer.load")reads++;
   else need(a.op==="const"||a.op.startsWith("compare.")||a.op.startsWith("bool.")||a.op.startsWith("bit.")||a.op==="select"||a.op==="int.cast"||a.op==="int.add.wrap"||a.op==="int.sub.wrap"||a.op==="int.mul.wrap"||a.op==="int.shr.checked"||a.op==="int.shl.checked","metadata no write/trap operation");
   if(a.op.endsWith(".checked"))need(Number.isInteger(constants[a.args[1]])&&constants[a.args[1]]>=0&&constants[a.args[1]]<64,"checked shift cannot trap");
  }}
  metadataFacts.push({...stat,loads:reads,calls:[...new Set(calls)],writes:0,explicit_traps:0,remaining_potential_traps:reads?["buffer.load bounds"]:[]});
 }
 const reachable=new Set(),visit=n=>{if(reachable.has(n))return;need(completeMetadata.has(n),"metadata root present");reachable.add(n);for(const c of metadataFacts.find(x=>x.function===n).calls)visit(c);};metadata.roots.forEach(visit);
 same(reachable.size,completeMetadata.size,"metadata whole closure no omitted body");
 return{schema:"heptatorch.rankn.v4.f64_sort_cache.source_relation.v1",status:"PASS_CONDITIONAL_SOURCE_RELATIONS_ONLY",typed,whole_inverses:relations,caller_inverses:callerRelations,cache_edges:propagation,metadata_closure:metadataFacts,
 conditional_equivalence:{domain:"finite well-formed HIA calls on an admitted stable Owner with all metadata-query reads in bounds",required:["six metadata values equal their original HIA queries at every replaced call","all scratch permutation writes are disjoint from physical bytes read by metadata queries","Owner mapping and metadata remain unchanged during sorting","metadata snapshot reads are in bounds; original allocator admission and failure order are unchanged"],same_allocation_calls:true,same_stable_sort_control:true,same_comparator_decision_codes:true,same_broadcast_and_signed_stride_arithmetic:true,same_first_refusal_after_valid_metadata_admission:true,arbitrary_invalid_owner_first_trap_equivalence:false},
 qualifications:{public_vm:false,full_owner:false,native:false,aggregate_resources:false,all28_cases:false,performance_improvement_observed:false}};
}
