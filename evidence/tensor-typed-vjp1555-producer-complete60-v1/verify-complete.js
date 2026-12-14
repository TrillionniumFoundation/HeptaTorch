function verify(h,x) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const eq=(a,b)=>h.canonical(a)===h.canonical(b);
  const pin=raw=>h.pin(raw);
  const p=JSON.parse(x.payload),c=JSON.parse(x.contract),cfg=JSON.parse(x.configuration);
  const intent=JSON.parse(x.intent),native=JSON.parse(x.native_template),cp=JSON.parse(x.C_plan);
  const files=p.files;
  need(p.schema==="heptatorch.typed-vjp1555.complete-producer-source-payload.v1"&&Object.keys(files).length===60,"complete60 payload");
  need(files["source-contract.json"].text===x.contract,"whole contract body");
  need(Object.keys(c.files).length===59&&!c.files["source-contract.json"],"noncyclic59 source pins");
  for(const[name,r]of Object.entries(files)){
    need(!name.startsWith("/")&&!name.split("/").some(n=>!n||n==="."||n===".."),"declared safe source path");
    need(typeof r.text==="string"&&r.mode===384&&eq(pin(r.text),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1}),"whole source pin "+name);
    if(name!=="source-contract.json")need(eq(c.files[name],{...pin(r.text),mode:384}),"all contract member pins "+name);
  }
  need(Object.keys(x.core).length===25&&eq(c.retained_core_files,Object.keys(x.core).sort()),"exact retained25 set");
  for(const[n,r]of Object.entries(x.core))need(files[n].text===r,"whole unchanged original25 body "+n);
  const core=JSON.parse(files["producer-core-contract.json"].text);
  need(Object.keys(core.files).length===24,"original24 noncyclic core pins");
  for(const[n,r]of Object.entries(core.files))need(eq(pin(files[n].text),r),"complete original core contract "+n);
  const inverse=(before,after,edits)=>{
    let v=before;
    for(const e of edits){need(e.count===1&&v.split(e.before).length===2,"unique full forward");v=v.replace(e.before,e.after);}
    need(v===after,"whole after equals all declared edits");
    for(const e of [...edits].reverse()){need(v.split(e.after).length===2,"unique full inverse");v=v.replace(e.after,e.before);}
    need(v===before,"whole original body restored");
  };
  const d=JSON.parse(files["whole-reference-binding-derivation.json"].text);
  const targets=["reference_records_v4.py","vjp_cases.py","vjp_gate.py"];
  need(d.records.length===3,"all3 complete original reference adapters");
  d.records.forEach((r,i)=>{for(const v of[r.before,r.after])need(eq(pin(v.text),{bytes:v.bytes,sha256:v.sha256,git_blob_sha1:v.git_blob_sha1}),"complete adapter endpoint");need(r.after.text===files[targets[i]].text,"installed whole adapter");inverse(r.before.text,r.after.text,r.edits);});
  const a=JSON.parse(files["whole-authority-derivation.json"].text);
  need(eq(pin(a.before_parent_text),a.before_parent_pin)&&a.before_parent_text.split(a.before_function).length===2,"complete original authority parent");
  inverse(a.before_function,a.after_function,a.edits);
  need(a.prefix+a.after_function+a.suffix===files["authority.py"].text,"complete final authority module");
  need(eq(cfg.paths,c.paths)&&eq(cfg.python,c.python)&&eq(cfg.contract,{...pin(x.contract),mode:384}),"whole fixed config");
  need(eq(cfg.payload,{path:c.paths.payload,mode:384,...pin(x.payload)})&&cfg.complete_files===60,"whole payload input");
  need(eq(cfg.source_resources,c.source_resources)&&eq(c.source_resources,{timeout_seconds:600,cpu_quota_percent:100,memory_max_bytes:4294967296,env:{},Session_timeout_seconds:120}),"source resources unchanged");
  const req={host:"ai395",executable:c.python.path,args:["-I","-S","-B","-c",files["installer.py"].text,"--configuration",c.paths.configuration,"--expected-configuration-sha256",pin(x.configuration).sha256],cwd:c.paths.repository,env:{},idempotency_key:c.source_request_key,timeout_seconds:600,cpu_quota_percent:100,memory_max_bytes:4294967296};
  need(eq(intent.request,req)&&intent.Session_timeout_seconds===120&&intent.launch_state==="NOT_LAUNCHED"&&intent.actual_native===null,"whole unsubmitted source request");
  need(intent.request_canonical_sha256===h.sha256(h.utf8(h.canonical(req))),"whole canonical source request");
  const oldH=JSON.parse(files["history/original-native16970-H.json"].text),old=oldH.request;
  need(oldH.job_id==="1a2730e7c66-10ced-16970"&&eq(pin(files["history/original-native16970-H.json"].text),native.original_actual_native_H),"actual original native resource ancestor");
  need(eq({...native.request_template,args:old.args,idempotency_key:old.idempotency_key},old),"whole native request inverse changes only args/key");
  need(eq(native.fixed_contract,pin(x.contract))&&native.request_template.args[7]===pin(x.contract).sha256&&native.request_template.args[9]===null&&native.request_template.args[11]===null,"only two future actual native bindings remain null");
  need(eq(c.native_resources,{timeout_seconds:old.timeout_seconds,cpu_quota_percent:old.cpu_quota_percent,memory_max_bytes:old.memory_max_bytes,env:old.env,Session_timeout_seconds:120}),"whole original7200/100/8GiB native budget");
  const fixed=JSON.parse(files["candidate-binding.json"].text),inventory=JSON.parse(files["evidence/candidate-cold-inventory.json"].text),build=JSON.parse(files["evidence/candidate-cold-build.json"].text);
  const expected=new Set(Object.keys(inventory));
  need(expected.size===276&&build.units.length===30,"independent actual276/30");
  Object.values(fixed.cold_files).forEach(r=>expected.add(r.path));
  Object.keys(files).forEach(n=>expected.add(c.paths.package+"/"+n));
  ["payload","configuration","source_intent"].forEach(k=>expected.add(c.paths[k]));
  expected.add(c.python.path);build.units.forEach(r=>expected.add(fixed.cold_directory+"/"+r.name+".o"));
  need(expected.size===375&&c.planned_exact_SOURCE_input_count===375&&eq([...expected].sort(),c.planned_source_input_paths),"full independently derived375 input union");
  const ref=JSON.parse(files["reference-binding-spec.json"].text);
  need(eq(ref.actual_reference_SOURCE.authority,pin(x.reference_SOURCE_H))&&eq(ref.actual_reference_SOURCE.root_review,pin(x.reference_SOURCE_root)),"full actual18421 authority and root closure");
  need(ref.actual_reference_SOURCE.job_id==="1a27422e7cf-10ced-18421"&&ref.actual_reference===null&&ref.actual_custody===null,"no Oracle outcome invented");
  const all=[["payload",x.payload,c.paths.payload],["configuration",x.configuration,c.paths.configuration],["intent",x.intent,c.paths.source_intent]];
  need(cp.inputs.length===3&&cp.commits===3&&cp.chunks===9&&!cp.materialization_authorized&&!cp.process_start_authorized,"three exact unexecuted C inputs");
  let total=0,chunkCount=0;
  cp.inputs.forEach((r,i)=>{
    const[role,raw,path]=all[i],p=pin(raw),target=h.utf8(raw),got=new Uint8Array(target.length);
    need(r.role===role&&r.path===path&&eq(r.source,p)&&eq(r.expected,{...p,mode:384,link_count:1}),"whole exact C input");
    let off=0;
    for(const part of r.chunks){const q=part.request,b=h.unb64(q.data_base64);need(q.action==="chunk"&&q.host==="ai395"&&q.path===path&&q.upload_id===r.upload_id&&q.expected_version==="absent"&&q.offset===off&&part.offset===off&&part.bytes===b.length&&b.length<=262144&&part.sha256===h.sha256(b),"each bounded original C chunk");got.set(b,off);off+=b.length;chunkCount++;}
    need(off===target.length&&h.sha256(got)===p.sha256&&h.git(h.utf8decode(got))===p.git_blob_sha1,"all C bytes reassembled without mutation");
    need(eq(r.commit,{action:"commit",host:"ai395",path,upload_id:r.upload_id,expected_version:"absent",size:p.bytes,sha256:p.sha256}),"one original protected commit");
    total+=p.bytes;
  });
  need(total===cp.total_bytes&&chunkCount===cp.chunks&&eq(cp.SOURCE_request,pin(x.intent))&&cp.SOURCE_request_canonical_sha256===intent.request_canonical_sha256,"exact entire C plan/request relationship");
  return {schema:"heptatorch.typed-vjp1555.producer-local-V8-static-validation.v1",status:"PASS_COMPLETE_BYTES_INVERSES_AND_REQUEST_CONSTRUCTION_ONLY",complete_files:60,Python_files:Object.keys(files).filter(n=>n.endsWith(".py")).length,retained_original_core_files:25,whole_reference_adapter_inverses:3,whole_authority_inverse:1,independent_SOURCE_input_paths:375,exact_C_inputs:3,exact_C_chunks:9,exact_C_bytes:total,SOURCE_request_canonical_sha256:intent.request_canonical_sha256,declared_SOURCE_refusals:14,evaluated_SOURCE_refusals:0,Python_AST_or_module_execution:false,H_or_C_operations_performed:false,Oracle_or_native_or_compiler_execution:false};
}

