(async function reviewLegacyAdamStartup(IO,H){
const D_PIN={"path":"continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/startup-evidence-repair-v1/complete-derivation.json","blob_sha":"e628bdd93d2b6dd40a9382c9ff3f0bbcd2efce90","bytes":35526,"sha256":"1de07e220514f901c8325480e8fc0bf7e13b7700c0ea2e8ee78891ffe082d87c"};
const LEASE_PIN={"path":"continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/startup-evidence-repair-v1/complete-current-path-lease.json","blob_sha":"c480969cd16ebd12a06bce84a778302dbf1d9f1c","bytes":368992,"sha256":"e4897c43e30a47f65eda775ad7ef4e912489efffd8e06150d6f73ba14e468b5d"};

const checks=[],facts=[],cache=new Map();
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
function same(a,b){return JSON.stringify(norm(a))===JSON.stringify(norm(b));}
function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
async function read(pin){const key=pin.blob_sha;if(!cache.has(key)){const got=await IO.read(pin),raw=typeof got==="string"?got:got.raw;need(typeof raw==="string","complete UTF8 "+pin.path);need(same(H.identity(raw),id(pin)),"whole triple identity "+pin.path);cache.set(key,raw);facts.push({path:pin.path,...id(pin)});}return cache.get(key);}
function once(raw,before,after,label){need(typeof before==="string"&&before.length>0&&before!==after,"nonempty distinct "+label);need(raw.split(before).length===2,"one complete literal "+label);return raw.replace(before,after);}
function literals(before,after,edits,label){let x=before;for(let i=0;i<edits.length;i++)x=once(x,edits[i].before,edits[i].after,label+" forward "+i);need(x===after,"entire forward "+label);for(let i=edits.length-1;i>=0;i--)x=once(x,edits[i].after,edits[i].before,label+" inverse "+i);need(x===before,"entire inverse "+label);}
function defs(raw){const starts=[...raw.matchAll(/^(?:async )?def\s+([A-Za-z_]\w*)\(/gm)];const out={};for(const m of starts){const tail=raw.slice(m.index+m[0].length),n=tail.search(/^(?:(?:async )?def |class |[A-Za-z_]\w*\s*=|if __name__)/m);const end=n<0?raw.length:m.index+m[0].length+n;out[m[1]]=raw.slice(m.index,end);}return out;}
function blocks(raw){const out=[],lines=raw.split("\n");let tag=null,rows=[];for(const line of lines){if(tag===null){const m=line.match(/<<'(PY|PROOF_SOURCE)'\s*$/);if(m){tag=m[1];rows=[];}}else if(line.trim()===tag){out.push(rows.join("\n")+"\n");tag=null;}else rows.push(line);}need(tag===null,"all embedded Python complete");return out;}
function steps(raw){const m=[...raw.matchAll(/^      - name: (.*)$/gm)];return m.map((x,i)=>({name:x[1],body:raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)}));}
function parent(obj,path){let node=obj;for(const key of path.slice(0,-1)){need(node!==null&&typeof node==="object"&&Object.hasOwn(node,key),"JSON parent "+path.join("/"));node=node[key];}return [node,path[path.length-1]];}
function jsonInverse(before,after,changes){const x=JSON.parse(JSON.stringify(after));for(const c of [...changes].reverse()){const [node,key]=parent(x,c.path);need(Object.hasOwn(node,key)===c.after_present,"JSON after existence "+c.path.join("/"));if(c.after_present)need(same(node[key],c.after),"JSON complete after value "+c.path.join("/"));if(c.before_present)node[key]=c.before;else if(Array.isArray(node)){need(key===node.length-1,"remove only appended row "+key);node.splice(key,1);}else delete node[key];}need(same(x,before),"whole JSON inverse values");return x;}
const D=JSON.parse(await read(D_PIN));
need(D.schema==="heptatorch.optimizer.lazy-adam-state.startup.complete-derivation.v1","fixed startup derivation schema");
const oldW=await read(D.predecessor_workflow),newW=await read(D.successor_workflow);
const oldIRaw=await read(D.predecessor_inventory),newIRaw=await read(D.successor_inventory),I=JSON.parse(oldIRaw),J=JSON.parse(newIRaw);
const C=await read(D.original_compiler_program),oldE=await read(D.predecessor_emitter),newE=await read(D.successor_emitter);
const oldT=await read(D.trigger_only_successor.before_pin),newT=await read(D.trigger_only_successor.after_pin);
const O=JSON.parse(await read(D.observed)),terminal=await read(O.complete_terminal);
const L=JSON.parse(await read(LEASE_PIN));
const numericRaw=await read(D.source_contracts.fixed_numeric_input),numeric=JSON.parse(numericRaw);
await read(D.source_contracts.fixed_activation_input);
for(const pin of I.files.slice(0,6))await read(pin);
need(D.workflow_literals.length===11&&D.emitter_literals.length===3&&D.inventory_json_changes.length===11,"exact 11 workflow plus 3 emitter literals and 11 JSON changes");
literals(oldW,newW,D.workflow_literals,"workflow");
literals(oldE,newE,D.emitter_literals,"emitter");
const inverseI=jsonInverse(I,J,D.inventory_json_changes);
need(JSON.stringify(inverseI,null,2)+"\n"===oldIRaw,"exact predecessor inventory serialized bytes");
need(JSON.stringify(J,null,2)+"\n"===newIRaw,"exact successor inventory serialization");
need(I.files.length===571&&J.files.length===573,"old571 and explicit573 runtime files");
need(I.files.every((pin,i)=>pin.path===J.files[i].path),"all original571 source path positions retained");
for(let i=0;i<I.files.length;i++){if(i===6){need(same(I.files[i],D.trigger_only_successor.before_pin)&&same(J.files[i],D.trigger_only_successor.after_pin),"only seventh complete source descriptor changes");}else need(same(I.files[i],J.files[i]),"original source descriptor unchanged "+i);}
need(same(J.files[571],D.predecessor_inventory)&&same(J.files[572],D.successor_emitter),"only complete predecessor inventory and new emitter added");
need(J.file_count===573&&J.physical_files_including_inventory===574&&J.full_Python_programs_per_checkout===308,"all source and Python population counts explicit");
need(J.files.filter(x=>x.path.endsWith(".py")).length===308&&J.files.filter(x=>x.path.endsWith(".sh")).length===0,"actual declared Python and shell counts");
need(J.files.reduce((s,p)=>s+p.bytes,0)===47467760&&J.declared_file_bytes===47467760,"complete declared byte sum");
need(new Set(J.files.map(x=>x.path)).size===573,"all exact runtime pathnames unique");
need(same(J.source_checkouts,[".frontend",".native-active"])&&J.same_current_commit_required===I.same_current_commit_required,"both original exact checkout domains");
need(J.workflow_path===D.successor_workflow.path&&J.required_native_workflow_name===I.required_native_workflow_name,"actual new workflow pathname with unchanged required name");
const oldHeader=D.trigger_only_successor.before,newHeader=D.trigger_only_successor.after;
need(oldT.startsWith(oldHeader)&&newT.startsWith(newHeader),"complete trigger headers");
need(oldT.slice(oldHeader.length)===newT.slice(newHeader.length),"full workflow body after triggers unchanged");
need(H.identity(oldT.slice(oldHeader.length)).bytes===207526,"all207526 remaining workflow bytes retained");
need(newT.replace(newHeader,oldHeader)===oldT&&oldT.replace(oldHeader,newHeader)===newT,"complete trigger forward and inverse");
need(L.count===571&&L.matched===570&&L.problems.length===1&&L.all_original_paths_exist===true,"current tree lease complete571");
need(L.problems[0].pin.path===I.files[6].path&&L.problems[0].actual.sha===J.files[6].blob_sha,"only current lease mismatch is fixed trigger successor");
need(L.all.length===571,"all original source paths in tree receipt");
for(let i=0;i<L.all.length;i++){const row=L.all[i];need(same(row.pin,I.files[i]),"tree lease original descriptor "+i);need(row.actual&&row.actual.type==="blob"&&row.actual.mode==="100644","regular exact source tree path "+i);need(row.actual.sha===J.files[i].blob_sha,"successor source body identity present "+i);}
need(D.compiler_program_changed===false&&C.includes("compile(body,str(root/relative),\"exec\",dont_inherit=True,optimize=0)"),"original actual Python compile gate retained");
need(C.includes('sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode')&&C.includes('and __debug__ and not sys.flags.optimize'),"strict original isolated CPython flags");
need(C.includes('rows = declaration["files"] + [dict(path=args.manifest,**manifest_fact["identity"])]')&&C.includes('for root in (public,active):'),"complete new inventory self and both full checkouts read");
need(C.includes('pin == {k:expected[k] for k in ("blob_sha","bytes","sha256")}')&&C.includes('need(pair[0] == pair[1]'),"unchanged complete triple identity and byte equality gates");
need(C.includes('os.environ["GITHUB_WORKFLOW_REF"]')&&C.includes('os.environ["GITHUB_WORKFLOW_SHA"] == os.environ["GITHUB_SHA"]'),"real exact parent workflow context remains");
need(C.includes('if primary is not None:\n        raise primary'),"original compile failure remains a failure");
need(I.original_case_count===J.original_case_count&&same(I.original_child_timeout_seconds,J.original_child_timeout_seconds)&&same(I.original_native_Owners,J.original_native_Owners),"all original workload and Owner descriptors unchanged");
need(numeric.population_count===30&&numeric.expected_case_names.length===30,"fixed original numeric30 population");
need(same(numeric.original_comparator_modified,false)&&same(numeric.original_scenarios_modified,false),"original comparator and scenarios not modified");
const expectedPhase='      PHASE_INPUT_SHA256: "'+D.source_contracts.PHASE_INPUT_SHA256+'"\n      PHASE_INPUT_BYTES: "68455"\n      PHASE_OUTER_SHA256: "'+D.source_contracts.PHASE_OUTER_SHA256+'"\n';
need(newW.includes(expectedPhase)&&newW.indexOf(expectedPhase)<newW.indexOf("    steps:\n"),"original phase identities initialized at job level");
need(H.identity(numericRaw).bytes===D.source_contracts.PHASE_INPUT_BYTES&&H.identity(numericRaw).sha256===D.source_contracts.PHASE_INPUT_SHA256,"early fixture identity equals whole immutable numeric input");
need(oldW.includes('          export PHASE_INPUT_BYTES="68455"')&&newW.includes('          export PHASE_INPUT_BYTES="68455"'),"original later SOURCE export also preserved");
const bsteps=steps(oldW),asteps=steps(newW);
need(bsteps.length===asteps.length,"no new executable workflow stages");
const changedSteps=[];
for(let i=0;i<bsteps.length;i++){need(bsteps[i].name===asteps[i].name,"original stage name/order "+i);if(bsteps[i].body!==asteps[i].body)changedSteps.push(i);}
need(changedSteps.length===3,"only compile, emission, archive stage bodies change");
need(same(changedSteps.map(i=>bsteps[i].name),["Compile every declared current file and all actual native workflow Python in both checkouts","Retain complete bounded phase and process evidence after collector stop","Archive all optimizer candidate inputs and actual outputs with original complete PAX readback"]),"all original source/native/reference bodies preserved");
const bblocks=blocks(oldW),ablocks=blocks(newW);
need(bblocks.length===20&&ablocks.length===20,"all20 complete embedded Python programs preserved");
for(let i=0;i<19;i++)need(bblocks[i]===ablocks[i],"entire original embedded program "+i);
need(newW.includes('          assert len(interface_fixture_raw) == int(os.environ["PHASE_INPUT_BYTES"]) and hashlib.sha256(interface_fixture_raw).hexdigest() == os.environ["PHASE_INPUT_SHA256"]'),"archive exact identity predicate not relaxed");
need(newW.includes('assert len(current_inventory_raw)==401582 and hashlib.sha256(current_inventory_raw).hexdigest()=="'+D.successor_inventory.sha256+'"'),"archive binds entire actual successor inventory");
need(newW.includes('            "$compile_exit" >"$OPTIMIZER_COMPILE_SCOPE/compile-launch.json"\n          exit "$compile_exit"'),"original compile exit preserved after complete launch receipt");
need((oldW.match(/timeout-minutes: [0-9]+/g)||[]).join("|")===(newW.match(/timeout-minutes: [0-9]+/g)||[]).join("|"),"every job and step cap unchanged");
need((oldW.match(/timeout --signal=[^\n]+/g)||[]).map(s=>s.replace(/continuation\/\S+\.py/,"PROGRAM")).join("|")===(newW.match(/timeout --signal=[^\n]+/g)||[]).map(s=>s.replace(/continuation\/\S+\.py/,"PROGRAM")).join("|"),"all original command deadlines and kill allowances unchanged");
need(newW.includes('timeout --signal=TERM --kill-after=30s 600s python3.12 -I -S -B '+D.original_compiler_program.path),"same original600 compile command");
need(newW.includes('timeout --signal=TERM --kill-after=10s 240s python3.12 -I -S -B'),"same original240 bounded emitter command");
const bd=defs(oldE),ad=defs(newE);need(same(Object.keys(bd),Object.keys(ad)),"same six emitter definitions");
for(const name of ["packet","read_complete","save","controls"])need(bd[name]===ad[name],"whole emitter helper unchanged "+name);
need(newE.includes("LIMIT=2*1024*1024")&&newE.includes('used=sum(len(row["index"]) for row in entries)')&&newE.includes('assert actual==used'),"one complete original2MiB accounting domain");
need(newE.includes('compile_priority.get(row["role"], 4)')&&newE.includes('("current-source-compile-receipt",str(compile_scope/"complete-source-compile.json"))'),"complete compiler diagnostics retained with failure priority");
need(newE.includes('("current-source-compile-launch",str(compile_scope/"compile-launch.json"))')&&newE.includes('("current-source-compile-stderr",str(compile_scope/"compile.stderr"))')&&newE.includes('("current-source-compile-stdout",str(compile_scope/"compile.stdout"))'),"all four actual existing compile outputs declared");
need(ad.controls.includes("passed_controls=2")&&ad.controls===bd.controls,"original two emitter controls unchanged");
const packets=[];for(const line of terminal.split("\n")){const m=line.match(/OPTIMIZER_LAZY_ADAM_NATIVE-(MISSING|INDEX_ONLY|COMPLETE|PART) (\{.*\})$/);if(m)packets.push({kind:m[1],value:JSON.parse(m[2])});}
const roles=packets.filter(x=>x.kind!=="PART");need(roles.length===49&&same(roles,O.console_roles),"all49 actual old console role records preserved");
need(roles.filter(x=>x.kind==="MISSING").length===48&&roles.filter(x=>x.kind==="COMPLETE").length===1,"actual original48 missing and one whole boundary");
need(!roles.some(x=>/compile/.test(x.value.role)),"original compiler output evidence was absent");
need(terminal.includes("Process completed with exit code 1.")&&terminal.includes("KeyError: 'PHASE_INPUT_BYTES'"),"whole terminal retains both observed failures");
need(O.original_compiler_stderr_received===false&&O.original_compiler_report_received===false&&O.original_compiler_stdout_received===false,"missing original compiler bodies not invented");
need(O.source_derived_blocker.actual_original_exception_from_compile_stderr_known===false,"source deduction distinguished from observed stderr");
need(J.startup_evidence_repair.actual_qualification===false&&D.qualifications.actual_CPython===false&&D.qualifications.actual_native===false&&D.qualifications.actual_Torch===false,"no execution qualification inferred");
return {schema:"heptatorch.optimizer.lazy-adam-state.startup.complete-static-review.v1",status:"PASS_COMPLETE_SOURCE_INVERSES_AND_STARTUP_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,whole_files:facts.length,whole_bytes:facts.reduce((s,x)=>s+x.bytes,0),complete_whole_inputs:facts,counts:{original571_exact570_plus_trigger1:true,successor_files573:true,python_per_checkout308:true,physical_including_inventory574:true,old_roles49:true,new_compile_roles4:true},scope:{no_CPython_execution:true,no_HIA_execution:true,no_native_execution:true,no_Torch_execution:true,no_new_numerical_protocol_or_memory_tests:true,only_selected_program_and_contract_bodies_read:true,other_original_source_identity_membership_from_complete_verified_Git_trees:true,root_fresh_publication_lease_required:true,original_compile_stderr_not_received:true,original_failure_not_reclassified:true},successor:{workflow:D.successor_workflow,inventory:D.successor_inventory,emitter:D.successor_emitter,compiler:D.original_compiler_program}};
})