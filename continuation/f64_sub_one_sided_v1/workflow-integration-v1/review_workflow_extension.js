function reviewSub18WorkflowExtension(input,bodies,H){
  const reads=[],checks=[];function need(ok,name){if(!ok)throw Error("Sub18 integration review: "+name);checks.push(name);}
  function same(a,b){const c=v=>Array.isArray(v)?v.map(c):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,c(v[k])])):v;return JSON.stringify(c(a))===JSON.stringify(c(b));}
  function read(p){const raw=bodies[p.path];need(typeof raw==="string"&&same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole actual input "+p.path);reads.push(p);return raw;}
  need(input.schema==="heptatorch.f64-sub-one-sided.workflow-review-input.v1","exact finite review input");
  const p=read(input.program),w=read(input.workflow),m=read(input.downstream),run=read(input.runner),source=read(input.source_checker);
  const A=new Function(p+";return {inspectSub18Base60,sub18Steps,sub18OutputGuard};")();
  const positive=A.inspectSub18Base60(w,m,H),negative=[];
  function reject(name,fn){try{fn();throw Error("EXPECTED_REJECTION_MISSING");}catch(e){if(e.message==="EXPECTED_REJECTION_MISSING")throw e;negative.push({name,type:e.name,complete_message:e.message,scope:"SOURCE_INPUT_REJECTION_ONLY"});}}
  reject("artifact permission changed",()=>A.inspectSub18Base60(w.replace("  actions: read\n","  actions: none\n"),m,H));
  const step=A.sub18Steps(w)[50],condition="        if: ${{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}\n";
  need(step.body.includes(condition),"negative control targets actual Sub12 step, not first shared condition");
  reject("Sub12 installation condition removed",()=>A.inspectSub18Base60(w.replace(step.body,step.body.replace(condition,"        if: success()\n")),m,H));
  reject("source census changed",()=>{const x=JSON.parse(m);x.source_files_count++;return A.inspectSub18Base60(w,JSON.stringify(x,null,2)+"\n",H);});
  reject("duplicate immutable source",()=>{const x=JSON.parse(m);x.source_files.push(x.source_files[0]);x.source_files_count++;return A.inspectSub18Base60(w,JSON.stringify(x,null,2)+"\n",H);});
  reject("output escapes parent",()=>{const x=JSON.parse(m);x.repository_roles.outputs="$RUNNER_TEMP/outside";return A.inspectSub18Base60(w,JSON.stringify(x,null,2)+"\n",H);});
  reject("logger mislabeled Sub18",()=>{const x=JSON.parse(m);x.public_diagnostics_logger.sub_relative="f64-sub18-diagnostic/report.json";return A.inspectSub18Base60(w,JSON.stringify(x,null,2)+"\n",H);});
  for(const v of ["../outside","/absolute","f64-sub18-diagnostic/child","sub18-SOURCE.console"])reject("unsupported relative "+v,()=>A.sub18OutputGuard(v));
  need(source.includes('p.add_argument("--diagnostic-sha256",required=True)')&&source.includes('p.add_argument("--output",type=Path,required=True)'),"actual SOURCE flags");
  need(run.includes('for name in ("installation","build","dtype-runtime","repository","reference-python","output"):')&&run.includes('p.add_argument("--diagnostic-sha256",required=True)'),"actual runner seven required flags");
  for(const token of ['C.write(out/"report.json",report)','C.write(out/"custody.json"','out/"comparisons/complete36-before-equality.json"','["SOURCE","sub18-reference","sub18-a","sub18-b"]','report["actual_comparisons"]==36','report["failure"]=C.error(error)','"complete original attempt/custody persistence also failed: "'])need(run.includes(token),"whole runner retains "+token);
  need(!run.includes("PAX")&&!run.includes("PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK"),"producer status independent of later archive");
  for(const rel of ["sub18-SOURCE","f64-sub18-diagnostic"]){
    const guard=A.sub18OutputGuard(rel);
    need(guard.includes("root.resolve(strict=True) == root == expected")&&guard.includes("destination.parent == root")&&guard.includes("not os.path.lexists(destination)")&&guard.includes('"'+rel+'.console"'),"complete canonical fresh output guard "+rel);
  }
  need(negative.length===10,"all ten distinct bounded SOURCE rejection controls");
  return {schema:"heptatorch.f64-sub-one-sided.workflow-code-review.v1",status:"FINITE_SOURCE_REVIEW_ONLY",
    complete_inputs:reads,complete_positive_base_review:positive,complete_negative_controls:negative,checks,
    check_count:checks.length+positive.check_count,negative_controls:negative.length,
    main_late_D_generation_executed:false,actual_CPython:false,actual_Actions:false,actual_native:false,actual_Torch:false,
    limits:"No final D or new source-publication pins were fabricated. Main extension generation awaits actual final late bindings; this review executes only the base-interface and output-selector helpers."};
}
