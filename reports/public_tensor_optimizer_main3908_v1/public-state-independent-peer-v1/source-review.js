async function reviewPublic3924IndependentPeer(I, readWhole, U, G) {
  const checks=[], logical_reads=[], rawBySha=new Map(), source={};
  function need(ok,label){if(!ok)throw new Error(label);checks.push({label,passed:true});}
  function exact(raw,pin,label){
    need(typeof raw==="string",label+": complete text");
    const id=U.identity(raw);
    need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,label+": whole identity");
    return raw;
  }
  async function whole(pin,role) {
    let raw=rawBySha.get(pin.blob_sha), origin="already_read_exact_immutable_source";
    if(raw===undefined){raw=await readWhole(pin);origin="readWhole_callback";rawBySha.set(pin.blob_sha,raw);}
    exact(raw,pin,role);logical_reads.push({role,pin,origin});return raw;
  }
  const ready=JSON.parse(await whole(I.author_ready,"author_ready"));
  const roster=JSON.parse(await whole(I.author_roster,"author_roster"));
  const reconcile=JSON.parse(await whole(I.reconciliation,"source_readback_reconciliation"));
  need(ready.roster.blob_sha===I.author_roster.blob_sha&&ready.replay.program.blob_sha===I.program.blob_sha
    &&ready.replay.input.blob_sha===I.input.blob_sha&&ready.replay.expected.blob_sha===I.expected.blob_sha,
    "exact final author Ready links");
  need(roster.files===21&&roster.production_paths===16&&roster.rows.length===21,"all21 author bodies and16 new paths");
  need(new Set(roster.rows.map(x=>x.path)).size===21,"unique complete author paths");
  need(reconcile.rows.length===4&&reconcile.no_recreate_of_original_four===true,"four-source read-only reconciliation");
  for(const row of reconcile.rows){
    exact(row.complete_raw,row.pin,"reconciled "+row.pin.path);
    const p=roster.rows.find(x=>x.path===row.pin.path);
    need(p&&p.blob_sha===row.pin.blob_sha&&p.bytes===row.pin.bytes&&p.sha256===row.pin.sha256,
      "reconciliation preserves original roster "+row.pin.path);
    rawBySha.set(row.pin.blob_sha,row.complete_raw);
  }
  for(const p of roster.rows){
    const raw=await whole(p,"author_body:"+p.path);
    source[p.path]=raw;
  }
  const input=JSON.parse(await whole(I.input,"author_finite_input"));
  need(Object.keys(input.inputs).length===23,"all23 finite SOURCE inputs");
  const texts={};
  for(const [role,pin] of Object.entries(input.inputs))texts[role]=await whole(pin,role);
  const reviewCode=await whole(I.program,"author_finite_program");
  const review=new Function(reviewCode+";return reviewOptimizerPublicState;")();
  const author=await review(input,async p=>rawBySha.get(p.blob_sha),U,G);
  const authorRaw=JSON.stringify(author,null,2)+"\n";
  need(authorRaw===await whole(I.expected,"complete_author_expected"),"independent165 output whole byte equality");
  need(author.checks===165&&author.actual_Python===false&&author.actual_native===false
       &&author.actual_Torch===false,"finite SOURCE scope unchanged");
  const proof=JSON.parse(texts.derivation),archived=JSON.parse(texts.archived),lock=JSON.parse(texts.lock);
  for(const e of proof.entries){
    need(G(e.complete_after,U)===e.after.blob_sha,e.name+": complete after Git identity");
    if(e.before)need(G(e.complete_before,U)===e.before.blob_sha,e.name+": embedded original before Git identity");
  }
  need(Object.keys(archived.complete_sources).length===8,"all8 archived source bodies retained");
  const state=texts["source:state.py"],io=texts["source:stateio.py"],owned=texts["source:owned.py"],
        loading=texts["source:loading.py"],runtime=texts["source:runtime.py"],options=texts["source:options.py"],
        protocol=texts["source:protocol.py"],adamw=texts["source:adamw.py"];
  const evidence=[];
  function section(role,start,end,label) {
    const raw=texts[role],at=raw.indexOf(start),last=end===null?raw.length:raw.indexOf(end,at+start.length);
    need(at>=0&&last>at,label+": source coordinates");
    const body=raw.slice(at,last),pin=input.inputs[role];
    evidence.push({label,pin,character_offset:at,character_end:last,identity:U.identity(body)});
    return body;
  }
  function hasAll(body,needles,label){need(needles.every(x=>body.includes(x)),label);}
  const replace=section("source:stateio.py","    def _replace_state_entry(","    def _replace_state_value(","write-through shared backing");
  hasAll(replace,["value._data is entry._data","self._single_state_transactions_locked(linked)",
    "self._run_transactions_locked(transactions)","dict.clear(entry._data)","dict.update(entry._data, replacement)"],
    "all live dictionary aliases compiled before preserving original backing");
  need(replace.indexOf("self._run_transactions_locked(transactions)")<replace.indexOf("dict.clear(entry._data)",replace.indexOf("def commit")),
    "native transaction precedes published Python mutation");
  hasAll(state,["class _StateEntry(MutableMapping)","self._optimizer._replace_state_entry",
    "self._optimizer._replace_state_value","self._optimizer._delete_state_value",
    "return self._data.get(key, default)"],"public persistent mapping mutators and noncreating get");
  const writes=section("source:stateio.py","    def _single_state_transactions_locked(","    def _replace_state_entry(","state writes committed configuration");
  hasAll(writes,["options = self._native_groups[group_index]","self._compile_state_locked(parameter, raw_state(value), options)"],
    "direct state writes do not apply pending public scalar options");
  const dictionary=section("source:owned.py","    def state_dict(","    def close(","pure scalar configuration state_dict");
  need(!/60201|60202|_sync|_group_transaction|_run_transactions/.test(dictionary),
    "state_dict does not execute scalar/state synchronization");
  hasAll(dictionary,["groups = self._membership_locked()","if key != \"params\"",
    "enumerate(group[\"params\"], start) if id(parameter) not in mapping","self._state._data.items()"],
    "state_dict preserves current public options, duplicate IDs, and live state values");
  const zero=section("source:owned.py","    def zero_grad(","    def add_param_group(","zero_grad configuration preservation");
  need(zero.includes("(73, handle, int(set_to_none))")&&!/60201|60202|_group_transaction|_run_transactions/.test(zero),
    "zero_grad uses73 only and preserves pending options");
  const member=section("source:owned.py","    def _membership_locked(","    def _verify_group_locked(","pure-read qualification boundary");
  hasAll(member,["self._backend.begin_locked()","self._bind_group_locked(group) != self._members[index]"],
    "membership admission still reads native metadata and drains prior releases");
  const step=section("source:owned.py","    def step(","    def zero_grad(","ordered group failure semantics");
  hasAll(step,["for index, group in enumerate(groups):","if gradient is not None","for key in self._step_keys:",
    "if not participating:","self._options(group, False)","self._run_transactions_locked([transaction])",
    "self._native_locked([(72, self._handles[index])])","self._ack(record, \"step\")",
    "progress[\"completed_groups\"].append(index)","progress[\"primary\"] = primary","self._busy = False"],
    "group-local configuration and step plus explicit acknowledged prior groups");
  need(step.indexOf("for index, group in enumerate(groups):")<step.indexOf("self._options(group, False)")
    &&step.indexOf("self._ack(record, \"step\")")<step.lastIndexOf("progress[\"completed_groups\"].append(index)"),
    "later group option/state errors occur after earlier acknowledged step");
  const trans=section("source:stateio.py","    def _group_transaction_locked(","    def _run_transactions_locked(","AMSGrad clear/config/rebind");
  need(trans.indexOf("commands = list(clears)")<trans.indexOf("commands.append((60201")
    &&trans.indexOf("commands.append((60201")<trans.indexOf("commands.extend(imports)"),
    "structural state clear then configuration then full original state import");
  const runtrans=section("source:stateio.py","    def _run_transactions_locked(","    def _single_state_transactions_locked(","one ordinary Owner state frame");
  hasAll(runtrans,["packet(commands, versioned=False)","self._backend.optimizer_locked(commands, versioned=False)",
    "self._ack(record, \"state/configuration\")"],"complete packet preflight and one ordinary transaction");
  const compile=section("source:stateio.py","    def _compile_state_locked(","    @staticmethod","native state shape and alias limits");
  hasAll(compile,["facts[\"dtype_width\"]","value._runtime is not self._runtime","value._closed",
    "facts[\"shape\"] != expected_shape","facts[\"requires_grad\"] != 0",
    "incarnation == parameter_incarnation or incarnation in incarnations","if strict:\n                raise error"],
    "exact dtype/Owner/shape/incarnation separation and deferred incomplete entries");
  const load=section("source:loading.py","    def load_state_dict(",null,"state loading order");
  need(load.indexOf("self._replace_all_state(state, groups)")<load.indexOf("self._convert_loaded_steps_locked(created)"),
    "loaded group/state installation precedes numeric step conversion");
  hasAll(load,["for identity in sorted(owners)","zip(","strict=True,","replacement[\"params\"] = current[\"params\"]",
    "if \"param_names\" in current and \"param_names\" not in replacement:","if not installed:",
    "for value in reversed(created):"],"complete group/ID mapping, ordered locks and failed-load cleanup");
  hasAll(loading,["(19, source._handle), (60018, 1, 1, ref(1), code, 1), (41, ref(1))",
    "self._runtime._copy_state(stage, value, no_grad=True)","origin._metadata_locked(value) != fact"],
    "native cast/copy/detach and complete source metadata stability");
  hasAll(options,["warnings.warn(DUPLICATE_WARNING, UserWarning, stacklevel=3)",
    "previous.intersection(local)","count > 4096","len(values) <= 1024"],
    "same-group duplicate warning, cross-group refusal and original finite bounds");
  hasAll(protocol,["MIB = 1 << 20","MAX_COMMANDS = (MIB - 32) // 64","(60201, 60202)",
    "len(commands) != 1 or opcodes[0] not in (71, 72, 79)",
    "if len(body) > MIB:"],"ordinary and versioned request caps and precise opcodes");
  hasAll(runtime,["specification.get(\"native_execution_enabled\") is not True",
    "proof.get(\"actual_ELF_relocation_rows_per_cold\") != 32638",
    "proof.get(\"all_source_call_sites\") != 43728","proof.get(\"old_image_qualification_transferred\") is not False",
    "runtime._session.exchange(packet(commands, versioned=versioned))"],
    "own3924 qualification and unchanged Owner session rather than older image admission");
  need(lock.native_execution_enabled===false&&lock.native_image===null&&ready.qualification.public_Runtime_installer_complete===false,
    "SOURCE package explicitly cannot activate an old Runtime/image");
  const workflow=texts.workflow;
  need((workflow.match(/^      - name:/gm)||[]).length===3&&workflow.includes("timeout-minutes: 10")
    &&workflow.includes("cancel-in-progress: false")&&workflow.includes("if: always()")
    &&workflow.includes("include-hidden-files: true"),"three-step finite SOURCE workflow and complete failure upload");
  hasAll(texts.checker,["sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode",
    "physical(before) == physical(after)","after_rows[path] == before_row","result = control.run(sources, before)",
    "report[\"error\"] = traceback.format_exc()"],"future actual CPython and before/after custody remains explicit");
  const semantic_review=[
    {topic:"Persistent writable state",finding:"The original backing dictionary remains stable; writes through any live entry alias compile all linked parameters and acknowledge the native transaction before the backing dictionary update. Incomplete dictionaries remain visible and are validated when participating state is needed."},
    {topic:"Read purity",finding:"state_dict and zero_grad do not synchronize pending scalar settings. This is configuration purity, not a claim of zero Owner activity: membership checks perform metadata requests and begin_locked may drain previously queued releases."},
    {topic:"Failure ordering",finding:"Options and participating state are processed per group; earlier acknowledged groups remain reported on later group errors. No rollback across separate frames or equivalence for all Torch late failures is inferred."},
    {topic:"AMSGrad",finding:"The ordinary frame orders clear/config/rebind, preserving valid step/moment capabilities. Native frame rollback is inherited only within that frame."},
    {topic:"Aliasing and serialization",finding:"state_dict keeps live state entries and the pinned duplicate last-occurrence mapping. MutableMapping wrappers are not claimed to be Python dict/defaultdict exact types or universal pickle compatibility."},
    {topic:"Load conversion",finding:"Actual Tensor conversion remains native detach/cast/copy; numeric step uses literal encoding. State/group installation precedes non-Tensor Adam step conversion, preserving partial __setstate__ progression."},
    {topic:"Admission",finding:"The supplied Module Runtime remains an interface dependency; Backend requires the distinct 3924 source/count/native proof and optimizer package pins. Own-image installer and actual numerical gates remain pending."},
    {topic:"404 history",finding:"Four initial direct SOURCE GETs returned explicit404. Complete original source was subsequently obtained only from the exact author reconciliation bundle and checked against the unchanged four identities. No cause for the transient disagreement is inferred."}
  ];
  return {schema:"heptatorch.optimizer3924.public-state.independent-peer.v1",
    status:"PASS_LIMITED_SOURCE_PEER_ACTUAL_PENDING",author_ready:I.author_ready,author_roster:I.author_roster,
    reconciliation:I.reconciliation,complete_author_finite_output:author,
    complete_author_finite_output_identity:U.identity(authorRaw),author_checks:165,
    independent_checks:checks.length,complete_independent_checks:checks,
    complete_logical_read_roster:logical_reads,complete_source_evidence:evidence,
    manual_semantic_review:semantic_review,confirmed_production_blockers:[],
    full_Torch_compatibility:false,actual_CPython:false,actual_NATIVE:false,actual_Torch:false,
    actual_Owner:false,actual_numeric:false,ref_writes:false,producer_or_runtime_changes:false,
    qualification_limits:ready.precise_limits,remaining_actual_requirements:lock.remaining_actual_requirements};
}
