function reviewSquareComponentIndependent(packet,rawBySha,U,G) {
"use strict";
const checks=[],sourceRows=[],functionRows=[],caseRows=[],wordRows=[],routeRows=[],history=[];
function need(value,label,detail){if(!value){const e=new Error("Square independent SOURCE: "+label);e.complete_checks=checks;e.detail=detail===undefined?null:detail;throw e;}checks.push({label,pass:true,...detail===undefined?{}:{detail}});}
function same(a,b){if(typeof a!==typeof b)return false;if(typeof a==="number")return Object.is(a,b);if(a===null||b===null||typeof a!=="object")return a===b;if(Array.isArray(a)!==Array.isArray(b))return false;const ka=Object.keys(a),kb=Object.keys(b);return ka.length===kb.length&&ka.every((k,i)=>k===kb[i]&&same(a[k],b[k]));}
const ident=raw=>U.identity(raw),pin=raw=>({blob_sha:G(raw,U),...ident(raw)});
function get(sha){need(typeof rawBySha[sha]==="string","complete source text present "+sha);return rawBySha[sha];}
function j(sha){return JSON.parse(get(sha));}
for(const [i,row] of packet.rows.entries()){const raw=get(row.blob_sha),p=pin(raw);need(row.ordinal===i,"ordered source row "+i);need(p.blob_sha===row.blob_sha&&p.bytes===row.bytes&&p.sha256===row.sha256,"whole SHA/bytes/Git source "+i);sourceRows.push({...row,verified:true});}
need(new Set(packet.rows.map(r=>r.blob_sha)).size===packet.rows.length,"each fixed whole source read once");
need(packet.source_read_count===packet.rows.length&&packet.source_read_bytes===packet.rows.reduce((n,r)=>n+r.bytes,0),"exact complete SOURCE read population");
const R=j(packet.author_ready.blob_sha),roster=j(packet.author_roster.blob_sha);
need(roster.files.length===35&&R.publication_files===35,"author complete35 source roster");
for(const row of roster.files){const p=pin(get(row.blob_sha));need(p.bytes===row.bytes&&p.sha256===row.sha256,"author complete roster identity "+row.path);}
function reconstruct(sha,label){const m=j(sha);need(m.whole_aggregate_created===false&&m.separator===""&&m.part_maximum_bytes===800000,"unaltered source part format "+label);let raw="",at=0;
for(const [i,p] of m.complete_parts.entries()){const r=get(p.blob_sha);need(p.ordinal===i&&p.start===at&&p.end===at+p.bytes&&p.bytes<=800000,"exact contiguous source part "+label+" "+i);need(same(ident(r),{bytes:p.bytes,sha256:p.sha256}),"source part full identity "+label+" "+i);raw+=r;at=p.end;}
need(same(pin(raw),m.whole)&&at===m.whole.bytes,"complete reconstructed source identity "+label);return {manifest:m,raw,value:JSON.parse(raw)};}
const composition=reconstruct(packet.composition_manifest,"composition"),cut=reconstruct(packet.source_cut_manifest,"source-cut"),C=composition.value,S=cut.value;
const sel=j(R.complete_inputs.selection.blob_sha),original=j(R.complete_inputs.composition.blob_sha),additions=j(R.complete_inputs.fixture_additions.blob_sha);
need(C.status==="PASS_SOURCE_COMPOSITION_ONLY"&&S.status==="PASS_COMPLETE_SELECTED_SOURCE_ONLY","author SOURCE scopes retained");
need(C.Div_publication===null&&S.Div_publication===null&&R.logical_parent.publication===null,"original component parent-publication null retained");
need(C.logical_Div_ready===S.logical_Div_ready&&C.logical_Div_ready===original.logical_Div_ready,"single frozen logical Div parent");
const pub=j(packet.actual_Div_publication.Ready.blob_sha),prod=j(packet.actual_Div_publication.production_roster.blob_sha);
need(pub.commit===packet.actual_Div_publication.commit&&pub.tree===packet.actual_Div_publication.tree&&pub.all_production_bytes_exact===true,"separate subsequent actual Div publication binding");
need(pub.commit==="1352eeebb347f6c07702da5f58e6b6779ceb57b9"&&pub.production_paths===27,"fixed real Div27 SOURCE publication");
const rolePaths={API:"tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/tensors.py",profile:"tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",fixture:"tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json"};
for(const name of ["API","profile","fixture"]){const p=R.complete_inputs.whole_beforeimages[name],r=get(p.blob_sha),q=prod.find(x=>x.path===rolePaths[name]);need(r===C.complete_before[name]&&r===original[name],"exact before full text "+name);need(q&&q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256,"same full Div production beforeimage "+name);}
const afterPinNames={API:"394fabdae5891c040d5301e86873aeb1c11228c0",profile:"51d790b4d4739634f6eba493fc29e943e62425c9",fixture:"fe31899620eb3781319d78e54bae654b8d79a184"};
for(const [name,sha] of Object.entries(afterPinNames))need(get(sha)===C.complete_after[name],"exact entire new candidate "+name);
const evolving={...C.complete_before};need(C.complete_edits.length===8,"eight exact component edits");
const editRows=[];
for(const [i,e] of C.complete_edits.entries()){const old=evolving[e.file];need(same(ident(old),e.before_whole),"edit whole before "+i);need(Number.isSafeInteger(e.offset)&&e.offset>=0&&old.slice(e.offset,e.offset+e.before.length)===e.before,"edit exact replaced span "+i);const n=old.slice(0,e.offset)+e.after+old.slice(e.offset+e.before.length);need(same(ident(n),e.after_whole),"edit whole after "+i);evolving[e.file]=n;editRows.push({ordinal:i,file:e.file,label:e.label,offset:e.offset,before:ident(e.before),after:ident(e.after),before_whole:e.before_whole,after_whole:e.after_whole});}
need(same(evolving,C.complete_after),"all four complete afterimages reconstructed");
for(let i=C.complete_edits.length-1;i>=0;i--){const e=C.complete_edits[i],raw=evolving[e.file];need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"inverse exact replaced span "+i);evolving[e.file]=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);need(same(ident(evolving[e.file]),e.before_whole),"inverse whole before "+i);}
need(same(evolving,C.complete_before),"entire four-file reverse equals originals");
need(C.complete_after.baseline===C.complete_before.baseline&&C.complete_before.baseline===get(R.complete_inputs.baseline.blob_sha),"baseline8 complete bytes preserved");
need(JSON.parse(C.complete_after.baseline).cases.length===8,"unchanged baseline eight cases");
const oldFixture=JSON.parse(C.complete_before.fixture),fixture=JSON.parse(C.complete_after.fixture),oldProfile=JSON.parse(C.complete_before.profile),profile=JSON.parse(C.complete_after.profile);
need(oldFixture.cases.length===64&&fixture.cases.length===72,"exact old64/new72 cases");
for(let i=0;i<64;i++)need(same(oldFixture.cases[i],fixture.cases[i]),"prior case full values and signed zero unchanged "+i);
need(same(fixture.cases.slice(64),additions.cases),"exact complete eight appended cases");
need(same(oldFixture.host_rejections,fixture.host_rejections.slice(0,32))&&same(additions.host_rejections,fixture.host_rejections.slice(32)),"old32 and new3 full host refusals");
for(const k of Object.keys(oldFixture))if(k!=="cases"&&k!=="host_rejections")need(same(oldFixture[k],fixture[k]),"unchanged fixture field "+k);
const pp=JSON.parse(C.complete_after.profile);delete pp.square_extension;delete pp.domain.square;
need(pp.autograd_contract.ordinary_operations.pop()==="square"&&pp.autograd_contract.created_node_operations.pop()===51,"sole profile graph additions");
pp.autograd_contract.metadata_dtype_origin=pp.autograd_contract.metadata_dtype_origin.replace("/square/gradient","/gradient");
need(same(pp,oldProfile),"full profile reverse removes only square scope");
need(profile.square_extension.request[0]===3&&profile.square_extension.request[1]===16&&profile.square_extension.created_graph_kind===51,"public3/op16/kind51 profile");
for(const key of ["Python_gradient_math","actual_native_executed","actual_reference_executed","actual_lifecycle_qualified","nonfinite_runtime_or_Torch_equivalence_qualified"])need(profile.square_extension[key]===false,"square no unsupported execution claim "+key);
function classMethods(raw){const lines=raw.split("\n"),rows=[],classes=[],counts={};let cls=null,start=-1,occur={};
for(let i=0;i<lines.length;i++){const c=/^class (NativeError|Tensor|Runtime)(?:\([^)]*\))?:$/.exec(lines[i]);if(c){cls=c[1];start=i;occur={};classes.push(cls);counts[cls]=0;continue;}if(cls&&/^\S/.test(lines[i])&&i!==start){cls=null;continue;}if(!cls)continue;const m=/^    def ([A-Za-z_]\w*)\(/.exec(lines[i]);if(!m)continue;let first=i;while(first>start&&/^    @/.test(lines[first-1]))first--;let end=i+1;while(end<lines.length&&!/^\S/.test(lines[end])&&!/^    (?:def |@)/.test(lines[end]))end++;while(end>i+1&&lines[end-1]==="")end--;const n=occur[m[1]]||0;occur[m[1]]=n+1;counts[cls]++;rows.push({key:cls+"."+m[1]+"#"+n,body:lines.slice(first,end).join("\n")+"\n"});}
return {classes,counts,rows};}
function topFunction(raw,name){const at=raw.indexOf("\ndef "+name+"(")+1;need(at>0,"actual top-level function "+name);const tail=raw.slice(at),m=/\n(?:def |class )/.exec(tail);return m?tail.slice(0,m.index+1):tail;}
const beforeMethods=classMethods(C.complete_before.API),afterMethods=classMethods(C.complete_after.API),bm=new Map(beforeMethods.rows.map(x=>[x.key,x.body])),am=new Map(afterMethods.rows.map(x=>[x.key,x.body]));
need(beforeMethods.rows.length===77&&afterMethods.rows.length===79&&beforeMethods.counts.NativeError===1&&afterMethods.counts.NativeError===1,"actual direct class method population 77 to79");
for(const [k,v] of bm)need(am.get(k)===v,"whole prior class method unchanged "+k);
need(same([...am.keys()].filter(k=>!bm.has(k)),["Tensor.square#0","Runtime._square#0"]),"only two new direct class methods");
need(topFunction(C.complete_before.API,"_decode")===topFunction(C.complete_after.API,"_decode")&&topFunction(C.complete_after.API,"_decode").includes("    def pairs(items):"),"nested decode.pairs complete and separate from NativeError");
const sq=am.get("Runtime._square#0"),ta=am.get("Tensor.square#0");
need(ta.includes("def square(self):")&&ta.includes("return self._live()._square(self)"),"one-argument public Tensor.square delegation");
const normalized=sq.replace("def _square(","def _abs(").replace("[(3, 16, value._handle)]","[(3, 26, value._handle)]").replace('"square metadata failure cleanup: "','"abs metadata failure cleanup: "');
need(normalized===am.get("Runtime._abs#0"),"new runtime square is exact original abs lifecycle adapter with three explicit substitutions");
need(sq.indexOf("self._check_open()")<sq.indexOf("self._drain_locked()")&&sq.indexOf("self._drain_locked()")<sq.indexOf("self._require_tensor(value)")&&sq.indexOf("self._require_tensor(value)")<sq.indexOf("self._exchange_locked"),"locked checks and pending releases precede native request");
need((sq.match(/self\._exchange_locked/g)||[]).length===1&&sq.includes("record, = self._exchange_locked([(3, 16, value._handle)])"),"one actual unary exchange and no numerical fallback");
need(sq.includes("except BaseException as primary:")&&sq.includes("result.close()")&&sq.includes("except BaseException as cleanup:")&&sq.includes("primary.add_note(")&&/\n                raise\n$/.test(sq),"preserve metadata primary error and record cleanup secondary");
need(!sq.includes("_grad_acquires")&&!sq.includes("_matmul_operand")&&!sq.includes("retain_grad"),"square does not extend special ownership or matmul/retain provenance");
const plan=j(sel.plan.blob_sha),abi=j(sel.current_ABI.blob_sha),div=j(sel.Div_cut.blob_sha),owner=get(sel.Owner.blob_sha);
need(same(S.source,plan.source)&&same(profile.source,S.source)&&same(profile.native,S.native_image),"fixed original source/image whole identities");
need(S.complete_support_module===owner&&abi.complete_support_module===owner&&div.complete_support_module===owner&&same(ident(owner),S.Owner)&&same(S.Owner,profile.Owner),"entire unchanged Owner support module");
need(same(S.original_builder_limits,plan.unchanged_original_builder_limits)&&same(S.original_packing_limits,plan.unchanged_original_packing_limits),"all original builder and packing budgets unchanged");
need(same(S.source_population,{functions:3908,objects:64,calls:43583,external_calls:32732}),"original current3908 source population retained");
need(sel.module_pins.length===38&&S.complete_module_origins.length===38&&same(sel.module_pins,S.complete_module_origins),"complete38 module roster");
const modules=new Map();
for(const p of sel.module_pins){const raw=get(p.blob_sha),row=plan.unit_roster.find(x=>x.path===p.path);need(row&&same(row.source,ident(raw))&&raw.length===p.bytes,"whole ASCII module and original plan "+p.path);modules.set(p.path,raw);}
need(S.complete_selected_functions.length===234&&sel.selected_functions.length===234,"all234 original function bodies selected");
const sourceByName=new Map(S.complete_selected_functions.map(f=>[f.name,f])),allPrior=new Map(),priorOccurrences=[];
for(const pack of [abi,div])for(const f of pack.complete_selected_functions){if(allPrior.has(f.name))need(allPrior.get(f.name).body===f.body,"overlapping historical function unchanged "+f.name);allPrior.set(f.name,f);priorOccurrences.push(f.name);}
const added=[],inherited=[];
for(const [i,f] of S.complete_selected_functions.entries()){const selected=sel.selected_functions[i],path=f.module.replace("tools/current_runtime/main3884_call_forwarders_source_v1/",""),raw=modules.get(path);need(selected.name===f.name&&selected.module_path===path&&selected.offset===f.offset&&selected.bytes===f.bytes&&selected.sha256===f.sha256,"full selection coordinate "+f.name);
need(typeof raw==="string"&&raw.slice(f.offset,f.offset+f.bytes)===f.body&&same(ident(f.body),{bytes:f.bytes,sha256:f.sha256}),"exact whole-module function slice "+f.name);
const headers=[...raw.matchAll(new RegExp("^fn "+f.name+"\\(","gm"))];need(headers.length===1&&headers[0].index===f.offset,"unique complete definition "+f.name);
const h=/^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(f.body);need(h&&h[1]===f.name&&f.body.endsWith("end\n")&&f.body.indexOf("\nend\n")===f.body.length-5,"real entry/header/end "+f.name);
const A=[h[2]?h[2].split(",").map(p=>p.split(":").at(-1)):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];
need(same(A,f.ABI)&&h[5]===f.entry&&h[0].slice(0,-1)===f.header,"full typed ABI/effects/entry "+f.name);
const calls=new Map();for(const m of f.body.matchAll(/\{"function":"([A-Za-z_]\w*)"\}/g))calls.set(m[1],(calls.get(m[1])||0)+1);const mult=[...calls].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
need(same(mult,f.complete_callee_multiplicities)&&same(mult.map(x=>x[0]),f.callees),"every complete call multiplicity "+f.name);
if(allPrior.has(f.name)){need(allPrior.get(f.name).body===f.body&&same(allPrior.get(f.name).ABI,f.ABI),"inherited original body and ABI "+f.name);inherited.push(f.name);}else added.push(f.name);
functionRows.push({name:f.name,module:f.module,offset:f.offset,bytes:f.bytes,sha256:f.sha256,ABI:f.ABI,entry:f.entry,complete_callee_multiplicities:mult,inherited:allPrior.has(f.name)});}
need(inherited.length===219&&added.length===15&&same(added,S.additional_complete_function_names),"exact219 selected inherited and15 added complete bodies; unselected old bodies not relabeled");
need(new Set(S.complete_selected_functions.map(f=>f.name)).size===234,"unique selected function names");
for(const e of S.complete_direct_call_edges)need(sourceByName.has(e.from)&&sourceByName.has(e.to)&&sourceByName.get(e.from).callees.includes(e.to),"direct full-body route "+e.role+" "+e.from+" -> "+e.to);
need(S.complete_direct_call_edges.length===289,"exact289 selected route edges");
const unexpanded=[...new Set(S.complete_selected_functions.flatMap(f=>f.callees).filter(n=>!sourceByName.has(n)))].sort();
need(same(unexpanded,S.unexpanded_unchanged_callees)&&unexpanded.length===370&&S.scope.whole_transitive_closure_claimed===false,"all370 unexpanded callees explicit; no false transitive closure");

