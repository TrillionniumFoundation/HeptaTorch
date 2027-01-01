function private28Static(raw) {
 const INTEGER={u64:64,usize:64,u32:32,u16:16,u8:8,i64:64,isize:64,i32:32,i16:16,i8:8};
 const TYPES=new Set([...Object.keys(INTEGER),"bool","readbuf","mutbuf","buffer","chain","unit"]);
 const need=(x,m)=>{if(!x)throw Error(m);};
 const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const name=/^[A-Za-z_][A-Za-z_0-9]{0,127}$/;
 const args=s=>s?s.split(","):[];
 const typed=s=>args(s).map(x=>{const p=x.split(":");need(p.length===2&&name.test(p[0])&&TYPES.has(p[1]),"typed name: "+x);return p;});
 const head=raw.match(/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\nexports\(([^)]*)\)\n/);
 need(head,"entire module header");
 const exported=args(head[2]);need(new Set(exported).size===exported.length,"unique exports");
 const fs={};let pos=head[0].length;
 const fn=/^fn (\w+)\(([^\n]*?)\) -> \(([^\n]*?)\) effects\(([^\n]*?)\) entry\((\w+)\)\n([\s\S]*?)^end\n/gm;
 for(const m of raw.matchAll(fn)){
  need(m.index===pos,"no ignored source bytes");pos=m.index+m[0].length;const n=m[1];need(!fs[n]&&name.test(n),"unique function");
  const blocks={};let current=null;
  for(const l of m[6].slice(0,-1).split("\n")){
   if(l.startsWith("block ")){const b=l.match(/^block (\w+)\(([^)]*)\)$/);need(b&&!blocks[b[1]],"whole unique block");current=blocks[b[1]]={params:typed(b[2]),lines:[]};}
   else{need(current&&l.startsWith("  "),"whole operation");current.lines.push(l.slice(2));}
  }
  fs[n]={params:typed(m[2]),returns:args(m[3]),effects:args(m[4]),entry:m[5],blocks,whole_utf8:m[0]};
 }
 need(pos===raw.length&&same([...exported].sort(),Object.keys(fs).sort()),"all 28 bodies and exports");
 const violations=[],rows=[],edges=[],functions=[];
 const check=(ok,kind,where,actual)=>{if(!ok)violations.push({kind,where,actual:actual??null});};
 let instructions=0;
 for(const [n,f] of Object.entries(fs)){
  const seen=new Set();check(f.params.length<=16&&f.returns.length<=3,"signature_bounds",n);
  check(f.blocks[f.entry]&&same(f.blocks[f.entry].params,f.params),"entry_parameter_identity",n);
  const target=(label,values,env,where)=>{
   check(!!f.blocks[label],"target_exists",where,label);
   check(values.every(v=>env.has(v)),"target_values_defined",where,values);
   if(f.blocks[label]&&values.every(v=>env.has(v)))check(same(values.map(v=>env.get(v)),f.blocks[label].params.map(p=>p[1])),"target_exact_types",where);
  };
  for(const [bn,b]of Object.entries(f.blocks)){
   const env=new Map();let terminated=false;
   for(const [v,t]of b.params){check(!seen.has(v),"function_global_SSA_unique",n+"/"+bn,v);seen.add(v);env.set(v,t);}
   for(let i=0;i<b.lines.length;i++){
    const line=b.lines[i],where=n+"/"+bn+"/"+i;check(!terminated,"terminator_last",where);
    if(line.startsWith("ret(")){const m=line.match(/^ret\(([^)]*)\)$/);need(m,"entire return");const vs=args(m[1]);check(vs.every(v=>env.has(v)),"return_defined",where);check(same(vs.map(v=>env.get(v)),f.returns),"return_exact_types",where);terminated=true;continue;}
    if(line.startsWith("jump ")){const m=line.match(/^jump (\w+)\(([^)]*)\)$/);need(m,"entire jump");target(m[1],args(m[2]),env,where);terminated=true;continue;}
    if(line.startsWith("branch ")){const m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);need(m,"entire branch");check(env.get(m[1])==="bool","branch_bool",where);target(m[2],args(m[3]),env,where);target(m[4],args(m[5]),env,where);terminated=true;continue;}
    const m=line.match(/^(.+?) = ([a-z][a-z0-9_.]*)\(([^)]*)\)(?: (.+))?$/);need(m,"entire actual instruction "+where);
    const outs=m[1]==="_"?[]:typed(m[1]),op=m[2],vs=args(m[3]),meta=m[4]??"",attrs=meta?JSON.parse(meta):{};
    const ats=vs.map(v=>env.get(v)),ts=outs.map(p=>p[1]);instructions++;
    check(vs.every(v=>env.has(v)),"operands_defined",where,vs);
    const required=new Set(),empty=Object.keys(attrs).length===0;
    if(op==="const"){
     check(vs.length===0&&ts.length===1&&same(Object.keys(attrs),["value"]),"constant_shape",where);
     if(ts.length===1){
      const t=ts[0];let good=false;
      if(t==="bool")good=typeof attrs.value==="boolean";
      else if(INTEGER[t]){
       const literal=meta.match(/^\{"value":(-?(?:0|[1-9][0-9]*))\}$/);
       if(literal){const v=BigInt(literal[1]),w=BigInt(INTEGER[t]);good=t.startsWith("i")?(v>=-(1n<<(w-1n))&&v<(1n<<(w-1n))):(v>=0n&&v<(1n<<w));}
      }
      check(good,"constant_exact_type_range",where);
     }
    }else if(op==="int.cast"){
     check(ats.length===1&&ts.length===1&&!!INTEGER[ats[0]]&&!!INTEGER[ts[0]],"cast_integer_types",where);
     check(same(attrs,{mode:"wrap"})||same(attrs,{mode:"checked"}),"explicit_native_cast_mode",where,attrs);
     if(attrs.mode==="checked")required.add("trap");
    }else if(op==="buffer.len"){
     check(ats.length===1&&["readbuf","mutbuf","buffer"].includes(ats[0])&&same(ts,["usize"]),"native_buffer_len_usize",where,ts);check(empty,"no_buffer_len_attributes",where);required.add("read");
    }else if(op==="buffer.load"){
     check(ats.length===2&&["readbuf","mutbuf"].includes(ats[0])&&ats[1]==="usize"&&same(ts,["u8"]),"native_load_descriptor_index_and_result",where,{arguments:ats,results:ts});check(empty,"no_load_attributes",where);required.add("read");required.add("trap");
    }else if(op==="buffer.store"){
     check(same(ats,["mutbuf","usize","u8"]),"native_store_descriptor_index_and_value",where,ats);
     check(outs.length===0,"native_store_no_named_result",where,ts);check(empty,"no_store_attributes",where);required.add("write");required.add("trap");
    }else if(op==="call"){
     const q=fs[attrs.function];check(same(Object.keys(attrs),["function"])&&q,"complete_local_call",where,attrs);
     if(q){check(same(ats,q.params.map(p=>p[1]))&&same(ts,q.returns),"call_exact_signature",where,attrs.function);for(const e of q.effects)required.add(e);edges.push([n,attrs.function]);}
    }else if(op.startsWith("compare.")){
     check(["compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"].includes(op)&&ats.length===2&&ats[0]===ats[1]&&(!!INTEGER[ats[0]]||(ats[0]==="bool"&&["compare.eq","compare.ne"].includes(op)))&&same(ts,["bool"])&&empty,"native_compare_types",where);
    }else if(["int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","int.shl.checked","int.shr.checked"].includes(op)){
     check(ats.length===2&&ts.length===1&&ats[0]===ats[1]&&ats[0]===ts[0]&&!!INTEGER[ts[0]]&&empty,"native_integer_operation_types",where);
     if(op.endsWith(".checked"))required.add("trap");
    }else if(["bool.and","bool.or","bool.not"].includes(op)){
     check(same(ats,Array(op==="bool.not"?1:2).fill("bool"))&&same(ts,["bool"])&&empty,"native_boolean_types",where);
    }else if(op==="select"){
     check(ats.length===3&&ts.length===1&&ats[0]==="bool"&&ats[1]===ats[2]&&ats[1]===ts[0]&&(!!INTEGER[ts[0]]||ts[0]==="bool")&&empty,"native_select_types",where);
    }else if(op==="owner.drop"){
     check(same(ats,["buffer"])&&outs.length===0&&empty,"existing_exact_Owner_drop",where);required.add("alloc");required.add("trap");
    }else check(false,"opcode_outside_this_explicit_static_checker",where,op);
    check([...required].every(e=>f.effects.includes(e)),"effects_cover_operation",where,[...required]);
    for(const [v,t]of outs){check(!seen.has(v),"function_global_SSA_unique",where,v);seen.add(v);env.set(v,t);}
    // Preserve large constants as exact original metadata text; do not round them through JSON Number.
    rows.push({function:n,block:bn,ordinal:i,opcode:op,arguments:ats,results:ts,attributes_utf8:meta});
   }
   check(terminated,"complete_block_terminator",n+"/"+bn);
  }
  functions.push({name:n,params:f.params,returns:f.returns,effects:f.effects,entry:f.entry,blocks:Object.entries(f.blocks).map(([name,b])=>({name,params:b.params,instructions:b.lines.length-1})),ssa_identifiers:seen.size});
 }
 return {functions:fs,exports:exported,report:{functions:Object.keys(fs).length,blocks: Object.values(fs).reduce((n,f)=>n+Object.keys(f.blocks).length,0),instructions:instructions+Object.values(fs).reduce((n,f)=>n+Object.keys(f.blocks).length,0),nonterminator_instructions:instructions,complete_function_signatures:functions,all_instruction_types:rows,complete_ordered_call_edges:edges,violations,status:violations.length?"REFUSED_NARROW_NATIVE_TYPE_AND_ATTRIBUTE_CHECK":"PASS_NARROW_NATIVE_TYPE_AND_ATTRIBUTE_CHECK"}};
}

