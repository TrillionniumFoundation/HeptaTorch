function reviewCurrent3777FinalMatrix(input,U){
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 const eq=(a,b,m)=>{if(!same(a,b))throw Error("final matrix source review: "+m);checks.push({label:m,status:"PASS"});};
 const need=(ok,m)=>{if(!ok)throw Error("final matrix source review: "+m);checks.push({label:m,status:"PASS"});};
 const id=raw=>U.identity(raw),pin=x=>({bytes:x.bytes,sha256:x.sha256}),dump=x=>JSON.stringify(x,null,2)+"\n";
 const source={bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"};
 const owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
 const native={bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"};
 const ns="tools/current_runtime/main3777_matrix_native_v1";
 const wfpath=".github/workflows/hia-main3777-three-application-matrix.yml";
 const names=["tests/main3777_original94_v1","tests/main3777_bool25_v1","tests/main3777_saved6_native22_v1"];
 const {metadata,activation,workflow,gate,parent_roster:parent,roster,selected_sources:code}=input;
 const final=new Map(roster.files.map(x=>[x.path,x])),old=new Map(parent.files.map(x=>[x.path,x]));
 need(final.size===88&&roster.files.length===88&&old.size===73&&parent.files.length===73,"exact unique88 final and73 complete original prepared files");
 eq(names.map(n=>roster.files.filter(x=>x.path.startsWith(n+"/")).length),[19,27,27],"whole original application file populations");
 need(roster.files.filter(x=>x.path.startsWith(ns+"/")).length===14,"14 whole shared native producer files");
 eq(roster.current_runtime_required,native,"actual runtime identity in final production roster");
 eq(roster.new_application_run,null,"new matrix run remains unset");
 eq(roster.new_application_job,null,"new matrix job remains unset");
 eq(roster.new_application_images,null,"new physical runtime pair remains unset");
 eq(input.published_actual_qualification_commit,"fa87975d3cd39e317d376985cd83f69f6a3b852c","fixed independently received current3777 publication");
 eq(activation.complete_runtime_activation.source,source,"exact original current3777 source");
 eq(activation.complete_runtime_activation.Owner,owner,"exact21-import Owner");
 eq(activation.complete_runtime_activation.native,native,"whole actual prior runtime image bytes and SHA");
 eq(activation.complete_runtime_activation.actual_gate,{run_id:50461919395,job_id:155703222548,head_sha:"060b3dfc11da2e080508d7a435a65191207e0097",attempt:1},"full actual prior gate tuple");
 need(activation.check_count===227&&activation.checks.length===227&&activation.checks.every(x=>x.status==="PASS"),"full actual13-input activation source check result preserved");
 need(activation.complete_runtime_activation.application_qualification_transferred===false
   &&activation.complete_runtime_activation.new_application_run===null
   &&activation.new_application_images===null&&activation.new_application_run===null,"prior build evidence does not supply an application result");
 const changed=[];
 for(const [path,row]of old){
   const got=final.get(path);need(!!got,"all73 original source paths retained: "+path);
   if(!same(row,got)){changed.push(path);need(path.endsWith("/contract.json")&&names.some(x=>path===x+"/contract.json"),"only three metadata/activation contracts changed: "+path);}
 }
 eq(changed,names.map(x=>x+"/contract.json"),"all70 complete executable/case/reference/proof files unchanged by activation");
 const contractReports=[];
 function at(x,path){return path.reduce((v,k)=>v[k],x);}
 function put(x,path,v){let q=x;for(const k of path.slice(0,-1))q=q[k];q[path.at(-1)]=clone(v);}
 for(let k=0;k<3;k++){
   const m=metadata.complete_contracts[k],a=activation.complete_contracts[k],path=names[k]+"/contract.json";
   eq(m.path,path,"whole metadata contract path "+k);
   eq(id(m.complete_original),pin(old.get(path)),"whole prepared parent contract "+k);
   let value=JSON.parse(m.complete_original);
   for(const e of m.complete_field_edits){
     let q=value;for(const key of e.path.slice(0,-1))q=q[key];
     eq(Object.hasOwn(q,e.path.at(-1)),e.present,"metadata original field presence "+k+"/"+e.path.join("/"));
     if(e.present)eq(q[e.path.at(-1)],e.before,"metadata old field "+k+"/"+e.path.join("/"));
     q[e.path.at(-1)]=clone(e.after);
   }
   eq(dump(value),m.complete_current,"metadata whole forward "+k);
   for(const e of [...m.complete_field_edits].reverse()){
     let q=value;for(const key of e.path.slice(0,-1))q=q[key];
     eq(q[e.path.at(-1)],e.after,"metadata new field "+k+"/"+e.path.join("/"));
     if(e.present)q[e.path.at(-1)]=clone(e.before);else delete q[e.path.at(-1)];
   }
   eq(dump(value),m.complete_original,"metadata whole inverse "+k);
   eq(a.complete_before,m.complete_current,"actual admission follows exact metadata version "+k);
   eq(a.namespace,names[k],"actual admission namespace "+k);
   value=JSON.parse(a.complete_before);
   need(a.edits.length===6,"only six actual qualification fields "+k);
   for(const e of a.edits){
     eq(id(dump(value)),e.whole_before,"actual contract whole preimage "+k+"/"+e.path.join("/"));
     eq(at(value,e.path),e.before,"actual field preimage "+k+"/"+e.path.join("/"));
     put(value,e.path,e.after);
     eq(id(dump(value)),e.whole_after,"actual contract whole postimage "+k+"/"+e.path.join("/"));
   }
   eq(dump(value),a.complete_after,"actual contract whole forward "+k);
   eq(id(a.complete_after),pin(final.get(path)),"final contract whole file pin "+k);
   const current=clone(value);
   for(const e of [...a.edits].reverse()){
     eq(at(value,e.path),e.after,"actual field inverse premise "+k+"/"+e.path.join("/"));
     put(value,e.path,e.before);
   }
   eq(dump(value),a.complete_before,"actual contract full inverse "+k);
   eq(current.source,source,"current source retained in all contracts "+k);
   eq(current.required_Owner,owner,"current Owner retained in all contracts "+k);
   eq(current.required_runtime_identity,native,"exact runtime enforcement "+k);
   eq(current.current3777_actual_gate_qualification,activation.complete_runtime_activation,"same complete prior qualification "+k);
   need(current.application_execution_enabled===true&&current.qualification==="HOLD"
     &&current.candidate_native===null&&current.actual_native_run===null&&current.actual_reference_run===null,
     "enabled application remains unexecuted "+k);
   for(const [name,p]of Object.entries(current.local_inputs)){
     eq(pin(final.get(names[k]+"/"+name)),p,"entire local source pin "+k+"/"+name);
   }
   for(const key of ["producer_inputs","historical_inputs","original_stage_inputs"]){
     for(const [path,p]of Object.entries(current[key])){
       eq(workflow.complete_source_pin_map[path],p,"whole workflow fixed input "+k+"/"+key+"/"+path);
     }
   }
   const run=code[names[k]+"/run.py"],cold=code[names[k]+"/cold_binding.py"],common=code[names[k]+"/common.py"];
   need(cold.includes('COMMON_SHA = "'+id(common).sha256+'"')&&(k===0
     ?run.includes('A=module(HERE/"adapt.py","int64_complete3439_original94_adaptation")')&&run.includes('A.config_inputs(a.config,a.config_sha256)')
     :run.includes('COMMON_SHA = "'+id(common).sha256+'"')),"actual original profile import and config shape "+k);
   need(cold.includes('value["application_execution_enabled"] is True')
     &&cold.includes('original["native"] == value["required_runtime_identity"]')
     &&cold.includes('rebuilt == original')&&cold.includes('reader.execute(cold_root')
     &&cold.includes('len(original["complete_compared_files"]) == 130')
     &&cold.includes('range(0)')===false,"complete fresh cold checks precede image reuse "+k);
   need(cold.includes('source_root.parent == cold_root.parent')&&cold.includes('contract["units"] == 63')
     &&cold.includes('== 21')&&cold.includes('source_root / "frozen63/units/owners.hepta"')
     &&cold.includes('("source/units/owners.hepta", "native/owners.hepta")'),"same workspace source/cold and all five Owner paths "+k);
   need(run.includes('traceback.format_exc()')&&(k===0
     ?run.includes('except BaseException:report["error"]=traceback.format_exc()')&&run.includes('A.save(out/"report.json",report)')&&run.includes('raise SystemExit(main())')
     :run.includes('finally:')&&run.includes('G.dump(output / "report.json"')&&run.includes('raise\n    finally:')),"complete actual original failure save and exit behavior preserved "+k);
   contractReports.push({profile:current.profile_name,path,identity:id(a.complete_after),planned_population:current.planned_population,
     actual_reference_run:null,actual_native_run:null,current_source:current.source,current_required_native:current.required_runtime_identity});
 }
 const gc=JSON.parse(gate.complete_current_contract),og=JSON.parse(gate.complete_original_contract),moved=clone(og);
 eq(gate.complete_contract_field_edits.map(e=>e.path),[["namespace"],["workflow_path"]],"exact two namespace-only native contract edits");
 for(const e of gate.complete_contract_field_edits){eq(at(moved,e.path),e.before,"native contract original "+e.path);put(moved,e.path,e.after);}
 eq(dump(moved),gate.complete_current_contract,"whole native namespace contract forward");
 for(const e of [...gate.complete_contract_field_edits].reverse())put(moved,e.path,e.before);
 eq(dump(moved),gate.complete_original_contract,"whole native namespace contract inverse");
 eq(gc.candidate,source,"native matrix source exact");
 eq(gc.Owner_source,owner,"native matrix Owner exact");
 need(gc.units===63&&gc.Owner_imports===21&&gc.expected_application_compiler_linker_children===128
   &&gc.current_fresh_linker_native_children===8,"native source and runtime/linker populations remain separate");
 eq(gc.actual_native_identity,og.actual_native_identity,"actual qualified streamed linker identity unchanged");
 eq(gate.current_runtime_image_a,null,"new shared runtime image a not preclaimed");
 eq(gate.current_runtime_image_b,null,"new shared runtime image b not preclaimed");
 for(const [p,raw]of Object.entries(gate.complete_files)){
   eq(id(raw),pin(final.get(p)),"whole14 native source identity "+p);
   if(!p.endsWith("/contract.json")){
     const oldPath=p.slice(ns.length+1);
     eq(raw,gate.complete_original_local_files[oldPath],"all13 native local sources unchanged "+p);
   }
 }
 for(const [path,raw]of Object.entries(code)){
   need(typeof raw==="string","whole selected API source "+path);
   eq(id(raw),pin(final.get(path)),"exact selected API source binding "+path);
 }
 const raw=workflow.complete_workflow,cut=raw.indexOf("    steps:\n");
 need(cut>0,"whole exact workflow steps boundary");
 const prefix=raw.slice(0,cut+"    steps:\n".length),blocks=raw.slice(cut+"    steps:\n".length).split(/(?=^      -\r?$)/m).filter(Boolean);
 need(blocks.length===38&&workflow.workflow_steps===38,"all38 actual workflow steps");
 eq(id(raw),pin(final.get(wfpath)),"whole final workflow pin");
 need(!/^    env:\r?$/m.test(raw),"no job-level runner env");
 need((raw.match(/continue-on-error: true/g)||[]).length===2,"only original two upload attempts tolerate errors");
 const ids=blocks.map(b=>b.match(/^        id: "([^"]+)"$/m)?.[1]).filter(Boolean);
 need(new Set(ids).size===ids.length,"unique actual step ids");
 for(const ref of raw.matchAll(/steps\.([A-Za-z0-9_]+)\./g))need(ids.includes(ref[1]),"actual condition/output step exists "+ref[1]);
 const base=workflow.complete_original_workflow,bcut=base.indexOf("    steps:\n");
 const bp=base.slice(0,bcut+"    steps:\n".length),bb=base.slice(bcut+"    steps:\n".length).split(/(?=^      -\r?$)/m).filter(Boolean);
 need(bb.length===15,"entire original15 native workflow retained as source");
 const pool=[bp,...bb],inverses=[];
 for(const e of workflow.complete_source_edits){
   const n=pool.findIndex(x=>same(id(x),e.original));need(n>=0,"workflow edit complete preimage "+e.label);
   const before=pool[n],after=before.split(e.before).join(e.after);
   eq(before.split(e.before).length-1,e.count,"workflow exact edit count "+e.label);
   eq(id(after),e.current,"workflow complete postimage "+e.label);
   eq(after.split(e.after).join(e.before),before,"workflow complete inverse "+e.label);
   pool[n]=after;inverses.push({label:e.label,before:e.original,after:e.current,count:e.count});
 }
 eq(pool[0],prefix,"exact final workflow prefix");
 const nativePositions=[0,1,2,6,7,8,9,10,11,12,24,25,26,27,28];
 for(let k=0;k<15;k++)eq(pool[k+1],blocks[nativePositions[k]],"whole original native step after exact edits "+k);
 need(workflow.complete_source_edits.length===29,"29 explicit native workflow source edits");
 need(Object.keys(workflow.complete_source_pin_map).length===467,"all467 complete immutable source inputs");
 for(const row of roster.files.filter(x=>x.path!==wfpath))eq(workflow.complete_source_pin_map[row.path],pin(row),"all87 production whole pins in workflow "+row.path);
 const phaseOrder=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
 for(let i=0;i<7;i++)need(blocks[6+i].includes('--phase '+phaseOrder[i]),"one shared exact native phase "+phaseOrder[i]);
 need(blocks[13].includes('600)')&&blocks[19].includes('900)')&&blocks[22].includes('900)'),"original600/900/900 source budgets");
 for(const i of [13,14,15,16,17,18,19,20,21,22,23]){
   need(blocks[i].includes("always() && !cancelled() && steps.cold.outcome == 'success'")&&!blocks[i].includes("continue-on-error"),"cold-gated independent application outcome "+i);
 }
 need(blocks[15].includes("steps.original94_prepare.outcome")&&!blocks[15].includes("steps.original94_b.outcome")
   &&blocks[16].includes("steps.original94_prepare.outcome")&&!blocks[16].includes("steps.original94_a.outcome"),"both94 independent images attempted after preparation");
 need(blocks[20].includes("steps.bool25_source.outcome")&&!blocks[20].includes("steps.original94_qualify.outcome")
   &&blocks[23].includes("steps.saved6_22_source.outcome")&&!blocks[23].includes("steps.bool25_application.outcome"),"an earlier application's failure does not suppress another profile");
 for(const i of [24,25,26,28,29,30,31,32,33,34,35,36,37])need(blocks[i].includes('if: "always()"'),"complete attempt/failure archive step "+i);
 for(const [i,n]of [[14,names[0]],[20,names[1]],[23,names[2]]]){
   const b=blocks[i];
   need(b.includes("--producer-root")&&b.includes("--native-baseline")&&b.includes("--upstream")&&b.includes("--source")&&b.includes("--cold")&&b.includes("--output"),"complete shared current cold CLI "+n);
 }
 need(blocks[14].includes('--output "$MAIN3777_APPLICATION_ROOT/admission"'),"original94 fresh preparation child directory");
 need(blocks[29].includes('--root "$MAIN3777_NATIVE_ROOT"')&&blocks[29].includes(id(activation.complete_contracts[0].complete_after).sha256),"entire original94 shared-root archive and actual contract pin");
 need(blocks[32].includes('--private-root "$MAIN3777_PRIVATE"')&&blocks[35].includes('--private-root "$MAIN3777_PRIVATE"'),"all original private environment archives retained");
 need(blocks[6].includes('textwrap.dedent(raw.decode("utf-8"))')
   &&blocks[6].includes('else raw')&&blocks[6].includes("assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin"),"whole source hashes precede exact two original fragment dedent paths");
 need(blocks[6].includes("tests/int64_original94_combined3439_v1/historical-reference-block.py")
   &&blocks[6].includes("tests/main3777_original94_v1/historical-reference-block.py"),"only the two exact original indented fragments");
 const original94=JSON.parse(activation.complete_contracts[0].complete_after),bool25=JSON.parse(activation.complete_contracts[1].complete_after),saved6=JSON.parse(activation.complete_contracts[2].complete_after);
 need(original94.planned_population.native_processes===190&&bool25.planned_population.native_processes===2&&saved6.planned_population.native_processes===44,"236 original application native processes planned");
 need(saved6.planned_population.original_semantic_negatives===29&&saved6.planned_population.Saved6_prefix_commits===4,"all29 saved6 semantic negatives and two cases per cold retained");
 eq(workflow.application_native_processes_planned,236,"application population stays distinct from build children");
 need(workflow.shared_runtime_children===128&&workflow.separately_recorded_fresh_linker_children===8,"128 runtime and8 linker children distinguished");
 for(const x of [activation,workflow,roster]){
   need(x.native_executed===false&&x.Torch_executed===false&&x.qualification==="HOLD","source preparation does not assert application execution "+x.schema);
 }
 eq(input.complete_source_replay.status,"PASS_ALL73_COMPLETE_SOURCE_GENERATION_AND_WHOLE_BLOB_READBACK","earlier complete73 source replay referenced without repetition");
 eq(input.complete_source_replay.report,{blob:"356a64113becd4129b6b3f8772d2c4e37d065ee4",bytes:957662,sha256:"7d47624478a15c701fc9928707c0548404e197e5a86f4d5436f54e685cfa9985"},"exact full earlier source review result");
 return {schema:"heptatorch.main3777.matrix.final-source-interface-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY",
  checks,check_count:checks.length,source,Owner:owner,actual_prior_runtime:native,
  complete_original_source_replay:input.complete_source_replay,whole_final_production_roster_identity:id(dump(roster)),
  complete_final_contracts:contractReports,complete_native_workflow_inverses:inverses,
  workflow:{identity:id(raw),path:wfpath,steps:38,fixed_source_inputs:467,application_native_processes_planned:236,
   shared_runtime_compiler_linker_children:128,separately_recorded_fresh_linker_children:8},
  production_files:88,production_bytes:roster.files.reduce((n,x)=>n+x.bytes,0),
  source_scope:"Whole73 source replay was completed earlier; this review checks exact final metadata/actual activation/WF/interfaces and their whole inverses. No application, native, Torch, Python, or original actual receipt is reexecuted.",
  actual_prior_qualification_publication:input.published_actual_qualification_commit,
  new_application_run:null,new_application_job:null,new_application_images:null,
  Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