const extraSourceRows=[];
for(const name of ["retained_publish_original","gradient_unbind","f64ad_previous_gradient_assign","public_node"]){const f=allPrior.get(name),path=f.module.replace("tools/current_runtime/main3884_call_forwarders_source_v1/",""),raw=modules.get(path);need(typeof raw==="string"&&raw.slice(f.offset,f.offset+f.bytes)===f.body&&same(ident(f.body),{bytes:f.bytes,sha256:f.sha256}),"additional complete original ABI body/module "+name);extraSourceRows.push({name,module:f.module,offset:f.offset,bytes:f.bytes,sha256:f.sha256});}
function body(name){const f=sourceByName.get(name)||allPrior.get(name);need(!!f,"reviewed original function exists "+name);return f.body;}
function has(name,label,fragments){const b=body(name);for(const [i,s] of fragments.entries())need(b.includes(s),"route "+name+" "+label+" "+i);const f=sourceByName.get(name)||allPrior.get(name);routeRows.push({name,label,body_identity:{bytes:f.bytes,sha256:f.sha256},fragments});}
has("softmin_protocol_previous_command","opcode3 exact request forwarding",['v465:u64 = const() {"value":3}','v466:bool = compare.eq(v458,v465)','branch v466 b27(','call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}']);
has("half_sign_previous_unary","F32-only op16 dispatch",['uc_zerof:u64 = const() {"value":0}','uc_f32f:bool = compare.eq(uc_df,uc_zerof)','branch uc_is32o unified_square','uc_squareop:u64 = const() {"value":16}','branch uc_issquare unified_square_native','call(uc_ssn,uc_xsn) {"function":"opt_in_square_f32"}']);
has("opt_in_square_f32","rank shape/layout/finite forward/graphkind",['rank:u64 = call(sa,pa) {"function":"getw"}','shape_at:u64 = const() {"value":96}','y:u64 = call(sa,rank,shape,ga) {"function":"tnew"}','call(sq,yq,xq,xq) {"function":"integer_pointwise_layout"}','more:bool = compare.lt(il,nl)','w:u64 = call(se,xe,ie) {"function":"tget"}','squared:u64 = call(w,w) {"function":"mulf"}','value:u64 = select(nan,quieted,squared)','call(se,ye,ie) {"function":"taddr"}','call(se,address,value) {"function":"put4"}','op2:u64 = const() {"value":51}','call(sr2,yr2,op2,xr2,zr2) {"function":"record"}']);
has("opt_in_square_f32","native allocation/layout failures unchanged",['branch failed failure() layout(','branch failedq failure() start(','block failure()','ret(zerof)','branch ngd plain(yd) record_square(']);
has("leaky_relu_previous_apply_node","kind51 exact backward selector",['square_op:u64 = const() {"value":51}','is_square:bool = compare.eq(v5,square_op)','branch square2 square_backward','call(ss,ys) {"function":"opt_in_square_f32_backward"}']);
has("opt_in_square_f32_backward","exact logical input and incoming gradient",['parentoff:u64 = const() {"value":48}','slot:u64 = const() {"value":160}','four:u64 = const() {"value":4}','g:u64 = call(se,addr) {"function":"get4"}','x:u64 = call(se,xe,ie) {"function":"tget"}','contribution:u64 = call(se,ye,ie,g,x) {"function":"opt_in_square_strided_gradient_word"}','updated:u64 = call(se,xe,ie,contribution) {"function":"gadd"}']);
has("opt_in_square_f32_gradient_word","ordered finite two multiplications",['two:u64 = const() {"value":1073741824}','tx:u64 = call(two,xo) {"function":"mulf"}','branch invalid indefinite() multiply(go,tx)','product:u64 = call(gm,tm) {"function":"mulf"}']);
need((body("opt_in_square_f32_gradient_word").match(/"function":"mulf"/g)||[]).length===2,"exact two products; no fused or reassociated derivative");
has("opt_in_square_f32_gradient_word","nonfinite code retained without equivalence claim",['chosen:u64 = select(x_is_nan,xnp,gnp)','value:u64 = bit.or(chosen,q)','word:u64 = const() {"value":4290772992}']);
has("opt_in_square_strided_gradient_word","both-NaN layout-priority branch retained",['both:bool = bool.and(xn,gn)','branch both priority(s,y,index,g,x) ordinary(g,x)','call(sp,yp,ip) {"function":"native_gradient_mul_priority"}','word:u64 = select(right,xp,gp)','call(go,xo) {"function":"opt_in_square_f32_gradient_word"}']);
has("valid_f32","dtype gate is not finite-word qualification",['call(v0,v1) {"function":"valid"}','call(v7,v8) {"function":"tensor_dtype"}','v11:u64 = const() {"value":0}','v17:u64 = const() {"value":7}']);
has("record_body","input retained and saved for square",['"function":"node_retain"','square_op:u64 = const() {"value":51}','square_saves_input:bool = compare.eq(v357,square_op)','unary_saves_input:bool = bool.or(square_saves_input,abs_saves_input)','v502:u64 = const() {"value":280}','call(v482,v485,v504) {"function":"saved_create"}']);
has("saved_create","unchanged Saved storage/version/length/hold",['"function":"so_storage_retain"','"function":"so_version_retain"','"function":"tversion"','v117:u64 = const() {"value":48}','v120:u64 = const() {"value":56}','v122:u64 = call(v107,v121,v109) {"function":"so_uput"}']);
has("saved_release","all original releases and failure gates",['"function":"so_saved_live"','"function":"so_version_release"','"function":"so_storage_release"','"function":"so_slot_drop"','"function":"hold_release"','v61:u64 = const() {"value":9}']);
has("release_backward_saved_body","saved fields clear only after original release",['v3:u64 = const() {"value":280}','v6:u64 = const() {"value":288}','v9:u64 = const() {"value":296}','call(v0,v5) {"function":"saved_release"}','call(v29,v33) {"function":"saved_release"}','call(v50,v55) {"function":"saved_release"}','v265:u64 = const() {"value":328}','v267:u64 = const() {"value":1}']);
has("node_release","native private reference decrement and collection",['v10:u64 = const() {"value":208}','v14:bool = compare.eq(v12,v13)','v23:u64 = const() {"value":9}','v28:u64 = int.sub.wrap(v22,v27)','"function":"gradient_gc_enqueue"']);
has("gadd","original incoming accumulator routing",['call(v35,v39,v36,v37,v38) {"function":"incoming_gadd"}']);
has("incoming_gadd","first raw write preserves signed zero then addf",['branch v143 b13(v117,v121,v125,v138) b15(v117,v121,v125)','v169:u64 = call(v144,v152,v148) {"function":"put4"}','v181:u64 = call(v180,v174) {"function":"addf"}','v182:u64 = call(v170,v178,v181) {"function":"put4"}']);
has("main3722retain_selected","both original selected-getter alternatives",['"function":"ranknmmad3128_selected"','"function":"main3692dag_ranknf32dag_graph"']);
for(const name of ["ranknmmad3128_selected","main3692dag_ranknf32dag_selected"])has(name,"both require kind25; kind51 is excluded",['v8:u64 = const() {"value":25}','v9:bool = compare.eq(v7,v8)','v21:bool = bool.and(v9,v14)','v22:bool = bool.and(v21,v20)','branch v22 parents(kind_s,kind_node,v4) no()']);
has("main3692dag_ranknf32dag_graph","unselected root returns before graph loop",['call(select_root_s,select_root_root) {"function":"main3692dag_ranknf32dag_selected"}','branch v6 preflight(select_root_s,select_root_root,select_root_saved,v5) return(select_root_s,select_root_saved,v7)']);
has("gradient_get_public","rank0..4 unselected uses canonical previous getter",['v6:u64 = const() {"value":4}','retained_extended:bool = compare.gt(v5,v6)','v7:bool = bool.or(retained_extended,retained_matmul)','branch v7 leaf(rank_s,rank_handle,rank_node) previous(rank_s,rank_handle)','"function":"ranknmmad3128_previous_gradient_get_public"']);
has("ranknmmad3128_previous_gradient_get_public","existing binding then original publication",['"function":"gradient_binding"','"function":"publish_tensor"']);
has("retained_publish_original","already public preserves raw200 and returns original192",['already_public:bool = compare.ge(previous_public_count,v163)','public_word:u64 = select(already_public,previous_public_word,v163)','v164:u64 = call(v158,v162,public_word) {"function":"putw"}','v165:u64 = const() {"value":192}','ret(v167)']);
need(!body("retained_publish_original").includes('"function":"native_softmin_protocol_public_acquire"'),"canonical repeated publication does not add acquire");
has("gradient_unbind","clear private binding without closing public wrapper",['v26:u64 = const() {"value":392}','v29:u64 = const() {"value":384}','v34:u64 = const() {"value":360}','"function":"gradient_reference_release"']);
need(!body("gradient_unbind").includes('"value":200')&&!body("gradient_unbind").includes('"function":"drop_tensor"'),"clear does not overwrite raw public field or drop public handle");
has("public_node","original upper rank refusal retained",['v6:u64 = const() {"value":4}','v7:bool = compare.gt(v5,v6)','v8:u64 = const() {"value":7}']);
has("mulf","32-bit sign xor, product and sticky packing",['v2:u64 = const() {"value":4294967295}','v5:u64 = bit.xor(v3,v4)','v7:u64 = bit.and(v5,v6)','v214:u64 = int.mul.wrap(v207,v208)','v215:u64 = const() {"value":20}','v216:u64 = call(v214,v215) {"function":"shrjam"}','v220:u64 = call(v202,v219,v216) {"function":"packf"}']);
has("packf","nearest even, gradual underflow, original overflow",['v39:u64 = const() {"value":898}','v49:u64 = call(v43,v48) {"function":"shrjam"}','v58:bool = compare.gt(v54,v57)','v59:bool = compare.eq(v54,v57)','v61:u64 = bit.and(v56,v60)','v64:bool = bool.and(v59,v63)','v65:bool = bool.or(v58,v64)','v88:u64 = const() {"value":1152}']);
has("shrjam","all discarded bits contribute sticky",['v18:u64 = int.shr.checked(v12,v13)','v22:u64 = bit.and(v12,v21)','v24:bool = compare.ne(v22,v23)','v26:u64 = bit.or(v18,v25)']);
function numberTokens(raw){const numbers=[],strings=[];let i=0;while(i<raw.length){if(raw[i]==='"'){const start=i++;let escaped=false;while(i<raw.length){const c=raw[i++];if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c==='"')break;}strings.push({offset:start,literal:raw.slice(start,i)});continue;}if(raw[i]==="-"||/[0-9]/.test(raw[i])){const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(i));need(!!m,"JSON number lexical shape at "+i);numbers.push({offset:i,literal:m[0]});i+=m[0].length;continue;}i++;}return{numbers,strings};}
const oldLex=numberTokens(C.complete_before.fixture),newLex=numberTokens(C.complete_after.fixture),negativeZero=x=>x.numbers.filter(t=>/^-/ .test(t.literal)&&Number(t.literal)===0),oldNegative=negativeZero(oldLex),newNegative=negativeZero(newLex);
need(oldNegative.length===90&&newNegative.length===102,"numeric signed-zero token census old90/new102; not substring count");
const stringZero=x=>x.strings.filter(t=>t.literal.includes("-0.0"));
const nonzeroPrefix=x=>x.numbers.filter(t=>t.literal.startsWith("-0.0")&&Number(t.literal)!==0);
need(stringZero(oldLex).length===0&&stringZero(newLex).length===0,"zero quoted -0.0 occurrences; no invented string explanation");
need(nonzeroPrefix(oldLex).length===5&&nonzeroPrefix(newLex).length===5&&[...nonzeroPrefix(oldLex),...nonzeroPrefix(newLex)].every(t=>t.literal==="-0.03125"),"five historical nonzero -0.03125 literals explain the substring-count excess");
const inheritedObserver=get(packet.inherited_observer.blob_sha),observerProduction=prod.find(x=>x.blob_sha===packet.inherited_observer.blob_sha);
need(observerProduction&&same(ident(inheritedObserver),{bytes:observerProduction.bytes,sha256:observerProduction.sha256}),"whole actual Div observer identifies inherited captures");
need(inheritedObserver.includes('returned_capture = capture(gradient, "returned-gradient",')&&inheritedObserver.includes('surviving = capture(gradient, "gradient-after-parent-GC",')&&inheritedObserver.includes('captures=[returned_capture, surviving])')&&inheritedObserver.includes('report["captures"].append(row)'),"two exact unchanged lifetime captures outside case actions");
need(same(fixture.lifetime,oldFixture.lifetime)&&same(fixture.lifetime.gradient_expected,[2,2]),"complete inherited lifetime fixture unchanged");
const allActions=fixture.cases.flatMap(c=>c.actions),newActions=fixture.cases.slice(64).flatMap(c=>c.actions);
const census={cases:fixture.cases.length,actions:allActions.length,captures:allActions.filter(a=>a.expected!==null&&a.expected!==undefined).length+2,grad_actions:allActions.filter(a=>a.op==="grad").length,same_grad_actions:allActions.filter(a=>a.op==="same_grad").length,backward_actions:allActions.filter(a=>a.op==="backward").length,native_refusals:allActions.filter(a=>a.native_status!==undefined).length,host_refusals:fixture.host_rejections.length};
need(same(census,R.population),"complete current fixture census derived from all actions");
need(same(allActions.filter(a=>a.native_status!==undefined).map(a=>a.native_status),[5,2,5,2,2,10,2,2]),"all eight precise native refusals unchanged");
need(newActions.length===86&&newActions.filter(a=>a.op==="square").length===10&&newActions.filter(a=>a.op==="grad").length===13&&newActions.filter(a=>a.expected!==null&&a.expected!==undefined).length===44&&newActions.filter(a=>a.op==="grad"&&a.expected===null).length===5,"complete eight-case new finite population");
need(newActions.every(a=>a.native_status===undefined)&&same(additions.host_rejections,[{name:"closed_square_method",type:"RuntimeError"},{name:"square_extra_argument",type:"TypeError"},{name:"square_out_keyword",type:"TypeError"}]),"no native refusal weakened and three exact host-only additions");

