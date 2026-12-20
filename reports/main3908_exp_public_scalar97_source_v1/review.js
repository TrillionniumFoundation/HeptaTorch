function reviewExpScalarSource(input,raws,U,G){
  "use strict";
  const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function same(a,b){return canonical(a)===canonical(b);}
  function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
  const copy=x=>JSON.parse(JSON.stringify(x));
  function hash(raw){return typeof raw==="string"?U.identity(raw):{bytes:raw.length,sha256:U.digest(raw)};}
  const sourceReads=[];
  for(const row of input.fixed_inputs){
    const raw=raws[row.role];need(typeof raw==="string","whole source text "+row.role);
    need(G(raw,U)===row.blob_sha&&same(U.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole immutable source identity "+row.role);
    sourceReads.push({role:row.role,path:row.path,blob_sha:row.blob_sha,...U.identity(raw)});
  }
  const prefix="tools/current_runtime/main3908_exp_production_callers_v1/";
  const get=name=>raws[prefix+name],J=name=>JSON.parse(get(name));
  const config=J("contract.json"),fixture=J("scalar-fixtures.json"),routes=J("source-routes.json");
  const native=JSON.parse(raws["tools/current_runtime/main3908_exp_native_v1/contract.json"]);
  const app=JSON.parse(raws["tests/main3908_exp_public48_v1/contract.json"]);
  need(input.parent_publication===config.source_parent_publication&&input.parent_publication==="d1bf1b0b69b05c4706596e8edb8f8c5ed7adcd3a","actual published sourcegate parent");
  need(config.execution_enabled===false&&native.native_execution_enabled===false&&app.execution_enabled===false,"all three actual execution contracts remain disabled");
  need(config.native_image===null&&config.actual_public_scalar_result===null&&config.all17site_qualification===false&&config.overall==="HOLD","no old image or all-site qualification");
  need(same(config.source,native.candidate)&&same(config.source,app.source)&&same(config.source,fixture.source)&&same(config.source,routes.source),"complete current source association");
  need(same(config.native_contract,hash(raws["tools/current_runtime/main3908_exp_native_v1/contract.json"]))&&same(config.application_contract,hash(raws["tests/main3908_exp_public48_v1/contract.json"]))&&same(app.native_producer.contract,config.native_contract),"new native/application identities close exactly");
  need(same(config.source_qualification,{path:input.qualification.path,blob_sha:input.qualification.blob_sha,bytes:input.qualification.bytes,sha256:input.qualification.sha256}),"unaltered complete actual SOURCE qualification locator");
  need(same(hash(raws["actual-source-qualification"]),{bytes:config.source_qualification.bytes,sha256:config.source_qualification.sha256}),"whole original actual SOURCE qualification bytes");
  need(Object.keys(config.local_inputs).length===8,"all eight local source inputs");
  for(const [name,pin] of Object.entries(config.local_inputs))need(same(pin,hash(get(name))),"complete current local pin "+name);
  const common=hash(get("common.py"));
  for(const name of ["observe.py","readback.py","run.py","check_source.py"]){
    need(get(name).includes("COMMON="+JSON.stringify(common)),"whole common constant "+name);
    need(get(name).includes('exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),'),"unchanged source compile boundary "+name);
  }
  need(config.limits.outer_process_timeout_seconds===1800&&config.limits.original_request_response_timeout_seconds===120&&config.limits.original_finish_timeout_seconds===15,"original process and wire timeouts retained");
  need(config.limits.observer_address_space_bytes===536870912&&config.limits.observer_stack_bytes===8388608&&config.limits.observer_CPU_seconds===120,"bounded observer resources");
  need(same(config.required_original_admission,{functions:3908,units:64,paired_products:132,runtime_compiler_linker_children:130,separate_fresh_linker_children:8,Owner_imports:21,actual_relocations_per_image:32729,strict_relocation_limit:32768,stack_bytes:8388608}),"whole original native/resource limits");
  const rawMap=Object.fromEntries(input.fixed_inputs.map(x=>[x.path,x.role]));
  for(const item of config.original_runtime_interfaces){
    need(same(hash(raws[rawMap[item.path]]),item.identity),"whole unchanged actual runtime interface "+item.path);
    for(const wanted of item.functions){
      const token="def "+wanted.name+"(";
      const lines=raws[rawMap[item.path]].split("\n");
      let body=lines;
      if(wanted.class!==null){
        const at=lines.findIndex(x=>x.startsWith("class "+wanted.class+":"));need(at>=0,"top-level class "+wanted.class);
        let end=at+1;while(end<lines.length&&(!lines[end]||/^\s/.test(lines[end])))end++;
        body=lines.slice(at+1,end);
      }
      const candidates=body.filter(x=>(wanted.class===null?x.startsWith(token):/^    def /.test(x)&&x.trimStart().startsWith(token)));
      need(candidates.length===1,"unique scoped actual interface "+item.path+"::"+wanted.name);
      const args=candidates[0].slice(candidates[0].indexOf("(")+1,candidates[0].indexOf(")")).split(",").filter(Boolean).map(x=>x.split("=")[0].trim());
      need(same(args,wanted.arguments),"complete scoped actual argument list "+item.path+"::"+wanted.name);
    }
  }
  const definitions=new Map(),boundModules=[];
  for(const row of routes.whole_unit_inputs){
    const path=config.source_namespace+"/"+row.path,raw=raws[path];
    need(same(hash(raw),{bytes:row.bytes,sha256:row.sha256})&&G(raw,U)===row.blob_sha,"whole HIA unit identity "+row.name);
    need(same(native.repository_inputs[path],hash(raw)),"native contract binds same source unit "+row.name);
    boundModules.push({name:row.name,path,blob_sha:row.blob_sha,...hash(raw)});
  }
  for(const row of routes.complete_definitions){
    const raw=raws[config.source_namespace+"/"+row.unit_path];
    need(!definitions.has(row.name),"unique full HIA definition "+row.name);
    need(row.complete_body.startsWith("fn "+row.name+"(")&&row.complete_body.endsWith("\nend\n"),"entire HIA function boundary "+row.name);
    need(raw.slice(row.original_byte_offset,row.original_byte_offset+row.complete_body.length)===row.complete_body&&raw.split(row.complete_body).length===2,"whole function at unique immutable unit coordinate "+row.name);
    need(same(hash(row.complete_body),row.body_identity),"whole HIA body identity "+row.name);
    const m=/^fn [^(]+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([^)]+\)\n/.exec(row.complete_body);
    need(Boolean(m),"complete typed definition header "+row.name);
    const ABI=[m[1]?m[1].split(",").map(x=>x.slice(x.indexOf(":")+1)):[],m[2]?m[2].split(","):[],m[3]?m[3].split(",").sort():[]];
    need(same(ABI,row.ABI),"complete typed ABI "+row.name);
    const calls={};for(const m of row.complete_body.matchAll(/ = call\([^)]*\) \{"function":"([A-Za-z0-9_]+)"\}/g))calls[m[1]]=(calls[m[1]]||0)+1;
    need(same(Object.keys(calls).sort().map(k=>[k,calls[k]]),row.direct_calls),"complete direct multiplicities "+row.name);
    definitions.set(row.name,row);
  }
  const path=routes.entry_to_scalar_structural_call_path;
  need(path.length===83&&definitions.size===85&&path[0]==="entry"&&path[82]==="scalar","complete bounded source path and arithmetic bodies");
  for(let i=0;i+1<path.length;i++)need(definitions.get(path[i]).direct_calls.some(x=>x[0]===path[i+1]&&x[1]>0),"source edge "+path[i]+" -> "+path[i+1]);
  need(routes.complete_recursive_closure_claimed===false&&routes.structural_path_is_dynamic_branch_instrumentation===false,"route scope is bounded SOURCE, not dynamic coverage");
  const originalDoc=raws["docs/protocol.md"];
  need(originalDoc.includes("| 14 | Scalar numerical operation | scalar_operation, left_bits, right_bits |")&&same(hash(originalDoc),{bytes:routes.protocol_source.bytes,sha256:routes.protocol_source.sha256}),"entire original public scalar wire documentation");
  const generation=JSON.parse(raws["fixture-generation-result"]);
  need(same(generation.fixture,fixture)&&generation.checks===1833&&generation.native_executed===false&&generation.Torch_executed===false&&generation.Math_exp_used===false,"all97 original NON_NATIVE expected values and original1833 source checks retained");
  need(fixture.case_count===97&&fixture.exp_cases===70&&fixture.sigmoid_cases===27&&fixture.actual_native===false&&fixture.actual_Torch===false,"original complete source-only fixture");
  const branches={negative:0,nonnegative:0,nan:0};const names=new Set();
  function branch(word){const abs=word&0x7fffffff;return abs>0x7f800000?"nan":(word>=0x80000000&&abs!==0)?"negative":"nonnegative";}
  for(let i=0;i<97;i++){
    const row=fixture.cases[i];need(row.index===i&&row.wire_opcode===14&&row.scalar_operation===(i<70?9:11),"exact public case order "+i);
    need(Number.isInteger(row.input_word)&&row.input_word>=0&&row.input_word<=0xffffffff&&Number.isInteger(row.expected_word)&&row.expected_word>=0&&row.expected_word<=0xffffffff&&row.right_word===0,"exact machine words "+i);
    need(row.input_hex===row.input_word.toString(16).padStart(8,"0")&&!names.has(row.name)&&row.actual_native===false&&row.actual_Torch===false,"complete source fixture name and scope "+i);names.add(row.name);
    if(i>=70){const b=branch(row.input_word);need(row.source_branch===b,"source sigmoid branch "+i);branches[b]++;}
  }
  need(same(branches,{negative:11,nonnegative:13,nan:3})&&same(branches,fixture.sigmoid_source_branches),"both source sigmoid directions and separate NaN branch");
  for(const [word,old,next] of [[864026624,1065353216,1065353217],[1082130432,1113220226,1113220225],[1115684864,1839279298,1839279297]]){
    const row=fixture.cases.find(x=>x.input_word===word&&x.scalar_operation===9);
    need(row&&row.old_word===old&&row.expected_word===next,"complete original failed word and repaired expectation "+word);
  }
  const join=arrays=>{const n=arrays.reduce((s,x)=>s+x.length,0),out=new Uint8Array(n);let at=0;for(const x of arrays){out.set(x,at);at+=x.length;}return out;};
  const ascii=s=>U.utf8(s);
  function words(values){const raw=new Uint8Array(values.length*8);values.forEach((value,i)=>{let v=BigInt(value);for(let j=0;j<8;j++){raw[i*8+j]=Number(v&255n);v>>=8n;}});return raw;}
  const eqBytes=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
  const hex=bytes=>Array.from(bytes,x=>x.toString(16).padStart(2,"0")).join("");
  function get64(raw,at){if(at+8>raw.length)throw Error("short uint64");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(raw[at+i]);if(n>9007199254740991n)throw Error("unsafe unsigned integer");return Number(n);}
  const reqs=[],resps=[],ledger=[],pid=12345;
  for(let i=0;i<97;i++){
    const c=fixture.cases[i];
    const body=join([ascii("HTORCH03"),words([1,96,0,14,c.scalar_operation,c.input_word,0,0,0,0,0])]);
    const req=join([ascii("HTOWNR01"),words([96]),body]);
    const reply=join([ascii("HTORSP03"),words([3,1,0,14,0,c.expected_word,0])]);
    const res=join([ascii("HTOWNS01"),words([64]),reply]);
    reqs.push(req);resps.push(res);ledger.push({frame:i+1,pid,opcodes:[14],request:hash(req),response:hash(res)});
  }
  const fakeNative=hash(ascii("EXPLICIT_NON_NATIVE_IMAGE_SENTINEL")),requests=join(reqs),responses=join(resps);
  const terminal={pid,exit_code:0,stdin_closed_normally:true,stdout_EOF:true,stderr_EOF:true,stderr:hash(new Uint8Array()),stdout_after_final_response:hash(new Uint8Array()),frames:97,native:fakeNative,requests:hash(requests),responses:hash(responses),only_public_protocol_used:true,process_memory_accessed:false};
  const guard=(ok,why)=>{if(!ok)throw Error(why);};
  function replay(req=requests,res=responses,rows=ledger,t=terminal,stderr=new Uint8Array(),extra=new Uint8Array()){
    guard(same(Object.keys(t).sort(),Object.keys(terminal).sort())&&Number.isInteger(t.pid)&&t.pid>0&&t.exit_code===0&&t.stdin_closed_normally===true&&t.stdout_EOF===true&&t.stderr_EOF===true&&t.only_public_protocol_used===true&&t.process_memory_accessed===false,"whole successful original terminal");
    guard(stderr.length===0&&extra.length===0&&same(t.stderr,hash(stderr))&&same(t.stdout_after_final_response,hash(extra)),"complete original clean EOF bytes");
    guard(req.length===10864&&res.length===7760&&t.frames===97&&rows.length===97&&same(t.native,fakeNative)&&same(t.requests,hash(req))&&same(t.responses,hash(res)),"whole original stream identities and counts");
    const observed=[];for(let i=0;i<97;i++){
      const request=req.slice(i*112,i*112+112),response=res.slice(i*80,i*80+80),c=fixture.cases[i],r=rows[i];
      guard(eqBytes(request,reqs[i]),"complete original public request");
      guard(eqBytes(response.slice(0,8),ascii("HTOWNS01"))&&get64(response,8)===64&&eqBytes(response.slice(16,24),ascii("HTORSP03"))&&get64(response,24)===3&&get64(response,32)===1&&get64(response,40)===0&&get64(response,48)===14&&get64(response,56)===0&&get64(response,72)===0,"whole successful public scalar response");
      guard(get64(response,64)===c.expected_word&&get64(response,64)<=0xffffffff,"exact unsigned32 expected response word");
      guard(same(Object.keys(r).sort(),["frame","pid","opcodes","request","response"].sort())&&r.frame===i+1&&r.pid===t.pid&&same(r.opcodes,[14])&&same(r.request,hash(request))&&same(r.response,hash(response)),"all complete original frame-ledger fields");
      observed.push({index:i,name:c.name,input_word:c.input_word,expected_word:c.expected_word,actual_synthetic_word:get64(response,64),source_branch:c.source_branch});
    }
    return {case_count:97,request_bytes:req.length,response_bytes:res.length,complete_cases:observed,actual_native:false,all17site_qualification:false,overall:"HOLD"};
  }
  const positive=replay(),controls=[];
  function refuse(label,mutation,callback){let error=null;try{callback();}catch(e){error={name:e.name,message:e.message};}need(error!==null,"NON_NATIVE refuse "+label);controls.push({label,mutation,returned_failure:error,actual_native:false});}
  for(const [offset,label] of [[0,"Owner request magic"],[16,"public request magic"],[48,"opcode"],[56,"operation"],[64,"input word"],[80,"unused command word"]]){
    const req=requests.slice();req[offset]^=1;const t=copy(terminal),rows=copy(ledger);t.requests=hash(req);rows[0].request=hash(req.slice(0,112));
    refuse(label,{stream:"requests",offset,before:requests[offset],after:req[offset],whole_after:hash(req)},()=>replay(req,responses,rows,t));
  }
  for(const [offset,label] of [[0,"Owner response magic"],[16,"public response magic"],[24,"protocol version"],[32,"record count"],[40,"public status"],[48,"response opcode"],[56,"record status"],[64,"exact expected word"],[71,"upper value bits"],[72,"payload length"]]){
    const res=responses.slice();res[offset]^=1;const t=copy(terminal),rows=copy(ledger);t.responses=hash(res);rows[0].response=hash(res.slice(0,80));
    refuse(label,{stream:"responses",offset,before:responses[offset],after:res[offset],whole_after:hash(res)},()=>replay(requests,res,rows,t));
  }
  for(const [key,value] of [["pid",pid+1],["exit_code",1],["stdin_closed_normally",false],["stdout_EOF",false],["stderr_EOF",false],["only_public_protocol_used",false],["process_memory_accessed",true],["frames",96],["native",{bytes:1,sha256:"0".repeat(64)}]]){
    const t=copy(terminal);t[key]=value;refuse("terminal "+key,{object:"terminal",key,before:terminal[key],after:value},()=>replay(requests,responses,ledger,t));
  }
  for(const [key,value] of [["frame",2],["pid",pid+1],["opcodes",[15]],["request",{bytes:112,sha256:"0".repeat(64)}],["response",{bytes:80,sha256:"0".repeat(64)}]]){
    const rows=copy(ledger);rows[0][key]=value;refuse("ledger "+key,{object:"ledger",index:0,key,before:ledger[0][key],after:value},()=>replay(requests,responses,rows));
  }
  refuse("truncated request stream",{stream:"requests",remove_last:1},()=>replay(requests.slice(0,-1)));
  refuse("truncated response stream",{stream:"responses",remove_last:1},()=>replay(requests,responses.slice(0,-1)));
  refuse("request trailing byte",{stream:"requests",append_hex:"00"},()=>replay(join([requests,new Uint8Array([0])])));
  refuse("response trailing byte",{stream:"responses",append_hex:"00"},()=>replay(requests,join([responses,new Uint8Array([0])])));
  refuse("nonempty complete stderr",{stderr_hex:hex(ascii("unexpected"))},()=>replay(requests,responses,ledger,terminal,ascii("unexpected")));
  refuse("nonempty trailing stdout",{extra_hex:hex(ascii("unexpected"))},()=>replay(requests,responses,ledger,terminal,new Uint8Array(),ascii("unexpected")));
  refuse("missing case",{ledger_remove_last:1},()=>replay(requests,responses,ledger.slice(0,-1)));
  const extraField=copy(terminal);extraField.unapproved=true;
  refuse("extra terminal field",{terminal_add:{unapproved:true}},()=>replay(requests,responses,ledger,extraField));
  need(controls.length===38,"all38 independent synthetic saved-byte refusal scenarios");
  const py=get("scalar.py");
  for(const token of ['type(terminal["frames"]) is int','set(terminal)==TRANSPORT_KEYS','body==W.packet([command(case)])','word(response["value"])','response["value"]==case["expected_word"]','at==len(requests) and bt==len(responses)'])need(py.includes(token),"exact corresponding Python reader boundary "+token);
  for(const token of ['attempt-start.json','%03d-start.json','session.one(S.command(case))','terminal=session.finish()','session.p.kill()','native_request_retried','complete_failure','env["inputs"].finish()'])need(get("observe.py").includes(token),"complete actual observer lifecycle boundary "+token);
  need(get("observe.py").indexOf('C.save(G,out/"attempts"/("%03d-start.json"%index),attempt)')<get("observe.py").indexOf("response=session.one(S.command(case))"),"durable per-case START before native request");
  for(const token of ['sys.addaudithook(audit)','replay=S.replay(','original observations','all194 actual words','all17site_qualification','env["inputs"].finish()'])need(get("readback.py").includes(token),"complete pure readback boundary "+token);
  const controller=get("run.py"),oldController=raws["original-application-controller"];
  for(const line of ["receipt=P.execute(argv,directory,1800,cwd=producer)","original.check_receipt(receipt,directory)"])need(controller.includes(line)&&oldController.includes(line),"same complete original supervisor API "+line);
  need(controller.includes('["source","observe-a","observe-b","readback"]')&&controller.includes('actual_native_processes=2')&&controller.includes('C.binding(env,base,upstream,gate,context)==bound'),"all four supervised phases and whole final rebind");
  const workflow=raws["workflow"],pinMatch=/          pins=(\{[\s\S]*?\n          \})/.exec(workflow);
  need(Boolean(pinMatch),"complete SOURCE workflow pin dictionary");
  const workflowPins=JSON.parse(pinMatch[1].split("\n").map((x,i)=>i?x.slice(10):x).join("\n"));
  need(Object.keys(workflowPins).length===22,"all22 exact SOURCE workflow inputs");
  for(const [path,pin] of Object.entries(workflowPins))need(same(pin,hash(raws[path])),"complete SOURCE workflow identity "+path);
  need((workflow.match(/^      - name:/gm)||[]).length===4&&workflow.includes('if: "'+'$'+'{{ always() }}'+'"')&&workflow.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"four SOURCE steps with full failure artifact preservation");
  need(workflow.includes("--contract-sha256 "+JSON.stringify(hash(get("contract.json")).sha256))&&!workflow.includes("--execute-public-scalar97"),"CI exercises only source and synthetic data, never native entry");
  const directBefore=raws["direct-contract-before"],directAfter=raws["direct-contract-after"],before=JSON.parse(directBefore),after=JSON.parse(directAfter),inverse=copy(after);
  need(same(after.application_contract,config.application_contract)&&same(after.native_contract,config.native_contract),"private helper exact successor identities");
  inverse.application_contract=before.application_contract;inverse.native_contract=before.native_contract;
  need(same(inverse,before)&&after.execution_enabled===false&&after.actual_image_identity===null&&after.direct_helper_counts_as_production_entry===false,"private-helper only two pin changes and all false scope retained");
  const proof=JSON.parse(raws["direct-cascade-proof"]);
  need(proof.complete_before===directBefore&&proof.complete_after===directAfter&&proof.complete_inverse===directBefore&&proof.edits.length===2,"complete private-helper before/after and exact two inverse edits");
  for(const row of input.direct_unchanged_sources)need(G(raws[row.role],U)===row.blob_sha,"unchanged direct helper source "+row.role);
  const productRows=input.production.map(row=>{const raw=raws[row.role];need(G(raw,U)===row.blob_sha&&same(hash(raw),{bytes:row.bytes,sha256:row.sha256}),"complete production output "+row.path);return {path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};});
  return {schema:"heptatorch.exp.scalar97.complete-source-review.v1",status:"PASS_SOURCE_AND_NON_NATIVE_PUBLIC_SCALAR_INTERFACES_ONLY",
    parent_publication:input.parent_publication,complete_source_reads:sourceReads,complete_production_roster:productRows,
    complete_bound_units:boundModules,complete_function_bindings:Array.from(definitions.values()).map(x=>({name:x.name,module:x.module,body:x.body_identity,ABI:x.ABI,direct_calls:x.direct_calls})),
    complete97_fixture:fixture,complete_non_native_synthetic:{requests_hex:hex(requests),responses_hex:hex(responses),ledger,terminal,native_identity:fakeNative,result:positive},
    complete38_non_native_refusals:controls,original_math_fixture_generation:G(raws["fixture-generation-result"],U),
    original_three_failed_words_preserved:true,complete_direct_helper_cascade:proof,
    checks_count:checks.length,complete_checks:checks,CPython_executed:false,native_executed:false,Torch_executed:false,
    original_job_log_read:false,original_payload_read:false,refs_written:false,actual_source_artifact_qualification_inherited:false,
    all17site_qualification:false,full_binary32_domain_qualification:false,current_image:null,overall:"HOLD"};
}
