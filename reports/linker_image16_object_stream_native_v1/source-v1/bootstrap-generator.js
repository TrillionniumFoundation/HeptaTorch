function deriveStreamedLinkerFixedBootstrap(input32,identity){
  function change(raw,edits){
    let out=raw;const ledger=[];
    for(const[purpose,before,after]of edits){
      if(out.split(before).length!==2)throw Error("one original edit: "+purpose);
      const position=out.indexOf(before),next=out.slice(0,position)+after+out.slice(position+before.length);
      if(next.split(after).length!==2||next.replace(after,before)!==out||next.slice(0,position)+before+next.slice(position+after.length)!==out)throw Error("dual inverse: "+purpose);
      ledger.push({purpose,position,before,after,original:identity(out),candidate:identity(next)});out=next;
    }
    let inverse=out;
    for(const e of ledger.slice().reverse()){
      if(inverse.slice(e.position,e.position+e.after.length)!==e.after)throw Error("interval inverse");
      inverse=inverse.slice(0,e.position)+e.before+inverse.slice(e.position+e.after.length);
    }
    if(inverse!==raw)throw Error("whole inverse");return{source:out,ledger};
  }
  if(identity(input32).sha256!=="ca2cf0082d1359c74c55eae45a26e1207623e65c6c218d6cbbe393dac7c02387")throw Error("exact original input32");
  const begin=input32.indexOf("        old = b'  v29:u64 = const()"),end=input32.indexOf('        (out / "bootstrap-authoring.txt")',begin);
  if(begin<0||end<=begin)throw Error("complete entropy interval");
  const edits=[
    ["scope",'"heptatorch.linker-input32.build.v1"','"heptatorch.linker-image16.build.v1"'],
    ["limits","INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 8 << 20, 16 << 20, 8 << 20","INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 32 << 20, 8 << 20"],
    ["new independent native pin",'"expected_native": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"','"expected_native": _IMAGE16_EXPECTED_SHA'],
    ["whole derivation inputs","        bind(Path(__file__))\n","        bind(Path(__file__))\n        bind(_IMAGE16_DERIVATION_PATH, _IMAGE16_DERIVATION_SHA)\n        bind(_IMAGE16_SOURCE_PATH, _IMAGE16_SOURCE_SHA)\n        if _IMAGE16_LOCK_PATH is not None:\n            bind(_IMAGE16_LOCK_PATH, _IMAGE16_LOCK_SHA)\n"],
    ["preserve original bootstrap prefix","startup.filter_prefix(filter_generator, STACK_BYTES, WORK_BYTES, 8 << 20)","startup.filter_prefix(filter_generator, STACK_BYTES, 16 << 20, 8 << 20)"],
    ["explicit full entropy inverse",input32.slice(begin,end),'        wide_entropy, source_admission = _IMAGE16_SOURCE.transform(entropy)\n        save(out / "source-admission.json", source_admission)\n'],
    ["all declared source changes",'entropy_changed_instruction="f0.v29 input length"','entropy_changes=source_admission["changes"]'],
    ["independent pin admission",'need(sha(executable) == PINS["expected_native"], "fixed native input32 linker identity")','need(PINS["expected_native"] is None or (sha(executable) == PINS["expected_native"]\n             and len(executable) == _IMAGE16_EXPECTED_BYTES), "declared independent image16 linker identity")'],
    ["separate tool name",'out / "generator-session-linker32"','out / "generator-session-linker-image16"'],
    ["honest discovery or pinned status",'status="PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"','status=_IMAGE16_SUCCESS_STATUS'],
    ["explicit source-only scope and derivation","candidate_executed=False, upstream_commit=UPSTREAM)","candidate_executed=False, upstream_commit=UPSTREAM,\n                      native_identity_locked=_IMAGE16_EXPECTED_SHA is not None,\n                      native_lock=_IMAGE16_LOCK_RECORD, build_derivation=_IMAGE16_PROOF)"]
  ];
  const original=change(input32,edits);
  const stream=change(original.source,[
    ["isolated build profile",'"heptatorch.linker-image16.build.v1"','"heptatorch.linker-image16.object-streamed-build.v1"'],
    ["bind all new whole inputs","        bind(Path(__file__))\n","        bind(Path(__file__))\n        for stream_path, stream_sha in sorted(_STREAM_FIXED_INPUTS.items()):\n            bind(Path(stream_path), stream_sha)\n"],
    ["separate output tool",'out / "generator-session-linker-image16"','out / "generator-session-linker-object-stream"'],
    ["explicit f0 f4 change scope","all_other_entropy_instructions_unchanged=True","all_other_entropy_instructions_unchanged=False,\n                      all_other_42_image16_functions_unchanged=True,\n                      new_object_streaming_profile=True"]
  ]);
  const nativeBody=s=>s.slice(s.indexOf("    def native("),s.indexOf("    def request("));
  const requestBody=s=>s.slice(s.indexOf("    def request("),s.indexOf("    try:\n        bind(Path(__file__))"));
  if(nativeBody(input32)!==nativeBody(stream.source)||requestBody(input32)!==requestBody(stream.source))throw Error("complete original actual native and request helpers changed");
  return{schema:"heptatorch.streamed-linker.complete-native-bootstrap-source-chain.v1",original:identity(input32),image16:identity(original.source),streamed:identity(stream.source),complete_original_image16_edits:original.ledger,complete_streamed_edits:stream.ledger,complete_original_image16_derived_source:original.source,complete_new_derived_source:stream.source,whole_global_and_coordinate_inverses:true,complete_original_native_helper_unchanged:identity(nativeBody(input32)),complete_original_request_helper_unchanged:identity(requestBody(input32)),native_executed:false};
}