const bitsBuffer=new ArrayBuffer(4),bitsView=new DataView(bitsBuffer);
function literalWord(n){need(typeof n==="number"&&Number.isFinite(n),"fixture literal is finite");bitsView.setFloat32(0,n,true);const w=bitsView.getUint32(0,true);need((w&0x7f800000)!==0x7f800000,"finite literal remains finite F32");return w;}
function wordLE(w){let out="";for(let i=0;i<4;i++)out+=((w>>>(i*8))&255).toString(16).padStart(2,"0");return out;}
function wordsLE(words){return words.map(wordLE).join("");}
function finiteDyadic(w){const e=(w>>>23)&255,f=w&0x7fffff;need(e!==255,"independent fixture consistency excludes nonfinite arithmetic");return {negative:(w>>>31)===1,mantissa:BigInt(e===0?f:f+0x800000),exponent:e===0?-149:e-150};}
function roundedQuotient(n,shift){if(shift<=0)return n<<BigInt(-shift);const q=n>>BigInt(shift),rem=n-(q<<BigInt(shift)),half=1n<<BigInt(shift-1);return q+(rem>half||rem===half&&(q&1n)===1n?1n:0n);}
function encodeFiniteDyadic(negative,mantissa,exponent){const sign=negative?0x80000000:0;if(mantissa===0n)return sign>>>0;const bits=mantissa.toString(2).length,highest=bits-1+exponent;
if(highest < -126){const sub=roundedQuotient(mantissa,-149-exponent);need(sub<=0x800000n,"subnormal rounding bound");return (sign+Number(sub))>>>0;}
let shift=bits-24,q=roundedQuotient(mantissa,shift),e=exponent+shift;if(q===0x1000000n){q>>=1n;e++;}const unbiased=e+23;need(unbiased<=127&&unbiased>=-126,"finite expected result within binary32 normal range");
return (sign+((unbiased+127)*0x800000)+Number(q-0x800000n))>>>0;}
function multiplyFinite(a,b){const x=finiteDyadic(a),y=finiteDyadic(b);return encodeFiniteDyadic(x.negative!==y.negative,x.mantissa*y.mantissa,x.exponent+y.exponent);}
function addFinite(a,b){const x=finiteDyadic(a),y=finiteDyadic(b);if(x.mantissa===0n&&y.mantissa===0n)return x.negative&&y.negative?0x80000000:0;const exp=Math.min(x.exponent,y.exponent),ax=(x.negative?-x.mantissa:x.mantissa)<<BigInt(x.exponent-exp),by=(y.negative?-y.mantissa:y.mantissa)<<BigInt(y.exponent-exp),sum=ax+by;return encodeFiniteDyadic(sum<0n,sum<0n?-sum:sum,exp);}
need(multiplyFinite(0x80000000,0x80000000)===0&&multiplyFinite(0x80000000,0x3f800000)===0x80000000,"independent finite word sign sanity");
need(encodeFiniteDyadic(false,0x1000001n,-24)===0x3f800000&&encodeFiniteDyadic(false,0x1000003n,-24)===0x3f800002,"nearest-even tie directions sanity");
need(encodeFiniteDyadic(false,1n,-150)===0&&encodeFiniteDyadic(false,3n,-150)===2,"gradual underflow half ties sanity");
need(addFinite(0x80000000,0x80000000)===0x80000000&&addFinite(0x80000000,0)===0,"original addf both-zero sign sanity");
let captureCount=0,derivedGradientActions=0,squareCalls=0;
for(const [localIndex,c] of fixture.cases.slice(64).entries()){
const publicNames=new Map(),allNodes=[],events=[];let generation=0,backwardCount=0,heldAfterClose=0,forgottenNodes=0;
function live(name){const n=publicNames.get(name);need(!!n&&!n.closed,"fixture requires live public object "+c.name+" "+name);return n;}
function createNode(name,shape,words,requires,op,parent){need(!publicNames.has(name),"fixture new public identifier "+c.name+" "+name);const n={name,shape:shape.slice(),words:words.slice(),requires,op,parent:parent||null,closed:false,grad:null,number:allNodes.length,backward_released:false};allNodes.push(n);publicNames.set(name,n);return n;}
function capture(n,expected,actionIndex,op){need(expected!==null&&typeof expected==="object","finite capture expected object "+c.name+" "+actionIndex);need(same(n.shape,expected.shape)&&n.requires===expected.requires_grad,"capture exact shape/requires "+c.name+" "+actionIndex);const words=expected.values.map(literalWord),hex=wordsLE(n.words);need(same(n.words,words),"independent finite arithmetic words "+c.name+" "+actionIndex,{hex,expected:expected.values_binary32_hex});need(expected.values_binary32_hex===hex&&/^(?:[0-9a-f]{8})*$/.test(hex),"full explicit little-endian capture "+c.name+" "+actionIndex);
let stride=1,ss=[];for(let i=n.shape.length-1;i>=0;i--){ss.unshift(stride);stride*=n.shape[i];}
need(expected.strides===null&&n.words.length===0||same(expected.strides,ss),"declared dense strides or explicitly unspecified empty layout "+c.name+" "+actionIndex);
captureCount++;wordRows.push({case_index:64+localIndex,case_name:c.name,action_index:actionIndex,op,shape:n.shape,requires_grad:n.requires,complete_binary32_hex:hex,word_count:n.words.length,source_literal_only:true});}
for(const [ai,a] of c.actions.entries()){
let n=null;
if(a.op==="create"){const words=a.values.map(literalWord);need(a.shape.length<=4&&a.shape.every(x=>Number.isSafeInteger(x)&&x>=0)&&a.shape.reduce((n,x)=>n*x,1)===words.length,"new creation finite rank0..4 shape "+c.name+" "+ai);n=createNode(a.id,a.shape,words,a.requires_grad,"leaf",null);need(typeof a.requires_grad==="boolean","exact requires_grad bool");}
else if(a.op==="square"){const x=live(a.input);n=createNode(a.id,x.shape,x.words.map(w=>multiplyFinite(w,w)),x.requires,"square",x);squareCalls++;}
else if(a.op==="sum"){const x=live(a.input);n=createNode(a.id,[],[x.words.reduce((w,v)=>addFinite(w,v),0)],x.requires,"sum",x);}
else if(a.op==="backward"){const root=live(a.root);need(root.requires&&!root.backward_released,"fixture root still eligible for backward "+c.name+" "+ai);let seed;if(a.seed===null){need(root.words.length===1,"implicit native one only scalar-numel root");seed=[0x3f800000];}else {const se=live(a.seed);need(same(se.shape,root.shape),"explicit seed same complete shape");seed=se.words.slice();}
const incoming=new Map(),order=[];
function addContribution(node,values){need(node.words.length===values.length,"gradient vector exact count");if(!node.requires)return;const old=incoming.get(node);incoming.set(node,old?old.map((v,i)=>addFinite(v,values[i])):values.slice());}
function visit(node){if(order.includes(node))return;if(node.parent)visit(node.parent);order.push(node);}
visit(root);addContribution(root,seed);
for(const node of order.slice().reverse()){const g=incoming.get(node);if(!g)continue;if(node.op==="square"){addContribution(node.parent,g.map((v,i)=>multiplyFinite(v,multiplyFinite(0x40000000,node.parent.words[i]))));}else if(node.op==="sum"){addContribution(node.parent,node.parent.words.map(()=>g[0]));}}
for(const node of order){if(node.op==="leaf"&&node.requires&&incoming.has(node)){const values=incoming.get(node);if(node.grad){node.grad.words=node.grad.words.map((v,i)=>addFinite(v,values[i]));}else{node.grad={name:"gradient-generation-"+(++generation),shape:node.shape.slice(),words:values.slice(),requires:false,op:"gradient",parent:null,closed:false,grad:null,number:-generation};}}if(node.op!=="leaf"&&!a.retain_graph)node.backward_released=true;}
backwardCount++;events.push({action_index:ai,op:"backward",retain_graph:a.retain_graph,ordered_native_expression:"g * (2 * x)",abstract_topology:order.map(x=>x.name),source_expectation_only:true});}
else if(a.op==="grad"){const x=live(a.target);derivedGradientActions++;if(a.expected===null){need(x.grad===null,"absent gradient expected after clear/untracked "+c.name+" "+ai);}else{need(x.grad!==null,"gradient expected available in finite fixture derivation "+c.name+" "+ai);n=x.grad;need(!publicNames.has(a.id),"new gradient name");publicNames.set(a.id,n);if(a.distinct_gradient_from)need(live(a.distinct_gradient_from)!==n,"clear/backward creates new symbolic gradient generation");}}
else if(a.op==="same_grad"){need(live(a.target).grad===live(a.existing),"same canonical symbolic gradient object "+c.name+" "+ai);}
else if(a.op==="clear"){const x=live(a.target);need(["assignment","zero_grad"].includes(a.method),"native clear front-end method declared");x.grad=null;events.push({action_index:ai,op:"clear",held_gradient_names:[...publicNames].filter(([,v])=>v.op==="gradient"&&!v.closed).map(([k])=>k),source_expectation_only:true});}
else if(a.op==="capture"){n=live(a.target);if(allNodes.some(x=>x.closed)&&n.op==="gradient")heldAfterClose++;}
else if(a.op==="close"){for(const name of a.targets)live(name).closed=true;}
else if(a.op==="forget"){const x=live(a.target);publicNames.delete(a.target);forgottenNodes++;events.push({action_index:ai,op:"forget",name:x.name,still_referenced_by:allNodes.filter(y=>y.parent===x&&!y.closed).map(y=>y.name),source_expectation_only:true});}
else if(a.op==="collect"){events.push({action_index:ai,op:"collect",native_collect_not_executed:true});}
else need(false,"unexpected new finite fixture action "+a.op);
if(a.expected!==undefined&&a.expected!==null){need(n!==null,"capturable node available "+c.name+" "+ai);capture(n,a.expected,ai,a.op);}
events.push({action_index:ai,op:a.op,static_fixture_step_verified:true});
}
need([...publicNames.values()].every(n=>n.closed),"each remaining public symbolic wrapper explicitly closed "+c.name);
caseRows.push({index:64+localIndex,name:c.name,actions:c.actions.length,captures:wordRows.filter(x=>x.case_index===64+localIndex).length,backward_actions:backwardCount,held_gradient_captures_after_other_close:heldAfterClose,forgotten_intermediates:forgottenNodes,complete_fixture_action_events:events,status:"PASS_FINITE_LITERAL_AND_SOURCE_LIFECYCLE_EXPECTATION_ONLY",actual_native_executed:false,actual_Torch_executed:false,actual_lifecycle_qualified:false});
}
need(captureCount===44&&derivedGradientActions===13&&squareCalls===10&&caseRows.length===8,"independent full appended fixture coverage");
need(caseRows.find(x=>x.name==="square_saved_intermediate_survives_public_wrapper_collection").forgotten_intermediates===1,"saved intermediate source expectation explicitly tested");
need(fixture.actual_native_executed===false&&fixture.actual_Torch_executed===false&&fixture.full_frontend_qualified===false&&profile.source_only===true,"all candidate actual qualification remains false");
need(S.scope.actual_native_executed===false&&S.scope.actual_Torch_executed===false&&S.scope.nonfinite_runtime_equivalence===false&&S.scope.full_frontend_qualified===false,"source-cut scopes not upgraded");
const authorHistory=j("88fe0d4d5cfdf4162720b49fe57519a64cca5297"),authorCorrection=j("be424968386871d6982fd671b0b03f54a04cd6ef");
history.push({kind:"AUTHOR_REVIEWER_PAIRS_PARAMETER_FALSE_REFUSAL_RETAINED",failure_pin:pin(get("88fe0d4d5cfdf4162720b49fe57519a64cca5297")),complete_correction_pin:pin(get("be424968386871d6982fd671b0b03f54a04cd6ef")),candidate_modified:false});
return {schema:"native.independent.square.component.source.result.v1",status:"PASS_INDEPENDENT_SQUARE_COMPLETE_SOURCE_AND_FINITE_FIXTURE_CONSISTENCY_ONLY",
author_ready:packet.author_ready,actual_Div_publication:packet.actual_Div_publication,original_logical_parent_publication_null_retained:true,
input_source_roster:sourceRows,complete_source_read_count:sourceRows.length,complete_source_read_bytes:sourceRows.reduce((n,r)=>n+r.bytes,0),
source_summary:{whole_original_modules:38,complete_selected_functions:234,selected_inherited_functions:219,new_selected_functions:15,additional_current_ABI_lifecycle_functions:extraSourceRows.length,original_Owner:pin(owner),source:S.source,native_image:S.native_image,original_call_population:S.source_population,complete_selected_edges:289,unexpanded_callees:370,whole_transitive_closure_claimed:false},
complete_function_bindings:functionRows,additional_complete_ABI_bindings:extraSourceRows,complete_critical_route_checks:routeRows,
complete_edits_forward_and_reverse:editRows,complete_method_binding:{parent_direct:beforeMethods.rows.length,current_direct:afterMethods.rows.length,parent_counts:beforeMethods.counts,current_counts:afterMethods.counts,independent_decode_pairs:1,prior_whole_bodies:beforeMethods.rows.map(x=>({key:x.key,...ident(x.body)})),new_method_bodies:[{key:"Tensor.square#0",body:ta},{key:"Runtime._square#0",body:sq}]},
complete_fixture_census:census,complete_capture_census_basis:{case_action_observations:510,original_lifetime_observations:2,total:512,original_observer:packet.inherited_observer,labels:["returned-gradient","gradient-after-parent-GC"],source_only:true},prior_cases_unchanged:64,baseline_cases_unchanged:8,complete_numeric_negative_zero_tokens:{parent:oldNegative,current:newNegative,quoted_string_counts:{parent:stringZero(oldLex).length,current:stringZero(newLex).length},nonzero_numeric_prefix_tokens:{parent:nonzeroPrefix(oldLex),current:nonzeroPrefix(newLex)},raw_substring_counts:{parent:(C.complete_before.fixture.match(/-0\.0/g)||[]).length,current:(C.complete_after.fixture.match(/-0\.0/g)||[]).length},note:"Numeric signed-zero tokens are90/102; raw substring counts95/107 also include five nonzero -0.03125 literals. Quoted -0.0 string occurrences are zero. The first independent reviewer incorrectly called those five strings; its full failure and two exact source edits are preserved."},
finite_source_expectation_derivation:{model:"Independent exact BigInt dyadics with round-to-nearest-even at each finite binary32 multiplication and sum; models fixture literals only.",case_rows:caseRows,complete_capture_word_rows:wordRows,cases:8,actions:86,captures:44,gradient_actions:13,square_actions:10,actual_runtime_executed:false},
native_refusal_codes:[5,2,5,2,2,10,2,2],new_host_refusals:additions.host_rejections,history,
limits_preserved:{builder:S.original_builder_limits,packing:S.original_packing_limits,per_response_bytes:profile.domain.input_response_body_bytes},
scope:{SOURCE:true,finite_fixture_literal_consistency:true,Python_executed:false,HIA_executed:false,Torch_executed:false,native_executed:false,actual_lifecycle_qualified:false,nonfinite_runtime_equivalence:false,full_frontend_qualified:false,consumer_integration_reviewed:false,job_log_read:false,actual_payload_read:false,START:false,refs_written:false,production_modified:false},
checks,check_count:checks.length};
}