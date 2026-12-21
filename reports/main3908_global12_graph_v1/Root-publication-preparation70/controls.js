async function checkGlobal12Preparation70(H){
"use strict";
const {U,T,G,Git,J,C,graphSource,preparationSource}=H,prepare=new Function(preparationSource+";return prepareGlobal12GraphPublication70;")(),makeGraph=new Function("return ("+graphSource+");")(),checks=[],events=[];
const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error("EXPLICIT_NON_NATIVE preparation controls: "+label);};
const pin=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const graph=makeGraph(U,T,Git,J,C),memory=new Map(),stateMap=new Map(),state={get:k=>stateMap.get(k),set:(k,v)=>stateMap.set(k,v)};
const io={async publish(path,raw,p){need(JSON.stringify(pin(raw))===JSON.stringify(p),"whole fixture storage identity");memory.set(p.blob_sha,raw);events.push({kind:"fixture-put",path,pin:p});return{...p,fixture:true,complete_remote_readback_verified:true};},async read(p,label){events.push({kind:"fixture-read",pin:p,label});return memory.get(p.blob_sha);},audit(){return{schema:"EXPLICIT_NON_NATIVE_STORAGE",events:[...events],actual_Git_calls:0};}};
const fakeNodeRaw=JSON.stringify({sha:"a".repeat(40),truncated:false,tree:[]});
let materializeCalls=0;
async function materialize(P){
 materializeCalls++;return{status:"PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK",parent:P.parent,parent_tree:P.parent_tree,branch:P.branch,tree:"b".repeat(40),complete_roster:P.files,complete_nodes:[{sha:"a".repeat(40),raw:fakeNodeRaw,data:JSON.parse(fakeNodeRaw),pin:pin(fakeNodeRaw),request:{fixture:true},response:{fixture:true}}],commit_calls:0,ref_calls:0,EXPLICIT_NON_NATIVE_FIXTURE:true};
}
const base={schema:"heptatorch.Global12.Root70.publication-preparation-input.v1",execution_id:"global12-graph-root70-fixture",parent:"1".repeat(40),parent_tree:"2".repeat(40)};
const firstRoot=graph.capture({plain:"retained complete payload",values:[-0,NaN,Infinity,9007199254740992],bytes:new Uint8Array([0,127,128,255])},"EXPLICIT_NON_NATIVE.first");
const first=await prepare({...base,kind:"capture",namespace:"fixture:first",publisher_namespace:"fixture:first-publisher",root:firstRoot},graph,io,materialize,{},state,U,G);
need(first.status==="PASS_COMPLETE_GRAPH_AND_EXACT_DIRECTORIES_PREPARED_PUBLISHER_STILL_REQUIRED","first complete graph preparation remains pending CAS");
need(first.original_stage_calls===0&&first.ref_calls===0&&first.commit_calls===0,"no original stage or publication invoked");
need(first.complete_graph_storage.rows.every(r=>r.path.includes("/capture/objects/")),"first pending rows retain capture namespace");
need(stateMap.get("fixture:first-publisher:nodes:node:"+"a".repeat(40)).raw===fakeNodeRaw,"publisher seeded with full original fixture tree response");
const afterFirstEvents=events.length;let repeatRefused=false;
try{await prepare({...base,kind:"capture",namespace:"fixture:first",publisher_namespace:"fixture:first-publisher",root:firstRoot},graph,io,materialize,{},state,U,G);}catch(e){repeatRefused=/no automatic retry/.test(e.message);}
need(repeatRefused&&events.length===afterFirstEvents&&materializeCalls===1,"duplicate preparation refused before any storage or tree call");
const secondRoot=graph.capture({first:{raw:firstRoot.raw,pin:firstRoot.pin},publication:{status:"EXPLICIT_NON_NATIVE_NOT_A_REAL_PUBLICATION"}},"EXPLICIT_NON_NATIVE.second");
const second=await prepare({...base,kind:"postproof",namespace:"fixture:second",publisher_namespace:"fixture:second-publisher",root:secondRoot},graph,io,materialize,{},state,U,G);
const firstPaths=new Set(first.complete_graph_storage.rows.map(r=>r.path)),secondRows=second.complete_graph_storage.rows;
need(secondRows.some(r=>firstPaths.has(r.path)),"pending first capture paths are reused by postproof");
need(secondRows.some(r=>r.path.includes("/postproof/objects/")),"new second-phase graph objects use postproof paths");
need([...firstPaths].every(path=>events.filter(e=>e.kind==="fixture-put"&&e.path===path).length===1),"complete positively verified pending objects are not republished");
need(second.complete_original_storage_IO.actual_Git_calls===0&&second.qualification_granted===false,"fixture storage is never actual Git qualification");
let wrongKind=false;const beforeWrong=events.length;
try{await prepare({...base,kind:"next-stage",namespace:"fixture:bad-kind",publisher_namespace:"fixture:bad-kind",root:firstRoot},graph,io,materialize,{},state,U,G);}catch(e){wrongKind=/permitted bounded graph phase/.test(e.message);}
need(wrongKind&&events.length===beforeWrong,"unsupported phase refuses before storage");
let wrongClosure=false;
try{await prepare({...base,kind:"capture",namespace:"fixture:bad-closure",publisher_namespace:"fixture:bad-closure",root:firstRoot},{closure:()=>[{pin:firstRoot.pin,raw:firstRoot.raw+"x"}],persist:graph.persist},io,materialize,{},state,U,G);}catch(e){wrongClosure=/physical graph identity/.test(e.message);}
need(wrongClosure&&events.length===beforeWrong,"wrong complete root body refuses before storage");
let wrongTree=false;
try{await prepare({...base,kind:"postproof",namespace:"fixture:bad-tree",publisher_namespace:"fixture:bad-tree",root:secondRoot},graph,io,async p=>({...await materialize(p),parent:"9".repeat(40)}),{},state,U,G);}catch(e){wrongTree=/exact prepared directories/.test(e.message);}
need(wrongTree&&!stateMap.has("fixture:bad-tree:nodes:node:"+"a".repeat(40)),"wrong exact parent does not seed publisher");
return{schema:"heptatorch.Global12.Root70.preparation-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_INTERFACE_CONTROLS",checks:checks.length,complete_checks:checks,complete_fixture_events:events,first_graph_objects:first.complete_graph_storage.complete_object_count,second_graph_objects:second.complete_graph_storage.complete_object_count,original_graph_used:true,original_preparation_used:true,exact_tree_materializer_stubbed:true,actual_Git_calls:0,actual_stage_calls:0,actual819_reads:0,actual_ref_calls:0,real_storage_or_native_qualification:false};
}
