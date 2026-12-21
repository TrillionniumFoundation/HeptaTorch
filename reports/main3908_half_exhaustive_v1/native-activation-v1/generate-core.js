function generateMain3908AutomaticActivationCore(rows,U,G,editSource){
 const E=new Function(editSource+";return activationEdits;")()(U,G),{need}=E;
 const N="tools/current_runtime/main3908_exp_native_v1",A="tests/main3908_exp_public48_v1",W="tools/current_runtime/main3908_exp_application_gate_v1",R="tests/main3908_exp_callers13_v1",H="tools/current_runtime/main3908_half_exhaustive_v1";
 const out=[],states={};const get=p=>{need(rows[p],"complete fixed beforeimage "+p);return E.state(rows[p]);};
 function done(s){const result=E.finish(s);out.push(result);states[s.path]=result;return result;}
 const identity=r=>({bytes:r.pin.bytes,sha256:r.pin.sha256});
 const n=get(N+"/contract.json");E.json(n,["native_execution_enabled"],true,"enable exact reviewed current native SOURCE contract");const nr=done(n),np=identity(nr),native=JSON.parse(n.raw),q=native.source_preflight_actual_receipt;
 need(q.schema==="heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1"&&q.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"&&q.publication==="2954cb36c7a73f192bfc34af39843391b008a55f"&&q.source_publication==="6305ec7f34cf8b64033b88d962d6fc36bd79fa2d","real published SOURCE receipt");
 const qraw=E.canonical(q);need(!/[^\x00-\x7f]/.test(qraw),"canonical receipt ASCII");const qpin=E.id(qraw);need(qpin.bytes===22627&&qpin.sha256==="c92caeabddc78714046fef3042984e7a488a39999da8f4b6a2c3fe37f66af21a","entire unchanged real SOURCE qualification");
 const sub=get(A+"/original16/contract.json");E.json(sub,["native_contract"],np,"original16 actual native contract");
 E.json(sub,["native_producer_files",N+"/contract.json"],np,"original16 complete native inputs");
 E.json(sub,["execution_enabled"],true,"activate original16 under complete same-image admission");const sr=done(sub),sp=identity(sr);
 const app=get(A+"/contract.json");E.json(app,["execution_enabled"],true,"activate complete original48 application after mandatory source");
 E.json(app,["native_producer","contract"],np,"complete same-image native producer");
 E.json(app,["source_contract"],np,"same exact native SOURCE contract");
 E.json(app,["original_adam16_replay","contract"],sp,"entire original16 subordinate contract");
 E.json(app,["local_inputs","original16/contract.json"],sp,"complete local original16 binding");
 const ledger=get(A+"/exp-source-derivation.json"),data=JSON.parse(ledger.raw),row=data.complete_derived_sources.find(x=>x.name==="original16/contract.json");
 need(row&&row.complete_after===sub.before.raw,"existing complete original16 parent derivation");let current=sub.before.raw;
 for(const e of sub.edits){let left=Math.max(0,e.character_offset-80),right=Math.min(current.length,e.character_offset+e.before.length+80),before,after;
  for(;;){before=current.slice(left,right);after=current.slice(left,e.character_offset)+e.after+current.slice(e.character_offset+e.before.length,right);
   if(current.indexOf(before)===left&&current.indexOf(before,left+1)<0)break;
   need(left>0||right<current.length,"unique original16 ledger context");left=Math.max(0,left-80);right=Math.min(current.length,right+80);}
  const next=current.slice(0,left)+after+current.slice(right);
  need(E.canonical(E.id(current))===E.canonical(e.input_identity)&&E.canonical(E.id(next))===E.canonical(e.output_identity),"original16 exact narrow intermediate");
  row.edits.push({before,after,positions:[left],occurrences:1,whole_before:E.id(current),whole_after:E.id(next)});current=next;
 }
 need(current===sub.raw,"complete original16 derived afterimage");row.complete_after=sub.raw;row.after_identity=sp;
 const appData=JSON.parse(app.raw);data.complete_candidate_contract_fields=Object.fromEntries(Object.entries(appData).filter(([k])=>k!=="local_inputs"&&k!=="source_derivation"));
 E.diff(ledger,JSON.stringify(data,null,2)+"\n","append exact activation after existing complete application derivation");const lr=done(ledger),lp=identity(lr);
 E.json(app,["source_derivation"],lp,"whole extended application source ledger");E.json(app,["local_inputs","exp-source-derivation.json"],lp,"complete source ledger local pin");const ar=done(app),ap=identity(ar);
 const archive=get(W+"/archive_windows.py"),oldNative=JSON.parse(n.before.raw);
 const oldLiteral='dict(bytes='+E.id(n.before.raw).bytes+',\n             sha256="'+E.id(n.before.raw).sha256+'")';
 const newLiteral='dict(bytes='+np.bytes+',\n             sha256="'+np.sha256+'")';
 E.replace(archive,oldLiteral,newLiteral,"exact native activation identity at original window producer boundary");const aw=done(archive);
 const ad=get(W+"/archive-derivation.json"),adData=JSON.parse(ad.raw);need(adData.complete_after===archive.before.raw,"old complete archive derivation");
 const ae=archive.edits[0];need(archive.raw.indexOf(ae.after)===ae.character_offset&&archive.raw.indexOf(ae.after,ae.character_offset+1)<0,"strict global inverse context");
 adData.edits.push({at:ae.character_offset,reason:ae.reason,before:ae.before,after:ae.after,before_source:ae.input_identity,after_source:ae.output_identity});adData.current=E.id(archive.raw);adData.complete_after=archive.raw;
 E.diff(ad,JSON.stringify(adData,null,2)+"\n","retain all original archive edits and append exact active native binding");const adr=done(ad);
 const wc=get(W+"/contract.json");E.json(wc,["native_contract"],np,"window exact active native contract");E.json(wc,["application_contract","identity"],ap,"window entire active application");E.json(wc,["native_execution_enabled"],true,"window current active same-image contract");
 for(const r of [nr,sr,lr,ar])E.json(wc,["complete_repository_inputs",r.path],identity(r),"window fixed complete repository input "+r.path);
 E.json(wc,["local_inputs","archive_windows.py"],identity(aw),"complete window driver identity");E.json(wc,["local_inputs","archive-derivation.json"],identity(adr),"complete double-inverse window source ledger");done(wc);
 const rr=get(R+"/README.md");
 E.replace(rr,"This is a separate, disabled regression for the current complete Exp3908 source","This is a separate regression, enabled only after mandatory SOURCE controls, for the current complete Exp3908 source","document exact source-gated activation");
 E.replace(rr,"The contract starts with execution_enabled=false. Both the existing native and\napplication contracts must independently be enabled before run.py can enter.\nThe existing main native workflow also remains disabled. SOURCE checking does not\ngrant an image, stack, ELF, native, Torch or numerical qualification.",
 "The original disabled SOURCE snapshot remains historical evidence. This successor\nbinds the exact active native and application contracts, and the main native job\nrequires successful mandatory SOURCE controls before run.py can enter. SOURCE\nchecking grants no image, stack, ELF, native, Torch or numerical qualification.",
 "preserve historical disabled state and current automatic prerequisite");
 const rrDone=done(rr),rc=get(R+"/contract.json");E.json(rc,["execution_enabled"],true,"enable exact Caller13 current image gate");E.json(rc,["application_contract"],ap,"Caller13 complete active application");E.json(rc,["native_contract"],np,"Caller13 complete active native");E.json(rc,["local_inputs","README.md"],identity(rrDone),"Caller13 exact activation documentation");const rcDone=done(rc);
 const activation={schema:"heptatorch.main3908.complete-half.exact-automatic-activation.v1",native_contract:np,application_contract:ap,
  actual_main_SOURCE_qualification:qpin,source_publication:q.source_publication,source_receipt_publication:q.publication,
  original_Half_SOURCE_publication:"e71423fbfafc906ae0e9706adad90662ce0a7cba",
  same_job_native_SOURCE_required:true,same_job_prepared_input_SOURCE_required:true,same_job_complete_Half_SOURCE_required:true,
  complete_original_cold_ELF_stack_Owner_and_Torch_required:true,original597_qualification_inherited:false};
 const helper=[
 'def exact_activation(config,native,application):',
 '    expected='+E.python(activation),
 '    C.need(config["execution_enabled"] is True and native["native_execution_enabled"] is True',
 '           and application["execution_enabled"] is True,"exact reviewed active contracts; a bool-shaped disabled contract is insufficient")',
 '    C.need(config["native_contract"]==expected["native_contract"]',
 '           and config["application_contract"]==expected["application_contract"]',
 '           and C.canonical(config["native_gate_activation"])==C.canonical(expected),',
 '           "complete exact activation manifest and current contract identities")',
 '    q=native["source_preflight_actual_receipt"]',
 '    C.need(q["schema"]=="heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1"',
 '           and q["status"]=="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"',
 '           and q["publication"]==expected["source_receipt_publication"]',
 '           and q["source_publication"]==expected["source_publication"]',
 '           and q["source"]==native["candidate"]==application["source"]',
 '           and q["actual_CPython_source_report_qualification"] is True',
 '           and q["complete_reports_independently_received"] is True',
 '           and q["current_native_image"] is None and q["numerical_qualification_transferred"] is False',
 '           and C.canonical(q)==C.canonical(application["source_preflight_actual_receipt"])',
 '           and C.identity(C.canonical(q).encode())==expected["actual_main_SOURCE_qualification"],',
 '           "entire published actual SOURCE qualification; no numerical qualification transfer")',
 '    return expected',''
 ].join("\n");
 const hc=get(H+"/check_source.py");E.replace(hc,"def main():\n",helper+"\ndef main():\n","strict complete activation and published receipt SOURCE interface");
 E.replace(hc,'env=C.load(args.producer_root,args.contract_sha256,active=False)\n        cfg=env["config"];compiled=[]',
 'env=C.load(args.producer_root,args.contract_sha256,active=True)\n        cfg=env["config"];compiled=[]\n        activation=exact_activation(cfg,env["native"],env["app_config"])\n        check(True,"exact active SOURCE contract and full actual source receipt")',"actual SOURCE gate admits only exact reviewed enabled population");
 E.replace(hc,'        reject("NON_NATIVE missing activation",lambda:C.enabled({}))\n',
 '        reject("NON_NATIVE missing activation",lambda:C.enabled({}))\n'+
 '        check(C.enabled(dict(execution_enabled=True)) is None,"NON_NATIVE actual activation interface true")\n'+
 '        reject("NON_NATIVE disabled Half exact activation",lambda:exact_activation(dict(cfg,execution_enabled=False),env["native"],env["app_config"]))\n'+
 '        reject("NON_NATIVE disabled native exact activation",lambda:exact_activation(cfg,dict(env["native"],native_execution_enabled=False),env["app_config"]))\n'+
 '        reject("NON_NATIVE disabled application exact activation",lambda:exact_activation(cfg,env["native"],dict(env["app_config"],execution_enabled=False)))\n'+
 '        changed_receipt=dict(env["native"]["source_preflight_actual_receipt"],publication="0"*40)\n'+
 '        reject("NON_NATIVE altered real SOURCE receipt",lambda:exact_activation(cfg,dict(env["native"],source_preflight_actual_receipt=changed_receipt),env["app_config"]))\n',
 "actual CPython exact activation positive and four source-bound refusals");
 E.replace(hc,'check(cfg["execution_enabled"] is False and cfg["source_preflight_actual_receipt"] is None',
 'check(cfg["execution_enabled"] is True and cfg["source_preflight_actual_receipt"] is None',"enabled execution is distinct from unobserved numerical results");
 E.replace(hc,'            all_inputs_unchanged=True,CPython_source_executed=True,',
 '            all_inputs_unchanged=True,CPython_source_executed=True,\n            complete_exact_activation=activation,',"record complete exact SOURCE activation");
 const hcDone=done(hc),hr=get(H+"/README.md");
 E.replace(hr,"This package is SOURCE-only. It has not executed CPython, Torch, a compiler or a native image during author preparation. Its default execution flag is false; the complete original current native/application admissions remain mandatory. A real SOURCE CI result and an exact current contract/workflow activation are the next execution prerequisites, not an additional user-permission step.",
 "The original disabled SOURCE package was published at e71423fbfafc906ae0e9706adad90662ce0a7cba. This successor enables execution only under the exact current native/application contracts and the whole published actual SOURCE receipt. Its author has not executed CPython, Torch, a compiler or a native image. The automatic native job requires this revision's mandatory native, prepared-input and full Half SOURCE checks; every complete original current admission remains mandatory.",
 "document exact automatic SOURCE prerequisites without claiming execution");
 E.replace(hr,"Supplying this prepared source/tool directory in CI remains an explicit prerequisite; it is not inferred from an arbitrary current admission directory.",
 "The separate main3908_half_prepared_inputs_v1 producer restores only the three fixed original inputs and composes fixed858 with the unchanged original functions. CI binds all 33 prerequisite SOURCE files, all 12 original archive parts and the complete recovery/custody reports. It does not invoke the old six-build main or infer this directory from a current admission.",
 "document complete fixed858 input producer");
 E.replace(hr,"The existing61 Caller13 files and its workflow are unchanged by this package. The supplied integration description is a separate future layer: add this exact source population to both checkouts, run this source gate before native, and run this package only after the original current cold admission and real Caller13 private preparation are complete. The original native/application/Caller13 activation flags and literal native-job if:false must be resolved coherently with current source pins; removing only one condition cannot produce a valid run.",
 "The historical 61-file Caller13 snapshot stays immutable. This activation layer changes its contract, README and shared workflow; its other 58 files, all numerical observers and all existing predicates remain unchanged. The complete SOURCE and runtime checkouts bind this exact new population. Half runs only after the same-job current cold admission, actual Caller13 private Torch preparation and fixed858 preparation succeed. No old SOURCE result substitutes for the mandatory checks of this revision.",
 "replace future integration description with exact current dependency graph");
 E.replace(hr,"The prepared-runtime argument contains candidate/aggregate.hepta and the two original inputs tools; its exact producer has to be supplied or restored before native activation.",
 "The prepared-runtime argument is the current job's main3908_half_prepared_inputs_v1 output, containing candidate/aggregate.hepta and the two original inputs tools, with complete before/after physical custody.",
 "concrete prepared-runtime origin");
 E.replace(hr,"After the SOURCE job succeeds, the remaining work is the explicitly identified same-image runtime integration and actual execution; SOURCE acceptance itself confers no numerical qualification.",
 "After the complete SOURCE job succeeds, the workflow runs the exact same-image regression; SOURCE acceptance itself confers no numerical qualification.",
 "automatic runtime remains an actual outstanding test");
 const hrDone=done(hr),h=get(H+"/contract.json");E.json(h,["execution_enabled"],true,"enable exact full Half/currentF64 automatic gate");E.json(h,["application_contract"],ap,"full Half active application");E.json(h,["native_contract"],np,"full Half active native");
 for(const r of [nr,ar,rcDone])E.json(h,["original_inputs",r.path],identity(r),"complete original dependency after exact activation "+r.path);
 E.json(h,["local_inputs","check_source.py"],identity(hcDone),"strict actual activation SOURCE checker");E.json(h,["local_inputs","README.md"],identity(hrDone),"precise source/runtime activation documentation");
 E.json(h,["preserved_Caller13_source_roster"],{historical_roster:JSON.parse(h.before.raw).preserved_Caller13_source_roster,historical_snapshot_unchanged:true,current_activation_modified_paths:[R+"/contract.json",R+"/README.md",".github/workflows/hia-main3908-exp-native.yml"],other_original_files_unchanged:58},"distinguish original61 snapshot from explicit three-file activation successor");
 E.json(h,["native_gate_activation"],activation,"exact full current activation and actual SOURCE receipt",true);done(h);
 for(const prefix of ["tools/current_runtime/main3908_exp_production_callers_v1","tools/current_runtime/main3908_exp_direct_helper_v1"]){
  const s=get(prefix+"/contract.json");need(JSON.parse(s.raw).execution_enabled===false,"independent scalar/private qualification stays disabled");
  E.json(s,["native_contract"],np,"independent pending suite follows exact native SOURCE identity");
  E.json(s,["application_contract"],ap,"independent pending suite follows exact application SOURCE identity");
  done(s);
 }
 need(out.length===14,"exact fourteen current core afterimages");
 return {schema:"heptatorch.main3908.exact-automatic-activation.core-generation.v1",scope:"SOURCE_ONLY",original_Half_publication:activation.original_Half_SOURCE_publication,outputs:out,activation,native_executed:false,Torch_executed:false,numerical_qualification:false};
}