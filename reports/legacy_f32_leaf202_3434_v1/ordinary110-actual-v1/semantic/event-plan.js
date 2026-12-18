function planLegacy3434OrdinaryLifecycle(case_){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("3434 ordinary plan: "+m);};
 need(case_.name==="f32-three-matmul-all-rank2-legacy-inline-freed10-contract"&&case_.dtype===0,"fixed ordinary F32 recipe");
 need(JSON.stringify(Object.keys(case_.inputs))===JSON.stringify(["a","b","c"])&&case_.operations.length===3&&case_.operations.map(x=>x.name).join(",")==="m,y,third","complete fixed graph role set");
 need(Object.values(case_.inputs).every(r=>r.requires===1)&&case_.seed.requires===0&&case_.wrong_seed.requires===0&&case_.wrong_seed_expected_error===2&&case_.freed_backward_expected_error===10,"original requirements and refusal contracts");
 const events=[],observations=[],live=[];
 const handle=role=>({handle:role}),symbol=role=>"${"+role+"}";
 const wordHex=v=>{let n=BigInt(v);need(n>=0n&&n<(1n<<64n),"planned u64");let s="";for(let i=0;i<8;i++){s+=Number(n&255n).toString(16).padStart(2,"0");n>>=8n;}return s;};
 function add(label,words,status=0,payload_hex="",acquire_role=null){
  need(words.length<=8&&typeof label==="string","complete event");
  const event={ordinal:events.length,label,complete_words:[...words,...Array(8-words.length).fill(0)].map(v=>typeof v==="object"?v:String(v)),expected_status:status,payload_hex,acquire_role};
  events.push(event);if(acquire_role)live.push(acquire_role);return event;
 }
 function create(role,row){
  const geometry=[row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides],geo=geometry.map(wordHex).join("");
  need(/^(?:[0-9a-f]{2})*$/.test(row.physical_hex),"full physical literal");
  add("create:"+role,[147,1,1,96,geo.length/2,96+geo.length/2,row.physical_hex.length/2,0],0,geo+row.physical_hex,role);
  if(row.requires)add("enable-required:"+role,[202,1,1,handle(role)]);
 }
 function tensor(role,label){
  observations.push({ordinal:observations.length,role,label});
  for(const[action,suffix]of [[2,"query"],[3,"read"]])add(label+":"+suffix,[{tensor_protocol:role},1,action,handle(role)]);
 }
 const audit=label=>add(label,[53]);
 audit("initial-complete-Owner-audit");
 for(const[role,row]of Object.entries(case_.inputs)){create(role,row);tensor(role,"input:"+role);}
 create("seed",case_.seed);tensor("seed","seed-before");
 for(const op of case_.operations){add("forward:"+op.name,[32,handle(op.a),handle(op.b)],0,"",op.name);tensor(op.name,"forward-result:"+op.name);audit("Owner-after-forward:"+op.name);}
 add("current-nonleaf-retention-remains-disabled",[94,handle("third")]);
 create("wrong-seed",case_.wrong_seed);
 add("wrong-seed-atomic-refusal",[57,handle("third"),handle("wrong-seed"),1],2);
 add("backward-first-retained",[57,handle("third"),handle("seed"),1]);
 for(const role of Object.keys(case_.inputs)){add("first-get-gradient:"+role,[91,handle(role)],0,"","first-gradient:"+role);tensor("first-gradient:"+role,"first-gradient:"+role);}
 audit("Owner-first-backward-all-gradients");
 for(const role of Object.keys(case_.inputs))add("clear-first-binding:"+role,[92,handle(role),0]);
 audit("Owner-first-clear-with-held-public-gradients");
 for(const role of Object.keys(case_.inputs))tensor("first-gradient:"+role,"held-first-after-clear:"+role);
 add("backward-second-freeing",[57,handle("third"),handle("seed"),0]);
 for(const role of Object.keys(case_.inputs)){add("second-get-gradient:"+role,[91,handle(role)],0,"","second-gradient:"+role);tensor("second-gradient:"+role,"second-gradient:"+role);}
 for(const role of Object.keys(case_.inputs))tensor("first-gradient:"+role,"held-first-after-second:"+role);
 for(const role of Object.keys(case_.inputs))add("clear-second-binding:"+role,[92,handle(role),0]);
 audit("Owner-second-clear");
 add("after-freed-ordinary57",[57,handle("third"),handle("seed"),0],10);
 tensor("seed","seed-after-all-graph-actions");
 for(const role of Object.keys(case_.inputs))tensor(role,"input-final-before-release:"+role);
 const releases=[];
 for(const role of live.slice().reverse()){
  const legacy=case_.operations.some(x=>x.name===role);
  add("release-public:"+symbol(role),[legacy?147:202,1,legacy?5:4,handle(role)]);
  add("released-public-handle-refusal:"+symbol(role),[147,1,2,handle(role)],1);
  releases.push({role,opcode:legacy?147:202,action:legacy?5:4});
 }
 audit("final-complete-Owner-audit");
 need(events.length===110&&observations.length===23&&releases.length===14&&events.filter(x=>x.expected_status!==0).length===16,"whole independent event arithmetic");
 return {schema:"heptatorch3434.legacy202.ordinary110-prospective-event-plan.v1",case_name:case_.name,public_commands:110,tensor_observations:23,refusals:16,complete_events:events,complete_observation_roles:observations,complete_release_roles:releases,all_creation_payloads_from_literal_original_geometry_and_storage:true,actual_HIA_executed:false,native_executed:false,Torch_executed:false};
}