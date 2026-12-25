const DERIVATION = {"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/complete-authority-derivation.json","blob_sha":"63548dc4d4ced8fa7bec5e763ca2ab14e6ddd3c3","bytes":604619,"sha256":"f90c446e4c1360a61143ee1077bb056713ccbb59934519ff61207f12578074d2"};
const FOUNDATION = {"path":"continuation/main_f32_current86_pool_rank4_v1/review_source.js","blob_sha":"89b4c0281376a77a4e8b98659b19db34934304fe","bytes":34127,"sha256":"4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"};

function reviewPowerPrivateAuthoritySuccessor(IO,H) {
  return (async()=>{
    const checks=[], reads=[], cache=new Map();
    const need=(v,label)=>{if(!v)throw new Error(label);checks.push(label)};
    const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
    const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
    const copy=v=>JSON.parse(JSON.stringify(v));
    const encode=v=>JSON.stringify(norm(v),null,2)+"\n";
    const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
    const pin4=p=>({path:p.path,...pin3(p)});
    async function read(pin){
      need(pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"]),"four fixed pin fields "+pin?.path);
      need(typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.split("/").includes(".."),"relative immutable path "+pin.path);
      need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<1048576,"bounded complete small source "+pin.path);
      const key=pin.path+"@"+pin.blob_sha;
      if(cache.has(key))return cache.get(key);
      const raw=await IO.read(pin);
      need(typeof raw==="string"&&same(H.identity(raw),pin3(pin)),"whole UTF8/Git/SHA256 identity "+pin.path);
      cache.set(key,raw);reads.push(pin4(pin));return raw;
    }
    const D=JSON.parse(await read(DERIVATION));
    need(D.schema==="heptatorch.portable-power.private-import-authority-derivation.v1","fixed derivation schema");
    const foundation=await read(FOUNDATION);
    const parse=Function(foundation+";return completePythonDefinitions")();
    const defs=raw=>parse(raw);
    const top=raw=>Object.fromEntries(defs(raw).filter(x=>x.indent===0).map(x=>[x.name,x.body]));
    need(D.program_routes.length===8&&D.input_routes.length===3,"eight programs and three complete inputs");
    const before={},after={},bp={},ap={},programs=[];
    let literalCount=0,definitionCount=0,unchangedCount=0,topCount=0,topUnchanged=0;
    for(const route of D.program_routes){
      const role=route.role;need(!Object.prototype.hasOwnProperty.call(after,role),"unique program role "+role);
      const old=await read(route.before),next=await read(route.after);before[role]=old;after[role]=next;bp[role]=route.before;ap[role]=route.after;
      let current=old;
      for(const edit of route.literals){
        need(edit.count===1&&edit.before!==edit.after&&edit.before.length>0&&edit.after.length>0,"one explicit nonempty literal "+role);
        need(current.split(edit.before).length-1===1,"entire exact before occurrence "+role+" "+literalCount);
        current=current.replace(edit.before,edit.after);literalCount++;
      }
      need(current===next,"whole forward program "+role);
      for(const edit of [...route.literals].reverse()){
        need(current.split(edit.after).length-1===1,"entire exact inverse occurrence "+role);
        current=current.replace(edit.after,edit.before);
      }
      need(current===old,"whole inverse program "+role);
      const b=defs(old),a=defs(next);
      need(same(b.map(x=>[x.name,x.indent]),a.map(x=>[x.name,x.indent])),"all nested and top-level definition population "+role);
      const mapped=b.map((x,i)=>({name:x.name,unchanged:x.body===a[i].body,before:H.identity(x.body),after:H.identity(a[i].body)}));
      need(same(mapped,route.definitions),"entire definition identities "+role);
      const changed=mapped.filter(x=>!x.unchanged).map(x=>x.name);
      const allowed=(role==="preflight"||role==="reference")?["main"]:role==="actions"?["acquire"]:[];
      need(same(changed,allowed)&&same(changed,route.changed_definitions),"only explicit definition changes "+role);
      const bt=b.filter(x=>x.indent===0),at=a.filter(x=>x.indent===0);
      definitionCount+=b.length;unchangedCount+=mapped.filter(x=>x.unchanged).length;
      topCount+=bt.length;topUnchanged+=bt.filter((x,i)=>x.body===at[i].body).length;
      programs.push({role,before:route.before,after:route.after,literals:route.literals.length,
        all_definitions:b.length,unchanged_definitions:mapped.filter(x=>x.unchanged).length,
        top_level_definitions:bt.length,unchanged_top_level_definitions:bt.filter((x,i)=>x.body===at[i].body).length,changed_definitions:changed,whole_forward_equal:true,whole_inverse_equal:true});
    }
    need(literalCount===13&&definitionCount===115&&unchangedCount===112&&topCount===99&&topUnchanged===96,
      "complete thirteen-literal and definition census");
    const patch=(input,operations,reverse)=>{
      const value=copy(input);
      for(const row of reverse?[...operations].reverse():operations){
        need(row.path.length>0&&row.path.every(x=>typeof x==="string"),"explicit complete JSON field path");
        let parent=value;for(const key of row.path.slice(0,-1)){need(parent!==null&&typeof parent==="object"&&!Array.isArray(parent),"complete JSON intermediate object");parent=parent[key]}
        const key=row.path[row.path.length-1],fromExists=reverse?row.after_exists:row.before_exists,toExists=reverse?row.before_exists:row.after_exists;
        need(Object.prototype.hasOwnProperty.call(parent,key)===fromExists,"JSON field original existence "+row.path.join("."));
        if(fromExists)need(same(parent[key],reverse?row.after:row.before),"JSON field complete original value "+row.path.join("."));
        if(toExists)parent[key]=copy(reverse?row.before:row.after);else delete parent[key];
      }
      return value;
    };
    const oldInputs={},inputs={},oldInputPins={},inputPins={},inputRaws={},inputComparisons=[];let fieldCount=0;
    for(const route of D.input_routes){
      const braw=await read(route.before),araw=await read(route.after),b=JSON.parse(braw),a=JSON.parse(araw);
      need(encode(b)===braw&&encode(a)===araw,"complete canonical input serialization "+route.role);
      need(same(patch(b,route.operations,false),a)&&same(patch(a,route.operations,true),b),"whole JSON forward and inverse "+route.role);
      need(encode(patch(a,route.operations,true))===braw,"whole inverse input bytes "+route.role);
      oldInputs[route.role]=b;inputs[route.role]=a;oldInputPins[route.role]=route.before;inputPins[route.role]=route.after;inputRaws[route.role]=araw;
      fieldCount+=route.operations.length;inputComparisons.push({role:route.role,before:route.before,after:route.after,field_operations:route.operations.length,whole_forward_equal:true,whole_inverse_equal:true});
    }
    need(fieldCount===129,"all 129 exact JSON field operations");
    const authority=JSON.parse(await read(D.authority.ready)),handoff=JSON.parse(await read(D.authority.handoff));
    const CI=JSON.parse(await read(D.authority.consumer_input)),AI=JSON.parse(await read(D.authority.acquisition_input));
    need(same(authority.input,D.authority.consumer_input)&&same(authority.acquisition_input,D.authority.acquisition_input),"final sealed authority input identity");
    need(CI.file_count===32&&CI.python_files===14&&CI.file_bytes===3154615,"new consumer32 exact descriptor census");
    need(AI.file_count===38&&AI.python_files===18&&AI.file_bytes===3248222,"new acquisition38 exact descriptor census");
    need(same(CI.producer,AI.original_producer),"consumer and acquisition same exact producer authority");
    need(same(CI.producer.program,D.authority.producer_program)&&same(CI.producer.input,D.authority.producer_input)
      &&same(CI.producer.probe,D.authority.producer_probe)&&same(CI.producer.workflow,D.authority.producer_workflow),
      "actual private-import producer four exact fixed roles");
    const authorityBodies={};
    for(const [name,pin] of Object.entries(CI.programs))authorityBodies["consumer."+name]=await read(pin);
    for(const [name,pin] of Object.entries(AI.programs))authorityBodies["acquisition."+name]=await read(pin);
    const producerRaw=await read(CI.producer.program),producerInput=JSON.parse(await read(CI.producer.input));
    await read(CI.producer.probe);await read(CI.producer.workflow);
    const oldOracleRaw=await read(D.authority_binding_contract.reference_file_fact_and_parent_read_bytes.before);
    for(const item of D.authority_binding_contract.reference_file_fact_and_parent_read_bytes.complete_functions){
      const old=top(oldOracleRaw)[item.name],next=top(producerRaw)[item.name];
      need(typeof old==="string"&&old===next&&same(H.identity(next),item.identity),"actual selected original helper whole identity "+item.name);
    }
    const artifactContract=JSON.parse(await read(AI.artifact_contract));
    const union=rows=>{
      const m=new Map();
      for(const pin of rows){
        need(same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"]),"union exact four descriptor fields "+pin.path);
        need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&/^[a-f0-9]{64}$/.test(pin.sha256),"union complete descriptor values "+pin.path);
        if(m.has(pin.path))need(same(m.get(pin.path),pin),"union whole identity collision check "+pin.path);
        else m.set(pin.path,pin4(pin));
      }
      return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
    };
    const census=(value,bytes)=>{value.file_count=value.files.length;value.python_count=value.files.filter(p=>p.path.endsWith(".py")).length;value[bytes]=value.files.reduce((s,p)=>s+p.bytes,0)};
    const F0=oldInputs.functionalInput,F=inputs.functionalInput,C0=oldInputs.controllerInput,C=inputs.controllerInput,A0=oldInputs.actionsInput,A=inputs.actionsInput;
    let expected=copy(F0);
    for(const role of ["support","native","reference","runner","preflight"])expected.programs[role]=ap[role];
    expected.programs.oracle=CI.producer.program;expected.programs.portable_oracle=CI.programs.consumer;expected.programs.portable_common=CI.programs.common;
    expected.programs.private_import_probe=CI.producer.probe;
    expected.inputs.oracle=CI.producer.input;expected.inputs.portable_oracle=D.authority.consumer_input;expected.portable_consumer_ready=D.authority.ready;
    expected.files=union([...F0.files,...CI.files,D.authority.consumer_input,D.authority.ready,...["support","native","reference","runner","preflight"].map(k=>ap[k])]);census(expected,"full_file_bytes");
    need(encode(expected)===inputRaws.functionalInput,"independently generated complete functional input bytes");
    expected=copy(C0);
    expected.fixed.collector=ap.runner;expected.fixed.functional_input=inputPins.functionalInput;expected.fixed.common=CI.programs.common;
    expected.fixed.consumer=CI.programs.consumer;expected.fixed.consumer_input=D.authority.consumer_input;
    expected.programs.controller=ap.controller;expected.programs.preflight=ap.controllerPreflight;
    expected.ownership.controller_namespace=D.scope.new_namespaces.controller;
    expected.files=union([...C0.files,...F.files,inputPins.functionalInput,ap.controller,ap.controllerPreflight]);census(expected,"file_bytes");
    need(encode(expected)===inputRaws.controllerInput,"independently generated complete controller input bytes");
    expected=copy(A0);
    Object.assign(expected.fixed,{controller_input:inputPins.controllerInput,controller:ap.controller,preflight:ap.controllerPreflight,
      acquisition_input:D.authority.acquisition_input,acquisition_support:AI.programs.support,acquire:AI.programs.acquire,
      producer_checkout:AI.programs.checkout,common:CI.programs.common});
    expected.programs.workflow=ap.actions;expected.complete_unchanged_acquisition=D.authority.acquisition_input;
    expected.complete_unchanged_controller=inputPins.controllerInput;
    expected.selection_path=D.scope.new_namespaces.actions+"actual-producer-selection.json";
    expected.activation.only_push_path=expected.selection_path;
    expected.files=union([...A0.files,...C.files,inputPins.controllerInput,...AI.files,D.authority.acquisition_input,ap.actions]);census(expected,"file_bytes");
    need(encode(expected)===inputRaws.actionsInput,"independently generated complete actions input bytes");
    const runtime=[];
    for(const [role,value,old,bytes]of[["functionalInput",F,F0,"full_file_bytes"],["controllerInput",C,C0,"file_bytes"],["actionsInput",A,A0,"file_bytes"]]){
      const current=new Map(value.files.map(x=>[x.path,x]));
      need(value.files.length===current.size&&same(value.files.map(x=>x.path),[...current.keys()].sort()),"exact sorted unique current file list "+role);
      for(const pin of old.files)need(current.has(pin.path)&&same(current.get(pin.path),pin),"every old complete descriptor preserved "+role+" "+pin.path);
      const roles=role==="functionalInput"?[...Object.values(value.programs),...Object.values(value.inputs),value.cases]
        :[...Object.values(value.fixed),...Object.values(value.programs)];
      for(const pin of roles)need(same(current.get(pin.path),pin),"all actual selected runtime roles in full union "+role+" "+pin.path);
      const row={role,original_files:old.files.length,current_files:value.file_count,python_files:value.python_count,whole_declared_bytes:value[bytes],
        all_old_descriptors_equal:true,complete_union_independently_equal:true};
      runtime.push(row);
    }
    need(same(runtime.map(r=>[r.current_files,r.python_files,r.whole_declared_bytes]),[[207,106,29407080],[220,115,29880040],[239,126,30449388]]),"three exact runtime union censuses");
    const fixed=raw=>{const m=raw.match(/^FIXED = json\.loads\(r'''(.+)'''\)$/m);need(!!m,"whole Python FIXED object");return JSON.parse(m[1])};
    need(same(fixed(after.controller),C.fixed)&&same(fixed(after.actions),A.fixed),"code constants and full fixed input role maps");
    for(const role of ["native","reference","runner"]){
      const match=after[role].match(/^SUPPORT = (\{[\s\S]*?\n\})\n/m);
      need(!!match&&same(JSON.parse(match[1]),ap.support),"actual selected complete support import "+role);
    }
    need(same(F.programs.oracle,CI.producer.program)&&same(F.inputs.oracle,CI.producer.input),"FI oracle program/input match selected private-import consumer");
    need(same(F.programs.portable_common,CI.programs.common)&&same(C.fixed.common,CI.programs.common)&&same(A.fixed.common,CI.programs.common),"same selected new common across all real parents");
    const S=top(after.support),N=top(after.native),R=top(after.reference),P=top(after.runner),W=top(after.actions),K=top(after.controller);
    for(const name of Object.keys(top(before.support)))need(S[name]===top(before.support)[name],"unchanged complete support "+name);
    for(const name of Object.keys(top(before.native)))need(N[name]===top(before.native)[name],"unchanged complete native "+name);
    for(const name of Object.keys(top(before.reference)).filter(n=>n!=="main"))need(R[name]===top(before.reference)[name],"unchanged complete reference "+name);
    const scan=D.private_import_scan_correction,scanEdit=scan.complete_middle_transitions.find(x=>x.role==="reference").literals[0];
    need(top(before.reference).main.split(scanEdit.before).length-1===1
      &&top(before.reference).main.replace(scanEdit.before,scanEdit.after)===R.main,"entire original reference main except one complete final scan");
    need(R.main.split(scanEdit.after).length-1===1&&R.main.replace(scanEdit.after,scanEdit.before)===top(before.reference).main,
      "complete reference numerical loops comparison environment failure and retention inverse");
    need(same(F.programs.private_import_probe,CI.producer.probe)
      &&same(scan.original_probe,CI.producer.probe),"explicit pinned original live namespace probe role");
    need(scanEdit.after.includes('private_probe.imported_origins(torch, installed, report)')
      &&scanEdit.after.includes('A.same(probe_pin, portable_input["producer"]["probe"])')
      &&scanEdit.after.includes('report["import_origin_scan_complete"] is True'),"actual whole original imported_origins call and completion result");
    const probeRaw=await read(CI.producer.probe),probeDefs=top(probeRaw),origin=probeDefs.imported_origins;
    need(typeof origin==="string"&&origin.startsWith("def imported_origins(torch, environment, result):"),"actual three-argument original probe API");
    for(const clause of ['module is vars(torch)[spec["torch_attribute"]]','module is vars(owner)[spec["export_name"]]',
      'type(module) is cls and cls.__module__ == spec["owner"]','vars(cls)["__file__"] == spec["sentinel"] and "__file__" not in instance',
      'instance.get("__spec__") is None','instance.get("__loader__") is None','instance.get("__package__") is None',
      '"__path__" not in instance','resolved.is_relative_to(environment)','set(synthetic) == set(ORIGIN_CONTRACT["synthetic_namespaces"])'])
      need(origin.includes(clause),"complete actual origin validator retains "+clause);
    need(origin.includes('whole(expected, 1 << 20)')&&origin.includes('descriptor["identity"]')
      &&origin.includes('result["import_origin_owner_files"] = owner_files'),"whole frozen owners read and retained");
    need(!scanEdit.after.includes('name == "torch.classes"')&&!scanEdit.after.includes('name == "torch.ops"')
      &&!scanEdit.after.includes("continue"),"no caller-side name-only scan exemptions");
    const utilityRaw=await read(C.fixed.utility),loader=top(utilityRaw).load_module;
    need(loader.includes("types.ModuleType(name)")&&loader.includes('exec(compile(raw, str(path), "exec"')
      &&probeRaw.includes('if __name__ == "__main__":'),"fixed original module loader imports helper without invoking probe main");
    const retainedMiddle=[];
    for(const row of scan.complete_middle_transitions){
      const oldRaw=await read(row.before);
      need(same(H.identity(oldRaw),pin3(row.original_unpublished_locator)),"retained whole intermediate body "+row.role);
      const nextRaw=row.role.endsWith("Input")?inputRaws[row.role]:after[row.role];
      if(row.literals){
        let forward=oldRaw;
        for(const edit of row.literals){need(forward.split(edit.before).length-1===1,"intermediate source before occurrence "+row.role);forward=forward.replace(edit.before,edit.after)}
        need(forward===nextRaw,"entire intermediate source forward "+row.role);
        for(const edit of [...row.literals].reverse()){need(forward.split(edit.after).length-1===1,"intermediate source inverse occurrence "+row.role);forward=forward.replace(edit.after,edit.before)}
        need(forward===oldRaw,"entire intermediate source inverse "+row.role);
      }else{
        const middle=JSON.parse(oldRaw),value=copy(middle);
        const current=inputs[row.role],byPath=new Map(current.files.map(x=>[x.path,x]));
        const cascadePaths=new Set(scan.complete_middle_transitions.map(x=>x.after.path));
        if(row.role==="functionalInput"){value.programs.private_import_probe=CI.producer.probe;value.programs.reference=ap.reference}
        else if(row.role==="controllerInput"){value.fixed.functional_input=inputPins.functionalInput;value.programs.controller=ap.controller}
        else{value.fixed.controller=ap.controller;value.fixed.controller_input=inputPins.controllerInput;value.complete_unchanged_controller=inputPins.controllerInput;value.programs.workflow=ap.actions}
        value.files=value.files.map(x=>cascadePaths.has(x.path)?byPath.get(x.path):x);
        census(value,row.role==="functionalInput"?"full_file_bytes":"file_bytes");
        need(encode(value)===nextRaw,"independent full intermediate JSON cascade "+row.role);
        const inverse=copy(current),middleByPath=new Map(middle.files.map(x=>[x.path,x]));
        if(row.role==="functionalInput"){delete inverse.programs.private_import_probe;inverse.programs.reference=middle.programs.reference}
        else if(row.role==="controllerInput"){inverse.fixed.functional_input=middle.fixed.functional_input;inverse.programs.controller=middle.programs.controller}
        else{inverse.fixed.controller=middle.fixed.controller;inverse.fixed.controller_input=middle.fixed.controller_input;inverse.complete_unchanged_controller=middle.complete_unchanged_controller;inverse.programs.workflow=middle.programs.workflow}
        inverse.files=inverse.files.map(x=>cascadePaths.has(x.path)?middleByPath.get(x.path):x);
        census(inverse,row.role==="functionalInput"?"full_file_bytes":"file_bytes");
        need(encode(inverse)===oldRaw,"whole intermediate JSON inverse bytes "+row.role);
        need(same(value.files.map(x=>x.path),middle.files.map(x=>x.path)),"intermediate runtime paths unchanged "+row.role);
        const diff=(a,b,path=[])=>{if(same(a,b))return[];if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){return [...new Set([...Object.keys(a),...Object.keys(b)])].sort().flatMap(k=>diff(a[k],b[k],[...path,k]))}return[path]};
        need(same(diff(middle,value),row.JSON_changed_paths),"all intermediate JSON changed paths "+row.role);
      }
      retainedMiddle.push({role:row.role,retained_before:row.before,after:row.after,whole_forward_equal:true,whole_inverse_equal:true});
    }
    const oldDRaw=await read(scan.retained_intermediate_derivation.retained_payload);
    need(same(H.identity(oldDRaw),pin3(scan.retained_intermediate_derivation.original_locator)),"complete intermediate derivation physically retained");
    need(JSON.parse(oldDRaw).exact_change_counts.literal_operations===12
      &&scan.intermediate_never_qualified===true,"prior source-only author structural finding never transferred as execution qualification");
    for(const name of Object.keys(top(before.runner)))need(P[name]===top(before.runner)[name],"unchanged complete parent collector "+name);
    for(const name of Object.keys(top(before.controller)))need(K[name]===top(before.controller)[name],"unchanged complete controller "+name);
    need(S.bootstrap.includes('A.same(portable["producer"]["program"], I["programs"]["oracle"])')
      &&S.bootstrap.includes('A.same(portable["producer"]["input"], I["inputs"]["oracle"])'),"real complete bootstrap producer equality remains active");
    need(S.oracle_read.includes('result = P.read_installation(')&&S.oracle_read.includes('A.same(result, saved)')
      &&S.oracle_read.includes('job = C.consumer_context('),"real current parent nine-argument reader and whole stopped comparison");
    const consumer=top(authorityBodies["consumer.consumer"]);
    for(const name of ["run","read_installation"]){
      const sig=consumer[name]?.slice(0,consumer[name].indexOf(":\n")+1).replace(/\s+/g,"");
      need(sig===("def "+name+"(repository,input_path,input_sha256,origin_path,origin_sha256,producer_checkout,artifact_root,artifact_archive,output):").replace(/\s+/g,""),
        "fixed consumer actual nine positional arguments "+name);
    }
    need(S.bootstrap.includes("site=False")&&S.bootstrap.includes("bool(sys.flags.no_site) is (not site)"),"original actual CPython site flag gate");
    need(after.reference.includes('site=True')&&!after.native.includes("site=True")&&!after.runner.includes("site=True"),"reference-only site-enabled numerical child");
    need(!after.reference.includes("S.profile_read(")&&!after.native.includes("S.oracle_read("),"site reference cannot invoke SOURCE profile reader and native cannot invoke oracle parent reader");
    need(W.acquire.includes('"PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"')&&!W.acquire.includes("PRODUCER24_CHECKOUT"),"exact new stopped producer27 equality");
    need(authorityBodies["acquisition.checkout"].includes("PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT")
      &&authorityBodies["acquisition.checkout"].includes("PASS_COMPLETE_REAL_PRODUCER27_CHECKOUT"),"selected checkout emits the exact new status");
    need(authorityBodies["acquisition.support"].includes("frozen-pytorch-cpu-private-imports-")
      &&JSON.stringify(artifactContract).includes("frozen-pytorch-cpu-private-imports-"),"real private-import artifact prefix from selected authority and full contract");
    need(W.current_selection===top(before.actions).current_selection&&W.acquired===top(before.actions).acquired,"original real selection proof and complete acquisition readback unchanged");
    need(W.current_selection.includes("S.request_value(A,A.decode(raw))")&&W.current_selection.includes("A.collect_checkout(")
      &&W.current_selection.includes("A.verify_checkout("),"selected authority validates future real request with current Git proof");
    need(W.acquire.includes('origin["producer"]["context10"]["GITHUB_SHA"]==request["producer"]["head_sha"]')
      &&W.acquire.includes('origin["producer"]["context10"]["GITHUB_RUN_ID"]==str(request["producer"]["run_id"])'),
      "original producer historical context not fabricated or relabeled");
    const profileInput=JSON.parse(await read(C.fixed.profile_input));await read(F.cases);
    need(same(F.cases,F0.cases)&&F.case_count===37&&F.primary_calls===111&&same(F.forms,["method","function","operator"])
      &&F.dtype==="int64"&&F.requires_grad===false,"unchanged complete37 recipes and111 ordinary calls");
    need(same(F.client14,F0.client14)&&Object.keys(F.client14).length===14&&same(F.source_runtime,F0.source_runtime)
      &&F.profile===F0.profile,"all original14 client identities and integrated86 profile unchanged");
    need(S.profile_read===top(before.support).profile_read&&S.profile_read.includes("instructions=199786")
      &&S.profile_read.includes('value["all44_original_objects_exact_each"] is True'),"whole original profile reader and all source/build gates preserved");
    need(same(A.retained_files,C.retained_files)&&same(C.retained_files,C0.retained_files)
      &&same(C.retained_files,profileInput.retained_files)&&A.retained_files.length===68,"all68 complete retained pins unchanged across profile/controller/actions");
    need(A.retained_file_bytes===17070606&&A.retained_commit===C.retained_commit&&A.retained_tree===C.retained_tree,"same retained source commit/tree/census");
    need(same(F.budgets,F0.budgets)&&same(C.budget,C0.budget)&&same(A.budget,C.budget)&&same(A.outer_budget,A0.outer_budget),"all complete old inner and outer budgets preserved");
    need(F.outer_seconds===7800&&F.read_seconds===4200&&CI.budgets.run===4200&&CI.budgets.read===2400
      &&C.controller_seconds===18900&&C.grace_seconds===30,"all original numerical/consumer/controller phase limits");
    need(same(Object.values(A.outer_budget.step_minutes).slice().sort((a,b)=>a-b),[1,5,6,7,24,316])
      &&Object.values(A.outer_budget.step_minutes).reduce((s,n)=>s+n,0)===359
      &&A.outer_budget.total_step_minutes===359&&A.outer_budget.job_minutes===360,"actual six-step359/360 budget");
    need(A.outer_budget.old_controller_budget_retained_as_historical===true&&C.budget.total_step_minutes===357,"manual357 retained only as historical ledger");
    need(same(A.emission,A0.emission)&&A.emission.role_count===415&&A.emission.priority_count===239
      &&A.emission.roles.length===415&&A.emission.priorities.length===239,"entire original415 roles and239 priorities preserved in order");
    need(A.emission.console_bytes===2097152&&A.emission.partial_payloads===false,"original complete2MiB console no partial outputs");
    need(same(F.same_job,F0.same_job)&&same(C.environment,C0.environment)&&A.job==="portable-pytorch-source-oracle","actual same-job parent/BASE3/site/context contracts unchanged");
    need(same(F.readiness,F0.readiness)&&same(C.readiness,C0.readiness)&&same(A.readiness,A0.readiness),"all original readiness/qualification boundaries retained");
    need(A.activation.selection_file_created===false&&A.activation.successful_producer_required_before_activation===true
      &&!A.files.some(x=>x.path===A.selection_path)&&A.activation.only_push_path===A.selection_path,"future real selection absent and no automatic activation");
    need(D.scope.workflow_yaml_created===false&&D.scope.refs_written===false&&D.scope.actions_accessed===false,"no YAML/ref/Actions work claimed");
    await read(D.predecessors.functional_controller);await read(D.predecessors.actions);
    return {
      schema:"heptatorch.portable-power.private-import-authority-author-review.v1",
      status:"PASS_COMPLETE_SMALL_SOURCE_SUCCESSOR_REVIEW_ONLY",
      review_kind:"Author static/API/whole-source inverse and exact descriptor-union review; not independent peer or runtime execution",
      derivation:DERIVATION,authority_ready:D.authority.ready,
      checks:checks.length,whole_files:reads.length,whole_bytes:reads.reduce((s,r)=>s+r.bytes,0),whole_inputs:reads,
      program_derivations:programs,input_derivations:inputComparisons,private_import_scan_correction:{original_probe:CI.producer.probe,only_reference_final_scan_changed:true,whole_original_probe_reused:true,no_name_only_exemptions:true,retained_middle:retainedMiddle,actual_execution_claimed:false},
      exact_changes:{programs:8,literals:literalCount,JSON_fields:fieldCount,top_level_definitions:topCount,unchanged_top_level_definitions:topUnchanged,
        all_definitions_including_nested:definitionCount,unchanged_definitions_including_nested:unchangedCount},
      runtime_unions:runtime,
      interfaces:{consumer_positional_arguments:9,producer_files:25,producer_checkout_files:27,exact_checkout_status:"PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT",
        producer_program:F.programs.oracle,producer_input:F.inputs.oracle,consumer:F.programs.portable_oracle,common:F.programs.portable_common,
        historical_and_current_contexts_separate:true,whole_original_readback_required:true,only_reference_site_enabled:true,
        profile:F.profile,client14_count:14,case_count:37,primary_calls:111,retained_files:68},
      budgets:{functional_run:7800,functional_read:4200,consumer_run:4200,consumer_independent_read:2400,controller:18900,grace:30,
        legacy_manual_minutes:357,legacy_ledger_historical_only:true,actual_actions_minutes:359,job_minutes:360,actual_duration_fit_pending:true},
      emission:{roles:415,priorities:239,console_bytes:2097152,whole_original_lists_equal:true},
      future_selection_path:A.selection_path,
      qualification:{actual_CPython:false,actual_Torch:false,actual_native:false,ZIP_download:false,artifact_verified_here:false,
        all_runtime_bodies_read:false,source_profile_qualification_transferred:false,native_numeric_qualification:false,full_PyTorch_qualification:false},
      limits:["This review reads the fixed small changed programs, their exact predecessors, selected authority interfaces and inputs only.",
        "The207/220/239 execution closures are exact complete descriptor unions; their30MB runtime bodies are not re-read here.",
        "No actual selection, acquisition, producer checkout, portable install,37-case run, CPython compile, workflow activation or ref mutation is performed.",
        "The original repeated complete reads, process trees, streams, report limits and time bounds still require actual successful execution."],
      check_labels:checks
    };
  })();
}
