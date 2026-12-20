async function reviewDivFinalIntegration(inputRaw, readBlobRaw, U, G) {
"use strict";
const F=JSON.parse(inputRaw), checks=[], read_roster=[], cache=new Map(), rawByRole={}, joins=[];
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(v,label)=>{checks.push({label,pass:!!v});if(!v){const e=new Error(label);e.complete_partial_review={checks,read_roster,joins};throw e;}};
const pinIdentity=p=>({bytes:p.bytes,sha256:p.sha256});
try {
need(F.schema==="heptatorch.div-integration-independent-fixed-input.v1"&&F.repository==="TrillionniumFoundation/HeptaTorch"&&F.parent==="07a69aa9a81c773a5175f8402814fc68eecc465d","fixed repaired Sub parent and exact repository");
need(F.source_only===true&&F.Python_executed===false&&F.native_executed===false&&F.Torch_executed===false&&F.actual_payload_reads===0&&F.actual_log_reads===0&&F.START_created===0&&F.refs_written===false,"SOURCE-only capability and qualification boundary");
async function get(pin,label) {
 if(!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||pin.bytes>F.maximum_single_source_bytes||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("invalid bounded source pin "+label);
 if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
 const slot=read_roster.length;read_roster.push(null);
 const work=(async()=>{const raw=await readBlobRaw(pin.blob_sha);if(typeof raw!=="string")throw Error("missing complete source "+label);const actual=U.identity(raw);if(!eq(actual,pinIdentity(pin))||G(raw,U)!==pin.blob_sha)throw Error("whole immutable identity "+label);read_roster[slot]={ordinal:slot,label,blob_sha:pin.blob_sha,...actual,whole_read:true};return raw;})();
 cache.set(pin.blob_sha,work);return work;
}
const readyRaw=await get(F.header_pins.ready,"author Ready"),ready=JSON.parse(readyRaw);
const authorInputRaw=await get(F.header_pins.author_input,"complete author input"),I=JSON.parse(authorInputRaw);
const productionRosterRaw=await get(F.header_pins.production_roster,"exact 27 production roster"),productionRoster=JSON.parse(productionRosterRaw);
const sourceResults=await Promise.allSettled(F.source_roles.map(async row=>({role:row.role,raw:await get(row,row.role)})));
for(let i=0;i<sourceResults.length;i++){const r=sourceResults[i];if(r.status!=="fulfilled")throw r.reason;need(r.value.role===F.source_roles[i].role,"reserved complete source role "+i);rawByRole[r.value.role]=r.value.raw;}
async function joinSource(spec,role,expectedParts) {
 const raw=await get(spec.manifest,role+" manifest"),m=JSON.parse(raw);
 need(m.schema==="heptatorch.complete-ordered-UTF8-source-storage.v1"&&eq(m.whole,spec.whole)&&m.max_piece_bytes===900000&&m.parts.length===expectedParts,"exact ordered bounded whole source manifest "+role);
 const got=await Promise.allSettled(m.parts.map(p=>get(p,role+" piece "+p.ordinal)));
 const texts=[];let byteOffset=0,characterOffset=0;
 for(let i=0;i<got.length;i++){if(got[i].status!=="fulfilled")throw got[i].reason;const p=m.parts[i],s=got[i].value;
  need(p.ordinal===i&&p.byte_offset===byteOffset&&p.character_offset===characterOffset&&p.character_end===characterOffset+s.length&&p.bytes<=F.chunk_maximum_bytes,"contiguous exact UTF8 source piece "+role+" "+i);
  byteOffset+=p.bytes;characterOffset+=s.length;texts.push(s);
 }
 const whole=texts.join(""),identity=U.identity(whole);
 need(eq(identity,pinIdentity(spec.whole))&&G(whole,U)===spec.whole.blob_sha&&whole.length===m.whole_characters&&byteOffset===identity.bytes,"all bytes and characters reconstruct exact whole "+role);
 joins.push({role,parts:expectedParts,blob_sha:spec.whole.blob_sha,...identity,aggregate_GET:false});return whole;
}
const parentLineageRaw=await joinSource(I.parent_lineage,"parent lineage",9);
const currentLineageRaw=await joinSource(I.current_lineage,"current lineage",10);
const ledgerRaw=await joinSource(I.expected_ledger,"complete edit ledger",7);
const B={},A={};for(const p of Object.keys(I.parent_sources))B[p]=p.endsWith("/source-derivations.json")?parentLineageRaw:rawByRole["before:"+p];
for(const p of I.current_source_order)A[p]=p.endsWith("/source-derivations.json")?currentLineageRaw:rawByRole["after:"+p];
const {N,T,R,W,S}=I.paths,ledger=JSON.parse(ledgerRaw),parentLineage=JSON.parse(parentLineageRaw),lineage=JSON.parse(currentLineageRaw);
need(ready.source_parent_publication===F.parent&&I.source_parent_publication===F.parent&&I.required_AST_publication===F.parent,"all final package sources bind the actual seven-file AST repair publication");
need(eq(Object.keys(A),I.current_source_order)&&Object.keys(A).length===27&&Object.keys(ledger).length===25,"27 complete candidates and 25 existing complete edit ledgers");
need(eq(productionRoster, I.current_source_order.map(path=>({path,...I.current_sources[path]}))),"complete ordered production roster equals fixed final source map");
for(const p of I.current_source_order)need(eq(ready.complete_production_files[p],I.current_sources[p]),"Ready exact production identity "+p);
for(const p of Object.keys(B))need(typeof B[p]==="string","complete fixed parent source "+p);
for(const [p,pin]of Object.entries(I.required_AST_afterimages))need(eq(pin,I.parent_sources[p]),"all seven actual repaired Sub beforeimage pins "+p);
need(eq(Object.keys(A).filter(p=>!(p in B)),[N+"/div-extension.json",T+"/div_source.py"]),"only two new production paths");
const inverseRows=[];let editCount=0;
function transform(before,after,edits,label) {
 let current=before;
 for(const [i,e]of edits.entries()){
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string"&&current.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward coordinate "+label+" "+i);
  current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
 }
 need(current===after,"entire forward result "+label);
 for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(current.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse coordinate "+label+" "+i);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
 need(current===before,"entire beforeimage recovered "+label);
}
for(const [p,row]of Object.entries(ledger)){
 need(typeof A[p]==="string"&&typeof B[p]==="string"&&eq(row.parent_identity,pinIdentity(I.parent_sources[p]))&&eq(row.current_identity,pinIdentity(I.current_sources[p]))&&row.whole_forward_and_inverse===true,"whole immutable edit endpoints "+p);
 transform(B[p],A[p],row.complete_edits,p);editCount+=row.complete_edits.length;
 inverseRows.push({path:p,parent_identity:row.parent_identity,current_identity:row.current_identity,edits:row.complete_edits.length,whole_forward_and_inverse:true});
}
need(editCount===106,"all106 final production edits retained");
const component=JSON.parse(rawByRole.component),componentPeer=JSON.parse(rawByRole.component_peer),E=JSON.parse(A[N+"/div-extension.json"]);
const apiPath=N+"/package/heptatorch/tensors.py",profilePath=N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",fixturePath=T+"/autograd-fixtures.json";
need(eq(ready.three_component_candidates_unchanged,{api:I.current_sources[apiPath],profile:I.current_sources[profilePath],fixture:I.current_sources[fixturePath]}),"three original reviewed component identities retained");
need(componentPeer.scope.consumer_contract_workflow_integration_qualified===false&&componentPeer.scope.Python_executed===false&&componentPeer.scope.native_Owner_lifecycle_qualified===false,"original component peer remains its original SOURCE scope");
need(A[fixturePath]===A[R+"/fixtures.json"],"native and reference fixtures are identical complete text including zero signs");
need(E.complete_parent_API===B[apiPath]&&E.complete_parent_profile===B[profilePath]&&E.complete_parent_fixture===B[fixturePath]&&E.complete_current_profile===A[profilePath],"new division extension holds exact whole repaired Sub beforeimages");
for(const [field,path]of [["current_API_identity",apiPath],["current_profile_identity",profilePath],["current_fixture_identity",fixturePath]])need(eq(E[field],pinIdentity(I.current_sources[path])),"extension complete current identity "+field);
for(const [field,path]of [["parent_API_identity",apiPath],["parent_profile_identity",profilePath],["parent_fixture_identity",fixturePath]])need(eq(E[field],pinIdentity(I.parent_sources[path])),"extension complete parent identity "+field);
for(const [field,path,file]of [["complete_API_edits",apiPath,"API"],["complete_profile_edits",profilePath,"profile"],["complete_fixture_edits",fixturePath,"fixture"]]){
 const rich=E[field],plain=ledger[path].complete_edits;need(rich.length===plain.length,"all rich component edits represented "+field);let current=B[path];
 for(let i=0;i<rich.length;i++){const e=rich[i],p=plain[i];need(eq(Object.keys(e).sort(),["after","after_whole","before","before_whole","file","label","offset"].sort())&&e.file===file,"explicit original rich component edit fields "+field+" "+i);
  need(["label","offset","before","after"].every(k=>eq(e[k],p[k]))&&eq(U.identity(current),e.before_whole),"entire original edit coordinates and before-step identity "+field+" "+i);
  current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
  need(eq(U.identity(current),e.after_whole),"entire original after-step identity "+field+" "+i);
 }
 need(current===A[path],"complete rich component chain joins identical current production "+field);
}

for(const [key,path]of [["API",apiPath],["profile",profilePath],["fixture",fixturePath]])need(component.complete_before[key]===B[path]&&component.complete_after[key]===A[path],"unchanged whole original component "+key);
need(component.complete_before.baseline===component.complete_after.baseline&&eq(U.identity(component.complete_after.baseline),E.baseline_fixture_identity)&&JSON.parse(component.complete_after.baseline).cases.length===8,"original eight baseline case bytes retained without new math execution");
function classMethods(source) {
 const lines=source.split("\n"),out={},classes={};let owner=null;
 for(let i=0;i<lines.length;i++){const line=lines[i],cm=/^class ([A-Za-z_]\w*)[(:]/.exec(line);
  if(cm){owner=cm[1];classes[owner]=classes[owner]||{};continue;}
  if(line.trim()&&!/^\s/.test(line)){owner=null;continue;}
  const m=/^    def ([A-Za-z_]\w*)\(/.exec(line);if(!owner||!m)continue;
  const name=m[1],siblings=classes[owner],index=Object.keys(siblings).filter(k=>k.startsWith(name+"#")).length,key=name+"#"+index;
  let end=i+1;while(end<lines.length&&(!lines[end].trim()||/^ {5,}/.test(lines[end])))end++;
  siblings[key]=lines.slice(i,end).join("\n").trimEnd();out[owner+"."+key]=siblings[key];
 }
 return {classes,methods:out};
}
function topFunction(source,name) {
 const lines=source.split("\n"),at=lines.findIndex(s=>s.startsWith("def "+name+"("));need(at>=0,"complete top-level function exists "+name);
 let end=at+1;while(end<lines.length&&(!lines[end].trim()||/^\s/.test(lines[end])||lines[end].startsWith(")")))end++;
 return lines.slice(at,end).join("\n").trimEnd();
}
const oldMethods=classMethods(B[apiPath]),newMethods=classMethods(A[apiPath]);
const counts=x=>Object.fromEntries(Object.entries(x.classes).map(([k,v])=>[k,Object.keys(v).length]));
need(eq(counts(oldMethods),{NativeError:1,Tensor:32,Runtime:41})&&eq(counts(newMethods),{NativeError:1,Tensor:34,Runtime:42}),"real class-suite source population74 to77 excludes top-level decoder local pairs");
const methodBindings=[];
for(const [name,body]of Object.entries(oldMethods.methods)){need(newMethods.methods[name]===body,"complete original class method retained "+name);methodBindings.push({name,...U.identity(body)});}
need(eq(Object.keys(newMethods.methods).filter(k=>!(k in oldMethods.methods)).sort(),["Runtime._div#0","Tensor.__truediv__#0","Tensor.div#0"]),"only the three reviewed native Div methods added");
const originalDecode=topFunction(B[apiPath],"_decode"),newDecode=topFunction(A[apiPath],"_decode");
need(originalDecode===newDecode&&/^    def pairs\(/m.test(originalDecode)&&!/NativeError\.pairs/.test(JSON.stringify(methodBindings)),"entire original decoder and local pairs remain separately bound");
const negMethods=topFunction(A[T+"/neg_source.py"],"methods");
need(negMethods===topFunction(B[T+"/neg_source.py"],"methods")&&negMethods.includes("ast.ClassDef")&&negMethods.includes(".body")&&negMethods.includes("ast.FunctionDef"),"unchanged real Python AST helper used by new guard");
const fixture=JSON.parse(A[fixturePath]),parentFixture=JSON.parse(B[fixturePath]),actions=fixture.cases.flatMap(c=>c.actions),newActions=fixture.cases.slice(56).flatMap(c=>c.actions);
need(fixture.cases.length===64&&parentFixture.cases.length===56&&fixture.host_rejections.length===32&&parentFixture.host_rejections.length===26,"complete64 cases and32 host boundaries");
for(let i=0;i<56;i++)need(eq(fixture.cases[i],parentFixture.cases[i]),"whole prior case object "+i);
for(let i=0;i<26;i++)need(eq(fixture.host_rejections[i],parentFixture.host_rejections[i]),"whole prior host boundary "+i);
for(const k of Object.keys(parentFixture))if(!["cases","host_rejections"].includes(k))need(eq(fixture[k],parentFixture[k]),"unchanged complete fixture obligation "+k);
need(eq(Object.keys(fixture).filter(k=>!(k in parentFixture)),["division_extension"]),"only explicit new source-only fixture declaration");
const census={cases:fixture.cases.length,actions:actions.length,captures:actions.filter(a=>a.expected!=null).length+2,grad_actions:actions.filter(a=>a.op==="grad").length,native_refusals:actions.filter(a=>"native_status"in a).length,host_refusals:fixture.host_rejections.length};
need(eq(census,{cases:64,actions:859,captures:468,grad_actions:163,native_refusals:8,host_refusals:32}),"recomputed whole fixture population");
need(newActions.length===125&&newActions.filter(a=>a.expected!=null).length===66&&newActions.filter(a=>a.op==="grad").length===25,"exact added actions/captures/grad population without arithmetic rerun");
const statuses=actions.filter(a=>"native_status"in a).map(a=>a.native_status);
need(eq(statuses,[5,2,5,2,2,10,2,2])&&eq(statuses.slice(0,7),parentFixture.cases.flatMap(c=>c.actions).filter(a=>"native_status"in a).map(a=>a.native_status)),"seven repaired refusal codes preserved with exactly one new code2");
const divActs=newActions.filter(a=>a.op==="div"),divRefusals=newActions.filter(a=>a.op==="div_refusal");
need(divActs.length===11&&divActs.every(a=>["method","operator"].includes(a.method))&&divRefusals.length===1&&divRefusals[0].native_status===2&&divRefusals[0].torch_exception==="RuntimeError"&&divRefusals[0].complete_Owner_rollback===true,"exact eleven native Div actions and one complete shape rollback requirement");
need(eq(fixture.cases.slice(56).map(c=>c.name),E.complete_added_case_names)&&eq(fixture.host_rejections.slice(26),E.complete_added_host_boundaries),"all named new cases and host boundaries bind complete extension");
function numberLexemes(text) {
 const out=[];let i=0;
 while(i<text.length){const ch=text[i];if(ch==='"'){i++;while(i<text.length){if(text[i]==="\\"){i+=2;continue;}if(text[i++]==='"')break;}continue;}
  if(ch==="-"||/[0-9]/.test(ch)){const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(text.slice(i));if(!m)throw Error("invalid numeric lexical token");out.push({offset:i,lexeme:m[0]});i+=m[0].length;continue;}i++;
 }return out;
}
const zeroBefore=numberLexemes(B[fixturePath]).filter(x=>x.lexeme==="-0.0"),zeroAfter=numberLexemes(A[fixturePath]).filter(x=>x.lexeme==="-0.0");
need(zeroBefore.length===65&&zeroAfter.length===90&&A[fixturePath].split("-0.0").length-1===95&&B[fixturePath].split("-0.0").length-1===70,"numeric signed-zero tokens65/90 distinguished from five string occurrences and old70/95 substring counts");
const H=E.complete_current_HIA_source,cut=JSON.parse(rawByRole.source_cut),selector=JSON.parse(rawByRole.selector);
need(eq(H.original_full_source_cut,I.component_bindings.source_cut)&&eq(H.original_full_selector_review,I.component_bindings.selector),"new guard source evidence joins exact already-reviewed component and selector whole objects");
need(selector.complete_eight_definitions.every(r=>/^units\/[A-Za-z0-9_.-]+\.hepta$/.test(r.module)),"all eight selector module paths are explicit relative source paths");
const baseBodies=[...cut.complete_selected_functions,...selector.complete_eight_definitions.map(r=>({...r,module:"tools/current_runtime/main3884_call_forwarders_source_v1/"+r.module}))],byName=Object.fromEntries(baseBodies.map(r=>[r.name,r]));
need(baseBodies.length===219&&Object.keys(byName).length===219&&H.complete_selected_functions.length===219&&H.complete_module_origins.length===39,"new guard binds219 unique whole source bodies and39 module identities");
for(const r of H.complete_selected_functions){const b=byName[r.name];need(b&&["name","module","offset","body","bytes","sha256","ABI"].every(k=>eq(r[k],b[k])),"guard keeps original complete component source body "+r.name);}
need(H.complete_support_module===cut.complete_support_module&&eq(H.Owner,cut.Owner)&&eq(H.source,cut.source)&&eq(H.native_image,cut.native_image)&&eq(H.source_population,cut.source_population),"complete unchanged Owner/native/source bindings");
need(H.scope.HIA_modified===false&&H.scope.whole_transitive_closure_claimed===false&&H.scope.actual_native_executed===false&&H.scope.actual_Torch_executed===false&&H.scope.nonfinite_runtime_equivalence===false,"guard evidence remains finite SOURCE closure with no actual/nonfinite promotion");
const guard=A[T+"/div_source.py"];
for(const s of [
 'retained == dict(Tensor=32, Runtime=41, NativeError=1)',
 'current_class_methods=dict(Tensor=34, Runtime=42, NativeError=1)',
 'module_tree.body','decode[0].body','nested[0].name == "pairs"',
 'decode_sources[0] == decode_sources[1]','pairs_sources[0] == pairs_sources[1]',
 'previous.transform(c, parent_api, current_api, extension["complete_API_edits"])',
 'previous.transform(c, parent_profile, current_profile.decode("ascii")',
 '== [5, 2, 5, 2, 2, 10, 2, 2]',
 'public_methods=["div", "__truediv__"], request=[2, 4], created_graph_kind=4',
 'div_output_becomes_matmul_operand=False','div_output_becomes_retain_grad_target=False',
 'Python_numerical_or_gradient_fallback=False',
 'current_profile == extension["complete_current_profile"].encode("ascii", "strict")',
 'body.endswith(b"end\\n")','previous.signature(c, row["name"], row["body"]) == row["ABI"]',
 'all219 complete selected functions without duplicates',
 'whole original persistent Owner source is unchanged',
 'spec["autograd_contract"]["higher_order_autograd"] is False'
])need(guard.includes(s),"whole new source guard retains predicate "+s);
need(guard.includes('record, = self._exchange_locked([(2, 4, left._handle, right._handle)])')&&guard.includes('result.close()')&&guard.includes('primary.add_note('),"guard binds exact runtime request and primary-preserving result cleanup");
need(E.numeric_qualified===false&&E.native_executed===false&&E.Torch_executed===false&&E.CPython_executed===false&&E.full_frontend_qualified===false&&E.nonfinite_runtime_or_Torch_equivalence_qualified===false,"complete extension actual flags remain false");

const observe=A[T+"/observe.py"],readback=A[T+"/readback.py"],reference=A[R+"/reference.py"],referenceRead=A[R+"/read.py"],qualify=A[T+"/qualify.py"];
function requires(source,tokens,label){for(const token of tokens)need(source.includes(token),label+": "+token);}
requires(observe,[
 'elif op == "div":','objects[action["left"]] / objects[action["right"]]',
 'objects[action["left"]].div(objects[action["right"]])','tokens[action["id"]] = value._handle',
 'elif op == "div_refusal":','error.status == 2 and error.opcodes == (2,)',
 'c.need(before == after, "whole committed Owner is unchanged by the shape refusal")',
 'event["complete_Owner_equal"] = True','before_path.write_bytes(before["bytes"])','after_path.write_bytes(after["bytes"])',
 'raise ValueError("incompatible division unexpectedly succeeded")'
],"actual observer new operation and whole rollback");
requires(readback,[
 'cursor.take((2, 4, roles[action["left"]], roles[action["right"]]), label)',
 'cursor.query(handle, action["expected"], label + "/div-metadata")',
 'cursor.take((2, 4, roles[action["left"]], roles[action["right"]]), label, status=2)',
 'event["native_refusal"]["opcodes"] == [2]',
 'before == after and first == event["Owner_before"]["complete_file"]',
 'second == event["Owner_after"]["complete_file"]',
 'descriptor == event["Owner_after"]["descriptor"]',
 'descriptor["length"] == len(before) and descriptor["live"] == 1',
 'event["complete_Owner_equal"] is True',
 'wanted_refusals == [5, 2, 5, 2, 2, 10, 2, 2]',
 'len(host) == 32','len(expected_raw_captures) == 468',
 'actual_native_sessions=3, actual_native_refusals=8',
 'actual_complete_math_cases=128, actual_fixture_actions=1718',
 'actual_native_refusals=16, actual_public_observations=936'
],"independent original wire/readback consumer");
const hostNames=fixture.host_rejections.slice(26).map(r=>r.name);
for(const name of hostNames)need(observe.includes('host_refusal("'+name+'"'),"new declared host boundary is actually executed by observer "+name);
requires(readback,[
 'for row in host[26:30]:','row["native_frames_before"] == row["native_frames_after"] == [primary.at]',
 'host[30]["native_frames_before"] == host[30]["native_frames_after"] == [primary.at, secondary.at]',
 'host[31]["native_frames_before"] == host[31]["native_frames_after"] == [primary.at]'
],"all six new host boundaries require no native requests");
requires(reference,[
 'elif op == "div":','objects[action["left"]] / objects[action["right"]]',
 'objects[action["left"]].div(objects[action["right"]])','elif op == "div_refusal":',
 'C.need(type(error).__name__ == "RuntimeError", "original Torch shape refusal class")',
 'C.need(before == after, "shape refusal preserves every complete reference leaf binding")',
 'raise ValueError("incompatible reference division unexpectedly succeeded")',
 'len(report["cases"]) == 64','sum(len(row["actions"]) for row in report["cases"]) == 859',
 'len(report["captures"]) == 468 and len(exceptions) == 8',
 'complete_cases=64, complete_actions=859, complete_captures=468'
],"pinned real Torch consumer remains explicit without fallback");
requires(referenceRead,[
 'action["op"] == "div_refusal"','error["type"] == action["torch_exception"] == "RuntimeError"',
 'event["complete_leaf_bindings_equal"] is True',
 'event["complete_leaf_bindings_before"] == event["complete_leaf_bindings_after"]',
 'report["complete_captures"] == 468','report["complete_cases"] == 64 and report["complete_actions"] == 859',
 'len(exceptions) == 8','captures=captures, cases=64, actions=859'
],"complete pure reference readback");
requires(qualify,[
 'current["actual_complete_math_cases"] == 128 and current["actual_fixture_actions"] == 1718',
 'current["actual_public_observations"] == 936 and current["actual_native_refusals"] == 16',
 'len(refs) == 468','len(captures) == 468 and received["actual_native_refusals"] == 8',
 'actual_native_observations=936, actual_reference_observations=468',
 'original_baseline_cases=16, autograd_cases=128, original_reference_predicates=11'
],"final two-cold-image comparison census");
for(const [path,names]of [
 [T+"/readback.py",["helper","frames","response","number","f32","bits","expected_binary","request","read_request_journal","load_session","expected_tensor","process_receipt"]],
 [T+"/observe.py",["helper","flat","binary","expected_binary"]],
 [R+"/reference.py",["binary","expected_binary","verify_gradient_access","observed_gradient","full_tensor"]],
 [R+"/read.py",["binary","expected_binary","verify_gradient_access","read_gradient_access","observation"]]
])for(const name of names)need(topFunction(A[path],name)===topFunction(B[path],name),"complete unchanged original protocol/Owner/numerical/warning helper "+path+" "+name);
need(eq(classMethods(readback).methods,classMethods(B[T+"/readback.py"]).methods),"whole original TraceCursor methods and every frame/metadata limit unchanged");
const refCommon=A[R+"/common.py"],refCommonPin=I.current_sources[R+"/common.py"];
for(const name of ["reference.py","read.py","run.py"])need(A[R+"/"+name].includes(refCommonPin.sha256)&&!A[R+"/"+name].includes(I.parent_sources[R+"/common.py"].sha256),"all three real reference importer whole-helper identities "+name);
need(refCommon.includes(I.current_sources[fixturePath].sha256)&&refCommon.includes('contract["fixture"]["bytes"] == 341263'),"reference common follows whole fixture identity before process admission");
for(const p of [T+"/check.py",T+"/getw_source_controls.py"]){
 const text=A[p],sequence=["division = div_guard.bind","subtraction = sub_guard.bind","absolute = abs_guard.bind","negation = neg_guard.bind"];let last=-1;
 for(const s of sequence){const at=text.indexOf(s);need(at>last,"actual complete guard invocation order "+p+" "+s);last=at;}
 requires(text,['contract["production_files"]["'+T+'/div_source.py"]','div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)','division=division'], "whole source guard dependency "+p);
 need((text.match(/division=division/g)||[]).length===(p.endsWith("/check.py")?4:5),"all lineage/control paths pass exact verified Div beforeimages "+p);
}
for(const name of ["sub_source.py","abs_source.py","neg_source.py"]){
 const p=T+"/"+name,text=A[p];requires(text,[
 'division=None','if division is not None:',
 'division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"',
 'division["source_extension_identity"] == contract["division_extension"]["source_extension"]',
 'c.identity(api) == division["current_API_identity"]',
 'c.identity(current_profile) == division["current_profile_identity"]',
 'c.decode(current_profile) == spec',
 'api = division["complete_parent_API"].encode("ascii", "strict")',
 'current_profile = division["complete_parent_profile"].encode("ascii", "strict")',
 'fixture_raw = division["complete_parent_fixture"].encode("ascii", "strict")'
 ],"highest physical source admitted before complete earlier projection "+name);
 need(ledger[p].complete_edits.length===5,"exact five declared projection edits "+name);
}
requires(A[T+"/sub_source.py"],[
 'retained == dict(Tensor=30, Runtime=40, NativeError=1)',
 'decode_sources[0] == decode_sources[1]','pairs_sources[0] == pairs_sources[1]'
],"previously repaired Sub real AST boundary retained");
requires(A[T+"/source_lineage.py"],[
 'division=None','subtraction is not None and absolute is not None and negation is not None',
 'current_api = division["complete_parent_API"].encode("ascii", "strict")',
 'current_profile = division["complete_parent_profile"].encode("ascii", "strict")',
 'c.identity(current_api) == division["parent_API_identity"]',
 'c.identity(current_profile) == division["parent_profile_identity"]'
],"complete Div then Sub/Abs/Neg lineage projection");
need(ledger[T+"/source_lineage.py"].complete_edits.length===2,"only optional signature and complete top projection change source_lineage");
const oldRows=parentLineage.current3908_integration.complete_file_rebindings,newRows=lineage.current3908_integration.complete_file_rebindings;
need(Object.keys(oldRows).length===21&&eq(Object.keys(oldRows),Object.keys(newRows))&&parentLineage.complete_parent_source_derivations===lineage.complete_parent_source_derivations&&eq(parentLineage.parent_source_derivations_identity,lineage.parent_source_derivations_identity),"all21 original historical names and full old source envelope remain unchanged");
const historical=JSON.parse(lineage.complete_parent_source_derivations),lineageBindings=[];let changedHistorical=0;
for(const [name,row]of Object.entries(newRows)){
 const old=oldRows[name],oldest=historical.complete_file_derivations[name];
 need(row.path===old.path&&row.complete_parent===old.complete_parent&&row.complete_parent===oldest.complete_current&&eq(row.parent_identity,old.parent_identity)&&eq(row.parent_identity,oldest.current_identity),"historical source initial whole beforeimage "+name);
 need(eq(U.identity(row.complete_parent),row.parent_identity)&&eq(U.identity(row.complete_current),row.current_identity),"complete historical row whole identities "+name);
 if(row.path in A){need(row.complete_current===A[row.path]&&eq(row.current_identity,pinIdentity(I.current_sources[row.path])),"historical row current production body "+name);}
 else need(row.complete_current===old.complete_current&&eq(row,old),"untouched whole historical production row "+name);
 if(row.complete_current!==old.complete_current){
  changedHistorical++;
  need(eq(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits)&&eq(row.complete_edits.slice(old.complete_edits.length),ledger[row.path].complete_edits),"precise appended final edit suffix "+name);
 }else need(eq(row,old),"entire prior history row remains unchanged "+name);
 transform(row.complete_parent,row.complete_current,row.complete_edits,"historical:"+name);
 lineageBindings.push({historical_path:name,current_path:row.path,parent_identity:row.parent_identity,current_identity:row.current_identity,edits:row.complete_edits.length,old_edits:old.complete_edits.length,changed:row.complete_current!==old.complete_current});
}
need(changedHistorical===12&&lineageBindings.filter(r=>!r.changed).length===9,"exact12 current history updates and9 whole unchanged historical rows");
need(eq(parentLineage.local_gradient_warning_observation,lineage.local_gradient_warning_observation),"complete historical local warning policy remains untouched");

const contract=JSON.parse(A[N+"/contract.json"]),oldContract=JSON.parse(B[N+"/contract.json"]);
const packageContract=JSON.parse(A[N+"/package-contract.json"]),oldPackage=JSON.parse(B[N+"/package-contract.json"]);
const referenceContract=JSON.parse(A[R+"/source-contract.json"]),oldReference=JSON.parse(B[R+"/source-contract.json"]);
const profile=JSON.parse(A[profilePath]),parentProfile=JSON.parse(B[profilePath]);
const pinEdges=[];
function checkMap(now,old,label,pathOf) {
 need(Object.keys(old).every(k=>k in now),"no original whole source pin omitted "+label);
 for(const [key,pin]of Object.entries(now)){const path=pathOf(key);
  if(path in A)need(eq(pin,pinIdentity(I.current_sources[path])),"whole current source consumer pin "+label+" "+path);
  else need(eq(pin,old[key]),"unchanged original prerequisite pin "+label+" "+path);
  pinEdges.push({consumer:label,path,identity:pin,current_candidate:path in A});
 }
}
checkMap(contract.production_files,oldContract.production_files,"main contract",k=>k);
checkMap(contract.installed_package,oldContract.installed_package,"main installed package",k=>N+"/package/"+k);
checkMap(packageContract.installed_package,oldPackage.installed_package,"installed package contract",k=>N+"/package/"+k);
checkMap(referenceContract.complete_reference_files,oldReference.complete_reference_files,"reference contract",k=>k);
need(eq(Object.keys(contract.production_files).filter(k=>!(k in oldContract.production_files)),[N+"/div-extension.json",T+"/div_source.py"]),"only two source prerequisites newly added");
function oldTopUnchanged(now,old,allowed,label){
 need(Object.keys(now).filter(k=>!(k in old)).every(k=>allowed.includes(k)),"no undeclared new contract field "+label);
 for(const k of Object.keys(old))if(!allowed.includes(k))need(eq(now[k],old[k]),"entire unchanged contract value "+label+" "+k);
}
oldTopUnchanged(contract,oldContract,["production_files","installed_package","planned_finite_application","autograd_fixture","reference_contract","source_derivations","planned_reference","canonical_publication_scope","negation_extension","local_gradient_warning_observation","absolute_value_extension","subtraction_extension","division_extension"],"main");
oldTopUnchanged(packageContract,oldPackage,["installed_package","planned_captures_per_image","application_gate_status","planned_total_cases","planned_total_actions","absolute_value_extension","subtraction_extension","division_extension"],"package");
oldTopUnchanged(referenceContract,oldReference,["fixture","complete_reference_files","finite_population","absolute_value_extension","subtraction_extension","division_extension"],"reference");
function restoredEarlier(now,old,key,path,label){
 need(eq(now[key].source_checker,pinIdentity(I.current_sources[path]))&&eq(now[key].division_parent_source_checker,old[key].source_checker)&&now[key].division_beforeimage_adapter===true,"both original and current whole checker pins "+label+" "+key);
 const reverse=JSON.parse(JSON.stringify(now[key]));reverse.source_checker=reverse.division_parent_source_checker;delete reverse.division_parent_source_checker;delete reverse.division_beforeimage_adapter;
 need(eq(reverse,old[key]),"entire preceding source obligation reverses "+label+" "+key);
}
for(const [key,file]of [["negation_extension","neg_source.py"],["absolute_value_extension","abs_source.py"],["subtraction_extension","sub_source.py"]]){
 restoredEarlier(contract,oldContract,key,T+"/"+file,"main");
 restoredEarlier(lineage,parentLineage,key,T+"/"+file,"lineage");
 if(key!=="negation_extension"){restoredEarlier(packageContract,oldPackage,key,T+"/"+file,"package");restoredEarlier(referenceContract,oldReference,key,T+"/"+file,"reference");}
}
const div=contract.division_extension;
need(eq(div.source_extension,pinIdentity(I.current_sources[N+"/div-extension.json"]))&&eq(div.source_checker,pinIdentity(I.current_sources[T+"/div_source.py"]))&&div.source_only===true,"complete source-only Div extension/checker contract binding");
need(div.complete_refusal_fix_publication==="ff3d7e41bd047e0d1ba22c02dd84f38d00e96b0c"&&div.complete_AST_method_census_fix_publication===F.parent&&eq(div.complete_AST_method_census_fix_ready,I.component_bindings.required_Sub_AST_method_census_repair)&&eq(div.complete_refusal_fix_ready,I.component_bindings.required_Sub_refusal_repair),"both actual published prerequisite repair identities are distinct and retained");
for(const record of [div,packageContract.division_extension,referenceContract.division_extension,lineage.division_extension]){
 need(record.native_executed===false&&record.Torch_executed===false&&record.CPython_executed===false&&record.numeric_qualified===false&&record.nonfinite_runtime_or_Torch_equivalence_qualified===false,"no execution or numeric promotion in any Div metadata view");
 need(eq(record.complete_original_methods_by_class,{Tensor:32,Runtime:41,NativeError:1})&&eq(record.complete_current_methods_by_class,{Tensor:34,Runtime:42,NativeError:1})&&record.unchanged_class_methods===74&&record.new_class_methods===77&&eq(record.separately_preserved_local_functions,["_decode.pairs"]),"all metadata method populations use real class suites");
 need(record.additional_cases===8&&record.additional_actions===125&&record.additional_captures===66&&record.additional_grad_actions===25&&record.additional_host_refusals===6&&record.additional_native_shape_refusals===1,"all metadata added populations derive from the whole fixture");
 need(record.unchanged_Owner_and_HIA===true&&record.cache_matmul_and_retain_grad_domain_unchanged===true&&record.actual_raw_values_and_zero_signs_preserved===true&&record.first_order_F32_only===true&&eq(record.rank_domain,[0,1,2,3,4]),"unchanged native ownership and closed-domain obligations");
}
const plan=contract.planned_finite_application;
need(plan.autograd_cases_per_side===census.cases&&plan.fixture_actions_per_side===census.actions&&plan.public_captures_per_side===census.captures&&plan.host_only_rejections_per_side===census.host_refusals&&eq(plan.native_validation_refusals_per_side,statuses),"exact native planned population and all eight refusal values");
need(plan.native_sessions_per_side===3&&plan.supervised_native_observers===2&&plan.selected_same_handle_acquires_balanced_per_side===0&&plan.Python_gradient_math===false&&plan.additional_div_shape_Owner_rollback_required===true,"original three sessions/zero extra canonical drops and new complete rollback");
need(eq(contract.autograd_fixture,pinIdentity(I.current_sources[fixturePath]))&&eq(referenceContract.fixture,contract.autograd_fixture)&&eq(contract.reference_contract,pinIdentity(I.current_sources[R+"/source-contract.json"]))&&eq(contract.source_derivations,pinIdentity(I.current_sources[N+"/source-derivations.json"])),"all complete fixture/reference/lineage identity joins");
need(eq(referenceContract.finite_population,{cases:64,actions:859,captures:468,semantic_refusals:8,native_host_only_boundaries:32})&&contract.planned_reference.complete_cases===64&&contract.planned_reference.complete_actions===859&&contract.planned_reference.complete_captures===468&&eq(contract.planned_reference.actual_exception_classes,Array(8).fill("RuntimeError")),"native/reference entire population joins");
need(packageContract.planned_total_cases===64&&packageContract.planned_total_actions===859&&packageContract.planned_captures_per_image===468&&packageContract.installed_files===11&&packageContract.application_gate_status==="PENDING_ORIGINAL56_PLUS_DIV8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE","whole installed package remains finite and pending runtime");
need(eq(contract.canonical_publication_scope.created_node_operations,profile.autograd_contract.created_node_operations)&&eq(profile.autograd_contract.created_node_operations,[...parentProfile.autograd_contract.created_node_operations,4]),"only native kind4 added to the source-owned operation domain");
for(const [field,value]of Object.entries(oldContract.canonical_publication_scope))if(field!=="created_node_operations")need(eq(contract.canonical_publication_scope[field],value),"unchanged complete canonical publication field "+field);
const warningCurrent={...contract.local_gradient_warning_observation,reference_contract:oldContract.local_gradient_warning_observation.reference_contract};
need(eq(warningCurrent,oldContract.local_gradient_warning_observation)&&eq(referenceContract.local_gradient_warning_observation,oldReference.local_gradient_warning_observation),"complete local warning policy retained apart from whole reference-contract pin");
need(eq(U.identity(rawByRole.original_warning_controls),referenceContract.complete_reference_files[R+"/warning_controls.py"]),"complete existing warning controls whole identity preserved");

function oneMap(text,name,filter) {
 const prefix=name+" = ",selected=[];
 for(const line of text.split("\n")){const t=line.trimStart();if(!t.startsWith(prefix+"{")||!t.endsWith("}"))continue;const value=JSON.parse(t.slice(prefix.length));if(!filter||filter(value))selected.push({line,indent:line.slice(0,line.length-t.length),value});}
 need(selected.length===1,"one whole embedded workflow map "+name);return selected[0];
}
const oldMain=oneMap(B[W],"pins",v=>(N+"/contract.json")in v),newMain=oneMap(A[W],"pins",v=>(N+"/contract.json")in v);
need(A[W].replace(newMain.line,oldMain.line)===B[W],"entire main workflow reverses by its sole source pin map");
checkMap(newMain.value,oldMain.value,"main52 workflow",k=>k);
need(eq(Object.keys(newMain.value).filter(k=>!(k in oldMain.value)),[N+"/div-extension.json",T+"/div_source.py"]),"main source map adds only the two new production sources");
const oldShared=oneMap(B[S],"variants"),newShared=oneMap(A[S],"variants");
need(A[S].replace(newShared.line,oldShared.line)===B[S]&&eq(oldShared.value.main3777,newShared.value.main3777),"entire shared warning workflow and complete main3777 variant retained");
checkMap(newShared.value.main3908.pins,oldShared.value.main3908.pins,"shared warning main3908",k=>k);
function workflowSteps(text,job) {
 const lines=text.split("\n"),jobAt=lines.indexOf("  "+job+":");need(jobAt>=0,"fixed workflow job exists "+job);
 let end=jobAt+1;while(end<lines.length&&!/^  [A-Za-z0-9_-]+:$/.test(lines[end]))end++;
 const body=lines.slice(jobAt,end),stepsAt=body.indexOf("    steps:");need(stepsAt>=0,"fixed unique steps block "+job);
 const entries=[];for(let i=stepsAt+1;i<body.length;i++){const m=/^      -(?: name: (.*))?$/.exec(body[i]);if(m){const name=m[1]||(/^        name: (.*)$/.exec(body[i+1]||"")||[])[1];need(typeof name==="string"&&name.length>0,"whole workflow step name "+job+" "+entries.length);entries.push({name,split:!m[1]});}}
 return entries;
}
const mainSteps=workflowSteps(A[W],"tensor"),parentSteps=workflowSteps(B[W],"tensor"),sharedSteps=workflowSteps(A[S],"source");
need(mainSteps.length===52&&mainSteps.filter(x=>x.split).length===6&&mainSteps.filter(x=>!x.split).length===46&&eq(mainSteps,parentSteps),"52 real main steps:46 inline plus6 split, complete order unchanged");
need(sharedSteps.length===3&&eq(sharedSteps,workflowSteps(B[S],"source")),"all three shared warning steps unchanged");
requires(A[W],['timeout-minutes: 360','cancel-in-progress: false','OMP_NUM_THREADS: "1"','MKL_NUM_THREADS: "1"','OPENBLAS_NUM_THREADS: "1"','if: always()'],"unchanged execution and archive limits");
requires(A[R+"/run.py"],['timeout_seconds=300','custodian.supervise(supervisor, argv, execution, 300, c.ROOT, reads.bind)','expected_reference_children=1','same complete private interpreter in parent and child','report["status"] = "PASS_COMPLETE_FINITE_PUBLIC_AUTOGRAD_REFERENCE_APPLICATION"'],"unchanged supervised reference entry and success gate");
const doc=A[N+"/README.md"]+"\n"+A[N+"/INTEGRATION.md"];
need(doc.includes("64")&&doc.includes("859")&&doc.includes("468")&&doc.includes("SOURCE"),"updated finite documentation distinguishes planned source scope");
for(const [i,row]of read_roster.entries())need(row&&row.ordinal===i&&row.whole_read===true,"complete stable source-read roster "+i);
const result={
 schema:"heptatorch.main3908-div-final-integration-independent-review.v1",
 status:"PASS_COMPLETE_FINAL27_SOURCE_INTERFACE_AND_EXACT_DERIVATIONS_ONLY",
 author_ready:F.header_pins.ready,author_input:F.header_pins.author_input,production_roster:F.header_pins.production_roster,
 source_parent:F.parent,complete_read_roster:read_roster,complete_bounded_reconstructions:joins,
 complete_current_sources:productionRoster,complete_inverse_results:inverseRows,production_files:27,existing_files:25,new_files:2,ordered_edits:editCount,
 original_component_identity_and_scope_retained:true,complete_class_method_bindings:methodBindings,
 actual_class_method_population:{before:{NativeError:1,Tensor:32,Runtime:41},after:{NativeError:1,Tensor:34,Runtime:42},before_total:74,after_total:77,local_pairs_separate:true},
 original_decode_identity:U.identity(originalDecode),complete_fixture_census:census,complete_refusal_sequence:statuses,
 new_case_names:fixture.cases.slice(56).map(c=>c.name),new_host_boundaries:fixture.host_rejections.slice(26),
 signed_zero_lexical_counts:{original_numeric_tokens:65,new_numeric_tokens:25,current_numeric_tokens:90,unchanged_string_occurrences:5,prior_broader_substrings:70,current_broader_substrings:95,original_raw_fixture_inverse_preserved:true},
 complete_historical_row_results:lineageBindings,changed_historical_rows:12,unchanged_historical_rows:9,
 complete_source_pin_edges:pinEdges,complete_main_steps:mainSteps,complete_shared_warning_steps:sharedSteps,
 original_limits_and_all_Owner_frame_warning_and_reference_predicates_retained:true,
 declaration_history_preserved:{prior_class_scan_included_local_pairs:true,prior_inline_only_step_count:46,current_actual_steps:52,prior_signed_zero_substring_counts:[70,95]},
 checks,checks_passed:checks.length,
 scope:{SOURCE_only:true,actual_CPythons_executed:0,actual_native_executed:0,actual_Torch_executed:0,old_component_math_reexecuted:false,author_full_replay_reexecuted:false,actual_logs_read:0,actual_payloads_read:0,START_created:0,refs_written:false,full_transitive_source_closure_reproved:false,actual_Owner_lifecycle_qualified:false,nonfinite_runtime_or_Torch_equivalence_qualified:false,full_frontend_qualified:false,actual_complete_gate_pending:true}
};
return result;
} catch(error) {
 if(error&&typeof error==="object"&&!error.complete_partial_review)error.complete_partial_review={checks,read_roster,joins};
 throw error;
}
}
