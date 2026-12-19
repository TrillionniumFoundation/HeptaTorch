function reviewFinal3777MatrixInterfaces(input, identity) {
  const checks=[], derivations=[], clauses=[], metadataOnly=[], coveredFiles=[];
  const need=(ok,label,detail=null)=>{if(!ok){const e=new Error(label);e.checks_completed=checks.length;e.detail=detail;throw e;}checks.push(label);};
  const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);
  const eq=(a,b,l)=>need(canon(a)===canon(b),l);
  const pin=(raw,w,l)=>eq(identity(raw),{bytes:w.bytes,sha256:w.sha256},l);
  const roster=JSON.parse(input.roster_raw),wi=JSON.parse(input.workflow_input_raw),files=input.complete_selected_files;
  pin(input.roster_raw,{bytes:22045,sha256:"c8d57eb4e5e017173201682843aac6c5777c8720c7d315a086493c169e6d0a90"},"frozen88 roster");
  pin(input.workflow_input_raw,{bytes:1056775,sha256:"81628e05411b953cb73b7654b6ad8b4661c8d48e970a3c59f66c57aa07b9c6bc"},"whole final workflow assembly inputs");
  const byPath=new Map(roster.files.map(r=>[r.path,r]));
  need(roster.files.length===88&&byPath.size===88,"exact88 unique production paths");
  for(const [path,raw]of Object.entries(files)){need(byPath.has(path),"selected full file belongs to fixed88 "+path);pin(raw,byPath.get(path),"whole production source "+path);coveredFiles.push({path,identity:identity(raw)});}
  need(coveredFiles.length===82,"exact limited82 full file coverage; six large data paths are metadata only");
  for(const r of roster.files.filter(r=>!(r.path in files))){need(/\/(source-binding|source-contract|legacy-protocol-evidence|created-leaf-protocol-evidence)\.json$/.test(r.path),"only declared large fixed data excluded from repeat read "+r.path);metadataOnly.push(r);}
  const source={bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"};
  const owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
  const image={bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"};
  const wfpath=".github/workflows/hia-main3777-three-application-matrix.yml",wf=files[wfpath],g=wi.gate;
  const gOld=JSON.parse(g.complete_original_contract),gNew=JSON.parse(g.complete_current_contract);
  eq(g.complete_contract_field_edits,[{path:["namespace"],before:"tools/current_runtime/main3777_streamed_linker_native_v1",after:"tools/current_runtime/main3777_matrix_native_v1"},{path:["workflow_path"],before:".github/workflows/hia-main3777-qualified-streamed-linker-native.yml",after:wfpath}],"only native namespace and workflow contract fields change");
  let forward=JSON.parse(g.complete_original_contract),reverse=JSON.parse(g.complete_current_contract);
  for(const e of g.complete_contract_field_edits){eq(forward[e.path[0]],e.before,"native contract before "+e.path[0]);forward[e.path[0]]=e.after;eq(reverse[e.path[0]],e.after,"native contract inverse before "+e.path[0]);reverse[e.path[0]]=e.before;}
  eq(forward,gNew,"whole native contract forward");eq(reverse,gOld,"whole native contract inverse");
  for(const [name,raw]of Object.entries(g.complete_original_local_files)){
    const path=g.namespace+"/"+name;need(files[path]===raw&&g.complete_files[path]===raw,"all13 native controller bytes preserved "+name);
  }
  need(Object.keys(g.complete_original_local_files).length===13,"all13 native modules unchanged");
  eq(gNew.candidate,source,"native exact3777 source");need(gNew.functions===3777&&gNew.units===63&&gNew.cold_builds===2,"native63/census");
  const act=wi.complete_runtime_activation;
  eq(act.source,source,"actual qualification source");eq(act.Owner,owner,"actual qualification Owner");eq(act.native,image,"actual qualification image");
  eq(act.actual_gate,{run_id:50461919395,job_id:155703222548,head_sha:"060b3dfc11da2e080508d7a435a65191207e0097",attempt:1},"actual exact official run tuple");
  eq(act.actual_counts,{whole_reports:81,strict_transport_checks:1730,semantic_checks:172609,independent_runtime_colds:2,runtime_objects:126,runtime_children:128,separately_recorded_fresh_linker_children:8,whole_paired_products:130},"complete prior qualification counts");
  need(act.application_qualification_transferred===false&&act.new_application_executed===false&&act.new_Torch_executed===false&&act.new_application_run===null,"prior build is not new application execution");
  pin(input.actual_activation_raw,act.complete_actual_activation_map,"complete independent actual activation input mapping");
  const amap=JSON.parse(input.actual_activation_raw);
  const sourceClaims=[];
  function has(path,needle,label){const raw=files[path];need(typeof raw==="string"&&raw.includes(needle),label);const at=raw.indexOf(needle);clauses.push({path,label,at,complete_clause:needle});}
  function inverse(path,chain){
    let raw=files[path];const current=raw;
    for(let i=chain.edits.length-1;i>=0;--i){const e=chain.edits[i];pin(raw,e.current,path+" inverse input "+i);need(e.after&&e.before&&e.after!==e.before,path+" nonempty edit "+i);
      const positions=[];let j=0;while((j=raw.indexOf(e.after,j))>=0){positions.push(j);j+=e.after.length;}
      eq(positions,e.target_offsets,path+" all inverse target offsets "+i);need(positions.length===e.count,path+" inverse occurrence count "+i);
      const global=raw.split(e.after).join(e.before);let coordinate=raw;
      for(const at of [...e.target_offsets].reverse()){need(coordinate.slice(at,at+e.after.length)===e.after,path+" inverse exact coordinate "+i+":"+at);coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}
      need(global===coordinate,path+" inverse methods equal "+i);pin(global,e.original,path+" original intermediate "+i);raw=global;
    }
    pin(raw,chain.parent.identity,path+" original whole parent");
    const original=raw;
    for(let i=0;i<chain.edits.length;++i){const e=chain.edits[i],positions=[];let j=0;while((j=raw.indexOf(e.before,j))>=0){positions.push(j);j+=e.before.length;}
      eq(positions,e.source_offsets,path+" exact complete forward source coordinates "+i);need(positions.length===e.count,path+" forward count "+i);
      raw=raw.split(e.before).join(e.after);pin(raw,e.current,path+" whole forward "+i);
    }
    need(raw===current,path+" exact current whole forward replay");derivations.push({path,parent:chain.parent,current:identity(current),edits:chain.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});return original;
  }
  const originalScopes=[];
  for(const a of wi.applications){
    const ns=a.namespace,c=JSON.parse(a.contract_raw),h=c.historical_application,prov=JSON.parse(files[ns+"/source-provenance.json"]);
    need(files[ns+"/contract.json"]===a.contract_raw,"same final complete application contract "+ns);
    const oldRaw=input.complete_historical_files[h.namespace+"/contract.json"],old=JSON.parse(oldRaw),oldCheck=input.complete_historical_files[h.namespace+"/check.py"];
    pin(oldRaw,h.contract,ns+" actual fixed historical contract");pin(oldCheck,h.check,ns+" actual original full checker");
    need(prov.complete_original_contract===oldRaw,ns+" whole historical contract in provenance exact");
    eq(c.source,source,ns+" runtime source");eq(c.required_Owner,owner,ns+" actual Owner");eq(c.required_runtime_identity,image,ns+" qualified runtime required");
    eq(c.current3777_actual_gate_qualification,act,ns+" complete shared actual activation");
    need(c.application_execution_enabled===true&&c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.qualification==="HOLD",ns+" future exact application still HOLD");
    eq(c.planned_population,old.planned_population,ns+" complete original population unchanged");
    if(old.budgets)eq(c.budgets,old.budgets,ns+" complete original application budgets");if(old.supervision_seconds)eq(c.supervision_seconds,old.supervision_seconds,ns+" whole original supervision budgets");
    need(c.native_gate.compiler_linker_children===128&&c.native_gate.separately_recorded_fresh_linker_children===8&&c.native_gate.units===63&&c.native_gate.same_workspace_only===true,ns+" 128runtime plus8 tool children and same workspace");
    pin(g.complete_current_contract,c.native_gate.contract,ns+" whole new native contract pinned");
    const localKeys=Object.keys(c.local_inputs).sort(),rows=roster.files.filter(r=>r.path.startsWith(ns+"/"));
    eq(rows.map(r=>r.path.slice(ns.length+1)).sort(),[...localKeys,"contract.json"].sort(),ns+" exact local namespace");
    for(const name of localKeys)eq({bytes:byPath.get(ns+"/"+name).bytes,sha256:byPath.get(ns+"/"+name).sha256},c.local_inputs[name],ns+" full local pin "+name);
    for(const [name,pinValue]of Object.entries(old.local_inputs))eq(c.historical_inputs[h.namespace+"/"+name],pinValue,ns+" full original local source materialized "+name);
    eq(c.historical_inputs[h.namespace+"/contract.json"],h.contract,ns+" original contract materialized");
    for(const group of ["original_stage_inputs","producer_inputs"])for(const [path,pv]of Object.entries(old[group]||{}))eq(c.historical_inputs[path],pv,ns+" original dependent source copied "+path);
    const cats=["complete_file_derivations","complete_unchanged_files","complete_authored_files"],seen=new Set();
    for(const k of cats)for(const name of Object.keys(prov[k])){need(!seen.has(name),ns+" unique source category "+name);seen.add(name);}
    eq([...seen].sort(),localKeys.filter(x=>x!=="source-provenance.json").sort(),ns+" source origin complete population");
    for(const [name,parent]of Object.entries(prov.complete_unchanged_files))eq(c.local_inputs[name],parent.identity,ns+" whole original unchanged identity "+name);
    for(const name of ["run.py","qualify.py","native.py","replay.py",...(c.profile_name==="original94"?["adapt.py","stage.py"]:[])]){
      if(!(name in prov.complete_file_derivations))continue;
      const ch=prov.complete_file_derivations[name];
      const parentRaw=inverse(ns+"/"+name,ch);const parentLocal=ch.parent.path.startsWith(h.namespace+"/")?ch.parent.path.slice(h.namespace.length+1):null;
      if(parentLocal)eq(ch.parent.identity,old.local_inputs[parentLocal],ns+" runtime derivation original contract anchor "+name);
      if(name==="qualify.py"&&c.profile_name==="original94")need(parentRaw===input.complete_historical_qualifier,ns+" complete Original94 original qualifier independently read");
    }
    const checker=files[ns+"/check.py"];
    need(checker===input.complete_sourcecheck_template.replace("@@COMMON_SHA@@",c.local_inputs["common.py"].sha256),ns+" entire common-parametrized checker unchanged");
    has(ns+"/check.py",'        result = module.main()\n        G.need(result in (None, 0), "original checker normal success return")\n    finally:\n        sys.argv = old_argv',ns+" original actual main and guaranteed argv restoration");
    has(ns+"/check.py",'module.main.__code__ is codes["main"]',ns+" actual original checker CodeType");
    has(ns+"/check.py",'and {p.name for p in old_here.iterdir()} == set(old_contract["local_inputs"]) | {"contract.json"}',ns+" no extra historical namespace files");
    has(ns+"/check.py",'code = textwrap.dedent(raw.decode("utf-8")) if name == "historical-reference-block.py" else raw',ns+" only original historical fragment dedented");
    has(ns+"/cold_binding.py",'[row["phase"] for row in phases] in\n           (list(controller.NORMAL), list(controller.NORMAL) + ["custody"])',ns+" exact seven phases plus optional custody");
    has(ns+"/cold_binding.py",'registry["complete_workflow"] == dict(identity=C.identity(workflow_raw), file=workflow_fact)',ns+" actual workflow physical custody");
    has(ns+"/cold_binding.py",'fact == recorded',ns+" all original same-workspace physical inputs");
    has(ns+"/cold_binding.py",'original["native"] == value["required_runtime_identity"]',ns+" no substituted runtime");
    has(ns+"/cold_binding.py",'original["application_compiler_linker_children"] == 128',ns+" all128 runtime children");
    has(ns+"/cold_binding.py",'original["separately_recorded_fresh_linker_children"] == 8',ns+" fresh tool children separate");
    has(ns+"/cold_binding.py",'for relative in ("source/units/owners.hepta", "native/owners.hepta")',ns+" actual Owner source on both partitions and images");
    has(ns+"/cold_binding.py",'application_source_custody=reads.unchanged()',ns+" all application source reread");
    originalScopes.push({profile:c.profile_name,historical:h,population:c.planned_population,source,Owner:owner,required_image:image,application_qualification:"HOLD"});
  }
  const n94="tests/main3777_original94_v1";

  const fixedPhases=["prepare-source","observer-source","UInt64-factory-control","native94","pure94","strict-source","strict92"];
  for(const phase of fixedPhases)has(n94+"/run.py",'stage("'+phase+'"',n94+" original phase "+phase);
  has(n94+"/qualify.py",'BUDGETS=(600,600,600,5400,10800,1800,5400)',"original94 whole phase budgets");
  has(n94+"/qualify.py",'PHASES=("prepare-source","observer-source","UInt64-factory-control","native94","pure94","strict-source","strict92")',"original94 phase ordering");
  has(n94+"/run.py",'s["native_Torch_tensor_field_comparisons"]==3668',"original94 all14field comparisons");
  has(n94+"/qualify.py",'strict["all11_original_predicates"] is True',"original94 all original11 predicates");
  has(n94+"/qualify.py",'strict["entire_before_after_custody_equal"] is True',"original94 historical custody full equality");
  has(n94+"/qualify.py",'strict["all_native_pure_input_files_reread"] is True',"original94 raw native/pure reread");
  has(n94+"/run.py",'observed_native_processes=95',"original94 each image94 plus prerequisite1");
  has(n94+"/run.py",'Torch_executed_this_run=False',"original94 no new historical Torch execution");
  has(n94+"/adapt.py",'pair_path==build.parent.parent/"result.json"',"original94 exact cold path");
  has(n94+"/adapt.py",'json.loads(registry_raw)==binding["complete_original_registry"]',"original94 complete physical registry");
  has(n94+"/adapt.py",'pin(read(out/"native-producer/cases94-original.json"))==PLAN',"original94 complete literal byte identity");
  has(n94+"/stage.py",'compiler_linker_children_started_by_stage=0',"original94 no application rebuild");
  has(n94+"/run.py",'"--variant","int64_current3777"',"original94 strict variant");
  for(const [ns,success,frames,owners,refusals,count]of [
    ["tests/main3777_bool25_v1","PASS_BOOL_NOT25_CURRENT3777_DOUBLE_COLD_NATIVE_TRAJECTORIES",52,64,6,2],
    ["tests/main3777_saved6_native22_v1","PASS_ALL_TWENTYTWO_SAVED6_3777_DOUBLE_COLD_NATIVE_TRAJECTORIES",4270,5418,574,44]]){
    has(ns+"/run.py",'for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "private-root", "output")',ns+" all runtime CLI");
    has(ns+"/run.py",'helper.supervise(supervisor, argv, reference_execution, 300, G.ROOT, reads.bind)',ns+" exact300second reference");
    has(ns+"/run.py",'native["status"] == "'+success+'"',ns+" actual native status read");
    has(ns+"/native.py",'status="'+success+'"',ns+" exact native status emitted");
    has(ns+"/native.py",'for variant in ("a", "b"):',ns+" both cold images");
    has(ns+"/native.py",'len(result["cases"]) == '+count,ns+" full process census");
    has(ns+"/native.py",'public_frames='+frames+', complete_owner_observations='+owners+', original_protocol_refusals='+refusals,ns+" full frame/Owner/refusal census");
    has(ns+"/native.py",'"NOT_EXECUTED_AFTER_EARLIER_FAILURE"',ns+" unattempted not PASS");
    has(ns+"/run.py",'str(output / "processes/native/terminal.json")',ns+" pure terminal source");
    has(ns+"/replay.py",'outer == G.parse(reads.bind(args.native_process.parent / "runner.json"))',ns+" pure complete same receipt");
    for(const channel of ["stdout","stderr"])has(ns+"/replay.py",'outer["'+channel+'_EOF"] is True',ns+" "+channel+" EOF");
    has(ns+"/run.py",'environment_inventory(private, output / "private-file-snapshots", private_before)',ns+" private physical before/after");
    has(ns+"/run.py",'result["captured_input_reads"] = dict(sorted(reads.rows.items()))',ns+" captured failure inputs");
    has(ns+"/run.py",'G.dump(output / "report.json", result)',ns+" full finally report");
    has(ns+"/observer.py",'complete_fixed_abi = SOURCE_ABI',ns+" full original69 retained");
    has(ns+"/observer.py",'CURRENT_RECORD if name == "record_body" else text',ns+" explicit sole MSE record extension");
    has(ns+"/observer.py",'"bytes":17308,"sha256":"18e82eac0757c567e66938824202ec4de30acefae7490833fb909105690fb28c"',ns+" pinned full current record");
  }
  has("tests/main3777_saved6_native22_v1/native.py",'complete_atomic_refusals=570, saved6_prefix_commits=4',"Saved6 prefix and atomic split");
  has("tests/main3777_saved6_native22_v1/check.py",'fixture["native_target"] == policy.SOURCE == value["fixture_origin_source"]',"Saved6 fixture lineage remains historical");
  has("tests/main3777_saved6_native22_v1/native.py",'source_binding.bind_received(source, source_binding_raw, binding["complete_donor_source_files"], reads.bind)',"Saved6 binds actual current HIA");
  for(const [k,v]of Object.entries(amap.official).filter(([k])=>k!=="whole_log"))eq(act.complete_original_report_inputs["official_"+k],v,"complete official input "+k);
  for(const [k,v]of Object.entries(amap.complete_original_reports))eq(act.complete_original_report_inputs[k],v,"complete actual report "+k);
  eq(act.complete_original_report_inputs.semantic_receipt,amap.complete_semantic_receipt,"whole172609 semantic input");
  eq(act.complete_original_report_inputs.transport_receipt,amap.complete_transport_receipt,"whole1730 transport input");
  eq(act.complete_original_report_inputs.complete81_roster,amap.complete81_report_roster,"whole81 report roster");

  const markers=[...wf.matchAll(/^      -\n/gm)];
  need(markers.length===38,"actual rendered38 workflow steps");
  const steps=markers.map((m,i)=>{const raw=wf.slice(m.index,markers[i+1]?.index??wf.length);const f=k=>{const m=new RegExp("^        "+k+": (.+)$","m").exec(raw);return m?JSON.parse(m[1]):null;};return {ordinal:i+1,name:f("name"),id:f("id"),condition:f("if"),raw};});
  const ids=new Map(steps.filter(s=>s.id).map(s=>[s.id,s]));
  need(!/^    env:/m.test(wf)&&!wf.slice(0,markers[0].index).includes("runner.temp"),"runner context is not used in job-level env");
  need(!wf.includes("cancel-in-progress"),"new job never cancels earlier evidence");
  const tolerated=steps.filter(s=>/^        continue-on-error: true$/m.test(s.raw));
  eq(tolerated.map(s=>s.id),["upload","retry"],"only the two original evidence-upload attempts tolerate immediate failure");
  need((wf.match(/continue-on-error:/g)||[]).length===2,"no execution phase failure tolerated");
  need(steps[28].raw.includes('assert os.environ[selected + "_OUTCOME"] == "success"')&&steps[28].raw.includes('"earlier_failure_conclusions_changed":False'),"original finalizer still requires a complete successful upload and preserves execution failure");
  eq(steps.slice(6,13).map(s=>s.id),["source","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold"],"all seven native stages in order");
  const begin=steps[6].raw.indexOf("          pins = ")+"          pins = ".length;
  const end=steps[6].raw.indexOf("\n          for name, pin in pins.items():");
  need(begin>=0&&end>begin,"complete workflow pins literal bounds");
  const pins=JSON.parse(steps[6].raw.slice(begin,end)),expected={};
  function addPin(path,pv){const v={bytes:pv.bytes,sha256:pv.sha256};if(path in expected)eq(expected[path],v,"duplicate dependency pin agrees "+path);else expected[path]=v;}
  for(const r of roster.files.filter(r=>r.path!==wfpath))addPin(r.path,r);
  for(const [path,pv]of Object.entries(gNew.repository_inputs))addPin(path,pv);
  for(const a of wi.applications){const c=JSON.parse(a.contract_raw);for(const kind of ["producer_inputs","historical_inputs"])for(const [path,pv]of Object.entries(c[kind]))addPin(path,pv);}
  eq(pins,expected,"all467 workflow dependency paths and identities exact");
  need(Object.keys(pins).length===467,"entire467 source input census");
  need(!Object.hasOwn(pins,wfpath),"no circular workflow source pin");
  for(const r of roster.files.filter(r=>r.path!==wfpath))eq(pins[r.path],{bytes:r.bytes,sha256:r.sha256},"whole production WF pin "+r.path);
  has(wfpath,'["tests/int64_original94_combined3439_v1/historical-reference-block.py","tests/main3777_original94_v1/historical-reference-block.py"]',"only two original complete indented fragments dedented");

  for(const a of wi.applications){const c=JSON.parse(a.contract_raw),profile=c.profile_name,ad=ids.get(profile+"_source");
    need(ad&&ad.condition.includes("steps.cold.outcome == 'success'"),profile+" real cold before source");
    for(const flag of ["--producer-root","--baseline","--reference-source","--original-root","--output"])need(ad.raw.includes('"'+flag+'"'),profile+" complete source CLI "+flag);
    need(ad.raw.includes('"--output", str(root / "source-admission")')&&ad.raw.includes('"source-admission/report.json"'),profile+" source report path matches");
    need(ad.raw.includes('G.C.stage(supervisor, staged, root, "source-admission", argv, '+(profile==="original94"?600:900)+')'),profile+" source budget unchanged");
    need(ad.raw.includes('all(report[key] is False for key in ("HIA_executed","compiler_executed","native_executed","Torch_executed"))'),profile+" no source to runtime promotion");
  }
  for(const name of ["bool25_application","saved6_22_application"]){const s=ids.get(name);need(s.condition.includes("steps."+name.replace("_application","_source")+".outcome == 'success'"),name+" full source prerequisite");
    for(const opt of ["--producer-root","--native-baseline","--upstream","--source","--cold","--private-root","--output"])need(s.raw.includes(opt),name+" exact CLI "+opt);
    need(s.raw.includes('--source "$MAIN3777_NATIVE_ROOT/admission" --cold "$MAIN3777_NATIVE_ROOT/cold"'),name+" one shared actual native root");
  }
  for(const side of ["a","b"]){const s=ids.get("original94_"+side);need(s.condition.includes("steps.original94_prepare.outcome == 'success'")&&s.raw.includes('side="'+side+'"')&&s.raw.includes("row=stage['images'][side]")&&s.raw.includes("row['identity']['sha256']"),"original94 "+side+" exact admitted image config");}
  for(const n of [25,26,27,29,30,31,32,33,34,35,36,37,38])need(steps[n-1].condition==="always()","preserve complete evidence after failure step"+n);
  for(const k of ["custody","archive"])need(ids.get(k).raw.includes(g.namespace+"/"),"native "+k+" same producer");
  eq(steps.filter(s=>s.raw.includes('uses: "actions/upload-artifact@')).length,5,"four whole artifact uploads plus one original bounded retry");
  sourceClaims.push(
    "Same-workspace cold binding retains every physical input, original argv/cwd and actual workflow record. Its previously reviewed readonly four-edit reader is unchanged.",
    "All three source checks invoke the full historical main at the real copied path, restore sys.argv in finally, and preserve exact historical namespace/dependency population.",
    "Original94 keeps all94 literal cases,80 forwards,11 matmul refusals,one factory97-only andtwo resource cases,all11 original reference predicates and14 fields. Its Torch data is historical; this run does not claim a new reference process.",
    "Bool25 and Saved6-22 retain full original case objects and mathematical comparison functions. The only69-body observer source substitution is the explicitly fixed current MSE record_body; Memory and capture logic remain unchanged.",
    "Actual128 runtime children and8 fresh linker children are separate;130 whole paired products remain required. The prior complete build qualification authorizes an expected identity, not new application numerical PASS.",
    "This peer did not execute Python,HIA,native,Torch,archive decoders,the old365 controls,or the prior1730/172609 receipt. Six large unchanged data paths are pinned by complete contracts and workflow without rereading their contents."
  );

  return {schema:"heptatorch.main3777.matrix.final-independent-interface-peer.v1",status:"PASS_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,whole_source_derivations:derivations,complete_interface_clauses:clauses,covered_files:coveredFiles,metadata_only_large_paths:metadataOnly,complete_application_scopes:originalScopes,workflow:{path:wfpath,identity:identity(wf),steps:steps.map(s=>({ordinal:s.ordinal,name:s.name,id:s.id,condition:s.condition,identity:identity(s.raw)})),complete467_input_pins:pins},manual_conclusions:sourceClaims,Python_executed:false,native_executed:false,Torch_executed:false,whole_HIA_reparsed:false,old365_controls_reexecuted:false,new_application_qualified:false,qualification:"HOLD"};
}