function verifyTypedProjection(inputs,pin) {
 const need=(x,m)=>{if(!x)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const {original,candidate,originalVM,edits,provenance}=inputs;
 need(same(pin(original),{bytes:39452,sha256:"617bf2ac8f2777d5493130a8ebbf37684b86826c2147eab5dbf87c280eab0e4f"}),"whole rejected original input");
 need(same(pin(candidate),{bytes:39821,sha256:"d3936dbb0d3327f66e9f1c5a7246e9e3e9e7625afa82aa303de3d6752efc4bdc"}),"whole new native projection");
 need(same(pin(originalVM),{bytes:27185,sha256:"7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045"}),"whole actual original VM");
 const staticCheck=private28Static;
 const before=staticCheck(original),after=staticCheck(candidate),ordered=[];
 let current=original;
 for(const e of edits){
  need(current.split(e.before).length===2,"one exact original edit");
  const at=current.indexOf(e.before),span=current.slice(0,at).lastIndexOf("\nfn ");
  need(current.slice(span+1).startsWith("fn "+e.function+"("),"exact function-scoped edit");
  ordered.push({...e,offset_before_this_edit:at,before_span:pin(e.before),after_span:pin(e.after)});
  current=current.replace(e.before,e.after);
 }
 need(current===candidate,"all six exact edits reproduce whole candidate");
 for(const e of [...edits].reverse()){need(current.split(e.after).length===2,"one exact inverse");current=current.replace(e.after,e.before);}
 need(current===original,"whole original input exact inverse");
 need(same(before.exports,after.exports)&&same(Object.keys(before.functions),Object.keys(after.functions)),"entire exported population/order");
 const functionRows=[],changed=[];
 for(const [name,f]of Object.entries(before.functions)){
  const g=after.functions[name];
  for(const k of ["params","returns","effects","entry"])need(same(f[k],g[k]),"same function "+k);
  need(same(Object.keys(f.blocks),Object.keys(g.blocks)),"same block order");
  for(const bn of Object.keys(f.blocks)){
   need(same(f.blocks[bn].params,g.blocks[bn].params),"same whole block signature");
   need(f.blocks[bn].lines.at(-1)===g.blocks[bn].lines.at(-1),"same complete branch/return terminator");
  }
  const identical=f.whole_utf8===g.whole_utf8;if(!identical)changed.push(name);
  functionRows.push({name,before:pin(f.whole_utf8),after:pin(g.whole_utf8),whole_body_identical:identical,all_signatures_effects_block_parameters_and_terminators_unchanged:true});
 }
 need(same([...changed].sort(),[...new Set(edits.map(e=>e.function))].sort())&&changed.length===4,"exact four changed native bodies");
 need(before.functions.step.whole_utf8===after.functions.step.whole_utf8&&before.functions.close.whole_utf8===after.functions.close.whole_utf8,"entire original close and entry remain exact");
 need((original.match(/\btm_byte_written\b/g)||[]).length===1,"erased unit result never used");
 need(before.report.violations.length===7&&after.report.violations.length===0,"seven explicit old static violations and zero new");
 need(same([before.report.functions,before.report.blocks,before.report.instructions],[28,119,670]),"old full source counts including terminators");
 need(same([after.report.functions,after.report.blocks,after.report.instructions],[28,119,675]),"new full source counts including terminators");
 need(same(before.report.complete_ordered_call_edges,after.report.complete_ordered_call_edges),"all ordered callees unchanged");
 const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 need(pin(candidate).bytes<=limits.source_bytes&&after.report.functions<=256&&after.report.blocks<=2560&&after.report.instructions<=8192,"source caps unchanged");
 for(const f of after.report.complete_function_signatures){
  need(f.blocks.length<=256&&f.ssa_identifiers<=2048&&f.params.length<=16&&f.returns.length<=3,"per-function original source caps");
  need(f.blocks.every(b=>b.params.length<=16),"each block parameter cap");
 }
 const edgeMap=Object.fromEntries(Object.keys(after.functions).map(n=>[n,new Set()]));for(const [a,b]of after.report.complete_ordered_call_edges)edgeMap[a].add(b);
 const active=new Set(),depths={};function depth(n){if(depths[n])return depths[n];need(!active.has(n),"no new recursive call cycle");active.add(n);const d=1+Math.max(0,...[...edgeMap[n]].map(depth));active.delete(n);depths[n]=d;return d;}
 for(const n of Object.keys(edgeMap))need(depth(n)<=256,"original acyclic call depth bound");
 const metadata=provenance["Hepta_generate_hia_selfhost.py"],signed=provenance["Hepta_hia_selfhost_signed.py"];
 need(same(pin(metadata),{bytes:86483,sha256:"3c31aebb1114987142c14742cd10ee3efb6967fb25b74c7d1fdb5620947466a0"}),"whole pinned native authoring source");
 need(same(pin(signed),{bytes:3642,sha256:"eb3140aed200e975f613b68b9e4d386dd3a8343596439dfa747646e93c40b555"}),"whole pinned native type width source");
 const predicates=[
  ['explicit_cast_mode','expect(s, w, @mode@)'],
  ['length_requires_usize','if n != 1 or at < 6 or at > 8 or t != 2:'],
  ['address_requires_usize','if (at != 6 and at != 7) or bt != 2:'],
  ['byte_store_has_no_result','if n != 3 or t != 0 or at != 7 or variable(w, get(w, ARGS + 16)) != 4:'],
  ['u8_wrap_is_mask255','if t == 4:\n        emit(o, w, 72)\n        emit(o, w, 37)\n        emit4(o, w, 255)'],
  ['type_numbers','"u64": 1, "usize": 2']];
 for(const [label,text]of predicates)need(metadata.split(text).length===2,"entire exact compiler predicate "+label);
 need(signed.includes("width = 64")&&signed.includes("if t == 3 or t == 13:\n        width = 32"),"u64 and usize both64");
 need(originalVM.includes("elif op=='int.cast':v=int(a[0])&(255 if typ=='u8'else MASK)"),"original VM byte truncation");
 need(originalVM.includes("elif op=='buffer.len':v=len(a[0])")&&originalVM.includes("b,i,value=a;good=0<=i<len(b)"),"original full length and byte address/bounds");
 const arithmetic=[];
 for(const q of [0n,1n,2n,255n,65535n,(1n<<56n)-1n])for(let lo=0n;lo<256n;lo++){const x=(q<<8n)|lo;need(x>=0n&&x<(1n<<64n)&&(x&255n)===lo,"u8 same wrap");arithmetic.push({unsigned64:x.toString(),original_VM_and_native_wrap:lo.toString()});}
 const bounds=[0n,1n,7n,8n,23n,24n,95n,96n,(1n<<32n)-1n,1n<<32n,(1n<<63n)-1n,1n<<63n,(1n<<64n)-2n,(1n<<64n)-1n];
 for(const x of bounds)need((x&((1n<<64n)-1n))===x,"same64 boundaries");need((256n&255n)===0n,"checked mode cannot replace original wrap");
 const negativeSpecs=[
  ["missing_u8_mode",edits[0].after,edits[0].before,"static"],
  ["bad_cast_mode",edits[0].after,edits[0].after.replace('"wrap"','"bogus"'),"static"],
  ["wrong_len_result","bytes_native:usize = buffer.len(s)","bytes_native:u64 = buffer.len(s)","static"],
  ["wrong_store_index","buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)","buffer.store(tm_byte_s,tm_byte_offset,tm_byte_value)","static"],
  ["named_unit_result","_ = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)","tm_bad_result:unit = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)","static"],
  ["wide_byte_value","buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)","buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_shifted)","static"],
  ["call_signature","call(tm_assign_s,tm_assign_index_at,tm_assign_incoming)","call(tm_assign_s,tm_assign_index_at)","static"],
  ["checked_truncation_changes_domain",edits[0].after,edits[0].after.replace('"wrap"','"checked"'),"exact_relation"],
  ["narrow_len_changes_capacity","bytes:u64 = int.cast(bytes_native)","bytes:u32 = int.cast(bytes_native)","exact_relation"],
  ["changed_original_shift","int.mul.wrap(tm_byte_index,tm_byte_eight)","int.add.wrap(tm_byte_index,tm_byte_eight)","exact_relation"],
  ["duplicated_original_store","  _ = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)\n","  _ = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)\n  _ = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)\n","exact_relation"]
 ];
 const negatives=[];
 for(const [name,beforeText,afterText,gate]of negativeSpecs){
  need(candidate.split(beforeText).length===2,"single independent negative site");
  const bad=candidate.replace(beforeText,afterText);let r;
  if(gate==="static"){r=staticCheck(bad).report;need(r.violations.length>0,"must statically refuse "+name);}
  else{let rebuilt=original;for(const e of edits)rebuilt=rebuilt.replace(e.before,e.after);need(rebuilt!==bad,"whole fixed source relation must refuse "+name);r={violations:[{kind:"whole_exact_projection_mismatch"}]};}
  negatives.push({name,gate,source:pin(bad),whole_mutant_utf8:bad,refused:true,violations:r.violations});
 }
 return {
  relation:{schema:"heptatorch.private28.native-typed-source-composition.v1",original:{...pin(original),whole_utf8:original},candidate:{...pin(candidate),whole_utf8:candidate},edits:ordered,all28_function_relations:functionRows,original_semantic27_untouched:true,original14_limits:limits,complete_forward_inverse:true,dynamic_first_native_refusal_unknown:true},
  before:before.report,after:after.report,negative_controls:negatives,
  basis:{whole_fixed_original_VM:pin(originalVM),whole_fixed_native_sources:Object.fromEntries(Object.entries(provenance).map(([k,v])=>[k,pin(v)])),source_predicates:predicates.map(([label,whole_text])=>({label,whole_text})),same64_boundaries:bounds.map(x=>x.toString()),u8_arithmetic_cases:arithmetic,arithmetic_checks_not_VM_execution:true,proof:"For every unsigned64 x, x & (2**64-1) = x. The pinned compiler assigns both u64 and usize width64. Writing x = 256*q+r, 0<=r<256, both the original VM u8 cast and native wrap normalization return r. Four len reads retain their full original value through same-width casts; the store offset was already reduced by the unchanged wrapping addition. Only identity casts are inserted before the same ordered memory operations, and the original unused unit result is erased. Bounds, partial store prefix and first memory-trap conditions are unchanged."},
  summary:{status:"PASS_V8_COMPLETE_TYPED_PROJECTION_SOURCE_ONLY",old_native_input:pin(original),candidate:pin(candidate),functions:28,blocks:119,instructions_before:670,instructions_after:675,changed_native_functions:changed,full_edits:6,old_explicit_native_static_violations:7,new_explicit_native_static_violations:0,all_instruction_types_checked:after.report.nonterminator_instructions,all_terminators_checked:119,negative_source_controls_refused:negatives.length,original14_limits:limits,call_depths:depths,native_compiler_executed:false,native_linker_executed:false,original_VM_executed:false,Python_original_source_gates_executed_this_review:false,dynamic_first_refusal_identified:false,native_or_Core_or_fullSOURCE_qualification:false}
 };
}

export { private28Static, verifyTypedProjection };
