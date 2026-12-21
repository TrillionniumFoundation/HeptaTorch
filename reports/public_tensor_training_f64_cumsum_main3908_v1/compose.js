function createTrainingF64CumsumSuccessor(U,G){
 const OLD="public_tensor_training_main3908_v1",NEW="public_tensor_training_f64_cumsum_main3908_v1";
 const OP="tools/"+OLD,NP="tools/"+NEW,OT="tests/"+OLD,NT="tests/"+NEW;
 const OW=".github/workflows/hia-public-training3960-native.yml",NW=".github/workflows/hia-public-training3963-native.yml";
 const encode=v=>JSON.stringify(v,null,2)+"\n",copy=v=>JSON.parse(JSON.stringify(v));
 const pair=p=>({bytes:p.bytes,sha256:p.sha256});
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const need=(ok,label)=>{if(!ok)throw Error("3963 public successor: "+label);};
 const newPath=path=>path===OW?NW:path.replace(OLD,NEW);
 const rowsOf=p=>p.rows;
 function replaceAt(raw,offset,before,after,label,edits){
  need(offset>=0&&raw.slice(offset,offset+before.length)===before,"complete edit before "+label);
  edits.push({ordinal:edits.length,offset,before,after,label});
  return raw.slice(0,offset)+after+raw.slice(offset+before.length);
 }
 function changeAll(file,before,after,label,{required=false}={}){
  if(before===after)return 0;
  let start=0,count=0;
  while(true){
   const at=file.raw.indexOf(before,start);if(at<0)break;
   file.raw=replaceAt(file.raw,at,before,after,label+"#"+count,file.edits);
   start=at+after.length;count++;
  }
  need(!required||count>0,"required edit "+label);return count;
 }
 function changeOne(file,before,after,label){
  const at=file.raw.indexOf(before);
  need(at>=0&&file.raw.indexOf(before,at+1)<0,"one complete coordinate "+label);
  file.raw=replaceAt(file.raw,at,before,after,label,file.edits);
 }
 function changeInteger(file,before,after,label){
  if(before===after)return;
  const re=new RegExp("\\b"+before+"\\b","g"),locations=[...file.raw.matchAll(re)].map(m=>m.index);
  for(let i=locations.length-1;i>=0;i--)file.raw=replaceAt(file.raw,locations[i],String(before),String(after),label+"#"+i,file.edits);
 }
 function reverse(file){
  let raw=file.raw;
  for(const e of [...file.edits].reverse()){
   need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse after "+file.path);
   raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);
  }
  need(raw===file.before,"entire inverse "+file.path);
 }
 function methods(raw){
  let cls=null,offset=0;const out=[],outside=[];
  for(const line of raw.split("\n")){
   const c=/^class ([A-Za-z_]\w*)[(:]/.exec(line);
   if(c)cls=c[1];else if(/^[^\s#]/.test(line))cls=null;
   const f=/^    (?:async )?def ([A-Za-z_]\w*)\(/.exec(line);
   if(f)(cls?out:outside).push({class:cls,name:f[1],offset});
   offset+=line.length+1;
  }
  for(let i=0;i<out.length;i++)out[i].text=raw.slice(out[i].offset,i+1<out.length?out[i+1].offset:raw.length);
  return{out,outside};
 }
 async function build(fixed,readWhole,onCapture){
  const checks=[],readRows=[],memo=new Map(),files=new Map(),produced=[];
  const ck=(ok,label)=>{need(ok,label);checks.push({label,pass:true});};
  async function read(pin,label){
   const key=pin.blob_sha;
   if(memo.has(key)){const got=memo.get(key);ck(equal(identity(got),{blob_sha:key,...pair(pin)}),"exact repeated whole pin "+label);return got;}
   const slot=readRows.length;readRows.push(null);
   const textCheck=checks.length;checks.push({label:"complete UTF8 "+label,pass:null});
   const idCheck=checks.length;checks.push({label:"whole source identity "+label,pass:null});
   const raw=await readWhole(pin);
   need(typeof raw==="string",checks[textCheck].label);checks[textCheck].pass=true;
   const actual=identity(raw);need(equal(actual,{blob_sha:key,...pair(pin)}),checks[idCheck].label);checks[idCheck].pass=true;
   readRows[slot]={label,...pin};memo.set(key,raw);return raw;
  }
  function file(path){const f=files.get(path);need(f,"known new file "+path);return f;}
  function add(path,raw,parent=null){need(!files.has(path),"unique new path "+path);files.set(path,{path,raw,before:parent?parent.raw:"",parent:parent?parent.pin:null,edits:[]});return file(path);}
  function pin(path){const f=file(path);return{path,...identity(f.raw)};}
  function json(path){return JSON.parse(file(path).raw);}
  function setJson(path,value,label){
   const f=file(path),raw=encode(value);changeOne(f,f.raw,raw,label);return value;
  }
  ck(fixed.schema==="heptatorch.training-f64-cumsum.fixed-successor-input.v1","fixed input schema");
  const parentIndex=JSON.parse(await read(fixed.parent_public64,"complete repaired current3960 public64"));
  ck(parentIndex.count===64&&parentIndex.rows.length===64,"all64 immediate parent paths");
  const parentRows=rowsOf(parentIndex),parents={};
  for(let i=0;i<parentRows.length;i+=4){
   const batch=parentRows.slice(i,i+4),settled=await Promise.allSettled(batch.map(async p=>[p.path,await read(p,"parent "+p.path)]));
   for(let j=0;j<settled.length;j++){const r=settled[j];if(r.status==="rejected")throw r.reason;parents[r.value[0]]=r.value[1];}
  }
  ck(new Set(parentRows.map(p=>p.path)).size===64,"unique exact parent path census");
  ck(typeof fixed.source_publication==="string"&&/^[0-9a-f]{40}$/.test(fixed.source_publication),
    "one real Root published3963 SOURCE ancestor");
  const sourceInterfaceRaw=await read(fixed.source_interface,"Root complete final3963 v2 SOURCE interface");
  const sourceInterface=JSON.parse(sourceInterfaceRaw);
  ck(sourceInterface.schema==="heptatorch.unified3963.complete-source-interface.v2"
    &&sourceInterface.status==="PASS_COMPLETE_FROZEN_SOURCE_INTERFACE"
    &&sourceInterface.repository==="TrillionniumFoundation/HeptaTorch"
    &&sourceInterface.branch==="hia/continuation-20261215"
    &&sourceInterface.source_storage==="complete64_units_and_fixed_plan_order"
    &&sourceInterface.logical_aggregate_GET===false&&sourceInterface.logical_aggregate_CREATE===false
    &&sourceInterface.duplicate_aggregate_parts_required===false,
    "exact final v2 source storage, no absent aggregate fallback");
  const reconstructionRaw=await read(sourceInterface.aggregate_reconstruction,"Root complete final source reconstruction");
  const reconstruction=JSON.parse(reconstructionRaw);
  ck(reconstruction.schema==="heptatorch.unified3963.strict-unit-source-reconstruction.v1"
    &&reconstruction.aggregate_parts_allowed===false
    &&reconstruction.optional_storage_fallback_allowed===false,
    "one whole64 and fixed definition order reconstruction route");
  const parentInterface=JSON.parse(parents[OP+"/basis/unified-source-native-interface.json"]);
  const parentContract=JSON.parse(parents[OP+"/contract.json"]);
  const parentNative=JSON.parse(parents[OP+"/package/heptatorch/profiles/training-native-source-contract.json"]);
  const consumerRaw=await read(fixed.interface,"complete final3963 SOURCE/native consumer map"),CI=JSON.parse(consumerRaw);
  ck(CI.schema==="heptatorch.unified3963.complete-source-native-consumer-interface.v1"
    &&CI.status==="SOURCE_ONLY_COMPLETE_CONSUMERS_ACTUAL_CPYTHON_NATIVE_PENDING"
    &&CI.actual_CPython===false&&CI.actual_compiler===false&&CI.actual_native===false
    &&CI.actual_Torch===false&&CI.native_execution_enabled===false&&CI.native_image===null
    &&CI.actual_source_qualification===null,"complete frozen SOURCE-only consumer map");
  ck(equal(CI.strict_current_storage.Root_interface,fixed.source_interface)
    &&equal(CI.strict_current_storage.descriptor,sourceInterface.aggregate_reconstruction),
    "consumer map and Root v2 representation refer to identical whole SOURCE descriptors");
  const nativeRaw=await read(CI.complete_contracts.native,"final native template"),N=JSON.parse(nativeRaw);
  const sourceRaw=await read(CI.complete_contracts.source,"final source contract"),S=JSON.parse(sourceRaw);
  const completeInputRaw=await read(CI.complete_SOURCE_input_sets,"complete exact current and ancestor SOURCE input sets");
  const inputSets=JSON.parse(completeInputRaw);
  ck(inputSets.schema==="heptatorch.unified3963.complete-source-input-sets.v1"
    &&inputSets.current_source_report.count===247&&inputSets.unchanged_parent3960_source_report.count===164
    &&inputSets.consumer_source_report.count===18&&inputSets.complete_checkout_closure.count===280
    &&inputSets.actual_CPython===false&&inputSets.actual_native===false&&inputSets.actual_Torch===false,
    "fixed exact SOURCE input populations and no runtime qualification");
  const nativeNames=parentInterface.native_files.map(p=>p.name);
  ck(Object.keys(CI.complete_native_programs).length===14&&nativeNames.length===15,
    "the same fourteen native modules/data and one native contract");
  const nativeFiles=nativeNames.map(name=>({name,...copy(name==="contract.json"
    ?CI.complete_contracts.native:CI.complete_native_programs[name])}));
  const I={
    schema:"heptatorch.unified3963.source-native-public-interface.v2",source_only:true,
    source_namespace:CI.source_namespace,native_namespace:CI.native_namespace,
    source_profile:S.profile,native_profile:N.profile,source:copy(S.source),
    source_contract:copy(CI.complete_contracts.source),source_checker:copy(CI.complete_checkers.source),
    source_manifest:copy(S.manifest),source_plan_manifest:copy(S.complete_plan_manifest),
    whole64_roster:copy(S.source_roster),aggregate_reconstruction:copy(S.aggregate_reconstruction),
    aggregate_storage_mode:S.aggregate_storage_mode,logical_aggregate_GET:false,
    aggregate_parts_required:false,optional_storage_fallback:false,
    Root_source_interface:copy(fixed.source_interface),complete_consumer_interface:copy(fixed.interface),
    complete_SOURCE_input_sets:copy(CI.complete_SOURCE_input_sets),
    native_contract:copy(CI.complete_contracts.native),native_files:nativeFiles,
    counts:copy(S.complete_counts),qualification_probe_counts:copy(S.qualification_only_counts),
    packing_strategy:copy(S.packing_strategy),
    source_report:{schema:CI.reports.source.schema,status:CI.reports.source.status,
      relative_output:"source-report.json",new_fields:Object.keys(CI.source_report_additions),
      original_contract_controls:copy(CI.source_report_additions.current_control_names),
      ancestor_contract_controls:copy(CI.source_report_additions.ancestor_control_names)},
    source_qualification_required:{...copy(parentInterface.source_qualification_required),
      schema:CI.reports.accepted_source_qualification.schema,
      status:CI.reports.accepted_source_qualification.status,candidate_source:copy(S.source)},
    prepare:{...copy(parentInterface.prepare),schema:CI.reports.preparation.schema,
      status:CI.reports.preparation.status,
      report_fields:[...parentInterface.prepare.report_fields,...CI.preparation_report_additions]},
    actual_native_gate:{...copy(parentInterface.actual_native_gate),
      schema:CI.reports.lowlevel.schema,status:CI.reports.lowlevel.status,
      build_schema:CI.reports.build.schema,build_status:CI.reports.build.status,
      regression_population:copy(N.regression_population)},
    qualification:{native_execution_enabled:false,actual_source_qualification:null,
      actual_native_image:null,native_qualification:null,old_image_qualification_transferred:false,
      public_qualification:false},
    source_frozen:true,native_files_frozen:true,actual_CPython_native_Torch_executed:false
  };
  const interfaceRaw=encode(I);
  ck(I.counts.core_functions===3963&&I.counts.native_definitions===3991
    &&I.counts.global_exports===3974&&I.counts.all_calls===44529&&I.counts.external_calls===31933
    &&I.counts.objects===64&&I.qualification_probe_counts.all_calls===44537
    &&I.qualification_probe_counts.external_calls===31940,"Root final corrected-chain complete graph census");
  ck(I.source.bytes===13100707&&I.source.sha256==="7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008",
    "exact final corrected logical source identity; no aggregate GET");
  ck(I.source_namespace!==parentInterface.source_namespace&&I.native_namespace!==parentInterface.native_namespace,
    "distinct source and native namespaces");
  ck(I.native_files.length===15&&new Set(I.native_files.map(p=>p.path)).size===15,
    "complete15 low-level native files");
  ck(equal(pair(I.source),pair(sourceInterface.source))&&I.source_namespace===sourceInterface.source_namespace,
    "public native interface has the exact Root v2 source identity");
  const rootUnitPins=sourceInterface.complete_source_files.filter(p=>p.path.startsWith(I.source_namespace+"/units/"))
    .map(p=>({path:p.path,blob_sha:p.blob_sha,...pair(p)}));
  ck(rootUnitPins.length===64&&Array.isArray(S.complete_units)
    &&equal(S.complete_units.map(p=>({path:p.path,blob_sha:p.blob_sha,...pair(p)})),rootUnitPins),
    "all64 exact current physical unit pins and order shared by Root and SOURCE contract");

  for(let i=0;i<I.native_files.length;i+=4){
   const settled=await Promise.allSettled(I.native_files.slice(i,i+4).map(p=>read(p,"native "+p.name)));
   for(const r of settled)if(r.status==="rejected")throw r.reason;
  }
  await read(I.source_checker,"final source checker");
  ck(N.native_execution_enabled===false&&N.actual_source_qualification===null
    &&equal(N.candidate_source,I.source),"native stays pending and exact");
  ck(equal(N.packing_strategy,I.packing_strategy)&&equal(I.packing_strategy.hard_limits,parentInterface.packing_strategy.hard_limits)&&equal(I.packing_strategy.legacy_heuristic,parentInterface.packing_strategy.legacy_heuristic),"exact new packing policy with all unchanged hard bounds and legacy declarations");
  ck(N.strict_external_call_limit===32768&&N.source_population.candidate_core_functions===3963
    &&N.source_population.external_calls===31933&&N.source_population.qualification_only_external_calls===31940
    &&N.source_population.all_calls===44529&&N.source_population.native_defined_functions===3991
    &&N.source_population.global_exports===3974&&N.source_population.objects===64,"whole native metadata equals final graph");
  ck(I.qualification.native_execution_enabled===false&&I.qualification.actual_native_image===null
    &&I.qualification.native_qualification===null&&I.qualification.old_image_qualification_transferred===false,"no inherited native qualification");
  const nativeCommon=I.native_files.find(p=>p.name==="common.py");
  ck(nativeCommon&&equal(N.local_inputs["common.py"],{blob_sha:nativeCommon.blob_sha,...pair(nativeCommon)}),"native common full storage identity exact");
  const functional=JSON.parse(await read(fixed.functional_delta,"whole two-edit cumsum functional delta"));
  ck(functional.complete_before===parents[OP+"/package/heptatorch/tensors.py"]
    &&functional.installable===false&&functional.edits.length===2,"functional delta exact current parent and not an admission");
  const correctedComponent=JSON.parse(await read(fixed.hia_component,"corrected complete9-body F64 cumsum component"));
  const scanMake=correctedComponent.body_map.cumsumad_f64_v1_make;
  ck(scanMake.includes('dtype:u64 = const() {"value":4}')&&scanMake.includes('kind:u64 = const() {"value":63290}'),
    "F64 scan uses exact dtype4 and existing63290 kind with dtype-specific validators");
  const runtimeControls=await read(fixed.runtime_controls,"future exact AST cumsum controls");
  for(const row of parentRows){
   const np=newPath(row.path);add(np,parents[row.path],{pin:row,raw:parents[row.path]});
  }
  add(NT+"/cumsum_runtime_controls.py",runtimeControls);
  const publicProfile="public-tensor-training-f64-cumsum-main3908-v1";
  const newNative=I.native_namespace,newSource=I.source_namespace;
  const commonBefore=parentInterface.native_files.find(p=>p.name==="common.py");
  const semanticStrings=[
   [OLD,NEW],[OW,NW],
   [parentInterface.native_namespace,newNative],
   [parentInterface.source_namespace,newSource],
   [parentInterface.native_profile,I.native_profile],
   [parentInterface.source_profile,I.source_profile],
   [parentNative.schema,N.schema],
   ["public-tensor-training-main3908-v1",publicProfile],
   ["training3960","training3963"],["Training3960","Training3963"],
   ["unified3960","unified3963"],["UNIFIED3960","UNIFIED3963"],
   ["Unified3960","Unified3963"],["admitted3960","admitted3963"],
   ["qualified3960","qualified3963"],["complete3960","complete3963"],["COMPLETE3960","COMPLETE3963"],
   ["independent3960","independent3963"],["new3960","new3963"],["exact3960","exact3963"],
   [parentInterface.source.sha256,I.source.sha256],
   [commonBefore.sha256,nativeCommon.sha256]
  ];
  ck(I.qualification_probe_counts.native_definitions===3992&&I.qualification_probe_counts.global_exports===3975,"complete qualification-only probe population");
  const integerFields=[
   [parentInterface.source.bytes,I.source.bytes],
   [3960,I.counts.core_functions],[3988,I.counts.native_definitions],
   [3971,I.counts.global_exports],[44405,I.counts.all_calls],[31812,I.counts.external_calls],
   [3989,I.qualification_probe_counts.native_definitions],
   [3972,I.qualification_probe_counts.global_exports],
   [44413,I.qualification_probe_counts.all_calls],[31819,I.qualification_probe_counts.external_calls]
  ];
  for(const row of parentRows){
   const f=file(newPath(row.path));
   if(!/\.(py|js|yml)$/.test(f.path)||f.path.includes("/basis/runtime_linker_image16_v1/"))continue;
   for(const [before,after]of semanticStrings)changeAll(f,before,after,"exact source/profile text "+before);
   for(const [before,after]of integerFields)changeInteger(f,before,after,"exact source census "+before);
  }


  const py=v=>v===null?"None":v===true?"True":v===false?"False":
    Array.isArray(v)?"["+v.map(py).join(",")+"]":typeof v==="object"?"{"+Object.entries(v).map(([k,x])=>JSON.stringify(k)+":"+py(x)).join(",")+"}":JSON.stringify(v);
  const runtimePath=NP+"/package/heptatorch/tensors.py";
  for(const e of functional.edits)changeOne(file(runtimePath),e.before,e.after,"frozen functional edit "+e.ordinal);
  const commonPath=NT+"/common.py",oldCommonRaw=parents[OT+"/common.py"];
  const oldCommon=identity(oldCommonRaw),newCommon=pin(commonPath);
  for(const f of files.values())if(/\.(py|js|yml)$/.test(f.path))
   changeAll(f,oldCommon.sha256,newCommon.sha256,"exact public common successor");
  const admitPath=NP+"/package/heptatorch/_training_admit.py",admit=file(admitPath);
  const commonLine=admit.raw.match(/^_COMMON = \{[^\n]*\}$/m);
  ck(commonLine!==null,"one complete native common identity declaration");
  changeOne(admit,commonLine[0],"_COMMON = "+JSON.stringify(pair(nativeCommon)),"whole native common pin");
  const packingLine=admit.raw.split("\n").find(l=>l.includes('and spec["packing_strategy"] == '));
  ck(packingLine&&packingLine.endsWith(","),"complete exact native packing predicate");
  changeOne(admit,packingLine,'           and spec["packing_strategy"] == '+py(I.packing_strategy)+",","whole exact final3963 packing policy");
  ck(admit.raw.includes("32768")&&admit.raw.includes("8388608")&&admit.raw.includes("16777216"),"original admission hard caps retained");
  const specPath=NP+"/package/heptatorch/profiles/training-source-spec.json";
  const oldSpec=JSON.parse(parents[OP+"/package/heptatorch/profiles/training-source-spec.json"]),spec=copy(oldSpec);
  spec.schema="heptatorch.public.training3963.source-spec.v1";
  spec.profile=I.native_profile;spec.source=copy(I.source);
  spec.native_variant="main3908-unified3963-typed-training";
  spec.native_image=null;spec.source_only=true;spec.old_image_qualification_transferred=false;
  spec.native_contract_template.identity=pair(I.native_contract);
  spec.helper_sources.admit.identity=pair(pin(admitPath));
  spec.optimizer_public_profile=publicProfile;
  for(const name of Object.keys(spec.optimizer_sources))spec.optimizer_sources[name]=pair(pin(NP+"/package/heptatorch/"+name));
  spec.optimizer_alias.identity=pair(pin(NP+"/package/"+spec.optimizer_alias.path));
  spec.module_source=pair(pin(NP+"/package/heptatorch/nn.py"));
  spec.new_population={...copy(I.counts),probe_all_calls:I.qualification_probe_counts.all_calls,
    probe_external_calls:I.qualification_probe_counts.external_calls};
  spec.packing_strategy=copy(I.packing_strategy);
  spec.complete_lowlevel_interface={path:NP+"/basis/unified-source-native-interface.json",...identity(interfaceRaw)};
  spec.publication.previous_unified_HIA=spec.publication.own_HIA;
  spec.publication.own_HIA=fixed.source_publication;
  spec.publication.current3960_repair=fixed.parent_public_repair;
  spec.publication.old_native_result_inherited=false;
  spec.scope.F64_cumsum={opcode:193,rank_min:0,rank_max:4,forward_and_AD:true,native_kind:63290,
    same_Runtime_Owner:true,source_metadata_unchanged:true,output_dtype_width:"same floating dtype and width",
    singleton_backward:"raw incoming word for numel<=1 or axis extent1",actual_qualification:null};
  spec.qualification.actual_F64_Cumsum_Torch=null;
  setJson(specPath,spec,"whole exact3963 installed source specification");
  const oldSpecLine=file(runtimePath).raw.match(/^_SPEC = (\{[^\n]*\})$/m);
  ck(oldSpecLine&&equal(JSON.parse(oldSpecLine[1]),pair(identity(parents[OP+"/package/heptatorch/profiles/training-source-spec.json"]))),"exact old Runtime source-spec declaration");
  changeOne(file(runtimePath),oldSpecLine[0],"_SPEC = "+JSON.stringify(pair(pin(specPath))),"whole new Runtime source-spec declaration");
  const pendingPath=NP+"/package/heptatorch/profiles/training-runtime.json",pending=json(pendingPath);
  pending.schema="heptatorch.public.training3963.runtime-profile.v1";
  pending.profile=I.native_profile;pending.spec=pair(pin(specPath));
  ck(pending.activation===null&&pending.native===null,"inactive complete runtime profile");
  setJson(pendingPath,pending,"exact3963 inactive runtime profile");
  changeOne(file(NP+"/package/heptatorch/profiles/training-native-source-contract.json"),
    file(NP+"/package/heptatorch/profiles/training-native-source-contract.json").raw,nativeRaw,"complete final native template");
  changeOne(file(NP+"/basis/unified-source-native-interface.json"),
    file(NP+"/basis/unified-source-native-interface.json").raw,interfaceRaw,"complete final source/native interface");
  const oldMethods=methods(parents[OP+"/package/heptatorch/tensors.py"]),newMethods=methods(file(runtimePath).raw);
  ck(oldMethods.out.length===158&&newMethods.out.length===158
    &&equal(oldMethods.out.map(x=>[x.class,x.name]),newMethods.out.map(x=>[x.class,x.name])),"all158 direct method memberships and order");
  const actualChanged=[];
  for(let n=0;n<oldMethods.out.length;n++)if(oldMethods.out[n].text!==newMethods.out[n].text)
    actualChanged.push(oldMethods.out[n].class+"."+oldMethods.out[n].name);
  ck(equal(actualChanged,["Tensor.cumsum","Runtime._load","Runtime._cumsum"]),"only cumsum public docs/postconditions and exact-image _load methods differ");
  const checkPath=NT+"/check_source.py",sourceCheck=file(checkPath);
  changeOne(sourceCheck,'"typed optimizer bridge same Owner exact3963 admission"',
    '"typed optimizer bridge same Owner exact3960 admission"',"historical complete bridge row retains its original name");
  changeOne(sourceCheck,"changed_units=58,whole_unchanged_units=6",
    "changed_units="+I.counts.changed_units+",whole_unchanged_units="+I.counts.whole_unchanged_units,"complete current64 parent relation");
  const sourceHook=[
    '        current_runtime=next(row for row in ledger["rows"]',
    '            if row["label"]=="current3960 Runtime to current3963 cumsum Runtime")',
    '        current_before=methods(current_runtime["before"]["complete_utf8"])',
    '        current_after=methods(current_runtime["after"]["complete_utf8"])',
    '        current_changed=["Tensor.cumsum#0","Runtime._cumsum#0","Runtime._load#0"]',
    '        C.need(len(current_before)==len(current_after)==158',
    '            and list(current_before)==list(current_after)',
    '            and all(current_before[name]==current_after[name] for name in current_before if name not in current_changed)',
    '            and all(current_before[name]!=current_after[name] for name in current_changed),',
    '            "all158 current definitions: only cumsum and exact-image load changed")',
    '        C.need(package("tensors.py").decode("utf-8")==current_runtime["after"]["complete_utf8"],',
    '            "complete current installed Runtime equals whole checked afterimage")',
    '        cumsum_controls_pin=spec["production_files"]["'+NT+'/cumsum_runtime_controls.py"]',
    '        cumsum_controls=inputs.module(C.relative(ROOT,cumsum_controls_pin["path"]),',
    '            cumsum_controls_pin,"training3963_exact_cumsum_controls")',
    '        cumsum_result=cumsum_controls.check(current_runtime["after"]["complete_utf8"])',
    '        C.need(cumsum_result["cases"]==24 and cumsum_result["actual_native"] is False',
    '            and cumsum_result["actual_Torch"] is False and cumsum_result["qualification_granted"] is False,',
    '            "24 explicit current3963 Runtime NON_NATIVE postcondition controls")',
    ''
  ].join("\n");
  const hookAt='        reader_pin=spec["production_files"]["'+NT+'/readback.py"]';
  changeOne(sourceCheck,hookAt,sourceHook+hookAt,"current Runtime full-body and exact-source control gate");
  changeOne(sourceCheck,"complete_runtime_direct_methods=list(after),","complete_runtime_direct_methods=list(current_after),","current158 direct definitions in complete report");
  changeOne(sourceCheck,"complete_boundary_controls=boundary_result,complete_reader_controls=reader_result,",
    "complete_boundary_controls=boundary_result,complete_reader_controls=reader_result,\n            complete_current_cumsum_controls=cumsum_result,","complete24 future CPython control results");
  function rewriteStrings(value){
   if(typeof value==="string"){for(const [a,b]of semanticStrings)if(a!==b)value=value.split(a).join(b);return value;}
   if(Array.isArray(value))return value.map(rewriteStrings);
   if(value&&typeof value==="object")return Object.fromEntries(Object.entries(value).map(([k,v])=>[rewriteStrings(k),rewriteStrings(v)]));
   return value;
  }
  const tcPath=NP+"/toolchain-contract.json",tc=rewriteStrings(JSON.parse(parents[OP+"/toolchain-contract.json"]));
  tc.candidate_source=copy(I.source);tc.controller=pin(NP+"/toolchain.py");
  for(const name of Object.keys(tc.runtime_builder_sources)){
   const path=NP+"/"+name;tc.runtime_builder_sources[name]=pin(path);
  }
  tc.fixed_source_parents.continuation=fixed.source_publication;
  tc.fixed_source_parents.prior_unified3960=parentContract.source_parents.unified_HIA;
  ck(tc.fresh_runtime_input_copies===427&&tc.upstream_support_sources===413
    &&tc.outer_supervisor_seconds===1800&&tc.original_bootstrap_phase_seconds===600
    &&tc.original_tool_process_seconds===120&&!tc.actual_native&&!tc.actual_compiler&&tc.application_image===null,"all original fresh toolchain populations/timeouts and pending qualification");
  setJson(tcPath,tc,"whole new-source toolchain contract; original builders unchanged");


  function updateDependentHash(path,beforePin,afterPin,label){
   if(beforePin.sha256!==afterPin.sha256)changeAll(file(path),beforePin.sha256,afterPin.sha256,label,{required:true});
  }
  const exporterPath=NP+"/receipts/export.py";
  const oldExporter=identity(parents[OP+"/receipts/export.py"]),exporterPin=pin(exporterPath);
  updateDependentHash(NP+"/activation/common.py",oldExporter,exporterPin,"complete exact narrow receipt exporter");
  const oldActivationCommon=identity(parents[OP+"/activation/common.py"]),activationCommon=pin(NP+"/activation/common.py");
  for(const name of ["reports.py","activate.py","controls.py"])
   updateDependentHash(NP+"/activation/"+name,oldActivationCommon,activationCommon,"whole current activation common "+name);
  const workflowGenerator=await read(fixed.workflow_generator,"complete exact current-parent automatic workflow generator");
  changeOne(file(NP+"/activation/workflow.js"),file(NP+"/activation/workflow.js").raw,workflowGenerator,
    "current3960 parent automatic workflow generator; full original32 dtype steps");
  ck(!file(exporterPath).raw.includes('"training3960joint"')&&file(exporterPath).raw.includes('"training3963joint"'),
    "one narrow successor receipt kind replaces only its own old kind");
  ck(file(NP+"/activation/common.py").raw.includes('KIND = "training3963joint"'),
    "receipt and activation same exact workflow kind");

  function wholePythonFunction(raw,name){
   const start=raw.indexOf("def "+name+"(");
   need(start>=0&&(start===0||raw[start-1]==="\n"),"one whole Python function "+name);
   let end=raw.indexOf("\ndef ",start+1);if(end<0)end=raw.length;else end++;
   return raw.slice(start,end);
  }
  const reportsFile=file(NP+"/activation/reports.py");
  changeOne(reportsFile,wholePythonFunction(reportsFile.raw,"hia_expected"),"def declared_input_sets(value, expected_counts):\n    roles = (\"current_source_report\", \"unchanged_parent3960_source_report\",\n             \"consumer_source_report\", \"complete_checkout_closure\")\n    C.need(value.get(\"schema\") == \"heptatorch.unified3963.complete-source-input-sets.v1\"\n           and value.get(\"status\") == \"SOURCE_ONLY_EXACT_DECLARED_RUNTIME_INPUTS\"\n           and value.get(\"actual_CPython\") is False and value.get(\"actual_native\") is False\n           and value.get(\"actual_Torch\") is False and value.get(\"logical_aggregate_reads\") == 0\n           and value.get(\"logical_plan_reads\") == 0 and set(expected_counts) == set(roles),\n           \"EXACT_SOURCE_INPUT_DESCRIPTOR_WITHOUT_EXECUTION_QUALIFICATION\")\n    result = {}\n    for role in roles:\n        item = value[role]\n        rows = item[\"files\"]\n        C.need(type(rows) is list and type(item[\"count\"]) is int\n               and type(expected_counts[role]) is int\n               and len(rows) == item[\"count\"] == expected_counts[role] and rows,\n               \"COMPLETE_DECLARED_INPUT_COUNT_\" + role)\n        names = [row[\"path\"] for row in rows]\n        C.need(len(set(names)) == len(names) and names == sorted(names),\n               \"UNIQUE_ORDERED_SOURCE_PATHS_\" + role)\n        mapping = {}\n        for row in rows:\n            add(mapping, row, role)\n        C.need(type(item[\"bytes\"]) is int\n               and item[\"bytes\"] == sum(row[\"bytes\"] for row in rows),\n               \"COMPLETE_DECLARED_INPUT_BYTE_CENSUS_\" + role)\n        result[role] = mapping\n    current = result[\"current_source_report\"]\n    parent = result[\"unchanged_parent3960_source_report\"]\n    closure = result[\"complete_checkout_closure\"]\n    C.need(set(parent) <= set(current)\n           and all(parent[path] == current[path] for path in parent),\n           \"ALL_ORIGINAL_PARENT_INPUTS_RETAINED_WITH_EXACT_IDENTITIES\")\n    for role in roles[:3]:\n        C.need(set(result[role]) <= set(closure)\n               and all(result[role][path] == closure[path] for path in result[role]),\n               \"COMPLETE_CHECKOUT_BINDING_\" + role)\n    return result\n\n\ndef hia_expected(spec):\n    template = C.decode(C.source_file(spec[\"dependencies\"][\"native_template\"]))\n    source = C.decode(C.source_file(spec[\"dependencies\"][\"source_contract\"]))\n    checker = C.module(spec[\"dependencies\"][\"hia_checker\"], \"training3963_complete_HIA_checker\")\n    checker.validate_contract(source)\n    declared = C.decode(C.source_file(spec[\"dependencies\"][\"complete_SOURCE_input_sets\"]))\n    sets = declared_input_sets(declared, spec[\"complete_SOURCE_input_counts\"])\n    expected = sets[\"current_source_report\"]\n    for name, fixed in expected.items():\n        C.source_file(dict(path=name, **fixed))\n    return template, source, expected\n\n\n",
    "strict final current247 and unchanged parent164 declared whole SOURCE inputs");
  changeOne(reportsFile,wholePythonFunction(reportsFile.raw,"prepared_expected"),"def prepared_expected(spec, template, source, snap):\n    repository, outputs = {}, {}\n    native_base = spec[\"dependencies\"][\"native_template\"][\"path\"].rsplit(\"/\", 1)[0]\n    for row in (spec[\"dependencies\"][\"native_template\"], spec[\"dependencies\"][\"source_contract\"],\n                spec[\"dependencies\"][\"hia_checker\"], source[\"manifest\"],\n                source[\"complete_plan_manifest\"], source[\"aggregate_reconstruction\"],\n                dict(path=native_base + \"/portable.py\", **template[\"local_inputs\"][\"portable.py\"]),\n                template[\"dependencies\"][\"probe_composer\"],\n                dict(path=native_base + \"/probe.hepta\", **template[\"probe\"])):\n        add(repository, row, \"PREPARATION\")\n    plan_index = C.decode(C.source_file(source[\"complete_plan_manifest\"]))\n    plan_parts = plan_index[\"complete_ordered_parts\"]\n    C.need(plan_index[\"schema\"] == \"heptatorch.Root72.complete-evidence-parts.v1\"\n           and plan_index[\"whole\"] == source[\"complete_plan_identity\"]\n           and plan_index[\"logical_aggregate_GET_permitted\"] is False\n           and len(plan_parts) == 7\n           and [row[\"ordinal\"] for row in plan_parts] == list(range(7)),\n           \"ALL_SEVEN_EXACT_PLAN_PIECES_WITHOUT_LOGICAL_READ\")\n    offset = 0\n    for row in plan_parts:\n        C.need(row[\"start\"] == offset and 0 < row[\"bytes\"] <= 675000\n               and row[\"end_exclusive\"] == offset + row[\"bytes\"],\n               \"WHOLE_CONTIGUOUS_PLAN_PIECE\")\n        add(repository, row, \"PREPARATION\")\n        offset += row[\"bytes\"]\n    C.need(offset == source[\"complete_plan_identity\"][\"bytes\"],\n           \"COMPLETE_PLAN_EOF\")\n    for row in source[\"complete_units\"]:\n        add(repository, row, \"PREPARATION\")\n    C.need(len(repository) == 80, \"EXACT_CURRENT_PREPARATION_REPOSITORY_INPUTS\")\n    manifest = C.decode(C.source_file(source[\"manifest\"]))\n    outputs[\"source-check/source-report.json\"] = C.identity(snap[\"data\"][\"native/source-check/source-report.json\"])\n    outputs[\"runtime.hepta\"] = C.identity(snap[\"data\"][\"native/runtime.hepta\"])\n    materialized_manifest = C.identity(snap[\"data\"][\"native/manifest.json\"])\n    C.need(C.pair(outputs[\"runtime.hepta\"]) == C.SOURCE\n         and materialized_manifest == C.pin(source[\"manifest\"], C.E.MAX_FILE_BYTES)\n         and len(manifest[\"units\"]) == len(source[\"complete_units\"]) == 64,\n         \"WHOLE_MATERIALIZED_SOURCE_AND_MANIFEST\")\n    for entry, fixed in zip(manifest[\"units\"], source[\"complete_units\"]):\n        C.need(entry[\"name\"] == fixed[\"name\"] and entry[\"sha256\"] == fixed[\"sha256\"],\n               \"ORIGINAL_MANIFEST_AND_SOURCE_MODULE_ASSOCIATION\")\n        name = entry[\"path\"]\n        C.E.canonical_relative(name)\n        C.need(name not in outputs, \"UNIQUE_MATERIALIZED_UNIT_PATH\")\n        actual = C.identity(snap[\"data\"][\"native/\" + name])\n        C.need(actual == C.pin(fixed, C.E.MAX_FILE_BYTES), \"WHOLE64_MATERIALIZED_UNIT_BYTES\")\n        outputs[name] = actual\n    C.need(len(outputs) == 66, \"EXACT_CURRENT_PREPARATION_DYNAMIC_INPUTS\")\n    return repository, outputs\n\n\n",
    "exact actual80 repository and66 dynamic preparation inputs; no aggregate fallback");
  const currentHia=wholePythonFunction(reportsFile.raw,"hia_report");
  const correctedHia=currentHia.replace('"duplicate-unit","swapped-pieces"','"duplicate-unit","changed-reconstruction"')
    .replace("    return value\n","    checker = C.module(spec[\"dependencies\"][\"hia_checker\"], \"training3963_complete_report_predicates\")\n    checker.validate_two_layer_source_report(value, source)\n    declared = C.decode(C.source_file(spec[\"dependencies\"][\"complete_SOURCE_input_sets\"]))\n    sets = declared_input_sets(declared, spec[\"complete_SOURCE_input_counts\"])\n    C.need(expected == sets[\"current_source_report\"], \"ONE_EXACT_CURRENT_REPORT_INPUT_SET\")\n    parent = value[\"complete_parent3960_source\"][\"complete_report\"]\n    previous_spec = C.decode(C.source_file(spec[\"dependencies\"][\"original3960_activation_contract\"]))\n    previous = C.module(spec[\"dependencies\"][\"original3960_reports\"],\n                        \"training3963_unchanged_original3960_report_predicates\")\n    C.need(previous_spec[\"dependencies\"][\"source_contract\"] == source[\"immediate_parent_contract\"]\n           and previous_spec[\"dependencies\"][\"hia_checker\"] == source[\"immediate_parent_checker\"],\n           \"THE_UNCHANGED_PARENT_REPORT_READER_HAS_ITS_EXACT_PARENT_INPUTS\")\n    previous.hia_report(checker.encode(parent), previous_spec,\n                        sets[\"unchanged_parent3960_source_report\"])\n    C.need(all(C.equal(parent[\"complete_inputs\"][name], rows[name])\n               for name in sets[\"unchanged_parent3960_source_report\"]),\n           \"COMPLETE_PARENT_BYTES_AND_SEVEN_PHYSICAL_FIELDS_RETAINED_IN_CURRENT_REPORT\")\n    return value\n");
  ck(correctedHia!==currentHia&&correctedHia.includes("previous.hia_report")
    &&!correctedHia.includes('"duplicate-unit","swapped-pieces"'),"current inverse and entire original parent report predicates retained");
  changeOne(reportsFile,currentHia,correctedHia,"whole exact two-layer SOURCE report predicates");
  const currentPrep=wholePythonFunction(reportsFile.raw,"preparation_report");
  changeOne(reportsFile,currentPrep,currentPrep.replace("    return value, normalized\n","    report = C.decode(snap[\"data\"][\"native/source-check/source-report.json\"])\n    checker = C.module(spec[\"dependencies\"][\"hia_checker\"], \"training3963_complete_preparation_predicates\")\n    checker.validate_two_layer_source_report(report, source)\n    ancestor = report[\"complete_parent3960_source\"]\n    ancestor_raw = snap[\"data\"][\"native/source-check/complete-parent3960-source/source-report.json\"]\n    C.need(ancestor_raw == checker.encode(ancestor[\"complete_report\"])\n           and C.pair(C.identity(ancestor_raw)) == ancestor[\"complete_report_identity\"]\n           and value[\"complete_current_source_reconstruction\"] == report[\"complete_current_source_reconstruction\"]\n           and value[\"complete_immediate_component_inverse\"] == report[\"complete_immediate_component_inverse\"]\n           and value[\"complete_parent3960_source_report\"] == ancestor[\"complete_report_identity\"]\n           and value[\"both_source_inverse_layers_completed\"] is True,\n           \"WHOLE_PHYSICAL_PARENT_REPORT_AND_BOTH_EXACT_INVERSE_LAYERS\")\n    return value, normalized\n"),
    "physical whole original parent report and all four new preparation fields");
  const activationFile=file(NP+"/activation/activate.py");
  changeOne(activationFile,'"native/source-check/source-report.json", "native/qualification/owners_probe.hepta",',
    '"native/source-check/source-report.json", "native/qualification/owners_probe.hepta",\n                "native/source-check/complete-parent3960-source/source-report.json",',
    "one required whole ancestor SOURCE report in complete artifact population");
  changeOne(activationFile,'C.need(len(expected) == 73 and set(snap["data"]) == expected,',
    'C.need(len(expected) == spec["required_source_reports"]["complete_artifact_files"] == 74\n           and set(snap["data"]) == expected,',
    "exact74 complete physical SOURCE artifact files");
  changeOne(activationFile,'"ALL73_SOURCE_ARTIFACT_FILES_AND_NO_EXTRA_INPUT"',
    '"ALL74_SOURCE_ARTIFACT_FILES_AND_NO_EXTRA_INPUT"',"precise full source artifact count label");
  const ac=file(NP+"/activation/controls.py");
  changeOne(ac,"def run(args):\n","def source_descriptor_controls(S, spec):\n    R = C.module(spec[\"local_inputs\"][\"reports.py\"], \"training3963_exact_source_descriptor_controls\")\n    original = C.decode(C.source_file(spec[\"dependencies\"][\"complete_SOURCE_input_sets\"]))\n    counts = spec[\"complete_SOURCE_input_counts\"]\n    maps = R.declared_input_sets(original, counts)\n    S.check(\"complete-current-parent-consumer-checkout-source-descriptor\",\n            all(len(maps[role]) == counts[role] for role in counts))\n    bad = clone(original); bad[\"current_source_report\"][\"files\"].pop()\n    S.refuses(\"missing-current-SOURCE-input\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original); bad[\"current_source_report\"][\"files\"][-1] = clone(bad[\"current_source_report\"][\"files\"][0])\n    S.refuses(\"duplicate-current-SOURCE-input\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original); bad[\"current_source_report\"][\"files\"][0][\"sha256\"] = \"invalid\"\n    S.refuses(\"malformed-complete-SOURCE-pin\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original)\n    row = bad[\"unchanged_parent3960_source_report\"][\"files\"][0]\n    row[\"sha256\"] = (\"0\" if row[\"sha256\"][0] != \"0\" else \"1\") + row[\"sha256\"][1:]\n    S.refuses(\"altered-parent-SOURCE-identity\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original); bad[\"complete_checkout_closure\"][\"files\"].pop()\n    S.refuses(\"missing-checkout-SOURCE-input\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original); bad[\"current_source_report\"][\"bytes\"] += 1\n    S.refuses(\"incorrect-complete-byte-census\", lambda: R.declared_input_sets(bad, counts))\n    bad = clone(original); bad[\"actual_native\"] = True\n    S.refuses(\"SOURCE-descriptor-cannot-grant-native-qualification\", lambda: R.declared_input_sets(bad, counts))\n    bad_counts = clone(counts); bad_counts[\"current_source_report\"] = True\n    S.refuses(\"SOURCE-count-rejects-bool\", lambda: R.declared_input_sets(original, bad_counts))\n    return {\"classification\": \"EXPLICIT_NON_NATIVE_METADATA_CONTROLS\",\n            \"cases\": 9, \"complete_fixed_descriptor\": C.identity(C.encode(original)),\n            \"actual_native\": False, \"actual_Torch\": False}\n\n\n"+"def run(args):\n","nine exact-input metadata controls");
  changeOne(ac,"        projection = projection_controls(S, spec)\n",
    "        projection = projection_controls(S, spec)\n        descriptor = source_descriptor_controls(S, spec)\n","execute new finite metadata controls after all original controls");
  changeOne(ac,'"projection_controls": projection, "actual_HTTP_requests": 0,',
    '"projection_controls": projection, "SOURCE_descriptor_controls": descriptor, "actual_HTTP_requests": 0,',
    "whole new control result without qualification");

  async function lineageAndPublicContract(){
   const originalManifest=JSON.parse(parents[OP+"/source-derivations/index.json"]);
   let parentWhole="";
   for(let n=0;n<originalManifest.parts.length;n++){
    const p=originalManifest.parts[n];
    ck(p.ordinal===n&&p.offset===parentWhole.length&&equal(identity(parents[p.path]),{blob_sha:p.blob_sha,...pair(p)}),
      "complete ordered parent lineage part "+n);
    parentWhole+=parents[p.path];
   }
   ck(equal(identity(parentWhole),originalManifest.whole),"whole parent lineage reconstructed without aggregate GET");
   const originalLedger=JSON.parse(parentWhole),ledger=copy(originalLedger);
   ck(ledger.rows.length===17&&ledger.rows.reduce((n,r)=>n+r.complete_edits.length,0)===53,"all17 original rows and53 whole edits retained");
   const historicalRows=ledger.rows.length,historicalUnchanged=ledger.unchanged_complete_files.length;
   const publicPaths=Object.keys(parentContract.production_files).filter(p=>!p.includes("/source-derivations/")).map(newPath);
   publicPaths.push(NT+"/cumsum_runtime_controls.py");
   for(const path of publicPaths){
    const f=file(path);
    if(f.raw===f.before){
     ledger.unchanged_complete_files.push({path,original_path:f.parent.path,whole_before_and_after:identity(f.raw)});
     continue;
    }
    if(!f.parent&&f.edits.length===0)f.edits.push({ordinal:0,offset:0,before:"",after:f.raw,label:"complete new SOURCE program"});
    reverse(f);
    ledger.rows.push({label:path===runtimePath?"current3960 Runtime to current3963 cumsum Runtime":
      "exact current3960 to current3963 source "+path,path,current:true,
      before:{...identity(f.before),complete_utf8:f.before},after:{...identity(f.raw),complete_utf8:f.raw},
      complete_edits:copy(f.edits)});
   }
   ck(equal(ledger.rows.slice(0,historicalRows),originalLedger.rows)
     &&equal(ledger.unchanged_complete_files.slice(0,historicalUnchanged),originalLedger.unchanged_complete_files),
     "entire original lineage rows and unchanged lists preserved");
   ledger.current3963_successor={parent_manifest:copy(parentContract.complete_derivation),
     complete_parent_public64:copy(fixed.parent_public64),source_publication:fixed.source_publication,
     original_runtime_methods:158,current_runtime_methods:158,changed_methods:actualChanged,
     source:I.source,native_qualification_transferred:false};
   const newWhole=encode(ledger),partRows=[];
   ck(!/[^\x00-\x7f]/.test(newWhole),"ASCII complete lineage coordinate and byte offsets coincide");
   for(const path of [...files.keys()])if(path.startsWith(NP+"/source-derivations/"))files.delete(path);
   for(let offset=0;offset<newWhole.length;offset+=500000){
    const ordinal=partRows.length,path=NP+"/source-derivations/part-"+String(ordinal).padStart(2,"0")+".jsonpart";
    add(path,newWhole.slice(offset,offset+500000));
    partRows.push({ordinal,offset,...pin(path)});
   }
   const manifest={schema:originalManifest.schema,encoding:originalManifest.encoding,scope:"SOURCE_ONLY",
     parts:partRows,whole:identity(newWhole),rows:ledger.rows.length,
     complete_edits:ledger.rows.reduce((n,r)=>n+r.complete_edits.length,0),logical_whole_blob_created:false};
   add(NP+"/source-derivations/index.json",encode(manifest));
   ck(partRows.map(p=>file(p.path).raw).join("")===newWhole,"entire new lineage reconstructs from all physical pieces");
   const contract=rewriteStrings(parentContract);
   contract.status="SOURCE_ONLY_NEW_UNIFIED3963_ACTUAL_TRAINING_PENDING";
   contract.candidate_source=copy(I.source);contract.source_population=copy(I.counts);
   contract.packing_strategy=copy(I.packing_strategy);contract.runtime_source_profile=I.native_profile;
   contract.source_parents.previous_unified_HIA=parentContract.source_parents.unified_HIA;
   contract.source_parents.unified_HIA=fixed.source_publication;
   contract.source_parents.current3960_public_repair=copy(fixed.parent_public_repair);
   contract.source_parents.corrected_F64_cumsum_component=copy(fixed.hia_component);
   contract.complete_lowlevel_interface=pin(NP+"/basis/unified-source-native-interface.json");
   contract.native_contract=copy(I.native_contract);
   contract.native_template=pin(NP+"/package/heptatorch/profiles/training-native-source-contract.json");
   contract.runtime_source=pin(runtimePath);
   for(const name of Object.keys(contract.installed_package))contract.installed_package[name]=pin(NP+"/package/"+name);
   contract.production_files={};
   for(const path of [...publicPaths,...partRows.map(p=>p.path),NP+"/source-derivations/index.json"])
    contract.production_files[path]=pin(path);
   const nativeByName=Object.fromEntries(I.native_files.map(p=>[p.name,p]));
   contract.basis_files={};
   for(const [path,p]of Object.entries(parentContract.basis_files)){
    if(path.startsWith(parentInterface.native_namespace+"/")){
     const name=path.slice(parentInterface.native_namespace.length+1),next=nativeByName[name];
     ck(next!==undefined,"complete native basis successor "+name);contract.basis_files[next.path]=copy(next);
    }else contract.basis_files[path]=copy(p);
   }
   for(const row of originalLedger.rows)if(row.current){
    const old=parentRows.find(p=>p.path===row.path);
    ck(old&&equal(pair(old),pair(row.after)),"whole unchanged historical current source "+row.path);
    contract.basis_files[row.path]=copy(old);
   }
   for(const row of originalLedger.unchanged_complete_files){
    const old=parentRows.find(p=>p.path===row.path);
    ck(old&&equal(pair(old),pair(row.whole_before_and_after)),"whole historical unchanged source "+row.path);
    contract.basis_files[row.path]=copy(old);
   }
   for(const [name,p]of Object.entries(contract.optimizer_sources))
    contract.optimizer_sources[name]=pin(newPath(parentContract.optimizer_sources[name].path));
   contract.interface_controls=pin(NT+"/interface_controls.py");
   for(const [name,p]of Object.entries(parentContract.population_modules))contract.population_modules[name]=pin(newPath(p.path));
   contract.complete_derivation=pin(NP+"/source-derivations/index.json");
   contract.actual_gate.fresh_toolchain.contract=pin(tcPath);
   contract.actual_gate.current3963_runtime_methods={total:158,unchanged:155,changed:3,added:0,
     changed_complete_bodies:actualChanged,nested_pairs_excluded:true,same_name_definitions_preserved_by_occurrence:true};
   contract.actual_gate.current_cumsum_SOURCE_controls={cases:24,classification:"EXPLICIT_NON_NATIVE_EXACT_SOURCE",entry:pin(NT+"/cumsum_runtime_controls.py")};
   contract.current_scope.unified_runtime=copy(spec.scope);
   contract.current_scope.F64_cumsum=copy(spec.scope.F64_cumsum);
   ck(equal(contract.populations,parentContract.populations)&&equal(contract.population_order,parentContract.population_order)
     &&contract.actual_gate.shared_reference_cases===135&&contract.actual_gate.exact_comparisons===270
     &&contract.actual_gate.supervised_processes===12&&contract.actual_gate.family_process_isolation,
     "all135 fixed public cases,270 comparisons and12 fresh family interpreters preserved");
   ck(equal(contract.immutable_bounds,parentContract.immutable_bounds)
     &&equal(contract.clone_contract,parentContract.clone_contract)
     &&equal(contract.typed_policy,parentContract.typed_policy)
     &&equal(contract.new_training_default_policy,parentContract.new_training_default_policy),"all hard bounds and clone/optimizer/default policies unchanged");
   ck(contract.native_execution_enabled===false&&contract.actual_native_qualification===null
     &&contract.actual_Torch_qualification===null&&!contract.old_image_qualification_transferred,"public SOURCE never installs or grants an image");
   setJson(NP+"/contract.json",contract,"whole current3963 public contract exact metadata cascade");
   return {contract,ledger,manifest,historicalRows,historicalUnchanged};
  }


  const lineage=await lineageAndPublicContract(),publicContract=lineage.contract;
  const gateRaw=await read(fixed.cumsum_gate_contract,"final126-case same-image gate contract"),gate=JSON.parse(gateRaw);
  ck(gate.combined_population.cases===126&&gate.combined_population.total_comparisons===252,
    "separate original30 plus typed92 plus binary4 case population");
  const gateRun=gate.production_files[gate.future_entry.actual];
  ck(gateRun&&gate.module_roles.image,"complete bounded actual gate and image binder");
  await read({...gateRun,path:gate.future_entry.actual},"complete actual gate entry");
  await read(gate.module_roles.image,"complete active-contract-safe image binder");
  const required={};
  for(const row of [...correctedComponent.replacements,...correctedComponent.additions]){
   const body=row.complete_after??row.complete_body;required[row.name]=identity(body);
  }
  ck(equal(gate.required_HIA_bodies,required),"all nine exact corrected HIA bodies in the additional gate");
  const roleNames={runtime:"heptatorch/tensors.py",admit:"heptatorch/_training_admit.py",
    journal:"heptatorch/_module_journal.py",protocol:"heptatorch/_module_sources/tensor_objects/protocol.py",
    template:"heptatorch/profiles/training-native-source-contract.json"};
  const imageBinding={schema:"heptatorch.cumsum-typed.exact-image-binding.v1",
    status:"EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION",
    source_publication_commit:fixed.source_publication,source_contract:copy(I.source_contract),
    native_contract:copy(I.native_contract),public_contract:pin(NP+"/contract.json"),
    required_HIA_bodies:required,installed_roles:Object.fromEntries(Object.entries(roleNames).map(([role,name])=>[
      role,{installed_path:name,pin:copy(publicContract.installed_package[name])}])),
    old_image_qualification_transferred:false};
  const bindingPath=NP+"/basis/cumsum-typed-image-binding.json";
  add(bindingPath,encode(imageBinding));
  const oldActivation=JSON.parse(parents[OP+"/activation/contract.json"]);
  const activation=rewriteStrings(oldActivation),nativeByName=Object.fromEntries(I.native_files.map(p=>[p.name,p]));
  function currentDependency(original){
   if(original.path.startsWith(OP+"/")||original.path.startsWith(OT+"/"))return pin(newPath(original.path));
   if(original.path===parentInterface.source_contract.path)return copy(I.source_contract);
   if(original.path===parentInterface.source_checker.path)return copy(I.source_checker);
   if(original.path.startsWith(parentInterface.native_namespace+"/")){
    const name=original.path.slice(parentInterface.native_namespace.length+1);
    ck(nativeByName[name]!==undefined,"exact complete native dependency "+name);return copy(nativeByName[name]);
   }
   return copy(original);
  }
  for(const [role,p]of Object.entries(oldActivation.local_inputs))activation.local_inputs[role]=currentDependency(p);
  for(const [role,p]of Object.entries(oldActivation.dependencies))activation.dependencies[role]=currentDependency(p);
  activation.dependencies.complete_SOURCE_input_sets=copy(CI.complete_SOURCE_input_sets);
  activation.dependencies.Root_source_interface=copy(fixed.source_interface);
  activation.dependencies.complete_consumer_interface=copy(fixed.interface);
  activation.dependencies.original3960_activation_contract=copy(parentRows.find(p=>p.path===OP+"/activation/contract.json"));
  activation.dependencies.original3960_reports=copy(parentRows.find(p=>p.path===OP+"/activation/reports.py"));
  activation.dependencies.original3960_common=copy(parentRows.find(p=>p.path===OP+"/activation/common.py"));
  activation.dependencies.original3960_exporter=copy(parentRows.find(p=>p.path===OP+"/receipts/export.py"));
  activation.complete_SOURCE_input_counts=Object.fromEntries(
    ["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"].map(role=>[role,inputSets[role].count]));
  activation.dependencies.cumsum_gate_contract=copy(fixed.cumsum_gate_contract);
  activation.dependencies.cumsum_image_binding=pin(bindingPath);
  activation.dependencies.cumsum_gate_runner={...gateRun,path:gate.future_entry.actual};
  activation.dependencies.cumsum_image_binder=copy(gate.module_roles.image);
  activation.additional_native_gate={entry:activation.dependencies.cumsum_gate_runner,
    image_binding:pin(bindingPath),original_public_cases:135,original_public_comparisons:270,
    additional_cases:126,additional_comparisons:252,actual_additional_cases:0,
    complete_original_native_steps:42,new_native_steps:43,
    classification:"SAME_NEW_IMAGE_FINITE_GATE_ACTUAL_PENDING"};
  activation.source=copy(I.source);
  activation.source_definition_publication=fixed.source_publication;
  activation.complete_source_interface=pin(NP+"/basis/unified-source-native-interface.json");
  activation.immutable_limits.actual_source_external_calls=I.counts.external_calls;
  activation.immutable_limits.Owner_probe_external_calls=I.qualification_probe_counts.external_calls;
  ck(Number.isSafeInteger(fixed.source_artifact_files)&&fixed.source_artifact_files>0,
    "complete source artifact file census from exact preparation output contract");
  activation.required_source_reports.complete_artifact_files=fixed.source_artifact_files;
  activation.source_reconstruction={interface:copy(fixed.interface),source:copy(I.source),
    requires_all64_complete_units:true,requires_complete_definition_order:true,
    absent_aggregate_parts_fallback:false,old_aggregate_freeze_outcome:"UNKNOWN_PRESERVED_OUTSIDE_THIS_NEW_SCOPE"};
  ck(activation.original_source_steps===3&&activation.original_source_minutes===15
    &&activation.original_native_steps===42&&activation.original_native_minutes===360,
    "all original SOURCE and native job limits stay");
  ck(activation.repository==="TrillionniumFoundation/HeptaTorch"
    &&activation.ref==="refs/heads/hia/continuation-20261215"&&activation.workflow===NW
    &&activation.source_kind==="training3963joint"&&activation.native_image===null
    &&activation.native_qualification_granted===false,"same-run automatic activation bound to exactly one new workflow and pending image");
  ck(equal(activation.complete_population_order,oldActivation.complete_population_order)
    &&equal(activation.complete_population_counts,oldActivation.complete_population_counts)
    &&activation.immutable_limits.complete_reference_cases===135&&activation.immutable_limits.complete_native_comparisons===270,
    "automatic admission preserves full original public population");
  setJson(NP+"/activation/contract.json",activation,"whole exact3963 same-run activation contract");
  const wf=file(NW);
  for(const p of parentRows){
   if(p.path===OW||p.path.includes("/source-derivations/"))continue;
   const next=files.get(newPath(p.path));if(next&&identity(next.raw).sha256!==p.sha256)
    changeAll(wf,p.sha256,identity(next.raw).sha256,"exact current public workflow pin "+p.path);
  }
  for(const p of parentInterface.native_files){
   const next=nativeByName[p.name];
   ck(next!==undefined,"every original native workflow role remains "+p.name);
   if(next.sha256!==p.sha256)changeAll(wf,p.sha256,next.sha256,"exact native workflow pin "+p.name);
  }
  for(const role of ["source_contract","source_checker"]){
   const before=parentInterface[role],after=I[role];
   if(before.sha256!==after.sha256)changeAll(wf,before.sha256,after.sha256,"exact source workflow pin "+role);
  }
  const gateStep=[
   "      - name: Execute all original30 typed92 and binary4 cumsum cases on this same image",
   "        run: |",
   "          set -euo pipefail",
   '          dtype_runtime="$(python3.12 -I -S -B -c \'import json,sys; r=json.load(open(sys.argv[1])); assert r["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"; assert len(r["dtype_runtime_directories"])==2; print(r["dtype_runtime_directories"][0])\' "$RUNNER_TEMP/hia-training3963/installation/installation.json")',
   "          python3.12 -I -S -B .optimizer/"+gate.future_entry.actual+" \\",
   "            --contract-sha256 '"+fixed.cumsum_gate_contract.sha256+"' \\",
   "            --image-binding \"$GITHUB_WORKSPACE/.optimizer/"+bindingPath+"\" \\",
   "            --image-binding-sha256 '"+pin(bindingPath).sha256+"' \\",
   "            --installation \"$RUNNER_TEMP/hia-training3963/installation/installation.json\" \\",
   "            --build \"$RUNNER_TEMP/hia-training3963/native\" --dtype-runtime \"$dtype_runtime\" \\",
   "            --repository \"$GITHUB_WORKSPACE/.optimizer\" \\",
   "            --reference-python \"$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12\" \\",
   "            --output \"$RUNNER_TEMP/hia-training3963/cumsum-typed126\"",
   ""
  ].join("\n");
  const archiveStep="      - name: Archive every source, original ZIP and actual cold stream with mode-preserving complete readback";
  changeOne(wf,archiveStep,gateStep+archiveStep,"one additional same-image126 gate after complete original135");
  const archiveSources='              ".optimizer/tests/'+NEW+'",';
  changeOne(wf,archiveSources,archiveSources+'\n              ".optimizer/tests/public_tensor_cumsum_typed_training_v1",\n              ".optimizer/tools/public_tensor_cumsum_typed_training_v1",',
    "archive all exact additional gate SOURCE inputs with original full output root");
  const grouped=[];
  for(const edit of wf.edits){
   const last=grouped[grouped.length-1];
   if(last&&last.before===edit.before&&last.after===edit.after)last.count++;
   else grouped.push({label:edit.label.replace(/#\d+$/,""),before:edit.before,after:edit.after,count:1});
  }
  const workflowConfiguration={schema:"heptatorch.training-f64-cumsum.workflow-input.v1",
    repository:"TrillionniumFoundation/HeptaTorch",ref:"refs/heads/hia/continuation-20261215",
    workflow:NW,complete_text_edits:grouped};
  const derive=new Function(workflowGenerator+";return deriveTrainingF64CumsumAutomaticWorkflow;")();
  const workflowProof=derive(parents[OW],parentRows.find(p=>p.path===OW),workflowConfiguration,U,G);
  ck(workflowProof.after.complete_utf8===wf.raw,"independent full workflow transform returns exact authored afterimage");
  ck(workflowProof.original_dtype_steps_whole_unchanged===32&&workflowProof.maximum_run_characters<=21000,
    "all32 original dtype/Tensor gates and every bounded run scalar");
  for(const name of ["optimizer_cases.py","module_cases.py","linear_cases.py","cumsum_population.py","cumsum_actions.py","training_cases.py"])
   ck(file(NT+"/"+name).raw===parents[OT+"/"+name],"whole unchanged actual case/action source "+name);
  for(const p of parentRows)if(p.path.startsWith(OP+"/package/heptatorch/_optimizer/")&&!p.path.endsWith("/runtime.py"))
   ck(file(newPath(p.path)).raw===parents[p.path],"whole original optimizer module "+p.path);
  ck(equal(methods(file(NP+"/package/heptatorch/_optimizer/runtime.py").raw).out.map(x=>x.text),
    methods(parents[OP+"/package/heptatorch/_optimizer/runtime.py"]).out.map(x=>x.text)),
    "every complete Backend class method is unchanged");
  for(const f of files.values())if(f.parent)reverse(f);
  const production=[];
  for(const f of files.values()){
   const p=pin(f.path);production.push({path:f.path,before:null,after:p,
     complete_source_parent:f.parent===null?null:copy(f.parent)});
   if(onCapture)await onCapture(f.path,f.raw,p);
  }
  if(onCapture)await onCapture("workflow-complete-before-after-inverse.json",encode(workflowProof),identity(encode(workflowProof)));
  const metadataInverse=[];
  for(const path of [NP+"/contract.json",NP+"/activation/contract.json"]){
   const f=file(path);metadataInverse.push({path,before:{...identity(f.before),complete_utf8:f.before},
    after:{...identity(f.raw),complete_utf8:f.raw},complete_edits:copy(f.edits)});
  }
  if(onCapture)await onCapture("complete-metadata-inverses.json",encode(metadataInverse),identity(encode(metadataInverse)));
  ck(readRows.every(r=>r!==null)&&checks.every(c=>c.pass===true),"every reserved complete read/check filled in deterministic order");
  return {schema:"heptatorch.training-f64-cumsum.public-successor-source-result.v1",
    status:"PASS_FINITE_COMPLETE_SOURCE_DERIVATION_ACTUAL_PENDING",fixed_input:fixed,
    complete_source_reads:readRows,complete_checks:checks,checks:checks.length,
    complete_production_roster:production,production_count:production.length,
    installed_files:Object.keys(publicContract.installed_package).length,
    runtime_class_methods:158,complete_changed_runtime_methods:actualChanged,
    complete_lineage_manifest:pin(NP+"/source-derivations/index.json"),
    complete_lineage_rows:lineage.manifest.rows,complete_lineage_edits:lineage.manifest.complete_edits,
    exact_new_source:copy(I.source),full_native_interface:copy(fixed.interface),
    complete_public_contract:pin(NP+"/contract.json"),complete_activation_contract:pin(NP+"/activation/contract.json"),
    complete_workflow:pin(NW),workflow_proof:identity(encode(workflowProof)),
    complete_metadata_inverses:identity(encode(metadataInverse)),Root_source_interface:copy(fixed.source_interface),
    Root_source_reconstruction:copy(sourceInterface.aggregate_reconstruction),
    actual_populations_preserved:copy(publicContract.populations),comparisons:270,workers:12,
    future_cumsum_Runtime_controls:24,additional_cumsum_cases:126,additional_cumsum_comparisons:252,
    complete_same_image_binding:pin(bindingPath),CPython_controls_executed:false,
    actual_native:false,actual_Torch:false,actual_image:null,old_qualification_transferred:false,refs_written:false};
 }
 return {build};
}
