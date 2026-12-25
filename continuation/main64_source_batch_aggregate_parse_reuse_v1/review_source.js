async function review(IO,H) {
  const D_PIN={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/complete-source-derivation.json","blob_sha":"41a96bb61eb703d87b25a1f13cdd3541882bc34b","bytes":690854,"sha256":"43916331573a5a380a455a09690ff2dfa1ef2c2b56dd39cc01de1e9952f082e4"};
  let checks=0; const whole=[],memo=new Map(),sections=[];
  function ok(value,message){checks++;if(!value)throw Error(message);}
  function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function count(raw,piece){return raw.split(piece).length-1;}
  async function read(pin){
    const key=pin.path+"\n"+pin.blob_sha;
    if(memo.has(key))return memo.get(key);
    const raw=await IO.read(pin),id=H.identity(raw);
    for(const k of ["blob_sha","bytes","sha256"])ok(id[k]===pin[k],"whole "+pin.path+" "+k);
    memo.set(key,raw);whole.push(pin);return raw;
  }
  function items(raw){
    const starts=[...raw.matchAll(/^(?:@[^\n]*\n)*(def|class) ([A-Za-z_][A-Za-z0-9_]*)(?=\(|:)/gm)]
      .map(m=>({kind:m[1],name:m[2],start:m.index})),tail=raw.indexOf("\nif __name__ ==");
    return Object.fromEntries(starts.map((x,i)=>[x.name,{kind:x.kind,raw:raw.slice(x.start,i+1<starts.length?starts[i+1].start:tail>=0?tail:raw.length)}]));
  }
  function inverse(before,after,ops,label){
    let raw=before;
    for(const op of ops){ok(op.before!==op.after&&count(raw,op.before)===1,label+" unique forward "+op.name);raw=raw.replace(op.before,op.after);}
    ok(raw===after,label+" complete forward");
    for(const op of [...ops].reverse()){ok(count(raw,op.after)===1,label+" unique inverse "+op.name);raw=raw.replace(op.after,op.before);}
    ok(raw===before,label+" complete inverse");
  }
  const D=JSON.parse(await read(D_PIN)),before={},after={};
  ok(D.schema==="heptatorch.main64-source-batch-aggregate-parse-reuse.complete-derivation.v1","fixed derivation schema");
  for(const role of ["helper","batch","input"]){
    before[role]=await read(D.authorities.before[role]);after[role]=await read(D.authorities.after[role]);
    ok(await read(D.authorities.before_aliases[role])===before[role],"complete retained before "+role);
  }
  for(const role of ["helper","batch"]){
    const x=D.program_changes[role];
    ok(eq(x.whole_before,D.authorities.before[role])&&eq(x.whole_after,D.authorities.after[role]),"whole program authority "+role);
    ok(x.literals.length===5,"five complete literal changes "+role);
    inverse(before[role],after[role],x.literals,role);
  }
  const oldI=JSON.parse(before.input),I=JSON.parse(after.input);
  ok(JSON.stringify(oldI,null,2)+"\n"===before.input&&JSON.stringify(I,null,2)+"\n"===after.input,"whole input serialization");
  ok(eq(D.input_changes.changed_top_level_keys,["program","files","full_file_bytes"]),"three input changes");
  let reI=JSON.parse(before.input);
  for(const op of D.input_changes.operations){ok(eq(reI[op.key],op.before),"input forward "+op.key);reI[op.key]=op.after;}
  ok(JSON.stringify(reI,null,2)+"\n"===after.input,"complete input forward");
  for(const op of [...D.input_changes.operations].reverse()){ok(eq(reI[op.key],op.after),"input inverse "+op.key);reI[op.key]=op.before;}
  ok(JSON.stringify(reI,null,2)+"\n"===before.input,"complete input inverse");
  const oldMap=new Map(oldI.files.map(p=>[p.path,p])),newMap=new Map(I.files.map(p=>[p.path,p]));
  ok(oldMap.size===oldI.files.length&&newMap.size===I.files.length,"unique runtime paths");
  const exited=oldI.files.filter(p=>!newMap.has(p.path)),entered=I.files.filter(p=>!oldMap.has(p.path));
  ok(eq(exited,D.runtime.exit)&&eq(entered,[...D.runtime.enter].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)),"complete runtime exit/entry");
  ok(exited.length===2&&entered.length===2,"only two runtime paths replaced");
  ok(eq(I.program,D.authorities.after.batch)&&eq(newMap.get(I.program.path),I.program),"actual Batch program");
  ok(eq(newMap.get(D.authorities.after.helper.path),D.authorities.after.helper),"actual helper in runtime");
  const empty=H.identity("");let preserved=0;
  for(let i=0;i<I.files.length;i++){
    const p=I.files[i];
    ok(typeof p.path==="string"&&p.path.length>0&&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"relative runtime path");
    ok(i===0||I.files[i-1].path<p.path,"sorted full runtime paths");
    ok(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256),"full descriptor shape");
    if(p.bytes===0)ok(p.blob_sha===empty.blob_sha&&p.sha256===empty.sha256,"exact real empty fixture");
    if(oldMap.has(p.path)){ok(eq(p,oldMap.get(p.path)),"all original runtime identities");preserved++;}
  }
  ok(preserved===847&&I.files.length===849,"exact preserved runtime count");
  ok(eq(D.runtime.unchanged_descriptor_paths,I.files.filter(p=>oldMap.has(p.path)).map(p=>p.path)),"all retained runtime paths");
  ok(I.file_count===I.files.length&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"derived full runtime census");
  ok(eq(D.runtime.after,{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes}),"recorded runtime census");
  ok(I.python_count===115&&I.full_file_bytes===101768807,"fixed successor runtime");
  for(const key of Object.keys(oldI).filter(k=>!["program","files","full_file_bytes"].includes(k)))ok(eq(I[key],oldI[key]),"complete unchanged input field "+key);
  ok(I.process_seconds===600&&Object.keys(I.original14_limits).length===14,"original 600 and14 limits");
  ok(I.stage_rows.length===9&&eq(I.stage_rows,oldI.stage_rows)&&eq(I.base_conv,oldI.base_conv),"all nine source stages and base Conv");
  ok(eq(I.stage_rows.at(-1),D.unchanged_execution_contract.source_final),"final shared-UA SOURCE unchanged");
  sections.push({section:"full source and input derivation",helper_literals:5,batch_literals:5,input_fields:3,preserved_runtime:847,new_runtime:849});

  const ob=items(before.batch),nb=items(after.batch),oh=items(before.helper),nh=items(after.helper);
  ok(eq(Object.keys(ob),Object.keys(nb))&&Object.keys(nb).length===20,"complete Batch definitions");
  const changed=[];
  for(const name of Object.keys(nb)){
    const f=D.function_preservation.batch.find(x=>x.name===name);
    ok(f&&eq(f.before,H.identity(ob[name].raw))&&eq(f.after,H.identity(nb[name].raw)),"whole Batch function "+name);
    ok(f.unchanged===(ob[name].raw===nb[name].raw),"function equality "+name);
    if(!f.unchanged)changed.push(name);
  }
  ok(eq(changed,["parse_reuse_policy","parser_scope"]),"18 original Batch bodies unchanged");
  for(const name of ["require","identity","fixed_limits","freeze","thaw","reuse_unit_parses"]){
    ok(oh[name].raw===nh[name].raw,"whole helper function unchanged "+name);
    const f=D.function_preservation.helper.find(x=>x.name===name);
    ok(f&&eq(f.before,H.identity(oh[name].raw))&&eq(f.after,H.identity(nh[name].raw)),"whole helper preservation "+name);
  }
  const wrapPrefix=raw=>raw.slice(raw.indexOf("    def wrap(self, B):"),raw.indexOf("        def parse_source(raw, unit=False):"));
  ok(wrapPrefix(before.helper)===wrapPrefix(after.helper),"all original parser/code/regex/limits guards");
  ok(eq(H.identity(wrapPrefix(after.helper)),D.function_preservation.dependency_checks.after),"complete dependency guard identity");
  for(const [value,prefix] of [[nh.reuse_unit_parses.raw,"@contextlib.contextmanager\ndef reuse_unit_parses"],[nb.parser_scope.raw,"@contextlib.contextmanager\ndef parser_scope"],[nb.deadline.raw,"@contextlib.contextmanager\ndef deadline"]])ok(value.startsWith(prefix),"real contextmanager decorator");
  ok(nb.parser_scope.raw.includes("with K.reuse_unit_parses(A, builder_raw):\n        yield"),"existing scope uses real helper context");
  ok(nb.run_source.raw.includes("with parser_scope(bound):")&&nb.read_source.raw.includes("with parser_scope(bound):"),"separate public run/read scopes");
  ok(nb.assemble_value.raw.includes("unit_parse_reuse=parse_reuse_policy()")&&nb.main.raw.includes('unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"]'),"complete report and successful stdout disclose cache");
  ok(nb.bind.raw.includes("raw, _ = R.complete(path, pin)")&&nb.bind.raw.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),"whole runtime reads and compile unchanged");
  sections.push({section:"execution preservation",batch_functions:20,unchanged_batch_functions:18,unchanged_helper_functions:6,deadline_and_context_decorators:true,all_fresh_physical_reads_and_semantic_gates_preserved:true});

  const builderRaw=await read(D.authorities.original_builder),O=items(builderRaw);
  const originalParse=O.parse_source.raw,signature=O.signature.raw,pool=nh.ExactUnitParses.raw;
  ok(originalParse.includes('if unit:\n        for key, actual in (("source_bytes", len(raw))'),"original unit-only source envelope limit");
  ok(originalParse.includes('if not unit:\n        require(not imports, "aggregate runtime contains an import declaration")'),"original aggregate import gate");
  ok(originalParse.includes('require(bool(exports) == unit, "unit exports required; aggregate runtime must have none")'),"original exports/mode gate");
  for(const text of ['"definitions": definitions','"imports": imports','"signatures": signatures','"exports": exports','"calls": calls','"functions": len(definitions)','"blocks": len(re.findall(rb"^block ", raw, re.M))','"instructions": raw.count(b" = ")'])ok(originalParse.includes(text),"complete original parse field "+text);
  ok(signature.includes('results = tuple(match[3].split(b",")) if match[3] else ()')&&signature.includes("tuple(sorted(effects))")&&signature.includes('tuple(p.split(b":")[1] for p in parameters)'),"signatures contain immutable tuple/bytes values");
  for(const text of [
    "type(raw) is not bytes","type(unit) is not bool","not unchanged()",
    "entries = self.entries","entries = self.aggregate_entries",
    "max_raw_bytes, max_entries = MAX_RAW_BYTES, MAX_ENTRIES",
    "max_raw_bytes = MAX_AGGREGATE_RAW_BYTES","max_entries = MAX_AGGREGATE_ENTRIES",
    "if len(raw) > max_raw_bytes:\n                return original(raw, unit=unit)",
    "key = (unit, raw)","saved = entries.get(key)","entries.move_to_end(key)",
    "return thaw(saved)","parsed = original(raw, unit=unit)","saved = freeze(parsed, call)",
    "len(entries) >= max_entries","raw_bytes + len(raw) > max_raw_bytes",
    "entries.popitem(last=False)","raw_bytes -= len(discarded[1])",
    "entries[key] = saved","self.raw_bytes = raw_bytes","self.aggregate_raw_bytes = raw_bytes"
  ])ok(pool.includes(text),"exact pool branch "+text);
  ok(pool.indexOf("parsed = original(raw, unit=unit)")<pool.indexOf("saved = freeze(parsed, call)")&&pool.indexOf("saved = freeze(parsed, call)")<pool.indexOf("entries[key] = saved"),"only successful original parse/freeze inserted");
  ok(pool.includes('if len(raw) > LIMITS["source_bytes"]:\n                    return original(raw, unit=unit)'),"unit bound still falls through to original parser");
  ok(pool.includes("self.active = False\n        self.entries.clear()\n        self.raw_bytes = 0\n        self.aggregate_entries.clear()\n        self.aggregate_raw_bytes = 0"),"disable escaped wrappers and clear both pools");
  ok(after.helper.includes("MAX_RAW_BYTES = 32 << 20\nMAX_ENTRIES = 128\nMAX_AGGREGATE_RAW_BYTES = 256 << 20\nMAX_AGGREGATE_ENTRIES = 16"),"separate fixed raw-key bounds");
  for(const text of ["K.MAX_RAW_BYTES == 33554432","K.MAX_ENTRIES == 128","K.MAX_AGGREGATE_RAW_BYTES == 268435456","K.MAX_AGGREGATE_ENTRIES == 16"])ok(nb.parser_scope.raw.includes(text),"actual helper bounds bound in Batch "+text);
  for(const text of ["aggregate_parse_reused=True","physical_reads_reused=False","parent_or_report_readback_reused=False","independent_unit_and_aggregate_pools=True","exact_bool_mode_and_complete_bytes_key=True","successful_parses_only=True","raw_key_limit_is_total_heap_bound=False","actual_performance_qualification=False"])ok(nb.parse_reuse_policy.raw.includes(text),"static truthful disclosure "+text);
  for(const text of ['"definitions": dict(definitions)','"imports": dict(imports)','"signatures": dict(signatures)','"exports": list(exports)','"calls": {name: {target for target in sequence} for name, sequence in calls}'])ok(nh.thaw.raw.includes(text),"independent mutable container "+text);
  for(const text of ['tuple(parsed["definitions"].items())','tuple(parsed["imports"].items())','tuple(parsed["signatures"].items())','tuple(parsed["exports"])','tuple(call_rows)'])ok(nh.freeze.raw.includes(text),"immutable frozen rows "+text);
  ok(nh.freeze.raw.includes('tuple(target.decode("ascii") for target in CALL.findall(body))'),"original complete call insertion sequence retained");
  ok(nh.reuse_unit_parses.raw.includes("if type(raw) is bytes and raw == builder_raw:")&&nh.reuse_unit_parses.raw.includes("A.module = original_module")&&nh.reuse_unit_parses.raw.includes("finally:\n            cache.clear()"),"same loader boundary and nested cleanup");
  sections.push({section:"pure parse reuse",key:"(exact bool mode, full immutable bytes)",unit_pool:{raw_bytes:33554432,entries:128},aggregate_pool:{raw_bytes:268435456,entries:16},fresh_mutable_returns:true,only_successful_parses_saved:true,all_original_parser_and_semantic_checks_retained:true,no_report_or_physical_cache:true});

  const census=JSON.parse(await read(D.authorities.workset_inventory)),C=census.counts;
  ok(eq(C,D.workset.counts)&&eq(census.cache_policy_evaluation,D.workset.cache_policy_evaluation),"entire independent workset mapping");
  ok(C.unchanged_loader_eligible_aggregate_keys===14&&C.unchanged_loader_eligible_aggregate_raw_bytes===215190972,"exact eligible aggregate set");
  ok(C.complete_chain_aggregate_keys===15&&C.complete_chain_aggregate_raw_bytes===229890130,"separate complete chain aggregate set");
  ok(C.unchanged_loader_eligible_unit_keys===85&&C.unchanged_loader_eligible_unit_raw_bytes===24375849,"exact eligible unit set");
  ok(C.unchanged_loader_eligible_aggregate_keys<=16&&C.unchanged_loader_eligible_aggregate_raw_bytes<=268435456&&C.unchanged_loader_eligible_unit_keys<=128&&C.unchanged_loader_eligible_unit_raw_bytes<=33554432,"static raw keys fit separate limits");
  ok(census.loader_coverage.rules.some(x=>x.includes("U current86 parse is outside this unchanged interception")),"current86 not falsely claimed as cached");
  ok(D.qualification.python_executed===false&&D.qualification.parser_executed===false&&D.qualification.source_executed===false&&D.qualification.actual_fit_proven===false&&D.qualification.actual_memory_measured===false&&D.qualification.old_CLOSED_entry_replayed===false,"no execution/fit/RSS/CLOSED replay claim");
  sections.push({section:"workset only",eligible_aggregates:14,eligible_aggregate_bytes:215190972,eligible_units:85,eligible_unit_bytes:24375849,whole_chain_aggregates:15,whole_chain_bytes:229890130,actual_hit_time_or_RSS_measurement:false});
  return {schema:"heptatorch.main64-source-batch-aggregate-parse-reuse.source-review.v1",
    status:"PASS_COMPLETE_SMALL_SOURCE_FORWARD_INVERSE_AND_INTERFACE",
    role:"author static source review; independent peer is separate",
    derivation:D_PIN,checks,whole_input_paths:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    whole_inputs:whole,sections,execution_pins:D.authorities.after,runtime_descriptors_only:D.runtime.after,
    no_full_runtime_body_claim:true,qualification:D.qualification};
}
