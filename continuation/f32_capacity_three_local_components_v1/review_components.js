async function reviewThreeLocalComponents(IO,H,inputPin){
"use strict";
let checks=0;
const need=(v,m)=>{checks++;if(!v)throw Error("Three local F32 components: "+m);};
const seen=new Map(),jsonIntegers=[];
function identity(raw){return H.identity(raw);}
function checkIdentity(raw,p){const q=identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(q[k]===p[k],"whole "+k+" "+(p.path||"logical object"));return q;}
async function read(p){need(p&&typeof p.path==="string"&&p.bytes<=1048576,"bounded whole immutable input");const raw=await IO.read(p);checkIdentity(raw,p);const old=seen.get(p.path);if(old)need(old.blob_sha===p.blob_sha,"one path one fixed identity");else seen.set(p.path,{path:p.path,...identity(raw)});return raw;}
const inputRaw=await read(inputPin),I=JSON.parse(inputRaw);
need(I.schema==="heptatorch.three-f32-capsules.local-review.input.v1"&&I.source_only===true&&I.observed_baseline.final_parent===null,"local unbound parent scope");
const codecRaw=await read(I.helpers.integer_codec);
const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
function revive(v){if(Array.isArray(v))return v.map(revive);if(v&&typeof v==="object"){if(Object.keys(v).length===1&&typeof v.__exact_decimal_integer__==="string")return BigInt(v.__exact_decimal_integer__);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,revive(x)]));}return v;}
function parse(raw,label){const p=codec.parseBody(raw);if(p.unsafe_integer_lexemes.length)jsonIntegers.push({role:label,unsafe_integer_lexemes:p.unsafe_integer_lexemes});return revive(p.value);}
const sixRaw=await read(I.helpers.complete_six_stage),G=Function(sixRaw+";return createCompleteDropoutProjectionReview")()(r=>parse(r,"original transform annotation"),need);
const equal=(a,b)=>G.encode(a)===G.encode(b),id2=r=>{const p=identity(r);return{bytes:p.bytes,sha256:p.sha256};};
const branchRaw=await read(I.helpers.branch_alias),A=Function(branchRaw+";return createLocalBranchAndAliasReview")()(H,need,G.encode);
const abiRaw=await read(I.helpers.selected_abi),typed=Function(abiRaw+";return createSelectedFunctionABIReview")()(G,need,equal,identity);
const oldABIRaw=await read(I.helpers.selected_abi_original_source);
const at=oldABIRaw.indexOf("function typedSelected"),end=oldABIRaw.indexOf("\nconst typed=",at);
need(at>=0&&end>at&&abiRaw==="function createSelectedFunctionABIReview(G,need,equal,hash){\n\"use strict\";\n"+oldABIRaw.slice(at,end)+"\nreturn typedSelected;\n}\n","complete original selected ABI function preserved");
const C=parse(await read(I.components),"local component metadata");
need(C.status==="LOCAL_FUNCTION_COMPONENTS_PARENT_ADMISSION_PENDING"&&!C.current_complete_parent_bound&&!C.source82_or_aggregate_constructed&&!C.current_runtime_qualification,"component admission boundaries");
need(equal(C.groups,I.groups)&&C.changes.length===8&&C.added_functions.length===0&&C.removed_functions.length===0,"only eight complete changes");
const rawByPath={};for(const pin of I.original_files){need(!Object.hasOwn(rawByPath,pin.path),"distinct original path");rawByPath[pin.path]=await read(pin);}
const original=p=>{need(Object.hasOwn(rawByPath,p),"complete named original "+p);return rawByPath[p];};
const bn="tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/",cc="tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1/",cv=cc+"variants/closed-f32-cfg/",ra="tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1/",tr="tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/";
const BI=parse(original(bn+"SOURCE_INDEX.json"),"BatchNorm index"),CI=parse(original(cc+"SOURCE_INDEX.json"),"closed F32 index"),RI=parse(original(ra+"SOURCE_INDEX.json"),"round/sign index");
const BV=BI.variants["batchnorm-branch"],CV=CI.variants["closed-f32-cfg"];
need(Object.keys(BI.limits).length===14&&equal(BI.limits,CI.limits)&&equal(BI.limits,RI.limits),"all original fourteen limits equal");
const baseD=parse(await read(I.observed_baseline.derivation),"cached Dropout baseline derivation"),remD=parse(await read(I.observed_baseline.remaining9_derivation),"remaining9 historical derivation");
need(equal(BI.limits,baseD.original14_limits)&&equal(BI.limits,remD.original14_limits),"fixed baseline limits retained as descriptors");
const unitRaw={},unitFacts=[],signatures={},unitDefinitions={};
function parseUnit(raw,name){
const sigs={},defs={};
for(const m of raw.matchAll(/^fn (\w+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) (?:entry\((\w+)\)|external\(\))$/gm)){
need(!Object.hasOwn(sigs,m[1]),"unique selected-unit signature "+name);
sigs[m[1]]=[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(","):[]];
}
for(const m of raw.matchAll(/^fn (\w+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)){need(!Object.hasOwn(defs,m[1]),"unique selected-unit definition");defs[m[1]]=m[0];}
need(Object.keys(sigs).length<=256&&Object.keys(defs).length>0,"selected signature bound");
return {sigs,defs};
}
need(I.selected_units.length===9,"exact small selected unit set");
for(const u of I.selected_units){
let raw="";for(const p of u.physical)raw+=await read(p);
const fact=checkIdentity(raw,u);need(equal(baseD.source82_after[u.path],fact),"selected unit anchored to fixed baseline descriptor");
const p=parseUnit(raw,u.name);unitRaw[u.name]=raw;signatures[u.name]=p.sigs;unitDefinitions[u.name]=p.defs;
unitFacts.push({name:u.name,source_path:u.path,identity:fact,physical:u.physical,definitions:Object.keys(p.defs).length,signatures:Object.keys(p.sigs).length});
}
const closedScope=parse(original(cv+"F32_SCOPE.json"),"closed F32 scope"),bnScope=parse(original(bn+"F32_SCOPE.json"),"BatchNorm scope");
const before={},after={},sourceRows=[];
for(const row of C.changes){
need(I.groups[row.group]?.includes(row.name)&&I.owners[row.name]===row.owner,"component group/owner");
need(row.complete_before===original(row.before.path)&&row.complete_after===original(row.after.path),"complete immutable endpoint text");
checkIdentity(row.complete_before,row.before);checkIdentity(row.complete_after,row.after);
need(unitDefinitions[row.owner][row.name]===row.complete_before,"selected baseline original full preimage");
need(row.complete_before.split("\n")[0]===row.complete_after.split("\n")[0],"old exact ABI header retained");
before[row.name]=row.complete_before;after[row.name]=row.complete_after;
sourceRows.push({group:row.group,name:row.name,owner:row.owner,before:identity(row.complete_before),after:identity(row.complete_after),source_byte_delta:identity(row.complete_after).bytes-identity(row.complete_before).bytes});
}
for(const n of ["opt_in_round_f32_backward","opt_in_round_f32_word"]){
const raw=original(ra+"functions/canonical/"+n+".hepta");need(unitDefinitions[I.owners[n]][n]===raw,"whole current canonical body");
before[n]=after[n]=raw;
}
for(const[n,row]of Object.entries(closedScope.functions)){
need(unitDefinitions[row.owner][n]&&equal(id2(unitDefinitions[row.owner][n]),row.whole),"all eleven original whole scope functions in selected baseline");
if(!before[n])before[n]=after[n]=unitDefinitions[row.owner][n];
}
const vectorEffect=parse(original(tr+"effects/vector_shape.json"),"original vector effect"),currentVector=unitDefinitions.scan3920v1_19.vector_shape;
before.vector_shape=vectorEffect.whole_before;after.vector_shape=currentVector;
need(Object.keys(before).length===18,"eighteen selected proof functions");
const proofRows={};
const [batchnormAfter,batchnormProof]=A.batchnorm(before.batchnorm_eval);
need(batchnormAfter===after.batchnorm_eval,"original BatchNorm algorithm whole after");
const batchnormProofRaw=G.encode(batchnormProof,true)+"\n";
need(batchnormProofRaw===original(bn+"effects/batchnorm_eval.json"),"whole original BatchNorm proof regenerated");
proofRows.batchnorm={identity:identity(batchnormProofRaw),blocks_before:batchnormProof.before_blocks,blocks_after:batchnormProof.after_blocks,nonterminator_instructions_before:batchnormProof.before_nonterminator_instructions,nonterminator_instructions_after:batchnormProof.after_nonterminator_instructions,removed_blocks:batchnormProof.removed_blocks,changed_terminator_blocks:batchnormProof.changed_terminator_blocks};
const allProofs={},changedProofs={},stageNames=["forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2"],closedRows=[];
for(const n of Object.keys(closedScope.functions).sort()){
const [raw,proof]=G.fullProjection(before[n]);allProofs[n]=proof;
need(raw===after[n],"original complete six-stage projected body");
let cursor=before[n];for(const stage of stageNames){need(proof[stage].whole_before===cursor,"each original forward stage");cursor=proof[stage].whole_after;}need(cursor===raw,"all six forward stages");
for(const stage of [...stageNames].reverse()){need(proof[stage].whole_after===cursor,"each original inverse stage");cursor=proof[stage].whole_before;}need(cursor===before[n],"complete six-stage inverse");
need(equal([...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]),[...before[n].matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1])),"closed ordered call targets unchanged");
if(raw!==before[n])changedProofs[n]=proof;
closedRows.push({name:n,owner:closedScope.functions[n].owner,changed:raw!==before[n],before:identity(before[n]),after:identity(raw),effect:identity(G.encode(proof,true)+"\n"),six_forward_and_inverse_stages:true});
}
need(equal(Object.keys(changedProofs).sort(),[...I.groups.closed].sort()),"exact four changes and seven unchanged");
const changedProofRaw=G.encode(changedProofs,true)+"\n",allProofRaw=G.encode(allProofs,true)+"\n";
need(changedProofRaw===original(cv+"EFFECT_EQUIVALENCE.json"),"whole four-function original proof identical");
const allM=parse(await read(I.original_all11_complete),"ALL11 original complete manifest");
let allOriginal="";for(const p of allM.parts){need(p.offset===H.utf8(allOriginal).length,"complete original proof part offsets");allOriginal+=await read(p);}
checkIdentity(allOriginal,allM.whole);need(allOriginal===allProofRaw&&equal(id2(allOriginal),{bytes:CV.all11_effect_proofs.bytes,sha256:CV.all11_effect_proofs.sha256}),"all eleven original effects whole byte identity");
parse(allOriginal,"original all eleven effect records");
proofRows.closed={all_eleven:identity(allProofRaw),changed_four:identity(changedProofRaw),functions:closedRows};
const aliasInput=Object.fromEntries([...I.groups.round,"opt_in_round_f32_backward","opt_in_round_f32_word"].map(n=>[n,before[n]]));
const [aliases,added,aliasProof]=A.aliases(aliasInput);need(Object.keys(added).length===0,"no added alias definitions");
for(const n of I.groups.round)need(aliases[n]===after[n],"exact three original alias outputs");
const aliasRaw=G.encode(aliasProof,true)+"\n";need(aliasRaw===original(ra+"PROOF.json"),"whole original round/sign proof regenerated");
proofRows.round_sign={identity:identity(aliasRaw),canonicals:["opt_in_round_f32_backward","opt_in_round_f32_word"].map(n=>({name:n,owner:I.owners[n],identity:identity(before[n])})),new_import_owner:"silu_inplace_f32_forward_v1",no_added_definition:true};
const [vectorAfter,vectorProof]=A.vectorShape(before.vector_shape);
need(vectorAfter===currentVector&&G.encode(vectorProof,true)+"\n"===original(tr+"effects/vector_shape.json"),"entire previous vector transparent rewrite and original effect reproduced");
need(before.vector_shape===original(bn+"scope-functions/vector_shape.hepta")&&currentVector!==before.vector_shape,"original BatchNorm complete helper preimage mismatch confirmed");
const vectorRecord=remD.changed_functions.find(x=>x.name==="vector_shape");need(vectorRecord&&vectorRecord.before.path===tr+"functions/before/vector_shape.hepta"&&vectorRecord.after.path===tr+"functions/after/vector_shape.hepta","explicit remaining9 vector source paths");checkIdentity(before.vector_shape,vectorRecord.before);checkIdentity(currentVector,vectorRecord.after);
proofRows.vector_dependency={before:identity(before.vector_shape),current:identity(currentVector),original_effect:identity(original(tr+"effects/vector_shape.json")),changed_by_existing_remaining9:true,original_batchnorm_whole_helper_assertion_passes_current:false,helper_reverted:false,scope_assertion_relaxed:false};
const abiRows=[];
for(const n of Object.keys(before).sort()){
const owner=I.owners[n],oldSig=signatures[owner],newSig={...oldSig};
if(n==="rankn_rounding_f32_word")newSig.opt_in_round_f32_word=signatures.silu_inplace_f32_forward_v1.opt_in_round_f32_word;
need(equal(before[n].split("\n")[0],after[n].split("\n")[0]),"exact selected ABI header");
abiRows.push({name:n,owner,before:typed({definitions:before,signatures:oldSig},n),after:typed({definitions:after,signatures:newSig},n)});
}
const importLine="fn opt_in_round_f32_word(word:u64,operation:u64) -> (u64) effects(read,write,trap) external()";
need(!Object.hasOwn(signatures.scan3920v1_11,"opt_in_round_f32_word"),"new canonical word import absent before");
need(equal(signatures.silu_inplace_f32_forward_v1.opt_in_round_f32_word,[["u64","u64"],["u64"],["read","write","trap"]]),"complete canonical imported ABI");
need(unitRaw.scan3920v1_11.includes("fn rankn_checked_linear_offset(")&&Object.hasOwn(unitDefinitions.silu_inplace_f32_forward_v1,"rankn_checked_linear_offset"),"selected baseline already has edge to canonical owner");
const helperHeader=unitDefinitions.silu_inplace_f32_forward_v1.opt_in_round_f32_word.split("\n")[0];
need(helperHeader.replace(/ entry\(\w+\)$/," external()")===importLine,"new import is exact owner ABI");
const limits=BI.limits;
need(Object.keys(signatures.scan3920v1_11).length===233&&Object.keys(signatures.scan3920v1_15).length===256,"selected baseline alias signature counts");
const scopeLocal={batchnorm:{},closed:{},whole_parent_callers_recomputed:false};
for(const[n,p]of Object.entries(bnScope.scope_helpers))need(equal(id2(original(bn+"scope-functions/"+n+".hepta")),p),"all fifteen original BatchNorm scope helper files");
const helpers=Object.fromEntries(Object.keys(bnScope.scope_helpers).map(n=>[n,original(bn+"scope-functions/"+n+".hepta")]));
need(before.batchnorm_eval.split("block b4",1)[0]===after.batchnorm_eval.split("block b4",1)[0],"BatchNorm full pre-gate prefix");
need(before.batchnorm_eval.includes('v27:u64 = const() {"value":2}\n  v28:bool = compare.lt(v26,v27)\n  branch v28 b3(v17) b4('),"BatchNorm lower rank guard");
need(helpers.valid_f32.includes('{"function":"valid"}')&&helpers.valid_f32.includes('{"function":"tensor_dtype"}')&&helpers.valid_f32.includes('v11:u64 = const() {"value":0}\n  v12:bool = compare.ne(v10,v11)\n  branch v12 b3(v7) b4(v7)'),"original dtype zero admission");
need(helpers.valid.includes('v6:u64 = const() {"value":4}\n  v7:bool = compare.gt(v5,v6)\n  branch v7 refuse(s_inspect)')&&helpers.tensor_dtype.includes('v3:u64 = const() {"value":576}'),"original ordinary rank upper bound");
need(helpers.vector_shape.includes('{"function":"valid_f32"}')&&helpers.vector_shape.includes('v15:u64 = const() {"value":1}')&&currentVector.includes('{"function":"valid_f32"}')&&currentVector.includes('v15:u64 = const() {"value":1}'),"original and current vector F32/rank-one predicates retained");
need(unitDefinitions.scan3920v1_22.softmin_protocol_previous_command===helpers.softmin_protocol_previous_command,"complete selected original direct BatchNorm caller");
need(batchnormProof.before_nonterminator_instructions===79&&batchnormProof.after_nonterminator_instructions===79,"all seventy-nine ordered original BatchNorm nonterminators retained");
need(equal(batchnormProof.removed_blocks,["b6","b8","b12","b16"])&&batchnormProof.changed_terminator_blocks.length===7,"exact four blocks and seven terminators");
for(const d of ["before_dominators","after_dominators"])for(const n of batchnormProof.changed_terminator_blocks)need(["b0","b2","b4"].every(x=>batchnormProof[d][n].includes(x)),"all BatchNorm changes under original F32/rank gate");
scopeLocal.batchnorm={original_complete_helpers:15,original_scope:identity(original(bn+"F32_SCOPE.json")),original_all_unit_callers:identity(original(bn+"ALL_UNIT_CALLERS.json")),selected_direct_caller:identity(helpers.softmin_protocol_previous_command),whole_helper_mismatches_checked:[{name:"vector_shape",original:id2(helpers.vector_shape),current:id2(currentVector)}],other_original_helper_bodies_read:true,other_current_helper_owners_not_all_reread:true,full_current_scope_pass:false};
const roots=["mish_inplace_execute32_r46_v1","native_f32_grad_fill_admit_v1","native_f32_nan_to_num","native_f32_prelu","native_f32_rrelu","native_f32_softmin"];
need(equal([...closedScope.roots].sort(),[...roots].sort())&&Object.keys(closedScope.functions).length===11&&closedScope.closed_reverse_callers,"original closed scope population");
need(equal(Object.keys(closedScope.validation_functions).sort(),["tensor_dtype","valid","valid_f32"]),"original three validator files");
for(const[n,p]of Object.entries(closedScope.validation_functions))need(equal(id2(helpers[n]),p),"closed/BatchNorm original validator identities agree");
for(const n of roots.filter(n=>n!=="mish_inplace_execute32_r46_v1")){
const[h,bs]=G.splitFunction(before[n]),entry=/ entry\((\w+)\)$/.exec(h)[1],[name,ps,ls]=bs[0];
need(name===entry,"closed actual function entry");const ins=ls.slice(1,-1).map(G.instruction);
need(ins.length===3&&ins[0][2]==="call"&&equal(ins[0][4],{function:"valid_f32"})&&ins[1][2]==="const"&&equal(ins[1][4],{value:0}),"original closed F32-only entry");
need(["compare.eq","compare.ne"].includes(ins[2][2])&&equal(ins[2][3],[ins[0][0],ins[1][0]]),"entry exact comparison");
const term=G.parseTerm(ls.at(-1)),fi=ins[2][2]==="compare.eq"?0:1,blocks=Object.fromEntries(bs.map(([n,p,l])=>[n,{params:p,lines:l}]));
need(term.kind==="branch"&&term.condition===ins[2][0],"closed branch condition");
const fail=blocks[term.edges[fi][0]];need(!fail.params.length&&fail.lines.length===3&&equal(G.instruction(fail.lines[1]).slice(2,5),["const",[],{value:0}])&&equal(G.termNames(fail.lines.at(-1)),[G.instruction(fail.lines[1])[0]]),"original closed failure zero result");
const gate=closedScope.functions[n].entry_F32_rank_gate;
need(gate.whole_entry===ls.join("\n")+"\n"&&gate.failure_block===fail.lines.join("\n")+"\n"&&gate.success_block===term.edges[1-fi][0],"original complete entry/failure contract");
}
const [,mishBlocks]=G.splitFunction(before.mish_inplace_execute32_r46_v1),mb=Object.fromEntries(mishBlocks.map(([n,p,l])=>[n,l])),mg=closedScope.functions.mish_inplace_execute32_r46_v1.entry_F32_rank_gate;
need(mg.whole_valid_entry===mb.start.join("\n")+"\n"&&mg.whole_dtype_gate===mb.dtype.join("\n")+"\n","original Mish complete admission blocks");
for(const s of ['r5:u64 = const() {"value":576}','r9:u64 = const() {"value":0}','r14:u64 = const() {"value":4}','r10:bool = compare.eq(r7,r9)','r15:bool = compare.le(r8,r14)'])need(before.mish_inplace_execute32_r46_v1.includes(s)&&after.mish_inplace_execute32_r46_v1.includes(s),"Mish admission predicate retains exact operation");
need(before.native_f32_prelu.includes('weight_valid:u64 = call(ws,ww) {"function":"valid_f32"}')&&after.native_f32_prelu.includes('weight_valid:u64 = call(ws,ww) {"function":"valid_f32"}')&&before.native_f32_prelu.includes("branch bad_weight failure() shape(ws,wx,ww)")&&after.native_f32_prelu.includes("branch bad_weight failure() shape(ws,wx,ww)"),"whole PReLU second F32 admission remains");
scopeLocal.closed={whole_scope:identity(original(cv+"F32_SCOPE.json")),original_roots:roots,all_eleven_whole_preimages_verified:true,original_validator_pins:closedScope.validation_functions,original_reverse_caller_contract_retained:true,complete_current_reverse_callers_recomputed:false};
const partial={};for(const n of [...Object.keys(closedScope.functions),"batchnorm_eval",...I.groups.round]){const rows=[];for(const[o,defs]of Object.entries(unitDefinitions))for(const[f,body]of Object.entries(defs)){const count=[...body.matchAll(/\{"function":"([^"]+)"\}/g)].filter(x=>x[1]===n).length;if(count)rows.push({owner:o,name:f,count,whole_body:identity(body)});}partial[n]=rows.sort((a,b)=>(a.owner+"::"+a.name).localeCompare(b.owner+"::"+b.name));if(closedScope.functions[n])need(rows.every(r=>closedScope.functions[n].callers.includes(r.name)),"no unexpected caller within selected units");}
const hist=parse(original(bn+"HISTORY.json"),"BatchNorm original history"),chist=parse(original(cc+"HISTORY.json"),"closed F32 original history");
need(hist.no_original_failure_erased&&!hist.behavior_qualified&&hist.records.length===BV.history_records&&hist.records.filter(x=>x.exit_code!==0).length===1,"whole BatchNorm original five-record failure history");
for(const row of hist.records){need(row.complete&&row.durable&&row.terminal,"original BatchNorm terminal history descriptors");if(row.public_stderr)need(equal(id2(original(bn+row.public_stderr.path)),{bytes:row.public_stderr.bytes,sha256:row.public_stderr.sha256}),"complete public original failure stderr");}
need(chist.records.length===3&&chist.history_is_not_behavior_qualification&&chist.no_original_failure_erased&&chist.records.every(x=>x.complete&&x.durable&&x.terminal&&x.exit_code===0),"original closed history descriptors retained");
const inv=parse(original(bn+"REBUILD_WHOLE_INVERSE.json"),"original rebuilt capsule inverse"),rbefore=original(bn+"rebuild-original.py"),rafter=original(bn+"rebuild.py");
need(equal(id2(rbefore),inv.before)&&equal(id2(rafter),inv.after)&&inv.edits.length===4,"whole original rebuilt capsule endpoints");
let rcursor=rbefore;for(const e of inv.edits){need(rcursor.split(e.before).length-1===1,"exact original rebuild forward occurrence");rcursor=rcursor.replace(e.before,e.after);}need(rcursor===rafter,"all four original rebuild edits");
for(const e of [...inv.edits].reverse()){need(rcursor.split(e.after).length-1===1,"exact original rebuild inverse occurrence");rcursor=rcursor.replace(e.after,e.before);}need(rcursor===rbefore,"entire original rebuild inverse");
const baseSelected={...before,vector_shape:currentVector},expectedSelected={...after};
const orderList=[["batchnorm","closed","round"],["batchnorm","round","closed"],["closed","batchnorm","round"],["closed","round","batchnorm"],["round","batchnorm","closed"],["round","closed","batchnorm"]],composition=[];
need(new Set(Object.values(I.groups).flat()).size===8,"all three groups disjoint");
for(const order of orderList){
let value={...baseSelected};for(const group of order)for(const n of I.groups[group]){need(value[n]===before[n],"complete local map preimage");value[n]=after[n];}
need(equal(value,expectedSelected),"each small function-map order produces exactly same eighteen-function map");
const forward=identity(G.encode(value,true)+"\n");
for(const group of [...order].reverse())for(const n of [...I.groups[group]].reverse()){need(value[n]===after[n],"complete local inverse preimage");value[n]=before[n];}
need(equal(value,baseSelected),"each complete local inverse recovers all selected bodies");
composition.push({order,forward,reverse:identity(G.encode(value,true)+"\n"),untouched_selected_functions:10});
}
const pending=I.pending;need(equal(pending,C.pending)&&I.whole_parent_caller_review_pending&&I.execution_claims.length===0,"pending global admission remains explicit");
const result={schema:"heptatorch.three-f32-capsules.local-review.finding.v1",status:"PASS_LOCAL_COMPONENT_REPRODUCTION_WITH_EXPLICIT_PARENT_ADMISSION_BLOCKER",input:inputPin,components:I.components,fixed_main:I.fixed_main,role:{author:"native_held_review",current_work:"Local component/effect/scope-interface author",prior_work:"Author of the earlier Dropout/IndexedAdd SOURCE successor and reusable six-stage hosted reviewer",independent_full_parent_source_review:false},source_only:true,selected_source_units:unitFacts,all64_units_read:false,all_selected_whole_bodies_compared:true,selected_function_changes:sourceRows,local_algorithm_proofs:proofRows,complete_selected_ABI_SSA_checks:abiRows,local_scope:scopeLocal,selected_unit_callers_only:partial,original_rebuild:{before:identity(rbefore),after:identity(rafter),whole_four_edits_forward_and_inverse:true,original_hardcoded_parent_prepare_not_executed:true},history:{batchnorm_original_file:identity(original(bn+"HISTORY.json")),records:hist.records.length,failed_records:1,public_original_failed_stderr:identity(original(bn+"history/intake_failed_v1.stderr.txt")),closed_original_file:identity(original(cc+"HISTORY.json")),closed_records:chist.records.length,private_history_stream_bodies_not_fetched:true,no_native_history_qualification_transferred:true},round_import_plan:{source_unit:"scan3920v1_11",exact_import:importLine,owner_unit:"silu_inplace_f32_forward_v1",existing_baseline_dependency_witness:"rankn_checked_linear_offset",baseline_signatures_before:233,baseline_signatures_after_if_only_this_import_added:234,unit15_signature_count_unchanged:256,final_parent_import_DAG_stack_checks_pending:true},small_function_composition_orders:composition,whole_source_aggregate_or_manifest_generated:false,source82_client14_outputs_generated:false,original_fourteen_limits:limits,limits_changed:false,capacity_or_image_savings_added:false,CPython_executed:false,native_Torch_compiler_linker_executed:false,numerical_population_added:false,protocol_or_memory_population_added:false,original_checks_relaxed:false,pending,unsafe_integer_lexemes_preserved:jsonIntegers,whole_immutable_inputs:[...seen.values()].sort((a,b)=>a.path.localeCompare(b.path)),checks_complete:true};
result.whole_input_summary={physical_files:seen.size,physical_bytes:[...seen.values()].reduce((n,p)=>n+p.bytes,0),logical_selected_units:unitFacts.length,logical_selected_unit_bytes:unitFacts.reduce((n,p)=>n+p.identity.bytes,0)};
result.checks=checks;return result;
}
