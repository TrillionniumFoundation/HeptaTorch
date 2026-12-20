function reviewSqrtProductIntegration(B,U,T,G) {
"use strict";
const checks=[],inverses=[],sourceEvidence=[],metadataDifferences=[],workflowEvidence=[],lineageEvidence=[];
const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok){const e=new Error("sqrt integration peer: "+label);e.complete_review_capture={schema:"heptatorch.sqrt-integration.peer-failure.v1",complete_checks:checks.slice(),complete_inverses:inverses.slice(),complete_source_evidence:sourceEvidence.slice(),complete_metadata_differences:metadataDifferences.slice(),complete_workflow_evidence:workflowEvidence.slice(),complete_lineage_evidence:lineageEvidence.slice()};throw e;}};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const identCache=new Map();
const id=raw=>{need(typeof raw==="string","complete raw text supplied");if(!identCache.has(raw))identCache.set(raw,U.identity(raw));return identCache.get(raw);};
const rawPin=p=>{const raw=B.raw[p.blob_sha];need(typeof raw==="string","complete body for "+p.blob_sha);need(same(id(raw),{bytes:p.bytes,sha256:p.sha256}),"complete content identity "+p.blob_sha);return raw;};
const I=JSON.parse(rawPin(B.pins.author_input)),A=JSON.parse(rawPin(B.pins.author_ready)),P=JSON.parse(rawPin(B.pins.parent_ready)),R=JSON.parse(rawPin(B.pins.production_roster)),C=JSON.parse(rawPin(B.pins.component_peer));
const {N,T:TNS,R:RNS,W,S}=I.paths;
const pathAPI=N+"/package/heptatorch/tensors.py",pathProfile=N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",pathFixture=TNS+"/autograd-fixtures.json",pathLineage=N+"/source-derivations.json";
const before=p=>p===pathLineage?B.whole.parent_lineage:rawPin(I.parent_sources[p]);
const after=p=>p===pathLineage?B.whole.current_lineage:rawPin(I.current_sources[p]);
const obj=(side,p)=>JSON.parse(side==="before"?before(p):after(p));
const apply=(name,oldRaw,newRaw,edits,record)=>{
 need(Array.isArray(edits),"complete ordered edits "+name);let s=oldRaw;const rows=[];
 for(const [ordinal,e]of edits.entries()){
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string","typed exact edit "+name+" "+ordinal);
  need(s.slice(e.offset,e.offset+e.before.length)===e.before,"forward complete span "+name+" "+ordinal);
  s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);
  rows.push({ordinal,label:e.label??null,offset:e.offset,before:id(e.before),after:id(e.after)});
 }
 need(s===newRaw,"whole forward equals final body "+name);
 for(let ordinal=edits.length-1;ordinal>=0;ordinal--){const e=edits[ordinal];need(s.slice(e.offset,e.offset+e.after.length)===e.after,"inverse complete span "+name+" "+ordinal);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);}
 need(s===oldRaw,"whole inverse restores original body "+name);
 for(const e of edits){need(s.slice(e.offset,e.offset+e.before.length)===e.before,"second-forward span "+name);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}
 need(s===newRaw,"second whole forward exact "+name);
 if(record)inverses.push({path:name,parent:id(oldRaw),current:id(newRaw),complete_edit_receipts:rows,complete_forward:true,complete_inverse:true,complete_second_forward:true});
};
const block=(raw,name)=>{
 const start=raw.indexOf("\ndef "+name+"(");need(start>=0,"complete function start "+name);const tail=raw.slice(start+1),m=/\n(?:def |class |if __name__)/g.exec(tail);return tail.slice(0,m?m.index:tail.length).trimEnd();
};
const methods=(raw)=>{
 const found={};const starts=Array.from(raw.matchAll(/^class ([A-Za-z_][A-Za-z0-9_]*)[^\n]*:\n/gm));
 for(const hit of starts){const s=hit.index,e=raw.slice(s+hit[0].length).search(/^(?:class |def |if __name__)/m),end=e<0?raw.length:s+hit[0].length+e,body=raw.slice(s,end),out={},counts={};
  const lines=body.split("\n");for(let n=0;n<lines.length;n++){const m=/^    def ([A-Za-z_][A-Za-z0-9_]*)\(/.exec(lines[n]);if(!m)continue;let j=n+1;while(j<lines.length&&(lines[j].trim()===""||/^        /.test(lines[j])))j++;const ordinal=counts[m[1]]??0;counts[m[1]]=ordinal+1;out[m[1]+":"+ordinal]=lines.slice(n,j).join("\n").trimEnd();}
  found[hit[1]]=out;
 }
 return found;
};
const leafDiff=(x,y,path,out)=>{
 if(Object.is(x,y))return;
 if(x&&y&&typeof x==="object"&&typeof y==="object"&&Array.isArray(x)===Array.isArray(y)){for(const k of new Set([...Object.keys(x),...Object.keys(y)]))leafDiff(x[k],y[k],path.concat(k),out);return;}
 out.push({path,complete_before:x===undefined?{absent:true}:x,complete_after:y===undefined?{absent:true}:y});
};
const pin2=p=>({bytes:p.bytes,sha256:p.sha256});
need(I.source_parent_publication===P.latest_fixed_beforeimage_commit||I.source_parent_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602","real published Square input boundary");
need(A.source_parent_publication===I.source_parent_publication&&I.source_parent_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602","exact Square publication");
need(A.component_publication===I.component_publication&&I.component_publication==="c6dbfbe1766835ad4a71713d53676f4e7d4f3340","published unchanged component");
need(C.status==="PASS_FOCUSED_SOURCE_ONLY_NO_CONFIRMED_COMPONENT_BLOCKER"&&C.scope.actual_native_execution===false&&C.scope.full_consumer_contract_workflow_review===false,"prior component peer is separate SOURCE dependency");
need(Object.keys(I.current_sources).length===29&&R.files.length===29&&same(R.files.map(x=>x.path),I.current_source_order),"all29 production objects in fixed order");
need(same(A.complete_production_afterimage_map,I.current_sources),"author Ready complete production pins");
const newPaths=[N+"/sqrt-extension.json",TNS+"/sqrt_source.py"];
need(same(R.files.filter(x=>x.new_file).map(x=>x.path),newPaths),"only two precise new production paths");
for(const row of R.files){
 need(same(row.after,I.current_sources[row.path]),"production roster full after "+row.path);
 need(!row.path.includes("public_tensor_autograd_frontend_v1/")&&!row.path.includes("public_tensor_autograd_reference_v1/"),"no main3777 production replacement "+row.path);
 const current=after(row.path);need(same(id(current),pin2(row.after)),"full final production identity "+row.path);
 if(row.new_file){need(row.before===null&&!Object.hasOwn(P.complete_production_afterimage_map,row.path),"new path absent in full Square roster "+row.path);}
 else{need(same(row.before,I.parent_sources[row.path])&&same(row.before,P.complete_production_afterimage_map[row.path]),"complete published Square beforeimage "+row.path);need(same(id(before(row.path)),pin2(row.before)),"full before text "+row.path);}
}
for(const role of ["API","profile","fixture"]){
 const path=role==="API"?pathAPI:role==="profile"?pathProfile:pathFixture;
 const subject=C.subject.complete_prospective_production_map.find(x=>x.path===path);
 need(subject&&same(pin2(subject.complete_after),id(after(path)))&&subject.complete_after.blob_sha===I.current_sources[path].blob_sha,"exact already-reviewed component candidate "+role);
}
need(after(RNS+"/fixtures.json")===after(pathFixture),"native and reference entire fixture text identical");
const ledger=JSON.parse(B.whole.ledger);
need(Object.keys(ledger).length===27&&same(Object.keys(ledger),R.files.filter(x=>!x.new_file).map(x=>x.path)),"complete27 changed-file ledger in fixed order");
let editCount=0;
for(const [path,row]of Object.entries(ledger)){
 need(same(row.parent_identity,id(before(path)))&&same(row.current_identity,id(after(path)))&&row.whole_forward_and_inverse===true,"full ledger endpoints "+path);
 apply(path,before(path),after(path),row.complete_edits,true);editCount+=row.complete_edits.length;
}
need(editCount===113,"all113 complete production edits retained");
const api0=before(pathAPI),api1=after(pathAPI),profile0=obj("before",pathProfile),profile1=obj("after",pathProfile),fixture0=obj("before",pathFixture),fixture1=obj("after",pathFixture);
const M0=methods(api0),M1=methods(api1),methodCounts={parent:{},current:{}};
for(const name of ["NativeError","Tensor","Runtime"]){methodCounts.parent[name]=Object.keys(M0[name]).length;methodCounts.current[name]=Object.keys(M1[name]).length;for(const [method,raw]of Object.entries(M0[name]))need(M1[name][method]===raw,"unchanged original direct method "+name+"."+method);}
need(same(methodCounts,{parent:{NativeError:1,Tensor:35,Runtime:43},current:{NativeError:1,Tensor:36,Runtime:44}}),"79 to81 direct class methods; nested pairs excluded");
need(block(api0,"_decode")===block(api1,"_decode")&&block(api1,"_decode").includes("    def pairs("),"complete original decoder and local pairs unchanged");
const actions=fixture1.cases.flatMap(x=>x.actions),newActions=fixture1.cases.slice(72).flatMap(x=>x.actions);
const counts={cases:fixture1.cases.length,actions:actions.length,captures:actions.filter(x=>x.expected!==null&&x.expected!==undefined).length+2,grad:actions.filter(x=>x.op==="grad").length,host_refusals:fixture1.host_rejections.length,native_refusals:actions.filter(x=>Object.hasOwn(x,"native_status")).map(x=>x.native_status)};
need(same(counts,{cases:80,actions:1036,captures:558,grad:191,host_refusals:38,native_refusals:[5,2,5,2,2,10,2,2]}),"full fixture-derived census and eight exact native refusal codes");
need(same(fixture1.cases.slice(0,72),fixture0.cases)&&same(fixture1.host_rejections.slice(0,35),fixture0.host_rejections),"all72 cases and35 host refusals retained");
need(same(fixture1.lifetime,fixture0.lifetime)&&same(fixture1.native_final_audit,fixture0.native_final_audit),"original two lifecycle captures and final native audit retained");
need(newActions.length===91&&newActions.filter(x=>x.expected!=null).length===46&&newActions.filter(x=>x.op==="grad").length===15,"eight-case increment remains91/46/15");
const baseline=JSON.parse(rawPin(B.pins.baseline));
need(baseline.cases.length===8&&same(id(rawPin(B.pins.baseline)),C.subject.original_baseline?pin2(C.subject.original_baseline):null),"complete eight baseline dependency unchanged");


const ext=obj("after",N+"/sqrt-extension.json"),guard=after(TNS+"/sqrt_source.py"),cut=JSON.parse(B.whole.component_source);
need(same(id(B.whole.component_source),pin2(I.extension_parameters.source_cut_pin)),"entire bound component source cut");
need(ext.complete_parent_API===api0&&ext.complete_parent_profile===before(pathProfile)&&ext.complete_current_profile===after(pathProfile)&&ext.complete_parent_fixture===before(pathFixture),"new source guard holds complete exact Square beforeimages");
for(const [role,raw0,raw1,key]of [["API",api0,api1,"API"],["profile",before(pathProfile),after(pathProfile),"profile"],["fixture",before(pathFixture),after(pathFixture),"fixture"]]){
 need(same(ext["parent_"+key+"_identity"],id(raw0))&&same(ext["current_"+key+"_identity"],id(raw1)),"complete extension endpoint "+role);
 apply("extension/"+role,raw0,raw1,ext["complete_"+key+"_edits"],false);
}
need(same(ext.complete_profile_extension,profile1.sqrt_extension)&&same(ext.baseline_fixture_identity,id(rawPin(B.pins.baseline))),"full source-owned profile and baseline join");
need(same(ext.complete_added_case_names,fixture1.cases.slice(72).map(x=>x.name))&&same(ext.complete_added_host_boundaries,fixture1.host_rejections.slice(35)),"complete new case names and host refusals join");
need(same(ext.complete_fixture_counts,{cases:80,actions:1036,captures:558,host_rejections:38,native_refusals:8,new_cases:8,new_actions:91,new_captures:46,grad_actions:191}),"source-extension census exactly derived from full fixture");
for(const key of ["actual_values_normalized","native_executed","Torch_executed","CPython_executed","numeric_qualified","nonfinite_runtime_or_Torch_equivalence_qualified","zero_input_backward_qualified","full_frontend_qualified"])need(ext[key]===false,"extension retains pending boundary "+key);
const H=ext.complete_current_HIA_source;
for(const key of ["source","native_image","Owner","source_population","request","created_kind","complete_selected_functions","complete_explicit_routes","complete_direct_call_edges","complete_branch_evidence","complete_support_module","unexpanded_unchanged_callees","original_builder_limits","original_packing_limits","finite_forward","finite_backward","Saved","original_errors"])
 need(same(H[key],cut[key]),"complete unchanged component HIA field "+key);
need(same(H.original_fixed_plan,pin2(cut.original_fixed_plan))&&same(H.complete_fixed_plan_storage,cut.original_fixed_plan)&&same(H.original_full_source_cut,I.extension_parameters.source_cut_pin),"normalized current source keeps full original plan/cut storage pins");
need(H.complete_module_origins.length===42,"full42 module interfaces in source extension");
for(let n=0;n<42;n++){
 const origin=H.complete_module_origins[n],prior=cut.complete_module_origins[n],copy={...origin};delete copy.complete_selected_definitions;
 need(same(copy,prior),"exact complete component module origin "+n);
 const defs=H.complete_selected_functions.filter(x=>x.module.endsWith("/"+origin.path)).map(x=>x.name);
 need(same(origin.complete_selected_definitions,defs),"exact module selected definitions "+n);
}
need(H.complete_selected_functions.length===279&&H.complete_direct_call_edges.length===343&&H.unexpanded_unchanged_callees.length===402,"body/edge/unexpanded boundary remains explicit");
const literals={};
for(const key of ["expected_extension","expected_routes","expected_branches"]){
 const start=guard.indexOf("    "+key+" = c.decode(r'''"),end=guard.indexOf("'''.encode(\"ascii\"))",start);
 need(start>=0&&end>start,"whole Python literal "+key);
 literals[key]=JSON.parse(guard.slice(start+("    "+key+" = c.decode(r'''").length,end));
}
need(same(literals.expected_extension,profile1.sqrt_extension)&&same(literals.expected_routes,H.complete_explicit_routes)&&same(literals.expected_branches,H.complete_branch_evidence),"whole Python guard constants match all unchanged source evidence");
const expectedMethodMatch=/^    expected_method = ("(?:\\.|[^"\\])*")$/m.exec(guard);
need(expectedMethodMatch!==null&&JSON.parse(expectedMethodMatch[1])===M1.Runtime["_sqrt:0"].replace(/^    /,""),"entire Python source guard binds actual Runtime method");
const guardClauses=[
["source/domain","extension[\"source\"] == abi[\"source\"] == contract[\"source\"]"],
["native","extension[\"native\"] == contract[\"native\"]"],
["Owner","extension[\"Owner\"] == abi[\"Owner\"] == contract[\"Owner\"]"],
["complete parent API","c.identity(parent_api.encode(\"ascii\", \"strict\")) == extension[\"parent_API_identity\"]"],
["entire new API","c.identity(api) == extension[\"current_API_identity\"]"],
["all old methods","and all(after[key] == value for key, value in before.items())"],
["AST ClassDef body census","retained == dict(Tensor=35, Runtime=43, NativeError=1)"],
["separate nested pairs","nested[0].name == \"pairs\""],
["exact native refusals","== [5, 2, 5, 2, 2, 10, 2, 2]"],
["source64","len(plan[\"unit_roster\"]) == len(plan[\"unit_storage_receipts\"]) == 64"],
["strict calls","plan[\"predicted_external_call_sites\"] < 32768"],
["original limits","plan[\"unchanged_original_builder_limits\"] == hia[\"original_builder_limits\"]"],
["module mapping","planned[\"source\"] == pin == {key: storage[key] for key in (\"bytes\", \"sha256\")}"],
["whole body","whole[row[\"offset\"]:row[\"offset\"] + len(body)] == body"],
["typed body","previous.signature(c, row[\"name\"], row[\"body\"]) == row[\"ABI\"]"],
["callee multiplicity","[[name, names.count(name)] for name in sorted(set(names))]"],
["old221","(\"name\", \"module\", \"offset\", \"body\", \"bytes\", \"sha256\", \"ABI\")"],
["Owner full","owner_raw == hia[\"complete_support_module\"].encode(\"ascii\", \"strict\")"],
["no closure inflation","outside == hia[\"unexpanded_unchanged_callees\"]"],
["ordered derivative","hia[\"finite_backward\"] == \"divf(g,mulf(1073741824,rounded_output_word))\""],
["all pending","complete_transitive_closure_reproved=False, native_executed=False"],
["zero-input pending","zero_input_backward_qualified=False"],
["verified beforeimages","return dict(schema=\"heptatorch.public.sqrt-verified-beforeimages.v1\""]
];
for(const [label,span]of guardClauses)need(guard.includes(span),"source guard exact interface: "+label);
sourceEvidence.push({role:"new entire source guard",source:id(guard),extension:id(after(N+"/sqrt-extension.json")),component_source:id(B.whole.component_source),complete_guard_literal_identities:Object.fromEntries(Object.entries(literals).map(([k,v])=>[k,id(JSON.stringify(v))])),interfaces:guardClauses.map(([label,span])=>({label,complete_source_span:span})),module_count:42,body_count:279,direct_edges:343,whole_transitive_closure_claimed:false,component_math_reexecuted:false});
const replaceOne=(s,oldText,newText,label)=>{const at=s.indexOf(oldText);need(at>=0&&s.indexOf(oldText,at+oldText.length)<0,"one independent consumer span "+label);return s.slice(0,at)+newText+s.slice(at+oldText.length);};
const derive=(path,pairs)=>{let s=before(path);for(const [oldText,newText]of pairs)s=replaceOne(s,oldText,newText,path);need(s===after(path),"entire independently reconstructed consumer "+path);sourceEvidence.push({role:"complete consumer",path,before:id(before(path)),after:id(s),independent_edits:pairs.map(([a,b])=>({complete_before:a,complete_after:b})),all_remaining_bytes_unchanged:true});};
const nativeSquare='            elif op == "square":\n                value = objects[action["input"]].square()\n                objects[action["id"]] = value\n                tokens[action["id"]] = value._handle\n';
const nativeSqrt='            elif op == "sqrt":\n                value = objects[action["input"]].sqrt()\n                objects[action["id"]] = value\n                tokens[action["id"]] = value._handle\n';
const oldHost='                host_refusal("square_out_keyword", lambda: x.square(out=x), TypeError, (runtime,))\n';
const newHosts='                host_refusal("closed_sqrt_method", lambda: seed.sqrt(), RuntimeError, (runtime,))\n                host_refusal("sqrt_extra_argument", lambda: x.sqrt(2), TypeError, (runtime,))\n                host_refusal("sqrt_out_keyword", lambda: x.sqrt(out=x), TypeError, (runtime,))\n';
derive(TNS+"/observe.py",[[nativeSquare,nativeSquare+nativeSqrt],[oldHost,oldHost+newHosts]]);
const wireSquare='        elif op == "square":\n            record = cursor.take((3, 16, roles[action["input"]]), label)\n            handle = record["value"]\n            cursor.query(handle, action["expected"], label + "/square-metadata")\n            roles[action["id"]] = tokens[action["id"]] = handle\n            live.add(handle)\n';
const wireSqrt=wireSquare.replace('op == "square"','op == "sqrt"').replace("(3, 16,","(3, 11,").replace('"/square-metadata"','"/sqrt-metadata"');
const hostOld='    for row in host[32:35]:\n        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n               "closed, extra-argument and out-keyword square boundaries send no native request")\n';
const hostNew=hostOld.replace("host[32:35]","host[35:38]").replace("square boundaries","sqrt boundaries");
derive(TNS+"/readback.py",[[wireSquare,wireSquare+wireSqrt],[hostOld,hostOld+hostNew],["len(host) == 35","len(host) == 38"],["len(expected_raw_captures) == 512","len(expected_raw_captures) == 558"],['"all 512 whole observations','"all 558 whole observations'],["actual_complete_math_cases=144, actual_fixture_actions=1890","actual_complete_math_cases=160, actual_fixture_actions=2072"],["actual_native_refusals=16, actual_public_observations=1024","actual_native_refusals=16, actual_public_observations=1116"]]);
const common0=I.parent_sources[RNS+"/common.py"],common1=I.current_sources[RNS+"/common.py"];
derive(RNS+"/common.py",[[id(before(pathFixture)).sha256,id(after(pathFixture)).sha256],['contract["fixture"]["bytes"] == 371425','contract["fixture"]["bytes"] == 402782']]);
const refSquare='            elif op == "square":\n                value = objects[action["input"]].square()\n                objects[action["id"]] = value\n',refSqrt=refSquare.replaceAll("square","sqrt");
derive(RNS+"/reference.py",[[refSquare,refSquare+refSqrt],['len(report["cases"]) == 72','len(report["cases"]) == 80'],['sum(len(row["actions"]) for row in report["cases"]) == 945','sum(len(row["actions"]) for row in report["cases"]) == 1036'],['len(report["captures"]) == 512 and len(exceptions) == 8','len(report["captures"]) == 558 and len(exceptions) == 8'],["complete_cases=72, complete_actions=945, complete_captures=512","complete_cases=80, complete_actions=1036, complete_captures=558"],[common0.sha256,common1.sha256]]);
derive(RNS+"/read.py",[['len(fixture["cases"]) == 72','len(fixture["cases"]) == 80'],['report["complete_captures"] == 512','report["complete_captures"] == 558'],['report["complete_cases"] == 72 and report["complete_actions"] == 945','report["complete_cases"] == 80 and report["complete_actions"] == 1036'],['sum(len(row["actions"]) for row in report["cases"]) == 945','sum(len(row["actions"]) for row in report["cases"]) == 1036'],["captures=captures, cases=72, actions=945","captures=captures, cases=80, actions=1036"],[common0.sha256,common1.sha256]]);
derive(RNS+"/run.py",[[common0.sha256,common1.sha256]]);
derive(TNS+"/qualify.py",[['current["actual_complete_math_cases"] == 144 and current["actual_fixture_actions"] == 1890','current["actual_complete_math_cases"] == 160 and current["actual_fixture_actions"] == 2072'],['current["actual_public_observations"] == 1024 and current["actual_native_refusals"] == 16','current["actual_public_observations"] == 1116 and current["actual_native_refusals"] == 16'],['len(refs) == 512','len(refs) == 558'],['len(captures) == 512 and received["actual_native_refusals"] == 8','len(captures) == 558 and received["actual_native_refusals"] == 8'],["actual_native_observations=1024, actual_reference_observations=512","actual_native_observations=1116, actual_reference_observations=558"],["original_baseline_cases=16, autograd_cases=144, original_reference_predicates=11","original_baseline_cases=16, autograd_cases=160, original_reference_predicates=11"]]);
for(const [file,names]of [[RNS+"/reference.py",["verify_gradient_access","observed_gradient"]],[RNS+"/read.py",["verify_gradient_access","read_gradient_access"]]]){
 for(const name of names){const a=block(before(file),name),b=block(after(file),name);need(a===b,"complete unchanged warning function "+file+" "+name);sourceEvidence.push({role:"unchanged complete warning function",path:file,name,identity:id(a)});}
}
const warningPath=RNS+"/warning_controls.py",warningRaw=rawPin(I.parent_sources[warningPath]);
need(same(id(warningRaw),{bytes:14030,sha256:"a79a4bb4795db8023298ac47e2b95aceef9644002e471722c4cc740215fc4748"})&&!Object.hasOwn(I.current_sources,warningPath),"complete original14030 warning controls unchanged");
const projectionRows=[];
for(const file of ["square_source.py","div_source.py","sub_source.py","abs_source.py","neg_source.py"]){
 const path=TNS+"/"+file,rows=ledger[path].complete_edits,s=after(path);
 need(rows.length===5,"five narrow source-layer additions "+file);
 need(rows[0].after.endsWith("sqrt=None):")&&rows[1].after.includes('sqrt["current_profile_identity"] if sqrt is not None else')&&rows[3].after.includes('sqrt["current_fixture_identity"] if sqrt is not None else'),"actual highest-layer physical pins and explicit argument "+file);
 const apiEdit=rows[2].after,fixtureEdit=rows[4].after,outer=file==="square_source.py"?"extension":"square";
 const exactClauses=['sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"','sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]','c.identity(api) == sqrt["current_API_identity"]','c.identity(current_profile) == sqrt["current_profile_identity"]','c.decode(current_profile) == spec','sqrt["parent_API_identity"] == '+outer+'["current_API_identity"]','sqrt["parent_profile_identity"] == '+outer+'["current_profile_identity"]','api = sqrt["complete_parent_API"].encode("ascii", "strict")','current_profile = sqrt["complete_parent_profile"].encode("ascii", "strict")'];
 for(const clause of exactClauses)need(apiEdit.includes(clause),"complete API/profile projection "+file+" "+clause);
 for(const clause of ['c.identity(fixture_raw) == sqrt["current_fixture_identity"]','sqrt["parent_fixture_identity"] == '+outer+'["current_fixture_identity"]','fixture_raw = sqrt["complete_parent_fixture"].encode("ascii", "strict")','c.identity(fixture_raw) == '+outer+'["current_fixture_identity"]'])need(fixtureEdit.includes(clause),"complete fixture projection "+file+" "+clause);
 if(file!=="square_source.py")need(apiEdit.includes("square is not None"),"required lower verified Square layer "+file);
 need(s.indexOf('    if sqrt is not None:')>=0&&s.indexOf('    if sqrt is not None:')<s.indexOf('c.identity(api) == extension["current_API_identity"]'),"projection precedes the original whole API identity predicate "+file);
 projectionRows.push({path,before:id(before(path)),after:id(s),complete_API_profile_projection:apiEdit,complete_fixture_projection:fixtureEdit,old_full_body_restored_by_exact_inverse:true});
}
const lineagePY=after(TNS+"/source_lineage.py"),oldLineagePY=before(TNS+"/source_lineage.py");
need(ledger[TNS+"/source_lineage.py"].complete_edits.length===2,"lineage adds only optional Sqrt argument and whole projection");
for(const name of ["getw_definition","getw_provider","verify_getw_providers"]){
 const rx=new RegExp("\\ndef "+name+"\\(");if(rx.test(oldLineagePY))need(block(oldLineagePY,name)===block(lineagePY,name),"complete unchanged getw helper "+name);
}
need(lineagePY.includes('sites == 326')&&lineagePY.includes('getw_source_binding')&&lineagePY.includes('sqrt["parent_API_identity"] == square["current_API_identity"]'),"all326 sites and full provider binding behind complete Sqrt projection");
for(const file of ["check.py","getw_source_controls.py"]){
 const p=TNS+"/"+file,s=after(p),names=["sqrt_guard","square_guard","div_guard","sub_guard","abs_guard","neg_guard"];
 const calls=Array.from(s.matchAll(/\b(sqrt_guard|square_guard|div_guard|sub_guard|abs_guard|neg_guard|binder|lineage)\.bind\([\s\S]*?\)/g)).map(m=>({name:m[1],text:m[0],offset:m.index}));
 const primary=calls.filter(x=>names.includes(x.name));
 need(same(primary.map(x=>x.name),names),"full source layer invocation order "+file);
 for(const row of primary.slice(1))need(row.text.includes("sqrt=sqrt"),"explicit verified Sqrt argument "+file+" "+row.name);
 const priorCalls=Array.from(before(p).matchAll(/\b(?:binder|lineage)\.bind\([\s\S]*?\)/g));
 const bindCalls=calls.filter(x=>x.name==="binder"||x.name==="lineage");
 need(bindCalls.length===priorCalls.length&&bindCalls.every(x=>x.text.includes("sqrt=sqrt")),"every original lineage entry explicitly receives Sqrt "+file);
 sourceEvidence.push({role:"complete source-layer call sequence",path:p,calls,complete_before:id(before(p)),complete_after:id(s)});
}
sourceEvidence.push({role:"full historical projections",layers:projectionRows,lineage_source:id(lineagePY),unchanged_getw_source_limit:326});


const copy=x=>JSON.parse(JSON.stringify(x));
const eqFields=(a,b,label)=>{const d=[];leafDiff(a,b,[],d);need(d.length===0,label);return d;};
const oldExtensionFiles={negation_extension:"neg_source.py",absolute_value_extension:"abs_source.py",subtraction_extension:"sub_source.py",division_extension:"div_source.py",square_extension:"square_source.py"};
const updateOldExtensions=value=>{
 for(const [key,file]of Object.entries(oldExtensionFiles)){
  if(value[key]&&value[key].source_checker){
   need(same(value[key].source_checker,pin2(I.parent_sources[TNS+"/"+file])),"exact parent source checker "+key);
   value[key].sqrt_parent_source_checker=copy(value[key].source_checker);
   value[key].source_checker=pin2(I.current_sources[TNS+"/"+file]);
   value[key].sqrt_beforeimage_adapter=true;
  }
 }
};
const sqrtMeta={source_only:true,source_extension:id(after(N+"/sqrt-extension.json")),source_checker:id(guard),...copy(I.complete_sqrt_metadata)};
need(sqrtMeta.additional_cases===8&&sqrtMeta.additional_actions===91&&sqrtMeta.additional_captures===46&&sqrtMeta.additional_grad_actions===15&&sqrtMeta.additional_host_refusals===3&&sqrtMeta.additional_native_shape_refusals===0,"new metadata derives only actual finite fixture increments");
need(same(sqrtMeta.native_command,[3,11])&&sqrtMeta.recorded_graph_kind===11&&sqrtMeta.unchanged_class_methods===79&&sqrtMeta.new_class_methods===81,"exact metadata method totals and request bridge");
eqFields(sqrtMeta.complete_current_methods_by_class,methodCounts.current,"all current class-method fields without depending on object insertion order");
eqFields(sqrtMeta.complete_original_methods_by_class,methodCounts.parent,"all original class-method fields without depending on object insertion order");
need(sqrtMeta.parent_Square_publication===I.source_parent_publication&&sqrtMeta.component_publication===I.component_publication&&same(sqrtMeta.source_component_independent_peer,{status:"PENDING_INDEPENDENT_SOURCE_REVIEW",Ready:null}),"historical pending component-review field preserved; separate completed peer remains separate");
for(const k of ["native_executed","Torch_executed","CPython_executed","numeric_qualified","nonfinite_runtime_or_Torch_equivalence_qualified","zero_input_backward_qualified"])need(sqrtMeta[k]===false,"metadata SOURCE-only "+k);
const cref=RNS+"/source-contract.json",cpkg=N+"/package-contract.json",cmain=N+"/contract.json";
const ref0=obj("before",cref),ref1=obj("after",cref),pkg0=obj("before",cpkg),pkg1=obj("after",cpkg),main0=obj("before",cmain),main1=obj("after",cmain);
const updateExistingPins=map=>{for(const path of Object.keys(map))if(Object.hasOwn(I.current_sources,path))map[path]=pin2(I.current_sources[path]);};
const updateInstalled=map=>{for(const path of Object.keys(map)){const sourcePath=N+"/package/"+path;if(Object.hasOwn(I.current_sources,sourcePath))map[path]=pin2(I.current_sources[sourcePath]);}};
let expected=copy(ref0);updateExistingPins(expected.complete_reference_files);expected.fixture=id(after(pathFixture));expected.finite_population.cases=counts.cases;expected.finite_population.actions=counts.actions;expected.finite_population.captures=counts.captures;expected.finite_population.native_host_only_boundaries=counts.host_refusals;updateOldExtensions(expected);
expected.sqrt_extension={...copy(sqrtMeta),exact_same_fixture:id(after(pathFixture)),same_pinned_Torch_and_original_eleven_predicates:true};
eqFields(expected,ref1,"entire reference contract reconstructed from original pins and fixture census only");
expected=copy(pkg0);updateInstalled(expected.installed_package);expected.planned_captures_per_image=counts.captures;expected.planned_total_cases=counts.cases;expected.planned_total_actions=counts.actions;expected.application_gate_status="PENDING_ORIGINAL72_PLUS_SQRT8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE";updateOldExtensions(expected);expected.sqrt_extension=copy(sqrtMeta);
eqFields(expected,pkg1,"entire package contract retains all original installed/Owner/helper predicates");
expected=copy(main0);updateExistingPins(expected.production_files);for(const path of newPaths)expected.production_files[path]=pin2(I.current_sources[path]);updateInstalled(expected.installed_package);
expected.planned_finite_application.autograd_cases_per_side=counts.cases;expected.planned_finite_application.fixture_actions_per_side=counts.actions;expected.planned_finite_application.public_captures_per_side=counts.captures;expected.planned_finite_application.host_only_rejections_per_side=counts.host_refusals;expected.planned_finite_application.appended_cases_per_side=64;
expected.planned_finite_application.source_scope=replaceOne(expected.planned_finite_application.source_scope,"/square/","/square/sqrt/","source scope adds sqrt only");
expected.autograd_fixture=id(after(pathFixture));expected.reference_contract=id(after(cref));expected.source_derivations=id(B.whole.current_lineage);
expected.planned_reference.complete_cases=counts.cases;expected.planned_reference.complete_actions=counts.actions;expected.planned_reference.complete_captures=counts.captures;expected.planned_reference.reference_contract=id(after(cref));
expected.canonical_publication_scope.created_node_operations.push(11);updateOldExtensions(expected);expected.local_gradient_warning_observation.reference_contract=id(after(cref));
expected.sqrt_extension={...copy(sqrtMeta),exact_Square_parent_reference_contract:id(before(cref)),exact_current_reference_fixture:id(after(pathFixture))};
eqFields(expected,main1,"entire main contract reconstructed; all remaining native, Owner, resource, journal and dtype predicates unchanged");
for(const p of [cref,cpkg,cmain]){
 const d=[];leafDiff(obj("before",p),obj("after",p),[],d);
 metadataDifferences.push({path:p,parent:id(before(p)),current:id(after(p)),complete_field_differences:d,all_remaining_fields_unchanged:true});
}
need(pkg1.installed_files===11&&Object.keys(profile1.helper_sources).length===9,"original eleven installed files and nine helpers");
need(same(H.original_current_ABI,main1.production_files[N+"/current-ABI.json"])&&same(H.source,main1.source)&&same(H.native_image,main1.native)&&same(H.Owner,main1.Owner),"source guard normalized plan/ABI joins entire source-owned main contract");
for(const p of I.current_source_order.filter(p=>![cmain,W,S].includes(p)))need(same(main1.production_files[p],id(after(p))),"entire production body in strict contract "+p);
need(same(ref1.local_gradient_warning_observation,ref0.local_gradient_warning_observation),"entire original reference warning policy unchanged");
need(same(main1.complete_original_dtype_files,main0.complete_original_dtype_files)&&same(main1.unchanged_native_limits,main0.unchanged_native_limits)&&same(main1.unchanged_public_frame_limits,main0.unchanged_public_frame_limits),"complete old dtype and native/resource limits");
const steps=raw=>{
 const lines=raw.split("\n"),starts=[];for(let i=0;i<lines.length;i++)if(lines[i]==="    steps:")starts.push(i);need(starts.length===1,"exact single workflow steps block");
 let end=starts[0]+1;while(end<lines.length&&(!lines[end].trim()||!/^\S|^ {1,4}\S/.test(lines[end])))end++;
 const blockLines=lines.slice(starts[0]+1,end),items=[];
 for(let i=0;i<blockLines.length;i++){if(!/^      -(?:\s|$)/.test(blockLines[i]))continue;const start=i;let j=i+1;while(j<blockLines.length&&!/^      -(?:\s|$)/.test(blockLines[j]))j++;
 const body=blockLines.slice(start,j).join("\n"),match=/^(?:      - name:|        name:)\s*(.*)$/m.exec(body);need(!!match,"every real workflow step has complete name");
 let name=match[1];if(name.startsWith('"'))name=JSON.parse(name);items.push({ordinal:items.length,name,complete_body:body});i=j-1;
 }
 return items;
};
const workflowPairs=[];
for(const [path,variable,total]of [[W,"pins",52],[S,"variants",3]]){
 const edits=ledger[path].complete_edits;need(edits.length===1,"one complete workflow pin-map edit "+path);
 const e=edits[0],prefix="          "+variable+" = ";need(e.before.startsWith(prefix)&&e.after.startsWith(prefix)&&!e.before.includes("\n")&&!e.after.includes("\n"),"whole workflow dictionary only "+path);
 const oldMap=JSON.parse(e.before.slice(prefix.length)),newMap=JSON.parse(e.after.slice(prefix.length));let expectedMap;
 if(path===W){
  expectedMap=copy(oldMap);updateExistingPins(expectedMap);for(const p of newPaths)expectedMap[p]=pin2(I.current_sources[p]);
  eqFields(expectedMap,newMap,"all main workflow current production pins with unchanged external maps");
  for(const p of I.current_source_order.filter(p=>![W,S].includes(p)))need(same(newMap[p],id(after(p))),"main workflow complete exact final pin "+p);
 }else{
  expectedMap=copy(oldMap);updateExistingPins(expectedMap.main3908.pins);eqFields(expectedMap,newMap,"warning workflow changes only current3908 source pins");
  need(same(oldMap.main3777,newMap.main3777),"entire main3777 warning branch unchanged");
  need(same(newMap.main3908.pins[warningPath],id(warningRaw)),"complete unchanged warning-control pin in short workflow");
 }
 const normalizedBefore=before(path).replace(e.before,"          "+variable+" = <COMPLETE_PIN_MAP>");
 const normalizedAfter=after(path).replace(e.after,"          "+variable+" = <COMPLETE_PIN_MAP>");
 need(normalizedBefore===normalizedAfter,"all workflow execution/step/order/archive/resource bytes outside pins unchanged "+path);
 const sb=steps(before(path)),sa=steps(after(path)),sn=steps(normalizedAfter);
 need(sb.length===total&&sa.length===total&&same(sb.map(x=>x.name),sa.map(x=>x.name)),"all real ordered workflow steps "+path+" "+total);
 workflowPairs.push({path,total_steps:total,complete_old_pin_map:oldMap,complete_current_pin_map:newMap,complete_step_order:sa.map(x=>x.name),complete_step_body_identities:sn.map(x=>({ordinal:x.ordinal,name:x.name,identity:id(x.complete_body)})),all_non_pin_text:id(normalizedAfter),old_source:id(before(path)),new_source:id(after(path)),only_complete_pin_map_changed:true});
}
workflowEvidence.push(...workflowPairs);
const LC=JSON.parse(B.whole.current_lineage),LP=JSON.parse(B.whole.parent_lineage),historical=JSON.parse(LC.complete_parent_source_derivations);
need(LC.complete_parent_source_derivations===LP.complete_parent_source_derivations&&same(LC.parent_source_derivations_identity,LP.parent_source_derivations_identity),"entire original3777 history and source identity unchanged");
need(same(id(LC.complete_parent_source_derivations),LC.parent_source_derivations_identity),"whole historical source history identity");
need(Object.keys(historical.complete_file_derivations).length===21,"all21 original file derivations");
const historicalRows=[];
for(const [path,row]of Object.entries(historical.complete_file_derivations)){
 need(same(id(row.complete_parent),row.parent_identity)&&same(id(row.complete_current),row.current_identity)&&row.whole_inverse_equal===true,"complete original historical source endpoints "+path);
 apply("historical21/"+path,row.complete_parent,row.complete_current,row.complete_edits,false);
 historicalRows.push({path,parent:row.parent_identity,current:row.current_identity,edits:row.complete_edits.length,all_forward_inverse:true});
}
need(historical.complete_journal_composition.original_Session_unchanged===true&&historical.complete_journal_composition.original_HIA_and_Owner_unchanged===true,"complete journal retains original Session/HIA/Owner boundary");
const RB=LP.current3908_integration.complete_file_rebindings,RC=LC.current3908_integration.complete_file_rebindings;
need(Object.keys(RC).length===21&&same(Object.keys(RC),Object.keys(RB)),"all21 current3908 source rebindings in original order");
const rebindingRows=[];let changedRows=0;
for(const [path,row]of Object.entries(RC)){
 const old=RB[path],historicalRow=historical.complete_file_derivations[path];
 need(row.path===old.path&&row.complete_parent===old.complete_parent&&row.complete_parent===historicalRow.complete_current&&same(row.parent_identity,old.parent_identity),"exact original3777 parent for current source row "+path);
 need(same(id(row.complete_parent),row.parent_identity)&&same(id(row.complete_current),row.current_identity)&&row.whole_inverse_equal===true,"complete current rebinding endpoints "+path);
 need(same(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits),"all original rebinding edits retained "+path);
 apply("current21/"+path,row.complete_parent,row.complete_current,row.complete_edits,false);
 if(row.complete_current!==old.complete_current){changedRows++;need(Object.hasOwn(I.current_sources,row.path)&&row.complete_current===after(row.path),"changed rebinding equals whole actual final body "+row.path);}
 else need(same(row,old),"unchanged row full metadata and body "+path);
 need(same(main1.production_files[row.path],row.current_identity),"whole current rebinding joins production contract "+row.path);
 rebindingRows.push({historical_path:path,current_path:row.path,parent:row.parent_identity,current:row.current_identity,parent_edits:old.complete_edits.length,current_edits:row.complete_edits.length,changed:row.complete_current!==old.complete_current,complete_inverse:true});
}
need(changedRows===12,"exact twelve changed and nine unchanged current3908 source rows");
const restOld={...LP.current3908_integration},restNew={...LC.current3908_integration};delete restOld.complete_file_rebindings;delete restNew.complete_file_rebindings;
eqFields(restOld,restNew,"complete core ABI, legacy matmul rebinding and original input lineage untouched");
const expectedLineage=copy(LP);expectedLineage.current3908_integration.complete_file_rebindings=RC;updateOldExtensions(expectedLineage);
expectedLineage.sqrt_extension={...copy(sqrtMeta),exact_Square_parent_lineage:id(B.whole.parent_lineage),explicit_verified_beforeimages:true,changed_current_history_rows:12,complete_original_gradient_warning_policy_preserved:true,unchanged_warning_control_file:id(warningRaw)};
eqFields(expectedLineage,LC,"entire final lineage permits only twelve rows, five source-checker pins and explicit new Sqrt layer");
lineageEvidence.push({whole_parent:id(B.whole.parent_lineage),whole_current:id(B.whole.current_lineage),complete_original_history:id(LC.complete_parent_source_derivations),complete_journal_identity:id(JSON.stringify(historical.complete_journal_composition)),original21:historicalRows,current21:rebindingRows,complete_original_history_retained:true,complete_original_journal_retained:true,changed_current_rows:12,unchanged_current_rows:9,large_aggregates_read_only_via_manifest_parts:true});
for(const path of [N+"/README.md",N+"/INTEGRATION.md"]){
 const raw=after(path);need(raw.includes("sqrt")&&raw.includes("80")&&raw.includes("558"),"complete documentation current finite scope "+path);sourceEvidence.push({role:"complete documentation",path,identity:id(raw),whole_diff_in_original_ledger:true});
}
const result={schema:"heptatorch.public.tensor-main3908.sqrt-integration.independent-source-peer.v1",
status:"PASS_COMPLETE_SOURCE_INTEGRATION_NO_CONFIRMED_BLOCKER",
subject:{author_Ready:B.pins.author_ready,author_input:B.pins.author_input,production_roster:B.pins.production_roster,real_source_parent:I.source_parent_publication,component_publication:I.component_publication,component_peer:B.pins.component_peer,complete_current_sources:I.current_sources,complete_before_sources:I.parent_sources,production_order:I.current_source_order},
scope:{complete_production_files:29,old_files:27,new_files:2,complete_production_edits:113,full_consumer_contract_source_lineage_workflow_review:true,component_mathematical_suite_repeated:false,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,actual_payload_or_logs_read:false,START_created:false,refs_written:false,nonfinite_runtime_or_Torch_equivalence_qualified:false,zero_input_backward_qualified:false,overall_product_qualified:false},
population:{...counts,cases_preserved:72,baseline_cases:8,new_cases:8,new_actions:91,new_captures:46,new_grad:15,captures_split:{case_captures:556,lifecycle_captures:2},methods:methodCounts,main_workflow_total_steps:52,warning_workflow_total_steps:3},
complete_checks:checks,complete_edit_inverses:inverses,complete_source_evidence:sourceEvidence,complete_metadata_differences:metadataDifferences,complete_workflow_evidence:workflowEvidence,complete_lineage_evidence:lineageEvidence,
preserved_author_histories:I.history,author_pending_peer_fields_unchanged:true,independent_source_check_count:checks.length,
confirmed_findings:[],qualification:"SOURCE ONLY. Real compiler, native, Torch, resource and whole-product qualification remain pending."};
return result;
}
