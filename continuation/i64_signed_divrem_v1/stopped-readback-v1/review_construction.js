async function reviewI64DivremStoppedReader(H, IO, inputPin) {
  const checks=[], whole=new Map();
  const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label)};
  async function read(pin){if(whole.has(pin.path)){need(JSON.stringify(whole.get(pin.path).pin)===JSON.stringify(pin),"one pin for "+pin.path);return whole.get(pin.path).raw;}const raw=await IO.read(pin);need(JSON.stringify(H.identity(raw))===JSON.stringify({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole three identities "+pin.path);whole.set(pin.path,{pin,raw});return raw;}
  const I=JSON.parse(await read(inputPin));
  need(I.schema==="heptatorch.i64-divrem.stopped-readback.input.v1","exact independent reader input schema");
  need(I.status==="CANDIDATE_ACTUAL_CPYTHON_AND_NATIVE_READBACK_PENDING","actual execution explicitly pending");
  const core=JSON.parse(await read(I.frozen_core_input));
  need(core.programs.native_worker.blob_sha==="042b1f8a71410e06c2c304e14c2d21a3ff8e0b2f","original worker frozen");
  need(I.frozen_core_input.blob_sha==="6a248d9b82ed125cf8f4996f9c36176ec92ef839","original core input frozen");
  need(JSON.stringify(core.fixed_dependencies)===JSON.stringify(I.original_dependencies),"all complete original dependency pins unchanged");
  const got=await Promise.allSettled(I.original_dependencies.map(read));
  for(const x of got)if(x.status!=="fulfilled")throw x.reason;
  const reader=await read(I.programs.reader), controls=await read(I.programs.source_controls);
  const worker=whole.get(core.programs.native_worker.path).raw;
  const support=whole.get(core.native_support.support.path).raw;
  const transport=whole.get(core.native_support.owner_transport.path).raw;
  const snippets=[
    ["closed frames",reader,"0 < len(requests) == len(responses) <= ROW_LIMIT"],
    ["exact request replay",reader,"request == requests[at]"],
    ["no unused gzip bytes",reader,"and not decoder.unused_data"],
    ["exact gzip extent and digest",reader,'len(raw) == length and decoder.eof'],
    ["typed Owner pointer",reader,'type(item["pointer"]) is int and 0 <= item["pointer"] < 1 << 64'],
    ["typed Owner length",reader,'type(item["length"]) is int and 0 <= item["length"] <= MAX_OWNER'],
    ["Owner pointer-empty relation",reader,'(item["pointer"] == 0) == (item["length"] == 0)'],
    ["exact owner file",reader,'"owners/" + item["sha256"] + ".bin.gz"'],
    ["exact frame location",reader,'item["frame"] == self.session.frames'],
    ["explicit original live checkpoint",reader,'A.same(saved, W.owner_record(A, state))'],
    ["unchanged numerical comparator called",reader,"W.numerical_case(A, replay, reference_row, S)"],
    ["original methods inherited",reader,"class ReplayRun(S.Run):"],
    ["exact returned case",reader,"A.same(saved, reconstructed) and case_raw == A.encode(reconstructed)"],
    ["all frame consumption",reader,"replay.session.frames == len(requests)"],
    ["all owner consumption",reader,'replay.owner_at == len(observations["owners"])'],
    ["all live checkpoints",reader,"not checkpoints and len(replay.explicit_live_checks) == checkpoint_total"],
    ["original observation whole writer",reader,'json.dumps(wanted_observations, indent=2, sort_keys=True)'],
    ["original transport whole writer",reader,"json.dumps(wanted_transport, indent=2)"],
    ["whole report regenerated",reader,"A.same(report, expected_report) and report_raw == A.encode(expected_report)"],
    ["closed output files",reader,'set(before_inventory["files"]) == allowed_files'],
    ["closed output directories",reader,'set(before_inventory["directories"]) == allowed_dirs'],
    ["full pre-post inventory",reader,"A.same(before_inventory, after_inventory)"],
    ["each inventoried file wholly read",reader,'str(path) in selected and A.same(physical, fact(path)["stat"])'],
    ["original required input custody",reader,"A.same(original_custody[path], fact(path))"],
    ["no global custody return alias",reader,'for path in sorted(selected)'],
    ["custody full stable",reader,"custody.stable()"],
    ["whole fixed oracle rebinding",reader,"W.bind_reference("],
    ["full source closure",reader,'for pin in I["fixed_dependencies"]:'],
    ["50 cases",reader,"len(results) == 50"],
    ["183 actions",reader,'sum(len(row["actions"]) for row in results) == 183'],
    ["33 and150 actions",reader,"original_count == 33 and new_count == 150 and len(runs) == 5"],
    ["no original constructor",reader,"# Deliberately do not invoke Run.__init__ or wire.Session."],
    ["private original finish boundary",transport,"assert self.exit_code==expected and not error and not extra"],
    ["original live check retained",transport,"assert live==1"],
    ["original error Owner full equality",support,"need(before == after and not result"],
    ["original next success full Owner equality",worker,"recovery_owner == error_after"],
    ["original released ownership",worker,"final.live_tensor_count() == 0 and not final.geometry_holds()"],
    ["format controls explicit synthetic",controls,'status="PASS_SYNTHETIC_FORMAT_CONTROLS_ONLY"'],
    ["format controls no native",controls,"actual_native_executed=False"],
    ["format controls no oracle",controls,"actual_Torch_executed=False"],
    ["format controls no real replay",controls,"native_output_replayed=False"],
    ["format counts",controls,"len(controls) == 17"],
    ["format refusal counts",controls,'sum(row["expected_rejection"] for row in controls) == 15'],
    ["float extent negative",controls,'refused("float_extent"'],
    ["boolean extent negative",controls,'refused("boolean_extent"'],
    ["trailing gzip negative",controls,'refused("trailing_gzip_byte"'],
    ["concatenated gzip negative",controls,'refused("concatenated_gzip"']
  ];
  for(const [label,raw,snippet] of snippets)need(raw.includes(snippet),label);
  const codeOnly=reader.split("\n").filter(x=>!x.trim().startsWith("#")).join("\n");
  for(const forbidden of ["subprocess.", "os.fork(", "os.getpid(", "os.environ", "wire.Session(", "session.finish(", "session.owner(", "A.put(", ".write_text(", ".write_bytes("])
    need(!codeOnly.includes(forbidden),"no reader operation "+forbidden);
  need((controls.match(/    positive\("/g)||[]).length===2,"two declared synthetic positive invocations");
  need((controls.match(/    refused\("/g)||[]).length===15,"fifteen declared synthetic negative invocations");
  need(I.caller_contract.freeze_worker_return_before_any_further_custody_reads==="A.decode(A.encode(returned))","freeze original return alias before extending custody");
  need(reader.includes("current_consumer_PID_in_result=False")&&reader.includes("old_parent_or_native_process_liveness_required=False"),"no current or live parent identity in stable result");
  need(reader.includes("independent_retained_stderr_or_EOF_boolean_file=False"),"no invented original EOF file");
  need(reader.includes("original_wider_caller_custody_retained_in_report_not_reauthorized=True"),"wider caller evidence not silently authorized");
  function topFunction(raw,name){const start=raw.indexOf("\ndef "+name+"(");if(start<0)throw Error(name);const end=raw.indexOf("\ndef ",start+1);return raw.slice(start+1,end<0?raw.length:end).replace(/\n+$/,"")+"\n";}
  const original_functions=["bind_reference","owner_record","input_pair","numerical_case"].map(name=>{const raw=topFunction(worker,name);return{name,identity:H.identity(raw),complete_source:raw};});
  const baseStart=support.indexOf("class Run:\n"),baseEnd=support.indexOf("\ndef ",baseStart);
  const originalRun=support.slice(baseStart,baseEnd<0?support.length:baseEnd);
  const ordered=[...whole.values()].sort((a,b)=>a.pin.path.localeCompare(b.pin.path));
  return {schema:"heptatorch.i64-divrem.stopped-readback.hosted-construction-review.v1",
    status:"PASS_COMPLETE_HOSTED_CONSTRUCTION_SCOPE_ONLY",predicates:checks.length,checks:checks.sort(),
    complete_files:ordered.map(x=>x.pin),complete_bytes:ordered.reduce((a,x)=>a+x.pin.bytes,0),
    original_functions,complete_original_Run:{identity:H.identity(originalRun),complete_source:originalRun},
    expected_actual_population:I.expected_population,
    caller_contract:I.caller_contract,evidence_limits:I.evidence_limits,
    actual_CPython:false,actual_synthetic_Python_controls:false,actual_native_readback:false,
    actual_HIA:false,actual_Torch:false,qualification:false};
}
