function reviewExp42DispatchSuccessor(input, sources, U, Git) {
"use strict";
const checks=[],need=(x,label)=>{if(!x)throw Error("independent Exp42 peer: "+label);checks.push(label);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n";
const identityCache=new Map();
const identity=x=>{if(!identityCache.has(x))identityCache.set(x,{blob_sha:Git(x,U),...U.identity(x)});return identityCache.get(x);},pair=x=>({bytes:x.bytes,sha256:x.sha256});
const get=p=>{const r=sources[p.blob_sha];need(typeof r==="string"&&eq(identity(r),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole fixed SOURCE "+p.blob_sha);return r;};
need(input.schema==="heptatorch.public.autograd.main3908-Exp42-dispatch-successor-replay-input.v1","fixed original author input");
need(input.complete_read_plan.length===96&&new Set(input.complete_read_plan.map(x=>x.blob_sha)).size===96,"exact96 whole inputs");
for(const p of input.complete_read_plan){need(p.bytes<=2000000&&p.bytes>0,"bounded source "+p.index);get(p);}
const assembled={},assemblyRows=[];
for(const s of input.complete_storage_manifests){
 const manifest=JSON.parse(get(s.manifest)),parts=manifest.parts||manifest.complete_parts;
 need(parts.length===s.part_count&&eq(identity(get(s.manifest)),s.manifest),"complete manifest "+s.key);
 let bytes=0,chars=0;const blocks=[];
 for(let n=0;n<parts.length;n++){const p=parts[n],r=get(p);
  need((p.ordinal??p.index)===n&&(p.byte_offset??p.start)===bytes&&p.bytes<=800000,"original contiguous piece "+s.key+"/"+n);
  if(s.key!=="candidate-plan")need(p.character_offset===chars&&p.character_end===chars+r.length,"UTF8 character bounds "+s.key+"/"+n);
  else need(!/[^\x00-\x7f]/.test(r)&&p.start===chars&&!Object.hasOwn(p,"character_offset"),"original ASCII-only plan coordinates "+n);
  blocks.push(r);bytes+=p.bytes;chars+=r.length;
 }
 const r=blocks.join("");need(bytes===s.whole.bytes&&eq(identity(r),s.whole),"whole logical source no aggregate GET "+s.key);assembled[s.key]=r;assemblyRows.push({key:s.key,whole:s.whole,parts:parts.length});
}
const body=row=>{const raw=row.storage_manifest_key?assembled[row.storage_manifest_key]:get(row.whole);need(eq(identity(raw),row.whole),"complete body "+row.path);return raw;};
const before=Object.fromEntries(input.complete_candidate_files.map(r=>[r.path,body(r)]));
const current=Object.fromEntries(input.complete_current_files.map(r=>[r.path,body(r)]));
const after={...before,...Object.fromEntries(input.complete_expected_files.map(r=>[r.path,body(r)]))};
const proof=JSON.parse(get(input.bindings.expected_result)),roster=JSON.parse(get(input.bindings.expected_roster));
const T="tests/public_tensor_autograd_main3908_frontend_v1/",P="tools/public_tensor_autograd_main3908_frontend_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
const paths=[T+"readback.py",T+"getw_source_controls.py",P+"source-derivations.json",P+"contract.json",W];
need(Object.keys(before).length===42&&Object.keys(after).length===42&&roster.complete_production.length===42,"all42 complete candidate bodies");
need(Object.keys(current).length===5&&roster.parent_publication==="81b5a8adcfbc5e9a0457ffbf0e08ba74bf333305","actual published repair parent");
let changed=0,existing=0;
for(const r of roster.complete_production){
 need(eq(identity(before[r.path]),r.previous_candidate_after)&&eq(identity(after[r.path]),r.after),"before/after identity "+r.path);
 need(r.changed_from_previous_candidate===paths.includes(r.path),"only selected five changes "+r.path);
 if(paths.includes(r.path)){changed++;need(eq(identity(current[r.path]),r.published_before),"current five whole beforeimage "+r.path);}
 else need(before[r.path]===after[r.path],"unchanged whole candidate "+r.path);
 if(r.published_before!==null)existing++;
}
need(changed===5&&existing===35&&42-existing===7,"five changed /37 unchanged /35 current /seven new");
function edit(raw,edits,back,label){let v=raw;const seq=back?[...edits].reverse():edits;for(let n=0;n<seq.length;n++){const e=seq[n],a=back?e.after:e.before,b=back?e.before:e.after;need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof a==="string"&&typeof b==="string"&&v.slice(e.offset,e.offset+a.length)===a,"exact "+(back?"reverse ":"forward ")+label+"/"+n);v=v.slice(0,e.offset)+b+v.slice(e.offset+a.length);}return v;}
need(proof.complete_source_derivations.length===5,"five full derivation records");
const editCounts=[3,3,1,5,8],ledgerRows=[];
for(let n=0;n<paths.length;n++){
 const p=paths[n],d=proof.complete_source_derivations[n];need(d.path===p&&d.complete_edits.length===editCounts[n],"exact edit census "+p);
 need(edit(before[p],d.complete_edits,false,p)===after[p],"full forward "+p);
 need(edit(after[p],d.complete_edits,true,p)===before[p],"full reverse "+p);
 need(eq(identity(current[p]),d.published_current_before),"actual parent identity "+p);
 ledgerRows.push({path:p,edits:d.complete_edits.length,before:identity(before[p]),after:identity(after[p]),current_before:identity(current[p])});
}
const replacements=[
 ["words[1] in (1, 2, 3) and words[2] in active","words[1] in (1, 2, 3, 4) and words[2] in active"],
 ["words[1] in (5, 6, 26) and words[2] in active","words[1] in (5, 6, 11, 12, 16, 26) and words[2] in active"],
 ["words[1] in (2, 3) and status == 2","words[1] in (2, 3, 4) and status == 2"]
];
let expected=before[paths[0]];
for(const [a,b]of replacements){need(expected.split(a).length===2,"unique exact original reader anchor "+a);expected=expected.replace(a,b);}
need(expected===after[paths[0]],"reader changed only three complete expressions");
need(current[paths[0]].includes("words[1] in (1, 2, 3, 4)")&&current[paths[0]].includes("words[1] in (5, 6, 11, 16, 26)"),"published Div/Sqrt/Square survive candidate integration");
function predicates(text){
 const b=/c\.need\(words\[1\] in \(([0-9, ]+)\) and words\[2\] in active and words\[3\] in active\s+and words\[4:\] == \(0,\) \* 4, "actual source-bound add or mul operands"\)/.exec(text);
 const u=/c\.need\(words\[1\] in \(([0-9, ]+)\) and words\[2\] in active and words\[3:\] == \(0,\) \* 5,\s+"the exact native F32 ReLU, neg or abs command"\)/.exec(text);
 const r=/c\.need\(\(opcode == 57 and status in \(2, 5, 10\)\)\s+or \(opcode == 2 and words\[1\] in \(([0-9, ]+)\) and status == 2\),\s+"only the original backward refusals or the fixed mul shape refusal"\)/.exec(text);
 need(!!b&&!!u&&!!r,"extract all actual full reader expressions without dropping operand/reserved/status checks");
 const nums=s=>s.split(",").map(x=>Number(x.trim()));
 return{binary:nums(b[1]),unary:nums(u[1]),refusal:nums(r[1]),source:[b[0],u[0],r[0]]};
}
const live=predicates(after[paths[0]]),archived=predicates(before[paths[0]]);
need(eq(live.binary,[1,2,3,4])&&eq(live.unary,[5,6,11,12,16,26])&&eq(live.refusal,[2,3,4]),"complete current dispatch literals");
const model=proof.explicit_NON_NATIVE_predicate_model,modelRows=[];
need(model.cases===32&&model.complete_rows.length===32,"all32 NON_NATIVE rows");
for(const r of model.complete_rows){
 const sets=r.archived?archived:live,w=r.words,a=r.active;
 need(w.length===8&&a.length===2&&r.NON_NATIVE===true&&typeof r.expected==="boolean","NON_NATIVE full row "+r.name);
 let got;
 if(r.kind==="binary")got=sets.binary.includes(w[1])&&a.includes(w[2])&&a.includes(w[3])&&w.slice(4).every(x=>x===0);
 else if(r.kind==="unary")got=sets.unary.includes(w[1])&&a.includes(w[2])&&w.slice(3).every(x=>x===0);
 else if(r.kind==="refusal")got=(r.opcode===57&&[2,5,10].includes(r.status))||(r.opcode===2&&sets.refusal.includes(w[1])&&r.status===2);
 else throw Error("unknown NON_NATIVE predicate kind");
 need(got===r.expected&&got===r.actual,"independent actual-source-literal evaluation "+r.name);modelRows.push({...r,independent_actual:got});
}
need(modelRows.filter(r=>r.archived).length===5&&modelRows.filter(r=>r.expected).length===16&&modelRows.filter(r=>!r.expected&&!r.archived).length===11,"16 positive /11 active refusals /five archived counterexamples");
const template=get(input.bindings.control_template),controls=after[paths[1]];
need(current[paths[1]].includes(template)&&controls.includes(template),"complete original real CPython AST controller retained");
need(controls.includes("reader_dispatch_regression = readback_dispatch_regression(c, contract, inputs, exp=True)")&&controls.includes("readback_dispatch_regression=reader_dispatch_regression"),"real existing controls entry consumes Exp88 and saves complete result");
for(const token of ['ast.walk(sessions[0])','ast.get_source_segment(source, expression)','copy.deepcopy(expression)','"eval", dont_inherit=True, optimize=0','dict(__builtins__={}, words=tuple(words), active=active,','type(actual) is bool and actual is expected_value','actual_HIA_executed=False','actual_Torch_executed=False'])need(template.includes(token),"real CPython control SOURCE interface "+token);
const oldLine=JSON.parse(assembled["candidate-lineage"]),newLine=JSON.parse(assembled["new-lineage"]);
const oldRows=oldLine.current3908_integration.complete_file_rebindings,newRows=newLine.current3908_integration.complete_file_rebindings;
need(Object.keys(oldRows).length===21&&eq(Object.keys(oldRows),Object.keys(newRows)),"21 exact lineage members and order");
const lineageRows=[];
for(const [k,r]of Object.entries(oldRows)){
 const n=newRows[k],isReader=r.path===paths[0];need(eq(U.identity(r.complete_parent),r.parent_identity)&&eq(U.identity(r.complete_current),r.current_identity),"original row complete byte identities "+k);
 need(edit(r.complete_parent,r.complete_edits,false,k)===r.complete_current&&edit(r.complete_current,r.complete_edits,true,k)===r.complete_parent,"original whole21 inverse "+k);
 if(isReader){need(n.complete_current===after[paths[0]]&&n.complete_edits.length===r.complete_edits.length+3&&eq(n.complete_edits.slice(0,-3),r.complete_edits),"only reader three appended edits");
 need(edit(n.complete_parent,n.complete_edits,false,k+" new")===n.complete_current&&edit(n.complete_current,n.complete_edits,true,k+" new")===n.complete_parent,"new reader whole historical inverse");}
 else need(eq(r,n),"20 unmodified full lineage rows "+k);
 lineageRows.push({name:k,path:r.path,original_edits:r.complete_edits.length,new_edits:n.complete_edits.length,changed:isReader});
}
const oldOuter={...oldLine,current3908_integration:{...oldLine.current3908_integration,complete_file_rebindings:null}},newOuter={...newLine,current3908_integration:{...newLine.current3908_integration,complete_file_rebindings:null}};
need(eq(oldOuter,newOuter),"every other lineage field unchanged");
const contract=JSON.parse(after[P+"contract.json"]),oldContract=JSON.parse(before[P+"contract.json"]);
const expectedContract=JSON.parse(before[P+"contract.json"]);
for(const path of paths.slice(0,3))expectedContract.production_files[path]=U.identity(after[path]);
expectedContract.source_derivations=U.identity(after[P+"source-derivations.json"]);
expectedContract.getw_provider_source_repair.controls=U.identity(after[T+"getw_source_controls.py"]);
need(pretty(expectedContract)===after[P+"contract.json"],"only five full contract identities changed");
for(const [path,p]of Object.entries(contract.production_files))if(Object.hasOwn(after,path))need(eq(U.identity(after[path]),p),"full active contract consumer "+path);
need(contract.native_execution_enabled===false&&contract.native===null&&contract.exp_extension.native_execution_enabled===false&&contract.exp_extension.current_native===null&&contract.exp_extension.full_frontend_qualified===false,"no actual or numerical promotion");
const maps=raw=>raw.split("\n").map(x=>x.trim()).filter(x=>x.startsWith('pins = {"')).map(x=>JSON.parse(x.slice(7)));
const a=maps(before[W]),b=maps(after[W]);need(a.length===4&&b.length===4,"four complete maps");
let touched=0;for(let n=0;n<a.length;n++){
 const v=JSON.parse(JSON.stringify(a[n]));if(Object.hasOwn(v,paths[0])){touched++;for(const p of [paths[0],paths[1],paths[2],paths[3]])v[p]=U.identity(after[p]);}
 need(eq(v,b[n]),"whole workflow map no unrelated changes "+n);
}
need(touched===2&&after[W].includes('  tensor:\n    needs: source\n    if: "false"\n'),"two full pin maps / native disabled");
const steps=s=>s.split("\n").filter(x=>/^      -(?: |$)/.test(x)).length;
const wf=after[W],at=wf.indexOf("\n  tensor:\n"),so=wf.indexOf("\n  source:\n");
need(steps(wf.slice(so,at))===4&&steps(wf.slice(at))===52,"all4 SOURCE /52 native steps retained");
need(after[".github/workflows/hia-public-autograd-gradient-warning-source.yml"]===before[".github/workflows/hia-public-autograd-gradient-warning-source.yml"]&&steps(after[".github/workflows/hia-public-autograd-gradient-warning-source.yml"].split("\njobs:\n")[1])===3,"three original warning steps preserved");
const api=after[P+"package/heptatorch/tensors.py"],fixtureRaw=after[T+"autograd-fixtures.json"],fixture=JSON.parse(fixtureRaw);
need(fixtureRaw===before[T+"autograd-fixtures.json"]&&fixtureRaw===after["tests/public_tensor_autograd_main3908_reference_v1/fixtures.json"],"whole88 fixture and reference byte equality including signed-zero lexemes");
const methods={};let cls=null;for(const line of api.split("\n")){const c=/^class (\w+)/.exec(line);if(c){cls=c[1];methods[cls]=[];}else if(line&&!/^[ \t#]/.test(line))cls=null;const m=/^    def (\w+)\(/.exec(line);if(m&&cls)methods[cls].push(m[1]);}
need(methods.Tensor.length===37&&methods.Runtime.length===45&&methods.NativeError.length===1,"83 direct methods");
const counts={};for(const c of fixture.cases)for(const x of c.actions)counts[x.op]=(counts[x.op]||0)+1;
need(fixture.cases.length===88&&Object.values(counts).reduce((x,y)=>x+y,0)===1127&&counts.grad===206,"88 complete cases /1127 actions /206 grad");
need(eq(contract.exp_extension.original8_native_refusal_codes,[5,2,5,2,2,10,2,2])&&contract.exp_extension.complete_population.captures===604,"eight original refusal codes /604 captures retained");
const commandPairs={_add:[2,1],_sub:[2,2],_mul:[2,3],_div:[2,4],_relu:[3,5],_neg:[3,6],_sqrt:[3,11],_square:[3,16],_abs:[3,26],_exp:[3,12]};
for(const [name,p]of Object.entries(commandPairs)){const start=api.indexOf("    def "+name+"("),end=api.indexOf("\n    def ",start+1),body=api.slice(start,end<0?api.length:end);need(start>=0&&body.includes("self._exchange_locked([("+p[0]+", "+p[1]+",")&&body.includes("with self._lock:")&&body.includes("self._require_tensor")&&body.includes("result.close()"),"complete original Runtime lock/Owner/cleanup "+name);}
const extension=JSON.parse(assembled["candidate-extension"]),plan=JSON.parse(assembled["candidate-plan"]);
need(eq(U.identity(assembled["candidate-plan"]),extension.complete_new_source_plan_identity)&&eq(extension.source,plan.source),"unchanged full source plan identity");
need(extension.complete_current_selected_rebindings.length===442&&new Set(extension.complete_current_selected_rebindings.map(x=>x.name)).size===442,"442 unique existing current bindings");
need(plan.unit_roster.length===64&&extension.complete_current_unit_bindings.length===64,"64 exact original planned units");
for(let n=0;n<64;n++){const u=extension.complete_current_unit_bindings[n],v=plan.unit_roster[n];need(u.ordinal===n&&u.name===v.name&&eq(u.identity,v.source)&&eq(u.complete_definition_order,v.complete_defined_function_order),"unit whole identity and definitions "+n);}
const names=new Map();plan.unit_roster.forEach((u,n)=>{const local=new Set();u.complete_defined_function_order.forEach(name=>{need(!local.has(name),"unique defined planned symbol within unit "+n+"/"+name);local.add(name);if(!names.has(name))names.set(name,[]);names.get(name).push(n);});});
for(const r of extension.complete_current_selected_rebindings){const u=plan.unit_roster[r.current.unit_ordinal];need(names.get(r.name)?.includes(r.current.unit_ordinal)&&u.name===r.current.unit_name&&extension.complete_current_unit_bindings[r.current.unit_ordinal].path===r.current.module,"exact binding unit ownership "+r.name);if(r.historical===null){const h=extension.complete_additional_helper_bodies.find(x=>x.name===r.name);need(!!h&&r.complete_body_unchanged_from_historical===false&&eq(U.identity(h.body),r.current.identity)&&eq(h.ABI,r.ABI),"newly selected full helper is not falsely historical "+r.name);}else need(r.name==="expf"?!r.complete_body_unchanged_from_historical:r.complete_body_unchanged_from_historical&&eq(r.current.identity,r.historical.identity),"only existing selected expf body changed "+r.name);}
need(extension.native_execution_enabled===false&&extension.numeric_qualified===false&&extension.full_frontend_qualified===false,"unchanged extension source-only status");
need(proof.actual_CPython_executed===false&&proof.actual_native_executed===false&&proof.actual_Torch_executed===false&&proof.actual_log_reads===0&&proof.actual_payload_reads===0&&proof.refs_written===false,"author scope not enlarged");
return{schema:"heptatorch.Exp42-dispatch-successor-independent-peer.v1",status:"PASS_FIXED_FIVE_DELTA_AND_FULL42_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_source_count:96,complete_source_bytes:input.complete_read_plan.reduce((n,p)=>n+p.bytes,0),complete_source_storage:assemblyRows,complete_derivations:ledgerRows,complete_21_lineage_summary:lineageRows,complete_actual_reader_expressions:live.source,complete_NON_NATIVE_controls:modelRows,whole_fixture_identity:U.identity(fixtureRaw),complete_fixture_operations:counts,complete_class_method_names:methods,complete_Runtime_pairs:commandPairs,source_bound_selected_bindings:442,source_units:64,complete_existing_reader_predicates_preserved:true,changed_candidate_files:5,unchanged_candidate_files:37,current_parent:roster.parent_publication,original_actual_run:50660731861,original_failure_preserved:true,original_first_failed_wire_frame:null,native_Torch_CPython_executed:false,actual_payload_reads:0,actual_log_reads:0,decoder_calls:0,START_created:false,refs_written:false,native_qualified:false,full_frontend_qualified:false};
}