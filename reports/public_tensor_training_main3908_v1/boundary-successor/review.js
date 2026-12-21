async function reviewTrainingBoundarySource(P,U,G,readRaw) {
  const checks=[],reads=[],cache=new Map();
  const id=s=>({blob_sha:G(s,U),...U.identity(s)});
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label){if(!ok)throw Error("training boundary SOURCE: "+label);checks.push({label,passed:true});}
  async function full(pin){
    const expected={blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};
    if(cache.has(pin.blob_sha)){need(equal(id(cache.get(pin.blob_sha)),expected),"whole repeated pin "+pin.blob_sha);return cache.get(pin.blob_sha);}
    const raw=await readRaw(pin);need(typeof raw==="string"&&equal(id(raw),expected),"whole complete source "+pin.blob_sha);
    cache.set(pin.blob_sha,raw);reads.push(expected);return raw;
  }
  function inverse(D,label){
    need(equal(id(D.complete_before),D.before_identity),label+" complete before identity");
    need(equal(id(D.complete_after),D.after_identity),label+" complete after identity");
    let s=D.complete_before;
    for(const e of D.edits){
      need(equal(id(s),e.before_image)&&s.slice(e.offset,e.offset+e.before.length)===e.before,label+" exact forward "+e.label);
      s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);
      need(equal(id(s),e.after_image),label+" entire after "+e.label);
    }
    need(s===D.complete_after,label+" complete forward");
    for(const e of [...D.edits].reverse()){
      need(s.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact reverse "+e.label);
      s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);
      need(equal(id(s),e.before_image),label+" reverse identity "+e.label);
    }
    need(s===D.complete_before&&s===D.complete_inverse,label+" entire inverse");
  }
  need(P.schema==="heptatorch.training-functional.boundary-successor-source.v1","exact SOURCE schema");
  inverse(P.runtime_successor,"runtime");
  inverse(P.cases_successor,"five cases");
  need(P.runtime_successor.edits.length===2&&P.cases_successor.edits.length===2,"only four explicit successor edits");
  const f=P.clone_scope.entire_source_functions;
  need(f.length===26&&new Set(f.map(x=>x.name)).size===26,"26 complete unique clone-source functions");
  for(const row of f){
    const current=await full(row.provider),previous=await full(row.complete_parent.provider);
    need(current.slice(row.start,row.end)===row.complete_body,"whole current function "+row.name);
    need(previous.slice(row.complete_parent.start,row.complete_parent.end)===row.complete_parent.body,"whole parent function "+row.name);
    need(row.complete_body===row.complete_parent.body&&equal(id(row.complete_body),row.identity),"exact preserved complete body "+row.name);
  }
  const rs=P.runtime_successor.complete_after,cs=P.cases_successor.complete_after;
  function direct(raw,name){
    const start=raw.indexOf("    def "+name+"(");need(start>=0&&raw.indexOf("    def "+name+"(",start+1)<0,"one direct "+name);
    const candidates=["\n    def ","\n    @","\nclass "].map(x=>raw.indexOf(x,start+1)).filter(x=>x>=0);
    return raw.slice(start,candidates.length?Math.min(...candidates):raw.length);
  }
  const clone=direct(rs,"_clone");
  for(const text of ['before["dtype_code"] not in (0, 4)','before["strides"] != tuple(reversed(expected))',
      'source_after == before','after["storage"] != before["storage"]',
      'after["version_handle"] != before["version_handle"]','after["version"] == 0',
      'after["storage_offset"] == 0','after["storage_numel"] == after["numel"]',
      'result._handle != value._handle','"non-contiguous preserve_format is not qualified"',
      'record, = self._exchange_locked([(18, value._handle)])']){
    need(clone.includes(text),"explicit clone boundary "+text);
  }
  need(clone.indexOf('before["dtype_code"] not in')<clone.indexOf("[(18, value._handle)]"),
       "unsupported scope is refused before native18");
  need(clone.indexOf("source_after =")<clone.indexOf("result._training_f64_graph"),"full postconditions precede public result");
  const beforeCases=P.cases_successor.complete_before;
  const oldStart=beforeCases.indexOf("def scenario(B, name):"),oldEnd=beforeCases.indexOf("\n\ndef comparison_view");
  need(cs.includes(beforeCases.slice(oldStart,oldEnd).replace("def scenario(B, name):","def _scenario(B, name):")),
       "all five original case bodies remain complete");
  const w=cs.slice(cs.indexOf("def scenario(B, name):"),cs.indexOf("def comparison_view"));
  for(const text of ['default_call("observe")','default_call("configure", "float32")',
      'default_call("restore", policy["before"])','if policy["restored"] != policy["before"]:',
      'policy["restoration_failure"] = dict','if primary is None:\n                raise',
      'primary.add_note("scalar default restoration also failed: "', 'finally:\n            B.training_partial["default_dtype_policy"] = policy']){
    need(w.includes(text),"explicit per-case default boundary "+text);
  }
  need(w.indexOf('default_call("configure", "float32")')<w.indexOf("_scenario(B, name)"),
       "F32 default precedes every original case action");
  need(P.default_dtype_scope.complete_original_backend_source.includes("[(60081,)]")
       &&P.default_dtype_scope.complete_original_backend_source.includes("[(60080,codes[dtype])]")
       &&P.default_dtype_scope.complete_original_backend_source.includes("get_default_dtype()")
       &&P.default_dtype_scope.complete_original_backend_source.includes("set_default_dtype("),
       "actual native60081/60080 and original Torch default methods are bound");
  need(equal(id(P.default_dtype_scope.complete_original_backend_source),
       {blob_sha:P.default_dtype_scope.backend_identity.blob_sha,bytes:P.default_dtype_scope.backend_identity.bytes,
        sha256:P.default_dtype_scope.backend_identity.sha256}),"whole actual backend identity");
  need(equal(id(P.control_source),P.control_identity),"complete future CPython control source identity");
  for(const x of ["ast.parse(runtime_source)","ast.parse(case_source)",'"primary-and-cleanup-failure"',
       '"body-changes-default"','"configure-fails"','"both-fail"','"observe-fails"',
       "PASS_COMPLETE_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS"]){
    need(P.control_source.includes(x),"full controls bind actual source and boundary "+x);
  }
  need(P.controls.cases===20&&P.controls.CPython_executed===false&&P.controls.native===false&&P.controls.Torch===false,
       "20 generated controls have not been represented as executed");
  need(P.qualification.installable===false&&P.qualification.actual_native===false
       &&P.qualification.actual_CPython===false&&P.qualification.actual_Torch===false
       &&P.qualification.old_image_qualification_transferred===false,"new admission and actual remain pending");
  need(P.reviewer_history.status==="SOURCE_REVIEWER_FAILED"
       &&P.reviewer_history.production_changed===false,"original provider-index reviewer error retained");
  return {schema:"heptatorch.training-boundaries.complete-source-review.v1",status:"PASS_COMPLETE_SOURCE_BOUNDARIES",
      runtime:P.runtime_successor.after_identity,cases:P.cases_successor.after_identity,
      controls:P.control_identity,complete_source_reads:reads,complete_checks:checks,
      generated_CPython_control_cases:20,actual_CPython:false,actual_native:false,actual_Torch:false,
      complete_new_image_admission_pending:true};
}