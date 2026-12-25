function portableCanon(v){if(Array.isArray(v))return v.map(portableCanon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,portableCanon(v[k])]));return v;}
function portableEqual(a,b){return JSON.stringify(portableCanon(a))===JSON.stringify(portableCanon(b));}
function portableClone(v){return JSON.parse(JSON.stringify(v));}
function portableApplyJSON(value,operations,reverse,check){let out=portableClone(value);for(const row of (reverse?[...operations].reverse():operations)){const keys=row.path.slice(1).split("/").map(k=>k.replace(/~1/g,"/").replace(/~0/g,"~"));let parent=out;for(const k of keys.slice(0,-1))parent=parent[k];const key=keys[keys.length-1];const before=reverse?row.after:row.before,after=reverse?row.before:row.after;const remove=reverse?row.op==="add":row.op==="remove",add=reverse?row.op==="remove":row.op==="add";if(!add)check(portableEqual(parent[key],before),"JSON before "+row.path);else check(!Object.prototype.hasOwnProperty.call(parent,key),"JSON absent "+row.path);if(remove)delete parent[key];else parent[key]=portableClone(after);}return out;}

function brackets(raw){let stack=[],i=0,line=1;while(i<raw.length){const c=raw[i];if(c==="\n"){line++;i++;continue;}if(c==="#"){while(i<raw.length&&raw[i]!=="\n")i++;continue;}if(c==="'"||c==='"'){const q=raw.slice(i,i+3)===c.repeat(3)?c.repeat(3):c;i+=q.length;let closed=false;while(i<raw.length){if(raw[i]==="\\"){if(raw[i+1]==="\n")line++;i+=2;continue;}if(raw.slice(i,i+q.length)===q){i+=q.length;closed=true;break;}if(raw[i]==="\n")line++;i++;}if(!closed)throw Error("unclosed string at "+line);continue;}if("([{".includes(c)){stack.push([c,line]);}else if(")]}".includes(c)){const prev=stack.pop();if(!prev||"([{".indexOf(prev[0])!==")]}".indexOf(c))throw Error("mismatch "+c+" line "+line+" prev "+JSON.stringify(prev));}i++;}if(stack.length)throw Error("unclosed "+JSON.stringify(stack));return {lines:line,balanced:true};}
function extract(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);if(!m)throw Error(name);const n=/^def \w+\(/gm;n.lastIndex=m.index+1;const next=n.exec(raw);return raw.slice(m.index,next?.index||raw.length);}
async function reviewPortablePowerFunctional(IO,H,RI){
 let predicates=0;const cache=new Map(),whole=[];
 function check(ok,label){predicates++;if(!ok)throw Error("portable pow review: "+label);}
 const key=p=>JSON.stringify([p.path,p.blob_sha,p.bytes,p.sha256]);
 function remember(p,raw,kind="complete Git body"){check(typeof raw==="string","whole UTF8 body "+p.path);const id=H.identity(raw);check(portableEqual(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole three identities "+p.path);cache.set(key(p),raw);whole.push({path:p.path,...id,read_kind:kind});return raw;}
 async function batch(pins){const wanted=[];for(const p of pins)if(!cache.has(key(p))&&!wanted.some(q=>key(q)===key(p)))wanted.push(p);
   for(let k=0;k<wanted.length;k+=8){const group=wanted.slice(k,k+8),results=await Promise.allSettled(group.map(p=>IO.read(p)));for(let j=0;j<results.length;j++){check(results[j].status==="fulfilled","complete input read "+group[j].path);remember(group[j],results[j].value);}}
   return pins.map(p=>cache.get(key(p)));
 }
 async function read(p){return (await batch([p]))[0];}
 const D=JSON.parse(await read(RI.derivation)),I=JSON.parse(await read(RI.input)),BC=JSON.parse(await read(RI.binding_contract)),AC=JSON.parse(await read(RI.artifact_contract));
 check(D.schema==="heptatorch.i64-power.portable-functional.complete-derivation.v1","derivation schema");
 check(portableEqual(D.input.after,RI.input)&&portableEqual(D.oracle_binding_contract,RI.binding_contract),"whole input and binding contract");
 const wheelIndex=JSON.parse(await read(RI.wheel_index));let offset=0,joined="";
 const parts=await batch(wheelIndex.parts.map(p=>p.pin));
 for(let n=0;n<parts.length;n++){const p=wheelIndex.parts[n];check(p.ordinal===n&&p.byte_offset===offset,"exact original wheel part order");joined+=parts[n];offset+=H.identity(parts[n]).bytes;}
 check(parts.length===6&&offset===2227036,"all six original anchor parts");
 remember({path:wheelIndex.original_path,...wheelIndex.identity},joined,"whole explicit six-part reconstruction; original wheel provenance only");
 await batch(I.files);
 check(I.schema==="heptatorch.i64-tensor-power.portable-functional-input.v1","portable input schema");
 check(I.file_count===I.files.length&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===I.files.reduce((s,p)=>s+p.bytes,0),"exact whole runtime census");
 check(portableEqual(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),"Python-sorted exact runtime paths");
 const byPath=new Map(I.files.map(p=>[p.path,p]));
 for(const p of [...Object.values(I.programs),...Object.values(I.inputs),I.cases])check(portableEqual(p,byPath.get(p.path)),"every direct execution role is complete");
 const sourceBefore=JSON.parse(await read(D.input.before));
 check(portableEqual(portableApplyJSON(sourceBefore,D.input.operations,false,check),I),"whole input forward ledger");
 check(portableEqual(portableApplyJSON(I,D.input.operations,true,check),sourceBefore),"whole input inverse ledger");
 const code={};const literalProofs=[];
 for(const route of D.programs){const before=await read(route.before),after=await read(route.after);let forward=before;
   for(const step of route.literal_groups){check(typeof step.before==="string"&&typeof step.after==="string"&&step.before!==step.after&&Number.isInteger(step.count)&&step.count>0,"complete typed literal");check(forward.split(step.before).length-1===step.count,"literal count "+route.role+" "+step.label);forward=forward.split(step.before).join(step.after);}
   check(forward===after,"whole program forward "+route.role);let inverse=after;
   for(const step of [...route.literal_groups].reverse()){check(inverse.split(step.after).length-1===step.count,"inverse literal count "+route.role+" "+step.label);inverse=inverse.split(step.after).join(step.before);}
   check(inverse===before,"whole program inverse "+route.role);check(brackets(after).balanced,"static delimiter balance only "+route.role);
   code[route.role]=after;literalProofs.push({role:route.role,before:route.before,after:route.after,literal_groups:route.literal_groups.length,whole_forward:true,whole_inverse:true});
 }
 const preserved=[];
 for(const [role,contract] of Object.entries(D.protected_complete_functions)){const before=await read(contract.before);for(const name of contract.names){const a=extract(before,name),b=extract(code[role],name);check(a===b,"complete protected "+role+"."+name);preserved.push({role,name,identity:H.identity(a)});}}
 check(preserved.length===29,"all29 complete protected functions");
 function assigned(raw,name){const mark=name+" = ";let p=raw.indexOf(mark);check(p>=0,"literal constant "+name);p+=mark.length;let e=raw.indexOf("\n}",p);check(e>=0,"complete object constant "+name);return JSON.parse(raw.slice(p,e+2));}
 for(const role of ["reference","native","parent"])check(portableEqual(assigned(code[role],"SUPPORT"),I.programs.support),"exact final shared support "+role);
 check(I.programs.native.path==="continuation/integrated_operator_profile_v1/native-power-v1/native_power.py","source33-owned exact native path");
 check(I.programs.runner.path==="continuation/i64_tensor_power_v1/portable-functional-v1/run_functional.py","new explicit parent");
 const P=JSON.parse(await read(I.inputs.profile)),O=JSON.parse(await read(I.inputs.portable_oracle)),OI=JSON.parse(await read(I.inputs.oracle));
 for(const child of [P,O,OI])for(const pin of child.files)check(portableEqual(pin,byPath.get(pin.path)),"every nested complete runtime input");
 check(portableEqual(P.programs.build,I.programs.profile)&&portableEqual(P.after_runtime,I.source_runtime)&&portableEqual(P.client14,I.client14),"actual integrated source and all14 binding");
 check(portableEqual(P.after_counts,{functions:4230,blocks:43460,instructions:199784})&&P.external_calls===22463&&Object.keys(P.unchanged_objects).length===44,"integrated kernel/source population");
 check(portableEqual(O.programs.consumer,I.programs.portable_oracle)&&portableEqual(O.programs.common,I.programs.portable_common)&&portableEqual(O.producer.program,I.programs.oracle)&&portableEqual(O.producer.input,I.inputs.oracle),"separate unchanged original producer and explicit portable consumer");
 check(O.consumer_job==="portable-pytorch-source-oracle"&&O.consumer_scope==="heptatorch-portable-pytorch-source"&&O.budgets.read===2400,"actual consumer context and complete reader budget");
 const C=JSON.parse(await read(I.cases));check(portableEqual(I.cases,D.unchanged_original_cases),"original cases full identity");
 check(C.case_count===37&&C.cases.length===37&&C.primary_calls===111&&C.scalar_grid_values===437&&C.expected_refusals===0,"all original finite workload");
 check(C.profile==="operator-inputs-gc-i64-tensor-power-v1"&&I.profile===P.profile&&I.profile!==C.profile,"separate unchanged case provenance label");
 check(portableEqual(C.forms,["method","function","operator"])&&portableEqual(C.forms,I.forms),"three original public forms");
 for(const c of C.cases)check(portableEqual(c.actions,[8])&&c.expected_error===null,"original ordinary successful recipe "+c.id);
 const S=code.support,R=code.parent;
 check(!S.includes("O.bind(")&&!S.includes("O.read_complete(")&&!S.includes("O.context(")&&!R.includes('modules["oracle"].context('),"no old producer context execution");
 check(S.includes('P.read_installation(\n        root, root / ip["path"], ip["sha256"],\n        binding["origin"]["path"], binding["origin"]["sha256"],\n        binding["producer_checkout"], binding["artifact_root"],\n        binding["artifact_archive"], oracle_root)'),"exact original nine-argument complete portable reader");
 check(S.includes('A.same(result, saved)')&&S.includes('result["exact_source_oracle_qualification"] is True')&&S.includes('result["portable_installed_oracle_qualification"] is True'),"full fixed READBACK and strict success authority");
 check(S.includes('job = C.consumer_context(root, oracle_root, spec, "read")')&&R.includes('modules["portable_common"].consumer_context(root, oracle_root, spec, "read")'),"real current parent context before and during full read");
 for(const role of ["reference","native"])check(!code[role].includes("read_installation")&&!code[role].includes("consumer_context")&&!code[role].includes("S.oracle_read("),"child never invokes strict parent oracle reader "+role);
 check(R.split("S.oracle_read(").length-1===3,"before/after and independent stopped complete oracle reads");
 check(R.includes('A.same(after, oracle)')&&R.includes('A.same(identity, fresh["identity"])')&&R.includes('historical_producer_job=portable["producer_context"]')&&R.includes('consumer_job=portable["consumer_context"]'),"whole two-domain installed identity");
 check(R.includes('len(A.encode(request)) <= 1 << 20')&&S.includes('PORTABLE_REPORT_LIMIT = 512 << 20')&&R.includes('REPORT_LIMIT = 64 << 20'),"complete report/request bounds");
 check(I.oracle_read_seconds===2400&&I.profile_read_seconds===600&&I.reference_seconds===600&&I.native_seconds===600&&I.outer_seconds===7800&&I.read_seconds===4200,"original child limits and explicit new parent caps");
 check(2*2400+4*600===7200&&2400+2*600===3600&&I.budgets.serial_run_remaining_seconds===600&&I.budgets.serial_read_remaining_seconds===600,"serial parent phase accounting");
 check(BC.required_prior_steps[0].seconds===4200&&BC.required_prior_steps[1].seconds===2400&&BC.required_prior_steps[0].produces_initial_readback===false,"real initial portable read is a separate prerequisite");
 check(BC.future_workflow.preparation_not_in_collector_budget===true&&BC.future_workflow.total_without_checkout_artifact_transfer_grace_retention_seconds===18600,"future310-minute core excludes acquisition and retention");
 const wf=JSON.parse(await read(AC.producer_workflow));const upload=wf.jobs[AC.producer_job_key].steps.find(s=>s.uses&&s.uses.startsWith("actions/upload-artifact@"));
 check(upload.with["compression-level"]===0&&upload.with["include-hidden-files"]===true&&upload.with["retention-days"]===14,"unchanged actual original artifact exporter");
 check(upload.with.name.startsWith("frozen-pytorch-cpu-canonical-")&&upload.with.name.includes("github.run_id")&&upload.with.name.includes("github.run_attempt"),"actual original run/attempt artifact name");
 check(AC.successful_artifact_provided===false&&AC.current_artifact_identity===null&&AC.no_download_code_or_workflow_added===true,"no invented future successful artifact");
 await read(RI.readme);await read(RI.peer);await read(RI.native_component);
 check(D.actual_workflow_provided===false&&D.successful_origin_fixture_provided===false&&D.old_namespaces_modified===false,"source-only independent candidate");
 check(Object.values(D.qualification).every(v=>v===false)&&I.readiness.actual_CPython_run===false&&I.readiness.actual_Torch_run===false&&I.readiness.actual_native_run===false,"no execution or numeric authority claimed");
 whole.sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
 return {schema:"heptatorch.i64-power.portable-functional.hosted-review.v1",status:"PASS_COMPLETE_STATIC_PORTABLE_POWER_INTERFACE_REVIEW",
  predicates,whole_file_count:whole.length,whole_file_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_files:whole,
  runtime_census:{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes},literal_routes:literalProofs,input_json_operations:D.input.operations.length,
  protected_complete_functions:preserved,complete_original_cases:I.cases,source_runtime:I.source_runtime,complete_client14:I.client14,
  cases:37,forms:I.forms,calls_each:111,source_profile:I.profile,case_profile:C.profile,
  actual_parent_job:"portable-pytorch-source-oracle",producer_context_kept_historical:true,initial_complete_READBACK_required:true,
  budgets:I.budgets,source33_native_component:RI.native_component,independent_peer:RI.peer,
  static_delimiter_check_only:true,actual_CPython_run:false,actual_Torch_run:false,actual_HIA_run:false,actual_workflow_provided:false,
  successful_origin_fixture_provided:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
