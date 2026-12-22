function reviewNestedBinaryScenarios(allBodies,createMachine,createModel,captureFailure) {
 const cases=[],assertions=[];let serial=0;
 function need(ok,label,data){assertions.push({ok:!!ok,label,...(data===undefined?{}:{data})});if(!ok)throw Error(label);}
 function run(label,body,options={}) {
  const m=createModel(allBodies,createMachine,options);
  const start=assertions.length;
  try {const detail=body(m,need);cases.push({index:++serial,label,status:"PASS_EXPLICIT_NON_NATIVE_MODEL",assertions:assertions.length-start,detail,state:m.snapshot()});}
  catch(e){cases.push({index:++serial,label,status:"FAIL_MODEL_OR_CANDIDATE",assertions:assertions.length-start,error:String(e),stack:e.stack,state:m.snapshot()});if(captureFailure)captureFailure({cases,assertions,error:String(e)});throw e;}
 }
 function verify(m,root,seed=0n,{queue=false,retain=1n,repeat=1}={}) {
  const original=[...m.nodes].map(([n,t])=>[n,m.words(n).map(m.hex)]),seedWords=seed?m.words(seed).map(m.hex):null;
  const expected=m.expected(root,seed);const before=m.events.length;
  const result=queue?m.queueBackward(root,seed,retain):m.backward(root,seed,retain);
  need(result===1n,"actual queue entry succeeds");need(m.read(0n)===0n,"actual queue leaves zero error");
  for(const [n,words] of Object.entries(expected)){const t=m.nodes.get(BigInt(n));const expectedWords=repeat===1?words:words.map(w=>m.word(m.number(w)*repeat));need(JSON.stringify(t.gradient?.map(m.hex))===JSON.stringify(expectedWords.map(m.hex)),"complete leaf F64 words match independent reverse",{node:n,observed:t.gradient?.map(m.hex),expected:expectedWords.map(m.hex)});}
  for(const [n,w] of original)need(JSON.stringify(m.words(n).map(m.hex))===JSON.stringify(w),"complete input words remain unchanged",{node:String(n)});
  if(seed)need(JSON.stringify(m.words(seed).map(m.hex))===JSON.stringify(seedWords),"explicit seed raw words remain unchanged");
  const events=m.events.slice(before),seedIndex=events.findIndex(e=>e.kind==="seed"),firstApply=events.findIndex(e=>e.kind==="actual_call"&&e.name==="mse_f64_v1_apply");
  need(seedIndex>=0&&firstApply>seedIndex,"whole mark precedes seed and apply");
  const markChecks=events.slice(0,seedIndex).filter(e=>e.kind==="actual_call"&&e.name==="mse_f64_v1_check").map(e=>e.args[0]);
  const applications=events.filter(e=>e.kind==="actual_call"&&e.name==="mse_f64_v1_apply").map(e=>e.args[2]);
  need(new Set(applications).size===applications.length,"each reachable node applied once");
  need(applications.every(n=>markChecks.includes(n)),"every applied node was prechecked before seed");
  need([...m.holds.values()].every(h=>!h.live),"all successful model allocations released");
  need([...m.nodes].filter(([n,t])=>t.private).every(([n])=>m.field(n,200)===0n),"all temporary gradient ownership consumed");
  return {root:String(root),seed:String(seed),expected:Object.fromEntries(Object.entries(expected).map(([n,w])=>[n,w.map(m.hex)])),applications,markChecks};
 }
 const shapes=[[],[2],[1,2],[1,1,2],[1,1,1,2]];
 for(const shape of shapes)run("nested (x-y)*z rank"+shape.length,(m)=>{
  const count=shape.length?2:1,x=m.tensor(shape,[4,3].slice(0,count)),y=m.tensor(shape,[1,2].slice(0,count)),z=m.tensor(shape,[2,5].slice(0,count));
  const inner=m.binary(2,x,y),root=m.binary(3,inner,z),seed=m.tensor(shape,[1,2].slice(0,count),false);need(root!==0n,"real nested forward accepted");need(m.validate(root)===1n,"complete iterative node admission");return verify(m,root,seed);
 });
 run("two nested parents (x-y)+(u-v)",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),u=m.tensor([2],[6,5]),v=m.tensor([2],[2,1]),root=m.binary(1,m.binary(2,x,y),m.binary(2,u,v)),seed=m.tensor([2],[2,-1],false);return verify(m,root,seed);});
 for(const op of [1,2,3])run("shared intermediate two edges op"+op,m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),q=m.binary(2,x,y),root=m.binary(op,q,q),seed=m.tensor([2],[2,-1],false),detail=verify(m,root,seed);const edges=m.events.filter(e=>e.kind==="actual_call"&&e.name==="ranknf64partial_edge"&&e.args[2]===String(root)&&e.args[3]===String(q));need(edges.filter(e=>e.args[4]==="0").length===2,"shared parent counted twice");need(edges.filter(e=>e.args[4]==="1").length===2,"shared parent released twice");return detail;});
 for(const side of ["left","right"])run("one-sided nested Sub "+side,m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),plain=m.tensor([2],[2,5],false),q=m.binary(2,x,y),root=side==="left"?m.binary(2,q,plain):m.binary(2,plain,q),seed=m.tensor([2],[1,2],false),detail=verify(m,root,seed);need(m.nodes.get(plain).gradient===null,"untracked parent has no gradient");need(!detail.applications.includes(String(plain)),"untracked edge never enqueued");return detail;});
 for(const mode of ["mean","sum","none"])run("MSE "+mode+" above nested two-sided binary",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),z=m.tensor([2],[2,5]),q=m.binary(3,m.binary(2,x,y),z),target=m.tensor([2],[1,1],true),root=m.mse(q,target,mode),seed=mode==="none"?m.tensor([2],[2,-1],false):0n;return verify(m,root,seed,{queue:true});});
 run("MSE sum shared nested parent on both sides",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),q=m.binary(2,x,y),root=m.mse(q,q,"sum");return verify(m,root,0n,{queue:true});});
 for(const mode of ["sum","none"])run("MSE "+mode+" untracked target",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),z=m.tensor([2],[2,5]),q=m.binary(3,m.binary(2,x,y),z),target=m.tensor([2],[1,1],false),root=m.mse(q,target,mode),seed=mode==="none"?m.tensor([2],[2,-1],false):0n;const r=verify(m,root,seed,{queue:true});need(m.nodes.get(target).gradient===null,"MSE untracked target preserved");return r;});
 run("noncontiguous view terminal in nested graph",m=>{const x=m.tensor([2,2],[1,2,3,4]),vx=m.view(x,[2,2],[0,2,1,3]),y=m.tensor([2,2],[4,3,2,1]),z=m.tensor([2,2],[2,2,2,2]),q=m.binary(2,vx,y),root=m.binary(3,q,z),seed=m.tensor([2,2],[1,2,3,4],false);return verify(m,root,seed);});
 run("retained second backward then released Saved refusal",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),z=m.tensor([2],[2,5]),root=m.binary(3,m.binary(2,x,y),z),seed=m.tensor([2],[1,2],false);m.nodes.get(root).retain=true;verify(m,root,seed,{retain:1n});const r=verify(m,root,seed,{retain:0n,repeat:2});const before=JSON.stringify([...m.nodes].map(([n,t])=>t.gradient?.map(m.hex)||null)),events=m.events.length,result=m.backward(root,seed,1n);need(result===0n&&m.read(0n)===5n,"released graph exact Saved5 refusal");need(JSON.stringify([...m.nodes].map(([n,t])=>t.gradient?.map(m.hex)||null))===before,"released retry does not change leaf gradients");need(!m.events.slice(events).some(e=>e.kind==="seed"||e.kind==="leaf_write"),"released refusal occurs before seed");return r;});
 run("empty nested graph with explicit empty seed",m=>{const x=m.tensor([0],[]),y=m.tensor([0],[]),z=m.tensor([0],[]),root=m.binary(3,m.binary(2,x,y),z),seed=m.tensor([0],[],false);return verify(m,root,seed);});
 run("deep shared diamond",m=>{const x=m.tensor([2],[2,3]),y=m.tensor([2],[1,2]),z=m.tensor([2],[3,4]),q=m.binary(2,x,y),a=m.binary(3,q,z),b=m.binary(1,q,z),root=m.binary(2,a,b),seed=m.tensor([2],[1,-1],false);return verify(m,root,seed);});
 run("bounded repeated shared graph depth16",m=>{const x=m.tensor([],[2]),y=m.tensor([],[1]);let q=m.binary(2,x,y);for(let i=0;i<16;i++)q=m.binary(i%2?2:1,q,q);return verify(m,q,0n);});
 function nested(m){const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),z=m.tensor([2],[2,5]),a=m.binary(3,x,y),root=m.binary(2,a,z),seed=m.tensor([2],[1,2],false);return{x,y,z,a,root,seed};}
 for(const contaminate of ["left","right","both"])run("deep Saved version "+contaminate+" fails before any gradient",(m)=>{
  const q=nested(m);if(contaminate!=="right")m.nodes.get(q.x).version++;if(contaminate!=="left")m.nodes.get(q.y).version++;
  const begin=m.events.length,result=m.backward(q.root,q.seed,1n);need(result===0n&&m.read(0n)===6n,"exact Saved6 failure");const after=m.events.slice(begin);need(!after.some(e=>e.kind==="seed"||e.kind==="leaf_write"),"preflight failure before seed/leaf writes");need([...m.nodes].every(([n,t])=>t.gradient===null),"all leaf gradients remain absent");const saved=after.filter(e=>e.kind==="saved_check");need(saved.length===(contaminate==="right"?2:1),"original left then right Saved error order");return{q:Object.fromEntries(Object.entries(q).map(([k,v])=>[k,String(v)])),saved};
 });
 const invalids=[
  ["deep geometry",(m,q)=>{m.nodes.get(q.a).geometry=false;}],
  ["deep binding",(m,q)=>{m.nodes.get(q.a).binding=false;}],
  ["back edge",(m,q)=>{m.set(q.a,48,q.root);}],
  ["captured unknown flag",(m,q)=>{m.set(q.a,72,2);}],
  ["one-sided mul flag",(m,q)=>{m.set(q.a,72,0);}],
  ["aliased result storage",(m,q)=>{m.set(q.a,216,m.field(q.x,216));}],
  ["aliased result version",(m,q)=>{m.set(q.a,224,m.field(q.x,224));}],
  ["forbidden descriptor field",(m,q)=>{m.set(q.a,424,1);}],
  ["Saved metadata mismatch",(m,q)=>{m.saves.get(m.field(q.a,280)).storage=123n;}],
  ["Saved released payload mismatch",(m,q)=>{m.set(q.a,328,1);}],
  ["unsupported intermediate kind",(m,q)=>{m.set(q.a,40,12);}],
  ["wrong same-numel shape",(m,q)=>{m.nodes.get(q.a).shape=[1,2];}],
  ["invalid retained flag",(m,q)=>{m.write(1000000n+q.a*128n+56n,2);}]
 ];
 for(const [name,mutate] of invalids)run("reject "+name,m=>{const q=nested(m);mutate(m,q);const begin=m.events.length,result=m.backward(q.root,q.seed,1n);need(result===0n,"malformed nested graph rejected");need(!m.events.slice(begin).some(e=>e.kind==="seed"||e.kind==="leaf_write"),"invalid graph refusal before seed and leaf writes");return {error:String(m.read(0n))};});
 run("old terminal validator fast path makes no scratch",m=>{const x=m.tensor([2],[2,3]),y=m.tensor([2],[1,2]),r=m.binary(2,x,y),begin=m.events.length;need(m.validate(r)===1n,"terminal binary remains valid");need(!m.events.slice(begin).some(e=>e.kind==="alloc"),"original terminal no-allocation fast path");return{};});
 run("validator allocation failure preserves old hold",m=>{const q=nested(m);m.write(80n,999);const r=m.validate(q.root);need(r===0n&&m.read(0n)===3n,"allocation refusal preserved");need(m.read(80n)===999n,"old hold restored after allocation refusal");return{};},{faults:{alloc:1}});
 run("validator release failure preserves old hold",m=>{const q=nested(m);m.write(80n,999);const r=m.validate(q.root);need(r===0n&&m.read(0n)===8n,"release refusal preserved");need(m.read(80n)===999n,"old hold restored after release refusal");return{};},{faults:{release:1}});
 run("validator primary fault beats release fault",m=>{const q=nested(m);m.write(80n,999);const r=m.validate(q.root);need(r===0n&&m.read(0n)===6n,"primary error retained over cleanup error");need(m.read(80n)===999n,"old hold restored after two faults");return{};},{faults:{release:1},afterAllocError:6});
 run("implicit seed vector refusal precedes queue allocation",m=>{const q=nested(m),begin=m.events.length;const r=m.backward(q.root,0n,1n);need(r===0n&&m.read(0n)===2n,"implicit nonscalar seed rejects2");need(!m.events.slice(begin).some(e=>e.kind==="seed"||e.kind==="actual_call"&&e.name==="mse_f64_v1_mark"),"no queue mark or seed after shape refusal");return{};});
 run("wrong explicit seed shape",m=>{const q=nested(m),bad=m.tensor([1,2],[1,2],false),begin=m.events.length;need(m.backward(q.root,bad,1n)===0n&&m.read(0n)===2n,"seed shape refuses2");need(!m.events.slice(begin).some(e=>e.kind==="seed"),"no seed allocation");return{};});
 run("unknown retain flag",m=>{const q=nested(m),begin=m.events.length;need(m.backward(q.root,q.seed,2n)===0n&&m.read(0n)===4n,"retain flag refuses4");need(!m.events.slice(begin).some(e=>e.kind==="seed"),"no seed allocation");return{};});
 for(const op of [1,3])run("one-sided "+op+" domain stays rejected",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),plain=m.tensor([2],[1,2],false),a=m.binary(2,x,y),r=m.binary(op,a,plain);need(r===0n&&m.read(0n)===5n,"old one-sided add/mul refusal retained");return{};});
 run("arithmetic parent MSE remains outside nested binary domain",m=>{const x=m.tensor([],[4]),y=m.tensor([],[2]),loss=m.mse(x,y,"sum"),z=m.tensor([],[3]),r=m.binary(1,loss,z);need(r===0n&&m.read(0n)===5n,"MSE parent not silently admitted");return{};});
 run("same numel broadcast shape remains rejected",m=>{const x=m.tensor([2],[4,3]),y=m.tensor([2],[1,2]),q=m.binary(2,x,y),z=m.tensor([1,2],[1,2]),r=m.binary(3,q,z);need(r===0n&&m.read(0n)===5n,"shape mismatch preserves old forward refusal");return{};});
 run("aliased private contribution rejected at actual deposit",m=>{const n=m.tensor([],[1]),g=m.tensor([],[2],false,{private:true}),base=5000000n;need(m.machine.call("mse_f64_v1_deposit",[m.state,base,n,n,g,1n])===1n,"first private contribution accepted");const before=m.words(g).map(m.hex);need(m.machine.call("mse_f64_v1_deposit",[m.state,base,n,n,g,1n])===0n&&m.read(0n)===9n,"same mutable gradient object rejected");need(JSON.stringify(m.words(g).map(m.hex))===JSON.stringify(before),"alias refusal no word mutation");return{};});
 run("nested Sub raw signed-zero infinity and NaN seed words",m=>{
  const x=m.tensor([4],[4,3,6,5]),y=m.tensor([4],[1,2,2,1]),plain=m.tensor([4],[1,1,1,1],false),q=m.binary(2,x,y),root=m.binary(2,plain,q);
  const seedWords=[0n,0x8000000000000000n,0x7ff0000000000000n,0x7ff8000000000042n],seed=m.tensor([4],seedWords,false,{words:true}),before=m.words(seed).map(m.hex);
  need(m.backward(root,seed,1n)===1n&&m.read(0n)===0n,"raw-word Sub queue succeeds");
  need(JSON.stringify(m.nodes.get(x).gradient.map(m.hex))===JSON.stringify(seedWords.map(w=>m.hex(w^(1n<<63n)))),"left raw words get exactly one sign XOR");
  need(JSON.stringify(m.nodes.get(y).gradient.map(m.hex))===JSON.stringify(seedWords.map(m.hex)),"right raw words get exactly two sign XORs");
  need(JSON.stringify(m.words(seed).map(m.hex))===JSON.stringify(before),"complete nonfinite seed payload unchanged");return{seed:before};
 });
 run("contribution allocation refusal after complete mark has no leaf update",m=>{
  const q=nested(m),before=m.words(q.seed).map(m.hex),start=m.events.length;
  need(m.backward(q.root,q.seed,1n)===0n&&m.read(0n)===3n,"allocation error propagated unchanged");
  const events=m.events.slice(start);need(events.some(e=>e.kind==="seed"),"failure occurs after actual mark/seed");
  need(!events.some(e=>e.kind==="leaf_write"),"first contribution failure has no leaf write");
  need(JSON.stringify(m.words(q.seed).map(m.hex))===JSON.stringify(before),"seed remains independent on contribution failure");
  return{rollback:"Owner rollback is explicitly not modeled or qualified",retained:m.snapshot().nodes.filter(n=>n.retained!==null)};
 },{faults:{gradient_copy:2}});
 return {schema:"f64-binary-dag-actual-text-finite-model.v1",status:"PASS_EXPLICIT_NON_NATIVE_FINITE_MODEL",actual_native:false,actual_Python:false,actual_Torch:false,actual_Owner_allocator:false,scenario_count:cases.length,assertion_count:assertions.length,assertions,cases,
 boundaries:"Actual full HIA bodies execute integer control flow, descriptor predicates, Saved dispatch, mark/heap/edges/run/deposit, sign-XOR and typed_store calls. Geometry/leaf-view validation, allocator and Owner, numerical primitives, seed, leaf/retained accumulation, MSE root shape and contribution are named deterministic NON_NATIVE boundaries. No success is assigned to real allocator/Owner/PyTorch."};
}
