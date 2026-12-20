async function reviewSubAstRepairIndependent(inputRaw, readBlobRaw, U, G) {
"use strict";
const I=JSON.parse(inputRaw), checks=[], reads=[], cache=new Map(), complete={}, details={};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), clone=x=>JSON.parse(JSON.stringify(x));
function need(ok,label,detail){const row={ordinal:checks.length,label,pass:!!ok};if(detail!==undefined)row.detail=detail;checks.push(row);if(!ok){const e=new Error("Sub AST independent SOURCE: "+label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}}
function identity(raw,p,label){need(typeof raw==="string",label+" complete text");const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256&&G(raw,U)===p.blob_sha,label+" full byte SHA256 and Git identity");return q;}
async function read(p,label){need(!I.forbidden_whole_blob_shas.includes(p.blob_sha),label+" not a whole large-lineage GET");const row={ordinal:reads.length,label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};reads.push(row);if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);identity(raw,p,label+" cached");return raw;}const raw=await readBlobRaw(p.blob_sha);identity(raw,p,label);cache.set(p.blob_sha,raw);return raw;}
function parse(raw,label){const v=JSON.parse(raw);let count=0,safe=true;function visit(x){if(typeof x==="number"){count++;safe=safe&&Number.isFinite(x)&&(!Number.isInteger(x)||Number.isSafeInteger(x));}else if(x&&typeof x==="object")for(const y of Object.values(x))visit(y);}visit(v);need(safe,label+" complete metadata numbers are finite and all integer literals are safe",{numeric_leaves:count});return v;}
need(I.schema==="heptatorch.sub-AST-repair.independent-fixed-input.v1"&&I.source_only===true&&I.parent_publication==="ff3d7e41bd047e0d1ba22c02dd84f38d00e96b0c","fixed published Sub parent and SOURCE-only input");
for(const p of I.sources)complete[p.role]=await read(p,p.role);
const AReady=parse(complete.ready,"author Ready"), authorInput=parse(complete.replay_input,"author input"), production=parse(complete.production_roster,"production roster"), result=parse(complete.generated_result,"author derivation"), ext=parse(complete.extension,"fixed Sub extension");
const {N,T,R,W,S}=authorInput.paths, lp=N+"/source-derivations.json", gp=T+"/sub_source.py", cp=N+"/contract.json";
need(eq(I.forbidden_whole_blob_shas,[authorInput.before[lp].blob_sha,authorInput.after[lp].blob_sha]),"both exact8MB lineage direct-GET identities refused");
const B={},A={};for(const p of authorInput.production_order){if(p===lp)continue;B[p]=complete["before:"+p];A[p]=complete["after:"+p];identity(B[p],authorInput.before[p],"before "+p);identity(A[p],authorInput.after[p],"after "+p);}
const sourceStorage=[];
for(const tag of ["before","after"]){const storage=authorInput[tag+"_lineage"],m=parse(complete[tag+"_manifest"],tag+" manifest");need(eq(storage.whole,m.whole)&&m.parts.length===9,tag+" exact whole identity and9 ordered pieces");let bytes=0,chars=0;const text=[];for(let n=0;n<m.parts.length;n++){const p=m.parts[n],raw=await read(p,tag+" lineage part "+n);need(p.ordinal===n&&p.byte_offset===bytes&&p.character_offset===chars&&p.character_end===chars+raw.length&&p.bytes<=900000,tag+" piece offsets limit "+n);text.push(raw);bytes+=p.bytes;chars+=raw.length;}const raw=text.join("");identity(raw,m.whole,tag+" complete reconstructed lineage");need(bytes===m.whole.bytes&&chars===(m.character_count??m.whole_characters),tag+" complete coverage EOF");(tag==="before"?B:A)[lp]=raw;sourceStorage.push({tag,manifest:storage.manifest,whole:m.whole,pieces:m.parts.map(p=>({ordinal:p.ordinal,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),direct_whole_GET:false});}
need(production.production_count===7&&eq(production.files.map(p=>p.path),authorInput.production_order),"exact seven production paths in original order");
for(const p of production.files){need(eq({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},authorInput.after[p.path]),"production roster after pin "+p.path);}
function apply(raw,edits,label){let f=raw;for(let i=0;i<edits.length;i++){const e=edits[i];need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string",label+" edit fields "+i);need(f.slice(e.offset,e.offset+e.before.length)===e.before,label+" exact before segment "+i);if(e.before_whole)need(eq(U.identity(f),e.before_whole),label+" intermediate before identity "+i);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);if(e.after_whole)need(eq(U.identity(f),e.after_whole),label+" intermediate after identity "+i);}return f;}
function reverse(raw,edits,label){let f=raw;for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(f.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact after segment "+i);f=f.slice(0,e.offset)+e.before+f.slice(e.offset+e.after.length);}return f;}
need(result.status==="PASS_SOURCE_DERIVATION_ONLY"&&result.complete_source_checks.length===103&&result.complete_source_checks.every(x=>x.pass===true),"author103 SOURCE result preserved without treating it as Python execution");
const fullEdits=[];
for(const p of authorInput.production_order){const d=result.complete_file_derivations[p];need(eq(d.parent_identity,U.identity(B[p]))&&eq(d.current_identity,U.identity(A[p])),p+" full before after identities");need(apply(B[p],d.complete_edits,p)===A[p]&&reverse(A[p],d.complete_edits,p)===B[p],p+" entire forward and inverse");fullEdits.push({path:p,before:authorInput.before[p],after:authorInput.after[p],complete_edits:d.complete_edits});}
const guardEdits=result.complete_file_derivations[gp].complete_edits;
need(guardEdits.length===4&&guardEdits[0].before==="import re\n"&&guardEdits[0].after==="import ast\nimport re\n","only four explicit Python edits including standard AST import");
need(guardEdits[1].before.includes("NativeError.pairs")&&guardEdits[1].after.includes("NativeError.__init__"),"false class-method description corrected with original source preserved");
need(guardEdits[2].before.includes("Tensor=30, Runtime=40, NativeError=2")&&guardEdits[2].after.includes("Tensor=30, Runtime=40, NativeError=1"),"only wrong strict class population repaired");
need(guardEdits[3].before==="        complete_original_methods_by_class=retained, appended_public_methods=2,\n"&&guardEdits[3].after==="        complete_original_methods_by_class=retained,\n        complete_method_population=complete_method_population, appended_public_methods=2,\n","complete new population evidence returned without altering append population");
const expectedASTLines=[
"module_tree = ast.parse(source_text)",
'decode = [node for node in module_tree.body',
'if isinstance(node, ast.FunctionDef) and node.name == "_decode"]',
'c.need(len(decode) == 1, "one original top-level JSON decoder")',
'nested = [node for node in decode[0].body if isinstance(node, ast.FunctionDef)]',
'c.need(len(nested) == 1 and nested[0].name == "pairs",',
'decode_sources.append(ast.get_source_segment(source_text, decode[0]))',
'pairs_sources.append(ast.get_source_segment(source_text, nested[0]))',
'all(type(text) is str for text in decode_sources + pairs_sources)',
'and decode_sources[0] == decode_sources[1]',
'and pairs_sources[0] == pairs_sources[1]',
'actual_runtime_or_numeric_qualification=False'
];
for(const line of expectedASTLines)need(guardEdits[2].after.includes(line),"whole decoder/local-pairs source predicate "+line);
need(A[gp].includes('before = previous.methods(c, parent_api, name)')&&A[gp].includes('after = previous.methods(c, current_api, name)')&&A[gp].includes("set(after) - set(before) == names and set(before) <= set(after)")&&A[gp].includes("all(after[key] == value for key, value in before.items())"),"unchanged complete ClassDef method retention enforces all old bodies and exactly three new methods");
need(!A[gp].includes("NativeError=2"),"new executable guard no longer requires impossible second NativeError method");

function maskedPython(raw){let out="",i=0;while(i<raw.length){let c=raw[i];if(c==="#"){while(i<raw.length&&raw[i]!=="\n"){out+=" ";i++;}continue;}if(c==="'"||c==='"'){const token=raw.slice(i,i+3)===c.repeat(3)?c.repeat(3):c;i+=token.length;out+=" ".repeat(token.length);let done=false;while(i<raw.length){if(raw[i]==="\\"){out+=" ";i++;if(i<raw.length){out+=raw[i]==="\n"?"\n":" ";i++;}continue;}if(raw.slice(i,i+token.length)===token){out+=" ".repeat(token.length);i+=token.length;done=true;break;}out+=raw[i]==="\n"?"\n":" ";i++;}need(done,"fixed Python literal completely closed");continue;}out+=c;i++;}need(out.length===raw.length,"lexical masking preserves every character offset");return out;}
function sourceScope(raw,label){const masked=maskedPython(raw),rl=raw.split("\n"),ml=masked.split("\n"),offsets=[];let at=0;for(const line of rl){offsets.push(at);at+=line.length+1;}
function indent(i){return ml[i].length-ml[i].trimStart().length;}
function end(i,level){let j=i+1;for(;j<ml.length;j++)if(ml[j].trim()&&indent(j)<=level)break;let k=j-1;while(k>i&&!ml[k].trim())k--;return {endLine:k,endOffset:offsets[k]+rl[k].length};}
const classes={},top=[];
need(ml.every(line=>!/^\s*\t/.test(line)),label+" entire fixed source uses explicit space indentation");
for(let i=0;i<ml.length;i++){const cm=/^class ([A-Za-z_]\w*)\b/.exec(ml[i]),fm=/^def ([A-Za-z_]\w*)\(/.exec(ml[i]);if(fm)top.push({name:fm[1],line:i+1,offset:offsets[i],...end(i,0)});if(cm){const range=end(i,0),methods=[],ord={};for(let j=i+1;j<=range.endLine;j++){const m=/^    def ([A-Za-z_]\w*)\(/.exec(ml[j]);if(m){const ordinal=ord[m[1]]||0;ord[m[1]]=ordinal+1;const z=end(j,4);methods.push({name:m[1],ordinal,line:j+1,offset:offsets[j]+4,body:raw.slice(offsets[j]+4,z.endOffset),...z});}}need(!classes[cm[1]],label+" unique class "+cm[1]);classes[cm[1]]={line:i+1,offset:offsets[i],endOffset:range.endOffset,methods};}}
const dec=top.filter(x=>x.name==="_decode");need(dec.length===1,label+" one top-level decoder");const d=dec[0],nested=[];for(let j=d.line;j<=d.endLine;j++){const m=/^    def ([A-Za-z_]\w*)\(/.exec(ml[j]);if(m){const e=end(j,4);nested.push({name:m[1],line:j+1,offset:offsets[j]+4,body:raw.slice(offsets[j]+4,e.endOffset)});}}
return {classes,decode:{...d,body:raw.slice(d.offset,d.endOffset)},nested,indentedDefinitions:[...masked.matchAll(/^    def /gm)].length,masked};}
const currentAPI=complete.current_API,parentAPI=ext.complete_parent_API;
need(eq(U.identity(parentAPI),ext.parent_API_identity)&&eq(U.identity(currentAPI),ext.current_API_identity),"unchanged complete Abs parent and Sub current API identities");
need(apply(parentAPI,ext.complete_API_edits,"original five API source edits")===currentAPI&&reverse(currentAPI,ext.complete_API_edits,"original five API source edits")===parentAPI,"actual method sources derive from original fixed API without editing production");
const old=sourceScope(parentAPI,"parent API"),cur=sourceScope(currentAPI,"current API"),countsBefore={Tensor:30,Runtime:40,NativeError:1},countsAfter={Tensor:32,Runtime:41,NativeError:1},methodRows=[];
need(eq(Object.keys(old.classes),["NativeError","Tensor","Runtime"])&&eq(Object.keys(cur.classes),Object.keys(old.classes)),"only three actual top-level Python classes");
for(const name of Object.keys(countsBefore)){const a=old.classes[name].methods,b=cur.classes[name].methods;need(a.length===countsBefore[name]&&b.length===countsAfter[name],name+" exact direct class-body method counts");const index=new Map(b.map(x=>[x.name+"#"+x.ordinal,x]));for(const m of a){const key=m.name+"#"+m.ordinal,n=index.get(key);need(!!n&&n.body===m.body,"complete old method unchanged "+name+"."+key);methodRows.push({class:name,name:m.name,ordinal:m.ordinal,old_line:m.line,current_line:n.line,whole_identity:U.identity(m.body),byte_equal:true});}const added=b.filter(x=>!a.some(y=>y.name===x.name&&y.ordinal===x.ordinal));need(eq(added.map(x=>x.name),name==="Tensor"?["sub","__sub__"]:name==="Runtime"?["_sub"]:[]),"only expected new class methods "+name);}
need(methodRows.length===71&&Object.values(cur.classes).reduce((n,x)=>n+x.methods.length,0)===74,"true class total71 original and74 current");
need(eq(old.classes.NativeError.methods.map(x=>x.name),["__init__"])&&eq(cur.classes.NativeError.methods.map(x=>x.name),["__init__"]),"NativeError only __init__; no synthetic pairs member");
need(old.nested.length===1&&cur.nested.length===1&&old.nested[0].name==="pairs"&&cur.nested[0].name==="pairs","one real local pairs function in each top-level _decode");
need(old.decode.body===cur.decode.body&&old.nested[0].body===cur.nested[0].body,"entire original decoder and nested pairs bytes unchanged");
need(old.indentedDefinitions===72&&cur.indentedDefinitions===75,"old72/current75 describe indented definitions including the separate local function");
const cx=parse(complete.counterexample,"counterexample"),failed=parse(complete.original_failure,"original380 failure");
need(cx.complete_API===currentAPI&&cx.complete_actual_neg_source===complete.original_methods&&cx.complete_published_Sub_guard===B[gp],"counterexample embeds entire actual API, methods module and published guard");
need(complete.original_methods.includes(cx.complete_actual_AST_methods_function),"whole actual AST methods definition occurs unchanged in full neg module");
for(const text of ["tree = ast.parse(source)","isinstance(node, ast.ClassDef) and node.name == name","for node in matches[0].body:","if isinstance(node, ast.FunctionDef):","result[(node.name, ordinal)] = ast.get_source_segment(source, node)"])need(cx.complete_actual_AST_methods_function.includes(text),"actual original ClassDef helper semantic "+text);
need(!cx.complete_actual_AST_methods_function.includes("ast.walk"),"original helper does not include nested definitions");
need(eq(cx.complete_source_reviewer_failure,failed)&&failed.complete_checks.length===380&&failed.complete_checks.slice(0,-1).every(x=>x.pass===true)&&failed.complete_checks.at(-1).pass===false,"complete380-check SOURCE failure and every preceding result retained");
need(failed.complete_result_returned===false&&failed.production_changed===false&&failed.Python_executed===false&&failed.native_executed===false,"old failure neither executed Python nor produced a returned full result");
need(failed.reviewer.blob_sha===I.sources.find(x=>x.role==="original_failed_reviewer").blob_sha,"failure binds complete failed reviewer source");
const correction=parse(complete.metadata_generator_correction,"generator correction");
need(correction.complete_after===complete.generator&&apply(correction.complete_before,[correction.edit],"metadata generator correction")===correction.complete_after&&reverse(correction.complete_after,[correction.edit],"metadata generator correction")===correction.complete_before,"complete previous generator and unique map-selection edit invert exactly");
need(correction.first_generated_complete_result_not_returned_or_saved===true&&correction.complete_first_failure.checks.at(-1).pass===false&&typeof correction.complete_first_failure.stack==="string","original generator failure and absent complete first result explicitly preserved");
const lineageBefore=parse(B[lp],"before lineage"),lineageAfter=parse(A[lp],"after lineage");
for(const k of Object.keys(lineageBefore))if(k!=="subtraction_extension")need(eq(lineageBefore[k],lineageAfter[k]),"whole unchanged lineage field "+k);
const hist=lineageBefore.current3908_integration.complete_file_rebindings;need(Object.keys(hist).length===21,"exact21 current whole historical source rows");
const historicalRows=[];
for(const [path,row] of Object.entries(hist)){const newer=lineageAfter.current3908_integration.complete_file_rebindings[path];need(eq(row,newer),"entire historical row unmodified "+path);need(eq(U.identity(row.complete_parent),row.parent_identity)&&eq(U.identity(row.complete_current),row.current_identity),"both complete historical source identities "+path);need(apply(row.complete_parent,row.complete_edits,"historical "+path)===row.complete_current&&reverse(row.complete_current,row.complete_edits,"historical "+path)===row.complete_parent,"entire historical forward and inverse "+path);historicalRows.push({path,parent_identity:row.parent_identity,current_identity:row.current_identity,edits:row.complete_edits.length,unchanged_complete_row:true});}
need(lineageBefore.complete_parent_source_derivations===lineageAfter.complete_parent_source_derivations,"all3669457 character original parent lineage remains byte exact");

const fixtureRaw=apply(ext.complete_parent_fixture,ext.complete_fixture_edits,"fixed original Sub fixture derivation");
need(eq(U.identity(fixtureRaw),ext.current_fixture_identity),"complete existing56-case fixture identity unchanged");
const fixture=parse(fixtureRaw,"unchanged56-case fixture");
const statuses=fixture.cases.flatMap(c=>c.actions.filter(a=>Object.prototype.hasOwnProperty.call(a,"native_status")).map(a=>a.native_status));
need(eq(statuses,[5,2,5,2,2,10,2]),"all seven exact existing refusal statuses unchanged");
const oldMetaKeys=["source_checker","complete_original_methods_by_class","unchanged_class_methods_including_NativeError_pairs","new_class_methods_including_NativeError_pairs"];
const newMetaKeys=["source_checker","complete_original_methods_by_class","historical_text_scanner_classification","unchanged_class_methods_including_NativeError","new_class_methods_including_NativeError","separately_preserved_local_decode_pairs","unchanged_indented_definitions_including_decode_pairs","new_indented_definitions_including_decode_pairs","method_population_correction"];
function omit(o,keys){return Object.fromEntries(Object.entries(o).filter(([k])=>!keys.includes(k)));}
const metadataRows=[];
for(const path of [R+"/source-contract.json",N+"/package-contract.json",lp,cp]){const b=parse(B[path],"metadata before "+path),a=parse(A[path],"metadata after "+path),x=b.subtraction_extension,y=a.subtraction_extension;
need(eq(x.complete_original_methods_by_class,{Tensor:30,Runtime:40,NativeError:2})&&x.unchanged_class_methods_including_NativeError_pairs===72&&x.new_class_methods_including_NativeError_pairs===75,path+" complete old incorrect classification preserved as original fact");
need(eq(y.complete_original_methods_by_class,countsBefore)&&y.unchanged_class_methods_including_NativeError===71&&y.new_class_methods_including_NativeError===74,path+" corrected strict71 and74 class census");
need(y.separately_preserved_local_decode_pairs===1&&y.unchanged_indented_definitions_including_decode_pairs===72&&y.new_indented_definitions_including_decode_pairs===75,path+" local function independently accounted for without erasure");
need(eq(y.historical_text_scanner_classification.complete_original_methods_by_class,x.complete_original_methods_by_class)&&y.historical_text_scanner_classification.unchanged_class_methods_including_NativeError_pairs===72&&y.historical_text_scanner_classification.new_class_methods_including_NativeError_pairs===75&&y.historical_text_scanner_classification.meaning.includes("not actual ClassDef.body methods"),path+" historical misclassification remains explicitly distinct");
need(eq(y.source_checker,U.identity(A[gp]))&&eq(x.source_checker,U.identity(B[gp])),path+" before and after whole source-checker pins");
need(eq(omit(x,oldMetaKeys),omit(y,newMetaKeys)),path+" every other complete Sub source, math, Owner and fixture field unchanged");
const c=y.method_population_correction;
need(eq(c,result.correction)&&eq(c.original_source_counterexample,authorInput.counterexample)&&eq(c.original_class_methods,countsBefore)&&eq(c.current_class_methods,countsAfter)&&c.original_class_method_count===71&&c.current_class_method_count===74,path+" correction bound to full counterexample and independently verified populations");
need(c.separately_preserved_local_function==="_decode.pairs"&&c.local_function_count===1&&c.original_indented_function_count_including_local===72&&c.current_indented_function_count_including_local===75,path+" nested-function correction exact");
need(c.source_only===true&&c.complete_original_API_unchanged===true&&c.complete_current_API_unchanged===true&&c.numeric_Owner_lifecycle_and_refusal_predicates_unchanged===true&&c.Python_executed===false&&c.native_executed===false&&c.Torch_executed===false,path+" source-only and no changed behavioral claims");
if(path!==cp)need(eq(omit(b,["subtraction_extension"]),omit(a,["subtraction_extension"])),path+" whole non-Sub top-level metadata unchanged");
metadataRows.push({path,before:U.identity(B[path]),after:U.identity(A[path]),checker:y.source_checker,original_class_methods:y.complete_original_methods_by_class,current_class_methods:c.current_class_methods,separate_local_functions:1,complete_unrelated_metadata_unchanged:true});}
const cb=parse(B[cp],"main contract before"),ca=parse(A[cp],"main contract after"),expected=clone(cb),pinEdges=[];
expected.subtraction_extension=ca.subtraction_extension;
for(const path of authorInput.production_order)if(Object.prototype.hasOwnProperty.call(expected.production_files,path)){need(eq(cb.production_files[path],U.identity(B[path])),path+" exact preceding main production pin");expected.production_files[path]=U.identity(A[path]);pinEdges.push({consumer:cp,field:["production_files",path],target:path,before:U.identity(B[path]),after:U.identity(A[path])});}
expected.source_derivations=U.identity(A[lp]);expected.reference_contract=U.identity(A[R+"/source-contract.json"]);
expected.planned_reference.reference_contract=expected.reference_contract;expected.local_gradient_warning_observation.reference_contract=expected.reference_contract;
need(eq(expected,ca),"entire main contract equals only four production source pins, both lineage pins, three reference consumers and corrected metadata");
for(const field of [["source_derivations"],["reference_contract"],["planned_reference","reference_contract"],["local_gradient_warning_observation","reference_contract"]]){const target=field[0]==="source_derivations"?lp:R+"/source-contract.json";let b=cb,a=ca;for(const k of field){b=b[k];a=a[k];}need(eq(b,U.identity(B[target]))&&eq(a,U.identity(A[target])),"full dependency edge "+field.join("."));pinEdges.push({consumer:cp,field,target,before:b,after:a});}
need(eq(ca.planned_finite_application.native_validation_refusals_per_side,statuses)&&eq(ca.planned_finite_application,cb.planned_finite_application)&&eq(ca.autograd_fixture,cb.autograd_fixture)&&eq(ca.installed_package,cb.installed_package),"no numeric, lifecycle, package or previous seven-refusal predicate changes");
function maps(raw,name){return [...raw.matchAll(new RegExp("^(\\\\s*)"+name+" = (\\\\{.*\\\\})$","gm"))];}
function pinMaps(raw,name){return raw.split("\n").map((line,i)=>({line,i})).filter(x=>new RegExp("^\\\\s*"+name+" = \\\\{.*\\\\}$").test(x.line));}
function workflowMaps(raw,name){const re=name==="pins"?/^(\s*)pins = (\{.*\})$/gm:/^(\s*)variants = (\{.*\})$/gm;return [...raw.matchAll(re)].map(m=>({match:m[0],offset:m.index,indent:m[1],value:parse(m[2],"workflow "+name+" map")}));}
const workflows=[];
for(const [path,name]of [[W,"pins"],[S,"variants"]]){const bm=workflowMaps(B[path],name),am=workflowMaps(A[path],name);need(bm.length===am.length,"same count of complete workflow maps "+path);
const bsel=bm.filter(x=>name==="variants"||Object.prototype.hasOwnProperty.call(x.value,cp)),asel=am.filter(x=>name==="variants"||Object.prototype.hasOwnProperty.call(x.value,cp));need(bsel.length===1&&asel.length===1,"unique actual consumer map "+path);const b=bsel[0],a=asel[0],v=clone(b.value);
if(name==="pins"){for(const target of authorInput.production_order)if(Object.prototype.hasOwnProperty.call(v,target)){need(eq(v[target],U.identity(B[target])),"old workflow whole pin "+target);v[target]=U.identity(A[target]);pinEdges.push({consumer:path,field:["pins",target],target,before:U.identity(B[target]),after:U.identity(A[target])});}}
else{const target=R+"/source-contract.json";need(eq(v.main3908.pins[target],U.identity(B[target])),"old shared warning whole reference pin");v.main3908.pins[target]=U.identity(A[target]);need(eq(v.main3777,b.value.main3777),"whole main3777 warning variant unchanged");pinEdges.push({consumer:path,field:["variants","main3908","pins",target],target,before:U.identity(B[target]),after:U.identity(A[target])});}
need(eq(a.value,v),"all complete workflow map fields and identities exact "+path);
need(B[path].slice(0,b.offset)+a.match+B[path].slice(b.offset+b.match.length)===A[path],"complete workflow outside sole source pin map byte exact "+path);
const ed=result.complete_file_derivations[path].complete_edits;need(ed.length===1&&ed[0].before===b.match&&ed[0].after===a.match&&ed[0].offset===b.offset,"sole workflow edit is full map replacement "+path);
function steps(raw){const lines=raw.split("\n"),header=lines.map((s,i)=>({s,i})).filter(x=>x.s==="    steps:");need(header.length===1,path+" exactly one fixed workflow steps sequence");const out=[];for(let i=header[0].i+1;i<lines.length;i++){if(/^    [^\s]/.test(lines[i])||/^  [^\s]/.test(lines[i])||/^[^\s]/.test(lines[i]))break;if(/^      - name:/.test(lines[i]))out.push({line:i+1,layout:"inline",name:lines[i].slice("      - name: ".length)});else if(/^      -\s*$/.test(lines[i])){need(/^        name:/.test(lines[i+1]),path+" bare sequence item has explicit next-line name");out.push({line:i+1,name_line:i+2,layout:"split",name:lines[i+1].slice("        name: ".length)});}else if(/^      -/.test(lines[i]))need(false,path+" unsupported unexamined step layout");}return out;}
const oldSteps=steps(B[path]),newSteps=steps(A[path]);need(eq(oldSteps,newSteps),"all step line positions, names and sequence unchanged "+path);
need(newSteps.length===(path===W?52:3),"actual complete workflow census "+path,{count:newSteps.length,inline:newSteps.filter(x=>x.layout==="inline").length,split:newSteps.filter(x=>x.layout==="split").length});
workflows.push({path,before:authorInput.before[path],after:authorInput.after[path],complete_steps:newSteps,only_pin_map_changed:true});}
need(AReady.production_closure.main_workflow_steps===46&&workflows[0].complete_steps.length===52,"author Ready46 count is preserved but independently corrected to52, not inherited as true");
const reportDiscrepancy={status:"CONFIRMED_REPORT_ONLY_CENSUS_ERROR_NO_PRODUCTION_CHANGE",author_ready:I.sources.find(x=>x.role==="ready"),field:"production_closure.main_workflow_steps",reported:46,complete_actual_source_steps:52,inline_dash_name_steps:46,split_dash_then_name_steps:6,source_workflow_before:authorInput.before[W],source_workflow_after:authorInput.after[W],original_workflow_changed_outside_pin_map:false,old_claim_preserved:true,production_blocker:false};
const sourceOnly=[AReady.scope.Python_executed,AReady.scope.native_executed,AReady.scope.Torch_executed,AReady.scope.actual_logs_read,AReady.scope.actual_payload_read,AReady.scope.START_created,AReady.scope.refs_written,AReady.scope.full_frontend_qualified];
need(sourceOnly.every(x=>x===false)&&I.source_only===true,"actual/CPython/native/Torch/log/payload/START/ref qualification all remain absent");
return {
schema:"heptatorch.sub-AST-repair.independent-complete-SOURCE-review.v1",
status:"PASS_SEVEN_SOURCE_REPAIR_WITH_REPORT_ONLY_WORKFLOW_CENSUS_CORRECTION",
parent_publication:I.parent_publication,
complete_author_Ready:I.sources.find(x=>x.role==="ready"),
complete_production_roster:production,
complete_checks:checks,check_count:checks.length,
complete_read_roster:reads,
unique_source_objects:cache.size,
complete_source_storage:sourceStorage,
complete_seven_file_forward_inverse:fullEdits,
class_method_scope:{original:countsBefore,current:countsAfter,original_count:71,current_count:74,complete_retained_method_bindings:methodRows,original_complete_decode:old.decode.body,current_complete_decode:cur.decode.body,original_complete_pairs:old.nested[0].body,current_complete_pairs:cur.nested[0].body,original_indented_definitions:72,current_indented_definitions:75,actual_original_methods_helper:cx.complete_actual_AST_methods_function,CPython_AST_executed:false,review_method:"independent comment/string-masked fixed-source scope scan and complete original AST-helper source inspection"},
complete21_historical_source_bindings:historicalRows,
complete_four_metadata_bindings:metadataRows,
complete_dependency_pin_edges:pinEdges,
complete_workflow_steps:workflows,
report_only_discrepancy:reportDiscrepancy,
retained_history:{counterexample:authorInput.counterexample,complete_original380_failure:I.sources.find(x=>x.role==="original_failure"),complete_original_failed_reviewer:I.sources.find(x=>x.role==="original_failed_reviewer"),generator_correction:I.sources.find(x=>x.role==="metadata_generator_correction"),old_complete_source_failure_returned:false,old_reports_rewritten:false},
unchanged_fixture:{whole_identity:ext.current_fixture_identity,cases:fixture.cases.length,native_refusal_statuses:statuses,math_not_reexecuted:true},
scope:{SOURCE_only:true,seven_file_source_repair_approved:true,author_ready_every_claim_inherited:false,production_API_changed:false,profile_changed:false,fixture_changed:false,HIA_changed:false,Owner_changed:false,numeric_changed:false,lifecycle_changed:false,resource_limits_changed:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_log_read:false,actual_payload_read:false,START_created:false,refs_written:false,full_frontend_qualified:false,old_Div27_guard_approved:false}
};
}
