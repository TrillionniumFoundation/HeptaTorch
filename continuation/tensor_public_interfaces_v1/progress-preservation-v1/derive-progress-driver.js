async function derivePublic11Progress(I, readWhole, H) {
  const checks=[];
  function need(ok,label,details={}) { if(!ok)throw Error(label);checks.push({label,...details}); }
  function same(raw,pin,label) { const got=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),label,{identity:got}); }
  const B={};
  for (const [role,pin] of Object.entries(I.inputs)) { B[role]=await readWhole(pin);same(B[role],pin,"whole fixed "+role); }
  need(I.schema==="heptatorch.public11.progress-preservation.fixed-input.v1","fixed schema");
  let body=B.driver;
  for (const e of I.edits) {
    need(H.utf8(body).length===body.length,"ASCII byte offset "+e.id);
    need(body.slice(e.offset_bytes,e.offset_bytes+e.before.length)===e.before,"exact edit "+e.id,{offset_bytes:e.offset_bytes});
    need(body.indexOf(e.before)===e.offset_bytes && body.lastIndexOf(e.before)===e.offset_bytes,"unique edit "+e.id);
    body=body.slice(0,e.offset_bytes)+e.after+body.slice(e.offset_bytes+e.before.length);
  }
  same(body,I.outputs.driver,"complete candidate");
  let inverse=body;
  for(const e of [...I.edits].reverse()) {
    need(inverse.slice(e.offset_bytes,e.offset_bytes+e.after.length)===e.after,"exact inverse "+e.id);
    inverse=inverse.slice(0,e.offset_bytes)+e.before+inverse.slice(e.offset_bytes+e.after.length);
  }
  need(inverse===B.driver,"entire original driver restored");
  function blocks(raw) {
    const m=[...raw.matchAll(/^(class|def) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)];
    return Object.fromEntries(m.map((x,j)=>[x[2],raw.slice(x.index,j+1<m.length?m[j+1].index:raw.length)]));
  }
  const oldBlocks=blocks(B.driver),newBlocks=blocks(body),unchanged=[];
  for(const name of Object.keys(oldBlocks)) if(!["child","collect"].includes(name)) {
    need(oldBlocks[name]===newBlocks[name],"whole original helper or class "+name);
    unchanged.push({name,identity:H.identity(oldBlocks[name])});
  }
  need(Object.keys(newBlocks).filter(n=>!(n in oldBlocks)).join(",")==="ProgressRecorder,ObservedSuiteAPI,retain_child_progress","three observation-only definitions");
  const oldFixture=JSON.parse(B.fixture),fixture=JSON.parse(B.fixture);
  need(JSON.stringify(oldFixture,null,2)+"\n"===B.fixture,"original fixture complete serializer");
  need(oldFixture.programs.driver.path===I.inputs.driver.path,"original executable role");
  fixture.programs.driver=I.outputs.driver;
  let replacements=0;
  fixture.files=fixture.files.map(p=>{if(p.path===I.inputs.driver.path){replacements++;return I.outputs.driver;}return p;})
    .sort((a,b)=>a.path.localeCompare(b.path));
  need(replacements===1,"one executable physical input replacement");
  const fixtureRaw=JSON.stringify(fixture,null,2)+"\n";
  same(fixtureRaw,I.outputs.fixture,"complete derived fixture");
  const restored=JSON.parse(fixtureRaw);
  restored.programs.driver=oldFixture.programs.driver;
  restored.files=restored.files.map(p=>p.path===I.outputs.driver.path?oldFixture.programs.driver:p)
    .sort((a,b)=>a.path.localeCompare(b.path));
  need(JSON.stringify(restored,null,2)+"\n"===B.fixture,"complete fixture inverse");
  for(const key of Object.keys(oldFixture)) if(!["programs","files"].includes(key))
    need(JSON.stringify(fixture[key])===JSON.stringify(oldFixture[key]),"whole fixture unchanged field "+key);
  for(const role of ["native_adapter","suite"])
    need(JSON.stringify(fixture.programs[role])===JSON.stringify(oldFixture.programs[role]),"same original program "+role);
  need(fixture.files.length===36 && fixture.paired_cases===76 && fixture.native_only_controls===2
    && fixture.full_comparisons_planned===152 && fixture.per_child_timeout_seconds===600
    && fixture.complete_empty_Owner_proofs_planned===6,"unchanged complete population and supervision");
  const oldCompare=B.driver.slice(B.driver.indexOf('        reference,a,b='),B.driver.indexOf('        report["status"]="PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2"'));
  const newCompare=body.slice(body.indexOf('        reference,a,b='),body.indexOf('        report["status"]="PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2"'));
  need(oldCompare===newCompare,"all original complete152 comparison bytes unchanged");
  return {schema:"heptatorch.public11.progress-preservation.complete-derivation.v1",
    status:"PASS_COMPLETE_SOURCE_FORWARD_INVERSE_ONLY",check_count:checks.length,checks,
    inputs:I.inputs,outputs:I.outputs,driver:{before:B.driver,after:body,inverse,edits:I.edits},
    fixture:{before:B.fixture,after:fixtureRaw,inverse:JSON.stringify(restored,null,2)+"\n"},
    unchanged_original_helpers:unchanged,original_complete_comparison_body:oldCompare,
    unchanged_original_inputs:{suite:I.inputs.suite,native_adapter:I.inputs.native_adapter,
      Runtime:I.inputs.Runtime,supervisor:I.inputs.supervisor,physical_common:I.inputs.physical_common},
    execution:{actual_CPython:false,actual_file_IO:false,actual_native:false,actual_Torch:false,
      native_numerical_verdict_claimed:false,workflow_created:false,CI_triggered:false},
    scope:"Driver observations and existing partial-file retention only. Original suite/API operations, Owner, comparison and supervisor remain the fixed originals."};
}
