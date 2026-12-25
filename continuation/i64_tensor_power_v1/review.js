async function reviewI64TensorPower(IO,H,RI) {
const reads=[],checks=[];let predicates=0;
function need(ok,label){predicates++;if(!ok)throw Error(label);}
function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
function same(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
const raw={},pins={};
async function read(p){if(raw[p.path]!==undefined){need(same(pins[p.path],p),"same whole path pin");return raw[p.path];}
 const s=await IO.read(p);need(same(H.identity(s),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole identity "+p.path);
 raw[p.path]=s;pins[p.path]=p;reads.push(p);return s;}
function replace(s,b,a,name){need(typeof b==="string"&&b.length>0&&b!==a,"nonempty different literal "+name);need(s.split(b).length===2,"unique complete before "+name);const r=s.replace(b,a);need(r.split(a).length===2&&r.replace(a,b)===s,"whole inverse "+name);return r;}
function funcs(s){const m=[...s.matchAll(/^fn (\w+)\(/gm)],out={};for(let i=0;i<m.length;i++){need(!(m[i][1] in out),"unique whole function");out[m[i][1]]=s.slice(m[i].index,m[i+1]?.index||s.length);}return out;}
function py(s,name){const m=new RegExp("^def "+name+"\\(","m").exec(s);need(m,"complete Python function "+name);const r=/^def \w+\(/gm;r.lastIndex=m.index+1;const n=r.exec(s);return s.slice(m.index,n?.index||s.length);}
function sig(s){const m=/^fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\)/.exec(s);need(m,"whole ABI");return {args:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3],effects:m[4].split(",").sort()};}
function calls(s){return [...s.matchAll(/ = call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(m=>m[1]);}
function counts(s){return{functions:[...s.matchAll(/^fn /gm)].length,blocks:[...s.matchAll(/^block /gm)].length,instructions:[...s.matchAll(/^  .* = /gm)].length};}
const I=JSON.parse(await read(RI.profile_input));
need(I.schema==="heptatorch.i64-tensor-power-profile.input.v1"&&I.profile==="operator-inputs-gc-i64-tensor-power-v1","explicit power profile");
need(I.files.length===87&&I.python_count===35&&I.full_file_bytes===20372968,"fixed87/35/full bytes");
need(same(I.files.map(p=>p.path),I.files.map(p=>p.path).sort())&&new Set(I.files.map(p=>p.path)).size===I.files.length,"whole input order");
for(let at=0;at<I.files.length;at+=8){
 const batch=I.files.slice(at,at+8),answers=await Promise.allSettled(batch.map(p=>IO.read(p)));
 for(let j=0;j<batch.length;j++){const p=batch[j],a=answers[j];need(a.status==="fulfilled","whole read "+p.path);const s=a.value;
  need(same(H.identity(s),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole identity "+p.path);
  if(raw[p.path]!==undefined)need(raw[p.path]===s&&same(pins[p.path],p),"same prior whole read");
  else{raw[p.path]=s;pins[p.path]=p;reads.push(p);}}
}
need(I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0)&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length,"exact input census");
const D=JSON.parse(raw[I.power_fixed.derivation.path]),CD=JSON.parse(await read(RI.code_derivation));
const parent=JSON.parse(raw[I.power_fixed.parent_input.path]),G=JSON.parse(raw[I.fixed.original_gc_input.path]),
 C=JSON.parse(raw[I.fixed.original_contract.path]),chain=JSON.parse(raw[I.fixed.composition_derivation.path]),F=JSON.parse(raw[I.fixed.function_packet.path]);
need(same(D.parent_source71,parent.source71)&&same(D.parent_client14,parent.client14)&&same(parent.source71,G.candidate_source71)&&same(parent.client14,G.candidate_client14),"whole parent domains");
need(same(I.parent_source71,parent.source71)&&same(I.parent_client14,parent.client14),"explicit separate parent maps");
need(same(I.source71,D.after_source71)&&same(I.client14,D.after_client14),"complete final maps");
for(const p of parent.files)need(I.files.some(q=>same(p,q)),"every fixed parent dependency retained");
need(same(I.limits,parent.limits)&&same(I.budgets,parent.budgets)&&same(I.retained_files,parent.retained_files),"all14 original limits and budgets/68 retained");
let at=0,original="";
for(let j=0;j<I.aggregate_parts.parts.length;j++){const row=I.aggregate_parts.parts[j];need(row.ordinal===j&&row.byte_offset===at,"whole contiguous6fa part");const s=raw[row.pin.path];original+=s;at+=s.length;}
need(I.aggregate_parts.parts.length===21&&same(H.identity(original),chain.shared_runtime)&&same(chain.shared_runtime,F.before_runtime),"all21 parts reconstruct whole6fa");
let baseline=original;for(const r of F.changed_functions)baseline=replace(baseline,r.before_body,r.body,r.name);
const added=F.new_functions.map(r=>r.body).join("");baseline+=added;
need(same(H.identity(baseline),chain.inputs_runtime),"whole reachable53 parent");
for(const r of chain.operator_three_complete_routes)baseline=replace(baseline,r.before.body,r.after.body,r.name);
need(same(H.identity(baseline),chain.final_runtime),"whole acb9 parent");
baseline=replace(baseline,raw[I.fixed.gc_before.path],raw[I.fixed.gc_after.path],"whole GC source");
const baselineIdentity=H.identity(baseline);need(same(baselineIdentity,D.parent_runtime)&&same(baselineIdentity,parent.after_runtime),"whole775ed baseline");
let candidate=baseline;for(const r of D.hia_routes){
 need(raw[r.before.path]===r.before_body&&raw[r.after.path]===r.after_body,"exact full HIA text");
 candidate=replace(candidate,r.before_body,r.after_body,r.name);
}
const candidateIdentity=H.identity(candidate);
need(same(candidateIdentity,I.after_runtime)&&same(candidateIdentity,D.after_runtime),"whole power aggregate");
let inverse=candidate;for(const r of [...D.hia_routes].reverse())inverse=replace(inverse,r.after_body,r.before_body,"inverse "+r.name);
need(inverse===baseline,"complete inverse to775ed");
const beforeFunctions=funcs(baseline),afterFunctions=funcs(candidate),names=Object.keys(beforeFunctions),changed=[];
need(names.length===4230&&same(names,Object.keys(afterFunctions)),"same4230 definitions in original order");
for(const name of names){need(same(sig(beforeFunctions[name]),sig(afterFunctions[name])),"same original function ABI "+name);
 if(beforeFunctions[name]!==afterFunctions[name])changed.push(name);}
need(same(changed,D.hia_routes.map(r=>r.name))&&names.length-changed.length===4228,"exact2 complete changes/4228 unchanged");
need(same(counts(candidate),I.after_counts)&&same(counts(baseline),parent.after_counts),"actual full aggregate counts");
const oldCalls=calls(baseline),newCalls=calls(candidate);need(same(oldCalls,newCalls)&&newCalls.length===48711,"every ordered call unchanged");
const sourceMap=JSON.parse(JSON.stringify(parent.source71));sourceMap["tools/current_runtime/source/runtime.hepta"]=candidateIdentity;
const unitRows=[];
for(const r of D.unit_routes){let u=raw[r.before.path];const old=u;
 for(const f of D.hia_routes)if(r.name.endsWith("/"+f.unit+".hepta"))u=replace(u,f.before_body,f.after_body,"complete unit "+f.name);
 need(u===raw[r.after.path],"entire final unit");const unitFns=funcs(u),oldUnitFns=funcs(old);
 const imports=Object.keys(unitFns).filter(n=>unitFns[n].split("\n")[0].endsWith("external()"));
 for(const name of Object.keys(unitFns)){if(imports.includes(name))need(unitFns[name]===oldUnitFns[name],"unchanged complete import");else need(unitFns[name]===afterFunctions[name],"whole unit definition equals aggregate");}
 const c=counts(u);need(c.functions<=I.limits.functions&&c.blocks<=I.limits.blocks&&c.instructions<=I.limits.instructions&&u.length<=I.limits.source_bytes,"whole unit source limits");
 sourceMap[r.name]=H.identity(u);unitRows.push({path:r.name,identity:sourceMap[r.name],signatures:c.functions,definitions:Object.keys(unitFns).length-imports.length,blocks:c.blocks,instructions:c.instructions});
}
const manifest=JSON.parse(raw[D.manifest.before.path]);manifest.name+=D.manifest.name_suffix;
Object.assign(manifest.runtime,I.after_counts,{sha256:candidateIdentity.sha256});
for(const row of manifest.units){const n="tools/current_runtime/source/"+row.path;if(D.unit_routes.some(r=>r.name===n))row.sha256=sourceMap[n].sha256;}
const manifestRaw=JSON.stringify(canon(manifest),null,2)+"\n";need(manifestRaw===raw[D.manifest.after.path],"whole53 manifest exact derivation");
sourceMap["tools/current_runtime/source/manifest.json"]=H.identity(manifestRaw);
need(same(sourceMap,I.source71)&&Object.keys(sourceMap).length===71,"whole71 identity mapping");
const changedSource=Object.keys(sourceMap).filter(n=>!same(sourceMap[n],parent.source71[n])).sort();
need(same(changedSource,D.changed_source_paths)&&changedSource.length===4,"exact4/67 source mapping");
const clients={};for(const [name,pin]of Object.entries(parent.client_carriers))clients[name]=raw[pin.path];
for(const r of D.client_routes){const p=r.literal;need(p.count===1&&clients[r.name]===raw[r.before.path],"fixed full client predecessor");
 clients[r.name]=replace(clients[r.name],p.before,p.after,"whole client "+r.name);need(clients[r.name]===raw[r.after.path],"fixed full client successor");}
need(same(Object.fromEntries(Object.entries(clients).map(([n,s])=>[n,H.identity(s)])),I.client14),"whole final14 complete sources");
need(Object.keys(clients).filter(n=>!same(I.client14[n],parent.client14[n])).length===3,"3 new/11 unchanged clients");
need(same(I.unchanged_objects,parent.unchanged_objects)&&Object.keys(I.unchanged_objects).length===45,"same45 original objects");
for(const [name,pin]of Object.entries(I.unchanged_objects))need(same(pin,C.products[name]),"original product identity "+name);
need(!("scan3920v1_08.o" in I.unchanged_objects)&&!("scan3920v1_13.o" in I.unchanged_objects),"changed units already outside original45 set");
for(const guard of D.complete_fill_and_layout_guards)need(same(H.identity(afterFunctions[guard.name]),guard.identity)&&afterFunctions[guard.name]===beforeFunctions[guard.name],"entire existing fill/layout guard "+guard.name);
let newProgram=raw[CD.before.path];
for(const e of CD.complete_literal_edits){need(newProgram.split(e.before).length-1===e.count,"exact program literal count "+e.label);newProgram=newProgram.split(e.before).join(e.after);}
need(newProgram===raw[CD.after.path],"complete derived profile program");
let oldProgram=newProgram;for(const e of [...CD.complete_literal_edits].reverse()){need(oldProgram.split(e.after).length-1===e.count,"program inverse count");oldProgram=oldProgram.split(e.after).join(e.before);}
need(oldProgram===raw[CD.before.path],"whole program reverse");
for(const r of CD.unchanged_complete_functions)need(py(newProgram,r.name)===py(oldProgram,r.name)&&same(H.identity(py(newProgram,r.name)),r.identity),"whole unchanged helper "+r.name);
const controls=raw[I.programs.source_controls.path],model=raw[I.power_fixed.divrem_source.path];
for(const name of ["tokens","parameters","parse_function"])need(py(controls,name)===py(model,name),"entire original SOURCE parser "+name);
need(py(controls,"execute_pure")===py(model,"execute_pure").replace("for _ in range(16):","for _ in range(256):"),"exact ordinary SOURCE evaluator bound");
need(controls.includes('if row["name"] in builder.SUPPORT:\n            continue'),"separate private support/core names");
const E=Function(await read(RI.source_evaluator)+";return createI64PowerSourceEvaluator")()();
const old=E.parse(D.hia_routes[0].before_body),now=E.parse(D.hia_routes[0].after_body);
const V=[...new Set([...Array.from({length:67},(_,i)=>BigInt(i-33)),-E.SIGN,-E.SIGN+1n,-E.SIGN+2n,E.SIGN-1n,E.SIGN-2n,E.SIGN-3n,-(1n<<62n),1n<<62n,-(1n<<53n),1n<<53n,-(1n<<32n),1n<<32n,-(1n<<31n),1n<<31n])].sort((a,b)=>a<b?-1:a>b?1:0);
let compared=0;for(const a of V)for(const b of V)for(let action=1;action<=7;action++){const want=E.expected(action,a,b);need(E.execute(old,[action,a&E.MASK,b&E.MASK]).word===want&&E.execute(now,[action,a&E.MASK,b&E.MASK]).word===want,"original action SOURCE result");compared++;}
const values=JSON.parse(await read(RI.source_values));
need(compared===values.original_scalar_comparisons&&compared===45927&&values.observations.length===437,"fixed ordinary numerical SOURCE populations");
let maxBlocks=0;
for(const row of values.observations){const a=BigInt(row.base),b=BigInt(row.exponent),got=E.execute(now,[8,a&E.MASK,b&E.MASK]),want=E.expected(8,a,b),hex=n=>n.toString(16).padStart(16,"0");
 need(hex(got.word)===row.actual_word&&hex(want)===row.expected_word&&got.word===want&&got.blocks===row.block_transitions,"ordinary power SOURCE value");maxBlocks=Math.max(maxBlocks,got.blocks);}
need(maxBlocks===131&&maxBlocks===values.maximum_power_block_transitions,"ordinary power SOURCE loop bound");
need(I.budgets.source_seconds===600&&I.budgets.cold_seconds===330&&I.budgets.tool_seconds===120&&I.budgets.recovery_parent_seconds===2040,"all original execution budgets");
return {schema:"heptatorch.i64-tensor-power.complete-hosted-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
profile:I.profile,input:RI.profile_input,program:I.programs.build,delta:I.power_fixed.derivation,
whole_inputs:reads,whole_input_count:reads.length,whole_input_bytes:reads.reduce((n,p)=>n+p.bytes,0),predicates,
parent_runtime:baselineIdentity,after_runtime:candidateIdentity,counts:I.after_counts,functions_unchanged:4228,
complete_whole_inverse:true,unit_rows:unitRows,manifest:I.source71["tools/current_runtime/source/manifest.json"],
client14:I.client14,client_files_unchanged:11,source_mapping_unchanged:67,ordered_calls_unchanged:48711,external_calls_unchanged:22463,
original_objects_unchanged:45,original_limits:I.limits,original_budgets:I.budgets,
ordinary_source_values:{original_scalar_comparisons:45927,power_scalar_comparisons:437,maximum_block_transitions:131,complete_values:RI.source_values},
actual_CPython_executed:false,actual_HIA_compilation:false,actual_Torch_executed:false,actual_native_executed:false,
physical71_recovery_readback_pending:true,all_original_numeric_qualification_transferred:false,
fixed31a_TensorTensor_scope_only:true,source_review_does_not_substitute_original_functional_suites:true};
}
