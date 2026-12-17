function reviewF41(inputs, hash) {
  const need=(x,m)=>{if(!x)throw Error(m);};
  const pin=s=>({bytes:s.length,sha256:hash(s)});
  const functions=s=>Object.fromEntries([...s.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  const {parent,basis,candidate,producer}=inputs;
  need(pin(parent).sha256==="10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c","fixed complete parent");
  need(pin(basis).sha256==="ba2b6e8aa028d408e5f876a445f1b3e47d8464a28b9269bdb74c8731191e97fb","fixed entire basis");
  need(pin(candidate).sha256==="5a0f8828f441a60fcde5e52f9e085f63b24f90622da13043a062b17de5fa0676","fixed replacement");
  const edits=[
    ['  v167:u64 = const() {"value":8}\n','  v167:u64 = const() {"value":3}\n'],
    ['  v168:u64 = int.div.checked(v148,v167)\n','  v168:u64 = int.shr.checked(v148,v167)\n'],
    ['  v174:u64 = int.rem.checked(v148,v167)\n','  v419:u64 = const() {"value":7}\n  v174:u64 = bit.and(v148,v419)\n'],
    ['  v342:u64 = const() {"value":8}\n','  v342:u64 = const() {"value":3}\n'],
    ['  v343:u64 = int.div.checked(v339,v342)\n','  v343:u64 = int.shr.checked(v339,v342)\n'],
    ['  v349:u64 = int.rem.checked(v339,v342)\n','  v420:u64 = const() {"value":7}\n  v349:u64 = bit.and(v339,v420)\n']
  ];
  let emitted=basis;
  for(const [a,b] of edits){need(emitted.split(a).length===2,"one instruction");emitted=emitted.replace(a,b);}
  need(emitted===candidate,"complete actual f41 equals all six independent edits");
  let restored=candidate;for(const [a,b]of [...edits].reverse()){need(restored.split(b).length===2,"unique inverse");restored=restored.replace(b,a);}
  need(restored===basis,"whole original f41 inverse");
  const old=functions(parent);need(Object.keys(old).length===44&&old.f41===basis,"entire parent population");
  const source=parent.replace(basis,candidate),now=functions(source);
  need(source.length===307858&&hash(source)==="08378601db48ce557533578c89dbd879117124fa61bc4520aec690973c46049f","whole candidate");
  need(source.replace(candidate,basis)===parent,"entire parent inverse including nonfunction bytes");
  const changed=Object.keys(old).filter(n=>old[n]!==now[n]);need(JSON.stringify(changed)==='["f41"]',"all other43 functions");
  for(const n of ["v419","v420"])need(!new RegExp("\\b"+n+"\\b").test(basis),"fresh local SSA");
  const oldUses={v167:[],v342:[]};
  for(const n of Object.keys(oldUses)){oldUses[n]=basis.split("\n").filter(s=>new RegExp("\\b"+n+"\\b").test(s));need(oldUses[n].length===3,"only declaration/div/rem uses");}
  const calls=s=>[...s.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]);
  need(JSON.stringify(calls(basis))===JSON.stringify(calls(candidate)),"all call order unchanged");
  return {schema:"heptatorch.prior.linker-f41-actual-implementation-review.v1",status:"PASS_EXACT_ACTUAL_F41_SOURCE_INVERSE_REVIEW_ONLY",
    parent:pin(parent),source:pin(source),basis:pin(basis),replacement:pin(candidate),producer:pin(producer),
    whole_function_inverse:true,whole_source_inverse:true,unchanged_functions:43,changed_functions:changed,textual_edits:6,
    complete_old_divisor_uses:oldUses,new_local_SSA:["v419","v420"],
    semantic_argument:{domain:"all unsigned64 values, including invalid downstream buffer offsets",
      quotient:"x=8*q+r, 0<=r<8, implies q=x>>3",remainder:"r=x&7",
      original_division_cannot_trap:"literal positive divisor8",new_shift_cannot_trap:"literal count3 below64",
      original_load_store_and_branch_order_preserved:true,new_constants_are_nontrapping:true,
      primary_unsigned_opcode_compiler_evidence:"reports/prior_linker_f41_source_review_v1/review.json at5b66410048fabc1f929afb381fe6f8ed5f8fe0d6"},
    native_executed_by_reviewer:false,performance_measured_by_reviewer:false,full_pytorch_rewrite_complete:false};
}
function reviewFour(inputs, hash) {
  const need=(x,m)=>{if(!x)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const pin=s=>({bytes:s.length,sha256:hash(s)});
  const parseFunctions=s=>Object.fromEntries([...s.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  function blocks(body){return Object.fromEntries([...body.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end)/gm)].map(m=>[m[1],{name:m[1],params:m[2]?m[2].split(","):[],lines:m[3].trimEnd().split("\n"),text:m[0]}]));}
  function symbolic(block) {
    const values={},calls=[],writes=[];let branch=null,jump=null,ret=null;
    for(const p of block.params){const n=p.split(":")[0];values[n]=n.slice(block.name.length+1);}
    for(const line of block.lines){
      let m=line.match(/^  (?:([A-Za-z_]\w*)(?::\w+)?|_) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
      if(m){const args=m[3]?m[3].split(",").map(x=>{need(x in values,"declared symbolic use "+x);return values[x];}):[];const meta=m[4]?JSON.parse(m[4]):null;
        let value;
        if(m[2]==="const")value=meta.value;
        else if(m[2]==="call"){value=["call",meta.function,...args];calls.push({name:meta.function,args});if(meta.function==="putw")writes.push(args);}
        else value=[m[2],...args];
        if(m[1]&&m[1]!=="_"){need(!(m[1] in values),"unique symbolic SSA");values[m[1]]=value;}continue;
      }
      m=line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
      if(m){branch={condition:values[m[1]],yes:m[2],yes_args:m[3]?m[3].split(",").map(x=>values[x]):[],no:m[4],no_args:m[5]?m[5].split(",").map(x=>values[x]):[]};continue;}
      m=line.match(/^  jump (\w+)\(([^)]*)\)$/);if(m){jump={to:m[1],args:m[2]?m[2].split(",").map(x=>values[x]):[]};continue;}
      m=line.match(/^  ret\(([^)]*)\)$/);if(m){ret=values[m[1]];continue;}
      throw Error("unsupported complete symbolic block line "+line);
    }
    return {values,calls,writes,branch,jump,ret};
  }
  function structure(kernel) {
    const f=parseFunctions(kernel),p=blocks(f.quadleaf2895_plan),d=blocks(f.quadleaf2895_decode);
    need(Object.keys(f).length===9,"complete9 authored functions");
    const alloc=symbolic(p.allocate),st=symbolic(p.store);
    need(same(alloc.calls.filter(x=>x.name==="alloc"),[{name:"alloc",args:["s",160]}]),"one160-byte allocation");
    const g=["call","interleaf2876_gcd","a","b"];
    const count=["int.mul.wrap",["int.mul.wrap",["int.mul.wrap","m","n"],"k"],"l"];
    const fields=[67,"a","m","u","b","n","v","c","k","w","d","l","t",g,["int.div.checked","b",g],"inverse","available",count,0,0];
    const addr=n=>n===0?"plan":["int.add.wrap","plan",n];
    const field=n=>["call","getw","s",addr(n)];
    need(same(st.writes,fields.map((v,i)=>["s",addr(i*8),v])),"complete20 field offsets and payloads");
    const pair=symbolic(d.pair),destination=symbolic(d.destination),plane=symbolic(d.plane),outer=symbolic(d.outer),inner=symbolic(d.inner);
    const pairArgs=[["int.sub.wrap","offset","at"],...[8,16,24,32,40,48,104,112,120].map(field),"elements"];
    need(same(pair.calls.filter(x=>x.name==="trileaf2885_pair_decode"),[{name:"trileaf2885_pair_decode",args:pairArgs}]),"all11 unchanged pair decoder operands and exact stored fields");
    const target=["int.add.wrap",["int.add.wrap",["int.sub.wrap","pair",1],["int.mul.wrap","z",field(72)]],["int.mul.wrap","j",field(96)]];
    need(same(destination.branch,{condition:["compare.lt",target,"elements"],yes:"done",yes_args:[target],no:"no",no_args:[]}),"exact canonical destination and bound");
    const at=["int.add.wrap",["int.mul.wrap","z",field(56)],["int.mul.wrap","j",field(80)]];
    need(same(plane.branch.condition,["compare.ge","offset",at])&&plane.branch.yes==="pair"&&plane.branch.no==="next_z","subtraction only on offset>=plane");
    need(same(outer.branch.condition,["compare.lt","j",field(88)])&&outer.branch.yes==="inner"&&outer.branch.no==="no","exact fourth-axis loop extent");
    need(same(inner.branch.condition,["compare.lt","z",field(64)])&&inner.branch.yes==="plane"&&inner.branch.no==="next_j","exact third-axis loop extent");
    need(same(symbolic(d.next_z).jump,{to:"inner",args:["s","plan","offset","elements","j",["int.add.wrap","z",1]]}),"unit third-axis increment and original args");
    need(same(symbolic(d.next_j).jump,{to:"outer",args:["s","plan","offset","elements",["int.add.wrap","j",1]]}),"unit fourth-axis increment and original args");
    need(same(symbolic(d.done).ret,["int.add.wrap","destination",1]),"nonzero logical-index-plus-one return");
    const callRows=Object.fromEntries(Object.entries(f).map(([n,b])=>[n,[...b.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1])]));
    need(callRows.quadleaf2895_pair_collision.length===0,"pure collision solver has zero calls");
    for(const n of Object.keys(f).filter(n=>n!=="quadleaf2895_plan"))need(!callRows[n].some(c=>["putw","alloc","typed_store","hold_release","bump_version"].includes(c)),"read-only new helper or wrapper");
    need(callRows.quadleaf2895_plan.filter(n=>n==="alloc").length===1&&callRows.quadleaf2895_plan.filter(n=>n==="putw").length===20,"complete allocation and write census");
    const blockRows=Object.entries(f).flatMap(([n,b])=>Object.values(blocks(b)).map(v=>({function:n,block:v.name,params:v.params.length})));
    need(blockRows.every(x=>x.params<=16),"every emitted block within16 parameters");
    return {plan_fields:fields.map((value,i)=>({byte_offset:i*8,value})),decoder_pair_operands:pairArgs,complete_new_call_inventory:callRows,
      emitted_blocks:blockRows.length,maximum_block_parameters:Math.max(...blockRows.map(x=>x.params)),exact_plan_and_decoder_field_relation:true};
  }
  need(hash(inputs.generator)==="1d19c94fb56999e44a423a05a864deeef5096680b635467a64dac94e9d7f8cb9","exact whole generator");
  need(hash(inputs.kernel)==="660d43722de5e2f3f699562df961b634eb638645c297af14d21cd70db8bc68d5","exact whole actual kernel");
  const checked=structure(inputs.kernel),mutants=[
    ["plan allocation size", 'v170:u64 = const() {"value":160}','v170:u64 = const() {"value":152}'],
    ["stored third-axis output weight","call(store_s,v211,store_w)","call(store_s,v211,store_t)"],
    ["pair output weight field",'v482:u64 = const() {"value":24}','v482:u64 = const() {"value":32}'],
    ["third-axis destination weight field",'v507:u64 = const() {"value":72}','v507:u64 = const() {"value":96}']
  ],controls=[];
  for(const [label,before,after]of mutants){need(inputs.kernel.split(before).length===2,"one semantic mutant anchor");let error=null;try{structure(inputs.kernel.replace(before,after));}catch(e){error=String(e);}need(error!==null,"semantic mutant rejected after skipping outer whole-kernel pin");controls.push({label,rejected:true,bypass_outer_kernel_pin:true,error});}
  return {schema:"heptatorch.prior.actual-four-axis2904-source-interface-review.v1",status:"PASS_COMPLETE_ACTUAL_PLAN_DECODER_FIELD_RELATION_REVIEW_ONLY",
    generator:pin(inputs.generator),kernel:pin(inputs.kernel),fixed_git_commit:"1403bfc7cc57c2591d90bdf6f7c55bd6b775808e",
    ...checked,negative_controls:controls,
    manually_inspected_geometry_and_integer_invariants:{sorting:"five-comparator sorting network keeps extent/stride/output-weight triples together; two smallest axes become k/l",
      pair_orientation:"m<=b/g after optional a/b,m/n,u/v swap",planes:"k*l<=sqrt(262144)=512",
      differences:"j=0,z=k..2(k-1), then j=1..l-1,z=0..2(k-1), with signed difference z-(k-1)",
      zero_absolute_difference_is_collision:true,shifted_target_le_full_span:true,
      all_count_products_preceded_by_division_guards:true,geometry_span_room_subtraction_uses_strict_span_invariant:true,
      R_subtraction_branches_before_unsigned_difference:true,modular_product_strictly_below_2pow58:true,
      allocation_recomputes_only_pure_gcd_of_unchanged_SSA_values:true},
    prior_independent_integer_model:"reports/prior_four_active_axis_integer_model_v1/report.json at3d657ce1c28dfc10a6bcaa1c9fbcac914a787bdb",
    scope:{actual_HIA_kernel_read:true,source_interface_symbolic_checks:true,Tensor_values_computed:false,native_executed_by_reviewer:false,
      arbitrary_corrupted_plan_validation_claimed:false,internal_original_complete_geometry_and_output_allocator_required:true,
      original_owner_transaction_rollback_remains_required:true,full_pytorch_rewrite_complete:false}};
}