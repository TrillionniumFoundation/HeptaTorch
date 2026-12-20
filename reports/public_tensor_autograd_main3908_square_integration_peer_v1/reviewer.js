async function reviewSquare28IntegrationIndependent(input,bank){
"use strict";
const checks=[],evidence={};
function need(v,label){if(!v)throw Error("Square28 independent SOURCE: "+label);checks.push(label);}
const get=p=>{need(p&&typeof bank[p.blob_sha]==="string","whole fixed source "+(p&&p.blob_sha));return bank[p.blob_sha];};
const U=new Function(get(input.identity))(),Tutf=new Function(get(input.utf8)+";return createStrictUtf8();")(),G=new Function("return ("+get(input.git)+");")()(Tutf),git=s=>G.gitBlob(Tutf.encode(s));
const id=s=>U.identity(s),pinEqual=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
const eq=(a,b)=>canon(a)===canon(b);
for(const p of input.complete_sources){const s=get(p),d=id(s);need(d.bytes===p.bytes&&d.sha256===p.sha256&&git(s)===p.blob_sha,"complete source bytes/SHA/Git "+p.blob_sha);}
const x=JSON.parse(get(input.fixed_input)),{N,T,R,W,S}=x.paths,roster=JSON.parse(get(input.production_roster)),author=JSON.parse(get(input.author_ready));
need(x.source_parent_publication==="1352eeebb347f6c07702da5f58e6b6779ceb57b9"&&x.component_publication==="a5277c425740af1b66712a4816ec4bc76693f4e3","real fixed Div and component publications");
need(eq(author.complete_fixed_input,input.fixed_input)&&pinEqual(author.production_roster,input.production_roster),"final author snapshot is fixed independent input and roster");
need(Object.keys(x.current_sources).length===28&&roster.length===28&&new Set(roster.map(p=>p.path)).size===28,"exact28 unique production paths");
for(const p of roster)need(pinEqual(p,x.current_sources[p.path]),"roster matches entire afterimage "+p.path);
const B={},A={};
for(const [p,pin]of Object.entries(x.parent_sources))B[p]=get(pin);
for(const [p,pin]of Object.entries(x.current_sources))A[p]=get(pin);
const newPaths=Object.keys(A).filter(p=>!(p in B));
need(eq(newPaths,[N+"/square-extension.json",T+"/square_source.py"]),"only two new source files");
const lineageParent=JSON.parse(B[N+"/source-derivations.json"]),lineage=JSON.parse(A[N+"/source-derivations.json"]);
const ledger=JSON.parse(get(input.assembled.ledger));
need(Object.keys(ledger).length===26&&Object.values(ledger).reduce((n,r)=>n+r.complete_edits.length,0)===105,"exact26 changed existing files and105 edits");
const editRows=[];
for(const [p,row]of Object.entries(ledger)){
 need(p in B&&p in A&&eq(row.parent_identity,id(B[p]))&&eq(row.current_identity,id(A[p])),"whole edit endpoints "+p);
 let f=B[p],n=0;
 for(const e of row.complete_edits){
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&f.slice(e.offset,e.offset+e.before.length)===e.before,"forward literal "+p+" #"+n);
  if(e.before_whole)need(eq(e.before_whole,id(f)),"forward before whole identity "+p+" #"+n);
  f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);
  if(e.after_whole)need(eq(e.after_whole,id(f)),"forward after whole identity "+p+" #"+n);
  n++;
 }
 need(f===A[p],"complete forward result "+p);
 let r=A[p];for(let i=row.complete_edits.length-1;i>=0;i--){const e=row.complete_edits[i];need(r.slice(e.offset,e.offset+e.after.length)===e.after,"reverse literal "+p+" #"+i);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
 need(r===B[p],"whole original source restored "+p);
 editRows.push({path:p,before:row.parent_identity,after:row.current_identity,edits:n,whole_forward:true,whole_reverse:true});
}
evidence.complete_edit_endpoints=editRows;
const ext=JSON.parse(A[N+"/square-extension.json"]),div=JSON.parse(B[N+"/div-extension.json"]),fixture=JSON.parse(A[T+"/autograd-fixtures.json"]),oldFixture=JSON.parse(B[T+"/autograd-fixtures.json"]),profile=JSON.parse(A[N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
need(A[T+"/autograd-fixtures.json"]===A[R+"/fixtures.json"],"same complete native/reference fixture bytes");
for(const [name,path]of [["API",N+"/package/heptatorch/tensors.py"],["profile",N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],["fixture",T+"/autograd-fixtures.json"]]){
 need(ext["complete_parent_"+name]===B[path]&&eq(ext["parent_"+name+"_identity"],id(B[path]))&&eq(ext["current_"+name+"_identity"],id(A[path])),"whole Square before/current "+name);
 need(eq(ext["parent_"+name+"_identity"],div["current_"+name+"_identity"]),"Square exact projected parent equals Div current "+name);
}
need(ext.complete_current_profile===A[N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],"complete profile stored verbatim");
need(eq(ext.domain.request,[3,16])&&ext.domain.created_graph_kind===51&&eq(ext.domain.public_methods,["square"])&&eq(ext.domain.ranks,[0,1,2,3,4])&&ext.domain.dtype==="F32","one exact unary Square request and fixed domain");
for(const k of ["square_output_becomes_matmul_operand","square_output_becomes_retain_grad_target","Python_numerical_or_gradient_fallback"])need(ext.domain[k]===false,"unchanged scope "+k);
for(const k of ["actual_values_normalized","native_executed","Torch_executed","CPython_executed","numeric_qualified","nonfinite_runtime_or_Torch_equivalence_qualified","full_frontend_qualified"])need(ext[k]===false,"SOURCE extension false "+k);
function topArrayItems(raw,key){
 const at=raw.indexOf('  "'+key+'": [');need(at>=0&&raw.indexOf('  "'+key+'": [',at+1)<0,"one complete lexical array "+key);
 let i=raw.indexOf("[",at)+1;const out=[];
 const skip=()=>{while(/\s/.test(raw[i]||"")&&i<raw.length)i++;};
 skip();while(raw[i]!=="]"){
  const start=i;let level=0,quoted=false,escaped=false;
  for(;i<raw.length;i++){const c=raw[i];if(quoted){if(escaped)escaped=false;else if(c==="\\")escaped=true;else if(c==='"')quoted=false;continue;}
   if(c==='"'){quoted=true;continue;}if(c==="{"||c==="[")level++;else if(c==="}"||c==="]"){if(level===0)break;level--;}
   if(level===0&&(c===","||c==="]"))break;
  }
  out.push(raw.slice(start,i).trim());skip();if(raw[i]===","){i++;skip();}else need(raw[i]==="]","complete lexical array separator "+key);
 }
 return out;
}
const casesLex=topArrayItems(A[T+"/autograd-fixtures.json"],"cases"),oldCasesLex=topArrayItems(B[T+"/autograd-fixtures.json"],"cases"),hostLex=topArrayItems(A[T+"/autograd-fixtures.json"],"host_rejections"),oldHostLex=topArrayItems(B[T+"/autograd-fixtures.json"],"host_rejections");
need(casesLex.length===72&&oldCasesLex.length===64&&hostLex.length===35&&oldHostLex.length===32,"entire fixture lexical populations");
for(let i=0;i<64;i++)need(casesLex[i]===oldCasesLex[i],"original case lexical bytes including signed zero "+i);
for(let i=0;i<32;i++)need(hostLex[i]===oldHostLex[i],"original host boundary lexical bytes "+i);
for(const k of Object.keys(oldFixture).filter(k=>!["cases","host_rejections"].includes(k)))need(eq(fixture[k],oldFixture[k]),"entire old fixture field "+k);
const actions=fixture.cases.flatMap(c=>c.actions),added=fixture.cases.slice(64).flatMap(c=>c.actions),refusals=actions.filter(a=>"native_status"in a).map(a=>a.native_status);
const counts={cases:fixture.cases.length,actions:actions.length,captures:actions.filter(a=>a.expected!=null).length+2,grad_actions:actions.filter(a=>a.op==="grad").length,host_refusals:fixture.host_rejections.length,native_refusals:refusals.length};
need(eq(counts,{cases:72,actions:945,captures:512,grad_actions:176,host_refusals:35,native_refusals:8}),"independently derived72/945/512/176/35/8 census");
need(added.length===86&&added.filter(a=>a.expected!=null).length===44&&added.filter(a=>a.op==="grad").length===13,"independently derived86/44/13 additions");
need(eq(refusals,[5,2,5,2,2,10,2,2])&&!added.some(a=>"native_status"in a),"all eight exact original refusal statuses and no new native refusal");
const squareActions=added.filter(a=>a.op==="square");
need(squareActions.length===10&&squareActions.every(a=>eq(Object.keys(a).sort(),["expected","id","input","op"])),"ten exact method-only new actions");
need(eq(fixture.host_rejections.slice(32),[{name:"closed_square_method",type:"RuntimeError"},{name:"square_extra_argument",type:"TypeError"},{name:"square_out_keyword",type:"TypeError"}]),"exact three host refusal names and classes");
need(eq(ext.complete_added_host_boundaries,fixture.host_rejections.slice(32))&&eq(ext.complete_added_case_names,fixture.cases.slice(64).map(c=>c.name)),"complete extension fixture order joined");
evidence.fixture_census=counts;evidence.added_actions=squareActions;evidence.native_refusal_sequence=refusals;
function topFunction(src,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(src);if(!m)return null;const tail=src.slice(m.index),next=/\n(?:def |class )/.exec(tail);return tail.slice(0,next?next.index:tail.length).trimEnd();}
function classMethods(src,name){const m=new RegExp("^class "+name+"\\b[^\\n]*:\\n","m").exec(src);need(!!m,"whole source class "+name);const rest=src.slice(m.index+m[0].length),end=/^(?:class |def )/m.exec(rest),body=rest.slice(0,end?end.index:rest.length);const matches=[...body.matchAll(/^    def ([A-Za-z0-9_]+)\(/gm)],counts={},out={};for(let i=0;i<matches.length;i++){const a=matches[i],ordinal=counts[a[1]]??0;counts[a[1]]=ordinal+1;out[a[1]+"#"+ordinal]=body.slice(a.index,i+1<matches.length?matches[i+1].index:body.length).trim();}return out;}
const apiPath=N+"/package/heptatorch/tensors.py",classCounts={before:{},after:{}};
for(const cls of ["Tensor","Runtime","NativeError"]){const old=classMethods(B[apiPath],cls),cur=classMethods(A[apiPath],cls);classCounts.before[cls]=Object.keys(old).length;classCounts.after[cls]=Object.keys(cur).length;for(const [k,s]of Object.entries(old))need(cur[k]===s,"complete original direct method "+cls+"."+k);need(eq(Object.keys(cur).filter(k=>!(k in old)),cls==="Tensor"?["square#0"]:cls==="Runtime"?["_square#0"]:[]),"only declared new method "+cls);}
need(eq(classCounts,{before:{Tensor:34,Runtime:42,NativeError:1},after:{Tensor:35,Runtime:43,NativeError:1}}),"77 to79 direct method census");
need(topFunction(B[apiPath],"_decode")===topFunction(A[apiPath],"_decode"),"entire top-level _decode and local pairs preserved separately");
evidence.source_lexical_method_census=classCounts;

const guard=A[T+"/square_source.py"],tensorNew=classMethods(A[apiPath],"Tensor")["square#0"],runtimeNew=classMethods(A[apiPath],"Runtime")["_square#0"];
const tensorLiteral=/c\.need\(tensor\[\("square", 0\)\] == ("(?:\\.|[^"\\])*")/m.exec(guard),runtimeLiteral=/^    expected_method = ("(?:\\.|[^"\\])*")$/m.exec(guard);
need(tensorLiteral&&runtimeLiteral&&JSON.parse(tensorLiteral[1])===tensorNew&&JSON.parse(runtimeLiteral[1])===runtimeNew,"guard literal methods match entire actual API methods");
need(runtimeNew.includes('[(3, 16, value._handle)]')&&runtimeNew.indexOf("self._require_tensor(value)")<runtimeNew.indexOf("self._exchange_locked")&&runtimeNew.indexOf("self._check_open()")<runtimeNew.indexOf("self._drain_locked()"),"native Square same-runtime live and lock/order");
need(runtimeNew.includes("except BaseException as primary:")&&runtimeNew.includes("result.close()")&&runtimeNew.includes('primary.add_note("square metadata failure cleanup: "')&&runtimeNew.trim().endsWith("raise"),"metadata failure retains primary while releasing adopted result");
need(!runtimeNew.includes("_matmul_operand")&&!runtimeNew.includes("_grad_acquires"),"Square does not enlarge matmul or getter ownership domain");
for(const s of [
'retained == dict(Tensor=34, Runtime=42, NativeError=1)',
'current_class_methods=dict(Tensor=35, Runtime=43, NativeError=1)',
'isinstance(node, ast.ClassDef)', 
'len(nested) == 1 and nested[0].name == "pairs"',
'decode_sources[0] == decode_sources[1]',
'pairs_sources[0] == pairs_sources[1]'
]){if(s==='isinstance(node, ast.ClassDef)')need(A[T+"/neg_source.py"].includes(s),"actual inherited methods helper uses ClassDef");else need(guard.includes(s),"new guard exact real method population "+s);}
const branch=(src,mark,indent)=>{const at=src.indexOf(mark);need(at>=0&&src.indexOf(mark,at+1)<0,"one exact action branch "+mark);const after=src.indexOf("\n"+" ".repeat(indent)+"elif ",at+mark.length);need(after>at,"complete following action boundary");return src.slice(at,after);};
const obs=branch(A[T+"/observe.py"],'elif op == "square":',12),wire=branch(A[T+"/readback.py"],'elif op == "square":',8),torch=branch(A[R+"/reference.py"],'elif op == "square":',12);
need(obs.includes('objects[action["input"]].square()')&&obs.includes('tokens[action["id"]] = value._handle'),"native observer calls public method and records actual handle");
need(wire.includes('cursor.take((3, 16, roles[action["input"]]), label)')&&wire.includes('cursor.query(handle, action["expected"], label + "/square-metadata")')&&wire.includes('roles[action["id"]] = tokens[action["id"]] = handle')&&wire.includes("live.add(handle)"),"wire reader exact request whole metadata handle and lifetime");
need(torch.includes('objects[action["input"]].square()')&&torch.includes('objects[action["id"]] = value'),"pinned reference calls real Tensor.square method");
const ob=A[T+"/observe.py"],rb=A[T+"/readback.py"];
for(const line of [
'host_refusal("closed_square_method", lambda: seed.square(), RuntimeError, (runtime,))',
'host_refusal("square_extra_argument", lambda: x.square(2), TypeError, (runtime,))',
'host_refusal("square_out_keyword", lambda: x.square(out=x), TypeError, (runtime,))'
])need(ob.includes(line),"exact new host call "+line);
need(rb.includes("for row in host[32:35]:")&&rb.includes('row["native_frames_before"] == row["native_frames_after"] == [primary.at]')&&rb.includes("len(host) == 35"),"all35 boundaries and three new zero-frame invariants");
const refused=[...rb.matchAll(/wanted_refusals == (\[[^\]\n]+\])/g)];
need(refused.length===1&&eq(JSON.parse(refused[0][1]),refusals),"one complete native refusal sequence equals fixture");
const censusSource=[
[T+"/readback.py",["len(expected_raw_captures) == 512","actual_complete_math_cases=144, actual_fixture_actions=1890","actual_native_refusals=16, actual_public_observations=1024"]],
[R+"/reference.py",['len(report["cases"]) == 72','sum(len(row["actions"]) for row in report["cases"]) == 945','len(report["captures"]) == 512 and len(exceptions) == 8',"complete_cases=72, complete_actions=945, complete_captures=512"]],
[R+"/read.py",['len(fixture["cases"]) == 72','report["complete_captures"] == 512','report["complete_cases"] == 72 and report["complete_actions"] == 945',"captures=captures, cases=72, actions=945"]],
[T+"/qualify.py",['current["actual_complete_math_cases"] == 144 and current["actual_fixture_actions"] == 1890','current["actual_public_observations"] == 1024 and current["actual_native_refusals"] == 16',"len(refs) == 512",'len(captures) == 512 and received["actual_native_refusals"] == 8',"original_baseline_cases=16, autograd_cases=144, original_reference_predicates=11"]],
[T+"/check.py",['len(autograd["cases"]) == 72','sum(len(row["actions"]) for row in autograd["cases"]) == 945','len(autograd["host_rejections"]) == 35']]
];
for(const [p,strings]of censusSource)for(const s of strings)need(A[p].includes(s),"consumer exact complete census "+p+" "+s);
need(A[R+"/common.py"].includes(x.current_sources[R+"/fixtures.json"].sha256)&&A[R+"/common.py"].includes('contract["fixture"]["bytes"] == '+x.current_sources[R+"/fixtures.json"].bytes),"reference full fixture constants match exact new fixture");
for(const p of [R+"/reference.py",R+"/read.py",R+"/run.py"])need(A[p].includes(id(A[R+"/common.py"]).sha256)&&!A[p].includes(id(B[R+"/common.py"]).sha256),"each real importer updated to complete current common "+p);
const unchangedWarnings=[];
for(const p of [R+"/reference.py",R+"/read.py"])for(const name of ["verify_gradient_access","observed_gradient","read_gradient_access"]){const before=topFunction(B[p],name);if(before!==null){need(topFunction(A[p],name)===before,"complete warning helper unchanged "+p+" "+name);unchangedWarnings.push({path:p,name,identity:id(before)});}}
need(unchangedWarnings.length===4,"three warning forms retain four whole occurrences");
need(id(B[R+"/warning_controls.py"]).bytes===14030,"whole original warning control source retained as input");
evidence.warning_helpers=unchangedWarnings;evidence.complete_new_consumer_branches={native_observer:obs,wire_reader:wire,Torch_reference:torch};
const layers=["div_source.py","sub_source.py","abs_source.py","neg_source.py"];
const layerProofs=[];
for(const f of layers){
 const p=T+"/"+f,s=A[p],prev=f==="div_source.py"?"extension":"division";
 need(s.includes("square=None")&&s.includes('square["current_profile_identity"] if square is not None else')&&s.includes('square["current_fixture_identity"] if square is not None else'),"physical Square profile and fixture admitted before projection "+f);
 for(const line of [
'square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"',
'square["source_extension_identity"] == contract["square_extension"]["source_extension"]',
'c.identity(api) == square["current_API_identity"]',
'c.identity(current_profile) == square["current_profile_identity"]',
'square["parent_API_identity"] == '+prev+'["current_API_identity"]',
'square["parent_profile_identity"] == '+prev+'["current_profile_identity"]',
'square["parent_fixture_identity"] == '+prev+'["current_fixture_identity"]',
'api = square["complete_parent_API"].encode("ascii", "strict")',
'current_profile = square["complete_parent_profile"].encode("ascii", "strict")',
'fixture_raw = square["complete_parent_fixture"].encode("ascii", "strict")'
 ])need(s.includes(line),"complete Square projection "+f+" "+line);
 if(f!=="div_source.py")need(s.indexOf("if square is not None:")<s.indexOf("if division is not None:"),"Square projection precedes original Div gate "+f);
 need(ledger[p].complete_edits.length===5,"only five exact projection edits; lower predicates invert whole "+f);
 layerProofs.push({path:p,full_before:id(B[p]),full_after:id(s),lower_layer_original_body_recovered:true});
}
const binder=A[T+"/source_lineage.py"];
for(const s of ['square=None','division is not None and subtraction is not None and absolute is not None and negation is not None','square["source_extension_identity"] == contract["square_extension"]["source_extension"]','current_api = square["complete_parent_API"].encode("ascii", "strict")','current_profile = square["complete_parent_profile"].encode("ascii", "strict")','sites == 326'])need(binder.includes(s),"historical lineage complete boundary "+s);
need(ledger[T+"/source_lineage.py"].complete_edits.length===2,"lineage binder two whole additions only");
for(const name of ["check.py","getw_source_controls.py"]){
 const s=A[T+"/"+name],start=s.indexOf("square = square_guard.bind"),divAt=s.indexOf("division = div_guard.bind"),subAt=s.indexOf("subtraction = sub_guard.bind"),absAt=s.indexOf("absolute = abs_guard.bind"),negAt=s.indexOf("negation = neg_guard.bind");
 need(start>=0&&start<divAt&&divAt<subAt&&subAt<absAt&&absAt<negAt,"correct guard order Square Div Sub Abs Neg "+name);
 const calls=[...s.matchAll(/(?:div_guard|sub_guard|abs_guard|neg_guard|binder|lineage)\.bind\([\s\S]*?\)/g)].map(m=>m[0]);
 need(calls.length===(name==="check.py"?5:6)&&calls.every(v=>v.includes("square=square")),"every existing entry receives same verified Square proof "+name);
 need(s.includes('contract["production_files"]["'+T+'/square_source.py"]'),"new guard import is contract pinned "+name);
}
const controls=A[T+"/getw_source_controls.py"];
need((controls.match(/^    reject\("/gm)||[]).length===9&&controls.includes('name="original_selected_lookup_reproduces_KeyError"')&&controls.includes('name="complete_actual_fixed_lineage_accepts"'),"all original eleven getw controls retained");
evidence.complete_layer_interfaces=layerProofs;
const h=ext.complete_current_HIA_source,cut=JSON.parse(get(input.assembled.component_source_cut));
need(eq(h.complete_selected_functions,cut.complete_selected_functions)&&h.complete_support_module===cut.complete_support_module,"all234 selected body values and complete Owner retained from separately reviewed component");
need(eq(h.complete_explicit_routes,cut.complete_explicit_routes)&&eq(h.complete_direct_call_edges,cut.complete_direct_call_edges)&&eq(h.unexpanded_unchanged_callees,cut.unexpanded_unchanged_callees),"all selected route metadata unchanged; no new mathematical rerun");
need(h.complete_selected_functions.length===234&&h.complete_module_origins.length===38&&h.complete_direct_call_edges.length===289,"new source guard exact234/38/289 population");
need(eq(h.original_fixed_plan,{bytes:cut.original_fixed_plan.bytes,sha256:cut.original_fixed_plan.sha256})&&eq(h.original_current_ABI,{bytes:cut.original_current_ABI.bytes,sha256:cut.original_current_ABI.sha256}),"source identity pair is separate from full storage locator");
need(eq(h.complete_fixed_plan_storage,cut.original_fixed_plan)&&eq(h.complete_current_ABI_storage,cut.original_current_ABI),"full original Git storage locators retained independently");
need(h.scope.whole_transitive_closure_claimed===false&&h.scope.actual_native_executed===false&&h.scope.actual_Torch_executed===false&&h.scope.nonfinite_runtime_equivalence===false,"selected source evidence never promoted to whole or actual qualification");
const bodies=new Map(h.complete_selected_functions.map(r=>[r.name,r]));
for(const edge of h.complete_direct_call_edges)need(bodies.has(edge.from)&&bodies.has(edge.to)&&bodies.get(edge.from).callees.includes(edge.to),"source interface edge exists in whole component body "+edge.role+" "+edge.from+" -> "+edge.to);
for(const [fn,callee]of [["record_body","node_retain"],["record_body","saved_create"],["saved_create","so_storage_retain"],["saved_create","so_version_retain"],["binary_saved_release","node_release"],["release_backward_saved_body","saved_release"],["saved_release","so_storage_release"],["saved_release","so_version_release"]])need(bodies.get(fn).callees.includes(callee)&&guard.includes('"function":"'+callee+'"'),"corrected actual Saved source owner edge "+fn+" -> "+callee);
need(!bodies.get("saved_create").callees.includes("node_retain")&&!bodies.get("saved_release").callees.includes("node_release"),"retained draft's two false direct Saved assumptions are absent from actual source");

const derivedGuard=JSON.parse(get(x.expected.guard));
need(derivedGuard.complete_before===B[T+"/div_source.py"]&&derivedGuard.complete_after===guard&&derivedGuard.complete_edits.length===55,"new Square guard derives from complete actual Div guard in55 exact edits");
{let s=derivedGuard.complete_before;for(let i=0;i<derivedGuard.complete_edits.length;i++){const e=derivedGuard.complete_edits[i];need(s.slice(e.offset,e.offset+e.before.length)===e.before,"new guard forward literal "+i);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}need(s===guard,"entire new guard forward");
for(let i=derivedGuard.complete_edits.length-1;i>=0;i--){const e=derivedGuard.complete_edits[i];need(s.slice(e.offset,e.offset+e.after.length)===e.after,"new guard reverse literal "+i);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);}need(s===B[T+"/div_source.py"],"entire Div guard recovered from new guard");}
for(const stage of ["consumers","layers"]){const d=JSON.parse(get(x.expected[stage]));for(const [p,s]of Object.entries(d.complete_before))need(s===B[p],"phase whole before "+stage+" "+p);for(const [p,s]of Object.entries(d.complete_after))need(s===A[p],"phase whole after "+stage+" "+p);}
const C=JSON.parse(A[N+"/contract.json"]),C0=JSON.parse(B[N+"/contract.json"]),RC=JSON.parse(A[R+"/source-contract.json"]),RC0=JSON.parse(B[R+"/source-contract.json"]),PK=JSON.parse(A[N+"/package-contract.json"]),PK0=JSON.parse(B[N+"/package-contract.json"]);
const unchangedContract=["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts","process_owner","environment","qualification_seconds","cleanup_seconds","journal","request_journal","legacy_matmul_route_correction","getw_provider_source_repair"];
for(const k of unchangedContract)need(eq(C[k],C0[k]),"entire original contract obligation "+k);
for(const k of ["historical_native_success_is_new_Tensor_success","original_HIA_or_Owner_changed","full_frontend_qualified","public_Tensor_API_executed","canonical_default_changed","global_coverage_counts_changed","first_Tensor_production_modified","actual_native_autograd_executed","actual_Torch_reference_executed"])need(C[k]===false&&C0[k]===false,"unchanged false actual scope "+k);
for(const [p,v]of Object.entries(C.production_files)){if(p in A)need(eq(v,id(A[p])),"main production complete pin "+p);else need(eq(v,C0.production_files[p]),"unmodified main production pin "+p);}
need(eq(Object.keys(C.production_files).filter(p=>!(p in C0.production_files)),newPaths),"exact two added production pin entries");
for(const [p,v]of Object.entries(RC.complete_reference_files)){if(p in A)need(eq(v,id(A[p])),"reference complete pin "+p);else if(p in B)need(eq(v,id(B[p])),"whole unchanged reference source pin "+p);else need(eq(v,RC0.complete_reference_files[p]),"unchanged historical reference dependency "+p);}
need(eq(RC.fixture,id(A[R+"/fixtures.json"]))&&eq(C.autograd_fixture,RC.fixture)&&eq(C.reference_contract,id(A[R+"/source-contract.json"]))&&eq(C.source_derivations,id(A[N+"/source-derivations.json"])),"all fixture/reference/lineage direct complete pins");
need(eq(C.production_files[N+"/source-derivations.json"],C.source_derivations),"both whole lineage consumer pins equal");
for(const [label,obj,old]of [["main",C,C0],["package",PK,PK0]]){
 need(Object.keys(obj.installed_package).length===11&&eq(Object.keys(obj.installed_package),Object.keys(old.installed_package)),"exact installed11 paths "+label);
 for(const [rel,pin]of Object.entries(obj.installed_package)){const p=N+"/package/"+rel;need(eq(pin,p in A?id(A[p]):old.installed_package[rel]),"installed full pin "+label+" "+rel);}
}
need(PK.installed_files===11&&PK.planned_total_cases===72&&PK.planned_total_actions===945&&PK.planned_captures_per_image===512&&PK.application_gate_status.startsWith("PENDING_"),"installed source planned complete population remains pending");
need(eq(RC.finite_population,{cases:72,actions:945,captures:512,semantic_refusals:8,native_host_only_boundaries:35}),"reference complete source population");
need(C.planned_finite_application.autograd_cases_per_side===72&&C.planned_finite_application.fixture_actions_per_side===945&&C.planned_finite_application.public_captures_per_side===512&&C.planned_finite_application.host_only_rejections_per_side===35&&eq(C.planned_finite_application.native_validation_refusals_per_side,refusals),"main finite population joins all exact original refusal codes");
need(C.planned_reference.complete_cases===72&&C.planned_reference.complete_actions===945&&C.planned_reference.complete_captures===512&&eq(C.planned_reference.actual_exception_classes,Array(8).fill("RuntimeError"))&&C.planned_reference.original_eleven_predicates===11,"main reference full population and eight original exceptions");
for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])need(eq(RC[k],RC0[k]),"reference entire original obligation "+k);
need(eq(C.local_gradient_warning_observation.policy,C0.local_gradient_warning_observation.policy)&&eq(C.local_gradient_warning_observation.source_controls,C0.local_gradient_warning_observation.source_controls)&&eq(C.local_gradient_warning_observation.reference_contract,C.reference_contract),"strict complete warning policy controls and current contract");
const extFiles={negation_extension:"neg_source.py",absolute_value_extension:"abs_source.py",subtraction_extension:"sub_source.py",division_extension:"div_source.py"};
for(const [label,obj,old,keys]of [["main",C,C0,Object.keys(extFiles)],["lineage",lineage,lineageParent,Object.keys(extFiles)],["reference",RC,RC0,["absolute_value_extension","subtraction_extension","division_extension"]],["package",PK,PK0,["absolute_value_extension","subtraction_extension","division_extension"]]]){
 for(const k of keys){const expected={...old[k],square_parent_source_checker:old[k].source_checker,source_checker:id(A[T+"/"+extFiles[k]]),square_beforeimage_adapter:true};need(eq(obj[k],expected),"complete preceding layer metadata only checker/beforeimage update "+label+" "+k);}
}
for(const [label,obj]of [["main",C],["reference",RC],["package",PK],["lineage",lineage]]){
 need(eq(obj.square_extension.source_extension,id(A[N+"/square-extension.json"]))&&eq(obj.square_extension.source_checker,id(guard)),"new Square complete source pair "+label);
 for(const k of ["native_executed","Torch_executed","CPython_executed","numeric_qualified","nonfinite_runtime_or_Torch_equivalence_qualified"])need(obj.square_extension[k]===false,"Square metadata no actual claim "+label+" "+k);
 need(obj.square_extension.unchanged_class_methods===77&&obj.square_extension.new_class_methods===79&&eq(obj.square_extension.native_command,[3,16])&&obj.square_extension.recorded_graph_kind===51,"Square metadata actual method and native route "+label);
}
need(eq(h.source,C.source)&&eq(h.native_image,C.native)&&eq(h.Owner,C.Owner)&&eq(h.original_fixed_plan,profile.helper_sources.source_plan.identity)&&eq(h.original_current_ABI,C.production_files[N+"/current-ABI.json"]),"new normalized source identities bind existing current plan and ABI contract");
need(lineage.complete_parent_source_derivations===lineageParent.complete_parent_source_derivations&&eq(lineage.parent_source_derivations_identity,lineageParent.parent_source_derivations_identity),"entire original source-derivations parent retained");
need(eq(lineage.local_gradient_warning_observation,lineageParent.local_gradient_warning_observation),"entire historical warning evidence retained");
const history=lineage.current3908_integration.complete_file_rebindings,oldHistory=lineageParent.current3908_integration.complete_file_rebindings;
need(Object.keys(history).length===21&&eq(Object.keys(history),Object.keys(oldHistory)),"all21 exact historical row names and order retained");
const historyRows=[];let changedHistory=0;
for(const [name,row]of Object.entries(history)){
 const old=oldHistory[name];
 need(row.path===old.path&&row.complete_parent===old.complete_parent&&eq(row.parent_identity,old.parent_identity),"whole original historical beforeimage "+name);
 need(eq(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits),"entire prior edit history retained "+name);
 need(eq(id(row.complete_parent),row.parent_identity)&&eq(id(row.complete_current),row.current_identity),"historical full parent/current identities "+name);
 let s=row.complete_parent;
 for(let j=0;j<row.complete_edits.length;j++){const e=row.complete_edits[j];need(s.slice(e.offset,e.offset+e.before.length)===e.before,"historical forward "+name+" #"+j);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}
 need(s===row.complete_current,"whole historical forward current "+name);
 for(let j=row.complete_edits.length-1;j>=0;j--){const e=row.complete_edits[j];need(s.slice(e.offset,e.offset+e.after.length)===e.after,"historical reverse "+name+" #"+j);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);}
 need(s===row.complete_parent,"whole historical original recovered "+name);
 if(row.path in A){need(row.complete_current===A[row.path],"full historical row equals actual current candidate "+row.path);}
 else {need(row.complete_current===old.complete_current&&eq(row.current_identity,old.current_identity),"unmodified full historical source "+row.path);}
 need(eq(C.production_files[row.path],row.current_identity),"historical source matches complete contract "+row.path);
 if(row.complete_current!==old.complete_current)changedHistory++;
 historyRows.push({name,path:row.path,original:row.parent_identity,current:row.current_identity,old_edits:old.complete_edits.length,current_edits:row.complete_edits.length,full_original_recovered:true});
}
need(changedHistory===12&&lineage.square_extension.changed_current_history_rows===12,"exact12 changed and9 untouched whole historical rows");
const baseline=Object.values(history).find(r=>r.path===T+"/baseline-fixtures.json");
need(baseline&&JSON.parse(baseline.complete_current).cases.length===8&&eq(baseline.current_identity,ext.baseline_fixture_identity),"all original baseline8 source bytes pinned unchanged");
evidence.complete_historical_rows=historyRows;
function workflowSteps(src,job){const start=src.indexOf("\n  "+job+":\n");need(start>=0,"real workflow job "+job);const tail=src.slice(start+1),next=/\n  [A-Za-z0-9_-]+:\n/.exec(tail);const block=tail.slice(0,next?next.index:tail.length),at=block.indexOf("\n    steps:\n");need(at>=0,"whole job steps block "+job);const lines=block.slice(at).split("\n").filter(s=>/^      -(?:\s|$)/.test(s));return{count:lines.length,inline:lines.filter(s=>/^      - name: /.test(s)).length,split:lines.filter(s=>/^      -\s*$/.test(s)).length};}
const beforeMainSteps=workflowSteps(B[W],"tensor"),mainSteps=workflowSteps(A[W],"tensor"),warnSteps=workflowSteps(A[S],"source");
need(eq(beforeMainSteps,mainSteps)&&eq(mainSteps,{count:52,inline:46,split:6})&&warnSteps.count===3,"actual jobs.tensor52 not46 and warning3 steps unchanged");
const pinMaps=s=>[...s.matchAll(/^(\s*)pins = (\{.*\})$/gm)].map(m=>({raw:m[0],indent:m[1],value:JSON.parse(m[2])})).filter(r=>N+"/contract.json"in r.value);
const pm0=pinMaps(B[W]),pm=pinMaps(A[W]);need(pm0.length===1&&pm.length===1,"one complete main production pin map");
need(A[W].replace(pm[0].raw,pm0[0].raw)===B[W],"entire main workflow unchanged except one source pin map");
for(const [p,v]of Object.entries(pm[0].value)){need(eq(v,p in A?id(A[p]):pm0[0].value[p]),"entire main workflow source pin "+p);}
need(eq(Object.keys(pm[0].value).filter(p=>!(p in pm0[0].value)),newPaths),"exact two new main workflow source pins");
const vm0=[...B[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)],vm=[...A[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)];
need(vm0.length===1&&vm.length===1&&A[S].replace(vm[0][0],vm0[0][0])===B[S],"shared warning workflow only one variants pin-map edit");
const v0=JSON.parse(vm0[0][2]),v=JSON.parse(vm[0][2]);
need(eq(v.main3777,v0.main3777),"complete main3777 warning workflow variant unchanged");
for(const [p,pin]of Object.entries(v.main3908.pins)){const full=p.startsWith(R+"/")?p:R+"/"+p;need(eq(pin,id(A[full]??B[full])),"exact shared warning current source pin "+full);}
evidence.workflow={main:mainSteps,warning:warnSteps,main_pin_count_before:Object.keys(pm0[0].value).length,main_pin_count_after:Object.keys(pm[0].value).length,main_complete_except_pin_map_equal:true,warning_complete_except_pin_map_equal:true,main3777_complete_variant_equal:true};
need(author.scope.SOURCE_only===true&&author.scope.Python_executed===false&&author.scope.native_executed===false&&author.scope.Torch_executed===false&&author.scope.START_created===false&&author.scope.refs_written===false,"author final Ready actual scope remains SOURCE only");
const histories={};
for(const [k,p]of Object.entries(x.history))histories[k]={pin:p,complete_source_identity_verified:true};
const priorFailure=JSON.parse(get(x.history.guard_draft)),correction=JSON.parse(get(x.history.guard_correction));
need(typeof priorFailure.finding==="string"||typeof priorFailure.finding==="object","complete false Saved-edge draft finding retained");
need(correction.full_reverse===true&&typeof correction.complete_before==="string"&&typeof correction.complete_after==="string","full prior Saved predicate correction retained");
return{schema:"heptatorch.public.tensor-main3908.square-integration-independent-peer.v1",status:"PASS_COMPLETE_INTEGRATION_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_evidence:evidence,complete_preserved_history_pins:histories,whole_source_roster:input.complete_sources,assembled_large_sources:input.assembled,reviewed_author_ready:input.author_ready,reviewed_fixed_input:input.fixed_input,reviewed_production_roster:input.production_roster,reviewed_28_production_sources:x.current_sources,original26_beforeimages:x.parent_sources,prior_component_math_reexecuted:false,author895_or488_or1010_suite_reexecuted:false,Python_or_CPython_executed:false,native_or_Torch_executed:false,original_logs_or_payloads_read:false,START_created:false,refs_written:false,actual_runtime_qualified:false,actual_numerical_qualified:false,nonfinite_runtime_equivalence_qualified:false,confirmed_production_blockers:[]};
}
