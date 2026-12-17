/* Read-only whole-source review. No native compiler, HIA execution, or timing. */
function inspect(original, parent, candidate, primary, sha256) {
  const need=(ok,m)=>{if(!ok)throw new Error(m)};
  const pin=s=>({bytes:s.length,sha256:sha256(s)});
  const expected=[
    [original,307121,"7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"],
    [parent,307129,"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"],
    [candidate,307808,"10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c"]];
  for(const [s,n,h]of expected)need(s.length===n&&sha256(s)===h,"entire fixed source");
  const inventory=s=>{
    const rows=Array.from(s.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm),m=>[m[1],m[0]]);
    need(rows.length===44&&new Set(rows.map(r=>r[0])).size===44,"whole unique44");
    need(rows.every((r,i)=>r[0]==="f"+i),"all44 in original order");
    return Object.fromEntries(rows);
  };
  const before=inventory(parent), after=inventory(candidate);
  const changed=Object.keys(before).filter(n=>before[n]!==after[n]);
  need(JSON.stringify(changed)==='["f8"]',"current candidate changes only f8");
  need(candidate.split(after.f8).length===2&&candidate.replace(after.f8,before.f8)===parent,"whole f8 inverse");
  const f=before.f41;
  need(f===after.f41&&f.length===6086&&sha256(f)==="ba2b6e8aa028d408e5f876a445f1b3e47d8464a28b9269bdb74c8731191e97fb","complete unchanged f41");
  const blocks=Object.fromEntries(Array.from(f.matchAll(/^block (b\d+)\([^\n]*\n[\s\S]*?(?=^block |^end\n)/gm),m=>[m[1],m[0]]));
  const pairs=[
    {block:"b8",argument:"v148",divisor:"v167",quotient:"v168",remainder:"v174"},
    {block:"b18",argument:"v339",divisor:"v342",quotient:"v343",remainder:"v349"}
  ];
  for(const p of pairs) {
    const b=blocks[p.block];
    need(b.split("\n")[0].includes(p.argument+":u64"),"explicit u64 block argument");
    need(b.includes("  "+p.divisor+':u64 = const() {"value":8}\n'),"literal positive eight");
    need(b.includes("  "+p.quotient+":u64 = int.div.checked("+p.argument+","+p.divisor+")\n"),"exact checked quotient");
    need(b.includes("  "+p.remainder+":u64 = int.rem.checked("+p.argument+","+p.divisor+")\n"),"exact checked remainder");
    need(b.endsWith("\n")&&b.includes("  branch "),"complete branch and outgoing SSA retained");
  }
  const direct=n=>[...new Set(Array.from(before[n].matchAll(/\{"function":"(f\d+)"\}/g),m=>m[1]))];
  const closure=new Set(),todo=["f41"];
  while(todo.length){const n=todo.pop();if(closure.has(n))continue;need(before[n],"closed callee");closure.add(n);todo.push(...direct(n));}
  need(!closure.has("f8"),"no global_find in f41 complete call closure");
  const primaryPins={
    "hepta/hia_opcodes.py":[20723,"05d09dad1057b9a929389ac80de1fddf533652e63160434ace41818c22f0289b"],
    "hepta/hia_program.py":[45247,"76a222745e13fe29825a661be206243f137ada7b57292b07ab7513a40146fb92"],
    "hepta/hia_program_native.py":[52188,"84f0ac31384218c0e9f3f0adb41f5551ce3aa6cf84ebec3a5eb70416a021d81a"],
    "hepta/hia_machine_x64.py":[15167,"545b1f8a1a302cb70d30e6432af2b565c9a787454f5286c467fe1a7f0bbaa121"]
  };
  need(JSON.stringify(Object.keys(primary).sort())===JSON.stringify(Object.keys(primaryPins).sort()),"whole primary population");
  for(const [name,[n,h]]of Object.entries(primaryPins))need(primary[name].length===n&&sha256(primary[name])===h,"whole fixed primary "+name);
  need(primary["hepta/hia_opcodes.py"].includes('for operator in ("div", "rem", "shl", "shr"):')&&
       primary["hepta/hia_opcodes.py"].includes('("integer", "=0"), ("=0",)')&&
       primary["hepta/hia_program.py"].includes('signed = typ.startswith("i")')&&
       primary["hepta/hia_program_native.py"].includes('c.xor("rdx", "rdx"); c.div("rcx")')&&
       primary["hepta/hia_program_native.py"].includes('else "sar" if typ.startswith("i") else "shr"')&&
       primary["hepta/hia_program_native.py"].includes('{"and": "and_", "or": "or_", "xor": "xor"}'),
       "typed unsigned primary lowering branches");
  const max=(1n<<64n)-1n, values=new Set();
  for(let k=0n;k<=64n;k++){
    const p=1n<<k;for(const d of [-1n,0n,1n])if(p+d>=0n&&p+d<=max)values.add(String(p+d));
  }
  const qs=[0n,1n,2n,127n,128n,8191n,8192n,(1n<<30n)-1n,1n<<30n,(1n<<60n)-1n,1n<<60n,(1n<<61n)-1n];
  for(const q of qs)for(let r=0n;r<8n;r++)values.add(String(q*8n+r));
  for(const v of values){const x=BigInt(v);need(x>=0n&&x<=max&&x/8n===(x>>3n)&&x%8n===(x&7n),"exact bounded arithmetic witness");}
  return {
    schema:"heptatorch.prior.linker-f41-source-review.v1",
    status:"PASS_READ_ONLY_SOURCE_AND_U64_ARGUMENT",
    sources:{original:pin(original),image16_parent:pin(parent),current_f8_candidate:pin(candidate),complete_f41:pin(f)},
    current_f8_whole_inverse:true,other43_complete_functions_unchanged:true,
    direct_calls:direct("f41"),complete_call_closure:[...closure].sort((a,b)=>+a.slice(1)-b.slice(1)),
    repeated_global_lookup_in_f41:false,
    recommendation:{
      implementation_started_by_this_review:false,only_function:"f41",
      replacements:pairs.map(p=>({...p,replace_quotient:"logical unsigned right shift by literal u64 3",
                                  replace_remainder:"bit.and with literal u64 7",complete_block_sha256:sha256(blocks[p.block])})),
      all_memory_operations_order_and_operands_preserved:true,all_control_flow_and_outgoing_ssa_preserved:true,
      complete_other43_functions_must_remain_byte_identical:true,
      no_workspace_capacity_or_layout_change:true,no_deadline_change:true,
      do_not_also_hoist_text_plus_end:true
    },
    full_u64_argument:{
      domain:["0","18446744073709551615"],
      decomposition:"Every unsigned 64-bit x has unique x=8q+r with 0<=q<=2^61-1 and 0<=r<=7.",
      quotient:"The logical unsigned right shift by three removes exactly the three low bits, leaving q=floor(x/8).",
      remainder:"The mask 7 selects exactly those three low bits, leaving r=x mod 8.",
      original_traps:"The divisor is the positive literal 8. Unsigned div/rem have neither zero-divisor nor signed-min/-1 overflow in this domain.",
      replacement_traps:"The shift count is literal 3<64; the mask has no arithmetic trap.",
      address_and_memory_traps:"Exactly equal quotient/remainder preserve every subsequent address and read/write/trap order, including inputs which fail a later buffer access.",
      primary_typing:"The full f41 block arguments and results are u64. The fixed opcode catalog requires same-type operands and result.",
      finite_witnesses_are_not_the_universal_proof:true,
      finite_bigint_witnesses:values.size
    },
    primary_sources:{repository:"TrillionniumFoundation/Hepta",commit:"f33d8da316de8fdf27b504371f1a5310997ff548",
      locked_by:"HeptaTorch/compatibility/hia-toolchain-lock.json",
      files:Object.fromEntries(Object.entries(primaryPins).map(([n,[bytes,sha256]])=>[n,{bytes,sha256}]))},
    performance:{
      source_level_removed_operations:"Two checked div/rem operations for each phase0 decoded instruction and each phase1 branch target.",
      actual_native_code_and_speed_not_measured:true,
      existing_compiler_may_already_optimize_requires_real_inspection:true
    },
    HIA_executed:false,Torch_executed:false,native_executed:false,
    numerical_qualification_transferred:false,full_pytorch_rewrite_complete:false
  };
}
