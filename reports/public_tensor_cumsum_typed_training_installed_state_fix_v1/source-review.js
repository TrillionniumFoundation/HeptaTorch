"use strict";
function createInstalledActiveGateSourceReview(U) {
  const id=x=>U.identity(x), pair=x=>{const p=id(x);return {bytes:p.bytes,sha256:p.sha256};};
  const json=x=>JSON.stringify(x,null,2)+"\n";
  const clone=x=>Array.isArray(x)?x.map(clone):x&&typeof x==="object"?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,clone(v)])):x;
  const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
  const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
  const py=x=>json(sort(x));
  const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
  function body(raw,name){
    const lines=raw.split("\n"),i=lines.findIndex(x=>x.startsWith("def "+name+"("));
    if(i<0)throw Error("missing complete function "+name);let j=i+1;
    while(j<lines.length&&(!lines[j].trim()||/^\s/.test(lines[j])||lines[j].startsWith("#")))j++;
    return lines.slice(i,j).join("\n").trimEnd()+"\n";
  }
  async function review(I,read,capture){
    const checks=[],reads=[],R={},all=new Map();let result;
    const need=(label,ok,detail=null)=>{checks.push({label,passed:!!ok,detail});if(!ok)throw Error(label);};
    const has=(label,raw,parts)=>{for(const [i,p]of parts.entries())need(label+":"+i,raw.includes(p));};
    try{
      need("fixed SOURCE-only scope",I.schema==="heptatorch.cumsum-typed.installed-active-fix-source-input.v1"&&I.actual_CPython===false&&I.actual_native===false&&I.actual_Torch===false&&I.original_population_reexecuted===false);
      need("published original retained",I.original_publication==="02c522f9b7796d351cf759c983c455de565e5c60");
      for(const row of I.inputs){
        const receipt={ordinal:reads.length,requested:row.pin,roles:row.roles,returned:null};reads.push(receipt);
        const raw=await read(row.pin);need("full input "+receipt.ordinal,typeof raw==="string"&&eq(id(raw),row.pin));
        receipt.returned=id(raw);need("unique input "+receipt.ordinal,!all.has(row.pin.blob_sha));all.set(row.pin.blob_sha,raw);
      }
      for(const[role,sha]of Object.entries(I.roles)){need("bound role "+role,all.has(sha));R[role]=all.get(sha);}
      const J=k=>JSON.parse(R[k]),D=J("derivation"),P=J("public_contract"),oldC=J("contract_before"),C=J("contract_after"),N=J("native_template"),S=J("spec"),pending=J("pending"),M=J("installation_map");
      need("four exact paths",eq(D.files.map(f=>f.path),I.changed_production_paths));
      const inverses=[];let edits=0;
      for(const f of D.files){
        need("full original "+f.path,all.get(f.before.blob_sha)===f.before.complete_utf8&&eq(id(f.before.complete_utf8),pin(f.before)));
        need("full candidate "+f.path,all.get(f.after.blob_sha)===f.after.complete_utf8&&eq(id(f.after.complete_utf8),pin(f.after)));
        let raw=f.before.complete_utf8;
        if(f.kind==="ordered-text"){
          for(const[eidx,e]of f.ordered_edits.entries()){
            need("forward text "+f.path+":"+eidx,raw.slice(e.offset_before_edit,e.offset_before_edit+e.before.length)===e.before);
            raw=raw.slice(0,e.offset_before_edit)+e.after+raw.slice(e.offset_before_edit+e.before.length);
          }
          need("whole forward "+f.path,raw===f.after.complete_utf8);
          for(const[eidx,e]of [...f.ordered_edits].reverse().entries()){
            need("inverse text "+f.path+":"+eidx,raw.slice(e.offset_before_edit,e.offset_before_edit+e.after.length)===e.after);
            raw=raw.slice(0,e.offset_before_edit)+e.before+raw.slice(e.offset_before_edit+e.after.length);
          }
        }else{
          need("exact JSON edit mode",f.kind==="JSON-field");let value=JSON.parse(raw);
          for(const[eidx,e]of f.ordered_edits.entries()){let x=value;for(const k of e.path.slice(0,-1))x=x[k];need("JSON forward "+eidx,eq(x[e.path.at(-1)],e.before));x[e.path.at(-1)]=e.after;}
          need("whole JSON forward",json(value)===f.after.complete_utf8);
          for(const[eidx,e]of [...f.ordered_edits].reverse().entries()){let x=value;for(const k of e.path.slice(0,-1))x=x[k];need("JSON inverse "+eidx,eq(x[e.path.at(-1)],e.after));x[e.path.at(-1)]=e.before;}
          raw=json(value);
        }
        need("complete original restored "+f.path,raw===f.before.complete_utf8);edits+=f.ordered_edits.length;
        inverses.push({path:f.path,before:pin(f.before),after:pin(f.after),edits:f.ordered_edits.length});
      }
      need("all28 edits retained",edits===28);
      const roster=J("original_production_roster").production_files,changed=new Set(D.files.map(f=>f.path));
      for(const r of roster)need("complete original production "+r.path,eq(id(R["old-production:"+r.path]),pin(r)));
      need("exact14 unchanged of18",roster.length===18&&roster.filter(r=>!changed.has(r.path)).length===14);
      const reverse=clone(C);
      for(const role of["image","source_controls"]){
        const path="tests/public_tensor_cumsum_typed_training_v1/"+role+".py",p=id(R[role==="image"?"image_after":"controls_after"]);
        need("contract source closure "+role,eq(C.production_files[path],p)&&eq(C.module_roles[role],{path,...p}));
        reverse.production_files[path]=oldC.production_files[path];reverse.module_roles[role]=oldC.module_roles[role];
      }
      need("all other contract bytes retained",json(reverse)===R.contract_before);
      need("workflow only one contract pin",R.workflow_after===R.workflow_before.replace(pair(R.contract_before).sha256,pair(R.contract_after).sha256)&&R.workflow_before.split(pair(R.contract_before).sha256).length===2);
      need("three SOURCE steps retained",R.workflow_after.split("\n").filter(x=>x.startsWith("      - name:")).length===3);
      const run=/        run: >-\n((?:          [^\n]*\n)+)/.exec(R.workflow_after);
      need("unchanged204byte SOURCE scalar",!!run&&run[1].split("\n").filter(Boolean).map(x=>x.slice(10)).join(" ").length===204);
      for(const n of["check_source.py","run.py"])need("unchanged actual entry "+n,R[n==="run.py"?"gate_run":"gate_checker"]===R["old-production:tests/public_tensor_cumsum_typed_training_v1/"+n]);
      for(const name of["pure_pending","read_native_template"])need("whole unchanged helper "+name,body(R.image_before,name)===body(R.image_after,name));
      need("whole source ABI/caps/body gate retained",R.image_before.slice(R.image_before.indexOf("def load("),R.image_before.indexOf("    installed_raw="))===R.image_after.slice(R.image_after.indexOf("def load("),R.image_after.indexOf("    installed_raw=")));
      has("actual load uses installed native identity",body(R.image_after,"load"),['profile=read_installed_profile(C,source,P,I,candidate)','read_installed_files(C,inputs,package,P,I,profile)','active_identity=profile["native_contract"]','proof=A.admit(Path(I["native_gate"]),repo,active_identity,candidate,template_contract=template)','proof==I["complete_native_admission_report"] and proof["native"]==I["native"]']);
      has("actual recheck keeps same active relation",body(R.image_after,"recheck"),['image["active_native_contract_identity"],image["candidate_source"],template_contract=image["template"]','active_raw==image["active_native_contract_raw"]','read_installed_files(C,env["inputs"],package,P,I,image["installed_profile"])']);
      need("no disabled identity passed as active",!R.image_after.includes('C.identity(native_raw),candidate,template_contract=template')&&!body(R.image_after,"recheck").includes('C.identity(image["native_contract_raw"]),'));
      has("complete23 custody",body(R.image_after,"read_installed_files"),['len(files)==23','set(installation["installed_files"])==set(files)','expected=profile["identity"] if name==DYNAMIC_PROFILE else files[name]','C.whole(package/name,expected)[1]==fact','raw=inputs.read(package/name,expected)','raw==profile["raw"]']);
      has("full dynamic source inverse",body(R.image_after,"read_installed_profile"),['pending["spec"]==C.identity(source_raw)','spec["source"]==candidate','installation["source_pending_runtime_profile"].encode("utf-8")==pending_raw','installation["complete_native_admission"]==C.identity(C.encode(proof))','active_raw==C.encode(expected)','C.encode(inverse)==C.encode(pending)']);
      has("real native fields",R.admit,['allowed = ("native_execution_enabled", "actual_source_qualification", "status")','spec = C.decode(inputs.bind(root / "contract.json", expected_contract))']);
      has("actual active inverse",body(R.image_after,"read_active_native"),['allowed={"native_execution_enabled","actual_source_qualification","status"}','active["status"]=="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED"','native_bytes(inverse)==template_raw']);
      has("producer exact native encoding",R.activation,['json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)','native_contract_bytes(inverse) == template_raw','PACKAGE_SOURCE_TEMPLATE_REMAINS_UNCHANGED']);
      has("producer three field status",R.activation_common,['status="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED"','allowed = ("native_execution_enabled", "actual_source_qualification", "status")']);
      has("real installer active identity",R.installer,['native_raw=inputs.read(native_path)','native_pin=C.identity(native_raw)','proof=A.admit(a.native_gate,a.repository,native_pin,source["source"],','complete_admission=C.identity(proof_raw)','source_pending_runtime_profile=pending.decode(),complete_installed_runtime_profile=active_raw.decode()']);
      has("Runtime exact same binding",R.runtime,['admitter.admit(build, repository, activation["native_contract"],','spec["source"], template_contract=template_raw)']);
      need("fixed installation map exact23/22",M.installed_files===23&&M.static_source_files===22&&M.one_dynamic_installed_profile==="heptatorch/profiles/training-runtime.json"&&eq(M.profile_only_changed_fields,["activation","native"])&&eq(M.native_working_only_changed_fields,["native_execution_enabled","actual_source_qualification","status"]));
      need("complete23 physical source pins",Object.keys(P.installed_package).length===23);
      for(const[name,p]of Object.entries(P.installed_package))need("whole package source "+name,eq(id(R["package-source:"+name]),pin(p)));
      need("source spec chain unchanged",eq(pending.spec,pair(R.spec))&&eq(S.source,N.candidate_source)&&eq(P.candidate_source,S.source)&&pending.activation===null&&pending.native===null);
      need("all actual qualification stays pending",N.native_execution_enabled===false&&N.actual_source_qualification===null&&P.native_execution_enabled===false&&P.actual_native_qualification===null&&C.current_image_binding===null&&C.actual_native_qualification===null&&C.actual_Torch_qualification===null);
      has("real CPython controls are connected",R.gate_checker,['controls=M["source_controls"].run(C,M["population"],M["actions"],M["image"],M["records"],plan,pending)']);
      has("new controls call actual helpers",R.controls_after,['checks.extend(installation_controls(C,I))','image.read_installed_profile(','image.read_installed_files(','image.read_active_native(','image.recheck(','whole=staticmethod(fake_whole)']);
      need("old wrong synthetic three-field name corrected",!R.controls_after.includes('source_publication_commit="b"*40')&&R.controls_after.includes('=={"native_execution_enabled","actual_source_qualification","status"}'));
      for(const m of body(R.controls_before,"run").matchAll(/(?:passed|reject)\("([^"]+)"/g))need("original generated control "+m[1],body(R.controls_after,"run").includes('"'+m[1]+'"'));
      need("old252 comparisons/numerics/Owner untouched",eq(oldC.population,C.population)&&eq(oldC.combined_population,C.combined_population)&&eq(oldC.comparison,C.comparison)&&eq(oldC.original_limits,C.original_limits)&&eq(oldC.required_HIA_bodies,C.required_HIA_bodies));
      const model=models(R,P,need);
      result={schema:"heptatorch.cumsum-typed.installed-active-fix-source-result.v1",status:"PASS_FINITE_SOURCE_AND_EXPLICIT_NON_NATIVE_MODELS",original_publication:I.original_publication,complete_source_checks:checks,source_checks:checks.length,complete_four_file_inverses:inverses,complete_ordered_edits:edits,complete_non_native_models:model,generated_CPython_controls:66,generated_CPython_controls_executed:false,old2017_SOURCE_suite_reexecuted:false,production_changed:4,unchanged_production:14,comparisons_unchanged:252,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,whole_inputs:reads.length,whole_input_bytes:reads.reduce((n,r)=>n+r.returned.bytes,0),complete_source_pin_read_roster:reads};
    }catch(e){result={schema:"heptatorch.cumsum-typed.installed-active-fix-source-result.v1",status:"FAIL_SOURCE_REVIEW",complete_original_error:e instanceof Error?{type:e.name,message:e.message,stack:e.stack}:{type:typeof e,value:e===undefined?{undefined:true}:e},complete_source_checks:checks,complete_source_pin_read_roster:reads,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};}
    const raw=json(result);
    await capture({schema:"heptatorch.cumsum-typed.original-return-before-equality.v1",complete_original_return:result,complete_original_return_raw:raw,complete_source_pin_read_roster:reads,source_SDK_raw_responses_retained_by_this_reviewer:false});
    if(result.status==="FAIL_SOURCE_REVIEW")throw {complete_original_return:result};
    return result;
  }
  return Object.freeze({review});

  function models(R,P,need){
    const cases=[],dynamic="heptatorch/profiles/training-runtime.json",sp="heptatorch/profiles/training-source-spec.json";
    const F=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],nativeStatus="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED";
    const reject=condition=>{throw {schema:"EXPLICIT_NON_NATIVE_MODEL_REJECTION",condition};};
    const requireModel=(ok,condition)=>{if(!ok)reject(condition);};
    function fixture(){
      const source=JSON.parse(R.spec).source,native=pair("NON_NATIVE synthetic image");
      const template=JSON.parse(R.native_template);
      const active={...template,native_execution_enabled:true,actual_source_qualification:{NON_NATIVE:"synthetic only, never actual evidence"},status:nativeStatus};
      const working=json(active),workingIdentity=pair(working);
      const proof={schema:"heptatorch.training-unified.public-native-admission.v1",status:"PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY",source,native,complete_gate_report:pair("NON_NATIVE gate"),Module_application_qualified:false,Optimizer_application_qualified:false,Training_application_qualified:false,old_image_qualification_transferred:false};
      const completeAdmission=pair(py(proof)),pending=JSON.parse(R.pending);
      const runtime={...pending,activation:{schema:"heptatorch.public.training3963.activation.v1",status:"ADMITTED_UNIFIED3963_LOWLEVEL_TRAINING_UNEXECUTED",source,native_contract:workingIdentity,complete_gate_report:proof.complete_gate_report,complete_admission:completeAdmission,old_image_qualification_transferred:false,Module_application_qualified:false,Optimizer_application_qualified:false},native};
      const activeProfile=py(runtime),memory={},files={};
      for(const name of Object.keys(P.installed_package)){
        const raw=name===dynamic?activeProfile:R["package-source:"+name];
        const physical=Object.fromEntries(F.map(k=>[k,k==="st_size"?id(raw).bytes:17]));
        memory[name]={raw,physical};files[name]={path:name,identity:pair(raw),physical:{...physical}};
      }
      return {public:clone(P),source,native,proof,working,workingIdentity,profileRaw:activeProfile,
        I:{source_pending_runtime_profile:R.pending,complete_installed_runtime_profile:activeProfile,complete_native_admission:completeAdmission,complete_native_admission_report:proof,native,installed_files:files},memory,admissionCalls:[]};
    }
    function profile(f){
      const pending=JSON.parse(R.pending),S=JSON.parse(R.spec),I=f.I;
      requireModel(Object.keys(f.public.installed_package).length===23&&f.public.installed_package[dynamic]&&f.public.installed_package[sp],"exact23");
      requireModel(I.source_pending_runtime_profile===R.pending&&eq(pending.spec,pair(R.spec))&&pending.activation===null&&pending.native===null&&eq(S.source,f.source),"pending/source");
      const actual=JSON.parse(I.complete_installed_runtime_profile),proof=I.complete_native_admission_report;
      requireModel(eq(Object.keys(actual).sort(),Object.keys(pending).sort())&&actual.activation&&typeof actual.activation==="object"&&actual.native&&typeof actual.native==="object","profile fields");
      requireModel(proof.schema==="heptatorch.training-unified.public-native-admission.v1"&&proof.status==="PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY"&&eq(proof.source,f.source)&&eq(proof.native,I.native)&&proof.Module_application_qualified===false&&proof.Optimizer_application_qualified===false&&proof.Training_application_qualified===false&&proof.old_image_qualification_transferred===false&&eq(I.complete_native_admission,pair(py(proof))),"complete proof only");
      const expected={...pending,activation:{schema:"heptatorch.public.training3963.activation.v1",status:"ADMITTED_UNIFIED3963_LOWLEVEL_TRAINING_UNEXECUTED",source:f.source,native_contract:actual.activation.native_contract,complete_gate_report:proof.complete_gate_report,complete_admission:I.complete_native_admission,old_image_qualification_transferred:false,Module_application_qualified:false,Optimizer_application_qualified:false},native:I.native};
      requireModel(py(expected)===I.complete_installed_runtime_profile,"complete two-field afterimage");
      requireModel(py({...actual,activation:null,native:null})===py(pending),"profile inverse");
      return {raw:I.complete_installed_runtime_profile,identity:pair(I.complete_installed_runtime_profile),native_contract:actual.activation.native_contract};
    }
    function files(f,p=profile(f)){
      requireModel(Object.keys(f.public.installed_package).length===23&&eq(Object.keys(f.I.installed_files).sort(),Object.keys(f.public.installed_package).sort()),"all23");
      for(const[name,fact]of Object.entries(f.I.installed_files)){
        const expected=name===dynamic?p.identity:f.public.installed_package[name],stored=f.memory[name];
        requireModel(eq(fact.identity,{bytes:expected.bytes,sha256:expected.sha256})&&eq(pair(stored.raw),fact.identity)&&eq(stored.physical,fact.physical),"whole bytes and all seven fields:"+name);
        if(name===dynamic)requireModel(stored.raw===p.raw,"dynamic literal");
      }
      return true;
    }
    function active(f,expected=f.workingIdentity,raw=f.working){
      requireModel(expected&&eq(Object.keys(expected).sort(),["bytes","sha256"])&&Number.isInteger(expected.bytes)&&expected.bytes>0&&typeof expected.sha256==="string"&&/^[0-9a-f]{64}$/.test(expected.sha256),"active identity pair");
      requireModel(eq(pair(raw),expected),"active exact bytes");
      const a=JSON.parse(raw),t=JSON.parse(R.native_template),allowed=["native_execution_enabled","actual_source_qualification","status"];
      requireModel(eq(Object.keys(a).sort(),Object.keys(t).sort())&&t.native_execution_enabled===false&&t.actual_source_qualification===null&&a.native_execution_enabled===true&&a.actual_source_qualification!==null&&!Array.isArray(a.actual_source_qualification)&&typeof a.actual_source_qualification==="object"&&a.status===nativeStatus&&eq(Object.keys(a).filter(k=>py(a[k])!==py(t[k])).sort(),[...allowed].sort()),"only exact three native activation fields");
      const inverse={...a};for(const k of allowed)inverse[k]=t[k];
      requireModel(json(a)===raw&&json(inverse)===R.native_template,"whole serialized native inverse");
      return raw;
    }
    function recheck(f,p){
      active(f);f.admissionCalls.push({expected_contract:f.workingIdentity,template:pair(R.native_template),source:f.source});
      requireModel(!eq(f.workingIdentity,pair(R.native_template)),"separate native identities");files(f,p);return f.proof;
    }
    function trial(name,operation,expectedReject=false){
      const f=fixture();let thrown=null,value;
      try{value=operation(f);}catch(e){thrown=e;}
      const pass=expectedReject?thrown&&thrown.schema==="EXPLICIT_NON_NATIVE_MODEL_REJECTION":thrown===null&&value!==false;
      cases.push({name,domain:"NON_NATIVE_JAVASCRIPT_CONTRACT_MODEL",expected_rejection:expectedReject,complete_model_thrown_value:thrown,passed:!!pass});
      need("finite model "+name,pass);
    }
    trial("two-field-profile-all23",f=>{const p=profile(f);return files(f,p)&&!eq(p.identity,pair(R.pending));});
    trial("actual-native-three-field-inverse",f=>active(f)===f.working);
    trial("recheck-active-contract-template-distinction",f=>{recheck(f,profile(f));return f.admissionCalls.length===1;});
    trial("exact22-static-one-dynamic",f=>Object.keys(f.public.installed_package).filter(k=>k!==dynamic).length===22);
    for(const name of Object.keys(P.installed_package).filter(k=>k!==dynamic))trial("static-source:"+name,f=>{f.memory[name].raw+="\n";return files(f);},true);
    for(const k of F)trial("dynamic-physical:"+k,f=>{f.memory[dynamic].physical[k]++;return files(f);},true);
    trial("dynamic-byte-change",f=>{f.memory[dynamic].raw+=" ";return files(f);},true);
    trial("pending-literal-change",f=>{f.I.source_pending_runtime_profile+=" ";return profile(f);},true);
    const profileMutations=[
      ["extra",a=>a.extra=true],["schema",a=>a.schema="OTHER"],["spec",a=>a.spec.sha256="0".repeat(64)],
      ["native",a=>a.native.sha256="0".repeat(64)],["source",a=>a.activation.source.sha256="0".repeat(64)],
      ["report",a=>a.activation.complete_gate_report.sha256="0".repeat(64)],["admission",a=>a.activation.complete_admission.sha256="0".repeat(64)],
      ["activation-extra",a=>a.activation.extra=true],["training",a=>a.activation.Module_application_qualified=true]];
    for(const[name,mut]of profileMutations)trial("profile:"+name,f=>{const a=JSON.parse(f.I.complete_installed_runtime_profile);mut(a);f.I.complete_installed_runtime_profile=py(a);return profile(f);},true);
    trial("whole-admission-identity",f=>{f.I.complete_native_admission.sha256="0".repeat(64);return profile(f);},true);
    trial("no-training-qualification",f=>{f.I.complete_native_admission_report.Training_application_qualified=true;return profile(f);},true);
    trial("no-second-dynamic-file",f=>{f.public.installed_package.extra={};return profile(f);},true);
    trial("missing-static-file",f=>{delete f.I.installed_files[Object.keys(P.installed_package).find(k=>k!==dynamic)];return files(f);},true);
    trial("template-identity-not-active",f=>{const a=JSON.parse(f.I.complete_installed_runtime_profile);a.activation.native_contract=pair(R.native_template);f.I.complete_installed_runtime_profile=py(a);return active(f,profile(f).native_contract);},true);
    const nativeMutations=[
      ["fourth-field",a=>a.optimizer_opcodes=[60201]],["limit",a=>a.strict_external_call_limit=32769],["new-key",a=>a.unplanned=true],
      ["source",a=>a.candidate_source.sha256="0".repeat(64)],["status",a=>a.status="OTHER"],
      ["qualification",a=>a.actual_source_qualification=null],["disabled",a=>a.native_execution_enabled=false],["boolean",a=>a.native_execution_enabled=1]];
    for(const[name,mut]of nativeMutations)trial("native:"+name,f=>{const a=JSON.parse(f.working);mut(a);const raw=json(a);return active(f,pair(raw),raw);},true);
    trial("expected-exact-pair",f=>active(f,{...f.workingIdentity,blob_sha:"a".repeat(40)}),true);
    trial("expected-not-bool",f=>active(f,{...f.workingIdentity,bytes:true}),true);
    trial("expected-valid-hash",f=>active(f,{...f.workingIdentity,sha256:"BAD"}),true);
    trial("disabled-native-bytes",f=>active(f,pair(R.native_template),R.native_template),true);
    trial("native-inverse-key-order",f=>{const a=JSON.parse(f.working),raw=json(Object.fromEntries(Object.entries(a).reverse()));return active(f,pair(raw),raw);},true);
    trial("recheck-active-mutated",f=>{const p=profile(f);f.working+=" ";return recheck(f,p);},true);
    trial("active-mutated-before-admission",f=>{const p=profile(f);f.working+=" ";try{recheck(f,p);}catch(e){return e.schema==="EXPLICIT_NON_NATIVE_MODEL_REJECTION"&&f.admissionCalls.length===0;}return false;});
    trial("recheck-dynamic-mutated",f=>{const p=profile(f);f.memory[dynamic].raw+=" ";return recheck(f,p);},true);
    trial("recheck-static-mutated",f=>{const p=profile(f);f.memory[Object.keys(P.installed_package).find(k=>k!==dynamic)].raw+=" ";return recheck(f,p);},true);
    need("66 explicit models only",cases.length===66);
    const base=fixture(),p=profile(base);
    need("old published identity assumptions both false",!eq(p.identity,pair(R.pending))&&!eq(base.workingIdentity,pair(R.native_template)));
    return {schema:"heptatorch.cumsum-typed.explicit-contract-models.v1",cases:cases.length,complete_cases:cases,
      complete_synthetic_base:{domain:"NON_NATIVE_NOT_ACTUAL_RECEIPTS",source_pending_profile:R.pending,installed_profile:p.raw,
        immutable_native_template:R.native_template,synthetic_active_native:base.working,proof:base.proof,
        complete_installed_fake_physical_records:base.I.installed_files},
      original_source_counterexample:{published_profile_predicate:false,published_expected_native_contract_predicate:false,actual_execution_failure_observed:false},
      actual_CPython:false,actual_native:false,actual_Torch:false,original_installer_or_admit_not_executed:true};
  }

}
