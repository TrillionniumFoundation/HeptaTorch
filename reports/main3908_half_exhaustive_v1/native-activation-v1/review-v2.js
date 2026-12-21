async function reviewMain3908AutomaticActivation(input,readSource,U,G){
 const checks=[],reads=[],cache=new Map(),seen=new Map();
 const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b),id=U.identity;
 function check(ok,label){if(!ok)throw Error(label);checks.push({label,status:"PASS"});}
 async function whole(pin){
  check(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete immutable pin "+(pin.path||pin.blob_sha));
  let raw=cache.get(pin.blob_sha);if(raw===undefined){raw=await readSource(pin);check(typeof raw==="string","complete SOURCE text return "+pin.blob_sha);cache.set(pin.blob_sha,raw);reads.push({pin,observed:id(raw)});}
  check(same(id(raw),{bytes:pin.bytes,sha256:pin.sha256})&&G(raw,U)===pin.blob_sha,"whole SOURCE identity "+(pin.path||pin.blob_sha));return raw;
 }
 async function logical(pin){
  const raw=await whole(pin),data=JSON.parse(raw);
  if(data.schema!=="heptatorch.main3908.activation.complete-source-parts.v1")return raw;
  check(data.aggregate_blob_created===false&&data.encoding==="UTF-8","explicit logical aggregate not fetched "+data.logical_path);
  const parts=[];let bytes=0,chars=0;
  for(const p of data.parts){check(p.index===parts.length&&p.byte_offset===bytes&&p.character_offset===chars&&p.storage.bytes<=900000,"complete contiguous source piece "+data.logical_path+"/"+p.index);const s=await whole(p.storage);parts.push(s);bytes+=id(s).bytes;chars+=s.length;}
  const joined=parts.join("");check(same(id(joined),{bytes:data.whole.bytes,sha256:data.whole.sha256})&&G(joined,U)===data.whole.blob_sha,"whole logical source exact identity "+data.logical_path);return joined;
 }
 check(input.schema==="heptatorch.main3908.automatic-activation.fixed-source-input.v1"&&input.source_only===true&&input.base_publication==="e71423fbfafc906ae0e9706adad90662ce0a7cba","exact activation successor SOURCE input");
 const rows={},after={},derivations={},interfaces={};
 for(const [path,p]of Object.entries(input.beforeimages)){check(p.path===path,"exact before path "+path);rows[path]={path,pin:p,raw:await whole(p)};}
 for(const [path,p]of Object.entries(input.new_sources)){check(!rows[path]&&p.path===path,"new standalone namespace "+path);rows[path]={path,pin:p,raw:await whole(p)};}
 for(const [path,p]of Object.entries(input.afterimages)){check(rows[path]&&p.path===path,"existing after path "+path);after[path]={path,pin:p,raw:await whole(p)};}
 for(const [path,p]of Object.entries(input.complete_derivations))derivations[path]=JSON.parse(await logical(p));
 for(const [path,p]of Object.entries(input.source_interfaces)){interfaces[path]={pin:p,raw:await whole(p)};check(p.path===path,"actual unchanged interface path "+path);}
 const edit=await whole(input.utilities.edits),coreCode=await whole(input.generators.core),wfCode=await whole(input.generators.workflows);
 check(await whole(input.utilities.identity)!==""&&await whole(input.utilities.git)!=="","complete unchanged identity helpers bound");
 const core=new Function(coreCode+";return generateMain3908AutomaticActivationCore;")()(rows,U,G,edit);
 check(core.outputs.length===14,"all fourteen exact core afterimages regenerated");
 for(const r of core.outputs){check(r.raw===after[r.path].raw&&same(r.pin,after[r.path].pin),"whole fresh core output "+r.path);check(same(r.derivation,derivations[r.path]),"complete fresh before/after and every inverse "+r.path);}
 const wf=new Function(wfCode+";return generateMain3908ActivationWorkflows;")()(rows,core,U,G,edit);
 check(wf.outputs.length===3,"three exact dependent workflow afterimages");
 for(const r of wf.outputs){check(r.raw===after[r.path].raw&&same(r.pin,after[r.path].pin),"whole fresh workflow output "+r.path);check(same(r.derivation,derivations[r.path]),"complete fresh workflow edit ledger "+r.path);}
 check(Object.keys(rows).length===21&&Object.keys(after).length===17&&Object.keys(input.new_sources).length===4,"exact four new and seventeen changed production files");
 const N="tools/current_runtime/main3908_exp_native_v1",A="tests/main3908_exp_public48_v1",W="tools/current_runtime/main3908_exp_application_gate_v1",R="tests/main3908_exp_callers13_v1",H="tools/current_runtime/main3908_half_exhaustive_v1",P="tools/current_runtime/main3908_half_prepared_inputs_v1",S="tools/current_runtime/main3908_exp_production_callers_v1",D="tools/current_runtime/main3908_exp_direct_helper_v1";
 const old=p=>JSON.parse(rows[p].raw),now=p=>JSON.parse(after[p]?.raw||rows[p].raw),raw=p=>after[p]?.raw||rows[p]?.raw||interfaces[p]?.raw;
 function changedOnly(path,allowed){const a=old(path),b=now(path);check(Object.keys(a).every(k=>Object.prototype.hasOwnProperty.call(b,k)),"all original contract fields retained "+path);for(const k of Object.keys(a))if(!allowed.includes(k))check(same(a[k],b[k]),"whole original contract field unchanged "+path+"#"+k);for(const k of Object.keys(b))check(Object.prototype.hasOwnProperty.call(a,k)||allowed.includes(k),"no undeclared new contract field "+path+"#"+k);}
 changedOnly(N+"/contract.json",["native_execution_enabled"]);
 changedOnly(A+"/original16/contract.json",["native_contract","native_producer_files","execution_enabled"]);
 changedOnly(A+"/contract.json",["execution_enabled","native_producer","source_contract","original_adam16_replay","local_inputs","source_derivation"]);
 changedOnly(W+"/contract.json",["native_contract","application_contract","native_execution_enabled","complete_repository_inputs","local_inputs"]);
 changedOnly(R+"/contract.json",["execution_enabled","application_contract","native_contract","local_inputs"]);
 changedOnly(H+"/contract.json",["execution_enabled","application_contract","native_contract","original_inputs","local_inputs","preserved_Caller13_source_roster","native_gate_activation"]);
 for(const p of [S,D]){changedOnly(p+"/contract.json",["native_contract","application_contract"]);check(now(p+"/contract.json").execution_enabled===false,"separate independent suite remains disabled "+p);}
 const native=now(N+"/contract.json"),app=now(A+"/contract.json"),sub=now(A+"/original16/contract.json"),window=now(W+"/contract.json"),caller=now(R+"/contract.json"),half=now(H+"/contract.json"),prep=now(P+"/inputs.json");
 for(const [p,key]of [[N,"native_execution_enabled"],[A,"execution_enabled"],[A+"/original16","execution_enabled"],[W,"native_execution_enabled"],[R,"execution_enabled"],[H,"execution_enabled"]])check(now(p+"/contract.json")[key]===true,"explicit exact true activation "+p);
 const q=native.source_preflight_actual_receipt;
 check(same(q,old(N+"/contract.json").source_preflight_actual_receipt)&&same(q,app.source_preflight_actual_receipt)&&same(q,sub.actual_source_preflight),"all complete original actual SOURCE receipt fields preserved across consumers");
 check(same(id(canonical(q)),core.activation.actual_main_SOURCE_qualification)&&q.publication==="2954cb36c7a73f192bfc34af39843391b008a55f"&&q.source_publication==="6305ec7f34cf8b64033b88d962d6fc36bd79fa2d","entire real receipt identity and both actual publications");
 check(q.native_execution_activated===false&&q.numerical_qualification_transferred===false&&q.current_native_image===null,"historical SOURCE qualification not relabeled as new native success");
 check(native.runtime_qualified===false&&native.current_runtime_image===null&&native.current_runtime_ELF===null&&native.current_runtime_stack===null&&app.runtime_qualified===false&&app.current_runtime_image===null,"new code does not fabricate cold images ELF stack or runtime qualification");
 for(const key of ["comparison","expected_populations","combined_expected_populations","original_resource_limits","original_comparator_negative_controls","public_fields","archived_reference_fields","profiles"])check(same(app[key],old(A+"/contract.json")[key]),"all original48 mathematical and lifecycle obligation "+key);
 for(const key of ["full_Half_obligations","current_F64_obligations","original597_outstanding","original_limits_preserved","historical_refusals_per_family","complete_encoding_population","qualification"])check(same(half[key],old(H+"/contract.json")[key]),"all complete Half/currentF64 separate obligations "+key);
 check(half.original_AD597_qualified===false&&half.current_native_image===null&&half.source_preflight_actual_receipt===null,"original597 and new actual Half observations remain outstanding");
 const nId=id(raw(N+"/contract.json")),aId=id(raw(A+"/contract.json")),rId=id(raw(R+"/contract.json"));
 for(const [path,c]of [[A,app],[R,caller],[H,half],[W,window],[S,now(S+"/contract.json")],[D,now(D+"/contract.json")]]){const pin=c.native_contract||c.native_producer.contract;check(same(pin,nId),"all exact active native consumer identity "+path);}
 check(same(sub.native_producer_files[N+"/contract.json"],nId)&&same(app.source_contract,nId)&&same(app.original_adam16_replay.contract,id(raw(A+"/original16/contract.json"))),"original16 entire exact native/file contract closure");
 check(same(half.original_inputs[N+"/contract.json"],nId)&&same(half.original_inputs[A+"/contract.json"],aId)&&same(half.original_inputs[R+"/contract.json"],rId),"all three Half original input identities follow activation");
 const src=wf.complete_SOURCE_inputs,run=wf.complete_runtime_inputs;
 function bind(path,wanted,scope){check(same(src[path],wanted),"whole fixed SOURCE dependency "+scope+"/"+path);}
 function locals(prefix,values){for(const [name,p]of Object.entries(values))bind(prefix+"/"+name,p,prefix);}
 locals(N,native.local_inputs);for(const [name,p]of Object.entries(native.repository_inputs))bind(name,p,"native repository");
 locals(A,app.local_inputs);locals(W,window.local_inputs);for(const [name,p]of Object.entries(window.complete_repository_inputs))bind(name,p,"complete window");
 for(const [prefix,c]of [[R,caller],[H,half]]){locals(prefix,c.local_inputs);for(const [name,p]of Object.entries(c.original_inputs))bind(name,p,prefix);}
 locals(P,prep.local_inputs);for(const [name,p]of Object.entries(prep.source_inputs))bind(name,p,P);
 for(const [path,p]of Object.entries(input.afterimages))if(!path.startsWith(".github/workflows/"))bind(path,{bytes:p.bytes,sha256:p.sha256},"all active production");
 for(const [path,p]of Object.entries(input.new_sources))bind(path,{bytes:p.bytes,sha256:p.sha256},"all new standalone sources");
 check(Object.keys(src).length===855&&Object.keys(run).length===867,"exact SOURCE855 and runtime867 populations");
 for(const [path,p]of Object.entries(src)){check(same(p,run[path]),"same complete SOURCE bytes in runtime "+path);check(!/evidence\.tar\.xz\.part/.test(path),"SOURCE excludes original compressed archive parts "+path);}
 const extras=Object.keys(run).filter(p=>!Object.prototype.hasOwnProperty.call(src,p));check(extras.length===12&&same(extras,prep.archive_part_git_metadata.map(p=>p.path)),"exact twelve runtime-only original archive paths in original order");
 for(const p of prep.archive_part_git_metadata)check(same(run[p.path],{bytes:p.bytes,sha256:p.sha256})&&p.body_read===false,"runtime only original whole archive identity "+p.path);
 const main=raw(".github/workflows/hia-main3908-exp-native.yml"),prior=rows[".github/workflows/hia-main3908-exp-native.yml"].raw;
 function names(section){return [...section.matchAll(/^      -(?: name: "([^"]+)"|[ \t]*\n        name: "([^"]+)")/gm)].map(m=>m[1]||m[2]);}
 const oldSource=prior.split("\n  native:\n")[0],oldNative=prior.split("\n  native:\n")[1],newSource=main.split("\n  native:\n")[0],newNative=main.split("\n  native:\n")[1];
 check(names(oldSource).length===5&&names(newSource).length===7&&names(oldNative).length===20&&names(newNative).length===23,"actual YAML step population; not all six-space list entries");
 const oldNativeNames=names(oldNative),newNativeNames=names(newNative);let at=-1;for(const name of oldNativeNames){const p=newNativeNames.indexOf(name);check(p>at,"all original native steps preserved in order "+name);at=p;}
 const oldSourceNames=names(oldSource).map(n=>n.replace("all635","all855")),newSourceNames=names(newSource);at=-1;for(const name of oldSourceNames){const p=newSourceNames.indexOf(name);check(p>at,"all original SOURCE steps preserved in order "+name);at=p;}
 check(newNative.includes('needs: "source_controls"\n    if: "${{ needs.source_controls.result == \'success\' }}"')&&newSource.includes('id: "half_inputs_source"')&&newSource.includes('id: "complete_half_source"'),"mandatory same-revision source-before-native automatic gate");
 const originalPhases=[...oldNative.matchAll(/main3908_exp_native_v1\/run\.py --phase ([a-z-]+)/g)].map(m=>m[1]),currentPhases=[...newNative.matchAll(/main3908_exp_native_v1\/run\.py --phase ([a-z-]+)/g)].map(m=>m[1]);
 check(same(originalPhases,currentPhases),"every original native qualification phase command in original order");
 for(const s of ['timeout-minutes: 60','timeout-minutes: 360','retention-days: 14','if-no-files-found: "error"','include-hidden-files: true'])check(main.includes(s),"original CI bound retained "+s);
 const sparse=[...main.matchAll(/^          sparse-checkout: \|\n(?:            .*\n)+/gm)];check(sparse.length===5,"all five original checkout roles retained");
 for(const [i,map]of [[0,src],[1,run]]){const entries=sparse[i][0].split("\n").slice(1).filter(Boolean).map(x=>x.trim());for(const path of Object.keys(map))check(entries.some(root=>root===path||path.startsWith(root+"/")),"complete primary checkout covers "+i+"/"+path);const at=sparse[i].index;check(main.slice(at-50,at).includes("sparse-checkout-cone-mode: false"),"explicit file-capable sparse mode "+i);}
 const oldSparse=[...prior.matchAll(/^          sparse-checkout: \|\n(?:            .*\n)+/gm)];for(let i=2;i<5;i++)check(sparse[i][0]===oldSparse[i][0],"whole original independent checkout unchanged "+i);
 check(main.includes('--prepared-runtime "$RUNNER_TEMP/hia-main3908-half-fixed858" --reference-preparation "$RUNNER_TEMP/hia-main3908-exp-callers13/reference-preparation.json"'),"actual prepared source/tools and original private Torch report passed to run.py");
 check(main.includes('steps.remaining13.outcome == \'success\' && steps.half_inputs.outcome == \'success\'')&&main.includes('--manifest-sha256 '+id(raw(P+"/inputs.json")).sha256),"mandatory successful same-job preparation and Caller13 before complete numerical gate");
 check(main.includes('path: |\n            ${{ runner.temp }}/hia-main3908-half-fixed858/\n            ${{ runner.temp }}/hia-main3908-half-inputs-process/\n            ${{ runner.temp }}/hia-main3908-complete-half-current51/\n            ${{ runner.temp }}/hia-main3908-complete-half-process/'),"complete separate outputs, raw process stdout/stderr and failures uploaded");
 for(const command of [P+"/check_source.py",H+"/check_source.py",P+"/prepare.py",H+"/run.py"])check(main.includes("python3.12 -I -S -B "+command),"exact isolated actual command interface "+command);
 const helper=raw(P+"/prepare.py"),sourceCheck=raw(P+"/check_source.py"),originalRecover=interfaces["tools/current_runtime/unified_autograd/prepare.py"].raw,fixed=interfaces["tools/current_runtime/unified_autograd/fixed.py"].raw;
 const pathList=JSON.parse(helper.slice(helper.indexOf("SOURCE_PATHS = [")+"SOURCE_PATHS = ".length,helper.indexOf("\n]\n",helper.indexOf("SOURCE_PATHS = ["))+2));
 check(same(pathList,Object.keys(prep.source_inputs))&&pathList.length===33,"complete33 transitive original preparation sources, ordered exact");
 check(originalRecover.includes("def recover(repository, output):")&&fixed.includes("def compose(parent848):")&&helper.includes('original_recovery = original.recover(repository, output/"inputs")')&&helper.includes("source, complete_projection = fixed.compose(parent)"),"actual fixed original recover and composer signatures and returns");
 for(const phrase of ["not member.isfile() or member.size != size","data = archive.extractfile(member).read(size + 1)","if set(found) != set(INPUTS):","archive_path.unlink()"])check(originalRecover.includes(phrase),"unchanged original bounded archive selection "+phrase);
 check((helper.match(/original\.recover\(/g)||[]).length===1&&(helper.match(/fixed\.compose\(/g)||[]).length===1&&!/subprocess\.(run|Popen)|original\.main\(|fixed\.main\(|fixed\.write_source\(/.test(helper),"helper invokes exactly recovery and compose, no old six-build driver or tools");
 const metadata=JSON.parse(interfaces["validation/unified-round-arg-20261204/members.json"].raw),index=JSON.parse(interfaces["validation/unified-round-arg-20261204/archive.json"].raw);
 check(metadata.length===258&&new Set(metadata.map(r=>r.path)).size===258&&same(index,prep.complete_archive_index),"entire original archive inventory and index without reading compressed bodies");
 for(const [name,p]of Object.entries(prep.recovered_inputs)){const row=metadata.find(r=>r.path===name);check(row&&row.bytes===p.bytes&&row.sha256===p.sha256,"all three selected original source/tool identities "+name);}
 check(Object.keys(prep.recovered_inputs).length===3&&prep.functions===858&&prep.native_tools_executed===false&&prep.historical_runtime_qualified===false&&prep.current_runtime_qualified===false,"preparation grants no numerical or image qualification");
 check(sourceCheck.includes('"/evidence.tar.xz.part" in values[0]')&&sourceCheck.includes('original_recover_invoked=False,original_composition_invoked=False')&&sourceCheck.includes('bad("numeric true substitute",lambda v:v.update(native_tools_recovered_at_their_fixed_identities=1))'),"real future SOURCE gate rejects archive reads and has explicit type/custody controls");
 const currentHalfCheck=raw(H+"/check_source.py"),oldHalfCheck=rows[H+"/check_source.py"].raw;
 const mathStart='        ledger=C.decode(raw(HERE/"observer-derivations.json"))',mathEnd='        reject("NON_NATIVE pending activation"';
 check(currentHalfCheck.slice(currentHalfCheck.indexOf(mathStart),currentHalfCheck.indexOf(mathEnd))===oldHalfCheck.slice(oldHalfCheck.indexOf(mathStart),oldHalfCheck.indexOf(mathEnd)),"whole original Half population, source inverses, all comparator/Owner interface SOURCE predicates untouched");
 for(const text of ['config["execution_enabled"] is True','native["native_execution_enabled"] is True','application["execution_enabled"] is True','C.canonical(config["native_gate_activation"])==C.canonical(expected)','C.identity(C.canonical(q).encode())==expected["actual_main_SOURCE_qualification"]'])check(currentHalfCheck.includes(text),"actual strict SOURCE activation predicate "+text);
 check(currentHalfCheck.includes('active=True')&&!currentHalfCheck.includes('active=False'),"Half SOURCE does not accept inactive bool shape");
 for(const text of ["disabled Half exact activation","disabled native exact activation","disabled application exact activation","altered real SOURCE receipt"])check(currentHalfCheck.includes(text),"future real CPython actual activation rejection "+text);
 for(const [path,row]of Object.entries(input.source_interfaces))check(!Object.prototype.hasOwnProperty.call(input.afterimages,path),"actual original interface source not edited "+path);
 const sourceNoConcurrency=wf.original_Source_concurrency_field_present===false&&wf.original_SOURCE_job_needs_present===false;
 check(sourceNoConcurrency&&wf.queue_root_cause==="UNKNOWN","observed SOURCE scheduling configuration does not infer invisible queue cause");
 const lead=JSON.parse(await whole(input.original597_lead));check(lead!==null&&typeof lead==="object","original597 recovery lead retained without claiming recovered reference");
 await whole(input.authoring_history);
 return{schema:"heptatorch.main3908.automatic-activation.complete-source-review.v1",status:"PASS_EXACT_AUTOMATIC_ACTIVATION_SOURCE_ONLY",complete_checks:checks,check_count:checks.length,complete_source_reads:reads,unique_whole_reads:reads.length,bytes_read:reads.reduce((n,r)=>n+r.pin.bytes,0),production_files:21,new_production_files:4,changed_production_files:17,complete_production:[...Object.values(input.afterimages),...Object.values(input.new_sources)],counts:{SOURCE_inputs:855,runtime_inputs:867,original_runtime_archive_parts:12,historical_inputs:135,main_SOURCE_steps:7,main_native_steps:23,Half_standalone_SOURCE_steps:3,scalar_standalone_SOURCE_steps:4},exact_activation:core.activation,original597_reference_recovered:false,original597_qualified:false,queue_root_cause:"UNKNOWN",source_generators_executed_in_JS:true,CPython_executed:false,native_executed:false,Torch_executed:false,archive_part_bodies_read:false,numerical_qualified:false};
}
