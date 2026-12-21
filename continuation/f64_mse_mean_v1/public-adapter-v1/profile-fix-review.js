"use strict";
function createMseReferenceProfileReview(U) {
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 return {async review(fixed,readWhole,onCapture){
  const checks=[],raws={},identities={};
  const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
  for(const [role,pin] of Object.entries(fixed.sources)){
   const raw=await readWhole(pin);raws[role]=raw;identities[role]=U.identity(raw);
   need(JSON.stringify(identities[role])===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),"whole source identity "+role);
  }
  const d=JSON.parse(raws.ledger);
  need(d.complete_before===raws.before&&d.complete_after===raws.after,"whole original and repaired wrappers");
  let body=d.complete_before;
  need(d.edits.length===3,"exact three source edits");
  for(const [i,e]of d.edits.entries()){
   need(body.split(e.before).length===2,"unique forward "+i);
   body=body.replace(e.before,e.after);
  }
  need(body===d.complete_after,"whole forward equality");
  for(const [i,e]of [...d.edits].reverse().entries()){
   need(body.split(e.after).length===2,"unique inverse "+i);
   body=body.replace(e.after,e.before);
  }
  need(body===d.complete_before,"whole inverse equality");
  need(raws.custody.includes("os.environ['ATEN_CPU_CAPABILITY']='avx2'"),"complete original custody initializes avx2");
  need(raws.run.includes("expected_environment=dict(BASE_ENVIRONMENT,ATEN_CPU_CAPABILITY='avx2'"),"complete original reader requires that exact environment");
  need(raws.worker.includes('torch.backends.cpu.get_cpu_capability()==torch._C._get_cpu_capability()=="AVX2"'),"complete original actual worker requires public/private AVX2");
  need(raws.oracle.includes("PROVENANCE = {'status': 'PASS'")&&raws.oracle.includes("torch.set_num_threads(1)"),"complete original fixed-wheel provenance and serial reference");
  need(raws.before.includes('if "ATEN_CPU_CAPABILITY" in os.environ:'),"first wrapper rejects exact original environment");
  need(raws.after.includes('if os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":'),"repaired wrapper admits only original avx2 value");
  need(raws.after.includes('capability != torch._C._get_cpu_capability() or capability != "AVX2"'),"both exact original capability interfaces");
  need(raws.after.includes('len(checks) != 11')&&raws.after.includes('type(value) is bool and value for value in checks.values()'),"whole original11 strict boolean provenance");
  need(raws.after.includes('result = observer(torch,population,provenance)')&&raws.after.includes('len(result.get("complete_observations",())) != 21'),"unchanged whole21 observer boundary");
  need(raws.after.slice(raws.after.indexOf("    except BaseException as error:"))===raws.before.slice(raws.before.indexOf("    except BaseException as error:")),"entire primary and restoration tail unchanged");
  const trials=[
   {name:"original-custody",env:"avx2",git:true,count:11,typed:true,status:true,public:"AVX2",private:"AVX2",old:false,want:true},
   {name:"missing-custody-env",env:null,git:true,count:11,typed:true,status:true,public:"AVX2",private:"AVX2",old:true,want:false},
   {name:"other-override",env:"avx512",git:true,count:11,typed:true,status:true,public:"AVX512",private:"AVX512",old:false,want:false},
   {name:"wrong-source",env:"avx2",git:false,count:11,typed:true,status:true,public:"AVX2",private:"AVX2",old:false,want:false},
   {name:"missing-provenance-check",env:"avx2",git:true,count:10,typed:true,status:true,public:"AVX2",private:"AVX2",old:false,want:false},
   {name:"nonbool-check",env:"avx2",git:true,count:11,typed:false,status:true,public:"AVX2",private:"AVX2",old:false,want:false},
   {name:"failed-provenance",env:"avx2",git:true,count:11,typed:true,status:false,public:"AVX2",private:"AVX2",old:false,want:false},
   {name:"capability-disagreement",env:"avx2",git:true,count:11,typed:true,status:true,public:"AVX2",private:"DEFAULT",old:false,want:false}
  ];
  const models=[];
  for(const t of trials){
   const old=t.git&&t.env===null&&["AVX2","AVX512"].includes(t.public);
   const repaired=t.git&&t.status&&t.count===11&&t.typed&&t.env==="avx2"&&t.public==="AVX2"&&t.private==="AVX2";
   need(old===t.old&&repaired===t.want,"declared NON_NATIVE admission predicate "+t.name);
   models.push({classification:"NON_NATIVE_DECLARED_PREDICATE_MODEL_NOT_CPYTHON",input:t,old_result:old,repaired_result:repaired});
  }
  need((raws.controls.match(/    trial\("/g)||[]).length===14,"fourteen generated CPython controls");
  need(raws.controls.includes("primary is sentinel")&&raws.controls.includes('len(retained["secondary"])==2'),"future actual-wrapper primary/secondary controls");
  const result=encode({schema:"heptatorch.f64-mse.reference-profile-source-review.v1",source_only:true,checks,identities,complete_NON_NATIVE_models:models,counts:{SOURCE_checks:checks.length,predicate_models:models.length,generated_CPython_controls:14},confirmed_initial_blocker:{old_wrapper_refuses_original_initialized_environment:true,actual_execution_inferred:false},qualification:{actual_CPython:false,actual_Torch:false,actual_native:false,old_image_qualification_transferred:false}});
  if(onCapture)await onCapture("complete_return_before_comparison",result);
  return result;
 }};
}
