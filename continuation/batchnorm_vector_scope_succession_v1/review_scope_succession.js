async function reviewBatchnormVectorScope(IO,H,options){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("BatchNorm vector scope succession: "+m);};
const seen=new Map(),unsafe=[];
async function read(p){need(p&&typeof p.path==="string"&&p.bytes<=1048576,"bounded whole immutable input");const r=await IO.read(p),q=H.identity(r);for(const k of ["blob_sha","bytes","sha256"])need(q[k]===p[k],"whole "+k+" "+p.path);const old=seen.get(p.path);if(old)need(old.blob_sha===p.blob_sha,"one path one fixed object");else seen.set(p.path,{path:p.path,...q});return r;}
const codecRaw=await read(options.helpers.integer_codec),codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
function revive(v){if(Array.isArray(v))return v.map(revive);if(v&&typeof v==="object"){if(Object.keys(v).length===1&&typeof v.__exact_decimal_integer__==="string")return BigInt(v.__exact_decimal_integer__);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,revive(x)]));}return v;}
function parse(r,label){const p=codec.parseBody(r);if(p.unsafe_integer_lexemes.length)unsafe.push({role:label,lexemes:p.unsafe_integer_lexemes});return revive(p.value);}
const sixRaw=await read(options.helpers.complete_six_stage),G=Function(sixRaw+";return createCompleteDropoutProjectionReview")()(r=>parse(r,"original transform annotation"),need);
const equal=(a,b)=>G.encode(a)===G.encode(b),id2=r=>{const p=H.identity(r);return {bytes:p.bytes,sha256:p.sha256};};
const branchRaw=await read(options.helpers.branch_alias),A=Function(branchRaw+";return createLocalBranchAndAliasReview")()(H,need,G.encode);
const prefixRaw=await read(options.helpers.prefix),PX=Function(prefixRaw+";return createVectorPrefixReview")()(H,A,need,G.encode);
const inputRaw=await read(options.input),I=parse(inputRaw,"complete component input"),dRaw=await read(options.derivation),D=parse(dRaw,"complete scope derivation");
need(I.schema==="heptatorch.batchnorm-vector-scope-succession.input.v1"&&I.qualification===false,"distinct unqualified source component");
need(D.status==="LOCAL_SOURCE_COMPONENT_FINAL_PARENT_SCOPE_PENDING"&&equal(D.input,options.input)&&equal(D.program,I.program),"whole D/input/program relationship");
const bodies={};for(const [path,p]of Object.entries(I.files))bodies[path]=await read({path,...p});
const P=I.program.path.slice(0,-"scope_admission.py".length),bn="tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/",tr="tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/";
const program=bodies[I.program.path],original=bodies[bn+"rebuild.py"],E=parse(bodies[bn+"SOURCE_INDEX.json"],"BatchNorm original index"),TE=parse(bodies[tr+"SOURCE_INDEX.json"],"transparent original index"),V=E.variants["batchnorm-branch"],TV=TE.variants["ten-transparent-cfg"],scope=parse(bodies[bn+"F32_SCOPE.json"],"whole original BatchNorm scope"),allCallers=parse(bodies[bn+"ALL_UNIT_CALLERS.json"],"whole original BatchNorm callers");
const specs=parse(bodies[tr+"SPECIFICATIONS.json"],"all ten original specifications"),specsOne=specs.filter(x=>x.name==="vector_shape");
need(specs.length===10&&specsOne.length===1&&equal(specsOne[0],{name:"vector_shape",gate:"b2",tensor_parameters:["v1"],before:id2(bodies[tr+"functions/before/vector_shape.hepta"])}),"fixed original vector specification only");
need(equal(I.counts,{files:Object.keys(bodies).length,python:Object.keys(bodies).filter(p=>p.endsWith(".py")).length,bytes:Object.values(bodies).reduce((s,r)=>s+H.utf8(r).length,0)})&&I.counts.files===38&&I.counts.python===5&&I.counts.bytes===343538,"whole selected runtime counts");
need(equal(D.counts,I.counts)&&equal(D.small_runtime_files.map(p=>({path:p.path,...Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]))})).sort((a,b)=>a.path.localeCompare(b.path)),Object.entries(I.files).map(([path,p])=>({path,...p})).sort((a,b)=>a.path.localeCompare(b.path))),"whole D runtime mapping");
const fixedText=/^FIXED = (\{[\s\S]*?\n\})\nCONTRACT = /m.exec(program);need(fixedText,"complete immutable fixed table");
const fixed=parse(fixedText[1],"program fixed table"),withoutProgram=Object.fromEntries(Object.entries(I.files).filter(([p])=>p!==I.program.path));need(equal(fixed,withoutProgram),"program and input exact fixed file set");
function wholeFunction(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);need(m,"complete named Python function "+name);const tail=raw.slice(m.index),z=/\ndef [A-Za-z_]/.exec(tail);return z?tail.slice(0,z.index+1):tail;}
const beforeFunction=wholeFunction(original,"verify_scope"),afterFunction=wholeFunction(program,"verify_current_scope"),FD=D.scope_function_derivation;
need(beforeFunction===FD.complete_before&&afterFunction===FD.complete_after,"complete original and derived scope functions");
need(equal(H.identity(beforeFunction),FD.complete_before_identity)&&equal(H.identity(afterFunction),FD.complete_after_identity),"whole scope function three identities");
need(FD.ordered_whole_literals.length===4&&!FD.original_verify_scope_file_modified,"four explicit scope derivation groups, original file intact");
let cursor=beforeFunction;for(const row of FD.ordered_whole_literals){need(cursor.split(row.before).length===2,"unique full forward literal");cursor=cursor.replace(row.before,row.after);}
need(cursor===afterFunction,"complete derived scope forward");
for(const row of [...FD.ordered_whole_literals].reverse()){need(cursor.split(row.after).length===2,"unique full inverse literal");cursor=cursor.replace(row.after,row.before);}
need(cursor===beforeFunction,"entire original verify_scope inverse");
need(!program.includes("J.verify_scope(")&&!program.includes("try:")&&!program.includes("except ")&&!program.includes("prepare_variant(")&&!program.includes("subprocess")&&!program.includes("Popen")&&!program.includes("def main("),"no failing historical gate fallback, historical whole-parent rebuild, process, or new execution entry");
for(const marker of [
'def bind_inputs(repository, input_path, input_sha256):',
'def verify_vector_projection(binding):',
'def verify_current_scope(ns,V,G,old,new,units,owners,M,effects,*,binding):',
'sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)',
'sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.flags.ignore_environment == 1 and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0',
'need(I["files"] == expected_files,',
'need(Path(__file__).absolute() == root / I["program"]["path"],',
'need(core==old["definitions"] and set(owners)==set(core),',
'need(set(old["definitions"])==set(new["definitions"]) and old["signatures"]==new["signatures"],',
'if name!="batchnorm_eval":need(new["definitions"][name]==body,',
'G is binding["BG"]',
'need(old["definitions"]["vector_shape"]==new["definitions"]["vector_shape"]==vector_after',
'projected,actual_effect=G.apply(body)',
'need(projected==new["definitions"]["batchnorm_eval"] and J.enc(actual_effect)==get(ns,row["effect"]),',
'need(set(effects)=={"batchnorm_eval"} and J.enc(effects["batchnorm_eval"])==J.enc(actual_effect),',
'J.verify_history(ns,V)',
'complete_producer_before_after_physical_gates_required',
])need(program.includes(marker),"complete explicit ordinary interface "+marker);
need(!/old\["definitions"\]\[[^\n]+\]\s*=(?!=)/.test(program)&&!/\bnew\["definitions"\]\[[^\n]+\]\s*=(?!=)/.test(program),"no source body substitution into actual parsed maps");
need(program.split("recheck_inputs(binding)").length>=5,"complete selected source rereads at local and scope boundaries");
need(I.contract.original_scope_functions===15&&I.contract.physical_units_required_by_scope_subcheck===64&&I.contract.original_limits===14&&I.contract.final_parent_bound===false&&I.contract.SOURCE_or_native_qualification===false,"explicit future full-parent boundaries");
need(equal(E.limits,TE.limits)&&Object.keys(E.limits).length===14,"all fourteen original limits unchanged");
const historical=bodies[tr+"functions/before/vector_shape.hepta"],current=bodies[tr+"functions/after/vector_shape.hepta"];
need(historical===bodies[bn+"scope-functions/vector_shape.hepta"]&&H.utf8(historical).length===1042&&H.utf8(current).length===989,"complete original helper and exact current successor");
const [projected,effect]=A.vectorShape(historical);
need(projected===current&&G.encode(effect,true)+"\n"===bodies[tr+"effects/vector_shape.json"],"complete original vector algorithm/effect independently regenerated");
const vp=A.parse(historical,"vector_shape"),vq=A.parse(current,"vector_shape"),t0=A.typed(vp),t1=A.typed(vq);
need(vp.head===vq.head&&vp.entry===vq.entry,"complete vector ABI and entry unchanged");
need(equal(effect.pure_removed_blocks,["b4"])&&equal(effect.duplicate_terminal_aliases,{})&&equal(Object.keys(effect.terminator_inverse),["b2","b3"]),"only pure forwarding block and two terminators changed");
need(vp.blocks.b4.lines.length===1&&!vp.blocks.b4.lines[0].includes(" = "),"removed block contains no arithmetic or opaque effects");
for(const [n,b]of Object.entries(vq.blocks)){need(b.header===vp.blocks[n].header&&equal(b.lines.slice(0,-1),vp.blocks[n].lines.slice(0,-1)),"every surviving full header and instruction unchanged");if(!Object.hasOwn(effect.terminator_inverse,n))need(equal(b,vp.blocks[n]),"each unaffected entire vector block unchanged");}
let whole=vp.head;for(const [n,b]of Object.entries(vp.blocks)){if(n==="b4")whole+=b.header+b.lines.join("");else{const q=vq.blocks[n];whole+=q.header+q.lines.slice(0,-1).join("")+(effect.terminator_inverse[n]?.before||q.lines.at(-1));}}whole+="end\n";need(whole===historical,"complete transparent inverse");
const calls=r=>r.split("\n").filter(s=>s.includes(" = call("));need(equal(calls(historical),calls(current))&&calls(current).length===5,"all complete ordered calls unchanged");
function signature(raw,name){const h=raw.split("\n")[0],m=/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(h);need(m&&m[1]===name,"whole named HIA signature");return {args:m[2]?m[2].split(",").map(z=>z.split(":")[1]):[],returns:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[],header:h};}
const helperSignatures={};
for(const name of ["valid_f32","dptr","r43_local_getw_scan3920v1_19","terror"])helperSignatures[name]=signature(bodies[bn+"scope-functions/"+name+".hepta"],name);
for(const [parsed,typed]of [[vp,t0],[vq,t1]])for(const [name,b]of Object.entries(parsed.blocks))for(const line of b.lines.slice(0,-1)){const op=A.op(line);if(op.opcode!=="call")continue;const target=parse(op.annotation,"call annotation").function,sig=helperSignatures[target];need(sig&&equal(op.args.map(a=>typed.environments[name][a]),sig.args)&&equal([op.type],sig.returns),"all vector call parameter/result types against complete original helpers");}
const prefix=PX.arbitraryPrefix(historical,current,effect);
need(G.encode(prefix,true)+"\n"===bodies[P+"vector-arbitrary-prefix.json"],"exact original arbitrary-u64 symbolic zero partition result");
need(prefix.arbitrary_u64_guard_results_partitioned_only_by_zero&&prefix.rows.length===2,"no representative-only nonzero assumption");
const vectorScope=parse(bodies[tr+"scopes/vector_shape.json"],"whole historical vector scope");
need(equal(vectorScope.complete_before,id2(historical))&&equal(vectorScope.complete_after,id2(current))&&equal(vectorScope.gate_proof,effect.F32_gate),"whole historical scope/effect relationships");
need(Object.keys(vectorScope.all_actual_unit_callers).length===4,"four historical vector caller descriptors retained, not declared current");
for(const [n,p]of Object.entries(TV.guards)){const raw=bodies[tr+p.path];need(raw===bodies[bn+V.scope_functions[n].path]&&equal(id2(raw),vectorScope.original_guard_helpers[n]),"complete original vector/BatchNorm guard same");}
const originalScopeHelpers={},currentScopeExpectations={};
need(Object.keys(V.scope_functions).length===15&&equal(Object.keys(V.scope_functions).sort(),Object.keys(scope.scope_helpers).sort()),"exact original fifteen helper names");
for(const [n,p]of Object.entries(V.scope_functions)){const r=bodies[bn+p.path];need(equal(id2(r),{bytes:p.bytes,sha256:p.sha256})&&equal(id2(r),scope.scope_helpers[n]),"every original full scope helper identity");originalScopeHelpers[n]=H.identity(r);currentScopeExpectations[n]=H.identity(n==="vector_shape"?current:r);}
need(Object.keys(currentScopeExpectations).filter(n=>!equal(currentScopeExpectations[n],originalScopeHelpers[n])).join(",")==="vector_shape","only proven vector identity differs in future scope contract");
const bnorm=bodies[bn+V.changed.batchnorm_eval.before.path],anorm=bodies[bn+V.changed.batchnorm_eval.after.path],bp=A.batchnorm(bnorm);
need(bp[0]===anorm&&G.encode(bp[1],true)+"\n"===bodies[bn+V.changed.batchnorm_eval.effect.path],"whole original BatchNorm branch effect regenerated");
need(equal(id2(bnorm),scope.target)&&bnorm.split("block b4",1)[0]===anorm.split("block b4",1)[0],"complete original BatchNorm target and pre-rank prefix");
need(bp[1].before_nonterminator_instructions===79&&bp[1].after_nonterminator_instructions===79&&equal(bp[1].removed_blocks,["b6","b8","b12","b16"])&&Object.keys(bp[1].changed_terminator_blocks).length===7,"unchanged original BatchNorm effect conditions");
const caller=bodies[bn+"scope-functions/softmin_protocol_previous_command.hepta"],record=allCallers.batchnorm_eval["scan3920v1_22::softmin_protocol_previous_command"];
need(record.call_count===1&&equal(record.function,id2(caller))&&(caller.match(/\{"function":"batchnorm_eval"\}/g)||[]).length===1,"entire original sole direct caller body and count");
const namedCalls=[...new Set([...caller.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))].sort();
need(equal(namedCalls,scope.direct_protocol_caller.softmin_protocol_previous_command.calls),"entire historical protocol caller target set");
need(equal(scope.direct_protocol_caller.softmin_protocol_previous_command.function,id2(caller)),"historical direct protocol caller complete identity");
need(equal(scope.direct_protocol_caller.softmin_protocol_previous_command.direct_callers,["targeted_grad_previous_command"]),"original incoming caller expectation preserved, actual final global scan pending");
const history=parse(bodies[bn+V.history.path],"whole original BatchNorm history");
need(history.no_original_failure_erased&&!history.behavior_qualified&&history.records.length===V.history_records&&history.records.filter(r=>r.exit_code!==0).length===1,"all original history including original failure preserved");
for(const r of history.records){need(r.complete&&r.durable&&r.terminal,"every original historical record terminal");if(r.public_stderr){const p=r.public_stderr,raw=bodies[bn+p.path];need(typeof raw==="string"&&equal(id2(raw),{bytes:p.bytes,sha256:p.sha256}),"whole original failed stderr preserved");}}
need(typeof bodies[tr+"rebuild.py"]==="string"&&bodies[tr+"rebuild.py"].includes('def arbitrary_prefix(T,before,after,effect):')&&program.includes("prefix = CJ.arbitrary_prefix(T, before, after, effect)")&&program.includes("projected, effect = T.apply(before, selected[0])"),"new Python uses exact original complete transform and arbitrary prefix APIs");
need(program.includes('scope["scope_helpers"]')&&program.includes('assert actual==parse(get(ns,V["all_unit_callers"]))')&&program.includes('row["direct_callers"]==sorted(callers[n])')&&program.includes('row["calls"]==sorted({t.decode()for t in M.CALL.findall(helper[n])})'),"original complete current-target caller and protocol conditions retained");
need(program.includes('current_vector_callers":unit_callers(M,units,"vector_shape")')&&program.includes('historical_vector_callers_reused_as_current":False'),"historical vector callers are separate from future actual current caller scan");
return {schema:"heptatorch.batchnorm-vector-scope-succession.local-review.v1",status:"PASS_LOCAL_SCOPE_SUCCESSION_COMPONENT_CURRENT_PARENT_PENDING",program:I.program,input:options.input,derivation:options.derivation,original_scope_function:{source:options.original_batchnorm_rebuild,identity:H.identity(beforeFunction),preserved:true},derived_scope_function:{identity:H.identity(afterFunction),complete_forward_and_inverse:true,literal_groups:4},vector:{before:H.identity(historical),after:H.identity(current),whole_effect:H.identity(bodies[tr+"effects/vector_shape.json"]),complete_arbitrary_prefix:prefix,whole_arbitrary_prefix:H.identity(bodies[P+"vector-arbitrary-prefix.json"]),all_five_call_instructions_and_order_unchanged:true,all_vector_call_ABIs_checked_against_four_complete_helpers:true,only_pure_block_removed:"b4",changed_terminators:["b2","b3"]},batchnorm:{whole_effect:H.identity(bodies[bn+V.changed.batchnorm_eval.effect.path]),original_target_before:H.identity(bnorm),original_target_after:H.identity(anorm),historical_direct_caller:H.identity(caller),original_scope_helpers:originalScopeHelpers,future_current_scope_expected_helpers:currentScopeExpectations,original_history_records:history.records.length,original_failed_history_records:1},ordinary_interfaces:{bind_arguments:3,binding_shape:"named dictionary",current_scope_original_positional_arguments:9,current_scope_required_keyword:"binding",physical_units_required:64,original_limits:E.limits,original_historical_gate_not_invoked_then_skipped:true,actual_source_maps_never_historically_rewritten:true,no_cli_or_workflow_added:true},boundaries:{current_complete_parent_bound:false,current_all_15_helpers_whole_verified:false,current_all_64_units_or_callers_verified:false,complete_old_and_new_physical_builder_gates_required_at_future_integration:true,historical_vector_four_caller_descriptors_are_not_current:true,CPython_executed:false,native_Torch_compiler_linker_executed:false,source82_or_aggregate_rebuilt:false,new_numeric_protocol_memory_population:false,current_runtime_qualification:false,old_capsule_build_or_native_qualification_transferred:false},unsafe_integer_lexemes:unsafe,whole_immutable_inputs:[...seen.values()].sort((a,b)=>a.path.localeCompare(b.path)),whole_input_summary:{physical_files:seen.size,physical_bytes:[...seen.values()].reduce((s,p)=>s+p.bytes,0)},checks};
}
