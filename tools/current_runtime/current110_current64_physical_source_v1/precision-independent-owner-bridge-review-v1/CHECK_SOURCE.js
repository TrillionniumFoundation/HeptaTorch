"use strict";
function reviewOwnerBridge(inputs, hashesUTF8) {
  const need = (v,m) => { if(!v) throw Error(m); };
  const pins = {
    controller:"1c85b40ba835899f5f024ddc803ca5575352278b",
    gate:"6b6b27cae814524d9ae1a6306364d39ecc55a92f",
    model:"8b2e4546efdf2e35bb7c1683973cb55493a34b1b",
    "original-model":"0262b2bef57303ad656412ddc00413683753168b",
    parser:"ed2abac76f6d00aa3b990126db14300d5d867f38",
    derivation:"aab179d61c89d8a6465e0267c4a19ae4d37c27e3"
  };
  const identities = {};
  for(const [name,sha] of Object.entries(pins)){
    need(typeof inputs[name]==="string","complete input "+name);
    const row=hashesUTF8(inputs[name]);need(row.git_blob_sha===sha,"whole immutable input "+name);
    identities[name]=row;
  }
  function definitions(text) {
    const starts=[...text.matchAll(/^(def|class) ([A-Za-z_]\w*)[(:]/gm)];
    const out={};
    for(let i=0;i<starts.length;i++){
      const m=starts[i];let end=text.indexOf("\n",m.index);
      if(end<0)end=text.length;else{
        end++;
        while(end<text.length){
          const nl=text.indexOf("\n",end),lineEnd=nl<0?text.length:nl+1,line=text.slice(end,lineEnd);
          if(line.trim()!=="" && !/^[ \t]/.test(line) && !line.startsWith("#"))break;
          end=lineEnd;
        }
      }
      need(!(m[2]in out),"unique top-level source definition");
      out[m[2]]=text.slice(m.index,end);
    }
    return out;
  }
  const old=inputs["original-model"],model=inputs.model,der=JSON.parse(inputs.derivation);
  need(der.before.whole_utf8===old && der.after.whole_utf8===model,"both complete derivation bodies");
  const expected=[
    ["RUNTIME=dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6')",
     "RUNTIME=dict(bytes=15674964,sha256='917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2')"],
    ["need(len(F)==4470 and len(NF)==len(OF)+2,'original4470 and exactly two private helpers')",
     "need(len(F)==4483 and len(NF)==len(OF)+2,'current4483 and exactly two private helpers')"]
  ];
  let current=old;const spans=[];
  for(const [before,after] of expected){
    const at=current.indexOf(before);need(at>=0&&current.indexOf(before,at+1)<0,"one exact model edit");
    const beforeId=hashesUTF8(current);
    current=current.slice(0,at)+after+current.slice(at+before.length);
    spans.push({offset:at,before_utf8:before,after_utf8:after,before_file:beforeId,after_file:hashesUTF8(current)});
  }
  need(current===model,"full forward source relation");
  need(JSON.stringify(spans.map(({offset,before_utf8,after_utf8})=>({offset,before_utf8,after_utf8})))===JSON.stringify(der.exact_edits),"original exact span list");
  for(const s of [...spans].reverse()){
    need(current.slice(s.offset,s.offset+s.after_utf8.length)===s.after_utf8,"exact inverse bytes");
    current=current.slice(0,s.offset)+s.before_utf8+current.slice(s.offset+s.after_utf8.length);
  }
  need(current===old,"full inverse source relation");
  const of=definitions(old),nf=definitions(model),bridge=definitions(inputs.controller),gate=definitions(inputs.gate);
  const completeDefinitionRelation=[];
  need(JSON.stringify(Object.keys(of))===JSON.stringify(Object.keys(nf)),"same complete model definitions");
  for(const name of Object.keys(of)){
    const changed=name==="main";need(changed||of[name]===nf[name],"unchanged entire definition "+name);
    completeDefinitionRelation.push({name,old:hashesUTF8(of[name]),current:hashesUTF8(nf[name]),whole_equal:of[name]===nf[name]});
  }
  need(of.VM===nf.VM,"whole VM unchanged, including all cuts, load/store order and traps");
  const evidence=[];
  function requires(fn,fragments,message,origin=bridge){
    const body=origin[fn];need(typeof body==="string","source definition "+fn);
    const positions=[];
    for(const text of fragments){const at=body.indexOf(text);need(at>=0,message+": "+text);positions.push({offset:at,whole_utf8:text});}
    evidence.push({function:fn,source:hashesUTF8(body),claim:message,exact_evidence:positions});
  }
  requires("main",[
    "physical[\"status\"]==\"PASS_CURRENT64_ORIGINAL_SSA_DECLARATIONS_CFG_AND_SOURCE_UNION\"",
    "physical[\"head\"]==a.head","physical[\"all113_active_input_entities_unchanged\"] is True",
    "physical[\"all4483_aggregate_and4513_physical_functions_checked\"] is True",
    "physical[\"all_original14_limits_unchanged\"] is True",
    "physical[\"all_original_guard_source_bytes_unchanged\"] is True",
    "G.whole(Path(row[\"path\"]),row)",
    "G.WATCH[row[\"path\"]][\"entity\"]==row[\"entity\"]",
    "physical[\"controller\"][\"path\"]==str(a.gate)",
    "{k:physical[\"controller\"][k]for k in GATE}==GATE",
    "for path in (a.gate,a.runtime,a.new_owner,a.builder,a.origin_inverse):",
    "str(path) in prior_paths",
    "physical[\"initial_cgroup\"][\"path\"]==physical[\"final_cgroup\"][\"path\"]",
    "0<=physical[\"total_CPU_seconds\"]<=180","0<=physical[\"elapsed_ns\"]<420000000000"
  ],"Complete actual current64 report predicates, exact gate source, observed physical roles, and original resource facts");
  requires("main",[
    "\"builder_full_inverses\",\"owner_complete_source_relation\",\"complete_source_body_union\"",
    "\"original_SSA\",\"original_declarations\",\"original_CFG\",\"original_negative_controls\"",
    "\"full_SSA_overflow_control\"",
    "row=physical[key];raw=G.whole(Path(row[\"path\"]),row)",
    "G.WATCH[row[\"path\"]][\"entity\"]==row[\"entity\"]"
  ],"All eight complete original guard output files reopened with original entities");
  requires("whole",[
    "os.O_NOFOLLOW","stat.S_ISREG(before.st_mode)",
    "version(before)==version(after)==version(at_path)",
    "len(raw)==before.st_size","WATCH[str(path)]==row",
    "pin(raw)=={k:expected[k] for k in (\"bytes\",\"sha256\")}",
    "row[\"git_blob_sha\"]==expected[\"git_blob_sha\"]"
  ],"Original full EOF byte and nine-field entity routine retained",gate);
  requires("reconstruct_original",[
    "pin(raw)==s[\"after_file\"]","raw[offset:offset+len(b)]==b",
    "pin(raw)==s[\"before_file\"]","inverses[\"final_runtime\"]==G.RUNTIME",
    "reverse(current,inverses[\"parent_to_final_runtime_steps\"])",
    "reverse(parent,inverses[\"canonical_to_parent_steps\"])",
    "pin(original)==CANONICAL_RUNTIME==inverses[\"canonical_runtime\"]"
  ],"Every reverse span and entire current/parent/canonical source endpoint verified");
  requires("complete_parser_binding",[
    "len(full[\"definitions\"])==len(parsed)==4483",
    "set(full[\"definitions\"])==set(parsed)",
    "parsed[name][\"text\"].encode()==body",
    "parsed[name][\"calls\"]==[x.decode()for x in B.CALL.findall(body)]",
    "((old_owner,10),(new_owner,12))",
    "abstract[name][\"text\"].encode()==body",
    "len(current)==4495"
  ],"Original model parser complete body/call agreement with actual original builder");
  requires("complete_static_frontier",[
    "union[\"physical\"][\"function_instances\"]==4513",
    "union[\"physical\"][\"calls\"]==51476",
    "union[\"physical\"][\"external_calls\"]==26550",
    "pin(row[\"whole_utf8\"].encode())==row[\"source\"]",
    "root=(\"owners\",\"step_impl\")",
    "nodes[target][\"source\"]==call[\"provider_body\"]",
    "nodes[target][\"ABI_effects\"]==call[\"ABI_effects\"]",
    "if name in WORDS or name in ROOT_CUTS:",
    "actual_body_interpreted_by_original_VM=False",
    "model_pins[name]==row[\"source\"]==pin(current_bodies[name])",
    "all_inputs_or_branches_proven=False",
    "covered_by_this_finite_model=False",
    "four_adversarial_fixtures_use_an_additional_whole_entry_cut=True",
    "full_Owner_behavioral_equivalence=None,Core_gate_grant_issued=False"
  ],"Full static dependency traversal classifies exact bodies separately from primitive/root cuts and uncovered dependencies");
  requires("main",[
    "result[\"entry_cases\"]==52","result[\"whole_wrapper_cases\"]==48",
    "result[\"adversarial_scratch_cases\"]==4","result[\"header_admitted_edge_cases\"]==7",
    "result[\"truncated_prefixes\"]==96","result[\"actual_mutants_rejected\"]==2",
    "d.decompress(packed,134217729)","len(decoded)<=134217728",
    "d.eof and not d.unused_data and not d.unconsumed_tail",
    "pin(decoded)==result[\"proof\"][\"decoded\"]",
    "proof[\"modeled_word_primitives\"]==list(WORDS)",
    "proof[\"explicit_query_root_cuts\"]==list(ROOT_CUTS)",
    "proof[\"truncated_prefixes\"]==list(range(96))",
    "all(r[\"detected\"] is True for r in proof[\"mutants\"])",
    "proof[\"maximum\"][\"descriptor_words\"]==65535",
    "proof[\"maximum\"][\"all_three_buffers_restore_exactly\"] is True"
  ],"All original finite populations and entire bounded proof stream checked");
  requires("main",[
    "resource.setrlimit(resource.RLIMIT_CPU,(90,90))",
    "resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))",
    "signal.alarm(120)","report[\"initial_cgroup\"]=G.cgroup()",
    "final=G.cgroup()","final[\"path\"]==report[\"initial_cgroup\"][\"path\"]",
    "cpu<=90 and time.monotonic_ns()-started<120000000000",
    "for row in list(G.WATCH.values()):G.whole(Path(row[\"path\"]),row)",
    "G.same_head(a.repo,a.head)",
    "SOURCE_executed=False,native_executed=False,Torch_executed=False,Core_models_started=False",
    "Core_gate_grant_issued=False,full_SOURCE_admission=None,original32_admission=None",
    "Owner_semantic_union_admission=None,full_pytorch_rewrite_complete=False"
  ],"Original model budgets, actual aggregate2GiB cgroup observations and no qualification grant");
  requires("cgroup",["maximum==\"2147483648\"","\"memory.events\"","\"memory.events.local\""],"Actual aggregate memory cap, not RLIMIT_AS substitution",gate);
  const executionAt=bridge.main.indexOf("model_module.main()");
  for(const marker of ["source_model_derivation(","complete_parser_binding(","reconstruct_original(","\"actual complete original current64 source predicates","\"entire actual original guard output entity"]){
    const at=bridge.main.indexOf(marker);need(at>=0&&at<executionAt,"prerequisite before model invocation "+marker);
  }
  need(bridge.main.indexOf("PASS_ORIGINAL_OWNER_FINITE_MODELS_ON_CURRENT4483")>bridge.main.indexOf("cpu<=90"),"success after final resources");
  return {
    schema:"heptatorch.precision.independent-static-owner-bridge-review.v1",
    status:"PASS_STATIC_REVIEW_WITH_EXPLICIT_FINITE_SCOPE",
    full_input_identities:identities,complete_two_edit_forward_inverse:spans,
    entire_model_definition_relation:completeDefinitionRelation,
    complete_VM_byte_identity:true,source_evidence:evidence,
    findings:[
      "The exact prior current64 result and all observed input entities are reopened; all eight full guard outputs are read before invoking the original finite model.",
      "The original model differs only in the fixed whole-runtime identity and 4470-to4483 aggregate count. All VM code, fixtures, mutation logic, and primitive/root cuts remain byte-identical.",
      "The frontier separates seven word primitives and four Query root cuts from actually interpreted fixture bodies, while retaining syntactically reachable uncovered functions.",
      "The recorded body-pin map comes from the 48 normal-entry fixture call lists, not a trace of initialization, every header/truncation case, or the maximum-alias case. The bridge does not claim that broader map coverage.",
      "All generic qualification/grant fields remain false/null. Physical entities and complete current64 success must be observed by the real requested bridge execution before its result can be used."
    ],
    limitations:[
      "This checker and independent review inspect fixed source only; they do not execute the Owner model, original SOURCE population, Core, HIA native, or the full current64 adapter.",
      "Exact source identity and EOF/entity reopens do not assert immunity to a concurrent temporary ABA mutation between the unchanged original model's path reads; the retained model performs its own complete final source rereads.",
      "Finite wrapper cases are not arbitrary Owner semantics. Original VM abstractions remain explicit; no new typed machine or full ownership theorem is asserted.",
      "The source records cgroup memory events but does not itself make unchanged OOM counters a new success predicate. It requires the actual2GiB cap and original CPU/wall checks; supervisor terminal/EOF/reaping remain separate."
    ],
    actual_bridge_execution:false,H_process_started:false,SOURCE_executed:false,
    HIA_native_executed:false,Core_gate_grant_issued:false,
    full_SOURCE_admission:null,Owner_semantic_union_admission:null,
    static_review_only:true
  };
}
