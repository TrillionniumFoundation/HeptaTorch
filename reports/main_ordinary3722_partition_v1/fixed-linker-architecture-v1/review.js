function reviewFixedNativePartialLinkArchitecture(input, identity) {
  const checks = [];
  const need = (ok, label) => { checks.push({label,pass:!!ok}); if (!ok) throw Error("fixed native link architecture: " + label); };
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const pin = (raw,want,label) => need(typeof raw==="string" && same(identity(raw),{bytes:want.bytes,sha256:want.sha256}),"whole bytes " + label);
  const source = path => { const r=input.complete_fixed_sources[path]; need(!!r && typeof r.content==="string","complete source "+path); return r.content; };
  const contract=JSON.parse(input.complete_current_native_contract);
  pin(input.complete_current_native_contract,input.current_native_contract_identity,"native contract");
  const upstream=JSON.parse(source("upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json"));
  const received=[];
  for (const [key,row] of Object.entries(input.complete_fixed_sources)) {
    pin(row.content,row,key);
    if (row.repository==="TrillionniumFoundation/Hepta") {
      need(row.ref===input.upstream_commit && (row.path==="docs/HIA_SELFHOST_CORE_SUPPORT.json" ? row.bytes===171295 && row.sha256==="8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c" : upstream.source_identity.files[row.path]===row.sha256),"fixed upstream source "+key);
    } else {
      need(row.repository==="TrillionniumFoundation/HeptaTorch" && row.ref===input.baseline_commit,"fixed repository "+key);
      need(same(contract.base_inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"original native base-input pin "+key);
    }
    received.push({key,repository:row.repository,ref:row.ref,path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256});
  }
  need(received.length===37,"all37 exact fixed source inputs");
  const original=source("tools/current_runtime/entropy_linker/source/linker.hepta");
  const current=input.complete_current_linker_HIA;
  pin(original,{bytes:307121,sha256:"7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"},"original complete linker HIA");
  pin(current,{bytes:307129,sha256:"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"actual image16 complete linker HIA");
  const hia = raw => {
    const matches=[...raw.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];
    need(matches.length===44 && new Set(matches.map(m=>m[1])).size===44,"complete unique44 HIA functions");
    return matches.map(m=>({name:m[1],offset:m.index,body:m[0],...identity(m[0])}));
  };
  const before=hia(original),after=hia(current);
  const byH=new Map(after.map(r=>[r.name,r]));
  const helper=source("tools/current_runtime/linker_image16_v1/source.py");
  const edits=[...helper.matchAll(/^    \("(f\d+)", "(v\d+)", (\d+), (\d+), "([^"]+)"\),$/gm)].map(m=>({function:m[1],variable:m[2],original:Number(m[3]),replacement:Number(m[4]),purpose:m[5]}));
  need(same(edits,input.exact_nine_current_linker_edits) && edits.length===9,"exact original nine capacity edits");
  let rebuilt=original;
  const changed=[];
  for (const b of before) {
    let body=b.body;
    for (const e of edits.filter(x=>x.function===b.name)) {
      const a="  "+e.variable+':u64 = const() {"value":'+e.original+"}\n";
      const z="  "+e.variable+':u64 = const() {"value":'+e.replacement+"}\n";
      need(body.split(a).length===2 && !body.includes(z),"unique original constant "+b.name+"."+e.variable);
      body=body.replace(a,z);
    }
    need(body===byH.get(b.name).body,"entire current function "+b.name);
    if(body!==b.body){need(rebuilt.split(b.body).length===2,"unique full replacement "+b.name);rebuilt=rebuilt.replace(b.body,body);changed.push(b.name);}
  }
  need(rebuilt===current && same(changed,["f0","f1","f5"]),"whole current source reconstruction and only three changed functions");
  let inverse=current;
  for (const n of [...changed].reverse()) inverse=inverse.replace(byH.get(n).body,before.find(r=>r.name===n).body);
  need(inverse===original,"whole source inverse without modifying current source");

  const authoring=source("tools/current_runtime/entropy_linker/source/linker-authoring.txt");
  const am=[...authoring.matchAll(/^def (\w+)\([^\n]*\n/gm)];
  need(am.length===44,"all44 complete authoring functions");
  const af=am.map((m,i)=>({name:m[1],offset:m.index,body:authoring.slice(m.index,i+1<am.length?am[i+1].index:authoring.length)}));
  const byA=new Map(af.map(r=>[r.name,r])), nameMap=new Map(af.map((r,i)=>[r.name,"f"+i]));
  const fullFunctionIndex=[];
  for(let i=0;i<44;i++){
    const a=af[i],h=after[i];
    need(h.name==="f"+i,"original generation order "+a.name);
    const ac=[...new Set([...a.body.matchAll(/\b([A-Za-z_][A-Za-z0-9_]*)\(/g)].map(m=>m[1]).filter(n=>nameMap.has(n)&&n!==a.name).map(n=>nameMap.get(n)))].sort();
    const hc=[...new Set([...h.body.matchAll(/call\([^\n]*\) \{"function":"(\w+)"\}/g)].map(m=>m[1]))].sort();
    need(same(ac,hc),"entire direct call-set correspondence "+a.name);
    fullFunctionIndex.push({authoring_name:a.name,HIA_name:h.name,authoring:{offset:a.offset,...identity(a.body)},HIA:{offset:h.offset,bytes:h.bytes,sha256:h.sha256},complete_direct_HIA_callees:hc});
  }
  const evidence=[];
  function has(name,needle,label) {
    const a=byA.get(name), at=a.body.indexOf(needle);
    need(at>=0,label);
    evidence.push({label,authoring_name:name,HIA_name:nameMap.get(name),authoring_offset:a.offset+at,exact_text:needle});
  }
  const nativeChecks=[
    ["link","count > 64","original64 input object gate"],
    ["objects","count > 4096 - get(w, 8)","4096 total section records"],
    ["objects","extent // 24 > 32768 - get(w, 16)","32768 total symbol records"],
    ["read_symbol","if get(w, 24) >= 8192:","8192 global symbol records"],
    ["relocate_one","if get(w, 32) >= 32768:\n            return 0","hard32768 relocation count before allocation"],
    ["relocate_one","p = 1572864 + get(w, 32) * 24\n        put(w, p, patch)\n        put(w, p + 8, width)\n        put(w, p + 16, value)\n        put(w, 32, get(w, 32) + 1)","exact24-byte patch records and counter increment"],
    ["link","patch = 1572864 + i * 24\n        write(o, get(w, patch), get(w, patch + 16), get(w, patch + 8))","complete patch application in final output"],
    ["relocate_one","if kind != 0:","R_NONE ignored by generic resolver only"],
    ["relocate_one","if kind != 2 and kind != 4 and kind != 10 and kind != 11:","generic resolver kind inventory"],
    ["relocate_one","value = value - (4194304 + patch)","final PC-relative S+A-P"],
    ["relocate_one","if kind == 10 and value > 4294967295:","unsigned32 relocation fit"],
    ["relocate_one","value > 2147483647 and value < 18446744071562067968","signed32 relocation fit"],
    ["module_layout","get(w, record + 24) != 9","canonical nine-section ABI3 object"],
    ["module_layout","count > 256 or functions < count or functions > 256","per-object256 interface/function gate"],
    ["module_layout","uint(s, relocation + 8, 4) != 4 or uint(s, relocation + 16, 8) != 18446744073709551612","actual canonical module relocs only kind4/addend-4"],
    ["module_layout","symbol < exports + 2 or symbol >= count + 2","relocations only name declared imports"],
    ["module_layout","byte(s, pos + 64 + offset - 1) != 232 or uint(s, pos + 64 + offset, 4) != 0","each unresolved imported call is original E8/zero operand"],
    ["module_links","if found == 0:\n                return 0","every declared import needs a global definition"],
    ["module_links","while j < 192:\n                if uint(s, imported + j, 8) != uint(s, target + j, 8):","complete imported/exported ABI equality"],
    ["module_links","store(w, 13107200 + object * 64 + provider - 1, 1)","declared import-to-provider module matrix"],
    ["module_contracts","return module_graph(w)","module DAG is an actual linker gate"],
    ["module_graph","while step < count:","module DAG bounded readiness passes"],
    ["module_graph","byte(w, 13107200 + object * 64 + target) != 0 and get(w, 13111296 + target * 8) == 0","all module providers required before admission"],
    ["module_graph","if pending == 0:\n            return 1\n        step = step + 1\n    return 0","actual module cycle rejection"],
    ["stack_contracts","byte(w, 13107200 + object * 64 + provider) != 0 and get(w, 13243904 + provider * 8) == 0","stack costs also need module DAG order"],
    ["stack_contracts","if pending == 0:\n            return 1\n        step = step + 1\n    return 0","second real rejection if module cycle remains"],
    ["stack_unit_cost","if value == 0:\n                return 0","imported stack costs must already exist"],
    ["stack_unit_cost","if color == 1:\n                            return 0","local machine-call cycle rejected"],
    ["stack_code_valid","if start != end or within(text_size, start, size) == 0:","defined function machine spans are contiguous"],
    ["stack_helper_bytes","if expected != size:\n        return 0","one canonical trailing helper set only"],
    ["stack_machine_calls","if text_size > 1048576:","1MiB actual per-object text gate"],
    ["stack_machine_calls","if flags != 0 and flags != 2 and flags != 3:","exact helper flags domain"],
    ["stack_machine_calls","if get(w, 13394008) != get(w, 13393952):","every relocation bound to a decoded call"],
    ["stack_machine_calls","if byte(s, matrix + i) != byte(w, 13252608 + i):","complete machine calls equal declared stack matrix"],
    ["stack_bind_call","if uint(s, at + 64 + target * 64 + 40, 8) != 1:","relocated calls must name imported rows"],
    ["stack_bind_call","target = stack_target_function(s, w, offset)","nonrelocated calls bind exact local function starts"],
    ["link","if name != 4 or uint(s, 32, 4) != 1885697139:","fixed session entry step"],
    ["module_entry","if uint(s, name, 4) == 1936682083 and byte(s, name + 4) == 101:","fixed close entry required"],
    ["objects","uint(s, pos + 16, 8) != 4299030529","input exact ET_REL/x86_64/version tuple"],
    ["headers","write(o,16,4299030530,8)","output exact ET_EXEC/x86_64/version tuple"],
    ["headers","write(o,40,0,8)","output section table omitted"],
    ["headers","write(o,56,2,8)","two program headers and no section inventory"]
  ];
  for(const r of nativeChecks)has(...r);
  const h5=byH.get("f5").body;
  need(h5.includes('v472:u64 = const() {"value":32768}')&&h5.includes("v473:bool = compare.ge(v471,v472)")&&h5.includes("branch v473 b29("),"actual HIA relocation limit branch");
  need(h5.includes('v504:u64 = const() {"value":0}\n  ret(v504)')&&h5.includes('v603:u64 = const() {"value":1572864}')&&h5.includes('v606:u64 = const() {"value":24}'),"actual HIA limit failure and patch storage");
  need(h5.includes('v555:u64 = const() {"value":16777216}')&&h5.includes('v596:u64 = const() {"value":16777216}'),"actual relocated bitmap both accesses");
  need(byH.get("f25").body.includes('call(v66) {"function":"f24"}\n  ret(v69)'),"actual HIA module graph return is not merely authoring prose");
  need(byH.get("f0").body.includes('"function":"f25"')&&byH.get("f0").body.includes('"function":"f34"'),"both actual module and stack gates called");
  const lock=JSON.parse(source("tools/current_runtime/linker_image16_v1/native-lock.json"));
  need(lock.input_bytes===33554432&&lock.image_bytes===16777216&&lock.workspace_bytes===33554432&&lock.stack_bytes===8388608,"actual fixed input32 image16 workspace32 stack8 budgets");
  need(lock.native.bytes===450560&&lock.native.sha256==="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","exact current native linker identity");
  need(same(contract.linker,lock.native),"full original native contract uses this linker");
  const profile=JSON.parse(source("tools/stack_budget/profile.json"));
  need(profile.compiler.source_sha256==="f76f619d5011f06d2503fff6c6f5433cd60f29931ba3541cc41d8f2a22832e73"&&profile.compiler.aggregate_structure.source_bytes===490766,"final compiler HIA expected pin from full profile");
  need(profile.compiler.executable_sha256===contract.compiler.sha256&&contract.compiler.bytes===729088,"exact fixed native compiler");
  const cs=source("upstream/tools/generate_hia_selfhost.py");
  const cadd=source("tools/owned_modules/module_compiler_additions.txt");
  const cadapt=source("tools/owned_modules/build_module_compiler.py");
  const sadapt=source("tools/stack_budget/adapt.py");
  const ccap=source("tools/compiler-profile/adapt.py");
  const compilerEvidence=[];
  function cHas(path,needle,label){
    const raw=source(path),at=raw.indexOf(needle);need(at>=0,label);
    compilerEvidence.push({path,offset:at,exact_text:needle,label});
  }
  cHas("tools/compiler-profile/adapt.py",'"relative_relocations": 14336',"compiler14336 private fixup table is distinct from linker32768");
  cHas("tools/compiler-profile/adapt.py",'expanded_layout = layout(256, 2560, 14336, 256)',"fixed compiler capacity layout");
  cHas("upstream/tools/generate_hia_selfhost.py","if n >= MAX_RELOCATIONS:\n        return fail(w, 44)","compiler private fixup cap before write");
  cHas("upstream/tools/generate_hia_selfhost.py","FIXBASE + n * 24","compiler private24-byte fixup records");
  cHas("upstream/tools/generate_hia_selfhost.py","if kind != 3:","compiler deliberately defers external symbolic fixups");
  cHas("upstream/tools/generate_hia_selfhost.py","write4(o, at, pos - at - 4)","compiler resolves local function and branch displacements");
  cHas("upstream/tools/generate_hia_selfhost.py","emit8(o, w, 4299030529)","compiler original ET_REL header writer");
  cHas("tools/owned_modules/build_module_compiler.py","relocation(o, w, 3, x)","external function calls recorded as symbolic fixup3");
  cHas("tools/owned_modules/module_compiler_additions.txt","if get(w, record + 8) == 3:","only symbolic external calls written to ELF rela");
  cHas("tools/owned_modules/module_compiler_additions.txt","(get(w, target + 288) << 32) | 4","compiler emits type4 with actual symbol index");
  cHas("tools/owned_modules/module_compiler_additions.txt","emit8(o, w, 18446744073709551612)","compiler addend is signed -4");
  cHas("tools/owned_modules/module_compiler_additions.txt","module_relocations(o, w)","whole original interface emitter includes relocation table");
  cHas("tools/stack_budget/adapt.py","write4(o, 60, 262153)","ABI3 ninth section appended by exact original compiler adapter");
  cHas("tools/stack_budget/adapt.py","ordinary_codegen_and_all_owner_checks_unchanged","original compiler opcode/Owner paths retained by exact AST check");
  cHas("tools/stack_budget/compiler_additions.txt","1283072 + i * 256 + target","actual compiler stack matrix source");
  cHas("tools/stack_budget/compiler_additions.txt","emit8(o, w, helpers)","actual compiler fixed helper flags");
  cHas("tools/owned_modules/build_module_compiler.py","native_allocator_helpers(o, w)","private helper code appended by original compiler");
  const elfField=n=>({type:Number(BigInt(n)&65535n),machine:Number((BigInt(n)>>16n)&65535n),version:Number((BigInt(n)>>32n)&0xffffffffn)});
  const inputELF=elfField("4299030529"),outputELF=elfField("4299030530");
  need(inputELF.type===1&&inputELF.machine===62&&inputELF.version===1&&outputELF.type===2&&outputELF.machine===62&&outputELF.version===1,"exact numeric ELF tuples decoded from fixed source constants");
  const memory=[
    {name:"object_records",start:4096,count:64,stride:80},
    {name:"section_records",start:16384,count:4096,stride:48},
    {name:"symbol_records",start:262144,count:32768,stride:32},
    {name:"global_symbol_records",start:1310720,count:8192,stride:32},
    {name:"relocation_patch_records",start:1572864,count:32768,stride:24},
    {name:"symbol_interface_pointers",start:12582912,count:32768,stride:8},
    {name:"symbol_provider_numbers",start:12845056,count:32768,stride:8},
    {name:"module_import_matrix",start:13107200,count:64*64,stride:1},
    {name:"module_ready",start:13111296,count:64,stride:8},
    {name:"module_metadata_pointers",start:13111808,count:64,stride:8},
    {name:"stack_metadata_pointers",start:13112320,count:64,stride:8},
    {name:"per_object_function_costs",start:13112832,count:64*256,stride:8},
    {name:"stack_object_ready",start:13243904,count:64,stride:8},
    {name:"local_function_colors",start:13244416,count:256,stride:8},
    {name:"local_DFS_rows",start:13246464,count:256,stride:24},
    {name:"reconstructed_local_call_bits",start:13252608,count:8192,stride:1},
    {name:"instruction_boundaries",start:13260800,count:1048576/8,stride:1},
    {name:"local_function_ordinals",start:13391872,count:256,stride:8},
    {name:"machine_scan_context",start:13393920,count:96,stride:1},
    {name:"image16_relocation_overlap_bitmap",start:16777216,count:16777216,stride:1}
  ].map(r=>({...r,bytes:r.count*r.stride,end_exclusive:r.start+r.count*r.stride}));
  for(let i=0;i<memory.length;i++){
    need(memory[i].end_exclusive<=lock.workspace_bytes,"fixed workspace contains "+memory[i].name);
    if(i)need(memory[i-1].end_exclusive<=memory[i].start,"record extents do not overlap: "+memory[i].name);
  }
  const cap=memory.find(r=>r.name==="relocation_patch_records");
  need(cap.bytes===786432&&cap.end_exclusive===2359296,"32768 records occupy768KiB");
  const selected=["link","objects","read_symbol","relocations","relocate_one","headers","module_layout","module_symbols","module_links","module_graph","module_contracts","module_entry","stack_code_valid","stack_members","stack_layout","stack_unit_cost","stack_contracts","stack_relocation","stack_bind_call","stack_machine_calls","stack_helper_bytes"];
  const wholeSelected=selected.map(n=>{const a=byA.get(n),h=byH.get(nameMap.get(n));return{authoring_name:n,HIA_name:h.name,authoring:{offset:a.offset,...identity(a.body),body:a.body},HIA:{offset:h.offset,bytes:h.bytes,sha256:h.sha256,body:h.body}};});
  return {
    schema:"heptatorch.fixed-native.partial-link-architecture-review.v1",
    status:"PASS_FIXED_SOURCE_ARCHITECTURE_REVIEW_ONLY",
    baseline_commit:input.baseline_commit,upstream_commit:input.upstream_commit,
    complete_fixed_sources:received,current_linker:identity(current),current_linker_native:lock.native,
    compiler_expected_HIA:input.compiler_HIA_identity_expected_from_fixed_profile,compiler_native:contract.compiler,
    compiler_final_HIA_bytes_independently_received_here:false,compiler_generated_or_executed_here:false,
    complete_original_nine_edits:edits,whole_linker_forward_and_inverse:true,complete_function_correspondence:fullFunctionIndex,
    exact_source_evidence:evidence,compiler_generator_evidence:compilerEvidence,complete_selected_functions:wholeSelected,
    fixed_workspace_records:memory,input_ELF:inputELF,output_ELF:{...outputELF,section_header_offset:0,section_count:0,program_headers:2,entry_offset_in_image:176},
    capacity_semantics:{
      stored_nonzero_relocations_maximum:32768,rejects_when_current_count_greater_or_equal:32768,
      first_rejected_nonzero_relocation_ordinal:32769,relocations_at_exact_capacity_can_finish:true,
      existing_source_prediction_policy:"strictly less than32768; unchanged",
      existing_accepted_module_format:"only sorted unique imported-call R_X86_64_PLT32=4 with addend-4; generic resolver also contains1,2,10,11 but canonical module admission does not admit those",
      compiler_internal_fixup_maximum:14336,compiler_limit_is_per_source_module_and_also_counts_local_fixups:true,
      input_bytes:lock.input_bytes,image_bytes:lock.image_bytes,workspace_bytes:lock.workspace_bytes,objects:64,
      planner_hard_limits:contract.source_partition_limits,actual_native_limits:contract.limits,
      packing_policy:{functions:65,instructions:3600,blocks:1000},
      packing_policy_is_not_the_native_compiler_capacity:true
    },
    module_graph:{
      actual_HIA_gate:"f0 -> f25 -> f23 -> f24",second_actual_HIA_gate:"f0 -> f34 -> f33",
      relation:"every declared import to its provider object, even if declaration is not exercised by a machine call",
      cycles_rejected_by_current_linker:true,global_function_DAG_does_not_override_module_cycle_rejection:true,
      replacing_only_planner_topology_check_cannot_make_current_linker_accept:true,
      deleting_only_f24_check_would_not_fix_f34_provider_order_or_global_stack_safety:true
    },
    current_partial_link_support:{
      implemented:false,existing_final_output_reusable_as_input:false,
      causes:["ET_EXEC output is rejected by the input ET_REL tuple","output omits all section/symbol/RELA/interface/stack tables","step and close are mandatory before final emission","all imports must resolve before relocations","no partial-output entry or deferred-import mode exists in the full44-function linker"],
      repeated_existing_final_link_invocations_do_not_reduce_later_relocations:true
    },
    proposed_bounded_partial_linker:{
      implementation_status:"DESIGN_ONLY_NOT_IMPLEMENTED",
      target:"new HIA canonical ABI3 ET_REL writer; fixed original compiler and final image16 linker unchanged",
      initial_supported_domain:"whole original compiler-produced nine-section modules; no generic ELF extension",
      per_invocation_limits_unchanged:true,
      no_function_deletion_or_cloning:true,
      required_work:[
        "Admit each original module with its full existing layout/interface/machine-call predicates; bind source/object/provenance and reject out-of-domain inputs.",
        "Choose clusters with <=64 inputs, <=32768 nonzero input relocations, <=32MiB request, <=1MiB output/text, <=256 function rows and <=256 exports plus remaining imports. Also check original per-unit source/SSA/instruction/block limits for the represented whole function union; do not silently aggregate beyond them.",
        "Resolve only calls to definitions in the same output text section. Compute checked signed32 S+A-P and retain all external calls as exact type4/addend-4 relocations with remapped offsets and symbol indices.",
        "Retain every original function and public export. Remap original local/imported ordinals, unique providers, interface rows, symbol/string tables, complete call matrix, function sizes/frame variables and all remaining external contracts.",
        "Preserve all function instruction bytes except explicitly enumerated relative-call operands. Preserve intra-function branches. Rebuild one canonical fixed helper suffix and remap helper-call operands; a bare concatenation with interior helper suffixes is rejected by the original verifier.",
        "Emit exact nine-section ET_REL ABI3 layout with complete .hia.interface and .hia.stack; the final unchanged linker revalidates every machine call, provider ABI, remaining module DAG and maximum stack path.",
        "Recompute quotient module dependencies after each merge. An acyclic original module graph can become cyclic after non-convex contraction; such a cluster is invalid for the unchanged final linker.",
        "Keep all unresolved-provider and cross-cluster stack claims pending until the final unchanged linker sees the complete graph; do not label partial admission a full link PASS.",
        "Record input/output byte maps, all removed intra-cluster relocation rows, all retained rows and exact changed operands; check actual remaining relocation count against the unchanged final gate.",
        "Use a separate production profile and process roster for the additional HIA tool. Current frozen compiler-object provenance and two-cold process count cannot be reused as if no partial-link process occurred."
      ],
      main3722_feasibility:"UNPROVEN:34235 source-predicted external calls need at least1468 absorbed calls to meet existing strict<32768; actual object sizes, metadata unions, convex cluster legality and actual remaining ELF rows are still unmeasured",
      current_source_gate_NOT_reclassified:true
    },
    alternative_module_cycle_support:{
      implementation_status:"SEPARATE_FUTURE_DESIGN_ONLY",
      necessary_change:"replace both module readiness and provider-first stack evaluation with a bounded whole-function graph/cost proof across object imports",
      preserved_requirements:["complete actual-machine call matrix validation","provider ABI equality","global recursion refusal","original maximum stack path and all byte/object/relocation bounds"],
      insufficient_change:"removing module_graph alone or trusting a source-only global DAG",
      no_patch_applied:true
    },
    validation_needed_before_any_native_claim:[
      "Complete source/component and byte inverse review for a new HIA tool; original gate files remain immutable.",
      "Actual original-compiler build of the new tool and exact new tool identity, followed by deterministic two-cold production under explicit process budgets.",
      "Under-limit ordinary modules: original one-shot final link versus partial-then-final link behavior and complete source/body/ABI/relocation conservation.",
      "Actual intended full graph: every partial output within all unchanged limits, actual final ELF relocations below the unchanged gate, original final stack/module checks successful.",
      "Full application and fixed Torch reports on the exact new final image; no result transferred from any older image."
    ],
    execution:{hosted_source_checks:true,HIA_compiler_invoked:false,Python_invoked:false,ELF_objects_transformed:false,partial_linker_executed:false,native_executed:false,Torch_executed:false,synthetic_invalid_objects_created:false,old_failures_reclassified:false},
    checks,check_count:checks.length,qualification:"HOLD"
  };
}