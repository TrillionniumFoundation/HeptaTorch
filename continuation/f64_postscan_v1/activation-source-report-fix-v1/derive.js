function createImportsReportCascade(U){
 const root="tools/current_runtime/main3908_unified_f64_cumsum_v1/",
       native="tools/current_runtime/main3908_unified_f64_cumsum_native_v1/",
       pub="tools/public_tensor_training_f64_cumsum_main3908_v1/",
       tests="tests/public_tensor_training_f64_cumsum_main3908_v1/";
 const need=(ok,label)=>{if(!ok)throw Error(label);},J=v=>JSON.stringify(v,null,2)+"\n",
       pair=p=>({bytes:p.bytes,sha256:p.sha256}),clone=v=>JSON.parse(JSON.stringify(v));
 function derive(input,raws){
  const result={schema:"heptatorch.unified3963.imports-report-cascade.v1",classification:"SOURCE_ONLY",outputs:[],rows:[],checks:[]}, byPath={};
  const check=(ok,label)=>{need(ok,label);result.checks.push(label);};
  const get=role=>{const p=input.sources[role],r=raws[p.blob_sha];check(typeof r==="string"&&JSON.stringify(U.identity(r))===JSON.stringify({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"complete source "+role);return r;};
  const originals={};for(const role of Object.keys(input.sources))originals[role]=get(role);
  const pins={};const outputRaw={};
  function edit(before,after){let left=0;while(left<before.length&&left<after.length&&before[left]===after[left])left++;let right=0;while(right<before.length-left&&right<after.length-left&&before[before.length-1-right]===after[after.length-1-right])right++;return before===after?[]:[{ordinal:0,offset:left,before:before.slice(left,before.length-right),after:after.slice(left,after.length-right)}];}
  function put(role,path,raw,beforeRole,reason){
   const p={path,...U.identity(raw)},old=beforeRole?input.sources[beforeRole]:null,before=beforeRole?originals[beforeRole]:null,e=before===null?[]:edit(before,raw);
   if(before!==null){let v=before;for(const x of e){check(v.slice(x.offset,x.offset+x.before.length)===x.before,"beforeimage "+role);v=v.slice(0,x.offset)+x.after+v.slice(x.offset+x.before.length);}check(v===raw,"whole forward "+role);for(const x of [...e].reverse()){check(v.slice(x.offset,x.offset+x.after.length)===x.after,"afterimage "+role);v=v.slice(0,x.offset)+x.before+v.slice(x.offset+x.after.length);}check(v===before,"whole inverse "+role);}
   check(!byPath[path],"unique production path "+path);byPath[path]=p;pins[role]=p;outputRaw[role]=raw;
   result.outputs.push({role,...p,raw});result.rows.push({role,path,before:old?{path,...U.identity(before)}:null,after:p,reason,complete_edits:e});
   return p;
  }
  function remap(v, mapping){
   if(Array.isArray(v))return v.map(x=>remap(x,mapping));
   if(!v||typeof v!=="object")return v;
   const p=v.path&&mapping[v.path];
   if(p&&typeof v.sha256==="string"&&typeof v.bytes==="number"){
    const out={...v,path:p.path};for(const k of ["blob_sha","bytes","sha256"])if(k in v)out[k]=p[k];return out;
   }
   return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,remap(x,mapping)]));
  }
  const oldChecker=input.sources.old_checker,afterChecker=input.sources.corrected_checker;
  put("checker",afterChecker.path,originals.corrected_checker,null,"Three counter edits plus explicit inverse-bound corrected parent execution; old check_source.py remains.");
  put("parent_checker",input.sources.corrected_parent_checker.path,originals.corrected_parent_checker,null,"Only three counter references change in the explicitly selected parent execution; original373 remains.");
  let expected=originals.old_checker;
  const core=JSON.parse(originals.core);
  for(const e of core.edits){check(expected.slice(e.offset,e.offset+e.before.length)===e.before,"exact original producer edit");expected=expected.slice(0,e.offset)+e.after+expected.slice(e.offset+e.before.length);}
  check(expected===originals.corrected_checker&&core.edits.length===7,"all seven current reporting/execution edits produce the exact whole successor");
  check(core.old_paths_preserved===true&&core.strict_current_and_parent_reports_unchanged===true,"both original checker paths and strict report functions preserved");
  const parentCore=JSON.parse(originals.parent_core);let restoredParent=originals.old_parent_checker;
  for(const e of parentCore.edits){check(restoredParent.slice(e.offset,e.offset+e.before.length)===e.before,"exact parent counter beforeimage");restoredParent=restoredParent.slice(0,e.offset)+e.after+restoredParent.slice(e.offset+e.before.length);}
  check(restoredParent===originals.corrected_parent_checker&&parentCore.edits.length===3&&parentCore.old_path_preserved===true,"complete parent three-edit forward");
  for(const e of [...parentCore.edits].reverse()){check(restoredParent.slice(e.offset,e.offset+e.after.length)===e.after,"exact parent counter afterimage");restoredParent=restoredParent.slice(0,e.offset)+e.before+restoredParent.slice(e.offset+e.after.length);}
  check(restoredParent===originals.old_parent_checker,"complete original parent inverse");
  check(core.parent_reporting_proof.executed_checker.blob_sha===pins.parent_checker.blob_sha
     &&core.parent_reporting_proof.historical_checker.blob_sha===input.sources.old_parent_checker.blob_sha,"explicit parent actual-executed and historical whole identities");
  const N=JSON.parse(originals.native_contract);N.source_checker={...N.source_checker,...pins.checker};
  put("native_contract",native+"contract.json",J(N),"native_contract","Only source_checker whole pin/path changes; every native and Owner gate remains.");
  const mapping={[oldChecker.path]:pins.checker,[native+"contract.json"]:pins.native_contract};
  let cons=originals.consumer_checker;
  for(const [b,a] of [[JSON.stringify(pair(input.sources.native_contract)),JSON.stringify(pair(pins.native_contract))],
     [JSON.stringify(pair(oldChecker)),JSON.stringify(pair(pins.checker))],
     ['checker = inputs.module(HERE / "check_source.py",SOURCE_CHECKER,','checker = inputs.module(HERE / "check_source_imports.py",SOURCE_CHECKER,']]){
    check(cons.split(b).length===2,"one exact consumer interface replacement");cons=cons.replace(b,a);
  }
  put("consumer_checker",root+"check_consumers.py",cons,"consumer_checker","Keep all original actual consumer controls; bind corrected SOURCE entry.");
  mapping[root+"check_consumers.py"]=pins.consumer_checker;
  const sets=JSON.parse(originals.input_sets),oldSets=clone(sets);
  const roleNames=["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"];
  for(const key of roleNames){
   let rows=sets[key].files.map(p=>{
     if(key==="unchanged_parent3960_source_report")return p.path===input.sources.old_parent_checker.path?{...p,...pins.parent_checker}:p;
     return mapping[p.path]?{...p,...mapping[p.path]}:p;
   });
   if(key==="current_source_report"||key==="complete_checkout_closure")rows.push(pins.parent_checker);
   rows.sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
   check(new Set(rows.map(p=>p.path)).size===rows.length,"unique whole declared inputs "+key);
   sets[key]={...sets[key],files:rows,count:rows.length,bytes:rows.reduce((n,p)=>n+p.bytes,0)};
  }
  check(roleNames.every((k,i)=>sets[k].count===[248,164,18,281][i]),"complete248/164/18/281 current-parent-consumer-checkout census");
  check(sets.current_source_report.files.some(p=>p.path===input.sources.old_parent_checker.path&&p.blob_sha===input.sources.old_parent_checker.blob_sha),
    "historical parent checker fully bound in current SOURCE");
  check(!sets.unchanged_parent3960_source_report.files.some(p=>p.path===input.sources.old_parent_checker.path)
    &&sets.unchanged_parent3960_source_report.files.some(p=>p.path===pins.parent_checker.path&&p.blob_sha===pins.parent_checker.blob_sha),
    "parent execution self-input is explicitly corrected checker");
  check(sets.unchanged_parent3960_source_report.files.every(p=>sets.current_source_report.files.some(q=>q.path===p.path&&q.blob_sha===p.blob_sha)),
    "all actual corrected parent inputs remain full exact current subset");
  check(roleNames.slice(0,3).every(k=>sets[k].files.every(p=>sets.complete_checkout_closure.files.some(q=>q.path===p.path&&q.blob_sha===p.blob_sha))),
    "all three actual report populations are exact checkout subsets");
  sets.source_report_counter_successor={scope:"SOURCE_ONLY",producer_before:oldChecker,producer_after:pins.checker,
   parent_producer_before:input.sources.old_parent_checker,parent_producer_after:pins.parent_checker,
   complete_current_inverse:input.sources.core,complete_parent_inverse:input.sources.parent_core,
   exact_current_edits:7,exact_parent_counter_edits:3,prior_exact_input_set_derivation_is_historical:true,
   original_input_sets:input.sources.input_sets,old_actual_reports_unchanged:true,
   legacy_parent_role_name_preserved:true,parent_checker_execution_explicitly_changed:true};
  put("input_sets",root+"complete-inputs.json",J(sets),"input_sets","Exact248/164/18/281 populations bind both full original parent and new execution bodies; no skipped source.");
  mapping[root+"complete-inputs.json"]=pins.input_sets;
  const M=remap(JSON.parse(originals.consumer_interface),mapping);
  M.API.source.main=M.API.source.main.replace("/check_source.py --output","/check_source_imports.py --output");
  M.source_report_counter_successor=sets.source_report_counter_successor;
  M.SOURCE_input_counts={current_source:248,unchanged_parent3960_source:164,consumer_source:18,full_checkout_closure:281};
  put("consumer_interface",root+"consumer-interface.json",J(M),"consumer_interface","Explicit corrected producer and complete unchanged ancestor interfaces.");
  mapping[root+"consumer-interface.json"]=pins.consumer_interface;
  const B=remap(JSON.parse(originals.public_interface),mapping);
  put("public_interface",pub+"basis/unified-source-native-interface.json",J(B),"public_interface","Bind complete corrected native/SOURCE declarations; image identity unchanged.");
  const templatePath=pub+"package/heptatorch/profiles/training-native-source-contract.json";
  put("native_template",templatePath,J(N),"native_contract","Complete disabled native template equals corrected contract.");
  const S=JSON.parse(originals.source_spec);
  S.native_contract_template.identity=pair(pins.native_contract);
  S.complete_lowlevel_interface={...S.complete_lowlevel_interface,...pins.public_interface};
  put("source_spec",pub+"package/heptatorch/profiles/training-source-spec.json",J(S),"source_spec","Only native template and complete low-level interface identities change.");
  let runtime=originals.runtime,oldLiteral=JSON.stringify(pair(input.sources.source_spec)),newLiteral=JSON.stringify(pair(pins.source_spec));
  check(runtime.split("_SPEC = "+oldLiteral).length===2,"one Runtime _SPEC literal");
  runtime=runtime.replace("_SPEC = "+oldLiteral,"_SPEC = "+newLiteral);
  put("runtime",pub+"package/heptatorch/tensors.py",runtime,"runtime","One _SPEC replacement; every Runtime/Tensor method byte remains unchanged.");
  const pending=JSON.parse(originals.pending_profile);
  check(pending.activation===null&&pending.native===null,"pending public profile is disabled");
  pending.spec=pair(pins.source_spec);
  put("pending_profile",pub+"package/heptatorch/profiles/training-runtime.json",J(pending),"pending_profile","Only complete spec identity changes; activation/native remain null.");
  let publicChecker=originals.public_checker;
  const publicBefore="        C.need(package(\"tensors.py\").decode(\"utf-8\")==current_runtime[\"after\"][\"complete_utf8\"],\n            \"complete current installed Runtime equals whole checked afterimage\")",publicAfter="        identity_rows=[row for row in ledger[\"rows\"]\n            if row[\"path\"]==spec[\"runtime_source\"][\"path\"] and row[\"current\"]]\n        C.need(len(identity_rows)==1,\"one exact current Runtime identity successor\")\n        identity_row=identity_rows[0]\n        fixed_before=identity_row[\"before\"][\"complete_utf8\"]\n        fixed_after=identity_row[\"after\"][\"complete_utf8\"]\n        spec_nodes=[]\n        for text in (fixed_before,fixed_after):\n            nodes=[node for node in ast.parse(text).body if isinstance(node,ast.Assign)\n                and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)\n                and node.targets[0].id==\"_SPEC\"]\n            C.need(len(nodes)==1,\"one complete Runtime spec declaration\")\n            spec_nodes.append((nodes[0],ast.get_source_segment(text,nodes[0])))\n        fixed_spec=installed[\"heptatorch/profiles/training-source-spec.json\"]\n        C.need(fixed_before==current_runtime[\"after\"][\"complete_utf8\"]\n            and fixed_before.count(spec_nodes[0][1])==1\n            and fixed_before.replace(spec_nodes[0][1],spec_nodes[1][1],1)==fixed_after\n            and ast.literal_eval(spec_nodes[1][0].value)=={key:fixed_spec[key] for key in (\"bytes\",\"sha256\")}\n            and methods(fixed_before)==methods(fixed_after)==current_after\n            and package(\"tensors.py\").decode(\"utf-8\")==fixed_after,\n            \"complete installed Runtime differs from checked historical afterimage only by exact_SPEC pin\")";
  check(publicChecker.split(publicBefore).length===2,"one actual installed Runtime historical afterimage assertion");
  publicChecker=publicChecker.replace(publicBefore,publicAfter);
  put("public_checker",input.sources.public_checker.path,publicChecker,"public_checker",
    "Keep every original method/Owner predicate and add exact single_SPEC identity-successor proof before installed equality.");
  const changedPublic=result.rows.filter(r=>(r.path.startsWith(pub)||r.role==="public_checker")&&r.before);
  const oldLedger=JSON.parse(originals.public_ledger),L=clone(oldLedger);
  for(const r of changedPublic){
   let matched=0;
   for(const x of L.rows)if(x.path===r.path&&x.current){check(x.after.blob_sha===r.before.blob_sha,"exact last public ledger body "+r.path);x.current=false;matched++;}
   const kept=[];for(const x of L.unchanged_complete_files){if(x.path===r.path){check(x.whole_before_and_after.blob_sha===r.before.blob_sha,"exact unchanged public body before successor");matched++;}else kept.push(x);}
   L.unchanged_complete_files=kept;
   check(matched===1,"one complete existing public current binding "+r.path);
   const role=r.role,before=originals[role==="native_template"?"native_contract":role];
   L.rows.push({label:"complete imports-report identity successor "+r.path,path:r.path,current:true,
    before:{...U.identity(before),complete_utf8:before},after:{...U.identity(outputRaw[role]),complete_utf8:outputRaw[role]},
    complete_edits:r.complete_edits});
  }
  L.imports_report_counter_successor={scope:"SOURCE_ONLY",original_derivation:input.sources.public_ledger,
   original_producer_path_preserved:oldChecker,corrected_producer:pins.checker,
   whole_Runtime_methods_unchanged:true,strict_activation_census_unchanged:input.sources.reports};
  const ledgerRaw=J(L),parts=[],oldIndex=JSON.parse(originals.public_ledger_index);
  for(let i=0,at=0;at<ledgerRaw.length;i++,at+=500000){
   const path=pub+"source-derivations/part-"+String(i).padStart(2,"0")+".jsonpart",raw=ledgerRaw.slice(at,at+500000);
   const oldPart=oldIndex.parts[i],oldRole="ledger_part_"+i;
   if(oldPart)check(oldPart.path===path&&input.sources[oldRole].blob_sha===oldPart.blob_sha,"exact current derivation part before");
   const p=put("ledger_part_"+i,path,raw,oldPart?oldRole:null,"Complete appended inverse ledger, preserving every historical before/after.");
   parts.push({ordinal:i,offset:at,...p});
  }
  check(parts.length===oldIndex.parts.length,"no stale old trailing derivation parts");
  const index={...oldIndex,parts,whole:U.identity(ledgerRaw),rows:L.rows.length,
   complete_edits:L.rows.reduce((n,r)=>n+r.complete_edits.length,0),logical_whole_blob_created:false};
  put("public_ledger_index",pub+"source-derivations/index.json",J(index),"public_ledger_index","Whole new ledger identity and exact bounded physical pieces.");
  const publicMapping={...mapping};
  for(const r of result.rows.filter(r=>r.path.startsWith(pub)||r.role==="public_checker"))publicMapping[r.path]=r.after;
  let P=remap(JSON.parse(originals.public_contract),publicMapping);
  P.native_contract={...P.native_contract,...pins.native_contract};
  P.native_template={...P.native_template,...pins.native_template};
  P.runtime_source={...P.runtime_source,...pins.runtime};
  P.complete_lowlevel_interface={...P.complete_lowlevel_interface,...pins.public_interface};
  P.complete_derivation={...P.complete_derivation,...pins.public_ledger_index};
  for(const part of parts)P.production_files[part.path]={path:part.path,blob_sha:part.blob_sha,bytes:part.bytes,sha256:part.sha256};
  put("public_contract",pub+"contract.json",J(P),"public_contract","Exact installed23 and all original 135/270 predicates retained; full updated inverse ledger.");
  const binding=remap(JSON.parse(originals.image_binding),{...publicMapping,[pub+"contract.json"]:pins.public_contract});
  put("image_binding",pub+"basis/cumsum-typed-image-binding.json",J(binding),"image_binding","Same126/252 original gate binds corrected actual installation/native template.");
  const A=remap(JSON.parse(originals.activation_contract),{...publicMapping,
   [pub+"contract.json"]:pins.public_contract,[pub+"basis/cumsum-typed-image-binding.json"]:pins.image_binding});
  A.complete_SOURCE_input_counts=Object.fromEntries(roleNames.map(k=>[k,sets[k].count]));
  put("activation_contract",pub+"activation/contract.json",J(A),"activation_contract","Exact dependencies and explicit corrected SOURCE input census; every strict current/parent report predicate retained.");
  put("regression_controls",input.sources.regression_controls.path,originals.regression_controls,null,"Actual AST-node regression; no whole SOURCE/HIA/native/Torch execution.");
  put("regression_fixture",input.sources.regression_fixture.path,originals.regression_fixture,null,"Complete identity-bound projection from original received failed report; not repaired actual output.");
  let wf=originals.workflow;
  for(const [b,a]of [[input.sources.native_contract.sha256,pins.native_contract.sha256],
    [input.sources.public_contract.sha256,pins.public_contract.sha256],
    [input.sources.activation_contract.sha256,pins.activation_contract.sha256],
    [input.sources.image_binding.sha256,pins.image_binding.sha256]]){
   const count=wf.split(b).length-1;check(count>0,"actual workflow active pin occurrence");wf=wf.split(b).join(a);
  }
  const anchor="          python3.12 -I -S -B tests/public_tensor_training_f64_cumsum_main3908_v1/check_source.py \\\n";
  check(wf.split(anchor).length===2,"one current SOURCE public command anchor");
  const regression="          printf '%s  %s\\n' '"+pins.regression_controls.sha256+"' '"+pins.regression_controls.path+"' | sha256sum -c -\n"
     +"          python3.12 -I -S -B "+pins.regression_controls.path+"\n";
  wf=wf.replace(anchor,regression+anchor);
  const pathAnchor="      - tests/public_tensor_training_f64_cumsum_main3908_v1/**\\n".replace("\\n","\n");
  check(wf.split(pathAnchor).length===2,"one original current public workflow path trigger");
  wf=wf.replace(pathAnchor,pathAnchor+"      - tests/main3908_unified_cumsum_source_report_v1/**\n");
  const quote=JSON.parse(originals.shell_quote_patch);
  check(quote.workflow_before.blob_sha===input.sources.workflow.blob_sha&&originals.workflow.includes(quote.complete_step_before),"exact original independent126 shell step");
  check(quote.edit.before===""&&quote.edit.after==='"'
    &&quote.complete_step_before.slice(0,quote.edit.offset)+quote.edit.after+quote.complete_step_before.slice(quote.edit.offset)===quote.complete_step_after,"single complete shell quote inverse");
  const missing=quote.whole_unique_before_context+"\n";
  check(wf.split(missing).length===2,"one exact missing outer command-substitution quote");
  wf=wf.replace(missing,quote.whole_unique_before_context+'"\n');
  put("workflow",input.sources.workflow.path,wf,"workflow","Same3/43/5/5 actual steps, including the prior independent126 gate; exact one-quote repair and bounded SOURCE controls.");

  const oldNative=JSON.parse(originals.native_contract),oldPublic=JSON.parse(originals.public_contract);
  const comparable=clone(N);comparable.source_checker=oldNative.source_checker;
  check(J(comparable)===J(oldNative),"entire native contract differs only corrected producer pin/path");
  check(J(P.populations)===J(oldPublic.populations)&&J(P.actual_gate)===J(oldPublic.actual_gate),"all original public populations and actual gates unchanged");
  check(J(A.activation_changes)===J(JSON.parse(originals.activation_contract).activation_changes),"exact three native activation fields unchanged");
  check(originals.runtime.replace("_SPEC = "+oldLiteral,"_SPEC = "+newLiteral)===runtime,"every Runtime method and Owner path unchanged");
  const unchangedReports=raws[input.sources.reports.blob_sha];
  check(unchangedReports===originals.reports&&!result.outputs.some(r=>r.path===input.sources.reports.path),"strict activation reports full body unchanged");
  check(!result.outputs.some(r=>[oldChecker.path,input.sources.old_parent_checker.path].includes(r.path)),"historical3963 and3960 checkers remain in original paths");
  check(originals.parent_reports===raws[input.sources.parent_reports.blob_sha]&&!result.outputs.some(r=>r.path===input.sources.parent_reports.path),"strict parent activation report full body unchanged");
  result.public_ledger_whole={...U.identity(ledgerRaw),physical_parts:parts,logical_only:true};
  result.pins=pins;result.complete_production_count=result.outputs.length;
  result.native_qualification_granted=false;result.actual_CPython=false;result.actual_native=false;result.actual_Torch=false;
  return result;
 }
 return{derive};
}