function reviewAutograd3908Integration(I,R,U){
 const out={schema:"heptatorch.public.autograd3908.source-integration-review.v1",status:"RUNNING",checks:[],scope:{actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,whole_transitive_HIA_closure_reproved:false}};
 const O="tools/public_tensor_autograd_frontend_v1",P="tools/public_tensor_autograd_main3908_frontend_v1",A="tests/public_tensor_autograd_frontend_v1",T="tests/public_tensor_autograd_main3908_frontend_v1",N="tests/public_tensor_autograd_main3908_reference_v1",Q="tests/public_tensor_autograd_reference_v1";
 const id=raw=>U.identity(raw),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 function yes(ok,name,detail=null){out.checks.push({name,pass:!!ok,detail});if(!ok){out.status="FAIL_SOURCE_REVIEW";throw Object.assign(Error(name),{complete_result:out});}}
 const F=R.complete_files;
 for(const row of I.core_ready.core_files)yes(eq(id(F[row.path]),{bytes:row.bytes,sha256:row.sha256}),"complete frozen core: "+row.path);
 for(const[path,row]of Object.entries(R.complete_file_derivations)){
   let s=row.complete_parent;for(const e of row.complete_edits){yes(s.slice(e.offset,e.offset+e.before.length)===e.before,"forward coordinate "+path+" "+e.offset);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}
   yes(s===row.complete_current&&s===F[path],"whole generated source "+path);
   for(const e of [...row.complete_edits].reverse()){yes(s.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+path+" "+e.offset);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);}
   yes(s===row.complete_parent,"entire before-image recovered "+path);
 }
 const con=JSON.parse(F[P+"/contract.json"]),core=JSON.parse(F[P+"/package-contract.json"]),spec=JSON.parse(F[P+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
 yes(eq(con.source,core.source)&&eq(con.native,core.native)&&eq(con.Owner,core.Owner),"fixed source/image/Owner");
 yes(con.runtime_profile===spec.profile&&Object.keys(con.installed_package).length===11,"new profile and eleven installed files");
 for(const[name,pin]of Object.entries(con.installed_package))yes(eq(id(F[P+"/package/"+name]),pin),"complete installed source "+name);
 yes(Object.keys(spec.helper_sources).length===9,"nine helpers");
 for(const[name,h]of Object.entries(spec.helper_sources))yes(eq(id(F[P+"/package/heptatorch/"+h.path]),h.identity),"entire helper "+name);
 for(const[p,pin]of Object.entries(con.production_files))yes(eq(id(F[p]),pin),"complete production contract pin "+p);
 yes(Object.keys(con.production_files).length===40&&Object.keys(F).length===42,"complete40 source inputs plus contract and workflow");
 const ref=JSON.parse(F[N+"/source-contract.json"]),oldref=JSON.parse(I.parent_files[Q+"/source-contract.json"]);
 for(const[p,pin]of Object.entries(ref.complete_reference_files))yes(eq(id(F[p]),pin),"complete corrected reference input "+p);
 yes(eq(ref.complete_original_sources,oldref.complete_original_sources)&&eq(ref.pinned_Torch,oldref.pinned_Torch),"all fixed upstream sources and eleven Torch predicates preserved");
 yes(eq(ref.finite_population,oldref.finite_population)&&ref.allow_unverified_local===false,"entire original reference population and custody gate");
 yes(F[N+"/common.py"]===I.parent_files[Q+"/common.py"]&&F[N+"/reference.py"]===I.parent_files[Q+"/reference.py"],"whole corrected common and reference observer unchanged");
 const commonHash=id(F[N+"/common.py"]).sha256;
 for(const n of["reference.py","read.py","run.py"])yes(F[N+"/"+n].includes('"'+commonHash+'"'),"actual full common pin in corrected importer "+n);
 const oldFixture=I.parent_files[A+"/autograd-fixtures.json"],fixture=JSON.parse(F[T+"/autograd-fixtures.json"]);
 yes(F[T+"/autograd-fixtures.json"]===oldFixture&&F[N+"/fixtures.json"]===oldFixture,"full189169-byte fixture both copies unchanged");
 yes(fixture.cases.length===32&&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===408,"whole32 cases and408 actions");
 yes(fixture.cases.flatMap(c=>c.actions.filter(a=>"native_status"in a).map(a=>a.native_status)).join(",")==="5,2,5,2,2,10","all six refusal statuses unchanged");
 for(const n of["baseline-fixtures.json","original-first-fixtures.json","ownership_controls.py"])yes(F[T+"/"+n]===I.parent_files[A+"/"+n],"entire parent object "+n);
 const narrow=["baseline_observe.py","observe.py","baseline_run.py","run.py","reference_stage.py"];
 for(const n of narrow){let inverse=F[T+"/"+n].replaceAll(P,O).replaceAll(T,A).replaceAll(N,Q);yes(inverse===I.parent_files[A+"/"+n],"only namespace change; entire original logic "+n);}
 for(const n of["baseline_readback.py","readback.py"]){
   let s=F[T+"/"+n].replaceAll(P,O).replaceAll(T,A).replaceAll(N,Q)
     .replace('["profiles"]["main3908"]','["profiles"]["main3777"]')
     .replace('proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"]),\n        repository=Path(installed["package_root"]) / "heptatorch/_tensor_sources"))','proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"])))')
     .replaceAll("_MAIN3908_SOURCE_OWNED_API","_MAIN3777_SOURCE_OWNED_API");
   yes(s===I.parent_files[A+"/"+n],"full math/Owner/wire reader inverse "+n);
   yes(F[T+"/"+n].includes('c.canonical(runtime["complete_original_build_readback"]) == c.canonical(build_proof)'),"complete tuple/list canonical proof retained "+n);
 }
 yes(F[T+"/qualify.py"].replaceAll(P,O).replaceAll(T,A).replaceAll(N,Q).replaceAll("_MAIN3908_SOURCE_OWNED_API","_MAIN3777_SOURCE_OWNED_API")===I.parent_files[A+"/qualify.py"],"full numerical/bitwise/reference join inverse");
 yes(F[N+"/read.py"].replaceAll(N,Q)===I.parent_files[Q+"/read.py"]&&F[N+"/run.py"].replaceAll(N,Q)===I.parent_files[Q+"/run.py"],"two reference path-only inverses");
 const lineage=JSON.parse(F[P+"/source-derivations.json"]),parent=JSON.parse(lineage.complete_parent_source_derivations),cd=JSON.parse(F[P+"/package-derivations.json"]);
 yes(lineage.complete_parent_source_derivations===I.parent_files[O+"/source-derivations.json"],"entire original corrected3.66MB derivations text");
 yes(Object.keys(parent.complete_file_derivations).length===21&&Object.keys(lineage.current3908_integration.complete_file_rebindings).length===21,"all21 full histories retained");
 for(const[p,row]of Object.entries(parent.complete_file_derivations)){
   const next=lineage.current3908_integration.complete_file_rebindings[p];
   yes(row.complete_current===next.complete_parent&&next.complete_current===F[next.path],"each complete old-current to new-current link "+p);
   let s=row.complete_parent;for(const e of row.complete_edits){yes(s.slice(e.offset,e.offset+e.before.length)===e.before,"historical forward "+p+" "+e.offset);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}
   yes(s===row.complete_current,"historical whole current "+p);
   for(const e of [...row.complete_edits].reverse())s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);
   yes(s===row.complete_parent,"historical whole inverse "+p);
 }
 yes(eq(parent.complete_journal_composition,JSON.parse(I.parent_files[O+"/source-derivations.json"]).complete_journal_composition),"entire journal composition unchanged");
 for(const[n,b]of Object.entries(parent.complete_journal_composition.complete_runtime_branches)){
   let s=b.complete_parent;for(const e of b.complete_edits){yes(s.slice(e.offset,e.offset+e.before.length)===e.before,"journal whole forward coordinate "+n+" "+e.offset);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}yes(s===cd.complete_original_API,"journal complete parent result "+n);
 }
 const abi=JSON.parse(F[P+"/current-ABI.json"]),oldabi=JSON.parse(cd.complete_parent_ABI);
 yes(eq(abi.canonical_matmul_route,oldabi.canonical_matmul_route),"historical route kept verbatim");
 yes(eq(fixture.matmul_extension.current_error_derivation.source_route,abi.canonical_matmul_route),"fixture route keeps its historical identity");
 yes(!eq(abi.canonical_matmul_route.source,con.source)&&eq(abi.current3908_rebinding.source,con.source),"newsource rebinding separate from historical route");
 const check=F[T+"/check.py"],helper=F[T+"/source_lineage.py"];
 for(const s of['len(spec["helper_sources"]) == 9','"source_lineage.py"','historical_abi["source"]','historical_profile_raw','complete_original_lineage_and_current3908_binding=lineage_proof["admission"]'])yes(check.includes(s),"source checker exact boundary "+s);
 yes(helper.includes('and "    " + new_runtime_methods[("_load", 0)] + "\\n" == core["complete_new_autograd3908_admission_method"]'),"whole AST admission segment indentation and newline bound");
 const currentRows=Object.fromEntries(abi.complete_selected_functions.map(x=>[x.name,x]));
 let total=0;for(const row of abi.current3908_rebinding.complete_forwarder_target_inverse){
   const ms=[...currentRows[row.name].body.matchAll(/\{"function":"(main3884calls_getw_[0-9]+)"\}/g)];
   yes(eq(ms.map(m=>({offset:m.index+1,forwarder:m[1]})),row.replacements),"actual core key-coordinate shape "+row.name);total+=ms.length;
 }yes(total===326,"exact forwarded calls");
 const wfPath=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",wf=F[wfPath];
 const sourcePinMatches=[...wf.matchAll(/^          root = Path\(\'\.tensor-source\'\)\.resolve\(\)\n          pins = ([^\n]+)$/gm)];
 yes(sourcePinMatches.length===1,"exact new source pin block");
 const pins=JSON.parse(sourcePinMatches[0][1]);
 yes(Object.keys(pins).length===41,"workflow binds all41 production inputs");
 for(const[p,pin]of Object.entries(pins))yes(eq(id(F[p]),pin),"workflow whole source pin "+p);
 const count=[...wf.matchAll(/^      -(?:[^\n]*)\n/gm)].filter(m=>m.index>wf.indexOf("    steps:")).length;
 yes(count===51&&R.complete_workflow_step_correspondence.length===57,"all51 current steps and57 original beforeimages");
 for(const n of [...Array.from({length:9},(_,i)=>i+1),11,12,...Array.from({length:19},(_,i)=>i+16)]){
   const row=R.complete_workflow_step_correspondence[n-1];yes(row.complete_parent_block===row.complete_current_block,"entire original dtype/toolchain step "+n);
 }
 for(const n of[42,43,44,45,46,47,48,49]){
   const row=R.complete_workflow_step_correspondence[n-1];
   let reversed=row.complete_current_block.replaceAll(P,O).replaceAll(T,A).replaceAll(N,Q)
    .replaceAll("hia-public-tensor-autograd-main3908/","hia-public-tensor-autograd/")
    .replaceAll('hia-public-tensor-autograd-main3908"','hia-public-tensor-autograd"')
    .replaceAll("hia-public-tensor-autograd-main3908-native","hia-main3777-qualified-streamed");
   yes(reversed===row.complete_parent_block,"full parent math/reference step recovered "+n);
 }
 const match=(needle)=>wf.split(needle).length-1;
 yes(match('"--profile","main3908"')===1&&match("completed=subprocess.run(argv,cwd=workspace")===1,"single actual original public launcher");
 yes(wf.includes('--contract-sha256 311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206')&&wf.includes('--transport-contract-sha256 38771d616c955a413ba101ce25e3163942f8f0e875e33000448602e0e3d860ba'),"both exact archive contracts");
 yes(wf.includes('includes += ["runner-temp/hia-public-tensor-autograd-main3908"]')&&wf.includes('includes += ["runner-temp/hia-public-tensor-autograd-main3908-native-launcher"]'),"whole current application/reference and launcher archive");
 yes(wf.includes("timeout-minutes: 360")&&con.qualification_seconds===180&&con.cleanup_seconds===3&&ref.reference_execution.timeout_seconds===300,"unchanged process and workflow limits");
 yes(JSON.stringify(con.unchanged_native_limits)===JSON.stringify(JSON.parse(I.parent_files[O+"/contract.json"]).unchanged_native_limits),"all original native limits unchanged");
 yes(con.planned_original_builds.new_main3908_runtime_children===130&&con.planned_original_builds.new_streamed_linker_children===8&&con.planned_original_builds.whole_cold_products_compared===132,"actual3908 build interface population");
 yes(!R.actual_Python_or_native_executed&&!R.actual_Torch_executed&&!con.full_frontend_qualified&&!con.canonical_default_changed,"no runtime or default qualification transfer");
 out.status="PASS_SOURCE_INTEGRATION_AND_COMPLETE_ORIGINAL_INVERSES";
 out.check_count=out.checks.length;out.complete_production=R.complete_production_roster;
 out.finite_summary={core15_unchanged:true,fixture_complete:true,parent21_derivations_complete:true,parent57_steps_retained_as_beforeimages:true,current_steps:51,numerical_readers_original_whole_inverses:true,actual_execution:false};
 return out;
}