function verify_final(h, x) {
  const result = verify(h, x);
  const files = JSON.parse(x.payload).files;
  const derivation = JSON.parse(x.wheel_derivation);
  if (derivation.records.length !== 2) throw Error("both complete wheel module derivations");
  for (const row of derivation.records) {
    if (h.canonical(h.pin(row.before.text)) !== h.canonical({bytes:row.before.bytes,sha256:row.before.sha256,git_blob_sha1:row.before.git_blob_sha1}) ||
        h.canonical(h.pin(row.after.text)) !== h.canonical({bytes:row.after.bytes,sha256:row.after.sha256,git_blob_sha1:row.after.git_blob_sha1})) throw Error("whole wheel endpoints");
    let value = row.before.text;
    for (const e of row.edits) {
      if (e.count !== 1 || value.split(e.before).length !== 2) throw Error("wheel forward");
      value = value.replace(e.before,e.after);
    }
    if (value !== row.after.text || value !== files[row.path].text) throw Error("installed wheel module");
    for (const e of [...row.edits].reverse()) {
      if (value.split(e.after).length !== 2) throw Error("wheel inverse");
      value = value.replace(e.after,e.before);
    }
    if (value !== row.before.text) throw Error("whole wheel original");
  }
  const original = derivation.records[0].before.text, current=files["admission_io.py"].text;
  for (const [start,end] of [["def stable(","\nclass Inputs:"],["    def add(","    def known("]]) {
    const a=original.indexOf(start), b=original.indexOf(end,a);
    if(a<0||b<0||!current.includes(original.slice(a,b)))throw Error("ordinary single-link whole body");
  }
  const wheel=derivation.root_reported_wheel;
  if (wheel.nlink !== 4 || wheel.mode !== 384 ||
      wheel.version !== "66306:87959157:209530490:1796827375003091696:1796888217948388729" ||
      !current.includes('WHEEL_VERSION = "'+wheel.version+'"') ||
      !current.includes('if self.wheel_admitted and path == WHEEL_PIN["path"]:')) throw Error("one exact admitted wheel");
  return {...result,wheel_specific_whole_module_edits:[6,1],
    original_ordinary_single_link_stable_and_add_whole_bytes_preserved:true,
    fixed_wheel_nlink:4,wheel_version_is_exact_decimal_string:true,current_wheel_read_performed:false};
}
