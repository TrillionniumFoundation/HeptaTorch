function reviewWide840NumericPeer(readyRaw,files){
"use strict";
const ready=JSON.parse(readyRaw),U=new Function(ready.complete_utilities.identity.raw)();
const checks=[];function need(ok,name,detail=null){if(!ok)throw Error("wide840 numeric peer: "+name);checks.push({name,status:"PASS",detail});}
need(U.identity(readyRaw).bytes===28346&&U.identity(readyRaw).sha256==="c80900861ef58a7c7f292218c94695de4cdf00e53d9e4236b04f248d02d96320","complete exact reviewed Ready");
const names=["json-types.js","public-trace.js","case-review.js","context-core.js","image-review.js","application-review.js","review-stored.js","fixed-inputs.json","complete-original-source-input.json"];
const reads=[];
for(const name of names){const p=ready.complete_files.find(r=>r.path.endsWith("/"+name));need(p&&typeof files[name]==="string","complete source present "+name);const i=U.identity(files[name]);need(i.bytes===p.bytes&&i.sha256===p.sha256,"whole source identity "+name);reads.push({name,...p});}
const original=JSON.parse(files["complete-original-source-input.json"]),fixed=JSON.parse(files["fixed-inputs.json"]);
const P=new Function(files["json-types.js"]+"\nreturn createWide840JsonTypes;")()(U);
const T=new Function(files["public-trace.js"]+"\nreturn createWide840PublicTrace;")()(U,P);
for(const group of ["complete_application_sources","complete_native_sources","complete_original_baseline_sources"]){
 for(const [name,row]of Object.entries(original[group]))need(T.eq(U.identity(row.raw),row.identity),"whole embedded original source "+group+"/"+name);
}
const app=original.complete_application_sources,C=P.parse(original.complete_application_contract).value;
need(T.eq(T.FIELDS,C.public_fields),"same complete ordered12 public fields");
need(T.eq(T.FULL.slice().sort(),C.archived_reference_fields.slice().sort()),"same complete14 archived fields");
need(C.comparison.f32_tolerance===0&&C.comparison.f64_tolerance===0&&C.comparison.signed_zero_exact===true,"unchanged zero-tolerance signed-zero contract");
const py66=app["public48/reader.py"].raw,py65=app["wide8/reader.py"].raw;
need(py66.replace('b"HTOPT066"','b"HTOPT065"')===py65&&py66.split('b"HTOPT066"').length===2,"entire original readers differ only by fixed protocol");
need(app["public48/native.py"].raw===app["wide8/native.py"].raw,"both original public observers byte-identical");
const walk=raw=>{const a=raw.indexOf(" def walk(actual,expected,path):"),b=raw.indexOf(" keys=(",a);need(a>=0&&b>a,"complete original exact comparator walk");return raw.slice(a,b);};
need(walk(app["public48/compare_component.py"].raw)===walk(app["wide8/compare_component.py"].raw),"entire original exact comparator bodies equal");
need(walk(app["public48/compare_component.py"].raw).includes("if type(actual[key]) is not type(expected[key]) or actual[key]!=expected[key]:"),"original per-field Python type-and-value equality");
const census=[];
for(const profile of ["public48","wide8"]){const raw=app[profile+"/cases.json"].raw,plan=P.parse(raw,profile+" complete source fixture").value;
 const rows=plan.cases.map((c,index)=>({index,name:c.name,...T.planCensus(c)}));
 const sum={cases:rows.length,cycles:plan.cases.reduce((n,c)=>n+c.cycles.length,0),snapshots:rows.reduce((n,c)=>n+c.snapshots,0),fields:rows.reduce((n,c)=>n+12*c.snapshots,0),frames:rows.reduce((n,c)=>n+c.frames,0)};
 const expected=C.profiles[profile];need(sum.cases===expected.case_count&&sum.cycles===expected.cycle_count&&sum.snapshots===expected.snapshot_count&&sum.frames===expected.frame_count,"every declared fixture census "+profile);
 census.push({profile,complete_fixture:U.identity(raw),census:sum,complete_case_censuses:rows});
}
const total={};for(const key of ["cases","cycles","snapshots","fields","frames"])total[key]=2*census.reduce((n,p)=>n+p.census[key],0);
need(T.eq(total,fixed.expected_current_population)&&T.eq(total,C.expected_populations.both_images),"all56 plans repeated on both original images give exact112 population");
const ulp=app["boundaries/four-platform-ULP-differences.json"].raw;
need(T.eq(U.identity(ulp),C.historical_four_ULP_differences)&&P.parse(ulp).value.length===4,"four complete original ULP records retained verbatim");
const trace=files["public-trace.js"],runner=files["review-stored.js"],cases=files["case-review.js"],ctx=files["context-core.js"],appr=files["application-review.js"],image=files["image-review.js"];
const assertions=[
["exact original seven leaves",cases.includes('["frames.json","report.json","requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json"]')],
["whole request response EOF",trace.includes('at===requests.length&&bt===responses.length')],
["whole ledger binds PID order request response hashes",trace.includes('record.pid===pid')&&trace.includes('record.request,U.identity(requests.subarray(rs,at))')&&trace.includes('record.response,U.identity(responses.subarray(ss,bt))')],
["every snapshot binds actual saved handle",trace.includes('same Tensor complete logical read')&&trace.includes('all reported Tensor fields reconstructed from exact handle')],
["literal complete first snapshot bytes",trace.includes('first literal snapshot preserves every input byte')],
["state handle and incarnation preserved",trace.includes('stable state handle/incarnation')&&trace.includes('all four state generation/publication pairs')],
["ordinary optimizer close and retained state snapshots",trace.includes('ordinary optimizer close')&&trace.includes('this.position="held_states_after_optimizer_release"')],
["all held handle releases and final audit",trace.includes('for(const t of this.owned.slice().reverse())this.drop(t);this.one([53],1)')],
["no public12 numerical tolerance",trace.includes('comparison:{f32_tolerance:0,f64_tolerance:0,signed_zero_exact:true')],
["complete reference14 preserved but not qualified",trace.includes('complete_archived_reference14:b')&&trace.includes('native_is_view_and_storage_hex_compared:false')],
["each exact840 original once",runner.includes('!seen.has(f.ordinal)')&&runner.includes('state.files===840&&seen.size===840&&state.original_bytes===112578843&&state.cases===112')],
["global success requires no semantic errors or failed case",runner.includes('const pass=errors.length===0')&&runner.includes('totals.failed_cases===0&&totals.difference_count===0')],
["whole case aggregate raw reconstruction checked",runner.includes('I.originalJSON(native.rows[index],2,files["report.json"].receipt.identity)')],
["source Owner native pins bound",image.includes('same(root.source,C.source')&&image.includes('same(root.Owner_source,C.Owner_source')&&image.includes('same(image.identity,fixed.native_image')],
["full original seven-phase process predicates",ctx.includes('r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true')&&ctx.includes('r.forced_cleanup===false')&&ctx.includes('!own(r,"execution_error")')],
["resource wrapper retains all original BAD fields",appr.includes('["timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"]')],
["all11 phase terminals cross-bind whole master and stream",appr.includes('v.phases.length===11')&&appr.includes('same(terminal,row.terminal')&&appr.includes('K.local(K.A+"/processes/"+row.label+"/runner.stdout")')],
["private Owner resource and ELF remain outside received scope",runner.includes('private_Owner_memory_bytes_received:false')&&runner.includes('actual_ELF_binary_bytes_or_relocations_recomputed:false')&&runner.includes('original_resource_sampler_body_received:false')],
["original finalization failure retained",runner.includes('original_window2_finalization_failure_preserved:true')&&fixed.original_window2_finalization_failure_preserved===true]
];
for(const [name,ok]of assertions)need(ok,name);
const controls=[];
function tensor(hex,dtype=0){const width=dtype?8:4;return{dtype,element_size:width,shape:[1],strides:[1],numel:1,storage_bytes:width,storage_offset:0,version:0,requires_grad:false,is_leaf:true,retains_grad:false,logical_hex:hex};}
function caseRow(t){return{name:"finite-source-review-control",spec:{number:1.0},initial:{parameter:t},cycles:[],held_gradients:[],held_states_after_optimizer_release:{},snapshots:1,default_dtype_trace:[0]};}
function compare(a,b){const n=caseRow(a),r=caseRow({...b,is_view:false,storage_hex:b.logical_hex});return T.comparePublic(P.parse(JSON.stringify(n)).value,P.parse(JSON.stringify(r)).value,n.name);}
const numeric=[
["f32_exact",tensor("0000803f"),tensor("0000803f"),0],
["f32_one_ulp",tensor("0000803f"),tensor("0100803f"),1],
["f32_signed_zero",tensor("00000000"),tensor("00000080"),1],
["f64_exact",tensor("000000000000f03f",4),tensor("000000000000f03f",4),0],
["f64_one_ulp",tensor("000000000000f03f",4),tensor("010000000000f03f",4),1],
["f64_signed_zero",tensor("0000000000000000",4),tensor("0000000000000080",4),1]];
for(const [name,a,b,want]of numeric){const r=compare(a,b);need(r.difference_count===want&&r.snapshots===1&&r.fields===12&&r.original14_qualified===false,"finite synthetic control "+name);controls.push({name,status:"PASS",complete_result:r});}
const typeCases=[
["int_float",'{"x":1}','{"x":1.0}',false],
["bool_int",'{"x":false}','{"x":0}',false],
["adjacent_large_u64",'{"x":18446744073709551615}','{"x":18446744073709551614}',false],
["Python_list_numeric_equality",'{"x":[1]}','{"x":[1.0]}',true]];
for(const[name,ar,br,want]of typeCases){const a=P.parse(ar).value,b=P.parse(br).value;need(P.pythonEqual(a.x,b.x,a,"x",b,"x")===want,"finite synthetic control "+name);controls.push({name,status:"PASS",original_left_json:ar,original_right_json:br,expected_equal:want});}
let refused=false;try{P.parse('{"x":1,"x":2}');}catch{refused=true;}need(refused,"finite duplicate-key refusal");controls.push({name:"duplicate_key",status:"PASS"});
refused=false;try{compare(tensor("0000807f"),tensor("0000807f"));}catch{refused=true;}need(refused,"finite nonfinite-word refusal");controls.push({name:"nonfinite_f32",status:"PASS"});
return {schema:"heptatorch.main3870.original840.independent-numeric-public-source-peer.v1",status:"PASS_FINITE_NUMERIC_AND_PUBLIC_LIFECYCLE_SOURCE_REVIEW_ONLY",reviewed_ready:U.identity(readyRaw),complete_source_reads:reads,complete_source_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),checks,check_count:checks.length,complete_fixture_censuses:census,both_image_census:total,complete_finite_source_controls:controls,manual_function_review:{original_public_readers:["decode_saved_frames","literal_description","literal_factory_frame","scalar_option_words","group_payload","optimizer_create_frame","group_inventory_response","state_inventory_response","tensor_frames","plan_census","SavedAdamDefaultReader.__init__","take","one","keep","drop","factory","snapshot","default_dtype","set_default","members","gradient","inventory","phase","run"],original_comparator:"complete nested walk from both original compare_component.py files",context_comparison:"original check_receipt predicates, nested resource BAD list, whole phase argv/source/Owner/native identity and aggregate joins",finding:"No material mismatch found within the fixed recorded112-case public12 semantic scope."},review_scope:{source_only:true,synthetic_controls_only:true,archived_python_executed:false,stored_original_file_reads:0,stored_original_decoder_calls:0,native_executions:0,Torch_executions:0,source_or_branch_mutations:0,whole_original_runtime_qualification:false,private_Owner_memory_received:false,resource_sampler_bodies_received:false,ELF_bytes_received:false},limitations:["The actual840 original files and their numerical outcomes have not been read by this peer.","Source review does not replace the required single complete stored-file semantic pass.","Private Owner memory, raw resource sampler bodies and binary ELF relocation analysis remain outside this selected original population.","The durable executor/storage boundary is owned by the separate source replay and root review; it was not independently executed here."],recommendation:"No source blocker found for Root-authorized single complete stored-file semantic review; require its actual full result before changing numerical qualification."};
}
