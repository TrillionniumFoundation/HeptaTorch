function proveSingletonSuffix(kernel,active,closure,relations,H){
 const checks=[];function need(x,s){if(!x)throw Error(s);checks.push(s);}
 const B=x=>typeof x==="bigint"?{constant:x.toString()}:x;
 const same=(a,b)=>JSON.stringify(B(a))===JSON.stringify(B(b));
 const symbolic=n=>({variable:n,u64_domain:"0..18446744073709551615"});
 const blocks={};let current=null;
 for(const line of kernel.trimEnd().split("\n").slice(1,-1)){let m=line.match(/^block (\w+)\((.*)\)$/);if(m){current={params:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:[]};blocks[m[1]]=current;}else current.lines.push(line.trim());}
 need(Object.keys(blocks).length===10,"entire original10-block linear-offset kernel");
 need(kernel===relations.kernel,"whole fixed original kernel bound");
 need(closure.functions.getw&&closure.functions.rankn_shape_base&&closure.functions.dptr,"complete getter/descriptor-root closure");
 for(const [name,body]of Object.entries(closure.functions)){
  need(!/buffer\.(store|fill_range|copy_range)/.test(body),"no source memory write in read closure "+name);
  for(const target of [...body.matchAll(/\{"function":"(\w+)"\}/g)].map(m=>m[1]))need(Object.hasOwn(closure.functions,target),"complete transitive read callee "+name+" to "+target);
  const ops=[...body.matchAll(/^  [^\n=]+ = ([\w.]+)\(/gm)].map(m=>m[1]);
  need(ops.every(o=>o==="call"||o==="const"||o==="select"||o==="buffer.load"||o==="buffer.len"||o.startsWith("compare.")||o.startsWith("int.")||o.startsWith("bool.")||o.startsWith("bit.")),"read closure contains only explicit known HIA operations "+name);
 }
 const oneAxis=[];
 for(let r=1;r<=64;r++){
  let label="axis",values=[symbolic("S"),symbolic("SHAPE"),symbolic("STRIDES"),BigInt(r),symbolic("INDEX"),symbolic("OFFSET"),symbolic("MAX")],events=[],steps=0;
  let initial=true;
  while(true){
   if(label==="axis"&&!initial)break;initial=false;
   const block=blocks[label];need(block&&block.params.length===values.length,"complete symbolic block edge at rank"+r);
   const env=Object.fromEntries(block.params.map((n,i)=>[n,values[i]]));
   const resolve=n=>{need(Object.hasOwn(env,n),"defined symbolic SSA "+n);return env[n];};
   let jumped=false;
   for(const line of block.lines){
    if(line.startsWith("branch ")){
     const m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);need(m,"exact original branch syntax");
     const c=resolve(m[1]);need(typeof c==="boolean","source-derived concrete singleton branch");
     label=c?m[2]:m[4];values=(c?m[3]:m[5]).split(",").filter(Boolean).map(resolve);events.push({branch:line,taken:label});jumped=true;break;
    }
    const m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);need(m,"complete original singleton-path assignment");
    const args=m[4]?m[4].split(",").map(resolve):[],attr=m[5]?JSON.parse(m[5]):{},op=m[3];let out;
    if(op==="const")out=BigInt(attr.value);
    else if(op==="compare.gt"||op==="compare.eq"){need(args.every(x=>typeof x==="bigint"),"concrete rank or singleton comparison");out=op==="compare.gt"?args[0]>args[1]:args[0]===args[1];}
    else if(op==="int.rem.checked"&&args[1]===1n)out=0n;
    else if(op==="int.div.checked"&&args[1]===1n)out=args[0];
    else if(op==="int.sub.wrap"&&args.every(x=>typeof x==="bigint"))out=(args[0]-args[1])&((1n<<64n)-1n);
    else if(op==="int.mul.wrap"&&args.every(x=>typeof x==="bigint"))out=(args[0]*args[1])&((1n<<64n)-1n);
    else if(op==="int.add.wrap")out={operation:op,arguments:args.map(B)};
    else if(op==="call"){
     need(attr.function==="r43_local_getw_silu_inplace_f32_forward_v1","one unchanged original virtual word reader");
     need(m[1]==="size"||m[1]==="stride","only exact two original metadata reads");
     out=m[1]==="size"?1n:symbolic("ARBITRARY_STRIDE");
     events.push({original_read:m[1],address:B(args[1]),precondition:"fixed complete accessible immutable word; full actual getter closure is bound"});
    }else throw Error("unhandled original singleton-path opcode "+op);
    env[m[1]]=out;events.push({assignment:m[1],type:m[2],source:line,result:typeof out==="boolean"?out:B(out)});steps++;
   }
   need(jumped,"complete singleton source edge");
   need(steps<32,"bounded exact singleton path");
  }
  const expected=[symbolic("S"),symbolic("SHAPE"),symbolic("STRIDES"),BigInt(r-1),symbolic("INDEX"),symbolic("OFFSET"),symbolic("MAX")];
  need(values.length===expected.length&&values.every((v,i)=>same(v,expected[i])),"all-u64 index/offset/max are unchanged after one trailing singleton, rank"+r);
  oneAxis.push({rank:r,resulting_rank:r-1,full_original_path:events,post_state:values.map(B),read_only_under_accessible_immutable_word_precondition:true});
 }
 need(active.includes('branch inherited done(rank) count(s,node,p,rank)')&&active.includes('small:bool = compare.le(rank,four)')&&active.includes('outside:bool = compare.gt(rank,cap)'),"low ranks and unsupported ranks retain original rank");
 need(active.includes('branch empty done(cr) shape(cs,cn,cr)'),"count-zero retains original rank");
 need(active.includes('branch singleton tail(as,ashape,axis_index) done(ar)')&&active.includes('singleton:bool = compare.eq(size,one_a)'),"exact original active-rank tail scan stops at first non-one");
 const compositions=[];
 for(let rank=0;rank<=64;rank++)for(let retained=0;retained<=rank;retained++){
  if(rank<=4&&retained!==rank)continue;
  const induction=[];for(let r=rank;r>retained;r--)induction.push(r);
  need(induction.every((r,i)=>oneAxis[r-1].resulting_rank===(i+1<induction.length?induction[i+1]:retained)),"complete finite rank induction");
  compositions.push({rank,retained,eliminated_suffix:rank-retained,one_axis_proofs:induction,all_u64_index_offset_and_max_unchanged:true});
 }
 need(compositions.length===2135,"complete supported-rank suffix classes");
 const summary={schema:"heptatorch.rankn-sgd.conditional-singleton-suffix-source-proof.v1",status:"PASS_CONDITIONAL_ALL_U64_KERNEL_REDUCTION_ONLY",kernel:H(kernel),active_rank:H(active),read_closure:H(JSON.stringify(closure)),one_axis_rank_cases:64,complete_rank_suffix_classes:2135,algebraic_rule:"For every unsigned64 x: x rem_checked1=0 and x div_checked1=x; division by1 neither traps nor overflows.",proof_preconditions:["same immutable admitted descriptor throughout each loop","all old skipped shape/stride getter accesses remain accessible and nontrapping","the cached rank is computed by the exact helper for this same descriptor","the original full checked-address prefix and all arithmetic/store/version order remain unchanged"],actual_original_HIA_VM_executed:false,physical_Owner_alias_or_admission_invariance_proved:false,arbitrary_exported_cached_helper_equivalence:false,qualification_granted:false,check_count:checks.length};
 return {summary,checks,complete_one_axis_proofs:oneAxis,complete_rank_suffix_composition:compositions};
}

function checkedSingletonSuffix(kernel,active,closure,H){
 if(H(kernel).git_blob_sha!=="e9833dd90ece6aa8a53270c0151fc0b549cdc978")throw Error("complete frozen original linear-offset source");
 if(H(active).git_blob_sha!=="5fe62bf96309d0a149859dff59d4304d79afe40e")throw Error("complete frozen new active-rank source");
 if(H(JSON.stringify(closure)).git_blob_sha!=="7852f801d196aa9cb2db069f84d4eee253ef105d")throw Error("complete frozen normalized ten-function read closure");
 return proveSingletonSuffix(kernel,active,closure,{kernel},H);
}
