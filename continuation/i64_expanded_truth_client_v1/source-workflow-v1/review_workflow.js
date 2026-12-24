async function reviewTruthWorkflow(H,IO){
 const inputPin={path:"continuation/i64_expanded_truth_client_v1/source-workflow-v1/workflow-input.json",blob_sha:"3bea11e5bab26c0bbe21016cff34fb4a14633163",bytes:32899,sha256:"5193abe0e933187422f65efd136364e7f0c5f91e30c8ca1f90d1cc12e05830f9"};
 const proofPin={path:"continuation/i64_expanded_truth_client_v1/source-workflow-v1/complete-derivation.json",blob_sha:"323369553261c77ae7212b15f45f533f3d214899",bytes:41693,sha256:"20b2660a2b6dbbbd3989f5ce3ddbb22eb7847d02ccecaeb2ce9af68016bc8370"};
 const files={},labels=[];function need(ok,label){if(!ok)throw Error(label);labels.push(label);}
 function canon(x){if(Array.isArray(x))return x.map(canon);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));return x;}
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 async function read(p){const raw=await IO.read(p);need(eq(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole immutable body "+p.path);files[p.path+"@"+p.blob_sha]=raw;return raw;}
 const W=JSON.parse(await read(inputPin)),D=JSON.parse(await read(proofPin)),I=JSON.parse(await read(W.source_input));
 const before=await read(W.original_workflow),after=await read(W.workflow);
 const oldEmitter=await read(W.original_emitter),newEmitter=await read(W.emitter);
 const generator=await read(W.generator),program=await read(W.source_program);
 const produced=Function(generator)()(H,before,I,W.source_input,W.emitter);
 need(produced.raw===after,"sealed generator reproduces entire actual workflow");
 need(eq(produced.edits,D.workflow.literal_groups),"all complete workflow literal groups");
 const count=(raw,s)=>raw.split(s).length-1;
 function route(a,b,edits){let x=a;for(const e of edits){need(e.count===1&&count(x,e.before)===1,"one complete forward literal");x=x.replace(e.before,e.after);}need(x===b,"whole forward source");for(const e of [...edits].reverse()){need(count(x,e.after)===1,"one complete inverse literal");x=x.replace(e.after,e.before);}need(x===a,"whole inverse source");}
 route(before,after,D.workflow.literal_groups);route(oldEmitter,newEmitter,D.emitter.literal_groups);
 const expectedFiles=[...I.files,W.source_input,W.emitter,W.workflow].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(eq(W.files,expectedFiles)&&W.files.length===105,"exact102 runtime plus input, emitter and workflow");
 need(eq(W.files.map(p=>p.path),produced.paths)&&new Set(produced.paths).size===105,"all individual current checkout paths");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===W.complete_checkout_Python_files&&W.complete_checkout_Python_files===70,"all70 complete Python paths");
 need(W.files.reduce((s,p)=>s+p.bytes,0)===W.full_checkout_file_bytes&&W.full_checkout_file_bytes===4507634,"whole current checkout byte census");
 const push=after.slice(after.indexOf("    paths:\n")+11,after.indexOf("  workflow_dispatch:")).trimEnd().split("\n").map(x=>x.slice(9,-1));
 const sparse=after.slice(after.indexOf("          sparse-checkout: |\n")+29,after.indexOf("      - name: Prepare a fresh retained SOURCE output")).trimEnd().split("\n").map(x=>x.trim().slice(1));
 need(eq(push,produced.paths),"exact105 push trigger paths");
 need(eq(sparse,produced.paths),"exact105 absolute sparse paths");
 function steps(raw){return raw.slice(raw.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);}
 const bs=steps(before),as=steps(after);
 need(bs.length===5&&as.length===5,"five original sequential steps");
 need(bs[1]===as[1],"entire fresh scope preparation step unchanged");
 need(bs[4]===as[4],"entire always full artifact step unchanged");
 need(as[2].includes("timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -S -B"),"original600second isolated child and30second kill-after");
 need(after.includes("runs-on: ubuntu-24.04-arm")&&after.includes("timeout-minutes: 20"),"original ARM and20minute job");
 need(after.includes("permissions:\n  contents: read")&&after.includes("cancel-in-progress: false"),"read-only permission and no cancellation");
 need(after.includes("ref: "+"$"+"{{ github.sha }}")&&after.includes("persist-credentials: false")&&after.includes("sparse-checkout-cone-mode: false"),"current exact SHA checkout without credentials");
 need(after.includes("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803")&&after.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"original pinned actions");
 need(count(after,"if: "+"$"+"{{ always() && env.TASK_SCOPE != '' }}")===2,"both original stopped-output always guards");
 need(after.includes(">>\"$TASK_SCOPE/source.stdout\" 2>>\"$TASK_SCOPE/source.stderr\"")&&after.includes("printf '%s\\n' \"$source_exit\" >\"$TASK_SCOPE/source.exit\""),"whole stopped stdout stderr and exact exit retained");
 const sources=["source/report.json",...["predecessor-expanded-source","predecessor-metadata-source","existing1837-on-truth-source","truth-source"].map(n=>"source/"+n+".json"),...Object.keys(I.current_client).map(n=>"source/client14/"+n)].sort();
 const rolePaths=W.roles.map(r=>r[1]);need(W.roles.length===22&&new Set(W.roles.map(r=>r[0])).size===22&&new Set(rolePaths).size===22,"all22 unique bounded emission roles");
 need(eq(rolePaths.filter(p=>p.startsWith("source/")).sort(),sources)&&sources.length===19,"every complete successful19 file included");
 need(eq(rolePaths.filter(p=>!p.startsWith("source/")).sort(),["source.exit","source.stderr","source.stdout"]),"all original stopped stream files included");
 for(const r of W.roles)need(newEmitter.includes("("+JSON.stringify(r[0])+", "+JSON.stringify(r[1])+")"),"whole emitter role "+r[0]);
 function fn(raw,name){const s=raw.indexOf("def "+name+"("),e=raw.indexOf("\ndef ",s+5);if(s<0)throw Error("missing full function");return raw.slice(s,e<0?undefined:e);}
 for(const name of ["packet","read_complete","emit_complete_or_index","save"])need(fn(oldEmitter,name)===fn(newEmitter,name),"whole original emitter function "+name);
 need(newEmitter.includes("CONSOLE_LIMIT = 2097152\nLIMIT = CONSOLE_LIMIT - 8192")&&newEmitter.includes('PREFIX = "I64-EXPANDED-SOURCE"'),"single original2MiB framing budget and prefix");
 need(newEmitter.includes("assert stream.read(1)==b\"\"")&&newEmitter.includes("partial_payload_emitted=False")&&newEmitter.includes('row["selected"]'),"original complete physical hashing and indivisible WHOLE/INDEX selection");
 for(const name of ["predecessor-expanded-source","predecessor-metadata-source","existing1837-on-truth-source","truth-source"])need(program.includes('progress("'+name+'",'),"actual complete source stage producer "+name);
 need(program.includes('A.put(output / "report.json", raw)')&&program.includes('A.relative(output / "client14", name)'),"actual report and client14 output producers");
 need(W.actual_CPython===false&&W.actual_HIA===false&&W.actual_Torch===false&&W.no_new_workflow===true,"new execution remains pending without added workflow");
 return{schema:"heptatorch.expanded-truth-source-workflow.hosted-review.v1",status:"PASS_COMPLETE_SOURCE_WORKFLOW_CONSTRUCTION_ONLY",input:inputPin,proof:proofPin,checks:labels.length,complete_check_labels:labels,whole_files:Object.keys(files).length,whole_bytes:Object.values(files).reduce((n,raw)=>n+H.identity(raw).bytes,0),checkout_files:105,checkout_python:70,framed_roles:22,complete_source_files:19,workflow_literal_groups:5,emitter_literal_groups:1,actual_CPython:false,actual_Bash:false,actual_HIA:false,actual_Torch:false,native_qualification:false};
}
return reviewTruthWorkflow;