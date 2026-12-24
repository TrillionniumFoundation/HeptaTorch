function buildAdamCapacityDonors(sources){
 const need=(v,m)=>{if(!v)throw Error(m);},MAX=(1n<<64n)-1n;
 const original=sources["adam_f32_rsqrt_correction_r46_v1.new.hepta"].text,pop=sources["adam_f32_rsqrt_popcount_r46_v1.new.hepta"].text;
 let corrected=original;const rows=[];
 const popcount=v=>{let n=0;while(v){v&=v-1n;n++;}return n;};
 for(const m of original.matchAll(/block node_(\d+)_(\d+)\(([^)]*)\)\n([\s\S]*?)(?=\nblock |\nend)/g)){
  const group=Number(m[1]);if(Number(m[2])-group!==1)continue;
  const constants=[...m[4].matchAll(/  ([A-Za-z0-9_]+):u64 = const\(\) \{"value":(\d+)\}/g)];
  need(constants.length===11,"whole original mask/sign row");
  const maskWords=constants.slice(0,8).map(x=>BigInt(x[2]));let sum=0;
  const prefixes=maskWords.map(w=>{const before=sum;sum+=popcount(w);return before;});
  need(prefixes.every(x=>x>=0&&x<256),"exact one-byte rank prefix");
  const packed=prefixes.reduce((v,n,i)=>v+(BigInt(n)<<BigInt(8*i)),0n);need(packed<=MAX,"complete packed prefix");
  const jump=/  jump decode\(([^)]*)\)$/.exec(m[4]);need(jump&&jump[1].split(",").length===12,"complete original row jump");
  const variable="adam_capacity_prefix_"+group;
  const changed=m[0].replace(jump[0],'  '+variable+':u64 = const() {"value":'+packed.toString()+'}\n  jump decode('+jump[1]+','+variable+')');
  need(corrected.includes(m[0]),"one complete original leaf");corrected=corrected.replace(m[0],changed);
  rows.push({group,masks:maskWords.map(String),prefixes,packed:packed.toString(),total:sum});
 }
 need(rows.length===16&&rows.every((r,i)=>r.group===i),"all original groups");
 const decodeHeader=original.split("\n").find(l=>l.startsWith("block decode("));
 corrected=corrected.replace(decodeHeader,decodeHeader.slice(0,-1)+",decode_prefix_sums:u64)");
 const branch='  branch adam_new_v245 zero() rank(adam_new_v212,adam_new_v243,decode_mask0,decode_mask1,decode_mask2,decode_mask3,decode_mask4,decode_mask5,decode_mask6,decode_sign0,decode_sign1,decode_sign2)';
 need(corrected.includes(branch),"exact rank edge");
 corrected=corrected.replace(branch,'  branch adam_new_v245 zero() rank(adam_new_v212,adam_new_v243,decode_prefix_sums,decode_sign0,decode_sign1,decode_sign2)');
 const rankStart=corrected.indexOf("block rank("),rankTail=corrected.indexOf('  adam_new_v284:u64 = const()',rankStart);
 need(rankStart>0&&rankTail>rankStart,"complete original rank body");
 corrected=corrected.slice(0,rankStart)+`block rank(rank_slot:u64,rank_prefix:u64,rank_prefix_sums:u64,rank_sign0:u64,rank_sign1:u64,rank_sign2:u64)
  adam_new_v247:u64 = call(rank_prefix) {"function":"adam_f32_rsqrt_popcount_r46_v1"}
  adam_capacity_prefix_byte:u64 = const() {"value":8}
  adam_capacity_prefix_shift:u64 = int.mul.wrap(rank_slot,adam_capacity_prefix_byte)
  adam_capacity_prefix_word:u64 = int.shr.checked(rank_prefix_sums,adam_capacity_prefix_shift)
  adam_capacity_prefix_mask:u64 = const() {"value":255}
  adam_capacity_prefix_base:u64 = bit.and(adam_capacity_prefix_word,adam_capacity_prefix_mask)
  adam_new_v283:u64 = int.add.wrap(adam_new_v247,adam_capacity_prefix_base)
`+corrected.slice(rankTail);
 function parse(text){
  const ls=text.split("\n");need(ls.pop()===""&&ls.pop()==="end","whole function termination");
  const h=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\(([A-Za-z0-9_]+)\)$/.exec(ls.shift());need(h,"whole function header");
  const blocks=new Map();let b;
  for(const l of ls){const m=/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l);if(m){need(!blocks.has(m[1]),"unique block");const args=m[2]?m[2].split(",").map(x=>{const t=/^([A-Za-z0-9_]+):(u64|bool)$/.exec(x);need(t,"typed block arg");return{name:t[1],type:t[2]};}):[];b={name:m[1],args,lines:[]};blocks.set(m[1],b);}else{need(b&&l.startsWith("  "),"all source lines belong to block");b.lines.push(l);}}
  return{name:h[1],header:h[0],entry:h[3],blocks};
 }
 const Old=parse(original),New=parse(corrected),Pop=parse(pop);
 need(Old.header===New.header&&Old.blocks.size===New.blocks.size,"whole old correction ABI and CFG membership");
 function run(fn,arguments_,depth=0){
  need(depth<=1,"only original pure popcount call");
  let name=fn.entry,args=arguments_;
  for(let step=0;step<100;step++){
   const b=fn.blocks.get(name);need(b&&b.args.length===args.length,"complete real block invocation");
   const env=new Map(b.args.map((a,i)=>{need(a.type==="u64"?typeof args[i]==="bigint":typeof args[i]==="boolean","real parameter type");return[a.name,args[i]];}));
   const val=x=>{need(env.has(x),"defined SSA input "+x);return env.get(x);};let edge=false;
   for(const l of b.lines){
    let m;
    if((m=/^  ([A-Za-z0-9_]+):u64 = const\(\) \{"value":(\d+)\}$/.exec(l))){need(!env.has(m[1]),"fresh const");env.set(m[1],BigInt(m[2]));continue;}
    if((m=/^  ([A-Za-z0-9_]+):(u64|bool) = ([a-zA-Z0-9_.]+)\(([^()]*)\)(?: \{"function":"([^"]+)"\})?$/.exec(l))){
     const vs=m[4]?m[4].split(",").map(val):[];let out;
     switch(m[3]){
      case "int.add.wrap":out=(vs[0]+vs[1])&MAX;break;
      case "int.sub.wrap":out=(vs[0]-vs[1])&MAX;break;
      case "int.mul.wrap":out=(vs[0]*vs[1])&MAX;break;
      case "int.shr.checked":need(vs[1]>=0n&&vs[1]<64n,"checked shift");out=vs[0]>>vs[1];break;
      case "int.shl.checked":need(vs[1]>=0n&&vs[1]<64n,"checked shift");out=(vs[0]<<vs[1])&MAX;break;
      case "bit.and":out=vs[0]&vs[1];break;
      case "compare.lt":out=vs[0]<vs[1];break;
      case "compare.gt":out=vs[0]>vs[1];break;
      case "compare.eq":out=vs[0]===vs[1];break;
      case "select":need(typeof vs[0]==="boolean","actual select condition");out=vs[0]?vs[1]:vs[2];break;
      case "call":need(m[5]===Pop.name&&vs.length===1,"only unchanged pure integer function");out=run(Pop,vs,depth+1);break;
      default:throw Error("unknown actual source operation "+m[3]);
     }
     need(!env.has(m[1])&&(m[2]==="u64"?typeof out==="bigint":typeof out==="boolean"),"typed fresh SSA output");env.set(m[1],out);continue;
    }
    if((m=/^  ret\(([A-Za-z0-9_]+)\)$/.exec(l)))return val(m[1]);
    if((m=/^  jump ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l))){name=m[1];args=m[2]?m[2].split(",").map(val):[];edge=true;break;}
    if((m=/^  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l))){const take=val(m[1]);need(typeof take==="boolean","typed branch");name=m[take?2:4];const words=m[take?3:5];args=words?words.split(",").map(val):[];edge=true;break;}
    throw Error("unparsed exact instruction "+l);
   }
   need(edge,"terminal branch/return");
  }
  throw Error("nonterminating source CFG");
 }
 need(Pop.blocks.size===1&&[...Pop.blocks.values()][0].lines.length===22,"complete effect-free integer SWAR body");
 const seen=new Set(),intervals=[];
 function walk(name,lo,hi){
  need(!seen.has(name)&&lo<=hi,"complete noncyclic partition");seen.add(name);
  const b=Old.blocks.get(name);need(b,"old group block");
  const leaf=/^node_(\d+)_(\d+)$/.exec(name);
  if(leaf&&Number(leaf[2])-Number(leaf[1])===1){
   const g=Number(leaf[1]),first=b.args[0].name;need(!new RegExp("\\b"+first+"\\b").test(b.lines.join("\n")),"leaf group parameter genuinely unused");
   const nb=New.blocks.get(name);need(nb.args.length===2&&nb.args[0].name===first&&!new RegExp("\\b"+first+"\\b").test(nb.lines.join("\n")),"new leaf independent of arbitrary high group");
   intervals.push({group:g,low:lo.toString(),high:hi.toString()});return;
  }
  need(b.lines.join("\n")===New.blocks.get(name).lines.join("\n")&&b.args.map(x=>x.name+":"+x.type).join(",")===New.blocks.get(name).args.map(x=>x.name+":"+x.type).join(","),"all full internal decision blocks unchanged");
  const c=/^  (\w+):u64 = const\(\) \{"value":(\d+)\}$/.exec(b.lines[0]),cm=/^  (\w+):bool = compare.lt\((\w+),(\w+)\)$/.exec(b.lines[1]),br=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(b.lines[2]);
  need(c&&cm&&br&&b.lines.length===3&&cm[2]===b.args[0].name&&cm[3]===c[1]&&br[1]===cm[1]&&br[3]===b.args.map(x=>x.name).join(",")&&br[5]===br[3],"complete unmodified unsigned group split");
  const cut=BigInt(c[2]);need(cut>lo&&cut<=hi,"real complete nonempty intervals");walk(br[2],lo,cut-1n);walk(br[4],cut,hi);
 }
 need(Old.blocks.get("entry").lines.join("\n")===New.blocks.get("entry").lines.join("\n"),"complete group and offset entry unchanged");
 need(Old.blocks.get("entry").lines.join("\n")==='  adam_new_v1:u64 = const() {"value":9}\n  adam_new_v2:u64 = int.shr.checked(entry_index,adam_new_v1)\n  adam_new_v3:u64 = const() {"value":511}\n  adam_new_v4:u64 = bit.and(entry_index,adam_new_v3)\n  jump node_0_16(adam_new_v2,adam_new_v4)',"exact all-u64 entry partition");
 walk("node_0_16",0n,MAX>>9n);
 need(intervals.length===16&&intervals.every((r,i)=>r.group===i&&BigInt(r.low)===BigInt(i)&&BigInt(r.high)===(i===15?MAX>>9n:BigInt(i))),"complete arbitrary-u64 group saturation");
 for(const r of rows)for(const word of r.masks)need(run(Pop,[BigInt(word)])===BigInt(popcount(BigInt(word))),"all original constant SWAR calls exactly precomputed");
 const outputs=[];
 for(let i=0;i<8192;i++){const a=run(Old,[BigInt(i)]),b=run(New,[BigInt(i)]);need(a===b&&a>=0n&&a<=2n,"whole finite quotient semantic equality "+i);outputs.push(Number(a));}
 const normal=sources["adam_scalar66_f32_element.after.hepta"].text,ams=sources["adam_scalar66_f32_amsgrad_element.after.hepta"].text;
 const normalLines=normal.split("\n"),amsLines=ams.split("\n"),normalBody=normalLines.slice(2,-2).join("\n")+"\n",amsBody=amsLines.slice(2,-2).join("\n")+"\n";
 const split=normalBody.indexOf('  v46:u64 = call(v39)');need(split>0,"complete prefix boundary");
 const common=normalBody.slice(0,split),tail=normalBody.slice(split);
 const middle='  ams_addr:u64 = call(v0,ams_node,v4) {"function":"owned_rankn_adam_address"}\n  ams_previous:u64 = call(v0,ams_addr) {"function":"get4"}\n  ams_maximum:u64 = call(ams_previous,v39) {"function":"owned_amsgrad_maximum"}\n  ams_written:u64 = call(v0,ams_addr,ams_maximum) {"function":"put4"}\n';
 const rename=(text,map)=>text.replace(/\b[A-Za-z0-9_]+\b/g,w=>map[w]||w);
 need(amsBody===common+middle+rename(tail,{v39:"ams_maximum"}),"entire normal and AMS bodies differ only in the precise declared four calls and sqrt argument");
 const tailMap={v0:"factor_tail_mem",v5:"factor_tail_aux",v9:"factor_tail_c24",v34:"factor_tail_avg",v44:"factor_tail_bc1",v45:"factor_tail_lr",v6:"factor_tail_addr",v7:"factor_tail_old",v39:"factor_tail_var"};
 const amsMap={v0:"factor_ams_mem",v4:"factor_ams_index",v39:"factor_ams_var",ams_node:"factor_ams_node",ams_addr:"factor_ams_addr",ams_previous:"factor_ams_previous",ams_maximum:"factor_ams_maximum",ams_written:"factor_ams_written"};
 const helper="adam_f32_element_capacity_r46_v1";
 const helperText=`fn ${helper}(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64,capacity_ams_node:u64,capacity_ams_flag:u64) -> (u64) effects(read,write,trap) entry(b0)
block b0(v0:mutbuf,v1:u64,v2:u64,v3:u64,v4:u64,v5:u64,capacity_ams_node:u64,capacity_ams_flag:u64)
${common}  capacity_zero:u64 = const() {"value":0}
  capacity_ams_enabled:bool = compare.ne(capacity_ams_flag,capacity_zero)
  branch capacity_ams_enabled factor_ams(v0,v4,v39,capacity_ams_node,v6,v7,v5,v9,v34,v44,v45) factor_tail(v0,v5,v9,v34,v44,v45,v6,v7,v39)
block factor_ams(factor_ams_mem:mutbuf,factor_ams_index:u64,factor_ams_var:u64,factor_ams_node:u64,factor_ams_paramaddr:u64,factor_ams_old:u64,factor_ams_aux:u64,factor_ams_c24:u64,factor_ams_avg:u64,factor_ams_bc1:u64,factor_ams_lr:u64)
${rename(middle,amsMap)}  jump factor_tail(factor_ams_mem,factor_ams_aux,factor_ams_c24,factor_ams_avg,factor_ams_bc1,factor_ams_lr,factor_ams_paramaddr,factor_ams_old,factor_ams_maximum)
block factor_tail(factor_tail_mem:mutbuf,factor_tail_aux:u64,factor_tail_c24:u64,factor_tail_avg:u64,factor_tail_bc1:u64,factor_tail_lr:u64,factor_tail_addr:u64,factor_tail_old:u64,factor_tail_var:u64)
${rename(tail,tailMap)}end
`;
 const normalAfter=normalLines.slice(0,2).join("\n")+`\n  adam_capacity_zero:u64 = const() {"value":0}
  adam_capacity_result:u64 = call(v0,v1,v2,v3,v4,v5,adam_capacity_zero,adam_capacity_zero) {"function":"${helper}"}
  ret(adam_capacity_result)
end
`;
 const amsAfter=amsLines.slice(0,2).join("\n")+`\n  adam_capacity_one:u64 = const() {"value":1}
  adam_capacity_result:u64 = call(v0,v1,v2,v3,v4,v5,ams_node,adam_capacity_one) {"function":"${helper}"}
  ret(adam_capacity_result)
end
`;
 const invert=m=>Object.fromEntries(Object.entries(m).map(([a,b])=>[b,a]));
 const newTail=rename(tail,tailMap),newMiddle=rename(middle,amsMap);
 need(common+rename(newTail,invert(tailMap))===normalBody,"entire normal path byte reconstruction");
 need(common+rename(newMiddle,invert(amsMap))+rename(newTail,{...invert(tailMap),factor_tail_var:"ams_maximum"})===amsBody,"entire AMS path byte reconstruction");
 const proof={schema:"heptatorch.adam-f32-capacity-source-donor-proof.r46.v1",status:"PASS_SOURCE_EQUIVALENCE_COLD_AND_BEHAVIOR_PENDING",prefix_rank:{all_source_lines_parsed:true,unchanged_function_ABI:true,entry_and_all_group_branches_unchanged:true,complete_u64_group_intervals:intervals,offset_range:[0,511],all8192_distinct_group_offset_pairs_equal:true,original128_constant_popcounts_recomputed_from_complete_SWAR_source:true,original_popcount_function_body_unmodified:true,removed_calls_effect_free_and_nontrapping:true,old_static_popcount_calls:8,new_static_popcount_calls:1,group_rows:rows,maximum_packed_prefix:Math.max(...rows.flatMap(x=>x.prefixes)),complete_quotient_output_values:outputs,arbitrary_u64_domain_argument:"The unchanged entry maps every index to (index >> 9, index & 511). The full original group partition is preserved, with every group >= 15 selecting the last row. Both leaves ignore the group argument. All 16 x 512 quotient pairs therefore cover every u64 input exactly; the exact HIA integer source interpreter returns identical correction codes for all 8192 pairs."},element_factoring:{unchanged_original_normal_ABI:true,unchanged_original_AMS_ABI:true,new_shared_helper:helper,complete_original_normal_body_reconstructed:true,complete_original_AMS_body_reconstructed:true,original_opaque_call_order_arguments_and_return_preserved_on_both_paths:true,original_mutbuf_aliasing_and_early_traps_preserved_by_call_order:true,original_floating_operations_and_order_unchanged:true,new_helper_signature_parameters:8,maximum_new_helper_block_parameters:11,all_old_generic_math_bodies_unchanged:true,stack_and_resource_admission_pending:true},native_or_Torch_executed:false,measured_image_savings:null,behavioral_passes_inherited:0,full_pytorch_rewrite_complete:false};
 return{originals:{"adam_f32_rsqrt_correction_r46_v1":original,"adam_scalar66_f32_element":normal,"adam_scalar66_f32_amsgrad_element":ams,"adam_f32_rsqrt_popcount_r46_v1":pop},replacements:{"adam_f32_rsqrt_correction_r46_v1":corrected,"adam_scalar66_f32_element":normalAfter,"adam_scalar66_f32_amsgrad_element":amsAfter},new_functions:{[helper]:helperText},proof};
}