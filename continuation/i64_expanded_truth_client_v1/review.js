async function reviewExpandedTruth(H,IO,inputPin){
  let n=0;const checks=[],bodies={};const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
  function need(ok,label){if(!ok)throw Error(label);n++;checks.push(label);}
  function ident(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(pin){if(Object.hasOwn(bodies,pin.path)){need(eq(H.identity(bodies[pin.path]),ident(pin)),"reused whole identity "+pin.path);return bodies[pin.path];}const raw=await IO.read(pin);need(eq(H.identity(raw),ident(pin)),"whole three-identity "+pin.path);bodies[pin.path]=raw;return raw;}
  function JSONat(pin){need(Object.hasOwn(bodies,pin.path),"physical JSON present "+pin.path);return JSON.parse(bodies[pin.path]);}
  const rawI=await read(inputPin),I=JSON.parse(rawI);
  need(I.schema==="heptatorch.i64-expanded-truth-client.input.v1","independent SOURCE-only input");
  need(I.files.length===I.complete_input_files,"complete input census");
  need(eq(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),"ordered unique ASCII path census");
  for(const pin of I.files)await read(pin);
  need(I.files.filter(p=>p.path.endsWith(".py")).length===I.complete_python_files,"all Python source census");
  need(I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes,"all complete file bytes");
  function role(v){if(!v||typeof v!=="object")return;if(typeof v.path==="string"&&typeof v.blob_sha==="string"&&Number.isSafeInteger(v.bytes)&&typeof v.sha256==="string"){need(I.files.some(p=>p.path===v.path&&eq(ident(p),ident(v))),"fixed role closure "+v.path);return;}if(Array.isArray(v)){v.forEach(role);return;}for(const[k,x]of Object.entries(v))if(k!=="files")role(x);}
  role(I);
  const T=JSONat(I.truth_input),D=JSONat(I.delta),O=JSONat(I.truth_derivation),S=JSONat(I.suite_derivation);
  const metadata=JSONat(I.metadata_input),md=JSONat(metadata.delta);
  need(eq(metadata.program,I.metadata_program)&&eq(metadata.source_files,I.source_files),"whole original metadata producer");
  need(eq(D.before,md.after),"exact metadata-expanded fourteen-file baseline");
  need(D.before_method===O.before_method&&D.after_method===O.after_method,"unchanged whole original truth repair");
  const before=bodies[I.current_client["heptatorch/_tensor.py"].path],after=bodies[I.candidate.path];
  const count=(raw,span)=>raw.split(span).length-1;
  need(count(before,D.before_method)===1&&count(after,D.after_method)===1,"one whole current truth method");
  need(before.replace(D.before_method,D.after_method)===after,"complete current Tensor forward");
  need(after.replace(D.after_method,D.before_method)===before,"complete current Tensor inverse");
  const ob=bodies[T.baseline_tensor.path],oa=bodies[T.client["_tensor.py"].path];
  need(count(ob,O.before_method)===1&&count(oa,O.after_method)===1,"one original whole truth method");
  need(ob.replace(O.before_method,O.after_method)===oa&&oa.replace(O.after_method,O.before_method)===ob,"original complete source forward and inverse");
  const names=Object.keys(I.current_client);
  need(names.length===14&&eq(names.slice().sort(),Object.keys(D.before).sort())&&eq(names.slice().sort(),Object.keys(D.after).sort()),"all fourteen source names");
  for(const name of names){const p=I.current_client[name],raw=bodies[p.path];need(eq(H.identity(raw),D.before[name]),"complete current before "+name);const candidate=name===D.target?after:raw;need(eq(H.identity(candidate),D.after[name]),"complete next after "+name);if(name!==D.target)need(eq(D.before[name],D.after[name]),"whole other module retained "+name);}
  need(eq(S.before,I.original_truth_suite)&&eq(S.after,I.current_truth_suite)&&S.literals.length===3,"exact independent SOURCE-only suite");
  let suite=bodies[I.original_truth_suite.path];for(let i=0;i<S.literals.length;i++){const e=S.literals[i];need(e.count===1&&count(suite,e.before)===1,"SOURCE suite unique forward "+i);suite=suite.replace(e.before,e.after);}
  need(suite===bodies[I.current_truth_suite.path],"entire current suite generated");
  for(let i=S.literals.length-1;i>=0;i--){const e=S.literals[i];need(count(suite,e.after)===1,"SOURCE suite unique inverse "+i);suite=suite.replace(e.after,e.before);}
  need(suite===bodies[I.original_truth_suite.path],"entire original SOURCE suite recovered");
  const fixed=JSONat(T.cases),R=JSONat(I.historical_truth_SOURCE);
  const stripStrings=bodies[I.historical_truth_SOURCE.path].replace(/"(?:\\.|[^"\\])*"/g,'""');
  const numbers=stripStrings.match(/-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g)||[];
  need(numbers.every(x=>!(/^-?\d+$/.test(x))||Number.isSafeInteger(Number(x))),"historical JSON integer lexemes retain exact JS values");
  need(R.status==="PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY"&&R.primary===null&&eq(R.retention,[]),"original actual SOURCE success remains original");
  need(eq(R.input.identity,ident(I.truth_input)),"original actual report exact whole input");
  need(R.protocol_fixture_only===true&&R.native_execution_performed===false&&R.full_PyTorch_qualification===false,"original evidence cannot grant native qualification");
  need(R.actual_python.implementation==="cpython"&&R.actual_python.isolated===1&&R.actual_python.no_site===1&&R.actual_python.dont_write_bytecode===true,"original actual isolated CPython evidence");
  need(fixed.cases.length===R.cases.length&&R.cases_passed===79&&R.truth_operations_passed===395&&R.original_mismatches_reproduced===24,"all original historical populations");
  need(eq(fixed.operations,["bool","if","not","and","or"]),"original ordered five truth operations");
  let mismatch=0;
  for(let i=0;i<79;i++){
    const c=fixed.cases[i],r=R.cases[i];
    need(c.id===r.id&&r.status==="PASS_SOURCE_FRONTEND_PROTOCOL_FIXTURE","original exact case order "+i);
    need(r.operations.length===5,"original complete five observations "+i);
    for(let j=0;j<5;j++){
      const name=fixed.operations[j],v=c.expected.value;
      const wanted=c.expected.kind==="raise"?c.expected:{kind:"return",value:name==="bool"?v:name==="if"?(v?"then":"else"):name==="not"?!v:name==="and"?(v?"marker":"tensor"):(v?"tensor":"marker")};
      need(r.operations[j].operation===name&&eq(r.operations[j].result,wanted),"original expected semantic result "+i+"/"+name);
      const calls=r.operations[j].complete_calls,pattern=c.expected.kind==="return"?[[13,96],[13,96],[13,96],[98]]:[[13,96]];
      need(eq(calls.map(x=>x.opcodes),pattern)&&calls.every(x=>x.lock_depth>=2),"original complete protocol observation "+i+"/"+name);
    }
    const wantedOld=c.expected.kind==="return"?c.expected:{kind:"raise",type:"ValueError",message:"item() requires exactly one Tensor element"};
    need(eq(r.old_method,wantedOld),"complete old method observation "+i);
    if(c.expected.kind==="raise")mismatch++;
  }
  need(mismatch===24&&R.negative_protocol_controls.length===4,"all original mismatches and negative cases");
  need(eq(R.negative_protocol_controls.map(x=>x.mode),["metadata","values","released","closed"]),"original ordered protocol/lifetime negatives");
  for(const r of R.negative_protocol_controls)need(r.result.kind==="raise"&&r.result.type==="ProtocolError","original complete negative "+r.mode);
  const code=bodies[I.program.path],currentSuite=bodies[I.current_truth_suite.path];
  for(const text of [
    "metadata.derive_metadata_client(", "apply_whole_method(A, custody, root, I, before14)",
    "reexecute_existing_source(A, custody, root, I, before_source, after14)",
    "current_suite.source_cases(root, suite_inputs, current)",
    "old_suite.source_cases(root, original_input, package)",
    "A.same(merged, before_source[\"merged_controls\"])",
    "A.same(meta, before_source[\"metadata_repair\"][\"candidate\"])",
    "A.same(semantic_projection(current_result), semantic_projection(original_result))",
    "PASS_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE_ONLY","FAIL_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE",
    "custody.stable()", "source_producer=I[\"program\"]",
    "current_SOURCE_only=True","native_numeric_qualification=False",
    "sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode",
    "progress(\"existing1837-on-truth-source\", existing)","progress(\"truth-source\", truth)"
  ])need(code.includes(text),"actual executable SOURCE connection "+text);
  for(const text of ["(13, HANDLE), (96, HANDLE, 6), (98, HANDLE, 0, 1)",
    "self.package.encode_packet([command])","struct.pack(\"<5Q\", dtype.value, dtype.itemsize, 1, 1, 0)",
    "[3, 3, 4, 4, 5, 5, 3]","else [3, 3]"])need(currentSuite.includes(text),"exact current SOURCE protocol "+text);
  need(I.execution.new_workflow===false&&I.execution.actual_HIA===false&&I.execution.actual_Torch===false,"independent no-WF no-native scope");
  need(I.source_requirements.current_execution==="PENDING_ACTUAL_CPYTHON","new actual execution remains pending");
  return{schema:"heptatorch.i64-expanded-truth-client.hosted-construction-review.v1",status:"PASS_COMPLETE_IMMUTABLE_SOURCE_CONSTRUCTION_ONLY",
    input:inputPin,whole_files:Object.keys(bodies).length,whole_bytes:Object.values(bodies).reduce((n,x)=>n+H.identity(x).bytes,0),
    checks:n,complete_check_labels:checks,runtime_files:I.complete_input_files,runtime_python:I.complete_python_files,runtime_bytes:I.full_file_bytes,
    production_literal_groups:1,SOURCE_suite_literal_groups:3,complete_original_historical_cases:79,
    complete_original_historical_truth_operations:395,source_pending:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false};
}
return reviewExpandedTruth;