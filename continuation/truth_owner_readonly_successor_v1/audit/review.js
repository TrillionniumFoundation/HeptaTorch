async function reviewTruthReadonly(H,IO,inputPin) {
 let checks=0;const labels=new Set(),files=new Map();
 const need=(ok,label)=>{checks++;labels.add(label);if(!ok)throw Error(label);};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function read(pin){const raw=await IO.read(pin);const actual=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>actual[k]===pin[k]),"whole input identity "+pin.path);files.set(pin.path,pin);return raw;}
 const R=JSON.parse(await read(inputPin)),K=JSON.parse(await read(R.core_input));
 need(R.schema==="heptatorch.truth-owner.construction-review-input.v1"&&K.schema==="heptatorch.truth-owner.readonly.input.v1","review and execution schemas");
 const B={};const pins=[...K.fixed_dependencies,R.original_apply,R.readonly_constructor,R.actual_failure,R.original_truth_input,R.original_worker];
 const results=await Promise.allSettled(pins.map(async p=>{B[p.blob_sha]=await read(p);}));
 for(const r of results)if(r.status!=="fulfilled")throw r.reason;
 need(K.fixed_dependencies.length===17&&new Set(K.fixed_dependencies.map(x=>x.path)).size===17,"fixed seventeen unique runtime dependencies");
 const raw=p=>{need(typeof B[p.blob_sha]==="string","whole retained body");return B[p.blob_sha];};
 const D=JSON.parse(raw(K.complete_derivation)),old=raw(K.original_owner),after=raw(K.after_files["tools/current_runtime/source/units/owners.hepta"]);
 const I={limits:{maximum_block_parameters:16}};
 function parse(raw){
  const exports=raw.match(/^exports\(([^)]*)\)$/m);need(exports,"exports");
  const params=s=>s?s.split(",").map(x=>{const a=x.split(":");need(a.length===2&&a[0]&&a[1],"typed parameter");return {name:a[0],type:a[1]};}):[];
  const re=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([^)]*)\))$/gm;
  const starts=[...raw.matchAll(re)],signatures={},definitions={},blocks={};
  for(let k=0;k<starts.length;k++){
   const x=starts[k],n=x[1],text=raw.slice(x.index,starts[k+1]?.index??raw.length);need(!signatures[n],"unique function");
   signatures[n]={args:params(x[2]),returns:x[3]?x[3].split(","):[],effects:x[4].split(","),external:x[5]==="external()",entry:x[6]||null};
   if(signatures[n].external)continue;
   need(text.endsWith("end\n"),"complete definition "+n);definitions[n]=text;blocks[n]={};
   const bb=[...text.matchAll(/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/gm)];
   for(let j=0;j<bb.length;j++){const y=bb[j];need(!blocks[n][y[1]],"unique block");blocks[n][y[1]]={params:params(y[2]),body:text.slice(y.index+y[0].length+1,bb[j+1]?.index??text.length-4)};}
   need(blocks[n][signatures[n].entry],"entry exists");
  }
  return {signatures,definitions,blocks,exports:exports[1]?exports[1].split(","):[]};
 }
 function auditOwners(p){
  const out={functions:0,blocks:0,instructions:0,calls:0,edges:0,SSA_values:0,new_block_parameters:0,new_conservative_argument_slots:0,loans:0};
  for(const [fn,cfg]of Object.entries(p.blocks)){out.functions++;
   for(const [bn,block]of Object.entries(cfg)){
    out.blocks++;const env=new Map(block.params.map(x=>[x.name,x.type])),loans=new Map();let terminal=false;
    need(block.params.length<=I.limits.maximum_block_parameters,"block bound");
    if(bn.startsWith("readonly_query_")){out.new_block_parameters=Math.max(out.new_block_parameters,block.params.length);out.new_conservative_argument_slots=Math.max(out.new_conservative_argument_slots,block.params.reduce((s,x)=>s+(["buffer","readbuf","mutbuf"].includes(x.type)?3:1),0));}
    const atypes=s=>s?s.split(",").map(x=>{need(env.has(x),"defined "+fn+"/"+bn+"/"+x);return env.get(x);}):[];
    const edge=(target,args)=>{need(cfg[target],"target "+target);need(JSON.stringify(atypes(args))===JSON.stringify(cfg[target].params.map(x=>x.type)),"edge ABI");out.edges++;};
    for(const line of block.body.split("\n").filter(Boolean)){
     need(!terminal,"no statement after terminal");
     let m=line.match(/^  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/);
     if(m){need(env.get(m[1])==="bool","branch bool");edge(m[2],m[3]);edge(m[4],m[5]);terminal=true;continue;}
     m=line.match(/^  jump ([A-Za-z0-9_]+)\(([^)]*)\)$/);if(m){edge(m[1],m[2]);terminal=true;continue;}
     m=line.match(/^  ret\(([^)]*)\)$/);if(m){need(JSON.stringify(atypes(m[1]))===JSON.stringify(p.signatures[fn].returns),"return ABI");terminal=true;continue;}
     m=line.match(/^  (.*?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/);need(m,"instruction "+line);out.instructions++;
     const lhs=m[1]==="_"?[]:m[1].split(",").map(x=>{const [name,type]=x.split(":");need(name&&type&&!env.has(name),"SSA definition");return {name,type};});
     const args=m[3]?m[3].split(","):[],types=atypes(m[3]),op=m[2];
     if(op==="call"){const target=p.signatures[JSON.parse(m[4]).function];need(target,"declared call");need(JSON.stringify(types)===JSON.stringify(target.args.map(x=>x.type)),"call arguments");need(JSON.stringify(lhs.map(x=>x.type))===JSON.stringify(target.returns),"call result");out.calls++;}
     else if(op==="borrow.mut"||op==="borrow.read"){need(types.length===1&&types[0]==="buffer"&&lhs.length===1&&lhs[0].type===(op==="borrow.mut"?"mutbuf":"readbuf"),"borrow ABI");loans.set(lhs[0].name,args[0]);out.loans++;}
     else if(op==="loan.end"){need(lhs.length===0&&args.length===1&&loans.has(args[0]),"paired loan end");loans.delete(args[0]);}
     else if(op==="owner.drop"){need(types.length===1&&types[0]==="buffer"&&lhs.length===0&&!Array.from(loans.values()).includes(args[0]),"drop owned without loans");}
     else if(op==="buffer.load"){need(types.length===2&&["readbuf","mutbuf"].includes(types[0])&&types[1]==="usize"&&lhs.length===1&&lhs[0].type==="u8","buffer load ABI");}
     else if(op==="buffer.len"){need(types.length===1&&["buffer","readbuf","mutbuf"].includes(types[0])&&lhs[0]?.type==="usize","buffer length ABI");}
     else if(op==="buffer.try_new"){need(types.length===1&&types[0]==="usize"&&JSON.stringify(lhs.map(x=>x.type))==='["buffer","bool"]',"allocation ABI");}
     else if(op.startsWith("compare.")){need(types.length===2&&types[0]===types[1]&&lhs.length===1&&lhs[0].type==="bool","compare ABI");}
     else if(op.startsWith("bool.")){need(types.every(x=>x==="bool")&&lhs.length===1&&lhs[0].type==="bool","boolean ABI");}
     else if(op==="select"){need(types.length===3&&types[0]==="bool"&&types[1]===types[2]&&lhs[0]?.type===types[1],"select ABI");}
     else if(op==="const"){need(types.length===0&&lhs.length===1,"constant ABI");}
     else if(op==="int.cast"){need(types.length===1&&lhs.length===1,"cast ABI");}
     else if(op.startsWith("int.")||op.startsWith("bit.")){need(types.length===2&&types[0]===types[1]&&lhs.length===1&&lhs[0].type===types[0],"integer ABI");}
     else throw Error("unhandled owner operation "+op);
     lhs.forEach(x=>env.set(x.name,x.type));out.SSA_values+=lhs.length;
    }
    need(terminal&&loans.size===0,"terminated block with closed local loans");
   }
  }
  return out;
 }

 function replay(before,after,edits){let v=before;for(const e of edits){need(e.count===1&&v.split(e.before).length===2,"unique forward literal");if(e.offset_bytes!==undefined)need(v.indexOf(e.before)===e.offset_bytes,"exact forward byte offset");v=v.replace(e.before,e.after);}need(v===after,"whole forward route");for(const e of [...edits].reverse()){need(v.split(e.after).length===2,"unique inverse literal");v=v.replace(e.after,e.before);}need(v===before,"whole inverse route");}
 need(equal(D.owner_route.before,K.original_owner)&&equal(D.owner_route.after,K.after_files["tools/current_runtime/source/units/owners.hepta"]),"Owner exact route endpoints");
 replay(old,after,D.owner_route.edits);
 const op=parse(old),np=parse(after),oldAudit=auditOwners(op),newAudit=auditOwners(np);
 need(equal(oldAudit,D.complete_owner_audit.before)&&equal(newAudit,D.complete_owner_audit.after),"all original/current Owner ABI SSA loan counters");
 need(equal(Object.keys(op.definitions),Object.keys(np.definitions))&&Object.keys(op.definitions).length===10,"complete ten support functions ordered");
 const functions=Object.keys(op.definitions).map(name=>{const same=op.definitions[name]===np.definitions[name];need(same===(name!=="step_impl"),"only complete step_impl changes");need(equal(op.signatures[name],np.signatures[name]),"all original support signatures retained");return{name,before:H.identity(op.definitions[name]),after:H.identity(np.definitions[name]),unchanged:same};});
 need(equal(functions,D.complete_owner_functions),"entire function comparison facts");
 const oldBlocks=op.blocks.step_impl,newBlocks=np.blocks.step_impl;
 for(const [name,block]of Object.entries(oldBlocks))if(name!=="ordinary_status")need(equal(block,newBlocks[name]),"whole original failure/semantic/retry/commit block");
 need(Object.keys(newBlocks).length===Object.keys(oldBlocks).length+13,"exact13 new blocks");
 const inherited=D.inherited_readonly_region,ancestor=raw(K.readonly_ancestor.owner);
 need(equal(inherited.ancestor,K.readonly_ancestor.owner)&&ancestor.indexOf(inherited.complete_source)===inherited.offset_bytes&&ancestor.split(inherited.complete_source).length===2,"complete actual inherited readonly region");
 need(equal(H.identity(inherited.complete_source),inherited.identity),"whole inherited region identity");
 let region=inherited.complete_source;const e=inherited.descriptor_extension;
 need(region.split(e.before).length===2,"one descriptor extension");region=region.replace(e.before,e.after);
 need(after.split(region).length===2&&region.replace(e.after,e.before)===inherited.complete_source&&equal(H.identity(region),inherited.after_region_identity),"entire inherited thirteen blocks and descriptor inverse");
 const b0=raw(D.builder_route.before),b1=raw(D.builder_route.after);
 replay(b0,b1,D.builder_route.edits);need(equal(D.builder_route.edits,[{before:H.identity(old).sha256,after:H.identity(after).sha256,count:1}]),"only SUPPORT.owners SHA changes");
 const m0raw=raw(D.manifest_route.before),m1raw=raw(D.manifest_route.after),m0=JSON.parse(m0raw),m1=JSON.parse(m1raw);
 const restored=JSON.parse(m1raw);restored.name=m0.name;
 need(m1.name===m0.name+"-truth-readonly-owner-v1"&&equal(m0.runtime,m1.runtime)&&!Object.hasOwn(m0,"expected_native_sha256"),"unchanged aggregate and accurate original image expectation scope");
 let other=0;for(let i=0;i<m0.units.length;i++){const a=m0.units[i],b=m1.units[i];need(a.name===b.name,"original52 unit order");if(a.name==="owners"){need(b.sha256===H.identity(after).sha256&&!Object.hasOwn(b,"expected_object_sha256")&&a.expected_object_sha256===D.manifest_route.original_object_expectation,"new Owner source and withheld old object");restored.units[i]=a;}else{need(equal(a,b),"all51 other original unit records retained");other++;}}
 need(other===51&&equal(restored,m0)&&JSON.stringify(restored,null,2)+"\n"===m0raw,"whole original manifest inverse");
 const callNames=x=>[...x.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),imports=new Set(Object.keys(np.signatures).filter(n=>np.signatures[n].external));
 const addedExternal=callNames(after).filter(x=>imports.has(x)).length-callNames(old).filter(x=>imports.has(x)).length;
 need(addedExternal===22&&newAudit.calls-oldAudit.calls===22&&K.expected_external_calls===22176,"exact22 added external callsites and expected22176");
 const plan=JSON.parse(raw(K.classifier_cases)),prior=JSON.parse(raw(K.readonly_ancestor.cases));
 need(prior.cases.length===138&&plan.cases.length===254&&plan.positive_count===80&&plan.fallback_count===174,"exact source populations");
 const migrations=[60,83,84,85,86,87,113,114,115,116,117];need(equal(plan.versioned_predecessor_cases.map(x=>x.index),migrations),"exact eleven explicit decisions");
 for(let i=0;i<138;i++){const c0=prior.cases[i],c1=plan.cases[i];if(migrations.includes(i)){const r=plan.versioned_predecessor_cases[migrations.indexOf(i)];need(equal(c0,r.before)&&equal(c1,r.after)&&equal({...c0,name:"preserve-truth-"+c0.name.slice("fallback-".length),expected:"preserve"},c1),"whole migrated source input unchanged");}else need(equal(c0,c1),"whole127 current predecessor cases retained");}
 need(new Set(plan.cases.map(x=>x.name)).size===254&&plan.cases.filter(x=>x.expected==="preserve").length===80,"unique fixed fixture roster and expected decisions");
 const source=raw(K.programs.source_controls);
 for(const exact of ["ancestor_results = [model.classifier_case(ancestor_blocks, ancestor_plan, case)","current_results = [model.classifier_case(current_blocks, current_plan, case)","model.classifier_case(blocks, current_plan, case)","source_control_total=400","actual_CPython_source_execution=True","fixture_helpers_are_not_real_native_state=True"])need(source.includes(exact),"actual source call and qualification boundary");
 const mutatedNames=["unsupported-dtype","complex-requires-grad","nonleaf-history","whole-owner-byte","drop-original","return-trial","query-mode","record-tail"];
 for(const n of mutatedNames)need(source.includes('("'+n+'",'),"eight distinct final predicate mutants");
 const apply=raw(K.programs.apply),ancestorApply=raw(R.original_apply);
 function pyDefinitions(s){const mm=[...s.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm)],out={};for(let i=0;i<mm.length;i++)out[mm[i][1]]=s.slice(mm[i].index,mm[i+1]?.index??s.length);return out;}
 const ap=pyDefinitions(apply),aop=pyDefinitions(ancestorApply);
 for(const name of ["need","encode","identity","unique","decode","same","relative","no_links","fields","Custody","inventory","whole_tree","put","load_module"])need(ap[name]===aop[name],"whole original custody/helper "+name);
 need(ap.bind_input===aop.bind_input.replace('"heptatorch.source33.r45-geometry.input.v1"','"heptatorch.truth-owner.readonly.input.v1"'),"whole original admission helper except exact namespace");
 for(const exact of ["def calculate(repository, I, parent_source, parent_client, custody):","def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):","old_runtime == parent[RUNTIME] and same(old_summary, proof[\"source_summary\"])","external_calls(builder, old_units) == 22154","runtime == original[RUNTIME] and same(summary, old_summary)","calls == I[\"expected_external_calls\"] == 22176","hardsigmoid_client14_is_not_the_separate_truth79_client=True","original_truth79_failure_not_claimed_closed=True"])need(apply.includes(exact),"complete runtime/source/caller boundary");
 const constructor=raw(R.readonly_constructor);
 const p0=constructor.indexOf(" function parse("),a0=constructor.indexOf(" function auditOwners("),a1=constructor.indexOf("\n const ",a0);
 need(constructor.slice(p0,a1)===parse.toString().replace(/^function/," function")+"\n "+auditOwners.toString()+"\n"||constructor.includes(parse.toString())&&constructor.includes(auditOwners.toString()),"original complete hosted syntax/audit functions");

 const providerFacts=[];
 for(const pin of K.current_provider_packets){const packet=JSON.parse(raw(pin));need(packet.actual_HIA===false&&packet.source_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b","fixed original provider provenance");for(const f of packet.functions){need(equal(H.identity(f.body),f.identity)&&f.complete_exact_unit_definitions.length===1,"complete provider body and unique unit location");providerFacts.push({name:f.name,body:f.identity,original_unit:f.complete_exact_unit_definitions[0]});}}
 need(providerFacts.length===19&&new Set(providerFacts.map(x=>x.name)).size===19,"nineteen complete distinct current provider bodies");
 const F=JSON.parse(raw(R.actual_failure)),T=JSON.parse(raw(R.original_truth_input)),caseRaw=await read(T.cases),cases=JSON.parse(caseRaw);
 need(F.status==="FAIL_NATIVE_TENSOR_TRUTH_PRESERVED"&&F.cases.length===79&&cases.cases.length===79,"complete actual original79 failure and source case plan");
 const groups={singleton_after_item:[],ambiguous_after_truth:[]};
 for(let i=0;i<79;i++){const f=F.cases[i],c=cases.cases[i];need(f.id===c.id&&f.status==="FAIL_NATIVE_TRUTH_PRESERVED"&&f.primary.type==="ValueError"&&f.primary.message==="truth conversion preserves every original Owner byte and pointer"&&f.retention.length===0,"exact actual original case failure");const line=c.expected.kind==="return"?143:126;need(f.primary.traceback.includes("line "+line+", in one_case"),"exact actual failure site");groups[line===143?"singleton_after_item":"ambiguous_after_truth"].push({id:f.id,source_expected_kind:c.expected.kind,actual_failure_line:line,complete_case_report:f.report.identity});}
 need(groups.singleton_after_item.length===55&&groups.ambiguous_after_truth.length===24,"actual55 versus24 failure classification");
 need(raw(R.original_worker).includes('before["raw"] == after["raw"]')&&raw(R.original_worker).includes('before["record"]["pointer"] == after["record"]["pointer"]')&&raw(R.original_worker).includes('before["record"]["length"] == after["record"]["length"]'),"unchanged original whole Owner predicate");
 need(F.actual_native_image.identity.sha256==="4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747","actual original image identity");
 need(D.scope.includes("no state housekeeping is skipped")&&source.includes("metadata_path_not_claimed_globally_write_free=True"),"no fabricated global-readonly conclusion");
 return {schema:"heptatorch.truth-owner.complete-hosted-construction-review.v1",status:"PASS_HOSTED_WHOLE_SOURCE_CONSTRUCTION_ONLY",checks,labels:[...labels].sort(),inputs:[...files.values()].sort((a,b)=>a.path.localeCompare(b.path)),whole_input_count:files.size,whole_input_bytes:[...files.values()].reduce((s,p)=>s+p.bytes,0),original_and_current_owner_audit:{before:oldAudit,after:newAudit},complete_support_functions:functions,changed_source_files:Object.keys(K.after_files),aggregate_runtime_unchanged:m0.runtime,unchanged_other_unit_records:other,added_external_calls:addedExternal,expected_complete_external_calls:K.expected_external_calls,classifier_population:{predecessor138:138,current254:254,final_predicate_mutants8:8,all400_CPython_execution_pending:true},complete_current_provider_functions:providerFacts,actual_original_failure:{report:R.actual_failure,image:F.actual_native_image.identity,status:F.status,groups,raw_Owner_bytes_not_in_this_report:true,pointer_only_failure_not_claimed:true},remaining_actual_requirements:["Apply and verify the recovered complete source70 and hardsigmoid-client14 with the new input under CPython.","Run all400 exact SOURCE controls using the unchanged original Python HIA-block interpreter.","Build the complete52 units twice, read every object and native image back, enforce original stack/ELF/limits.","Use the independent originaltruth client14 and original79 expectations with exact current physical frame parsing.","Compare complete real Owner bytes, pointers, length and liveness through original79 and refusal/recovery cases."],actual_CPython:false,actual_HIA_compiler:false,actual_native79:false,full_PyTorch_qualification:false};
}
