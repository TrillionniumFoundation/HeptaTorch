async function loadCompleteF32SourceExportReceiver(readHostText, readExporterText) {
  "use strict";
  const identity = (() => {

const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};
  })().identity;
  const config = {
  "repository": "TrillionniumFoundation/HeptaTorch",
  "run": 50197348389,
  "job": 154809693798,
  "attempt": 1,
  "head": "015868cb36972b8aaf0322dac8bea9308f7b6d3e",
  "workflow": ".github/workflows/hia-current-f32-small-reduce-source-export.yml",
  "host_ref": "03ef419c8b4b9b1bc30c03f6d6cac6208cbfe461",
  "host_loader": {
    "path": "tools/explicit2492_short32_failure_host_v1/load.js",
    "identity": {
      "bytes": 17105,
      "sha256": "4ba35e47f4139d8d36a2c82c0156d3a1559bbc31a194228969907d61b34490ea"
    }
  },
  "exporter_pins": {
    "tools/current_runtime/current_f32_small_reduce_source_export_v1/export.py": {
      "bytes": 11756,
      "sha256": "c80dd446ca415e732e86d88bdf0b9406db3ee1ed3111eab2e439c058aad1570a"
    },
    "tools/current_runtime/current_f32_small_reduce_source_export_v1/contract.json": {
      "bytes": 2096,
      "sha256": "6ffb421443f21eaed27009c9589d759944805066aa1ec68c340d4d6666430419"
    },
    "tools/current_runtime/current_f32_small_reduce_source_export_v1/source-provenance.json": {
      "bytes": 64108,
      "sha256": "e19f7cd21925b8e471db24faf5c2368f4297cf6f9254d07c39c356509921702e"
    },
    "tools/current_runtime/current_f32_small_reduce_source_export_v1/README.md": {
      "bytes": 4319,
      "sha256": "e53b8a0dd06693a75c67542625abc2f9190c68fdbbe3ec12660ba3e9adb4bbd9"
    },
    ".github/workflows/hia-current-f32-small-reduce-source-export.yml": {
      "bytes": 53286,
      "sha256": "f6c69079a4492400f4a8cf505b1dedc87c743424325ad0f39db798c7efeacf9c"
    },
    "reports/current_f32_small_reduce_source_export_v1/workflow-source-provenance.json": {
      "bytes": 211875,
      "sha256": "85c543cdf325aeba552710f30035a61005c628ff4d794ef854099f688ea16feb"
    }
  },
  "members": [
    "current3204/aggregate.hepta",
    "candidate3205/aggregate.hepta"
  ],
  "input_members": [
    "current3204/aggregate.hepta",
    "candidate3205/aggregate.hepta",
    "current3204/report.json",
    "candidate3205/source-admission.json",
    "validation.json"
  ],
  "expected_sources": {
    "current3204/aggregate.hepta": {
      "bytes": 10443083,
      "sha256": "95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"
    },
    "candidate3205/aggregate.hepta": {
      "bytes": 10447236,
      "sha256": "60141d498b3ec6d5f986e880650be525093235726c9530891cca2473d437f743"
    }
  },
  "workflow_steps": [
    "Checkout complete bounded source and source-validation packages",
    "Checkout the immutable complete original3128 and3204 source lineage",
    "Verify all16 complete current files and actual Python syntax",
    "Reexecute all original source producers and derive exact bounded3205",
    "Export both whole validated HIA sources with the original byte codec",
    "Archive every original source result and reread the complete TAR",
    "Retain complete source-only evidence even after a source failure"
  ]
};
  const build = async function buildF32SourceExportReceiver(identity,readHostText,readExporterText,config){
  "use strict";
  const need=(v,m)=>{if(!v)throw Error("complete F32 source export: "+m);};
  const equal=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));};
  const keys=(v,expected,label)=>need(v&&typeof v==="object"&&!Array.isArray(v)&&equal(Object.keys(v).sort(),[...expected].sort()),label);
  const integer=(v,min,label)=>need(Number.isSafeInteger(v)&&v>=min,label);
  function fact(v){keys(v,["bytes","sha256"],"exact whole byte identity");integer(v.bytes,0,"exact safe byte length");need(typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"whole SHA256");return v;}
  function same(a,b,label){fact(a);fact(b);need(a.bytes===b.bytes&&a.sha256===b.sha256,label);}
  function positions(raw,part){need(typeof part==="string"&&part.length>0,"nonempty complete source fragment");const out=[];for(let p=raw.indexOf(part);p>=0;p=raw.indexOf(part,p+1))out.push(p);return out;}
  function whole(original,current,ledger){
    same(identity(original),ledger.original,"whole source original");same(identity(current),ledger.current,"whole source current");
    let raw=original,total=0;
    for(const e of ledger.edits){
      need(e.before&&e.after&&e.before!==e.after,"distinct whole edit");
      same(identity(raw),e.input,"whole edit input");
      need(equal(positions(raw,e.before),e.positions)&&e.count===e.positions.length,"all whole forward positions");
      raw=raw.split(e.before).join(e.after);
      same(identity(raw),e.output,"whole edit output");
      need(equal(positions(raw,e.after),e.inverse_positions)&&e.count===e.inverse_positions.length,"all whole inverse positions");
      total+=e.count;
    }
    need(raw===current,"whole forward source equality");
    let global=current,positional=current;
    for(const e of [...ledger.edits].reverse()){
      same(identity(global),e.output,"global inverse output");same(identity(positional),e.output,"positional inverse output");
      need(equal(positions(global,e.after),e.inverse_positions),"all original inverse positions");
      global=global.split(e.after).join(e.before);
      for(const at of [...e.inverse_positions].reverse()){need(positional.slice(at,at+e.after.length)===e.after,"whole exact inverse interval");positional=positional.slice(0,at)+e.before+positional.slice(at+e.after.length);}
      same(identity(global),e.input,"whole inverse input");need(global===positional,"both complete inverse forms");
    }
    need(global===original&&positional===original,"entire original source restored");
    return {edits:ledger.edits.length,positions:total,whole_forward:true,whole_global_inverse:true,whole_positional_inverse:true};
  }
  need(typeof readHostText==="function"&&typeof readExporterText==="function","two immutable complete source-reader callbacks");
  const loaderRaw=await readHostText(config.host_loader.path);
  same(identity(loaderRaw),config.host_loader.identity,"entire published strict host loader before execution");
  const loader=new Function(loaderRaw+";return loadShort32FailureHost;")();
  const host=await loader(readHostText);
  const parse=raw=>{need(typeof raw==="string","complete JSON text");const p=host.parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"strict complete JSON");return p.value;};
  need(host.source_admission.status==="PASS_COMPLETE_PINNED_HOST_SOURCE_INVERSES_ONLY"
    &&host.source_admission.actual_preparation_received===false&&host.source_admission.actual_payload_received===false
    &&host.source_admission.source_controls_replayed===false,"source-only strict codec load, without preparation or payload admission");
  const sources={};
  for(const[path,pin]of Object.entries(config.exporter_pins)){const raw=await readExporterText(path);need(typeof raw==="string","whole exporter source "+path);same(identity(raw),pin,"every whole fixed exporter source "+path);sources[path]=raw;}
  const b="tools/current_runtime/current_f32_small_reduce_source_export_v1/",wfpath=config.workflow;
  const c=parse(sources[b+"contract.json"]),prov=parse(sources[b+"source-provenance.json"]),wfp=parse(sources["reports/current_f32_small_reduce_source_export_v1/workflow-source-provenance.json"]);
  need(c.schema==="heptatorch.current-f32-small-reduce.whole-source-export-contract.v1"&&c.qualification==="HOLD"&&c.source_only===true,"original source-only contract");
  need(equal(c.export_members,config.members)&&equal(Object.keys(c.files),config.input_members),"exact two exports and five complete inputs");
  for(const member of config.members)same(c.files[member],config.expected_sources[member],"entire fixed source identity");
  const bounds={};
  for(const member of config.members){
    const n=BigInt(c.files[member].bytes),f=n+(n>>3n)+(n>>8n)+(n>>9n)+4n,s=n+(n>>5n)+(n>>7n)+(n>>11n)+7n,z=(f>s?f:s)+6n,e=4n*((z+2n)/3n);
    bounds[member]={raw_bytes:Number(n),zlib_bytes:Number(z),base64_bytes:Number(e)};
  }
  need(equal(c.encoded_bounds,bounds)&&c.maximum_encoded_bytes_per_file===Math.max(...Object.values(bounds).map(x=>x.base64_bytes))
    &&c.maximum_encoded_bytes_total===Object.values(bounds).reduce((n,x)=>n+x.base64_bytes,0)
    &&c.maximum_encoded_bytes_total===31498708,"strict complete-source zlib/base64 bounds");
  same(prov.complete_new_export_module,identity(sources[b+"export.py"]),"whole exporter source provenance");
  need(prov.capacity_repair.complete_previous_module.length>0,"whole prior module retained");
  const sourceInverse=whole(prov.capacity_repair.complete_previous_module,sources[b+"export.py"],prov.capacity_repair.direct_whole_source);
  need(sourceInverse.edits===4&&sourceInverse.positions===4,"all four capacity source edits");
  const workflowInverse=whole(wfp.complete_original_text,sources[wfpath],{original:wfp.original,current:wfp.current,edits:wfp.edits});
  need(workflowInverse.edits===6&&workflowInverse.positions===6&&wfp.complete_current_text===sources[wfpath],"all six complete workflow edits");
  need(equal(Object.keys(wfp.current_export_pins),[b+"export.py",b+"contract.json",b+"source-provenance.json"]),"exact three exporter workflow pins");
  for(const[path,pin]of Object.entries(wfp.current_export_pins))same(identity(sources[path]),pin,"each complete current workflow pin");
  need(positions(sources[wfpath],"pins=json.loads(r'''"+JSON.stringify(wfp.current_export_pins)+"''')").length===1,"entire literal three-pin map in the workflow");
  const yamlStepNames=[...sources[wfpath].matchAll(/^        "name": ("(?:[^"\\]|\\.)*")$/gm)].map(m=>JSON.parse(m[1]));
  const stepNames=wfp.complete_current_object.jobs.source.steps.map(s=>s.name);
  need(equal(yamlStepNames,stepNames)&&stepNames.length===7&&equal(stepNames,config.workflow_steps),"all seven complete original workflow steps");
  need(wfp.complete_current_object.jobs.source["timeout-minutes"]===120,"original source deadline");
  for(const[path,raw]of Object.entries(sources))need(await readExporterText(path)===raw,"whole immutable exporter bytes reread "+path);
  need(await readHostText(config.host_loader.path)===loaderRaw,"complete immutable strict loader reread");
  const sourceAdmission={schema:"heptatorch.current-f32-source-export.host-source-admission.v1",status:"PASS_COMPLETE_SOURCE_EXPORT_RECEIVER_SOURCES_ONLY",qualification:"HOLD",
    host_ref:config.host_ref,host_loader:config.host_loader,strict_host_source_admission:host.source_admission,exporter_ref:config.head,complete_exporter_files:config.exporter_pins,
    whole_capacity_source_inverse:sourceInverse,whole_source_workflow_inverse:workflowInverse,workflow_steps:stepNames,derived_bounds:bounds,
    maximum_encoded_bytes_per_file:c.maximum_encoded_bytes_per_file,maximum_encoded_bytes_total:c.maximum_encoded_bytes_total,
    source_files_received:false,short32_preparation_received:false,Python_executed_by_receiver:false,native_or_Torch_executed:false};
  function unique(rows,status){const found=rows.filter(r=>r.value.status===status);need(found.length===1,"one complete "+status+" record");return found[0];}
  function physical(v,id){
    const fields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];keys(v,fields,"all seven original physical fields");
    for(const field of fields)need(typeof v[field]==="string"&&/^(0|[1-9][0-9]*)$/.test(v[field]),"exact integer-string physical "+field);
    need(BigInt(v.st_nlink)===1n&&BigInt(v.st_size)===BigInt(id.bytes)&&(BigInt(v.st_mode)&61440n)===32768n,"whole ordinary singly-linked source file");
  }
  function binaryPopulation(rows,validationLine,exportLine){
    integer(validationLine,1,"source validation line");integer(exportLine,validationLine+1,"final export receipt line");
    const fields=["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","encoded","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"];
    const chunks=rows.filter(row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      ||fields.slice(1).some(field=>Object.prototype.hasOwnProperty.call(row.value,field)));
    need(chunks.length>0,"complete nonempty binary-like record population");
    for(const row of chunks){
      need(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","every binary-like record has the exact original chunk status");
      keys(row.value,fields,"every binary-like record retains exactly all twelve original codec fields");
      need(config.members.includes(row.value.original_member)&&row.value.role===c.role&&row.value.encoding==="base64-zlib","every binary-like record has the exact source member, role and encoding");
      need(row.line>validationLine&&row.line<exportLine,"every binary-like record lies strictly between validation and final export receipt");
    }
    return chunks;
  }
  function validateBinaryPopulation(logRaw,validationLine,exportLine){
    const chunks=binaryPopulation(host.transport.records(logRaw),validationLine,exportLine);
    return {scope:"POPULATION_ENVELOPE_ONLY",binary_records:chunks.length,members:chunks.map(row=>row.value.original_member),
      full_source_decode_performed:false,actual_source_log_received:false};
  }
  async function receiveActual(input){
    need(input&&typeof input.logRaw==="string","one complete official source job log");
    const run=parse(input.runRaw),jobs=parse(input.jobsRaw),artifacts=parse(input.artifactsRaw);
    need(run.id===config.run&&run.run_attempt===config.attempt&&run.head_sha===config.head&&run.path===config.workflow
      &&run.status==="completed"&&run.conclusion==="success"&&run.repository?.full_name===config.repository
      &&run.head_repository?.full_name===config.repository,"exact completed successful official source-export run");
    need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"entire one-job official source workflow");
    const job=jobs.jobs[0];need(job.id===config.job&&job.run_id===config.run&&job.run_attempt===config.attempt&&job.head_sha===config.head
      &&job.name==="source"&&job.status==="completed"&&job.conclusion==="success","exact completed actual source job");
    const allStepNames=["Set up job",...stepNames,"Post "+stepNames[1],"Post "+stepNames[0],"Complete job"];
    need(Array.isArray(job.steps)&&job.steps.length===allStepNames.length,"all seven YAML steps and four official runner steps");
    let previous=0;
    for(let i=0;i<allStepNames.length;i++){const s=job.steps[i];integer(s.number,previous+1,"strictly increasing complete original step numbers");previous=s.number;need(s.name===allStepNames[i]&&s.status==="completed"&&s.conclusion==="success","each complete original source workflow step succeeded in order");}
    need(artifacts.total_count===1&&Array.isArray(artifacts.artifacts)&&artifacts.artifacts.length===1,"entire one-artifact official source export list");
    const artifact=artifacts.artifacts[0];
    need(artifact.name==="hia-current-f32-small-reduce-source-"+config.run+"-"+config.attempt&&artifact.expired===false
      &&artifact.workflow_run?.id===config.run&&artifact.workflow_run?.head_sha===config.head
      &&typeof artifact.digest==="string"&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"actual uploaded source artifact metadata");
    integer(artifact.id,1,"actual source artifact id");integer(artifact.size_in_bytes,1,"complete artifact metadata extent");
    const logBytes=host.utf8.encode(input.logRaw);need(host.utf8.decode(logBytes)===input.logRaw,"complete official log UTF8 roundtrip");
    const rows=host.transport.records(input.logRaw);
    const syntax=unique(rows,"PASS_COMPLETE16_SOURCE_INPUTS_AND_PYTHON_SYNTAX");
    keys(syntax.value,["status","files"],"exact actual original source input check");
    need(syntax.value.files===16,"all sixteen original source input files");
    const registered=unique(rows,"PASS_REGISTERED3128_COMPLETE_SOURCE_LINEAGE"),parent=unique(rows,"PASS_COMPLETE_SOURCE_SSA_DAG_ARITY_AND_INVERSE_ONLY"),candidate=unique(rows,"PASS_COMPLETE_BOUNDED_SOURCE_STRUCTURE_ONLY"),validation=unique(rows,"PASS_FRESH_EXACT3204_AND_BOUNDED3205_SOURCE_ONLY"),exported=unique(rows,"PASS_COMPLETE_ACTUAL3204_AND3205_SOURCE_BYTES_EXPORTED"),archived=unique(rows,"PASS_COMPLETE_SOURCE_EVIDENCE_TAR_READBACK");
    need(registered.value.functions===3128&&registered.value.all_original_source_stages_reexecuted===true&&registered.value.complete_parent_inverse===true
      &&registered.value.complete_predecessor_inverse===true&&registered.value.source_from_complete_checkout_only===true,"whole registered source lineage success");
    same(registered.value.source,{bytes:10215323,sha256:"957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342"},"complete original3128 stage identity");
    same(parent.value.source,config.expected_sources[config.members[0]],"actual original3204 stage identity");
    need(parent.value.functions===3204&&parent.value.frozen_additions===38&&parent.value.integration_additions===20&&parent.value.native_executed===false,"complete original3204 source-only stage");
    same(candidate.value.parent,config.expected_sources[config.members[0]],"candidate stage exact parent");
    same(candidate.value.source,config.expected_sources[config.members[1]],"candidate stage full output");
    need(candidate.value.schema==="heptatorch.current-f32-small-reduce.source-admission.v1"&&candidate.value.functions===3205&&candidate.value.qualification==="HOLD","complete bounded source stage");
    need(equal(validation.value,{schema:"heptatorch.current-f32-small-reduce.fresh-source-validation.v1",status:"PASS_FRESH_EXACT3204_AND_BOUNDED3205_SOURCE_ONLY",qualification:"HOLD",source_only:true,compiler_executed:false,native_executed:false,Torch_executed:false}),"entire exact source-only validation summary");
    need(syntax.line<registered.line&&registered.line<parent.line&&parent.line<candidate.line&&candidate.line<validation.line&&validation.line<exported.line&&exported.line<archived.line,"all actual full source stages, export and archive in order");
    need(rows.filter(r=>r.value.schema==="heptatorch.current-f32-small-reduce.whole-source-export.v1").length===1
      &&!rows.some(r=>r.value.status==="FAIL_COMPLETE_SOURCE_EXPORT"),"one successful complete export and no competing failure");
    const report=exported.value;
    keys(report,["schema","status","qualification","source_only","compiler_executed","native_executed","Torch_executed","numerical_qualified","runtime_qualified","full_pytorch_rewrite_complete","source_contract","source_module","source_root","files","exports","actual_run","encoded_bounds","encoded_bytes","complete_files","complete_input_files","whole_validation_inputs_read_and_retained_in_original_source_tree","receipt"],"every complete successful exporter report field");
    need(report.schema==="heptatorch.current-f32-small-reduce.whole-source-export.v1"&&report.qualification==="HOLD"&&report.source_only===true
      &&["compiler_executed","native_executed","Torch_executed","numerical_qualified","runtime_qualified","full_pytorch_rewrite_complete"].every(k=>report[k]===false),"export reports source transport only");
    same(report.source_contract,identity(sources[b+"contract.json"]),"actual exact exporter contract");
    same(report.source_module,identity(sources[b+"export.py"]),"actual exact exporter module");
    need(equal(report.actual_run,{id:config.run,attempt:config.attempt,head:config.head}),"complete exporter receipt actual run binding");
    need(typeof report.source_root==="string"&&report.source_root.startsWith("/")&&!report.source_root.endsWith("/")&&!report.source_root.includes("\\")
      &&report.source_root.slice(1).split("/").every(p=>p&&p!=="."&&p!==".."),"exact canonical actual source root");
    need(equal(Object.keys(report.files).sort(),[...config.input_members].sort()),"exact full five-file source input set");
    for(const member of config.input_members){const item=report.files[member];keys(item,["identity","physical"],"whole complete input identity and physical receipt");fact(item.identity);physical(item.physical,item.identity);if(member in config.expected_sources)same(item.identity,config.expected_sources[member],"both complete actual input source identities");}
    need(report.complete_files===2&&report.complete_input_files===5&&report.whole_validation_inputs_read_and_retained_in_original_source_tree===true
      &&report.receipt==="report.json"&&equal(report.encoded_bounds,bounds),"complete exporter input/output population and strict bounds");
    need(Array.isArray(report.exports)&&report.exports.length===2&&equal(report.exports.map(x=>x.path),config.members),"exact ordered two-file export list");
    const chunks=binaryPopulation(rows,validation.line,exported.line);
    const files={},proofs=[],allExpectedMembers=[];let totalEncoded=0;
    for(let index=0;index<config.members.length;index++){
      const member=config.members[index],expected=config.expected_sources[member],safe=bounds[member],summary=report.exports[index],memberChunks=chunks.filter(r=>r.value.original_member===member);
      need(memberChunks.length>0,"every whole source has chunks");
      keys(summary,["path","identity","chunks","encoded_bytes","safe_bound","complete_bytes_retained"],"all whole source export summary fields");
      same(summary.identity,expected,"summary exact full source");need(summary.complete_bytes_retained===true&&equal(summary.safe_bound,safe),"complete retained bytes and source-specific bound");
      const first=memberChunks[0].value;fact(first.compressed_identity);
      const encoded=4*Math.ceil(first.compressed_identity.bytes/3);
      need(first.compressed_identity.bytes>=6&&first.compressed_identity.bytes<=safe.zlib_bytes&&encoded<=safe.base64_bytes
        &&encoded<=c.maximum_encoded_bytes_per_file,"strict compressed and base64 actual file capacities");
      need(summary.chunks===memberChunks.length&&summary.encoded_bytes===encoded,"whole source summary matches complete compressed extent");
      totalEncoded+=encoded;need(totalEncoded<=c.maximum_encoded_bytes_total,"strict total encoded source capacity");
      const chunkContainer=16384*Math.ceil(safe.base64_bytes/16384);
      const decoded=host.transport.decodeChunks(rows,member,c.role,expected,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:expected.bytes,maximumEncodedCharacters:chunkContainer});
      const text=host.utf8.decode(decoded.bytes),roundtrip=host.utf8.encode(text);
      need(roundtrip.length===decoded.bytes.length&&roundtrip.every((v,i)=>v===decoded.bytes[i]),"every decoded source byte survives strict UTF8 roundtrip");
      same(identity(text),expected,"entire strictly decoded HIA text identity");
      files[member]=text;
      for(let k=0;k<memberChunks.length;k++)allExpectedMembers.push(member);
      proofs.push({...decoded.proof,actual_encoded_characters:encoded,derived_capacity:safe,shared_codec_chunk_container:chunkContainer,
        strict_actual_capacity_checked_before_shared_codec:true,complete_strict_UTF8_roundtrip:true,first_log_line:memberChunks[0].line,last_log_line:memberChunks.at(-1).line});
    }
    need(equal(chunks.map(r=>r.value.original_member),allExpectedMembers),"complete producer chunk groups remain in their original global order");
    need(report.encoded_bytes===totalEncoded,"complete two-file encoded total receipt");
    const archive=archived.value;
    need(archive.schema==="heptatorch.current-f32-small-reduce.whole-source-archive-readback.v1"&&archive.transport_only===true
      &&archive.complete_original_inventory_reread===true&&archive.every_member_whole_SHA256_verified===true
      &&archive.native_qualification_inferred===false&&archive.Torch_qualification_inferred===false&&archive.source_gate_success_inferred===false,"whole original source archive readback summary without inferred qualification");
    for(const key of ["archive","checksums","manifest"])fact(archive[key]);integer(archive.file_count,1,"complete original archive member count");integer(archive.file_bytes,1,"whole original archive member bytes");
    for(const[path,raw]of Object.entries(sources))need(await readExporterText(path)===raw,"all complete exporter sources unchanged after receiving");
    need(await readHostText(config.host_loader.path)===loaderRaw,"entire original strict loader unchanged after receiving");
    return {files,report:{schema:"heptatorch.current-f32-small-reduce.complete-source-log-receipt.v1",status:"PASS_COMPLETE_CURRENT3204_AND_CANDIDATE3205_SOURCE_BYTES_RECEIVED",qualification:"HOLD",
      repository:config.repository,actual:{run:config.run,job:config.job,attempt:config.attempt,head:config.head,workflow:config.workflow,run_url:run.html_url,job_url:job.html_url},
      whole_official_metadata:{run:identity(input.runRaw),jobs:identity(input.jobsRaw),artifacts:identity(input.artifactsRaw)},whole_official_job_log:identity(logBytes),
      complete_official_steps:job.steps,source_admission:sourceAdmission,complete_source_stage_summaries:[syntax,registered,parent,candidate,validation],
      complete_exporter_report:report,complete_file_transport_proofs:proofs,total_encoded_characters:totalEncoded,complete_source_files:config.expected_sources,
      complete_source_archive_summary:archive,official_source_artifact_metadata:artifact,artifact_ZIP_bytes_received:false,source_TAR_bytes_received:false,
      three_original_validation_report_bytes_received:false,all_two_whole_source_bytes_received:true,
      short32_preparation_received:false,short32_payload_received:false,Python_executed_by_receiver:false,compiler_executed_by_receiver:false,native_or_Torch_executed:false,full_PyTorch_rewrite_complete:false}};
  }
  return Object.freeze({source_admission:sourceAdmission,receiveActual,validateBinaryPopulation});
};
  return await build(identity, readHostText, readExporterText, config);
}
