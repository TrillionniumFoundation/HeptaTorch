async function deriveF64MeanADWorkflow(I,B,H) {
  const checks=[],need=(v,m)=>{checks.push({check:m,passed:!!v});if(!v)throw Error(m);},
    canonical=x=>Array.isArray(x)?x.map(canonical):(x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x),
    same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),
    ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),count=(s,t)=>s.split(t).length-1;
  async function read(p){const s=await B(p);need(typeof s==="string"&&same(H.identity(s),ident(p)),"whole source "+p.path);return s;}
  const before=await read(I.before),oldF=JSON.parse(await read(I.old_fixture)),F=JSON.parse(await read(I.fixture));
  const driver=await read(I.driver),outerProgram=await read(I.outer.program),outerInput=JSON.parse(await read(I.outer.input));
  const boundedSource=await read(I.bounded_deriver);
  need(before.charCodeAt(0)!==0xfeff&&/^[\x00-\x7f]*$/.test(before),"complete ASCII workflow before for exact byte offsets");
  need(oldF.files.length===138&&F.files.length===158&&F.paired_cases===71&&F.native_only_controls===14&&F.full_comparisons_planned===142,"fixed whole fixture and AD scope");
  need(same(F.programs.driver,I.driver)&&same(outerInput.wrapper,I.outer.program),"complete actual driver and final wrapper");
  need(outerInput.collectors.length===1&&outerInput.collectors[0].key==="f64_mean_ad"&&same(outerInput.collectors[0].driver,I.driver)&&same(outerInput.collectors[0].fixture,I.fixture),"one explicit AD outer input and fixture");
  need(outerInput.collectors[0].fixture_argument==="--fixture-sha256"&&outerInput.collectors[0].fixture_path_argument===null,"actual original collector CLI shape");
  function steps(s){const a=[...s.matchAll(/^      - name: ([^\n]+)\n/gm)];return a.map((m,i)=>({name:m[1],text:s.slice(m.index,i+1<a.length?a[i+1].index:s.length),at:m.index}));}
  const oldSteps=steps(before);need(oldSteps.length===49,"complete original49 steps");
  const oldPrefix="continuation/f64_mean_noad_v1/native-qualification-v1/",newPrefix=I.prefix;
  const edits=[];
  let current=before;
  function once(old,next,label){need(old!==next&&old.length>0&&count(current,old)===1,"one exact literal "+label);const at=current.indexOf(old);edits.push({label,offset_bytes:at,before:old,after:next});current=current.slice(0,at)+next+current.slice(at+old.length);}
  function all(old,next,expected,label){need(old!==next&&count(current,old)===expected,"exact literal count "+label);for(let n=0;n<expected;n++){const at=current.indexOf(old);edits.push({label:label+"#"+n,offset_bytes:at,before:old,after:next});current=current.slice(0,at)+next+current.slice(at+old.length);}}
  function changeStep(index,transform,label){const s=steps(current)[index];const next=transform(s.text);once(s.text,next,label);}
  function transform(raw,old,next,expected,label){need(count(raw,old)===expected&&old!==next,"step literal count "+label);return raw.split(old).join(next);}
  const triggerStart=current.indexOf("    paths:\n"),triggerEnd=current.indexOf("\npermissions:",triggerStart);
  need(triggerStart>=0&&triggerEnd>triggerStart,"exact original trigger block");
  const oldTrigger=current.slice(triggerStart,triggerEnd),oldPaths=[...oldTrigger.matchAll(/^      - ([^\n]+)$/gm)].map(m=>m[1]);
  need(new Set(oldPaths).size===oldPaths.length&&oldPaths.includes(I.before.path)&&oldPaths.includes(I.old_fixture.path),"unique original triggers");
  const explicitOldExtras=oldPaths.filter(p=>p!==I.before.path&&p!==I.old_fixture.path&&!oldF.files.some(x=>x.path===p));
  const triggerPaths=[I.after_path,...new Set([...F.files.map(p=>p.path),I.fixture.path,...explicitOldExtras])].sort((a,b)=>a===I.after_path?-1:b===I.after_path?1:a.localeCompare(b));
  need(new Set(triggerPaths).size===triggerPaths.length&&!triggerPaths.includes(I.outer.program.path)&&!triggerPaths.includes(I.outer.input.path),"complete runtime trigger scope before bounded two-path insertion");
  once(oldTrigger,"    paths:\n"+triggerPaths.map(p=>"      - "+p+"\n").join(""),"complete explicit AD fixture triggers");
  once("name: Unified4005 F64 MSE scalar view44 native\n","name: F64 global mean gradient native\n","explicit isolated workflow title");
  all("hia-f64-mean-noad","hia-f64-mean-ad",count(current,"hia-f64-mean-noad"),"isolated workflow concurrency, scope and artifact names");
  for(const [index,n]of [[6,4],[15,3],[16,5],[45,3],[46,2]])
    changeStep(index,s=>transform(s,oldPrefix,newPrefix,n,"actual entry path "+index),"complete step actual paths "+index);
  const oldTuple={...I.old_fixture,path:I.fixture.path};
  once(JSON.stringify(oldTuple),JSON.stringify(I.fixture),"complete actual fixture tuple");
  for(const role of ["driver","prepare","build","gate"]){
    const old=oldF.programs[role],next=F.programs[role],n=count(current,old.sha256);
    need(n>0,"existing actual SHA pin "+role);all(old.sha256,next.sha256,n,"whole program SHA "+role);
  }
  const oldSHAcount=count(current,I.old_fixture.sha256);need(oldSHAcount>0,"existing fixture SHA checks");
  all(I.old_fixture.sha256,I.fixture.sha256,oldSHAcount,"complete fixture SHA in every actual phase");
  once("assert len(interface_fixture_raw) == "+I.old_fixture.bytes+" and",
       "assert len(interface_fixture_raw) == "+I.fixture.bytes+" and","archive exact fixture byte length");
  const outerPins=[I.outer.program,I.outer.input];
  changeStep(6,s=>{
    s=transform(s,'          rows=value["files"]+[fixture]\n',
      '          outer_inputs=json.loads(r'+ "'''" +JSON.stringify(outerPins)+"''')\n"+
      '          rows=value["files"]+[fixture]+outer_inputs\n',1,"explicit outer sources in both checkout checks");
    s=transform(s,'==139\n','=='+(F.files.length+3)+'\n',1,"complete actual checkout population");
    return s;
  },"complete source preflight includes final independent supervision inputs");
  changeStep(15,s=>transform(s,"complete F64 mean noAD candidate","complete F64 mean AD candidate",1,"AD source label"),"source preparation display");
  changeStep(45,s=>{
    const changes=[
      ["Execute all36 F64 mean cases and12 controls per cold and require all72 strict comparisons","Execute all71 F64 mean AD cases and14 controls per cold and require all142 strict comparisons",1],
      ["heptatorch.f64.mean-noad.","heptatorch.f64.mean-ad.",2],
      ["PASS_ISOLATED_F64_MEAN_NOAD_COMPLETE36X2_STRICT_COMPARISON","PASS_ISOLATED_F64_MEAN_AD_COMPLETE71X2_STRICT_COMPARISON",1],
      ["PASS_COMPLETE_EXACT_FIXED_F64_MEAN_CASES","PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES",1],
      ['len(report["complete_comparisons"])==72','len(report["complete_comparisons"])==142',1],
      ['len(compared["complete_comparisons"])==36','len(compared["complete_comparisons"])==71',1],
      ['report["actual_native_paired_cases"]==72','report["actual_native_paired_cases"]==142',1],
      ['report["actual_native_only_controls"]==24','report["actual_native_only_controls"]==28',1],
      ["actual_finite_comparisons=72","actual_finite_comparisons=142",1],
      ["actual_native_only_controls=24","actual_native_only_controls=28",1]
    ];
    for(const [old,next,n]of changes)s=transform(s,old,next,n,"actual strict predicate "+old);
    return s;
  },"complete original actual block with fixed71/14/142 scope");
  changeStep(46,s=>{
    const old='interface_fixture["files"]+[dict(path="'+I.fixture.path+'")]';
    const next='interface_fixture["files"]+[dict(path="'+I.fixture.path+'"),dict(path="'+I.outer.program.path+'"),dict(path="'+I.outer.input.path+'")]';
    s=transform(s,old,next,1,"whole outer execution source archive");
    s=transform(s,"all72 comparisons,24 controls,two empty Owner proofs","all142 comparisons,28 controls,two empty Owner proofs",1,"complete AD artifact description");
    return s;
  },"complete original PAX includes all new sources, raw supervision and original outcomes");
  const intermediate=current,intermediatePin={path:I.after_path,...H.identity(intermediate)},middleSteps=steps(intermediate);
  need(middleSteps.length===49,"complete49 intermediate steps");
  const changedIndexes=[6,15,16,45,46,48];
  for(let i=0;i<49;i++)if(!changedIndexes.includes(i))need(oldSteps[i].text===middleSteps[i].text,"complete unchanged preparation/archive step "+i);
  let restored=intermediate;
  for(const e of [...edits].reverse()){
    need(restored.slice(e.offset_bytes,e.offset_bytes+e.after.length)===e.after,"exact sequential inverse "+e.label);
    restored=restored.slice(0,e.offset_bytes)+e.before+restored.slice(e.offset_bytes+e.after.length);
  }
  need(restored===before,"complete NoAD workflow inverse");
  const boundedInput={schema:"heptatorch.collector-bounds.workflow-derivation-input.v1",expected_workflow_count:1,outer:I.outer,budgets:I.budgets,
    baseline_commit:I.publication,workflows:[{key:"f64_mean_ad",before:intermediatePin,driver:I.driver,fixture:I.fixture,scope:"F64_MEAN_SCOPE",actual_step_id:"f64_mean_actual",original_step_count:49,actual_step_index:45,fixture_argument:"--fixture-sha256",fixture_path_argument:null}],
    claim_boundary:{original_candidate_collector_and_fixture_bytes_unchanged:true,original_cancellation_cause_unknown:true,prior_runs_reclassified:false}};
  const deriveBounded=Function(boundedSource+";return deriveBoundedCollectorWorkflows")();
  const bounded=await deriveBounded(boundedInput,p=>same(ident(p),ident(intermediatePin))?intermediate:B(p),H);
  need(bounded.outputs.length===1&&bounded.outputs[0].complete_inverse===intermediate,"whole independent outer supervision inverse");
  const output=bounded.outputs[0],final=output.complete_after,finalSteps=steps(final);
  need(finalSteps.length===49&&finalSteps[45].text.includes("timeout-minutes: 75")&&count(finalSteps[45].text," collect ")===1,"one actual collector and fixed49 final steps");
  need(finalSteps[45].text.includes('--output "$F64_MEAN_SCOPE/collector-supervision"')&&finalSteps[45].text.includes('--output "$F64_MEAN_SCOPE/qualification"'),"separate exact sibling output roots");
  need(finalSteps[45].text.includes("timeout --signal=TERM --kill-after=30s 300s"),"independent bounded original strict postvalidation");
  need(finalSteps[46].text===middleSteps[46].text&&finalSteps[47].text===middleSteps[47].text&&finalSteps[48].text===middleSteps[48].text,"all original always preservation blocks unchanged by outer supervision");
  const finalPaths=[...final.slice(final.indexOf("    paths:\n"),final.indexOf("\npermissions:")).matchAll(/^      - ([^\n]+)$/gm)].map(m=>m[1]);
  for(const p of [...F.files,I.fixture,I.outer.program,I.outer.input])need(finalPaths.includes(p.path),"exact runtime trigger "+p.path);
  need(new Set(finalPaths).size===finalPaths.length,"all unique final trigger paths");
  for(const c of ['==142','==71','==28','==2','tolerance_used','source_predictions_used_as_oracle','original_private_eleven_checks_unchanged','mean_application_qualified'])
    need(finalSteps[45].text.includes(c),"original full strict assertion retained "+c);
  need(finalSteps[45].text.includes('report["mean_application_qualified"] is False'),"no native result promoted before actual observation");
  return {schema:"heptatorch.f64.mean-ad.complete-workflow-derivation.v1",status:"PASS_FINITE_COMPLETE_WORKFLOW_FORWARD_INVERSE_ONLY",
    before:I.before,after:output.after,complete_before:before,complete_intermediate:intermediate,complete_after:final,complete_inverse:restored,
    intermediate_pin:intermediatePin,edits,outer_derivation_input:boundedInput,outer_complete_derivation:bounded,
    fixed_fixture:I.fixture,fixed_driver:I.driver,final_outer:I.outer,
    step_count:49,unchanged_original_steps:43,actual_fixed_sources:F.files.length+3,exact_trigger_count:finalPaths.length,
    checks,complete_checks:checks.length,bounded_checks:bounded.complete_checks,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
