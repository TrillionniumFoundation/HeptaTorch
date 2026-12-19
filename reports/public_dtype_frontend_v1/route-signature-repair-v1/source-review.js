function reviewPublicDtypeLoaderSignatureRepair(input,result,U){
  const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=U.identity;
  function need(ok,label){checks.push({check:label,pass:!!ok});if(!ok)throw Error(label);}
  const old=input.complete_before_files,newFiles=result.complete_files,src=input.complete_same_sources;
  need(result.status==="PASS_SOURCE_COMPOSITION_ONLY"&&result.source_only===true,"composition remains source-only");
  need(Object.keys(newFiles).length===8,"eight-file bounded production repair");
  function body(raw,name){const re=/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm,matches=[...raw.matchAll(re)],m=matches.find(x=>x[1]===name);need(!!m,"whole Python source definition "+name);const index=matches.indexOf(m);return raw.slice(m.index,index+1<matches.length?matches[index+1].index:raw.length);}
  function raw(path){return old[path]?.raw??src[path]?.raw;}
  const rp="tests/public_dtype_frontend_v1/route.py",cp="tests/public_dtype_frontend_v1/check.py";
  const before=body(old[rp].raw,"route_observer"),after=body(newFiles[rp],"route_observer");
  const cap=raw("tests/public_dtype_object_v1/capture.py"),obj=raw("tests/public_dtype_object_v1/object_capture.py"),bridge=raw("tools/public_dtype_object_v1/bridge.py");
  need(same(id(cap),{bytes:16035,sha256:"92a980fde7d0c5b5fe3e51062f0e04748aa2d50b387d89252961aead5e82363a"}),"complete actual arguments observer");
  need(same(id(obj),{bytes:12213,sha256:"89f8fec50145f2368c1ed5c42097dcde566cdcfde558f06691e99591b0e4c99c"}),"complete actual objects observer");
  need(same(id(bridge),{bytes:16699,sha256:"3697d53b0e36a8ef8a6d54afbe0ddd09f07f369e1ac0d8a2d87f7f767d3b9d2e"}),"complete exact original bridge");
  need(body(cap,"load").startsWith("def load(path,name,raw):\n"),"original arguments positional signature is path,name,raw");
  need(body(obj,"module").startsWith("def module(path, raw, name):\n"),"original objects positional signature is path,raw,name");
  need(cap.includes('bridge = load(BRIDGE,"public_dtype_transitional_bridge",bridge_raw)'),"complete real arguments bridge call");
  need(obj.includes('bridge = module(ROOT / bridge_path, sources[bridge_path], "hia_dtype_object_bridge")'),"complete real objects bridge call");
  need(obj.includes('sources = {path: (ROOT / path).read_bytes() for path in SOURCE_PINS}'),"objects second argument comes from complete original bytes");
  need(cap.includes("bridge_raw = BRIDGE.read_bytes()"),"arguments third argument comes from complete original bytes");
  const stderr=input.complete_actual_stderr;
  need(same(id(stderr.raw),{bytes:1475,sha256:"4508c911d48be450826ec9b789f25c814354d2ed64950458a79947a9c1480ec2"}),"complete actual original stderr identity");
  for(const text of ["object_capture.py\", line 135","route.py\", line 124","route.py\", line 25","TypeError: Strings must be encoded before hashing"])need(stderr.raw.includes(text),"actual original traceback "+text);
  need(before.includes("def receiving_module(path, module_name, raw):")&&before.includes("loaded = original_load(path, module_name, raw)")&&before.includes("need(identity(raw) == public._catalogue()"),"old forward compile succeeds but its objects third slot is a module-name string");
  need(after.includes('raw, module_name = (third, second) if hook == "load" else (second, third)'),"explicit two fixed signature projection");
  need(after.includes("loaded = original_load(path, second, third)"),"original three arguments forwarded in exactly incoming order");
  const dominance=['need(type(raw) is bytes and type(module_name) is str,','need(Path(path).read_bytes() == raw','and identity(raw) == public._catalogue()[0]["sources"]["tools/public_dtype_object_v1/bridge.py"]','loaded = original_load(path, second, third)','need(Path(path).read_bytes() == raw, "the complete compiled bridge bytes remain unchanged")','return ReceivingBridge(loaded, public, runtime, calls)'];
  let at=-1;for(const token of dominance){const next=after.indexOf(token);need(next>at,"exact bridge gate/control order "+token);at=next;}
  need(!/\.encode\(|\.decode\(|read_text\(|splitlines\(|replace\(/.test(after),"production route performs no text or line-ending conversion");
  need(after.includes('is_bridge = Path(path).resolve(strict=True) == original_bridge_path')&&after.includes('return loaded'),"only exact bridge path is wrapped and all other original modules pass through");
  for(const name of ["need","identity","module","original","command","import_public","bindings","ReceivingBridge","derived_reader"])need(body(old[rp].raw,name)===body(newFiles[rp],name),"complete other route definition unchanged "+name);
  for(const name of ["need","identity","module","main"])need(body(old[cp].raw,name)===body(newFiles[cp],name),"complete existing source-check helper unchanged "+name);
  const control=body(newFiles[cp],"check_original_loader_routes");
  for(const token of ['route.route_observer(legacy, kind, public, legacy, calls)','received = receive(*request(bridge_path, bridge_raw))','direct = route.module(bridge_path, bridge_raw, module_name + "_unrouted")','marshal.dumps(received._original.load.__code__) == marshal.dumps(direct.load.__code__)','marshal.dumps(other.run.__code__) == marshal.dumps(observer.run.__code__)','load_dtype(self, *args, **kwargs)','raise AssertionError("source routing controls must not load a native dtype owner")','calls == []','bridge_path.read_bytes() == bridge_raw and other_path.read_bytes() == other_raw','complete_negative_routes=15'])need(control.includes(token),"prospective CPython real-hook regression "+token);
  const negativeNames=["decoded-text","mutable-bytearray","swapped-source-and-name","truncated-source","same-length-changed-source","CRLF-translated-source"];
  for(const name of negativeNames)need(control.includes('("'+name+'",'),"complete source rejection case "+name);
  need(control.includes('"wrong-catalogue-whole-digest"')&&control.includes('route.route_observer(legacy, "pickle"'),"independent whole digest and unrelated hook rejection");
  need(control.includes('("arguments", "load", "capture"), ("objects", "module", "object_capture")'),"both real original observers are invoked at their own exact hook");
  need(control.includes('return (path, name, raw) if kind == "arguments" else (path, raw, name)'),"test call sites preserve the two independent original signatures");
  need(body(newFiles[cp],"check").includes('routing_controls = check_original_loader_routes(route, legacy, contract["original_files"])'),"existing real preflight reaches new hook controls");
  const observe=raw("tests/public_dtype_frontend_v1/observe.py"),values=raw("heptatorch/values.py");
  need(observe.includes('observer.run(argparse.Namespace(output=output, **options))'),"actual objects observer remains entire original function");
  need(observe.includes('with public.pickle_context(namespace):'),"original explicit pickle context remains unchanged");
  need(values.includes("def load_dtype(")&&values.includes("def pickle_context("),"normal public dtype API bodies present and unchanged");
  need(!Object.keys(newFiles).some(p=>p==="heptatorch/values.py"||p.endsWith("/tensors.py")||p.endsWith(".hepta")),"no values, Runtime, HIA or Owner implementation modified");
  const objectReaderLedger=JSON.parse(raw("tests/public_dtype_frontend_v1/reader-edits.json"));
  for(const kind of ["arguments","objects"]){
    const e=objectReaderLedger[kind];
    need(same(id(e.complete_original),e.original)&&same(id(e.complete_current),e.current),"complete untouched original/derived comparator "+kind);
    need(e.complete_original.replace(e.before,e.after)===e.complete_current&&e.complete_current.replace(e.after,e.before)===e.complete_original,"only prior exact argv comparator change retained "+kind);
  }
  const beforeContract=JSON.parse(old["tools/public_dtype_frontend_v1/source-contract.json"].raw),currentContract=JSON.parse(newFiles["tools/public_dtype_frontend_v1/source-contract.json"]);
  for(const [path,pin] of Object.entries(currentContract.production_files)){const text=newFiles[path]??raw(path);need(same(id(text),pin),"all complete current dtype source pins "+path);}
  for(const key of ["original_reference_population","original_argument_calls_per_cold","original_properties_per_cold","original_object_controls_per_cold","original_partial_construction_controls_per_cold","original_surviving_owner_modes_per_cold","additional_serialization_value_protocol_pairs_per_cold","additional_serialization_type_protocol_pairs_per_cold","new_owned_processes","seconds_per_owned_process","original_cleanup_seconds"])need(same(beforeContract[key],currentContract[key]),"all original population/budget unchanged "+key);
  need(currentContract.original_namespace_and_reducers_preserved===true&&currentContract.original_HIA_and_C_adapter_modified===false,"original object namespace/reducer/HIA scope remains exact");
  const mappings=[];
  for(const path of ["tools/public_dtype_frontend_v1","tests/public_dtype_frontend_v1","heptatorch"]){
    const a=JSON.parse(input.complete_directory_metadata.original[path].raw),b=JSON.parse(input.complete_directory_metadata.current[path].raw);
    need(a.length===b.length,"actual/current complete directory population "+path);
    for(const x of a){const y=b.find(v=>v.path===x.path);need(y&&x.sha===y.sha&&x.size===y.size&&x.type===y.type,"actual/current exact Git source "+x.path);mappings.push({path:x.path,blob:x.sha,bytes:x.size,type:x.type});}
  }
  const workflowChecks=[];
  const dp="tools/public_dtype_frontend_v1/source-contract.json",dw=".github/workflows/hia-public-dtype-frontend.yml";
  for(const [path,expectedSteps,own] of [[dw,32,null],[".github/workflows/hia-public-tensor-frontend.yml",52,"tools/public_tensor_frontend_v1/contract.json"],[".github/workflows/hia-public-tensor-autograd-frontend.yml",57,"tools/public_tensor_autograd_frontend_v1/contract.json"]]){
    const allowed=[rp,cp,dp,...(own?[own]:[])];
    function normalize(text){
      return text.replace(/^(\s+pins = )(\{.*\})$/gm,(whole,prefix,literal)=>{
        const value=JSON.parse(literal);
        for(const key of allowed)if(Object.hasOwn(value,key))value[key]={allowed_whole_source_pin:true};
        return prefix+JSON.stringify(value);
      });
    }
    need(normalize(old[path].raw)===normalize(newFiles[path]),"whole workflow differs only in explicit complete pins "+path);
    const start=old[path].raw.indexOf("    steps:\n"),stepCount=[...old[path].raw.slice(start).matchAll(/^      -(?:$| name: .*$)/gm)].length;
    need(stepCount===expectedSteps,"exact retained complete workflow population "+path);
    let newPins=0;
    for(const match of newFiles[path].matchAll(/^\s+pins = (\{.*\})$/gm)){
      const map=JSON.parse(match[1]);for(const key of allowed)if(Object.hasOwn(map,key)){need(same(map[key],id(newFiles[key])),"complete exact workflow current pin "+path+" "+key);newPins++;}
    }
    need(newPins===allowed.length,"every changed workflow direct pin occurs once "+path);
    if(own){const c=JSON.parse(newFiles[own]);for(const key of [rp,cp,dp,dw])need(same(c.complete_original_dtype_files[key],id(newFiles[key])),"complete Tensor prerequisite closure "+own+" "+key);}
    workflowChecks.push({path,steps:expectedSteps,only_source_identity_literals_changed:true,source_before:id(old[path].raw),source_after:id(newFiles[path])});
  }
  const signatureEvidence=[
    {kind:"arguments",original_signature:"load(path,name,raw)",actual_source_argument_ordinal:2,actual_name_argument_ordinal:1,original_hook_complete_source:body(cap,"load"),whole_observer:id(cap)},
    {kind:"objects",original_signature:"module(path, raw, name)",actual_source_argument_ordinal:1,actual_name_argument_ordinal:2,original_hook_complete_source:body(obj,"module"),whole_observer:id(obj),original_module_name:"hia_dtype_object_bridge",old_hash_argument_was_module_name:true}
  ];
  for(const flag of ["original_objects_arguments_pickle_assertions_modified","original_observer_modules_modified","normal_values_or_Runtime_modified","original_native_or_Owner_modified","actual_CPython_regression_controls_executed","actual_new_workflow_executed","original_failure_reclassified"])need(result[flag]===false,"precise retained source/runtime boundary "+flag);
  return {schema:"heptatorch.public-dtype-route.signature-repair.source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW",checks,check_count:checks.length,complete_signature_evidence:signatureEvidence,complete_original_stderr:input.complete_actual_stderr,complete_original_stderr_transport_receipt:input.complete_actual_stderr_transport_receipt,complete_actual_to_current_source_mapping:mappings,complete_workflow_scope:workflowChecks,complete_unchanged_dependency_identities:Object.fromEntries(Object.entries(src).map(([p,f])=>[p,id(f.raw)])),planned_CPython_hook_controls:{exact_original_bridge_compile:2,original_non_bridge_passthrough:2,refusals:15,executed_here:false,actual_qualification:false},original_HIA_dtype_values_and_object_pickle_assertions_changed:false,original_failure_reclassified:false,complete_original_application_qualified:false,new_CPython_or_native_run_qualified:false,source_only:true};
}