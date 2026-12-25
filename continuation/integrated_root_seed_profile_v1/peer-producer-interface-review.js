const FIXED={
  "input": {
    "path": "continuation/integrated_root_seed_profile_v1/input.json",
    "blob_sha": "e76afc035407fe730a994985db8dc502dd8d6b36",
    "bytes": 141269,
    "sha256": "eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"
  },
  "predecessor_input": {
    "path": "continuation/integrated_operator_profile_v1/input.json",
    "blob_sha": "5e1beee71763ffb3bd3aa7e3986cdbc238b54464",
    "bytes": 136247,
    "sha256": "23c9d122130c6f9453c64c5c043c4963b2146b54fc13849cc7b6fc912280aca6"
  },
  "derivation": {
    "path": "continuation/integrated_root_seed_profile_v1/complete-production-derivation.json",
    "blob_sha": "2144179e41e9b7ed50daf031dd8ef045be077dc0",
    "bytes": 470207,
    "sha256": "9bbca0337b10505bdbe044fc5259c22f88e6c6d5ea10739cb368fe258651e1f3"
  }
};
async function reviewIntegratedRootSeedProducer(IO,H){
 let checks=0;const complete=[],physical=new Map(),logical=new Map(),bodies={};
 function need(ok,label){checks++;if(!ok)throw Error(label);}
 function canon(x){return Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;}
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const three=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
 async function whole(p){
  need(p.bytes<=1048576,"complete immutable source limited to one MiB");
  const raw=await IO.read(p);need(same(H.identity(raw),three(p)),"complete immutable identity "+p.path);
  bodies[p.path]=raw;const key=p.path+":"+p.blob_sha;
  if(!logical.has(key)){logical.set(key,p);complete.push(p);}
  if(!physical.has(p.blob_sha))physical.set(p.blob_sha,p);
  return raw;
 }
 function parts(raw){
  const rows=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*/gm)],definitions={};
  for(let i=0;i<rows.length;i++){need(!(rows[i][1] in definitions),"unique top-level definition");definitions[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);}
  return {prefix:raw.slice(0,rows[0].index),definitions};
 }
 function count(raw,needle){need(typeof needle==="string"&&needle.length>0,"nonempty complete literal");let n=0,p=0;while((p=raw.indexOf(needle,p))>=0){n++;p+=needle.length;}return n;}
 function between(raw,a,b){const i=raw.indexOf(a),j=raw.indexOf(b,i);need(i>=0&&j>=i,"complete block delimiters");return raw.slice(i,j);}
 const N=JSON.parse(await whole(FIXED.input)),O=JSON.parse(await whole(FIXED.predecessor_input)),D=JSON.parse(await whole(FIXED.derivation));
 for(const p of N.files)await whole(p);
 need(N.file_count===118&&N.python_count===48&&N.full_file_bytes===24697305,"new exact runtime census");
 need(O.file_count===111&&O.python_count===46&&O.full_file_bytes===23144485,"old exact runtime census");
 need(N.files.length===N.file_count&&N.files.filter(p=>p.path.endsWith(".py")).length===N.python_count&&N.files.reduce((n,p)=>n+p.bytes,0)===N.full_file_bytes,"actual full dependency census");
 need(same(N.files.map(p=>p.path),[...new Set(N.files.map(p=>p.path))].sort()),"sorted complete dependency domain");
 const nm=new Map(N.files.map(p=>[p.path,p])),om=new Map(O.files.map(p=>[p.path,p]));
 for(const p of O.files)need(nm.has(p.path)&&same(nm.get(p.path),p),"all original111 identities retained");
 const added=N.files.filter(p=>!om.has(p.path));need(added.length===7,"seven explicit additional files");
 const newBuild=bodies[N.programs.build.path],oldBuild=bodies[O.programs.build.path],newControls=bodies[N.programs.source_controls.path],oldControls=bodies[O.programs.source_controls.path];
 need(!!newBuild&&!!oldBuild&&!!newControls&&!!oldControls,"both complete producer and SOURCE control versions");
 const current=parts(newBuild),prior=parts(oldBuild),cc=parts(newControls),oc=parts(oldControls);
 const changed=Object.keys(prior.definitions).filter(k=>prior.definitions[k]!==current.definitions[k]);
 const extra=Object.keys(current.definitions).filter(k=>!(k in prior.definitions));
 need(same(changed,["bind_inputs","apply_integrated"])&&same(extra,["integrated_parent","root_seed_contract"]),"only exact new producer helper and two function changes");
 const preserved=Object.keys(prior.definitions).filter(k=>prior.definitions[k]===current.definitions[k]);
 need(preserved.length===46&&preserved.includes("Custody"),"45 complete original functions and Custody class unchanged");
 for(const k of Object.keys(prior.definitions))need(current.definitions[k]&&current.definitions[k].split("\n")[0]===prior.definitions[k].split("\n")[0],"every original top-level signature unchanged");
 need(oc.definitions.module===cc.definitions.module,"original SOURCE module loader unchanged");
 need(oc.definitions.verify_source.split("\n")[0]===cc.definitions.verify_source.split("\n")[0],"original nine-argument SOURCE interface retained");
 const literalProof=[];
 need(D.program_routes.length===2,"two complete program routes");
 for(const route of D.program_routes){
  need(same(route.before,route.role==="producer"?O.programs.build:O.programs.source_controls)&&same(route.after,route.role==="producer"?N.programs.build:N.programs.source_controls),"full program route identities");
  let raw=bodies[route.before.path];const before=raw;
  for(const e of route.edits){need(e.count===1&&count(raw,e.before)===1,"one complete forward literal");raw=raw.replace(e.before,e.after);}
  need(raw===bodies[route.after.path],"complete program forward");
  for(const e of [...route.edits].reverse()){need(count(raw,e.after)===1,"one complete inverse literal");raw=raw.replace(e.after,e.before);}
  need(raw===before,"complete program inverse");
  const beforeDefs=route.role==="producer"?prior.definitions:oc.definitions,afterDefs=route.role==="producer"?current.definitions:cc.definitions;
  for(const name of route.protected_functions)need(beforeDefs[name]===afterDefs[name],"complete declared protected function");
  literalProof.push({role:route.role,literals:route.edits.length,whole_forward:true,whole_inverse:true});
 }
 need(same(literalProof.map(x=>x.literals),[11,6]),"exact11 and6 program literal derivations");
 need(same(D.input_route.complete_before,O)&&same(D.input_route.complete_after,N)&&same(D.input_route.before,FIXED.predecessor_input)&&same(D.input_route.after,FIXED.input),"complete input before/after and identities");
 const constants={};for(const key of ["EXPECTED_RUNTIME","QUALIFICATION","INTEGRATED_FIXED","INTEGRATED_CONTROLS","INTEGRATED_SCOPE","ROOT_SEED_FIXED","ROOT_SEED_SCOPE"]){
  const match=current.prefix.match(new RegExp("^"+key+" = json\\.loads\\(r'''([^]*?)'''\\)","m"));need(!!match,"whole current fixed constant");constants[key]=JSON.parse(match[1]);
 }
 const R=JSON.parse(bodies[constants.ROOT_SEED_FIXED.source_binding.path]),F=JSON.parse(bodies[constants.ROOT_SEED_FIXED.root_seed_binding.path]),S=JSON.parse(bodies[constants.INTEGRATED_FIXED.source_composition.path]);
 const currentProfile=current.prefix.match(/^PROFILE = "([^"]+)"/m)[1];
 const E=JSON.parse(JSON.stringify(O));
 Object.assign(E,{schema:"heptatorch.integrated-root-seed-profile.input.v1",profile:currentProfile,after_runtime:constants.EXPECTED_RUNTIME,after_counts:{functions:4230,blocks:43460,instructions:199786},source71:R.source71_after,client14:R.client14_after,qualification:constants.QUALIFICATION,integrated_scope:constants.INTEGRATED_SCOPE,root_seed_fixed:constants.ROOT_SEED_FIXED,root_seed_scope:constants.ROOT_SEED_SCOPE,programs:{build:N.programs.build,source_controls:constants.INTEGRATED_CONTROLS}});
 const oldBehavior="Private F64 leaf-buffer merges allocate a fresh unpublished sum; existing public gradient accumulation is unchanged. Original28/46 actual regression is required.";
 const newBehavior="Private F64 merges use the original owned-aware sum; explicit or implicit root-seed storage remains excluded from in-place reuse. Existing public gradient accumulation is unchanged. Original28/46 actual regression is required.";
 need(E.behavior_changes.filter(x=>x===oldBehavior).length===1,"one complete old behavior description");
 E.behavior_changes=E.behavior_changes.map(x=>x===oldBehavior?newBehavior:x);
 E.source_contract="complete historical integrated71/14 with two explicit root-seed function replacements and full inverses; original I64 and final14 bytes retained; no inherited numerical qualification";
 Object.assign(E.known_unresolved_semantics,{historical_outofplace_leaf_candidate_is_only_a_preimage:true,root_seed_ownership_requires_new_original28_46_observation:true,current_source_relative_to775_changes_two_I64_functions_and_unique:true});
 const required=new Map();for(const p of [...O.files,...Object.values(constants.ROOT_SEED_FIXED),...Object.values(E.programs)]){need(!required.has(p.path)||same(required.get(p.path),p),"no new closure path conflict");required.set(p.path,p);}
 E.files=[...required.keys()].sort().map(k=>required.get(k));E.file_count=E.files.length;E.python_count=E.files.filter(p=>p.path.endsWith(".py")).length;E.full_file_bytes=E.files.reduce((n,p)=>n+p.bytes,0);
 need(same(E,N),"complete new input independently reconstructed");
 const changedKeys=[...new Set([...Object.keys(O),...Object.keys(N)])].filter(k=>!same(O[k],N[k])).sort();
 need(same(changedKeys,D.input_route.changed_top_level_fields),"complete changed input field census");
 for(const k of D.input_route.preserved_top_level_fields)need(same(O[k],N[k]),"declared unchanged input field");
 need(same(N.retained_files,O.retained_files)&&N.retained_files.length===68&&N.retained_commit===O.retained_commit&&N.retained_tree===O.retained_tree,"all68 retained descriptors and checkout binding");
 need(same(N.limits,O.limits)&&Object.keys(N.limits).length===14&&same(N.budgets,O.budgets),"all14 original limits and all original deadlines");
 need(same(N.unchanged_objects,O.unchanged_objects)&&Object.keys(N.unchanged_objects).length===44,"all44 original-object expectations");
 need(same(N.client14,O.client14)&&Object.keys(N.client14).length===14,"all14 clients remain fixed");
 need(R.schema==="heptatorch.integrated-root-seed.complete-source-composition.v1"&&R.source_only===true&&R.profile===constants.ROOT_SEED_SCOPE.source_composition_profile,"source-only fixed authority schema/profile");
 need(same(R.predecessor_integrated,O.after_runtime)&&same(R.common_parent,S.parent_runtime)&&same(R.after_runtime,N.after_runtime)&&same(R.after_counts,N.after_counts),"actual predecessor/current runtime shapes");
 need(same(R.source_bindings.integrated_composition,constants.INTEGRATED_FIXED.source_composition)&&same(R.source_bindings.root_seed_source,constants.ROOT_SEED_FIXED.root_seed_binding)&&same(three(R.predecessor_root_seed),F.candidate_runtime),"explicit historical and current source authorities");
 need(same(R.source71_before,O.source71)&&same(R.client14_before,O.client14)&&same(R.client14_after,O.client14)&&same(F.source71_before,O.parent_source71),"complete source and client projection domains");
 need(same(R.complete_original_i64_routes,S.hia_routes.slice(0,2))&&same(R.changed_functions.map(x=>x.name),["f64dag_buffer_unique_v1","f64dag_leaf_buffer_v1"])&&R.changed_functions.every(x=>x.unit==="scan3920v1_18"),"complete route schema and disjoint domains");
 const [unique,leaf]=R.changed_functions;
 for(const k of ["before","after","before_body","after_body"])need(same(unique[k],F.function_change[k]),"complete unique route fields");
 need(same(leaf.before,S.hia_routes[2].after)&&same(leaf.after,S.hia_routes[2].before),"leaf exact old-integrated path aliases");
 for(const k of ["before","after"])need(leaf[k+"_body"]===F.complete_outofplace_preimage.restored_leaf[k+"_body"]&&same(three(leaf[k]),three(F.complete_outofplace_preimage.restored_leaf[k])),"leaf root-seed alias uses full3ID/body");
 for(const route of R.changed_functions){need(route.before_body!==route.after_body&&route.before_body.split("\n")[0]===route.after_body.split("\n")[0],"nonidentical complete route with unchanged header");for(const k of ["before","after"])need(same(H.identity(route[k+"_body"]),three(route[k])),"complete embedded function identity");}
 need(same(R.unit18.published_after,constants.ROOT_SEED_FIXED.unit18)&&same(R.manifest.published_after,constants.ROOT_SEED_FIXED.manifest)&&same(R.manifest.before,S.manifest.after)&&same(R.manifest.complete_before,S.manifest.complete_after),"whole carrier identity/path domains");
 need(same(R.original_objects,N.unchanged_objects)&&same(R.builder_limits,N.limits)&&same(R.original_phase_and_output_budgets,N.budgets)&&R.external_calls.total===22463,"consumed source metadata matches original build contract");
 const sourceChanged=Object.keys(R.source71_after).filter(k=>!same(R.source71_after[k],O.source71[k])).sort();
 need(same(Object.keys(R.source71_after).sort(),Object.keys(O.source71).sort())&&Object.keys(R.source71_after).length===71&&same(sourceChanged,["tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_18.hepta"]),"complete71 source identities with only3 successors");
 const manifestRaw=bodies[constants.ROOT_SEED_FIXED.manifest.path],manifest=JSON.parse(JSON.stringify(R.manifest.complete_before));
 manifest.name+="-f64-root-seed-ownership-v1";Object.assign(manifest.runtime,N.after_counts,{sha256:N.after_runtime.sha256});
 for(const row of manifest.units)if(row.name==="scan3920v1_18")row.sha256=constants.ROOT_SEED_FIXED.unit18.sha256;
 need(JSON.stringify(canon(manifest),null,2)+"\n"===manifestRaw&&same(manifest,R.manifest.complete_after)&&manifest.units.length===53,"complete producer manifest encode and source-carrier equality");
 need(Object.values(R.qualification).every(x=>x===false)&&D.actual_CPython===false&&D.actual_HIA===false&&D.actual_Torch===false&&D.actual_native_numeric_qualification===false,"source evidence and author derivation have no execution qualification");
 const counterBefore=between(oldControls,"    historical = []","    control_pin ="),counterAfter=between(newControls,"    historical = []","    control_pin =");
 const populationBefore=between(oldControls,"    control_pin =","    actual_functions ="),populationAfter=between(newControls,"    control_pin =","    actual_functions =");
 need(counterBefore===counterAfter,"complete original five rejection observations unchanged");
 need(populationBefore===populationAfter,"complete original power437/9/8/8 and Heaviside19 call/assertion block unchanged");
 need(newControls.includes('power.verify_source(A, parent_input, bodies, source, client,')&&newControls.includes('heaviside.run(A, importer, before_client, client, repository)'),"actual current source/client feed original functional SOURCE");
 need(newControls.includes('baseline = dict(historical_source)')&&newControls.includes('runtime = historical_source[A.RUNTIME]')&&newControls.includes('delta["hia_routes"][:2] + successor["changed_functions"]'),"historical inverse and four actual current full bindings are separated");
 need(current.definitions.integrated_parent.includes('repository / pin["path"]')&&current.definitions.bind_inputs.includes('predecessor.bind_inputs(')&&current.definitions.bind_inputs.includes('old_pin["sha256"], custody, original["profile"]'),'original producer binds its own actual file/input/profile');
 need(current.definitions.apply_integrated.includes('repository, original, bodies, parent_source, parent_client)')&&current.definitions.apply_integrated.includes('alternate = replace_whole(parent_source[RUNTIME], unique_before, unique_after,'),"original apply precedes explicit successor and alternate only replaces unique");
 const protectedNames=["commands","source_value","read_source","materialize","run_process","stopped","observed_terminal","verify_cold","compare_builds","read_profile","build_profile","main"];
 const signatures={};for(const name of protectedNames){need(prior.definitions[name]===current.definitions[name],"whole protected production lifecycle");signatures[name]=current.definitions[name].split("\n")[0];}
 need(current.definitions.bind_inputs.split("\n")[0]===prior.definitions.bind_inputs.split("\n")[0]&&current.definitions.apply_integrated.split("\n")[0]===prior.definitions.apply_integrated.split("\n")[0],"changed functions retain their original API");
 const functionFacts=Object.keys(prior.definitions).map(name=>({name,unchanged:prior.definitions[name]===current.definitions[name],before:H.identity(prior.definitions[name]),after:H.identity(current.definitions[name])}));
 const shape=map=>Object.values(map).reduce((a,p)=>{const k=Object.keys(p).sort().join(",");a[k]=(a[k]||0)+1;return a;},{});
 const physicalList=[...physical.values()];
 return {
  schema:"heptatorch.integrated-root-seed-producer-interface-peer.v1",
  status:"PASS_FINITE_STATIC_PRODUCER_INTERFACE_REVIEW_ONLY",
  reviewer_role:{independent_successor_producer_review:true,reviewer_authored_consumed_SOURCE_composition:true,source_composition_independence_not_claimed:true,earlier_SOURCE_authority:constants.ROOT_SEED_FIXED.source_binding,independent_source_peer_is_separate:true},
  scope:"Whole successor producer/input/SOURCE-control interfaces, source projection domains, complete literal inverses and unchanged production lifecycle. No new source-semantic or runtime qualification.",
  reviewed:FIXED,programs:N.programs,original_programs:O.programs,
  checks,complete_logical_inputs:complete,complete_logical_input_count:complete.length,complete_logical_input_bytes:complete.reduce((n,p)=>n+p.bytes,0),complete_unique_blob_count:physicalList.length,complete_unique_blob_bytes:physicalList.reduce((n,p)=>n+p.bytes,0),
  runtime_closure:{original111_all_preserved:true,original_python:46,original_bytes:23144485,current_files:118,current_python:48,current_bytes:24697305,added_files:added,all118_dependency_bytes_read:true,retained68_descriptors_exact:true,retained68_bodies_not_reread_in_this_peer:true},
  complete_program_derivations:literalProof,complete_input_derivation:{all_value_equal:true,changed_top_level_fields:changedKeys,manifest_complete_encode_equal:true},
  producer_definitions:{before:48,after:50,changed,added:extra,unchanged_functions:45,unchanged_Custody_class:true,complete_original_definition_facts:functionFacts},
  API:signatures,current_profile:currentProfile,source_schema:D.api.source_schema,read_schema:D.api.read_schema,build_schema:D.api.build_schema,
  source_domains:{original_parent775_shapes:shape(O.parent_source71),historical_a2bc_shapes:shape(O.source71),current86_shapes:shape(N.source71),source71_changed_paths:sourceChanged,client14_complete_descriptors_unchanged:true,historical_projection_for_original_inverse:true,current_source_for_original_power_and_heaviside:true,no_same_body_replacement:true,leaf_aliases_bound_by_full3ID_and_body:true},
  SOURCE_populations:D.complete_SOURCE_preservation,
  preserved_counterexample_block:H.identity(counterBefore),preserved_original_functional_block:H.identity(populationBefore),
  retained:{commit:N.retained_commit,tree:N.retained_tree,count:68,unchanged:true},
  build_contract:{source_files:71,client_files:14,units:53,objects:44,original_limits:N.limits,original_budgets:N.budgets,original108_stops_114_instances_57_products_22463_relocations:true,original_post_build_full_read_preserved:true},
  qualification:{actual_CPython:false,actual_HIA_compilation:false,actual_Torch:false,actual_native:false,new_numeric_qualification:false,prior_SOURCE_author_work_not_counted_as_independent:true},
  boundaries:["No current producer code was executed under CPython; this is a full-byte and static data-shape/interface review.","No producer installer, native adapter, outer controller, or Actions workflow beyond these fixed three execution/input files is reviewed.","The prior SOURCE composition was authored by this reviewer; its separate independent source peer remains the authority for independent source-composition review.","All118 declared current dependency files were read in full. The68 retained descriptors are equal, but their whole files were not reread here.","No Actions logs/artifacts were accessed, no refs were written, and no protocol, numeric, or memory test population was added."]
 };
}
return reviewIntegratedRootSeedProducer;
