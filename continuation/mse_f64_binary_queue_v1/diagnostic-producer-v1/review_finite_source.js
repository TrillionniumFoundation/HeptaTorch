
function reviewMSEBinary20Source(input,bodies,H){
 const checks=[],reads=[],negative=[];
 function need(ok,label){if(!ok)throw Error("MSE20 finite SOURCE review: "+label);checks.push(label);}
 function same(a,b){function c(v){if(Array.isArray(v))return v.map(c);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,c(v[k])]));return v;}return JSON.stringify(c(a))===JSON.stringify(c(b));}
 function tri(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function read(p){const r=bodies[p.blob_sha];need(typeof r==="string"&&same(H.identity(r),tri(p)),"whole input "+p.path);reads.push(p);return r;}
 function fn(raw,name,indent=""){
  const begin=raw.indexOf(indent+"def "+name+"(");need(begin>=0&&(begin===0||raw[begin-1]==="\n"),"whole actual Python function "+name);
  const lines=raw.slice(begin).split("\n");let n=1;
  for(;n<lines.length;n++){const s=lines[n];if(!s.trim()||s.trimStart().startsWith("#"))continue;const spaces=s.length-s.trimStart().length;if(spaces<=indent.length)break;}
  return lines.slice(0,n).join("\n");
 }
 need(input.schema==="heptatorch.mse-binary-queue.finite-source-review-input.v1","explicit finite review input");
 const src=Object.fromEntries(Object.entries(input.source_roles).map(([k,p])=>[k,read(p)]));
 const ledger=JSON.parse(read(input.ledger));
 for(const row of ledger.derivations){
  const before=read(row.before),after=read(row.after);let forward=before;
  for(const e of row.edits){
   if(e.kind==="replace-fixed-complete-map"){
    const a="const FIXED="+JSON.stringify(e.before,null,2)+";\n",b="const FIXED="+JSON.stringify(e.after,null,2)+";\n";
    need(forward.startsWith(a),"complete original fixed input map "+row.role);
    forward=b+forward.slice(a.length);continue;
   }
   const n=forward.split(e.before).length-1;need(n===(e.occurrences??1),"complete exact edit multiplicity "+row.role);
   forward=forward.split(e.before).join(e.after);
  }
  need(forward===after,"entire deterministic afterimage "+row.role);
  let inverse=after;
  for(const e of [...row.edits].reverse()){
   if(e.kind==="replace-fixed-complete-map"){
    const a="const FIXED="+JSON.stringify(e.before,null,2)+";\n",b="const FIXED="+JSON.stringify(e.after,null,2)+";\n";
    need(inverse.startsWith(b),"complete new fixed input map "+row.role);
    inverse=a+inverse.slice(b.length);continue;
   }
   need(Array.isArray(e.after_offsets)&&e.after_offsets.length===(e.occurrences??1),"complete explicit inverse edit positions "+row.role);
   for(const at of [...e.after_offsets].reverse()){
    need(inverse.slice(at,at+e.after.length)===e.after,"complete exact inverse at fixed position "+row.role);
    inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);
   }
  }
  need(inverse===before,"entire original source recovered "+row.role);
 }
 const plan=JSON.parse(read(input.plan)),Q=JSON.parse(read(input.components[0])),S=JSON.parse(read(input.components[1]));
 need(plan.population.cases===20&&plan.population.planned_case_comparisons===40&&plan.population.successful_backward_cases===18&&plan.population.Saved_rejection_cases===2,"unchanged finite population");
 need(plan.cases.length===20&&new Set(plan.cases.map(x=>x.id)).size===20,"all unique original twenty identifiers");
 need(plan.cases.reduce((n,x)=>n+x.steps.length,0)===21&&plan.cases.reduce((n,x)=>n+x.steps.filter(s=>s.seed!==null).length,0)===10,"twenty-one real backwards and ten raw explicit seeds");
 need(plan.cases.filter(x=>x.shared_binary_parent).length===2&&plan.cases.filter(x=>x.mutation).length===2&&plan.cases.filter(x=>x.left.transform||x.right.transform).length===2,"exact shared/view/Saved finite populations");
 const functions=[...Q.replacements,...S.complete_replacements].map(r=>{
  need(same(H.identity(r.complete_after),r.after_identity),"entire component function identity "+r.name);
  return {name:r.name,identity:H.identity(r.complete_after)};
 });
 need(functions.length===7&&new Set(functions.map(x=>x.name)).size===7,"seven actual component functions");
 need(same(H.identity(S.unchanged_saved_check.complete_body),S.unchanged_saved_check.identity),"whole unchanged original Saved selector");
 const A=read(input.dependencies.actions),B=read(input.dependencies.backends),R=read(input.dependencies.runtime),PR=read(input.dependencies.private_reference);
 need(src.cases.includes("class MSEBinaryCase(T.Case):")&&src.cases.includes("value=case.execute()"),"real original Case execute and cleanup reused");
 need(src.cases.includes('return bytes.fromhex("".join(words))')&&!src.cases.includes("int(x,16)")&&!src.cases.includes("struct.pack("),"physical little-endian input bytes are not numerically reconstructed");
 need(src.cases.includes('self.backend.runtime.mse_loss(')&&src.cases.includes('self.backend.torch.nn.functional.mse_loss('),"actual public native and fixed Torch MSE calls");
 need(src.cases.includes('.as_strided(tuple(sh),tuple(st),0) if self.native')&&src.cases.includes('.permute(tuple(d))'),"actual public native permutation geometry and fixed Torch permutation");
 need(src.cases.includes('self.hold(role,self.objects["left"])')&&src.cases.includes('same is s["shared_binary_parent"]'),"same real object for shared x-x/x*x");
 need(src.cases.includes('error.status==6 and list(error.opcodes)==[57]')&&src.cases.includes('message.startswith(SAVED_PREFIX)'),"both actual Saved categories are narrowly bound");
 need(src.cases.indexOf('after=self.leaf_gradients(')>src.cases.indexOf('except BaseException as error:'),"all leaf gradients observed after the real error");
 need(src.cases.includes('self.scalar_fact("saved-all-leaf-gradients-unchanged",before==after)')&&!src.cases.includes('self.check(before==after'),"actual Saved side effect retained without premature all-leaf atomicity claim");
 need(src.cases.includes('phase["complete_after"]=after')&&src.cases.includes('report["complete_failed_typed_case"]=case.result'),"complete case progress survives primary failures");
 need(src.readback.includes('(16,handle(args["prediction"]),handle(args["target"]),0,0,0,0,0)')&&src.readback.includes('(60121,1,1,handle(args["prediction"]),handle(args["target"]),'),"exact old MSE wire words");
 need(src.readback.includes('expected=(111,handle(args["input"]),96,80,0,0,0,0)')&&src.readback.includes('payload=struct.unpack_from("<10Q",request,96)'),"whole view payload checked");
 need(src.readback.includes('status==6==op["native_status"]')&&src.readback.includes('op["native_opcodes"]==[cmd[0]]'),"complete saved error wire and actual NativeError");
 need(src.readback.includes("expected_population=dict(cases=20,names=expected,original126_replaced=False)")&&!src.readback.includes("expected_population=dict(cases=18,"),"actual complete readback census remains exactly twenty");
 need(src.readback.includes('R.bind_full_snapshot(C,s,owners)')&&src.readback.includes('R.read_owner(C,inputs,image["journal"],image["protocol"],path,'),"unchanged whole original Owner readers");
 need(src.readback.indexOf('receipt=capture(')<src.readback.indexOf('C.need(C.encode(left)==C.encode(right)')&&src.readback.includes('facts.get("saved-all-leaf-gradients-unchanged") is True'),"Saved expectation judged after durable comparison input");
 need(src.run.indexOf('comparisons/complete40-before-equality.json')<src.run.indexOf('M["readback"].compare(')&&src.run.includes('len(complete_pairs)==40'),"all forty complete comparisons saved before any equality");
 need(src.run.includes('MSE_BINARY20_COMPLETE40_BEFORE_EQUALITY')&&src.run.includes('complete_json_utf8=pair_raw.decode("utf-8","strict")'),"complete terminal-observable forty-pair record");
 need(src.run.includes('["SOURCE","mse-binary20-reference","mse-binary20-a","mse-binary20-b"]')&&src.run.includes('C.check_process(env,directory,receipt,argv,timeout,C.ROOT)'),"four original supervised processes without weakened ceilings");
 need(src.run.includes('M["private_reference"].read(')&&src.worker.includes('modules["private_reference"].begin(env,out,Path(__file__))')&&src.worker.includes('modules["private_reference"].finish(reference)'),"unchanged full fixed-reference custody before and after");
 need(PR.includes('binding["script"]==custody.identity(argv[3])')&&PR.includes('len(prov["checks"])==11'),"original private helper binds actual derived worker and all eleven checks");
 need(src.worker.includes('modules["reference_profile"].collect_profiled_binary(')&&src.worker.includes('report["complete_reference_profile"]=retained'),"caller-owned reference restoration retention");
 need(src.reference_profile.includes('!= 20')&&src.reference_profile.includes('torch.set_num_threads(1)')&&src.reference_profile.includes('if os.environ.get("ATEN_CPU_CAPABILITY") != "avx2"'),"exact original serial AVX2 profile with twenty observations");
 need(src.common.includes('type(d["function_components"]) is list and len(d["function_components"])==2')&&src.common.includes('len(d["required_functions"])==7'),"actual seven whole function obligations at SOURCE admission");
 need(src.common.includes('piece.decode("utf-8","strict")==wanted["complete_after"]')&&src.common.includes('sub["unchanged_saved_check"]["complete_body"]'),"entire actual unit/range plus unchanged Saved selector");
 const oldCommon=read(input.parents.common);
 for(const name of ["boot","module_source_pins","module","dependencies","admit","process_intent","recorded_inputs"])
  need(fn(src.common,name)===fn(oldCommon,name),"unchanged real identity/exception/process helper "+name);
 need(src.check_source.includes('len(report["complete_compilation"])==7')&&src.check_source.includes('worker.source_inputs(diagnostic_sha,backend)')&&src.check_source.includes('len(report["complete_population_controls"])==14'),"future CPython compiles all seven and runs both actual source branches plus fourteen plan controls");
 need(src.check_source.includes('len(rows)==18')&&src.check_source.includes('len(report["complete_controls"])==6'),"six declarations and eighteen real module controls stay separate");
 const fixed=new Function(src.builder+";return FIXED;")();
 need(same(fixed.production,Object.entries(input.source_roles).filter(([k])=>!["builder","protocol"].includes(k)).map(([,p])=>p)),"builder pins all seven final complete Python bodies");
 need(same(fixed.function_components,input.components)&&same(fixed.population_plan.blob_sha,input.plan.blob_sha),"builder binds both actual components and original plan");
 need(src.builder.includes('new Set(obligations.map(x=>x.row.name)).size===7')&&src.builder.includes('same(B.public_contract,input.roles.public)')&&src.builder.includes('B.source_publication_commit===input.source_publication_commit'),"actual new source/public/typed/image chain is required");
 need(src.builder.includes('canonical mutable current native contract excluded from every immutable source set'),"no active canonical native SOURCE pin");
 const build=new Function(src.builder+";return buildMSEBinary20Diagnostic;")();
 const bodyByPath={};for(const p of fixed.production)bodyByPath[p.path]=bodies[p.blob_sha];
 for(const p of [...fixed.function_components,fixed.population_plan,fixed.reference_profile_parent])bodyByPath[p.path]=bodies[p.blob_sha];
 const skeleton={schema:"heptatorch.mse-binary-queue.diagnostic-builder-input.v1",source_publication_commit:"b11e8d39617f984c315b982740a847a0bcb55af1",roles:{binding:null,native:null,public:null,source:null,typed:null},units:[{},{}]};
 function rejects(label,value,usedBodies=bodyByPath){
  try{build(value,usedBodies,H);}catch(e){negative.push({name:label,classification:"NON_NATIVE_REAL_JS_DECLARATION_REJECTION",message:String(e)});return;}
  throw Error("required late-binding refusal did not occur: "+label);
 }
 rejects("wrong-builder-schema",{...skeleton,schema:"wrong"});
 rejects("missing-actual-source-publication",{...skeleton,source_publication_commit:null});
 rejects("missing-public-role",{...skeleton,roles:{native:null,source:null,typed:null,binding:null}});
 rejects("extra-declaration-role",{...skeleton,roles:{...skeleton.roles,unbound:null}});
 rejects("non-array-providers",{...skeleton,units:null});
 rejects("no-complete-physical-units",{...skeleton,units:[]});
 const first=fixed.production[0];rejects("changed-complete-producer-body",skeleton,{...bodyByPath,[first.path]:bodyByPath[first.path]+" "});
 rejects("absent-final-real-contracts",skeleton);
 const runtime={};
 for(const name of ["_mse_mean","_mse_reduction","_as_strided","_backward"]){const body=fn(R,name,"    ");runtime[name]={identity:H.identity(body),complete_source:body};}
 need(runtime._mse_mean.complete_source.includes('(16, value._handle, target._handle)')&&runtime._mse_reduction.complete_source.includes('(60121, 1, 1, value._handle, target._handle, wire_mode, 0, 0)'),"whole bound public Runtime uses the wire validated by the new reader");
 need(runtime._as_strided.complete_source.includes('(111, value._handle, self._wire.Payload(payload), len(payload))')&&runtime._backward.complete_source.includes('(57, value._handle, seed, int(retain_graph))'),"whole original view and backward public APIs");
 need(A.includes('for name in reversed(self.order):')&&B.includes('def copy_no_grad(self, destination, source):'),"actual unchanged cleanup and no-grad copy backend present");
 return {schema:"heptatorch.mse-binary-queue.complete-finite-source-review.v1",status:"PASS_FINITE_SOURCE_ONLY_FINAL_D_PENDING",checks,check_count:checks.length,complete_inputs:reads,
  complete_function_obligations:functions,whole_unchanged_Saved_identity:S.unchanged_saved_check.identity,
  complete_runtime_call_interfaces:runtime,negative_declaration_controls:negative,
  numeric_population:plan.population,Python_controls_generated_not_executed:{compilation:7,worker_source_branches:2,declaration:6,module:18,population:14},
  late_D_generated:false,actual_CPython:false,actual_native:false,actual_Torch:false,ref_writes:0};
}
