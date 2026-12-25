
function deriveClosedRoundSource(H,F,readRaw,PI,PD,CI,helperPins,before,clients) {
 let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error("closed-round derive: "+m);};
 const canon=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]))):v;
 const memo=new Map;const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),hash=raw=>{if(!memo.has(raw))memo.set(raw,H.identity(raw));return memo.get(raw);},id2=p=>({bytes:p.bytes,sha256:p.sha256});
 const codec=Function(readRaw(helperPins.integer_codec)+";return createStoppedDiagnosticSourceDecoder")()(H);
 let unsafe=0;function revive(v){if(Array.isArray(v))return v.map(revive);if(v&&typeof v==="object"){if(Object.keys(v).length===1&&typeof v.__exact_decimal_integer__==="string")return BigInt(v.__exact_decimal_integer__);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,revive(x)]));}return v;}
 const parse=raw=>{const p=codec.parseBody(raw);unsafe+=p.unsafe_integer_lexemes.length;return revive(p.value);};
 const G=Function(readRaw(helperPins.complete_six_stage)+";return createCompleteDropoutProjectionReview")()(parse,need);
 const A=Function(readRaw(helperPins.branch_alias)+";return createLocalBranchAndAliasReview")()(H,need,G.encode);
 const typed=Function(readRaw(helperPins.selected_abi)+";return createSelectedFunctionABIReview")()(G,need,(a,b)=>G.encode(a)===G.encode(b),hash);
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json";
 const CLOSED="tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1/",ROUND="tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1/";
 const find=p=>{const a=CI.original_files.filter(x=>x.path===p);need(a.length===1,"complete component original path "+p);return a[0];};
 const scope=parse(readRaw(find(CLOSED+"variants/closed-f32-cfg/F32_SCOPE.json")));
 const cv=parse(readRaw(find(CLOSED+"SOURCE_INDEX.json"))).variants["closed-f32-cfg"];
 const old=F.parseCompleteHIA(before[RUNTIME]),targets=Object.keys(CI.targets),changes={},full11={},selected={},rows=[];
 const roots=["mish_inplace_execute32_r46_v1","native_f32_grad_fill_admit_v1","native_f32_nan_to_num","native_f32_prelu","native_f32_rrelu","native_f32_softmin"];
 need(same(scope.roots.slice().sort(),roots.slice().sort())&&Object.keys(scope.functions).length===11&&scope.closed_reverse_callers===true&&same(Object.keys(scope.validation_functions).sort(),["tensor_dtype","valid","valid_f32"]),"all original closed scope roots and validation population");
 for(const name of roots.filter(n=>n!=="mish_inplace_execute32_r46_v1")){
  const [head,bs]=G.splitFunction(old.definitions[name]),entry=/ entry\((\w+)\)$/.exec(head)[1],[start,ps,ls]=bs[0],ops=ls.slice(1,-1).map(G.instruction);
  need(start===entry&&ops.length===3&&ops[0][2]==="call"&&G.encode(ops[0][4])==='{"function":"valid_f32"}'&&ops[1][2]==="const"&&G.encode(ops[1][4])==='{"value":0}',"original root performs exactly valid_f32 then zero");
  need(["compare.eq","compare.ne"].includes(ops[2][2])&&same(ops[2][3],[ops[0][0],ops[1][0]]),"complete original F32 compare");
  const term=G.parseTerm(ls.at(-1)),fi=ops[2][2]==="compare.eq"?0:1;
  need(term.kind==="branch"&&term.condition===ops[2][0],"exact original validity branch");
  const f=bs.find(b=>b[0]===term.edges[fi][0]),gate=scope.functions[name].entry_F32_rank_gate;
  need(f&&f[1].length===0&&f[2].length===3,"original zero failure block shape");
  const op=G.instruction(f[2][1]),ret=G.parseTerm(f[2].at(-1));
  need(op[2]==="const"&&op[3].length===0&&G.encode(op[4])==='{"value":0}'&&ret.kind==="ret"&&same(ret.args,[op[0]]),"original whole failure return");
  need(gate.whole_entry===ls.join("\n")+"\n"&&gate.failure_block===f[2].join("\n")+"\n"&&gate.success_block===term.edges[1-fi][0],"full original F32 gate source binding");
 }
 const [,mishRows]=G.splitFunction(old.definitions.mish_inplace_execute32_r46_v1),mr=Object.fromEntries(mishRows.map(([n,p,l])=>[n,l])),mg=scope.functions.mish_inplace_execute32_r46_v1.entry_F32_rank_gate;
 need(mg.whole_valid_entry===mr.start.join("\n")+"\n"&&mg.whole_dtype_gate===mr.dtype.join("\n")+"\n"&&mr.start.at(-1)==="  branch r3 dtype(s,x) failed()"&&mr.dtype.at(-1)==="  branch r16 guard(dtype_s,dtype_x,r7) reject(dtype_s,r17)","whole original Mish validity/dtype/rank paths");
 for(const line of ['  r7:u64 = call(dtype_s,r6) {"function":"getw"}','  r10:bool = compare.eq(r7,r9)','  r15:bool = compare.le(r8,r14)','  r5:u64 = const() {"value":576}','  r9:u64 = const() {"value":0}','  r14:u64 = const() {"value":4}'])need(mr.dtype.includes(line),"exact original dtype/rank operation");
 need(old.definitions.native_f32_prelu.includes('  weight_valid:u64 = call(ws,ww) {"function":"valid_f32"}')&&old.definitions.native_f32_prelu.includes("  branch bad_weight failure() shape(ws,wx,ww)"),"whole original PReLU weight admission");

 need(old.order.length===4396&&Object.keys(before).length===82&&Object.keys(clients).length===14,"actual full parent domains");
 for(const[n,row]of Object.entries(CI.targets)){
  const b=readRaw(row.before),a=readRaw(row.after);need(old.definitions[n]===b&&b.split("\n")[0]===a.split("\n")[0],"actual whole target and ABI "+n);changes[n]=a;
  rows.push({name:n,owner:row.owner,source_path:SOURCE+"units/"+row.owner+".hepta",before:hash(b),after:hash(a),component_before:row.before,component_after:row.after});
 }
 for(const n of Object.keys(scope.functions)){
  need(same(id2(hash(old.definitions[n])),scope.functions[n].whole),"all11 actual full original scope "+n);
  const [projected,proof]=G.fullProjection(old.definitions[n]);full11[n]=proof;
  need(projected===(changes[n]??old.definitions[n]),"all11 exact original projection "+n);
  if(projected!==old.definitions[n])selected[n]=proof;
 }
 const all11Raw=G.encode(full11,true)+"\n",selectedRaw=G.encode(selected,true)+"\n";
 need(all11Raw===readRaw({path:CI.original_all11.original_path,...CI.original_all11.whole}),"whole1,175,802 original all11 proof independently regenerated");
 need(selectedRaw===readRaw(find(CLOSED+"variants/closed-f32-cfg/EFFECT_EQUIVALENCE.json")),"whole original four-function effect independently regenerated");
 const aliases={"opt_in_rounding_f32_backward":"opt_in_round_f32_backward","opt_in_sign_f32_backward":"opt_in_round_f32_backward","rankn_rounding_f32_word":"opt_in_round_f32_word"};
 const roundNames=[...new Set([...Object.keys(aliases),...Object.values(aliases)])].sort();
 const [aliasAfter,added,aliasProof]=A.aliases(Object.fromEntries(roundNames.map(n=>[n,old.definitions[n]])));
 need(same(added,{})&&Object.keys(aliasAfter).length===3,"exact three aliases");
 for(const n of Object.keys(aliases))need(aliasAfter[n]===changes[n],"whole original alias endpoint");
 const aliasRaw=G.encode(aliasProof,true)+"\n";
 need(aliasRaw===readRaw(find(ROUND+"PROOF.json")),"whole original alias proof independently regenerated");
 const after={...before},unit11=SOURCE+"units/scan3920v1_11.hepta",u11=F.parseCompleteHIA(before[unit11],true),declaration='fn opt_in_round_f32_word(word:u64,operation:u64) -> (u64) effects(read,write,trap) external()\n',inserted=declaration;
 need(!u11.signatures.opt_in_round_f32_word&&u11.imports.rankn_checked_linear_offset&&!before[unit11].includes(declaration),"single new canonical import and same existing provider");
 const first=u11.order[0],firstBody=u11.definitions[first],offset=before[unit11].indexOf(firstBody);
 need(offset>=0&&before[unit11].split(firstBody).length===2,"whole first unit11 definition");
 after[unit11]=before[unit11].slice(0,offset)+inserted+before[unit11].slice(offset);
 const importProof={unit:"scan3920v1_11",offset,first_definition:first,inserted_text:inserted,before:hash(before[unit11]),after:hash(after[unit11]),whole_inverse:true};
 const once=(r,b,a,label)=>{need(r.split(b).length===2,"unique complete replacement "+label);return r.replace(b,a);};
 for(const row of rows){after[RUNTIME]=once(after[RUNTIME],old.definitions[row.name],changes[row.name],"runtime "+row.name);after[row.source_path]=once(after[row.source_path],old.definitions[row.name],changes[row.name],"physical "+row.name);}
 const next=F.parseCompleteHIA(after[RUNTIME]),oldManifest=JSON.parse(before[MANIFEST]),manifest=JSON.parse(before[MANIFEST]),suffix="-closed4-round3-v1";
 manifest.name+=suffix;for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=next.stats[k];manifest.runtime.sha256=hash(after[RUNTIME]).sha256;for(const u of manifest.units)u.sha256=hash(after[SOURCE+u.path]).sha256;after[MANIFEST]=JSON.stringify(canon(manifest),null,2)+"\n";
 need(same(old.order,next.order)&&same(old.signatures,next.signatures),"all4396 global signatures/order unchanged");
 for(const n of old.order)need(next.definitions[n]===(changes[n]??old.definitions[n]),"all4396 full definitions");
 const tracked=[...new Set([...targets,...Object.keys(scope.functions),...Object.keys(scope.validation_functions),...Object.values(aliases)])].sort();
 const beforeCallers=Object.fromEntries(tracked.map(n=>[n,{}])),afterCallers=Object.fromEntries(tracked.map(n=>[n,{}])),oldLogical={},newLogical={},owners={},providers={},oldImports={},newImports={},records=[],oldRecords=[],changedUnits=[],limits=PD.original14_limits;
 let oldExternal=0,newExternal=0;
 function collect(p,un,detailed,logical){for(const n of p.order){const cs={};for(const t of p.callSites[n]){(logical[t]??=new Set).add(n);if(Object.hasOwn(detailed,t))cs[t]=(cs[t]||0)+1;}for(const[t,k]of Object.entries(cs))detailed[t][un+"::"+n]={function:id2(hash(p.definitions[n])),call_count:k,typed_ABI:p.signatures[n]};}}
 for(const u of oldManifest.units){
  const rel=SOURCE+u.path,b=before[rel],a=after[rel],p=F.parseCompleteHIA(b,true),q=b===a?p:F.parseCompleteHIA(a,true),extra=u.name==="scan3920v1_11"?["opt_in_round_f32_word"]:[];
  need(hash(b).sha256===u.sha256&&hash(a).sha256===manifest.units.find(v=>v.name===u.name).sha256,"full physical manifest endpoints");
  need(same(p.order,q.order)&&same(p.exports,q.exports)&&same(Object.keys(q.imports).filter(n=>Object.hasOwn(p.imports,n)),Object.keys(p.imports)),"whole definitions/exports/import relative order");
  need(same(Object.keys(q.imports).sort(),[...Object.keys(p.imports),...extra].sort())&&same(Object.keys(q.signatures).sort(),[...Object.keys(p.signatures),...extra].sort()),"only one explicit import");
  for(const[n,s]of Object.entries(p.signatures))need(same(s,q.signatures[n]),"every old module ABI");
  if(b!==a)changedUnits.push(u.name);
  for(const n of p.exports){need(!providers[n],"unique export provider");providers[n]={owner:u.name,signature:p.signatures[n]};}
  oldImports[u.name]=p.imports;newImports[u.name]=q.imports;
  if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!owners[n]&&p.definitions[n]===old.definitions[n]&&q.definitions[n]===next.definitions[n],"all runtime definitions uniquely match64 unit files");owners[n]=u.name;}
  const ext=z=>Object.values(z.callSites).reduce((s,v)=>s+v.filter(n=>Object.hasOwn(z.imports,n)).length,0),eb=ext(p),ea=ext(q);oldExternal+=eb;newExternal+=ea;
  oldRecords.push({name:u.name,path:u.path,identity:hash(b),counts:p.stats,external_calls:eb});records.push({name:u.name,path:u.path,identity:hash(a),counts:q.stats,external_calls:ea});
  collect(p,u.name,beforeCallers,oldLogical);collect(q,u.name,afterCallers,newLogical);
  need(q.stats.signatures<=limits.functions&&q.stats.blocks<=limits.blocks&&q.stats.instructions<=limits.instructions&&a.length<=limits.source_bytes,"all64 fixed SOURCE unit limits");
 }
 need(same(changedUnits.slice().sort(),["hardsigmoid_inplace_r46_v1","scan3920v1_11","scan3920v1_15","scan3920v1_16"].sort()),"only four changed units");
 const graph=maps=>Object.fromEntries(Object.entries(maps).map(([un,m])=>{const deps=new Set;for(const[n,s]of Object.entries(m)){const p=providers[n];need(p&&p.owner!==un&&same(p.signature,s),"all complete imports resolve full ABI");deps.add(p.owner);}return [un,[...deps].sort()];}));
 const deps=graph(newImports);need(same(deps,graph(oldImports))&&same(deps,PD.module_plan.dependencies),"same whole64 module dependency graph");
 const done=new Set,layers=[];while(done.size<64){const ns=oldManifest.units.map(u=>u.name).filter(n=>!done.has(n)&&deps[n].every(d=>done.has(d)));need(ns.length>0,"acyclic whole64 DAG");layers.push(ns);ns.forEach(n=>done.add(n));}
 need(same(layers,PD.module_plan.topological_layers),"same complete module layers");
 const scopeRecords={},guardRecords={};
 for(const[n,row]of Object.entries(scope.functions)){
  const cs=[...(oldLogical[n]||[])].sort();need(same(cs,row.callers.slice().sort())&&same(cs,[...(newLogical[n]||[])].sort())&&owners[n]===row.owner,"actual closed scope caller/owner "+n);
  if(scope.closed_reverse_callers&&!scope.roots.includes(n))need(cs.every(c=>Object.hasOwn(scope.functions,c)),"original reverse closed scope");
  scopeRecords[n]={owner:owners[n],before:hash(old.definitions[n]),after:hash(next.definitions[n]),original_identity:row.whole};
 }
 for(const[n,p]of Object.entries(scope.validation_functions)){need(same(id2(hash(old.definitions[n])),p)&&old.definitions[n]===next.definitions[n],"whole original three guards");guardRecords[n]={owner:owners[n],whole:hash(old.definitions[n])};}
 for(const n of Object.values(aliases))need(old.definitions[n]===next.definitions[n],"canonical round providers unchanged");
 const edgeChanges={};for(const n of [...new Set([...Object.keys(oldLogical),...Object.keys(newLogical)])].sort()){const b=[...(oldLogical[n]||[])].sort(),a=[...(newLogical[n]||[])].sort();if(!same(a,b))edgeChanges[n]={before_count:b.length,after_count:a.length,added:a.filter(x=>!b.includes(x)),removed:b.filter(x=>!a.includes(x))};}
 const inv={...after};for(const r of rows.slice().reverse()){inv[RUNTIME]=once(inv[RUNTIME],changes[r.name],old.definitions[r.name],"runtime inverse");inv[r.source_path]=once(inv[r.source_path],changes[r.name],old.definitions[r.name],"unit inverse");}
 need(inv[unit11].split(inserted).length===2,"unique import inverse");inv[unit11]=inv[unit11].replace(inserted,"");
 const im=JSON.parse(after[MANIFEST]);need(im.name.endsWith(suffix),"manifest suffix");im.name=im.name.slice(0,-suffix.length);for(const k of ["functions","blocks","instructions"])im.runtime[k]=old.stats[k];im.runtime.sha256=hash(inv[RUNTIME]).sha256;for(const u of im.units)u.sha256=hash(inv[SOURCE+u.path]).sha256;inv[MANIFEST]=JSON.stringify(canon(im),null,2)+"\n";
 for(const[n,b]of Object.entries(before))need(inv[n]===b,"all82 complete inverse "+n);
 const beforeCounts={functions:old.stats.functions,blocks:old.stats.blocks,instructions:old.stats.instructions,units:64,external_calls:oldExternal},afterCounts={functions:next.stats.functions,blocks:next.stats.blocks,instructions:next.stats.instructions,units:64,external_calls:newExternal};
 need(same(beforeCounts,PD.after_counts),"full measured BN population");
 const allCalls=p=>Object.values(p.callSites).reduce((s,v)=>s+v.length,0);
 const deltas={runtime_bytes:after[RUNTIME].length-before[RUNTIME].length,blocks:next.stats.blocks-old.stats.blocks,instructions:next.stats.instructions-old.stats.instructions,external_calls:newExternal-oldExternal,call_instructions:allCalls(next)-allCalls(old)};
 const typedBefore=targets.map(n=>typed(old,n)),typedAfter=targets.map(n=>typed(next,n));
 return {after,rows,importProof,manifestNameSuffix:suffix,oldRecords,records,changedUnits,owners,dependencies:deps,layers,beforeCounts,afterCounts,deltas,scopeRecords,guardRecords,beforeCallers,afterCallers,edgeChanges,all11Raw,selectedRaw,aliasRaw,typedBefore,typedAfter,checks,unsafe_integer_lexemes_processed:unsafe};
}
