async function loadPrivateTraining3379SourceReceiver(readCurrentText,readPinnedText,options) {
  "use strict";
  const identity=(()=>{

const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};
  })().identity;
  const PINS={
  "tools/current_runtime/private_training3379_source_host_v1/source-contract.json": {
    "bytes": 26014,
    "sha256": "15bb39027f2101e976999b77fb58ad974b165f4beaf455933be0f6b2fbe2e010"
  },
  "tools/current_runtime/private_training3379_source_host_v1/receive.js": {
    "bytes": 18859,
    "sha256": "5516f80fdf90a0482ee6ec9aabe329acb04ca49f29333a1a1176ac6f8c49d447"
  },
  "tools/current_runtime/private_training3379_source_host_v1/semantics.js": {
    "bytes": 31169,
    "sha256": "8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"
  },
  "tools/current_runtime/private_training3379_source_host_v1/controls.js": {
    "bytes": 6787,
    "sha256": "81751f25cffbe6fa6af7752871f1a055f58fb2d22ce642707cacfa904b2f0aed"
  }
};
  const N="tools/current_runtime/private_training3379_source_host_v1";

  const need=(v,m)=>{if(!v)throw Error(m);};
  function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));}
  need(typeof readCurrentText==="function"&&typeof readPinnedText==="function","explicit complete current and immutable source readers");
  const sources={},received=[];
  async function read(path,ref,expected){const raw=ref?await readPinnedText(path,ref):await readCurrentText(path);need(typeof raw==="string"&&equal(identity(raw),expected),"complete pinned source "+path);received.push({path,ref:ref||null,...expected});return raw;}
  for(const [path,pin]of Object.entries(PINS))sources[path]=await read(path,null,pin);
  const contract=JSON.parse(sources[N+"/source-contract.json"]),profileName=options?.sourceProfile===undefined?contract.default_run_profile:options.sourceProfile;
  need(typeof profileName==="string"&&Object.hasOwn(contract.fixed_run_profiles,profileName),"one enumerated immutable source run profile");
  const binding=contract.fixed_run_profiles[profileName];
  need(equal(Object.keys(binding).sort(),["run","job","attempt","head","artifact_name","producer_source_pins"].sort()),"only the six fixed producer identity fields vary between the two historical profiles");
  const config={...contract,...binding,selected_run_profile:profileName};
  need(config.schema==="heptatorch.private-training3379.strict-eleven-source-stream-receiver.v1"&&config.namespace===N,"one complete strict original source contract");
  const hostRule=config.host_loader,hostRaw=await read(hostRule.path,hostRule.ref,{bytes:hostRule.bytes,sha256:hostRule.sha256});
  const readHost=async path=>{need(Object.hasOwn(config.host_dependency_pins,path),"only complete frozen host dependencies");return await read(path,hostRule.ref,config.host_dependency_pins[path]);};
  const loadHost=new Function(hostRaw+";return loadShort32FailureHost;")();
  const host=await loadHost(readHost,{verifyControls:false});
  need(equal(host.source_admission.complete_sources,config.host_dependency_pins)
    &&Object.keys(host.source_admission.complete_sources).length===24
    &&host.source_admission.complete_original_helpers.length===13
    &&host.source_admission.status==="PASS_COMPLETE_PINNED_HOST_SOURCE_INVERSES_ONLY",
    "entire original24 dependency closure and13 unchanged codec/metadata helpers");
  const producer={},fixed={};
  for(const [path,pin]of Object.entries(config.producer_source_pins))producer[path]=await read(path,config.head,pin);
  const transport=config.original_transport;
  producer[transport.path]=await read(transport.path,config.head,{bytes:transport.bytes,sha256:transport.sha256});
  need(equal({bytes:transport.bytes,sha256:transport.sha256},config.host_dependency_pins[transport.path]),"the same entire original Python byte exporter");
  for(const [path,pin]of Object.entries(config.fixed_source_dependency_pins))fixed[path]=await read(path,config.fixed_original_commit,pin);
  const originalN="tools/current_runtime/private_training3379_v1",
    plan=host.parseJSON(producer[originalN+"/merge-plan.json"]).value,
    lock=host.parseJSON(producer[originalN+"/inputs-lock.json"]).value,
    workflow=host.parseJSON(producer[config.workflow]).value;
  need(equal(plan.parents,config.parents)&&plan.fixed_original_commit===config.fixed_original_commit
    &&equal(identity(producer[originalN+"/inputs-lock.json"]),plan.complete_original_input_lock)
    &&Object.keys(lock.files).length===960&&lock.fixed_commit===config.fixed_original_commit,
    "all five complete fixed parents and the unchanged original960 input manifest");
  for(const [path,pin]of Object.entries(config.fixed_source_dependency_pins))need(equal(lock.files[path],pin),"all original support sources remain in the fixed960 checkout");
  need(workflow.jobs.source["timeout-minutes"]===60&&workflow.jobs.source.steps.length===7
    &&equal(workflow.permissions,{contents:"read",actions:"read"})
    &&equal(config.official_step_names,["Set up job",...workflow.jobs.source.steps.map(s=>s.name),"Post "+workflow.jobs.source.steps[2].name,"Post "+workflow.jobs.source.steps[0].name,"Complete job"]),
    "the whole exact original workflow and all eleven official step names");
  const semanticFactory=new Function(sources[N+"/semantics.js"]+";return createPrivateTraining3379SourceSemantics;")(),
    semantics=semanticFactory(host,config,producer,fixed),
    factory=new Function(sources[N+"/receive.js"]+";return createPrivateTraining3379Receiver;")(),
    receiver=factory(host,config,semantics);
  let controls=null;
  if(options?.verifyControls){need(options.actualQueuedInput,"one explicit preserved actual queued input for finite source controls");
    const execute=new Function(sources[N+"/controls.js"]+";return runPrivateTraining3379ReceiverControls;")();
    controls=await execute(receiver,identity,options.actualQueuedInput);}
  for(const [path,raw]of Object.entries(sources))need(await readCurrentText(path)===raw,"all current source bytes unchanged after load "+path);
  for(const [path,raw]of Object.entries(producer))need(await readPinnedText(path,config.head)===raw,"all complete original producer source bytes unchanged "+path);
  for(const [path,raw]of Object.entries(fixed))need(await readPinnedText(path,config.fixed_original_commit)===raw,"all complete fixed constructor/provider sources unchanged "+path);
  need(await readPinnedText(hostRule.path,hostRule.ref)===hostRaw,"complete original host loader unchanged");
  return Object.freeze({...receiver,constructFromFixedParents:semantics.buildFromFixedParents,
    source_admission:{schema:"heptatorch.private-training3379.host-source-admission.v1",
      status:"PASS_COMPLETE_PINNED_ELEVEN_STREAM_RECEIVER_SOURCE_ONLY",current_module_pins:PINS,
      selected_run_profile:profileName,complete_fixed_run_binding:binding,
      original_host_loader:hostRule,complete_original_host_source_admission:host.source_admission,
      complete_original_producer_sources:config.producer_source_pins,complete_original_byte_transport:transport,
      complete_fixed_constructor_and_support_sources:config.fixed_source_dependency_pins,
      current_files:4,original_host_sources_including_loader:25,original_producer_sources_including_transport:9,fixed_original_sources:17,
      all_source_bytes_reread_unchanged:true,source_controls_replayed:!!options?.verifyControls,
      original_generic_full_payload_controls_rerun:false,actual_parent_payloads_received:false,actual_new_candidate_received:false,
      received_sources_executed:false,Python_or_native_or_Torch_executed:false,public_qualification:"HOLD"},
    controls});
}
