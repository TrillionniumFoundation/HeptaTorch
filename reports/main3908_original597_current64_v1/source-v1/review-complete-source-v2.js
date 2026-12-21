function review597Bindings(ctx){
 const {input,check:ok,raw,prod,pin,eq,simple,U}=ctx;
 const config=JSON.parse(prod("contract.json")),lineage=JSON.parse(prod("source-lineage.json")),half=JSON.parse(raw("parent_half_contract"));
 const tree=JSON.parse(raw("before_tree"));
 ok(tree.source_commit===input.source_base&&tree.complete_response.sha==="24fd7515e1b65592a83697bf5f5ff5d5c622dbc4"&&tree.complete_response.truncated===false&&tree.complete_response.tree.length===925,"complete fixed before directory");
 ok(!tree.complete_response.tree.some(r=>r.path==="main3908_original597_v1"),"new namespace absent in fixed before tree");
 ok(config.source_reference_base===input.source_base&&config.current_native_image===null&&config.execution_enabled===true,"exact current activation without claimed image");
 ok(Object.keys(config.local_inputs).length===19&&Object.keys(config.original_inputs).length===100&&Object.keys(config.recovered_inputs).length===11,"131 fixed inputs including contract");
 ok(eq(config.original_inputs,half.original_inputs),"all100 original dependencies exactly retained");
 ok(eq(config.native_contract,half.native_contract)&&eq(config.application_contract,half.application_contract)&&eq(config.source,half.source)&&eq(config.native_gate_activation.complete_original_activation_record,half.native_gate_activation),"whole current native/application activation");
 for(const [name,p]of Object.entries(config.local_inputs))ok(eq(simple(pin(name)),p),"whole local contract binding "+name);
 ok(Object.keys(config.local_inputs).filter(n=>n.endsWith(".py")).length===17,"all17 current Python sources");
 ok(Object.values(config.qualification).every(v=>v===false)&&config.historical_numerical_qualification_inherited===false&&config.historical_population_identity_recreated===false&&config.historical_reference_binary_inventory_recovered===false&&config.historical_reference_producer_bodies_recovered===false,"no actual qualification and all historical gaps explicit");
 ok(config.native_gate_activation.same_job_complete_current597_SOURCE_required===true&&config.native_gate_activation.independent_fixed_Torch_provenance_required===true&&config.native_gate_activation.both_complete_cold_images_required===true&&config.native_gate_activation.per_case_source_or_numerical_sampling===false,"full mandatory gates");
 ok(eq(config.population_counts,{cases:597,forward_calls:777,backward_calls:1791,input_elements:59968,leaf_gradient_observations:1791,retained_gradient_observations:2331}),"complete original population obligations");
 ok(config.member_raw_limit===16777216&&config.window_raw_limit===67108864&&eq(config.original_limits_preserved,half.original_limits_preserved),"unchanged member/window/frame/Owner/resource limits");
 ok(config.evidence_transport_scope.raw_file_grouping_is_not_transport_admission===true&&config.evidence_transport_scope.original_archive_or_log_decoder_called===false,"output grouping is not transport qualification");
 for(const row of [...lineage.original_numeric_bodies_unchanged,...lineage.original_private_provenance_bodies_unchanged]){
   ok(eq(simple(row.identity),simple(pin(row.to)))&&row.identity.blob_sha===pin(row.to).blob_sha,"whole unchanged original body "+row.to);
   const old=config.original_inputs[row.from]||half.local_inputs[row.from.split("/").pop()];
   ok(eq(old,simple(pin(row.to))),"complete predecessor identity "+row.from);
 }
 function edits(before,after,rows,label){
   let value=before;
   for(let i=0;i<rows.length;i++){const e=rows[i];ok(Number.isSafeInteger(e.character_offset)&&e.character_offset>=0&&value.slice(e.character_offset,e.character_offset+e.before.length)===e.before,label+" forward fragment "+i);value=value.slice(0,e.character_offset)+e.after+value.slice(e.character_offset+e.before.length);}
   ok(value===after,label+" whole forward");
   for(let i=rows.length-1;i>=0;i--){const e=rows[i];ok(value.slice(e.character_offset,e.character_offset+e.after.length)===e.after,label+" inverse fragment "+i);value=value.slice(0,e.character_offset)+e.before+value.slice(e.character_offset+e.after.length);}
   ok(value===before,label+" whole inverse");let twice=before;for(const e of rows)twice=twice.slice(0,e.character_offset)+e.after+twice.slice(e.character_offset+e.before.length);ok(twice===after,label+" complete reverse-to-forward");
 }
 const originals={"common.py":"parent_common","reference.py":"parent_reference","observations.py":"parent_observations"};
 ok(lineage.complete_adapters.length===3&&lineage.complete_adapters.map(r=>r.edits.length).join(",")==="6,6,1","three complete adapters");
 for(const row of lineage.complete_adapters){ok(row.before===raw(originals[row.path])&&row.after===prod(row.path),"complete before/after "+row.path);edits(row.before,row.after,row.edits,row.path);}
 for(const row of lineage.explicit_authored_helpers)ok(row.before===null&&eq(simple(row.identity),simple(pin(row.path)))&&row.identity.blob_sha===pin(row.path).blob_sha,"new helper "+row.path);
 ok(lineage.third_party_decoder.executed_by_new_collector===false&&lineage.third_party_decoder.copied_into_new_production_namespace===false&&lineage.third_party_decoder.recovery_license_and_notices_kept_in_separate_upstream_paths===true,"GPL decoder separate from new collector");
 function def(body,name){const start=body.indexOf("def "+name+"(");ok(start>=0,"whole definition "+name);const end=body.indexOf("\ndef ",start+4);return body.slice(start,end<0?body.length:end);}
 const beforeRef=raw("parent_reference"),afterRef=prod("reference.py");
 ok(def(beforeRef,"literal")===def(afterRef,"literal"),"whole original binary64 literal constructor");
 const oldObserve=def(beforeRef,"observe"),newObserve=def(afterRef,"observe");
 const middle=oldObserve.slice(oldObserve.indexOf("    else:\n")+10,oldObserve.indexOf('    C.need(bytes(torch.get_rng_state()'));
 const expected=middle.split("\n").map(line=>line.startsWith("    ")?line.slice(4):line).join("\n").replaceAll("f64_cases.NAMES","population.NAMES");
 ok(expected===newObserve.slice(newObserve.indexOf("    nodes=[source]"),newObserve.indexOf('    C.need(bytes(torch.get_rng_state()')),"complete old AD Torch body except indentation and bound name");
 const oldControl=raw("prior_control_source"),controlDerive=JSON.parse(raw("control_source_derivation"));
 ok(controlDerive.edits?.length===2,"two declared reserved-keyword corrections");
 edits(oldControl,prod("check_source.py"),controlDerive.edits,"source controls keyword correction");
 ok(!/\bdict\(\s*pass\s*=/.test(prod("check_source.py"))&&oldControl.includes("pass=True"),"old invalid candidate preserved and correction applied before actual");
 const before=raw("workflow_before"),after=raw("workflow_after"),wi=JSON.parse(raw("workflow_generator_input")),wd=JSON.parse(raw("workflow_derivation"));
 const generate=new Function(raw("workflow_generator")+";return deriveOriginal597Workflow;")();
 const generated=generate(before,wi,U),{complete_after,...meta}=generated;
 ok(complete_after===after,"complete generated workflow");
 ok(eq({...meta,before_pin:wi.before,after_pin:ctx.byRole.get("workflow_after").pin},wd),"whole saved workflow derivation including exact before/after pins");
 ok(generated.edits.length===12,"only12 declared workflow edits");edits(before,after,generated.edits,"workflow");
 function maps(value){
   const rows=[];for(const m of value.matchAll(/^\s*pins = \{/gm)){let at=m.index+m[0].lastIndexOf("{"),depth=0,inString=false,escape=false,end=-1;
     for(let i=at;i<value.length;i++){const c=value[i];if(inString){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')inString=false;}else if(c==='"')inString=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0){end=i+1;break;}}
     ok(end>at,"whole embedded pin JSON");rows.push(JSON.parse(value.slice(at,end)));
   }return rows;
 }
 const oldMaps=maps(before),newMaps=maps(after);
 ok(oldMaps.map(x=>Object.keys(x).length).join(",")==="855,867,135,5"&&newMaps.map(x=>Object.keys(x).length).join(",")==="886,898,135,5","complete before/after job pin populations");
 for(let i=0;i<4;i++)for(const [name,p]of Object.entries(oldMaps[i]))ok(eq(newMaps[i][name],p),"old map"+i+" retained "+name);
 for(const [path,p]of Object.entries(config.original_inputs))ok(eq(oldMaps[0][path],p)&&eq(oldMaps[1][path],p),"original dependency in both maps "+path);
 const added={...Object.fromEntries(Object.keys(config.local_inputs).concat("contract.json").map(n=>[input.namespace+"/"+n,simple(pin(n))])),...config.recovered_inputs};
 ok(eq(added,wi.new_fixed_inputs)&&Object.keys(added).length===31&&wi.contract_sha256===pin("contract.json").sha256,"all20 new files and11 recovered inputs in exact workflow");
 const sparse=[...after.matchAll(/          sparse-checkout: \|\n([\s\S]*?)(?=\n      -|\n    [A-Za-z_]|\n  [A-Za-z_]|$)/g)].slice(0,2).map(m=>m[1].split("\n").map(s=>s.trim()).filter(Boolean));
 ok(sparse.length===2,"two full actual producer checkouts");
 for(const [path,p]of Object.entries(added))for(let i=0;i<2;i++)ok(eq(newMaps[i][path],p)&&sparse[i].includes(path),"same full new input checkout/map"+i+" "+path);
 ok(after.includes('needs: "source_controls"\n    if: "${{ needs.source_controls.result == \'success\' }}"')&&after.includes("timeout-minutes: 60")&&after.includes("timeout-minutes: 360"),"original job gating/deadlines");
 ok(after.indexOf('id: "original597_source"')<after.indexOf('name: "Save complete SOURCE reports and failures"')&&after.indexOf('id: "original597"')<after.indexOf('name: "Preserve every original attempted tool input without changing failures"'),"new complete gates before old custody/upload");
 ok(after.includes('if: "always() && steps.cold.outcome == \'success\' && steps.source.outcome == \'success\' && steps.remaining13.outcome == \'success\'"')&&after.includes('id: "original597_upload"')&&after.includes('name: "hia-main3908-original597-${{ github.run_id }}-${{ github.run_attempt }}"'),"current prerequisites and separate complete artifact");
 for(const n of ["check_source.py","run.py"])ok(after.includes("tools/current_runtime/main3908_original597_v1/"+n)&&after.includes("--contract-sha256 "+pin("contract.json").sha256),"whole CLI pin "+n);
 return {config,added,whole_adapter_edits:13,whole_workflow_edits:12};
}
function review597Interfaces(ctx,config){
 const {check:ok,raw,prod}=ctx;
 function has(role,values){const body=role.startsWith("production:")?prod(role.slice(11)):raw(role);for(const s of values)ok(body.includes(s),"actual source interface "+role+" : "+s);}
 has("original_process",["def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):","env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","stdout_EOF=False, stderr_EOF=False","receipt['execution_error']","return receipt"]);
 has("original_app_common",['PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")','before.st_nlink==1','state(os.fstat(stream.fileno()))==state(before)','raw=stream.read()','len(raw)==before.st_size']);
 has("original_app_admission",['def admit(producer,root,base,upstream,current_context,config):','c["native_execution_enabled"] is True','K.check_native_arguments','E.readback','units_per_cold=64,Owner_imports=21','actual_ELF_relocation_rows_bound_per_cold=32729,strict_global_relocation_limit=32768']);
 has("production:common.py",['config["execution_enabled"] is True','app["execution_enabled"] is True and native["native_execution_enabled"] is True','bound["actual_ELF_relocation_rows_bound_per_cold"]==32729','saved["stdout_EOF"] is True and saved["stderr_EOF"] is True','saved["cleanup_errors"]==[]','saved["terminated_process_groups"]==[]','if channel=="stderr":need(data==b""','self.inner=G.Inputs()','def finish(self):return self.inner.finish()']);
 has("production:private_reference.py",['C.environment(torch=True)','custody.begin_torch_capture','custody.finish_torch_capture','len(prov["checks"])==11','fixed["ROWS"]==[]','custody.record_reference','capture_wheel_entities','finish_wheel_entities','custody.read_reference','custody.read_wheel_entities']);
 has("production:reference_preparation.py",['original.check_process(C,G,directory,row,argv,timeout)','209530490','0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3','new_installation_executed=False','new_collector_flags=["-I","-B"]']);
 has("original_custody",["def actual_process(","def source_files(","def begin_torch_capture(","def finish_torch_capture(","def record_reference(","def capture_wheel_entities(","def finish_wheel_entities(","def read_reference(","def read_wheel_entities("]);
 has("original_Torch_oracle",["PROVENANCE","ROWS = []","import torch"]);
 has("original_Caller13_run",["def check_process(C,G,directory,row,argv,timeout)"]);
 has("production:reference.py",['gate=source_gate.read(env,a.source_report)','fixed,pin=population.read(env)','state=private.begin(env,out,__file__)','for spec in fixed:','state["finish_entered"]=True','private.finish(state);state["finish_completed"]=True','if state is not None and not state.get("finish_entered")','C.need(len(result["rows"])==597 and not result["failures"]','len(raw)<=env["config"]["member_raw_limit"]','identity=C.write(out/name,raw)']);
 has("production:source_gate.py",['report["compiled"]==expected','report["population"]==population_binding','report["comparison"]==env["config"]["comparison"]','[r["name"] for r in controls]==env["config"]["source_control_names"]','all(r["pass"] is True for r in controls)','C.canonical(actual)==C.canonical(wanted)']);
 const checker=prod("check_source.py");
 for(const name of config.source_control_names)ok(checker.includes('"'+name+'"'),"future actual CPython control "+name);
 ok(config.source_control_names.length===17&&new Set(config.source_control_names).size===17,"exact17 future CPython controls");
 for(const name of ["check_source.py","read.py"])has("production:"+name,['"subprocess.Popen"','"os.posix_spawn"','"os.fork"','event.startswith(("socket.","ctypes."))','args[0]=="torch"','sys.addaudithook(audit)','forbidden_attempts','"torch" not in sys.modules']);
 has("production:population.py",['type(value) is int','0<=value<(1<<64)','type(cases) is list and len(cases)==597','parse_int=integer,parse_float=reject,parse_constant=reject,object_pairs_hook=pairs','unsafe==216851','C.identity(selected)==row["identity"] and C.decode(selected)==spec','raw[cursor:]==proof["suffix"].encode("ascii")','historical_population_identity_recreated=False']);
 has("production:observations.py",['original=importlib.import_module("numeric_predicates.native")','Live,Replay=sessions.session_classes(original)','wire=original.load_wire(env["producer"],env["inputs"].bind)','for index in range(597):','engine.execute(observer,row,compare)','session.finish();saved["frame_endpoints"]=session.frame_endpoints','partial=engine.summarize([saved])','case_inputs=C.Inputs(env["G"])','loaded["Replay"](current,loaded["wire"],where,case_inputs.bind)','C.canonical(observed)==C.canonical(expected)','completed==report["completed_census"]','case_inputs.finish()','for entry in custody:','C.canonical(actual)==C.canonical(wanted)']);
 has("production:native.py",['I.receipt(env,records,"fresh-complete-source"','source_gate.read(env,records/"source-check/report.json")','reference_preparation.read','O.reference(','C.binding(','native_executed=None,native_execution_status="ENTERED_OUTCOME_PENDING"','O.run_side(','C.canonical(after)==C.canonical(bound)']);
 has("production:run.py",['record["receipt"]=P.execute(argv,directory,timeout,cwd=producer)','record["process_entry_status"]="COMPLETE_SUPERVISOR_RETURNED"','C.save(directory/"complete-invocation-failure.json",record)','invoke("fresh-complete-source"','reference_record["process"]=invoke','for side in ("a","b"):','C.save(out/"attempt.json",attempt)','invoke("complete-pure-readback"','inventory.build(env,out)','cases_both_images"]==1194','forward_calls_both_images"]==1554','backward_calls_both_images"]==3582']);
 const run=prod("run.py");
 const ordered=['invoke("fresh-complete-source"','reference_record["process"]=invoke','for side in ("a","b"):','C.save(out/"attempt.json",attempt)','invoke("complete-pure-readback"'].map(s=>run.indexOf(s));
 ok(ordered.every((n,i)=>n>=0&&(!i||n>ordered[i-1])),"full five-process order and saved attempt before pure readback");
 has("production:invocations.py",['","-I","-S","-B"]','private["python"],"-I","-B"','BASE_ENVIRONMENT={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}','set(paths)=={"producer","gate","base","upstream","reference_preparation","output"}','C.check_process(env,directory,row,argv,timeout,env["producer"])']);
 has("production:read.py",['attempt["status"]=="OBSERVED_COMPLETE_ORIGINAL597_ON_BOTH_CURRENT64_IMAGES"','source_gate.recorded_inputs(env,attempt["complete_inputs"])','[row["side"] for row in attempt["native_phases"]]==["a","b"]','O.read_side(','proof["numerical_qualified"] is True','proof["completed_census"]==population.EXPECTED','C.canonical(attempt["processes"])==C.canonical(expected)','env["inputs"].finish()']);
 has("production:inventory.py",['pin["bytes"]<=env["config"]["member_raw_limit"]','batch_bytes+length+int(bool(batch))+1>675000','window_bytes+pin["bytes"]>env["config"]["window_raw_limit"]','nested_archives_are_opaque_original_evidence=True','excludes_only_own_inventory_and_later_final_report=True','observed==files and observed_bytes==total']);
 has("original_numeric_native",["from half_logical.native import Live, Replay, Memory, load_wire, dump, Observer as TransportObserver","class Observer","def expected("]);
 has("original_half_native",["class Live","class Replay","def finish(","def load_wire(","32 <= size <= 1 << 20","max_length=(64 << 20) + 1"]);
 has("production:engine.py",["n.one(3, operation","n.one(93, y)","n.one(57, nodes[-1], seed, int(retain))","status, 5","n.one(92, token, 0)","held-after-clear","held-after-drop","n.end(generator, rng)","compare.compare_bytes(actual['logical'], expected['logical'])"]);
 has("production:compare.py",["delta <= 2","zero-word-mismatch","infinity-mismatch","NaN_sign_differences","NaN_payload_differences","NaN_quiet_bit_differences"]);
}
function review597Population(ctx,config){
 const {check:ok,raw,U,eq,simple,byRole}=ctx;
 const manifest=JSON.parse(raw("population_manifest")),proof=JSON.parse(raw("population_proof"));
 ok(eq(manifest.parts,config.derived_population.parts)&&manifest.logical_blob_created===false&&manifest.old_population_identity_recreated===false,"nine full saved fragment identities and derived scope");
 ok(proof.whole_original_report_inverse_verified===true&&proof.all_597_original_spec_bytes_unchanged===true&&proof.historical_population_identity_recreated===false&&proof.mapping.length===597,"whole original extraction proof and missing wrapper not fabricated");
 for(const role of ["population_manifest","population_proof"]){const p=byRole.get(role).pin;ok(eq(config.recovered_inputs[p.path],simple(p)),"whole recovered source "+role);}
 let joined="",offset=0;
 for(let i=0;i<9;i++){const p=manifest.parts[i],s=raw("population_part:"+i);ok(p.ordinal===i&&p.byte_offset===offset&&p.character_offset===offset&&p.bytes<=900000&&/^[\x00-\x7f]*$/.test(s),"contiguous ASCII source piece "+i);ok(eq(config.recovered_inputs[p.path],simple(p)),"whole contract source piece "+i);joined+=s;offset+=s.length;}
 ok(eq(U.identity(joined),simple(manifest.logical_identity))&&joined.length===7900152,"whole derived597 input from saved pieces, no logical aggregate GET");
 function parseExact(text){
   let out="",inString=false,escape=false,unsafe=0;
   for(let i=0;i<text.length;){const c=text[i];
     if(inString){out+=c;i++;if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')inString=false;continue;}
     if(c==='"'){inString=true;out+=c;i++;continue;}
     if(c==="-"||(c>="0"&&c<="9")){
       let j=i;if(text[j]==="-")j++;if(text[j]==="0")j++;else{if(!(text[j]>="1"&&text[j]<="9"))throw Error("noninteger spec");while(text[j]>="0"&&text[j]<="9")j++;}
       if(text[j]==="."||text[j]==="e"||text[j]==="E")throw Error("noninteger spec");
       const token=text.slice(i,j),abs=token[0]==="-"?token.slice(1):token,big=abs.length>16||(abs.length===16&&abs>"9007199254740991");
       if(big){unsafe++;out+='{"__exact_integer_lexeme__":'+JSON.stringify(token)+'}';}else out+=token;i=j;continue;
     }out+=c;i++;
   }
   if(inString)throw Error("unterminated spec string");
   return {value:JSON.parse(out),unsafe};
 }
 function word(v){
   if(Number.isSafeInteger(v))return v>=0;
   if(!v||typeof v!=="object"||Object.keys(v).length!==1||typeof v.__exact_integer_lexeme__!=="string")return false;
   const s=v.__exact_integer_lexeme__;return /^(0|[1-9][0-9]*)$/.test(s)&&(s.length<20||(s.length===20&&s<="18446744073709551615"));
 }
 let cursor=proof.prefix.length,unsafe=0;const census={cases:0,forward_calls:0,backward_calls:0,input_elements:0,leaf_gradient_observations:0,retained_gradient_observations:0},groups={},ranks={};let wordPairs=0;
 ok(joined.slice(0,cursor)===proof.prefix,"exact explicitly derived wrapper prefix");
 const fields=["dtype","gradient_seeds","index","logical_words","name","operations","origin","requires_grad","retain_each_nonleaf","retain_graph","root_layout","shape"].sort();
 for(let i=0;i<597;i++){
   if(i){ok(joined.slice(cursor,cursor+proof.separator.length)===proof.separator,"original case separator "+i);cursor+=proof.separator.length;}
   const row=proof.mapping[i];ok(row.index===i&&row.derived_byte_offset===cursor&&row.derived_character_offset===cursor,"original exact spec range "+i);
   const text=joined.slice(cursor,cursor+row.bytes);ok(eq(U.identity(text),row.identity),"whole original spec identity "+i);
   const parsed=parseExact(text),s=parsed.value;unsafe+=parsed.unsafe;
   ok(eq(Object.keys(s).sort(),fields)&&s.index===i&&s.dtype===4&&s.requires_grad===true&&s.retain_each_nonleaf===true&&s.root_layout==="independent contiguous leaf","complete original AD fields/types "+i);
   const elements=s.shape.reduce((a,b)=>a*b,1),k=s.operations.length;
   ok(s.shape.length<=4&&s.shape.every(v=>Number.isSafeInteger(v)&&v>=0)&&s.logical_words.length===elements&&s.logical_words.every(word)&&s.gradient_seeds.length===3&&s.gradient_seeds.every(v=>Array.isArray(v)&&v.length===elements&&v.every(word)),"all exact original input/seed words "+i);
   ok(k>0&&s.operations.every(v=>[12,13,14,15].includes(v))&&eq(s.retain_graph,[true,true,false]),"original full unary chain and retain flags "+i);
   census.cases++;census.forward_calls+=k;census.backward_calls+=3;census.input_elements+=elements;census.leaf_gradient_observations+=3;census.retained_gradient_observations+=3*k;
   groups[s.origin.group]=(groups[s.origin.group]||0)+1;ranks[String(s.shape.length)]=(ranks[String(s.shape.length)]||0)+1;wordPairs+=(10*k+5)*elements;cursor+=row.bytes;
 }
 ok(joined.slice(cursor)===proof.suffix,"complete exact population suffix and EOF");
 ok(eq(census,config.population_counts)&&unsafe===216851,"complete original597 census and216851 exact unsafe integer lexemes");
 ok(eq(groups,proof.census.groups)&&eq(ranks,proof.census.by_rank),"all original groups and rank census");
 ok(wordPairs===908880,"planned complete engine word comparisons per image, no numerical result claimed");
 return {...census,groups,by_rank:ranks,unsafe_integer_lexemes:unsafe,planned_comparison_word_pairs_per_image:wordPairs};
}
async function reviewOriginal597Current64(input,readWhole,U,G){
 const checks=[],raws=new Map(),byRole=new Map();
 function check(value,label,detail){if(!value)throw Object.assign(new Error("SOURCE: "+label),{complete_checks:checks,...(detail===undefined?{}:{detail})});checks.push({index:checks.length,label,pass:true,...(detail===undefined?{}:{detail})});}
 const simple=p=>({bytes:p.bytes,sha256:p.sha256});
 const stable=v=>JSON.stringify(v,(k,x)=>x&&typeof x==="object"&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(n=>[n,x[n]])):x);
 const eq=(a,b)=>stable(a)===stable(b);
 check(input.schema==="heptatorch.original597.current64.complete-source-review-input.v1"&&input.source_only===true&&!input.Python_execution&&!input.Torch_execution&&!input.native_execution&&!input.XZ_decoded&&!input.historical_reference22MiB_read,"exact source-only scope");
 for(const row of input.whole_inputs){
   check(typeof row.role==="string"&&!byRole.has(row.role)&&/^[0-9a-f]{40}$/.test(row.pin.blob_sha),"unique complete role "+row.role);
   let value=raws.get(row.pin.blob_sha);if(value===undefined){value=await readWhole(row.pin);raws.set(row.pin.blob_sha,value);}
   check(typeof value==="string"&&eq(U.identity(value),simple(row.pin))&&G(value,U)===row.pin.blob_sha,"whole Git/bytes/SHA "+row.role,simple(row.pin));
   byRole.set(row.role,{pin:row.pin,raw:value});
 }
 const raw=role=>{check(byRole.has(role),"required complete input "+role);return byRole.get(role).raw;};
 const prod=n=>raw("production:"+n),pin=n=>byRole.get("production:"+n).pin;
 const ctx={input,check,raw,prod,pin,eq,simple,U,byRole},binding=review597Bindings(ctx);
 review597Interfaces(ctx,binding.config);const population=review597Population(ctx,binding.config);
 return {schema:"heptatorch.original597.current64.author-source-review.v1",status:"PASS_COMPLETE_CURRENT64_ORIGINAL597_SOURCE_INTEGRATION_ONLY",source_base:input.source_base,namespace:input.namespace,
 scope:{whole_source_roles:input.whole_inputs.length,whole_unique_blobs:raws.size,whole_bytes:input.whole_inputs.reduce((n,r)=>n+r.pin.bytes,0),new_production:20,workflow_changed:1,unchanged_old_dependencies:100,new_recovered_inputs:11,original_numeric_bodies_unchanged:3,original_private_reference_helpers_unchanged:2,complete_adapter_edits:13,workflow_edits:12,CPython_sources_planned:17,actual_CPython_controls_planned:17},
 population,workflow:{old_pin_counts:[855,867,135,5],new_pin_counts:[886,898,135,5],added_SOURCE_steps:1,added_native_steps:2,original_job_deadlines_minutes:[60,360],complete_new_inputs:31},
 check_count:checks.length,complete_checks:checks,Python_executed:false,CPython_source_compile_executed:false,Torch_executed:false,native_executed:false,original_XZ_or_archive_decoded:false,old_22MiB_reference_reread:false,numerical_qualified:false,full_PyTorch_complete:false,historical_population_wrapper_recreated:false,historical_binary_inventory_recovered:false,historical_reference_producer_bodies_recovered:false,historical_numerical_result_reused:false,
 pending:["Actual CPython3.12 complete17-source compile and17 controls","Fresh fixed-Torch reference for all597 original specifications","Both current64 complete native populations","Full original Owner/frame/process/2ULP pure saved readback","Root publication and resulting CI"]};
}
