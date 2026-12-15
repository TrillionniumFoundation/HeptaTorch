return function validateDelivery(review,parent,candidate,h){
 const need=(x,m)=>{if(!x)throw Error(m);},P="tools/current_runtime/rankn_narrow_copy60002_v1/",Q="tests/rankn_narrow_copy60002_v1/";
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),all={};let sourceBytes=0,repositoryBytes=0;
 function pinEqual(actual,expected){need(["bytes","sha256","git_blob_sha1"].every(k=>actual[k]===expected[k]),"entire bytes/SHA/Git identity");}
 for(const group of ["source_files","repository_files","evidence_files"]){
  for(const [path,row]of Object.entries(review[group])){pinEqual(h.pin(row.text),row.pin);if(group!=="evidence_files"){need(!Object.hasOwn(all,path),"unique source path");all[path]=row;if(group==="source_files")sourceBytes+=row.pin.bytes;else repositoryBytes+=row.pin.bytes;}}
 }
 need(Object.keys(review.source_files).length===33&&Object.keys(review.repository_files).length===25,"complete33+25 source populations");
 function doc(path){need(all[path],"present exact source");return JSON.parse(all[path].text);}
 function bind(path,fact){need(all[path]&&["bytes","sha256"].every(k=>all[path].pin[k]===fact[k]),"whole explicit contract "+path);}
 const execution=doc(P+"execution-sources.json"),profile=doc(P+"profile.json"),native=doc(Q+"source-lock.json"),reference=doc(Q+"reference-source-lock.json");
 for(const [group,prefix]of [["package",P],["repository",""]])for(const [name,fact]of Object.entries(execution[group]))bind(prefix+name,fact);
 need(same(profile.package,execution.package)&&same(profile.repository,execution.repository)&&profile.native===null&&profile.runtime_qualified===false,"source-owned inactive cold profile preserved");
 for(const [group,prefix]of [["qualification",Q],["source_package",P],["repository",""]])for(const [name,fact]of Object.entries(native[group]))bind(prefix+name,fact);
 need(all[Q+"source-lock.json"].pin.sha256==="ed9cddc39a9e0de7bef5cad55fe4ebc3cb952c78bee3d79cf133f8246e6d1983","executed native lock unchanged");
 need(all[Q+"reference-source-lock.json"].pin.sha256==="1bbd4f02e4e1511d1ccea0cb091b37e8c4d4978ce9a2d2c91d670d24d6c81998","complete separate official source lock");
 for(const [group,prefix]of [["local",Q],["repository",""]])for(const [name,fact]of Object.entries(reference[group]))bind(prefix+name,fact);
 need(Object.keys(reference.local).length===7&&Object.keys(reference.repository).length===6&&reference.actual_Torch_reference===null&&reference.actual_strict_comparison===null,"actual7+6 reference inputs remain unexecuted");
 function inverse(before,after,edits){let x=before;for(const e of edits){need(x.split(e.before).length===2&&e.before!==e.after,"unique entire forward edit");x=x.replace(e.before,e.after);}need(x===after,"whole successor");for(const e of edits.slice().reverse()){need(x.split(e.after).length===2,"unique entire reverse edit");x=x.replace(e.after,e.before);}need(x===before,"whole ancestor");}
 const cold=review.derivations.cold_driver;inverse(cold.before,cold.after,cold.edits);need(cold.edits.length===1&&cold.after===all[P+"cold.py"].text,"single Python identity addition to cold draft");
 const ref=review.derivations.reference_worker;inverse(ref.before,ref.after,ref.edits);need(ref.edits.length===20&&ref.after===all[Q+"reference.py"].text,"complete original20 reference edits");
 const reader=review.derivations.artifact_reader;inverse(reader.before,reader.after,reader.proof.edits);need(reader.proof.edits.length===12&&reader.after===all[P+"artifacts41.py"].text,"complete original12 cold reader edits");
 pinEqual(h.pin(parent),review.parent);pinEqual(h.pin(candidate),review.candidate);
 function funcs(text){const ms=[...text.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)],map=new Map(ms.map(x=>[x[1],x[0]]));need(ms.length===map.size&&text.slice(0,ms[0].index)+ms.map(x=>x[0]).join("")===text,"whole unique aggregate");return map;}
 const a=funcs(parent),b=funcs(candidate),added=[...b.keys()].filter(x=>!a.has(x)),changed=[...a.keys()].filter(x=>a.get(x)!==b.get(x));
 need(a.size===2269&&b.size===2276&&added.length===7&&same(changed,["command"])&&same([...b.keys()].slice(0,a.size),[...a.keys()]),"all original order and2268 unchanged");
 const fallback=b.get("rankn_narrow_copy_previous_command").replace(/^fn rankn_narrow_copy_previous_command\(/,"fn command(");
 need(parent.slice(0,parent.indexOf("fn "))+[...a.keys()].map(n=>n==="command"?fallback:b.get(n)).join("")===parent,"full original2269 inverse");
 for(const n of ["command",...added.filter(n=>n!=="rankn_narrow_copy_previous_command")])need(all[P+"authored/"+n+".hepta"].text===b.get(n),"whole actual authored HIA body");
 const sourceProof=JSON.parse(review.evidence_files["composed-v2/source-admission.json"].text),coldActual=JSON.parse(review.evidence_files["cold-actual-v1/report.json"].text),nativeActual=JSON.parse(review.evidence_files["native-actual-v1/report.json"].text);
 need(sourceProof.functions===2276&&sourceProof.unchanged_parent_functions===2268&&sourceProof.full_parent_inverse&&sourceProof.candidate.sha256===review.candidate.sha256,"original source proof remains exactly bound");
 need(coldActual.status==="PASS_OWN_COLD_BUILD_ONLY"&&coldActual.objects===41&&coldActual.compile_link_processes===42&&same(coldActual.native,review.native)&&coldActual.candidate_executed===false,"own original cold result only");
 need(nativeActual.status==="PASS_FINITE_NATIVE_MODEL"&&same(["recipes","lifecycles","frames","owners","snapshots","fields"].map(k=>nativeActual[k]),[72,144,2160,3168,1152,19584])&&nativeActual.official_comparison_performed===false,"all native finite denominators preserved");
 need(review.official_reference===null&&review.official_comparison===null,"no invented official result");
 return {schema:"heptatorch.narrow-copy60002.complete-delivery-v8-static.v1",status:"PASS_COMPLETE_SOURCES_AND_WHOLE_INVERSES",source_files:33,source_bytes:sourceBytes,repository_files:25,repository_bytes:repositoryBytes,evidence_files:Object.keys(review.evidence_files).length,parent_functions:2269,functions:2276,unchanged_parent_bodies:2268,added_functions:added,whole_edits:{cold:1,reference:20,artifacts:12},native_finite:{recipes:72,lifecycles:144,frames:2160,owners:3168,snapshots:1152,fields:19584},new_Python_AST_executed:false,product_executed:false,Torch_executed:false,official_reference:null,official_comparison:null};
};