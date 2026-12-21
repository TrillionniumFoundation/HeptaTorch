"use strict";
function createLinearF64FinalReplayer(U){
const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
async function replay(I,phase,readBlobRawString,captureOriginal){
 const checks=[],reads=[],captured=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 need(I.schema==="heptatorch.linear-f64.final-source-replay-input.v1","fixed final SOURCE input");
 need(["native","public"].includes(phase),"bounded immutable SOURCE phase");
 need(typeof readBlobRawString==="function"&&typeof captureOriginal==="function","explicit read and before-equality capture");
 async function read(pin,label){
  const raw=await readBlobRawString(pin.blob_sha);
  need(typeof raw==="string"&&same(U(raw),pin),"complete original source "+label);
  reads.push({label,...pin,whole:true});return raw;
 }
 async function derive(entry,input,expected,exportName,method,label,args){
  const code=await read(entry,label+"/program"),rawInput=await read(input,label+"/input");
  const factory=new Function(code+";return "+exportName+";")();
  const value=factory(U)[method](args?args(JSON.parse(rawInput)):JSON.parse(rawInput));
  const raw=JSON.stringify(value)+"\n",pin=U(raw);
  await captureOriginal({phase,label,complete_original_return:raw,identity:pin,actual_native:false,actual_CPython:false});
  captured.push({label,identity:pin,captured_before_equality:true});
  need(raw===await read(expected,label+"/complete-original-expected"),"whole generated return equals frozen original "+label);
  return value;
 }
 try{
  const P=I.phases[phase];need(P&&P.actual_native===false,"no actual image entry");
  if(phase==="native"){
   const V=await derive(P.program,P.input,P.expected,"createLinearF64NativeAdapter","derive","native");
   need(V.actual_native===false&&V.actual_CPython===false&&V.actual_Torch===false,"native derivation SOURCE only");
   const C=V.complete_native_contract;
   need(C.native_execution_enabled===false&&C.actual_source_qualification===null&&C.actual_native_image===null,"new image remains unqualified");
   need(C.source_population.candidate_core_functions===3940&&C.source_population.objects===64&&
     C.source_population.external_calls===32758&&C.source_population.qualification_only_external_calls===32765&&C.strict_external_call_limit===32768,"whole new image and unchanged strict limits");
   for(const row of P.bodies){const text=row.role==="contract"?V.complete_native_contract_raw:
    row.role==="admission"?V.complete_admission_source:V.complete_native_files[row.role];
    need(typeof text==="string"&&same(U(text),row),"entire derived native source identity "+row.role);
    need(text===await read(row,"native-output/"+row.role),"whole native production body "+row.role);}
  }else{
   const V=await derive(P.adapter.program,P.adapter.input,P.adapter.expected,
    "createLinearF64PublicAdapter","derive","public-adapter");
   const C=await derive(P.consumers.program,P.consumers.input,P.consumers.expected,
    "createLinearF64Consumers","derive","consumers");
   const code=await read(P.contract.program,"contract/program"),i=JSON.parse(await read(P.contract.input,"contract/input"));
   const R=new Function(code+";return deriveLinearF64PublicContract;")()(i);
   const raw=JSON.stringify(R,null,2)+"\n";
   await captureOriginal({phase,label:"public-contract",complete_original_return:raw,identity:U(raw),actual_native:false,actual_CPython:false});
   captured.push({label:"public-contract",identity:U(raw),captured_before_equality:true});
   need(raw===await read(P.contract.expected,"contract/complete-expected"),"whole public contract equality");
   need(R.native_execution_enabled===false&&R.runtime_binding===null&&R.actual_native_qualification===null&&R.actual_Torch_qualification===null,"no inherited public or native qualification");
   need(R.total_shared_case_count===70&&R.original_Module_case_count===27&&R.original_Linear_case_count===17&&R.new_F64_case_count===26&&R.eventual_native_Torch_comparisons===140,"all complete actual populations");
   need(C.complete_shared_cases===70&&C.required_exact_comparisons===140&&C.actual_CPython===false,"future scenario counts are not actual execution");
   for(const row of P.bodies){const text=row.family==="adapter"?V.complete_files[row.role]:C.complete_files[row.role];
    need(typeof text==="string"&&same(U(text),row),"whole derived public source identity "+row.role);
    need(text===await read(row,"public-output/"+row.role),"whole public production body "+row.role);}
   const spec=JSON.parse(V.complete_files.spec),inactive=JSON.parse(V.complete_files.inactive_profile);
   need(spec.source.sha256===R.candidate_source.sha256&&spec.new_population.external_calls===32758&&
    spec.new_population.probe_external_calls===32765&&spec.scope.optimizer.dtype==="F32"&&
    spec.scope.Linear.arbitrary_F64_DAG_qualification===false,"own typed finite scope without optimizer or DAG promotion");
   need(inactive.native===null&&inactive.activation===null,"inactive installation profile");
   const lock=JSON.parse(await read(P.lock,"complete-source-lock"));
   need(lock.files_count===lock.files.length&&new Set(lock.files.map(x=>x.path)).size===lock.files.length&&same(lock.contract,P.contract.expected),"whole physical publication lock");
   const workflow=await read(P.workflow,"three-step-source-workflow");
   need(workflow.includes(P.contract.expected.sha256)&&workflow.includes(P.lock.sha256)&&
    (workflow.match(/^      - name:/gm)||[]).length===3&&workflow.includes("if: always()")&&
    workflow.includes("python3.12 -I -S -B tools/current_runtime/main3908_linear_f64_source_v1/check_source.py")&&
    !workflow.includes("workflow_run:"),"SOURCE CI pins, original interpreter and complete failure artifact");
  }
  return{schema:"heptatorch.linear-f64.final-source-phase-review.v1",status:"PASS_SOURCE_ONLY",phase,
   checks,check_count:checks.length,complete_body_read_roster:reads,complete_before_equality_capture_index:captured,
   actual_CPython:false,actual_native:false,actual_Torch:false,old_image_qualification_transferred:false};
 }catch(primary){
  const failure={schema:"heptatorch.linear-f64.source-replay-failure.v1",phase,checks,reads,captured,
   complete_error:primary===null?{kind:"null"}:primary===undefined?{kind:"undefined"}:
    {kind:typeof primary,name:primary.name,message:primary.message,stack:primary.stack},
   actual_native:false,actual_CPython:false};
  try{await captureOriginal(failure);}catch(secondary){if(primary&&typeof primary==="object")primary.capture_secondary=secondary;}
  throw primary;
 }
}
return{replay};
}