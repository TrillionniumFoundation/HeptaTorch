async function reviewOptimizer3924Gate(I,readWhole,U,G,S){
"use strict";
const checks=[],reads=[],cache=new Map();
function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function whole(pin,label){
 const raw=await readWhole(pin);
 need(typeof raw==="string","whole text "+label);
 const id=U.identity(raw);
 need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole fixed identity "+label);
 reads.push({label,blob_sha:pin.blob_sha,...id});return raw;
}
const roles=Object.keys(I.roles),settled=await Promise.allSettled(roles.map(k=>readWhole(I.roles[k])));
for(let n=0;n<roles.length;n++){
 const role=roles[n],r=settled[n],p=I.roles[role];
 need(r.status==="fulfilled","complete settled SOURCE read "+role);
 const raw=r.value;need(typeof raw==="string","complete text "+role);
 const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"complete SOURCE identity "+role);
 reads.push({label:role,blob_sha:p.blob_sha,...id});cache.set(role,raw);
}
const C=JSON.parse(cache.get("contract")),M=JSON.parse(cache.get("manifest")),P=JSON.parse(cache.get("production"));
const py=cache.get("checker"),wf=cache.get("workflow"),builder=cache.get("builder"),O=JSON.parse(cache.get("originals")),R=JSON.parse(cache.get("rollback"));
function valid(c){
 if(c.profile!=="main3908-optimizer-state-source-v1"||c.status!=="SOURCE_ONLY_NO_IMAGE"||c.native_execution_enabled!==false||c.native_image!==null)throw Error("source profile");
 if(!same(c.source,I.expected_source)||!same(c.complete_counts,I.expected_counts)||!same(c.limits,I.expected_limits))throw Error("source census or unchanged limits");
 if(c.complete_units.length!==64||c.aggregate_parts.length!==18||new Set(c.complete_units.map(p=>p.name)).size!==64||new Set([...c.complete_units,...c.aggregate_parts].map(p=>p.path)).size!==82)throw Error("complete unique input population");
 if(c.aggregate_parts.some((p,n)=>p.path.split("/").at(-1)!=="runtime.part-"+String(n).padStart(3,"0")+".hepta"||p.bytes<=0||p.bytes>750000)||c.aggregate_parts.reduce((s,p)=>s+p.bytes,0)!==c.source.bytes)throw Error("aggregate ordered complete pieces");
 return true;
}
need(valid(C),"one exact3924 SOURCE descriptor");
need(M.name===C.profile&&M.units.length===64&&!Object.hasOwn(M,"expected_native_sha256"),"manifest no inherited native image");
for(let i=0;i<64;i++){
 const m=M.units[i],u=C.complete_units[i];
 need(m.name===u.name&&m.sha256===u.sha256&&u.path.endsWith("/"+m.path)&&!Object.hasOwn(m,"expected_object_sha256"),"whole unit manifest/contract binding "+i);
}
need(M.units[0].name==="rng03"&&M.units[63].name==="owners","original support order");
need(C.complete_units.find(p=>p.name==="owners").sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","whole original Owner identity");
need(P.files.length===87&&new Set(P.files.map(x=>x.after.path)).size===87&&P.files.every(x=>x.before===null),"only87 new production paths");
const expectedProduction=[...C.complete_units,...C.aggregate_parts,C.manifest,C.original_builder,I.roles.contract,I.roles.checker,I.roles.workflow];
for(const p of expectedProduction){const x=P.files.find(x=>x.after.path===p.path);need(!!x&&x.after.blob_sha===p.blob_sha&&x.after.bytes===p.bytes&&x.after.sha256===p.sha256,"exact production row "+p.path);}
need(py.includes('CONTRACT = '+JSON.stringify({bytes:I.roles.contract.bytes,sha256:I.roles.contract.sha256})),"actual Python checker pins exact full contract");
need(py.includes('SOURCE = '+JSON.stringify(I.expected_source)),"actual Python checker pins exact new source");
for(const token of [
 'sys.version_info[:2] == (3,12)','sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',
 'and __debug__','runtime, units, summary = builder.check_sources(manifest,source_root,virtual_bind)',
 'aggregate = b"".join(bind(p) for p in C["aggregate_parts"])',
 'matches[0]["definitions"][name] == row["body"].encode()',
 'identity(matches[0]["definitions"][name]) == row["identity"]',
 'builder.sha(owners) == builder.SUPPORT["owners"]',
 'for name,pin in list(originals.items()):',
 'need(facts == before, "all complete source bytes and seven physical fields unchanged")',
 'except BaseException as error:','traceback=traceback.format_exc()',
 'with (output / "source-report.json").open("xb") as stream:',
 'report["actual_native_qualification"] = "HOLD"'
])need(py.includes(token),"complete Python SOURCE interface "+token);
need(!/\bsubprocess\s*\./.test(py)&&!/\b(?:Popen|CDLL|ctypes|load_image)\s*\(/.test(py),"checker starts no compiler/native/Torch process");
need(builder.includes('def check_sources(manifest, source_root, bind):')&&builder.includes('"cyclic module imports"')&&builder.includes('"external signature/effect mismatch: "'),"whole unchanged builder actual API and DAG/ABI refusals");
need(wf.includes("'"+I.roles.checker.sha256+"' '"+I.roles.checker.path+"'")&&wf.includes("'"+I.roles.contract.sha256+"' '"+I.roles.contract.path+"'")&&wf.includes("'"+I.roles.builder.sha256+"' '"+I.roles.builder.path+"'"),"workflow whole checker/contract/builder hashes");
need(wf.includes("python3.12 -I -S -B "+I.roles.checker.path)&&wf.includes('exit "$status"')&&wf.includes('if: always()')&&wf.includes('if-no-files-found: error'),"actual SOURCE CLI and complete failure export");
need((wf.match(/^\s+- name:/gm)||[]).length===3&&wf.includes("cancel-in-progress: false")&&!wf.includes("workflow_dispatch:"+" "+ "false"),"bounded three-step SOURCE workflow");
const pm=JSON.parse(cache.get("plan_manifest")),partRows=pm.ordered_parts;
need(partRows.every((p,i)=>p.ordinal===i)&&partRows.length===4,"complete four-part plan order");
const partResults=await Promise.allSettled(partRows.map(p=>readWhole(p))),parts=[];
for(let i=0;i<partRows.length;i++){const r=partResults[i],p=partRows[i];need(r.status==="fulfilled","whole plan part "+i);const raw=r.value,id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"plan part identity "+i);parts.push(raw);reads.push({label:"plan"+i,blob_sha:p.blob_sha,...id});}
const planRaw=parts.join(""),plan=JSON.parse(planRaw),planId=U.identity(planRaw);
need(same(planId,{bytes:pm.logical_output.bytes,sha256:pm.logical_output.sha256})&&G(planRaw,U)===pm.logical_output.blob_sha,"whole plan reconstruction without aggregate GET");
need(same(plan.source,C.source)&&plan.complete_function_count===3924&&plan.total_native_defined_functions===3952&&plan.global_exports===3935&&plan.total_call_sites===43728&&plan.predicted_external_call_sites===32638,"actual deterministic full plan census");
need(plan.compiler_executed===false&&plan.native_executed===false&&plan.Torch_executed===false,"plan actual qualifications remain false");
for(let i=0;i<64;i++){const p=plan.unit_storage_receipts[i],u=C.complete_units[i];need(p.name===u.name&&p.blob_sha===u.blob_sha&&p.bytes===u.bytes&&p.sha256===u.sha256,"complete plan unit identity "+i);}
need(Object.keys(O.functions).length===35,"complete original35 state validators and reference helpers");
for(const [name,row] of Object.entries(O.functions))need(same(U.identity(row.body),row.identity)&&row.body.startsWith("fn "+name+"(")&&row.body.endsWith("\nend\n"),"complete original state body "+name);
const owner=cache.get("owners"),ownerParsed=S.parse(owner);
need(R.whole_original_Owner.body===owner&&same(U.identity(owner),{bytes:R.whole_original_Owner.bytes,sha256:R.whole_original_Owner.sha256}),"whole original Owner in rollback evidence");
for(const [name,row] of Object.entries(R.owner_functions)){const fn=ownerParsed.rows.find(x=>x.name===name&&!x.external);need(!!fn&&S.body(owner,fn)===row.body&&same(U.identity(row.body),row.identity),"whole original Owner function "+name);}
for(const row of [...R.original_entry_and_semantic_selectors,...R.original_request_predicates]){
 const provider=typeof row.provider==="string"?row.provider:row.provider.name;
 const raw=cache.get("provider:"+provider),p=S.parse(raw),f=p.rows.find(x=>x.name===row.name&&!x.external);
 need(!!f&&S.body(raw,f)===row.body&&same(U.identity(row.body),row.identity),"complete rollback selector "+row.name);
}
const gc=R.complete_graph_collect_since,gcp=S.parse(cache.get("provider:"+gc.provider.name)),gcf=gcp.rows.find(x=>x.name==="graph_collect_since"&&!x.external);
need(!!gcf&&S.body(cache.get("provider:"+gc.provider.name),gcf)===gc.body&&same(U.identity(gc.body),gc.identity),"complete graph_collect_since direct behavior");
const rq=Object.fromEntries(R.original_request_predicates.map(x=>[x.name,x.body]));
need(rq.retainedfreed57_v1_request.includes('rf_header_ordinary_backward:u64 = const() {"value":57}')&&rq.saved6prefix_v1_request.includes('rf_header_ordinary_backward:u64 = const() {"value":57}'),"both original pre-execution special commits require one backward57 request");
need(rq.native_targeted_grad_error_single_request.includes('v26:u64 = const() {"value":142}')&&rq.native_targeted_grad_error_single_request.includes('v25:u64 = call(v4,v24) {"function":"getr"}'),"original post-execution special commit requires targeted-gradient142");
need(R.owner_functions.make_trial.body.includes('"function":"clone_state"')&&R.owner_functions.step_impl.body.includes('_ = owner.drop(trialf)\n  sizef:u64 = call(of,statusf) {"function":"reply_error"}\n  resultf:u32 = int.cast(sizef) {"mode":"wrap"}\n  ret(originalf,resultf)'),"ordinary failed frame retains original state");
need(R.owner_functions.step_impl.body.includes('_ = owner.drop(trial11)')&&R.owner_functions.step_impl.body.includes('jump attempt(s11,o11,original11,ns11,np11,rw_retry)'),"existing allocation retry clones original rather than partial trial");
const controls=[];
const changes=[
 ["old-source",c=>c.source.bytes=12856311],["old-population",c=>c.complete_counts.core_functions=3919],
 ["native-enabled",c=>c.native_execution_enabled=true],["old-image",c=>c.native_image={bytes:1,sha256:"0".repeat(64)}],
 ["relaxed-limit",c=>c.limits.strict_external_calls=32769],["missing-unit",c=>c.complete_units.pop()],
 ["duplicate-unit",c=>c.complete_units[1]=c.complete_units[0]],["swapped-pieces",c=>c.aggregate_parts.reverse()]
];
for(const [name,mutate] of changes){const c=JSON.parse(JSON.stringify(C));mutate(c);let rejected=false;try{valid(c);}catch(e){rejected=true;}need(rejected,"SOURCE descriptor rejects "+name);controls.push({name,rejected,classification:"SOURCE_DESCRIPTOR_NOT_CPYTHON_EXECUTION"});}
return {schema:"heptatorch.optimizer3924.source-gate-review.v1",status:"PASS_SOURCE_INTERFACE_ONLY",source:C.source,counts:C.complete_counts,complete_checks:checks,checks:checks.length,complete_input_reads:reads,complete_descriptor_controls:controls,production_paths:87,complete_original_state_functions:35,original_Owner_bound:true,semantic_commit_boundary:"Unchanged special requests57/142 are distinct from60201/60202; ordinary same-frame failure returns original. No across-frame rollback claim.",actual:{Python:false,compiler:false,native:false,Torch:false,image:null},required_next:"Actual isolated CPython SOURCE gate, then own3924 build/ELF/stack and public Module/Optimizer state roundtrip"};
}
