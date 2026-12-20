function reviewSubFinalIntegration(input, S, U, G) {
  "use strict";
  const checks = [], observations = [];
  function need(ok, label, evidence) {
    const row = {ordinal: checks.length, label, pass: !!ok};
    if (evidence !== undefined) row.evidence = evidence;
    checks.push(row);
    if (!ok) {
      const error = new Error("Sub integration independent SOURCE review: " + label);
      error.complete_checks = checks;
      throw error;
    }
  }
  const canonical = value => {
    if (value === null || typeof value !== "object") return JSON.stringify(value);
    if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
    return "{" + Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+canonical(value[k])).join(",") + "}";
  };
  const same = (a,b) => canonical(a) === canonical(b);
  const identity = s => U.identity(s);
  const has = (s, x, label) => need(s.includes(x), label);
  const count = (s,x) => s.split(x).length-1;
  function sequence(s, values, label) {
    let at=0;
    for (const v of values) {
      const found=s.indexOf(v,at);
      need(found>=at,label+" / "+v);
      at=found+v.length;
    }
  }
  function whole(raw,pin,label) {
    need(typeof raw==="string",label+" complete text");
    const id=identity(raw);
    need(id.bytes===pin.bytes && id.sha256===pin.sha256,label+" exact complete bytes and SHA256",id);
    if(pin.blob_sha)need(G(raw,U)===pin.blob_sha,label+" exact Git blob identity");
    return raw;
  }
  for(const row of input.sources)whole(S[row.alias],row,"source/"+row.alias);
  need(new Set(input.sources.map(r=>r.alias)).size===input.sources.length,"all source aliases unique");
  const fixed=JSON.parse(S["author-fixed-input"]);
  const roster=JSON.parse(S["current-roster"]);
  const absMap=JSON.parse(S["abs-inputmap"]).complete_production_sources;
  need(fixed.source_parent_publication===input.parent_publication
    && fixed.source_parent_publication==="083f40522eb8d0913e22e1f9e035ec594739596e"
    && roster.parent_publication===input.parent_publication,"complete exact published Abs parent");
  function assemble(role) {
    const manifest=JSON.parse(S[role+"-storage"]);
    let byte=0,chars=0;
    const parts=[];
    for(const row of manifest.parts){
      need(row.ordinal===parts.length && row.byte_offset===byte
        && row.character_offset===chars && row.character_end===chars+row.characters,
        role+" continuous original byte and character offsets "+row.ordinal);
      const raw=whole(S[role+"-part-"+row.ordinal],row,role+" complete part "+row.ordinal);
      need(raw.length===row.characters && row.bytes<=900000,role+" original bounded complete part "+row.ordinal);
      parts.push(raw);byte+=row.bytes;chars+=row.characters;
    }
    const raw=parts.join("");
    need(chars===manifest.whole_characters && raw.length===chars
      && byte===manifest.whole.bytes,role+" exact total without dropping Unicode bytes");
    whole(raw,manifest.whole,role+" reconstructed complete text");
    return {raw,value:JSON.parse(raw),manifest};
  }
  const ledger=assemble("ledger"),lineage=assemble("lineage");
  const C={},B={},byPath=Object.fromEntries(roster.files.map(row=>[row.path,row]));
  need(roster.files.length===26 && Object.keys(byPath).length===26,"all26 unique production paths");
  for(const row of roster.files){
    const raw=row.path.endsWith("/source-derivations.json")?lineage.raw:S["current:"+row.path];
    C[row.path]=whole(raw,row,"production/"+row.path);
    need(same(fixed.current_sources[row.path],{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),
      "fixed integration input names same whole production "+row.path);
  }
  const F="tests/public_tensor_autograd_main3908_frontend_v1/";
  const R="tests/public_tensor_autograd_main3908_reference_v1/";
  const P="tools/public_tensor_autograd_main3908_frontend_v1/";
  const API=P+"package/heptatorch/tensors.py";
  const PROFILE=P+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json";
  function transform(before,after,edits,label) {
    let work=before;
    for(const [n,e]of edits.entries()){
      need(Number.isSafeInteger(e.offset)&&e.offset>=0
        && typeof e.before==="string" && typeof e.after==="string"
        && work.slice(e.offset,e.offset+e.before.length)===e.before,
        label+" exact forward coordinate "+n);
      work=work.slice(0,e.offset)+e.after+work.slice(e.offset+e.before.length);
    }
    need(work===after,label+" complete forward bytes");
    for(let n=edits.length-1;n>=0;n--){
      const e=edits[n];
      need(work.slice(e.offset,e.offset+e.after.length)===e.after,label+" exact inverse coordinate "+n);
      work=work.slice(0,e.offset)+e.before+work.slice(e.offset+e.after.length);
    }
    need(work===before,label+" complete inverse bytes");
  }
  const transforms=[];
  for(const [path,row]of Object.entries(ledger.value.complete_file_derivations)){
    let parent=C[path];
    for(let n=row.complete_edits.length-1;n>=0;n--){
      const e=row.complete_edits[n];
      need(parent.slice(e.offset,e.offset+e.after.length)===e.after,
        "derive complete Abs beforeimage "+path+" / "+n);
      parent=parent.slice(0,e.offset)+e.before+parent.slice(e.offset+e.after.length);
    }
    B[path]=whole(parent,fixed.parent_sources[path],"complete reconstructed Abs/"+path);
    need(same(fixed.parent_sources[path],absMap[path]),"beforeimage equals previously independent-bound Abs map "+path);
    need(same(identity(parent),row.parent_identity)&&same(identity(C[path]),row.current_identity)
      &&row.whole_forward_and_inverse===true,"whole derivation identities "+path);
    transform(parent,C[path],row.complete_edits,path);
    transforms.push({path,parent:fixed.parent_sources[path],current:fixed.current_sources[path],
      edits:row.complete_edits.length,complete_forward_and_inverse:true});
  }
  need(transforms.length===24 && transforms.reduce((n,r)=>n+r.edits,0)===88,
    "exact24 changed existing sources and88 complete edits");
  need(Object.keys(C).filter(p=>!Object.hasOwn(B,p)).sort().join("\n")
    ===[P+"sub-extension.json",F+"sub_source.py"].sort().join("\n"),
    "only two new production paths");
  const cp=JSON.parse(S["component-peer-result"]),cut=JSON.parse(S["component-source-cut"]);
  const extension=JSON.parse(C[P+"sub-extension.json"]);
  need(cp.status==="PASS_INDEPENDENT_COMPLETE_SUB_COMPONENT_SOURCE_REVIEW" && cp.checks===3783,
    "reuse completed independent component result without re-executing its mathematics");
  need(cp.parent_publication===input.parent_publication && cp.scope.actual_HIA_native_executed===false
    && cp.scope.actual_Python_executed===false && cp.scope.actual_Torch_executed===false,
    "component evidence remains SOURCE only");
  need(same(extension.complete_current_HIA_source,cut),
    "entire180-function34-module source evidence is exactly the independently reviewed component");
  need(extension.complete_parent_API===B[API]
    && extension.complete_parent_profile===B[PROFILE]
    && extension.complete_current_profile===C[PROFILE]
    && extension.complete_parent_fixture===B[F+"autograd-fixtures.json"],
    "extension whole beforeimages and current profile equal exact published and candidate files");
  for(const [key,path]of [["current_API_identity",API],["current_profile_identity",PROFILE],
    ["current_fixture_identity",F+"autograd-fixtures.json"]])
    need(same(extension[key],identity(C[path])),"entire fixed component retained "+key);
  need(same(extension.source_component_ready,fixed.component_inputs.component_ready)
    && same(extension.source_component_review,fixed.component_inputs.component_review)
    && same(extension.fixture_arithmetic_review,fixed.component_inputs.fixture_review),
    "component provenance references retained; original replay ordering history is not a new execution");
  const fixtureRaw=C[F+"autograd-fixtures.json"],fixture=JSON.parse(fixtureRaw);
  const parentFixture=JSON.parse(B[F+"autograd-fixtures.json"]);
  need(fixtureRaw===C[R+"fixtures.json"],"native and reference entire fixture bytes equal");
  need(fixture.cases.length===56 && parentFixture.cases.length===48
    &&same(fixture.cases.slice(0,48),parentFixture.cases)
    &&same(fixture.host_rejections.slice(0,20),parentFixture.host_rejections),
    "all original48 cases and20 host boundaries preserved");
  for(const k of Object.keys(parentFixture).filter(k=>!["cases","host_rejections"].includes(k)))
    need(same(fixture[k],parentFixture[k]),"complete unchanged original fixture obligation "+k);
  const all=fixture.cases.flatMap(c=>c.actions),newActions=fixture.cases.slice(48).flatMap(c=>c.actions);
  const population={cases:fixture.cases.length,actions:all.length,
    action_captures:all.filter(a=>a.expected!==undefined&&a.expected!==null).length,
    lifetime_captures:2,captures:all.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,
    grad_actions:all.filter(a=>a.op==="grad").length,
    host_refusals:fixture.host_rejections.length,
    native_refusals:all.filter(a=>Object.hasOwn(a,"native_status")).length,
    new_cases:8,new_actions:newActions.length,
    new_captures:newActions.filter(a=>a.expected!==undefined&&a.expected!==null).length,
    new_grad_actions:newActions.filter(a=>a.op==="grad").length};
  need(same(population,{cases:56,actions:734,action_captures:400,lifetime_captures:2,captures:402,
    grad_actions:138,host_refusals:26,native_refusals:7,new_cases:8,new_actions:126,new_captures:68,new_grad_actions:25}),
    "complete fixture population independently recomputed, including two original lifetime captures",population);
  need(same(all.filter(a=>Object.hasOwn(a,"native_status")).map(a=>a.native_status),[5,2,5,2,2,10,2]),
    "all original statuses retained and single new shape status exactly2");
  need(same(newActions.filter(a=>a.op==="sub_refusal").map(a=>[a.native_status,a.torch_exception,a.complete_Owner_rollback]),
    [[2,"RuntimeError",true]]),"exact native/reference shape refusal and full Owner obligation");
  need(JSON.parse(S["original-baseline"]).cases.length===8
    &&same(identity(S["original-baseline"]),extension.baseline_fixture_identity),
    "all8 original baseline cases remain separately fixed");
  const finalZero=fixtureRaw.match(/(?<![\w.])\-0\.0(?![\w.])/g)||[];
  const oldZero=B[F+"autograd-fixtures.json"].match(/(?<![\w.])\-0\.0(?![\w.])/g)||[];
  need(finalZero.length-oldZero.length===31,"raw fixture retains all31 new negative-zero numeric lexemes");
  const sub=C[F+"sub_source.py"],abs=C[F+"abs_source.py"],neg=C[F+"neg_source.py"],lin=C[F+"source_lineage.py"];
  const check=C[F+"check.py"],getw=C[F+"getw_source_controls.py"];
  for(const text of [
    'previous.transform(c, parent_api, current_api, extension["complete_API_edits"])',
    'previous.transform(c, parent_profile, current_profile.decode("ascii"),',
    'previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii", "strict"),',
    'and c.decode(current_profile) == spec',
    'and all(after[key] == value for key, value in before.items())',
    'retained == dict(Tensor=30, Runtime=40, NativeError=2)',
    'record, = self._exchange_locked([(2, 2, left._handle, right._handle)])',
    'primary.add_note("sub metadata failure cleanup: "',
    'previous.expected_words(c, action["expected"])',
    'and hia["scope"]["whole_transitive_closure_claimed"] is False',
    'and plan["predicted_external_call_sites"] < 32768',
    'outside == hia["unexpanded_unchanged_callees"]'])
      has(sub,text,"new source checker retains precise whole-source boundary: "+text);
  for(const [name,raw]of [["check",check],["getw controls",getw]]){
    sequence(raw,["subtraction = sub_guard.bind(","absolute = abs_guard.bind(","negation = neg_guard.bind("],
      "explicit source layer order "+name);
    has(raw,'absolute=absolute, subtraction=subtraction)',"Neg receives complete Sub and Abs proof: "+name);
    need(count(raw,'subtraction=subtraction')===(name==="check"?3:4),
      "all expected Sub proof call sites, including original325 refusal: "+name);
  }
  for(const [name,raw]of [["Abs",abs],["Neg",neg],["historical lineage",lin]]){
    has(raw,'subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"',
      name+" exact proof schema");
    has(raw,'subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]',
      name+" binds full current source extension");
    has(raw,'subtraction["complete_parent_API"].encode("ascii", "strict")',name+" whole API beforeimage");
    has(raw,'subtraction["complete_parent_profile"].encode("ascii", "strict")',name+" whole profile beforeimage");
  }
  sequence(neg,['if subtraction is not None:', 'if absolute is not None:'],
    "Neg independently validates current Sub before Abs projection");
  sequence(lin,['if subtraction is not None:', 'if absolute is not None:', 'if negation is not None:',
    'current_api == core["complete_current_API"].encode("utf-8")'],
    "all original core gates follow exact Sub, Abs, Neg beforeimages");
  has(abs,'fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")',
    "Abs receives complete48 raw fixture with signed zeros");
  has(neg,'fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")',
    "Neg first receives full48 fixture then original40 projection");
  has(check,'api = lineage_proof["original_api"].encode("utf-8")',"all original source gates use explicit verified historical API");
  has(getw,'"all326 exact substitutions reach unchanged getw"',"original326 getw negative refusal preserved");
  has(getw,'c.need(sum(len(item["replacements"]) for item in inverse) == 325,',"original325-site negative unchanged");
  function topFunction(text,name){
    const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(text);
    need(!!m,"complete original Python definition exists "+name);
    const next=/^def [A-Za-z_][A-Za-z0-9_]*\(/m.exec(text.slice(m.index+m[0].length));
    return text.slice(m.index,next?m.index+m[0].length+next.index:text.length);
  }
  const unchangedHelpers=[];
  for(const path of [F+"neg_source.py",F+"source_lineage.py"]){
    const names=[...B[path].matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)].map(m=>m[1]).filter(n=>n!=="bind");
    for(const n of names){const a=topFunction(B[path],n),b=topFunction(C[path],n);
      need(a===b,"unchanged complete prior helper "+path+"::"+n);
      unchangedHelpers.push({path,name:n,identity:identity(b)});
    }
  }
  const currentLineage=lineage.value,oldLineage=JSON.parse(B[P+"source-derivations.json"]);
  need(currentLineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations
    &&same(currentLineage.parent_source_derivations_identity,oldLineage.parent_source_derivations_identity),
    "entire original21/journal historical record unchanged");
  const hist=currentLineage.current3908_integration.complete_file_rebindings;
  const oldHist=oldLineage.current3908_integration.complete_file_rebindings;
  need(Object.keys(hist).length===21 &&same(Object.keys(hist),Object.keys(oldHist)),
    "all21 historical source rows and order retained");
  const historicalRows=[];
  for(const [key,row]of Object.entries(hist)){
    const old=oldHist[key];
    need(row.path===old.path&&row.complete_parent===old.complete_parent
      &&same(row.parent_identity,old.parent_identity),"complete historical parent retained "+key);
    need(same(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits),
      "all original historical edit entries unchanged "+key);
    const delta=row.complete_edits.slice(old.complete_edits.length);
    transform(old.complete_current,row.complete_current,delta,"historical new delta "+key);
    need(same(identity(row.complete_current),row.current_identity),"whole historical current text identity "+key);
    if(Object.hasOwn(C,row.path))need(row.complete_current===C[row.path],"historical current row binds actual new production "+key);
    else need(same(row,old),"unchanged historical row whole object "+key);
    historicalRows.push({historical_path:key,current_path:row.path,appended_edits:delta.length,
      current:row.current_identity,prior:old.current_identity});
  }
  need(historicalRows.filter(r=>r.appended_edits).length===12,"exact12 updated history rows, original9 retained");
  const oldInt={...oldLineage.current3908_integration},newInt={...currentLineage.current3908_integration};
  delete oldInt.complete_file_rebindings;delete newInt.complete_file_rebindings;
  need(same(oldInt,newInt),"all original current3908 core, Owner and getw lineage metadata unchanged");
  need(same(currentLineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation),
    "entire original warning observation lineage unchanged");
  const obs=C[F+"observe.py"],wire=C[F+"readback.py"],ref=C[R+"reference.py"],read=C[R+"read.py"],qual=C[F+"qualify.py"];
  for(const [name,raw]of [["native",obs],["reference",ref]]){
    sequence(raw,['elif op == "sub":','action["method"] in ("operator", "method")',
      'objects[action["left"]] - objects[action["right"]]',
      'else objects[action["left"]].sub(objects[action["right"]]))',
      'elif op == "mul":'],"actual ordinary subtraction action "+name);
    has(raw,'elif op == "sub_refusal":',"explicit subtraction refusal "+name);
  }
  sequence(obs,['elif op == "sub_refusal":','before = runtime._session.owner()',
    'before_path.write_bytes(before["bytes"])','unexpected = objects[action["left"]].sub(objects[action["right"]])',
    'error.status == 2 and error.opcodes == (2,)','after = runtime._session.owner()',
    'after_path.write_bytes(after["bytes"])','c.need(before == after,'],
    "native actual error and complete original Owner byte rollback");
  has(obs,'unexpected.close()\n                    raise ValueError("incompatible subtraction unexpectedly succeeded")',
    "unexpected native success explicitly released and rejected");
  sequence(wire,['elif op == "sub":','cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label)',
    'cursor.query(handle, action["expected"], label + "/sub-metadata")',
    'roles[action["id"]] = tokens[action["id"]] = handle','live.add(handle)'],
    "pure native stream subtraction handle and metadata binding");
  has(wire,'words[1] in (1, 2, 3) and words[2] in active and words[3] in active',
    "native record parser admits exact three binary codes and active handles");
  has(wire,'or (opcode == 2 and words[1] in (2, 3) and status == 2)',
    "only exact same binary status2 shape refusals added");
  sequence(wire,['elif op == "sub_refusal":','cursor.take((2, 2, roles[action["left"]], roles[action["right"]]), label, status=2)',
    'event["native_refusal"]["status"] == 2','event["native_refusal"]["opcodes"] == [2]',
    'before == after and first == event["Owner_before"]["complete_file"]',
    'descriptor == event["Owner_after"]["descriptor"]',
    'descriptor["length"] == len(before) and descriptor["live"] == 1',
    'event["complete_Owner_equal"] is True'],
    "independent subtraction rejection binds every complete Owner field");
  const addedHosts=fixture.host_rejections.slice(20).map(x=>x.name);
  need(same(addedHosts,["non_tensor_sub","non_tensor_sub_operator","closed_sub_left","closed_sub_right",
    "cross_Owner_sub","closed_sub_operator"]),"all six fixed host refusals exact order");
  for(const name of addedHosts)need(count(obs,'host_refusal("'+name+'",')===1,"each actual host refusal occurs once "+name);
  for(const s of ['for row in host[20:24]:','host[24]["native_frames_before"] == host[24]["native_frames_after"] == [primary.at, secondary.at]',
    'host[25]["native_frames_before"] == host[25]["native_frames_after"] == [primary.at]'])
    has(wire,s,"all added host boundaries prove complete unchanged native cursors");
  sequence(ref,['elif op == "sub_refusal":','before = leaf_bindings(objects)',
    'objects[action["left"]].sub(objects[action["right"]])',
    'type(error).__name__ == "RuntimeError"','after = leaf_bindings(objects)',
    'C.need(before == after,'],"actual pinned Torch operation and complete leaf rollback");
  sequence(read,['elif action["op"] == "sub_refusal":','error["type"] == action["torch_exception"] == "RuntimeError"',
    'type(error["message"]) is str and error["message"]',
    'event["complete_leaf_bindings_equal"] is True',
    'event["complete_leaf_bindings_before"] == event["complete_leaf_bindings_after"]',
    'exceptions.append(error)'],"independent complete reference refusal");
  const preservedFns=[];
  for(const [path,names]of [
    [F+"observe.py",["expected_binary"]],
    [F+"readback.py",["expected_binary"]],
    [R+"reference.py",["expected_binary","verify_gradient_access","observed_gradient","full_tensor"]],
    [R+"read.py",["expected_binary","verify_gradient_access","read_gradient_access","observation"]]]){
    for(const name of names){
      const before=topFunction(B[path],name),after=topFunction(C[path],name);
      need(before===after,"whole existing raw-value or warning helper unchanged "+path+"::"+name);
      preservedFns.push({path,name,identity:identity(after)});
    }
  }
  need(count(ref,"            gradient = tensor.grad")===1,
    "one actual gradient property read and warning site retained");
  has(read,'if line == b"            gradient = tensor.grad"]',
    "independent reference reader derives actual source warning line");
  has(read,'len(qualification["original_checks"]) == 11',
    "all original private-reference custody predicates retained");
  for(const text of [
    'len(report["cases"]) == len(fixture["cases"]) == 56',
    'report["complete_cases"] == 56 and report["complete_actions"] == 734',
    'len(captures) == report["complete_captures"] == 402',
    'report["actual_semantic_refusals"] == exceptions and len(exceptions) == 7,'])
    has(read,text,"exact complete reference population "+text);
  for(const text of ['actual_complete_math_cases=112, actual_fixture_actions=1468',
    'actual_native_refusals=14, actual_public_observations=804',
    'actual_native_sessions=3, actual_native_refusals=7',
    'len(captures) == len(expected_raw_captures) == 402'])
    has(wire,text,"exact two-image native readback population "+text);
  for(const text of ['current["actual_complete_math_cases"] == 112 and current["actual_fixture_actions"] == 1468',
    'current["actual_public_observations"] == 804 and current["actual_native_refusals"] == 14',
    'len(refs) == 402','len(captures) == 402 and received["actual_native_refusals"] == 7',
    'actual_native_observations=804, actual_reference_observations=402,',
    'original_baseline_cases=16, autograd_cases=112,'])
    has(qual,text,"qualifier exact unrelaxed population "+text);
  const contract=JSON.parse(C[P+"contract.json"]),oldContract=JSON.parse(B[P+"contract.json"]);
  const pkg=JSON.parse(C[P+"package-contract.json"]),oldPkg=JSON.parse(B[P+"package-contract.json"]);
  const rc=JSON.parse(C[R+"source-contract.json"]),oldRC=JSON.parse(B[R+"source-contract.json"]);
  for(const k of ["source","native","Owner","process_owner","process_owner_origin","environment",
    "qualification_seconds","cleanup_seconds","unchanged_native_limits","unchanged_public_frame_limits",
    "dependency_checkouts","planned_original_builds","planned_original_baseline","planned_complete_execution",
    "current_four_argument_Owner_ABI","getw_provider_source_repair"])
    need(same(contract[k],oldContract[k]),"complete native/Owner/process/resource obligation unchanged "+k);
  for(const k of ["actual_native_autograd_executed","actual_Torch_reference_executed","full_frontend_qualified",
    "public_Tensor_API_executed","canonical_default_changed","global_coverage_counts_changed"])
    need(contract[k]===false && oldContract[k]===false,"no source-to-actual qualification upgrade "+k);
  need(same(contract.planned_finite_application.native_validation_refusals_per_side,[5,2,5,2,2,10,2])
    &&contract.planned_finite_application.autograd_cases_per_side===56
    &&contract.planned_finite_application.fixture_actions_per_side===734
    &&contract.planned_finite_application.public_captures_per_side===402
    &&contract.planned_finite_application.host_only_rejections_per_side===26
    &&contract.planned_finite_application.additional_sub_shape_Owner_rollback_required===true,
    "main contract exact complete fixture and new rollback plan");
  need(contract.planned_finite_application.selected_same_handle_acquires_balanced_per_side===0
    &&contract.planned_finite_application.explicit_non_native_ownership_controls_per_side===12,
    "canonical getter and all12 non-native ownership controls unchanged");
  for(const [path,pin]of Object.entries(contract.production_files)){
    if(Object.hasOwn(C,path))need(same(pin,identity(C[path])),"current whole contract source pin "+path);
    else need(same(pin,oldContract.production_files[path]),"all unchanged source dependency pins retained "+path);
  }
  need(Object.keys(contract.production_files).length===Object.keys(oldContract.production_files).length+2,
    "exactly two new source-owned production dependencies");
  need(pkg.installed_files===11 && Object.keys(pkg.installed_package).length===11,
    "package installed_files count and complete installed_package map agree");
  for(const [path,pin]of Object.entries(contract.installed_package)){
    const full=P+"package/"+path;
    if(Object.hasOwn(C,full))need(same(pin,identity(C[full])),"new installed whole API/profile "+path);
    else need(same(pin,oldContract.installed_package[path]),"old installed native/session/journal helper whole pin "+path);
    need(same(pin,pkg.installed_package[path]),"package contract exact installed file "+path);
  }
  for(const [path,pin]of Object.entries(rc.complete_reference_files)){
    if(Object.hasOwn(C,path))need(same(pin,identity(C[path])),"whole reference consumer source pin "+path);
    else need(same(pin,oldRC.complete_reference_files[path]),"unchanged reference file pin "+path);
  }
  for(const key of ["complete_original_sources","pinned_Torch","reference_execution","public_fields",
    "native_public_ownership_not_Python_reference_counts","local_gradient_warning_observation"])
    need(same(rc[key],oldRC[key]),"complete original reference protocol/custody/warning obligation "+key);
  need(same(contract.local_gradient_warning_observation.policy,oldContract.local_gradient_warning_observation.policy)
    &&same(contract.local_gradient_warning_observation.source_controls,identity(S["original-warning-controls"])),
    "same original warning policy and complete14030-byte controls");
  const commonPin=identity(C[R+"common.py"]);
  for(const path of [R+"reference.py",R+"read.py",R+"run.py"]){
    need(count(C[path],commonPin.sha256)===1 && !C[path].includes(identity(B[R+"common.py"]).sha256),
      "actual importer binds complete updated reference helper "+path);
  }
  has(C[R+"common.py"],'contract["fixture"]["sha256"] == "'+identity(fixtureRaw).sha256+'"',
    "actual reference helper fixes complete new fixture SHA");
  has(C[R+"common.py"],'contract["fixture"]["bytes"] == 298549',
    "actual reference helper fixes complete new fixture length");
  const ext=contract.subtraction_extension;
  for(const v of [ext,pkg.subtraction_extension,rc.subtraction_extension,currentLineage.subtraction_extension]){
    for(const k of ["source_only","complete_original48_cases_preserved","complete_original8_baseline_preserved",
      "unchanged_Owner_and_HIA","cache_matmul_and_retain_grad_domain_unchanged",
      "original_native_refusals_and_resource_limits_unchanged","actual_raw_values_and_zero_signs_preserved",
      "metadata_failure_releases_new_result_without_replacing_primary_exception",
      "warning_capture_policy_and_helpers_unchanged","original_strict_empty_stderr_unchanged"])
      need(v[k]===true,"complete Sub scope true "+k);
    for(const k of ["native_executed","Torch_executed","CPython_executed","numeric_qualified"])
      need(v[k]===false,"complete Sub actual status remains false "+k);
    need(same(v.source_extension,identity(C[P+"sub-extension.json"]))
      &&same(v.source_checker,identity(sub))&&v.additional_cases===8&&v.additional_actions===126
      &&v.additional_captures===68&&v.additional_grad_actions===25
      &&v.additional_host_refusals===6&&v.additional_native_shape_refusals===1,
      "same exact Sub source/population scope across all contracts and lineage");
  }
  need(pkg.application_gate_status==="PENDING_ORIGINAL48_PLUS_SUB8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE"
    &&pkg.actual_current_autograd_executed===false,"installed package actual gate remains pending");
  const mainPath=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
  const warningPath=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
  function oneJSONLine(raw,label){
    const m=/^\s*(?:pins|variants) = (\{[^\n]+\})\n?$/.exec(raw);
    need(!!m,label+" exact JSON-only single assignment");
    return JSON.parse(m[1]);
  }
  const mainEdit=ledger.value.complete_file_derivations[mainPath].complete_edits;
  need(mainEdit.length===1,"main workflow has only one whole pin dictionary change");
  const oldPins=oneJSONLine(mainEdit[0].before,"main old pins"),pins=oneJSONLine(mainEdit[0].after,"main current pins");
  need(Object.keys(oldPins).length===48 &&Object.keys(pins).length===50,"main48 old plus2 new source pins");
  for(const [path,pin]of Object.entries(pins)){
    if(Object.hasOwn(C,path))need(same(pin,identity(C[path])),"workflow current whole source "+path);
    else need(same(pin,oldPins[path]),"workflow unchanged source "+path);
  }
  need((C[mainPath].match(/^      - name:/gm)||[]).length===46
    &&(B[mainPath].match(/^      - name:/gm)||[]).length===46,
    "all46 original workflow steps unchanged; branch/path list is not step count");
  const warningEdit=ledger.value.complete_file_derivations[warningPath].complete_edits;
  need(warningEdit.length===1,"warning workflow only whole variant pin dictionary changes");
  const oldVariants=oneJSONLine(warningEdit[0].before,"warning old variants"),
    variants=oneJSONLine(warningEdit[0].after,"warning current variants");
  need(same(variants.main3777,oldVariants.main3777),"original main3777 warning variant exactly unchanged");
  need(variants.main3908.directory===oldVariants.main3908.directory
    && Object.keys(variants.main3908.pins).length===6,"same main3908 warning source entry and six full inputs");
  for(const [path,pin]of Object.entries(variants.main3908.pins)){
    if(Object.hasOwn(C,path))need(same(pin,identity(C[path])),"warning current source pin "+path);
    else need(same(pin,oldVariants.main3908.pins[path])
      &&same(pin,identity(S["original-warning-controls"])),"warning original control source pin "+path);
  }
  need((C[warningPath].match(/^      - name:/gm)||[]).length===3,
    "three original warning workflow steps and always archive unchanged");
  has(C[warningPath],'python3.12 -I -S -B - <<\'PY\'',"same isolated real CPython warning-control command");
  observations.push(
    "This independently reviews source composition and real consumer interfaces; no CPython, HIA, Torch, job log, artifact, saved case or native process was executed or read.",
    "The earlier independent3783 component result is bound as immutable evidence; no old Abs or Sub arithmetic suite is re-executed.",
    "Native and reference expected-value helpers are whole-byte unchanged. The31 new -0.0 fixture tokens remain in raw source; actual values are never normalized.",
    "Whole historical beforeimages are reconstructed from exact current text and reversible edits, then bound to complete prior Git/SHA/length identities in the already reviewed published Abs input map.",
    "The old author component replay check-label completion-order defect concerns evidence replay only. This reviewer does not call that nondeterministic replay; production26 sources are unchanged.",
    "All expected counts describe the future56-case gate, not completed numerical execution.");
  return {
    schema:"heptatorch.public.main3908-sub-integration-independent-peer.v1",
    status:"PASS_COMPLETE_SUB_INTEGRATION_SOURCE_INTERFACES_ONLY",
    parent_publication:input.parent_publication,
    checks:checks.length,complete_checks:checks,
    complete_production_roster:roster.files,
    complete_existing_source_transforms:transforms,
    complete_historical_delta_rows:historicalRows,
    complete_unchanged_source_helpers:unchangedHelpers,
    complete_unchanged_value_and_warning_helpers:preservedFns,
    complete_fixture_population:population,
    original_status_sequence:[5,2,5,2,2,10],current_status_sequence:[5,2,5,2,2,10,2],
    complete_added_host_boundaries:fixture.host_rejections.slice(20),
    component_peer:input.component_peer,component_math_reexecuted:false,
    whole_source_storage:{ledger:ledger.manifest.whole,lineage:lineage.manifest.whole,
      ledger_parts:ledger.manifest.parts.length,lineage_parts:lineage.manifest.parts.length},
    workflow:{main_steps:46,main_source_pins:50,warning_steps:3,warning_variant_source_pins:6,
      original_execution_commands_and_budgets_unchanged:true},
    observations,
    source_only:true,CPython_executed:false,native_executed:false,Torch_executed:false,
    job_logs_read:0,actual_payload_reads:0,production_modified:false,refs_written:false,
    actual_numeric_qualification:false,full_frontend_qualified:false
  };
}
