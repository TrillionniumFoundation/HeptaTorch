async function reviewStoppedSourceReader(H,IO,G,inputPin){
  const checks=[],reads=[];
  function need(ok,label){if(!ok)throw Error("stopped-source-reader review: "+label);checks.push({check:label,passed:true});}
  async function raw(pin){const x=await IO.read(pin),id=H.identity(x);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole three-identity body "+pin.path);reads.push(pin);return x;}
  const input=JSON.parse(await raw(inputPin)),helper=await raw(input.literal_tools),
    T=Function(helper+";return createScheduledTools")()(H),source=await raw(input.source_program),
    reader=await raw(input.reader_program),declaration=JSON.parse(await raw(input.source_input)),
    derivation=JSON.parse(await raw(input.derivation)),construction=JSON.parse(await raw(input.construction));
  const old=T.custodyRegions(source),next=T.custodyRegions(reader);
  for(const name of ["need","exact_value","identity","decode","encode","checked_pin","whole","source_module"])
    need(old[name]===next[name],"entire original strict pure helper "+name);
  need(old.verify_stopped_child===derivation.before.complete_source,"whole original stopped child validator region");
  need(T.fullReplay(derivation.before.complete_source,derivation.after.complete_source,derivation.edits),"entire complete validator forward and inverse");
  need(derivation.edits.length===5,"one explicit signature and four saved-parent substitutions");
  need((derivation.before.complete_source.match(/os\.getpid\(\)/g)||[]).length===4&&
       !derivation.after.complete_source.includes("os.getpid()"),"four original live parent predicates replaced explicitly");
  need(T.eq(T.constant(reader,"STOPPED_VERIFIER_BEFORE").value,derivation.before.complete_source)&&
       T.eq(T.constant(reader,"STOPPED_VERIFIER_AFTER").value,derivation.after.complete_source),
       "full literal validator constants consumed by this exact reader");
  for(const part of ["before","after"])need(T.eq(H.identity(derivation[part].complete_source),
    {blob_sha:derivation[part].blob_sha,bytes:derivation[part].bytes,sha256:derivation[part].sha256}),
    "complete validator region three identities "+part);
  need(construction.segments.map(x=>x.source).join("")===reader,"whole reader module reconstructed from every source segment");
  for(const segment of construction.segments)if(segment.kind==="whole-original-function")
    need(segment.source===old[segment.role]&&T.eq(H.identity(segment.source),segment.identity),"whole copied function segment "+segment.role);
  need(T.eq(T.constant(reader,"CONTROL_INPUT").value,input.source_input)&&
       T.eq(T.constant(reader,"CONTROL_PROGRAM").value,input.source_program),"fixed full SOURCE program and declaration constants");
  const planLine=source.split("\n").find(x=>x.startsWith("CONTROL_PLAN = "));
  need(T.eq(JSON.parse(planLine.slice("CONTROL_PLAN = ".length)),declaration.control_plan),"all31 source literal and declaration control rows");
  need(declaration.control_plan.length===31&&declaration.control_plan.filter(x=>x.outcome==="ACCEPT").length===3&&
       declaration.control_plan.filter(x=>x.outcome==="REJECT").length===28&&
       declaration.control_plan.filter(x=>x.kind.startsWith("typed-")).length===10,"exact31/3/28/10 SOURCE population");
  const files=new Set(["report.json","gate-summary.json"]),dirs=new Set(["."]),cases=[];
  for(const [i,c]of declaration.control_plan.entries()){
    const prefix=String(i+1).padStart(2,"0")+"-"+c.name;
    for(const x of ["","/runner","/alternate-cwd"])dirs.add(prefix+x);
    for(const x of ["parent-context.json","record-before-control.json","record-pin.json","dynamic-probe.txt",
                   "parent-verification.json","original-child-command.json","control-result.json"])files.add(prefix+"/"+x);
    if(c.kind!=="parent"){dirs.add(prefix+"/child");for(const x of ["control-mutation.json","runner/runner.json",
      "runner/runner.stdout","runner/runner.stderr","child/report.json"])files.add(prefix+"/"+x);}
    cases.push({ordinal:i+1,...c,directory:prefix});
  }
  need(files.size===369&&dirs.size===124,"independent complete original output filename population");
  const body=next.read_stopped_source;
  for(const literal of [
    'namespace = dict(C.__dict__)',
    'verify_after_parent = namespace["verify_stopped_child_after_parent"]',
    'root, declaration, sources, custody, current_context, producer["process"]["pid"])',
    'exact_value(current_producer, producer)',
    'exact_value(parent_verified, expected_parent)',
    'record_raw == C.encode(original)',
    'exact_value(mutation, expected_mutation)',
    'exact_value(details[name], value)',
    'exact_value(child["complete_source_inputs_after"], facts)',
    'exact_value(child["complete_verifier_arguments"], expected_arguments)',
    'exact_value(verified, expected_child)',
    'original_main_report=dict(fact=output_facts["report.json"],value=report)',
    'original_gate_summary=dict(fact=output_facts["gate-summary.json"],value=summary)',
    'before_after_all_files_equal=True',
    'original_parent_required_live=False,new_reader_PID_substituted_for_original_parent=False',
    'after_raw == raw_outputs[name] and exact_value(after_fact,output_facts[name])'
  ])need(body.includes(literal),"complete stopped SOURCE semantic/readback boundary "+literal);
  need(!body.includes("os.getpid(")&&!body.includes("B.verify_context(")&&!body.includes("C.verify_stopped_child("),
       "later reader never invokes a live-original-parent verifier");
  need(!body.includes("os.environ[")&&!body.includes("os.environ.update")&&!body.includes("os.environ.clear"),
       "reader never changes ambient environment");
  need(body.includes('("retained_record_after_control", "parent-context.json")')&&
       body.includes('mode_after=cleanup[0]["before"]')&&
       body.includes('exact_value(cleanup[0]["after"], output_facts[prefix+"/parent-context.json"]["stat"])'),
       "creation evidence distinguished from restored final record mode/ctime");
  need(body.includes('target[case["mutation_path"][-1]] = float(integer)')&&
       body.includes('whole_record_after=output_facts[prefix+"/parent-context.json"]')&&
       body.includes('complete_new_pin_descriptor=output_facts[prefix+"/record-pin.json"]'),
       "all ten actual typed mutant and sidecar bytes retained and bound");
  need(next.finite_tree.includes("onerror=failed, followlinks=False")&&
       next.finite_tree.includes("stat.S_ISREG(info.st_mode) and info.st_nlink == 1")&&
       next.finite_tree.includes("observed_files == files and set(observed_directories) == directories"),
       "closed complete ordinary output tree without special-node omission");
  const paths=[...declaration.files,input.source_input,input.reader_program,input.derivation,input.construction];
  for(const pin of paths){
    if(![input.reader_program.path,input.derivation.path,input.construction.path].includes(pin.path))await raw(pin);
    const entry=await G.readPath(input.baseline_tree,pin.path);
    if([input.reader_program.path,input.derivation.path,input.construction.path].includes(pin.path))
      need(entry===null,"new reader/proof path absent from fixed baseline "+pin.path);
    else need(entry?.type==="blob"&&entry.sha===pin.blob_sha&&entry.mode==="100644","exact published SOURCE dependency "+pin.path);
  }
  return {schema:"heptatorch.context.stopped-source-reader-hosted-review.v1",
    status:"PASS_COMPLETE_STATIC_STOPPED_SOURCE_READER_REVIEW_ONLY",input:inputPin,
    reader:input.reader_program,checks,check_count:checks.length,whole_reads:reads,
    whole_read_count:reads.length,whole_read_bytes:reads.reduce((n,x)=>n+x.bytes,0),
    full_source_control_plan:cases,complete_expected_files:[...files].sort(),
    complete_expected_directories:[...dirs].sort(),complete_original_pure_helpers:8,
    complete_forward_reverse_literals:5,original_live_parent_PID_predicates:4,
    actual_CPython_executed:false,actual_supervisor_executed:false,
    actual_source_control_outcomes_observed:false,actual_native:false,actual_Torch:false,
    numerical_qualification_granted:false,full_PyTorch_qualification:false,
    no_old_log_archive_or_upstream_requests:true,refs_changed:false,
    required_actual_next_step:"Run all original31 controls and30 BASE3 children, stop the actual producer, then execute this whole reader under the reviewed SOURCE wrapper and bind its saved producer to the original outer receipt."};
}
