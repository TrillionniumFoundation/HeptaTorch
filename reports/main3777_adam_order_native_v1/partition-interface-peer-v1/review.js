function reviewAdamNativePartitionInterfaces(input,U){
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x)),dump=x=>JSON.stringify(x,null,2)+"\n",id=s=>U.identity(s);
 const need=(ok,label)=>{if(!ok)throw Error("Adam partition peer: "+label);checks.push({label,status:"PASS"});};
 const eq=(a,b,label)=>need(same(a,b),label);
 const {original_partition:old,current_partition:current,derivation:d,original_plan_raw:opr,current_plan_raw:npr}=input;
 eq(id(old),d.partition_edits[0].before_source,"fresh published f90 original whole partition");
 eq(id(current),d.partition_edits.at(-1).after_source,"whole candidate partition");
 need(d.partition_edits.length===4,"only four complete partition edits");
 let work=old;
 for(const e of d.partition_edits){
  eq(id(work),e.before_source,"full source before "+e.label);
  need(work.slice(e.at,e.at+e.before.length)===e.before&&work.split(e.before).length===2,"unique exact coordinate preimage "+e.label);
  const next=work.slice(0,e.at)+e.after+work.slice(e.at+e.before.length);
  eq(id(next),e.after_source,"full source after "+e.label);
  need(next.split(e.after).join(e.before)===work,"complete global inverse "+e.label);
  work=next;
 }
 eq(work,current,"whole forward partition result");
 for(const e of [...d.partition_edits].reverse()){
  need(work.slice(e.at,e.at+e.after.length)===e.after,"exact inverse coordinate "+e.label);
  work=work.slice(0,e.at)+e.before+work.slice(e.at+e.after.length);
 }
 eq(work,old,"whole coordinate inverse");
 const functions=raw=>Object.fromEntries([...raw.matchAll(/^def (\w+)\([^\n]*\):\n[\s\S]*?(?=^def \w+\(|^if __name__|$(?![\s\S]))/gm)].map(m=>[m[1],m[0]]));
 const od=functions(old),nd=functions(current);
 eq(Object.keys(od),["partition","main"],"two complete original functions");
 eq(Object.keys(nd),Object.keys(od),"definition population unchanged");
 eq(nd.partition,od.partition,"entire partition algorithm byte identical");
 need(od.main.replace("total_calls == 42250","total_calls == 42252").replace("external_calls == 38026","external_calls == 38028")===nd.main,"entire main changes only two exact source call counts");
 for(const text of ["len(names) <= 65","ni <= 3600 and nb <= 1000",'len(set(names) | called) <= build.LIMITS["functions"]','len(groups) + 2 <= build.LIMITS["objects"]','external_calls < 32768','_, _, summary = build.check_sources(manifest, out, build.read_file)','PLAN["manifest_raw"].encode("ascii")','imports = {key: [[value.decode("ascii") for value in part] for part in signature]','build.require(build.read_file(path) == raw','out.mkdir(parents=True, exist_ok=False)']){
  need(od.partition.includes(text)||od.main.includes(text),"original exact interface/budget "+text);
  need(nd.partition.includes(text)||nd.main.includes(text),"current exact interface/budget "+text);
 }
 eq(id(opr),d.original_plan,"fresh original whole plan");
 eq(id(npr),d.current_plan,"current whole plan");
 const op=JSON.parse(opr),np=JSON.parse(npr),forward=clone(op);
 const get=(o,p)=>p.reduce((v,k)=>v[k],o);
 for(const e of d.plan_edits){
  let q=forward;for(const k of e.path.slice(0,-1))q=q[k];
  const last=e.path.at(-1);eq(Object.hasOwn(q,last),e.before_present,"plan field presence "+e.path.join("/"));
  if(e.before_present)eq(q[last],e.before,"complete plan field preimage "+e.path.join("/"));
  q[last]=clone(e.after);
 }
 eq(JSON.stringify(forward)+"\n",npr,"all complete plan edits reproduce exact current raw");
 for(const e of [...d.plan_edits].reverse()){
  let q=forward;for(const k of e.path.slice(0,-1))q=q[k];
  const last=e.path.at(-1);eq(q[last],e.after,"complete plan field inverse "+e.path.join("/"));
  if(e.before_present)q[last]=clone(e.before);else delete q[last];
 }
 eq(JSON.stringify(forward)+"\n",opr,"complete full plan inverse");
 eq(np.complete_grouping.complete_groups,op.complete_grouping.complete_groups,"all61 core group memberships unchanged");
 eq(np.whole_original_topological_function_order,op.whole_original_topological_function_order,"entire original topological order unchanged");
 need(np.unit_roster.length===63&&np.units_planned===63&&np.total_native_defined_functions===3805,"63 source units and3805 definitions");
 const changed=[];
 for(let i=0;i<63;i++){
  if(!same(np.unit_roster[i],op.unit_roster[i]))changed.push(i);
  else eq(np.unit_roster[i],op.unit_roster[i],"whole unchanged unit ABI/cost/identity "+i);
 }
 eq(changed,[39],"only zero-based group38 at whole-roster index39 changes");
 const a=op.unit_roster[39],b=np.unit_roster[39];
 eq(a.name,"main_saved6_3777_v1_38","exact changed module name");
 for(const key of ["name","path","functions","signatures","blocks","exports","imports","complete_defined_function_order"])eq(b[key],a[key],"changed unit retains original "+key);
 need(b.instructions===a.instructions+2&&b.source.bytes===a.source.bytes+168,"two complete Adam replacements add exact2 calls and168 bytes");
 eq(np.unit_roster.at(-1).source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"whole unchanged21-import Owner");
 need(Object.keys(np.unit_roster.at(-1).imports).length===21,"all21 Owner imports retained");
 eq(np.unchanged_original_builder_limits,op.unchanged_original_builder_limits,"all original native source limits unchanged");
 eq(np.unchanged_original_packing_limits,op.unchanged_original_packing_limits,"all original packing limits unchanged");
 need(np.source.bytes===12195074&&np.source.sha256==="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53","exact separate Adam source");
 need(np.total_call_sites===42252&&np.predicted_external_call_sites===38028&&np.source_call_prediction.original_global_prediction_accepted===false,"new source call totals preserve old strict-global refusal");
 const sorted=x=>Array.isArray(x)?x.map(sorted):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x);
 const sortedManifest=dump(sorted(np.manifest));
 eq(sortedManifest,np.manifest_raw,"exact original Python sort_keys serialization");
 eq(id(sortedManifest),np.manifest_identity,"current complete sorted manifest identity");
 const literal=dump(np.manifest);
 eq(id(literal),np.successor_source_derivation.literal_manifest,"full original-order literal manifest reconstructs exact independent pinned bytes");
 need(literal!==np.manifest_raw&&same(JSON.parse(literal),JSON.parse(np.manifest_raw))===false,"literal key insertion differs from sorted serialization");
 eq(sorted(JSON.parse(literal)),sorted(JSON.parse(np.manifest_raw)),"whole manifest values identical under sorted object representation");
 need(np.successor_source_derivation.manifest_byte_equality_claimed===false&&np.successor_source_derivation.literal_manifest_value_equal===true,"no false manifest byte equality statement");
 eq(np.native_linker_requirement.qualification,"HOLD","plan does not transfer native qualification");
 eq(np.native_linker_requirement.actual_binary_identity,null,"plan does not predeclare native binary");
 need(np.native_linker_requirement.actual_full_native_receipt_required===true,"actual fresh receipt remains mandatory");
 need(np.compiler_executed===false&&np.linker_executed===false&&np.native_executed===false&&np.Torch_executed===false,"only source metadata is claimed");
 return {schema:"heptatorch.main3777-adam-order.partition-finite-interface-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",
  complete_input_identities:{original_partition:id(old),current_partition:id(current),original_plan:id(opr),current_plan:id(npr)},
  check_count:checks.length,checks,complete_original_partition_body:od.partition,complete_current_partition_body:nd.partition,
  complete_four_source_edits:d.partition_edits,changed_whole_unit_indices:changed,changed_core_group:38,
  complete_literal_manifest_identity:id(literal),complete_native_manifest_identity:id(sortedManifest),
  manifest_values_equal:true,manifest_bytes_equal:false,
  original_algorithm_and_limits_unchanged:true,original_global_prediction_accepted:false,
  Python_executed:false,whole_HIA_loaded:false,planner_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
