function reviewRetainedPortableSixInputAdapter(input, identity) {
 const {preparation, original_wrapper, complete_driver, complete_template, bindings}=input;
 const checks=[];function need(ok,name){checks.push({name,pass:!!ok});if(!ok)throw Error(name);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(complete_template.split("__PINNED_INPUT_BINDINGS__").length===2,"one complete input-binding marker");
 need(complete_template.replace("__PINNED_INPUT_BINDINGS__",JSON.stringify(bindings,null,2))===complete_driver,"whole driver deterministically assembled");
 new Function(complete_driver);need(true,"hosted JavaScript grammar parses complete CommonJS source without executing it");
 need(same(identity(original_wrapper),{bytes:5053,sha256:"1a3c7ccc5322de40c86a872d389ac6e737dddedb74b9b7f633c4a923d70a34e6"}),"original complete execution wrapper unchanged");
 need(bindings.preparation.blob==="07349f2c859c62d58459dc9a146340dd5fc46af2"&&bindings.preparation.bytes===563339&&bindings.preparation.sha256==="9352afd7e8069544fb3778f11b479a657cfc97f5ec92a4224350ced472700796","exact V3 preparation immutable identity");
 need(same(identity(original_wrapper),{bytes:bindings.wrapper.bytes,sha256:bindings.wrapper.sha256})&&bindings.wrapper.blob==="2c9966286445414a6b780160cf529c03d0c8fc2d","exact unchanged wrapper binding");
 const entries=[bindings.preparation,bindings.wrapper,...bindings.parts];
 need(entries.length===6&&new Set(entries.map(x=>x.file)).size===6,"exact six input files");
 need(new Set(entries.map(x=>x.blob)).size===6,"six different complete immutable blobs");
 for(let i=0;i<4;i++){const actual=preparation.complete_candidate_source_index.parts[i],expected=bindings.parts[i];need(expected.part===i&&actual.part===i&&actual.blob===expected.blob&&actual.bytes===expected.bytes&&actual.sha256===expected.sha256,"complete source part "+i);}
 for(const [name,key]of [["Owner","complete_candidate_Owner"],["runner","complete_runner"],["numeric_engine","complete_original_core_engine"],["Owner_interpreter","complete_owner_interpreter"]])need(same(identity(preparation[key]),bindings[name]),"unchanged complete "+name);
 need(same(identity(JSON.stringify(preparation.complete_fixture)),bindings.fixture),"unchanged complete fixture");
 need(same(preparation.complete_candidate_source_index.source,bindings.source),"complete candidate aggregate identity");
 for(const [key,pin]of Object.entries(preparation.whole_code_identities))need(same(identity(preparation[key]),pin),"original preparation complete code pin "+key);
 const deps=[...complete_driver.matchAll(/require\("([^"]+)"\)/g)].map(x=>x[1]);
 need(same(deps,["node:fs/promises","node:path","node:crypto"]),"only three standard Node module dependencies");
 for(const text of ['await fs.mkdir(outputRoot, {recursive: false})','await fs.open(temporary, "wx")','await handle.sync()','await fs.link(temporary, target)','readback.equals(bytes)','whole_readback: true, published_to_git: false','status: "ADAPTER_FAILED_NO_PASS"','new Function("return (" + wrapperRaw + ");")()','freezeRaw: async (raw, label)','requested.length === 4','no_Owner_snapshot_resume: true','process.exitCode = 1'])need(complete_driver.includes(text),"full source contains required adapter operation "+text);
 need(!/child_process|worker_threads|fetch\(|https\.|http\.|spawn\(|execFile|eval\(/.test(complete_driver),"no process/network/eval substitute");
 need(!complete_driver.includes("complete_original_JS_Session_not_used"),"old manual Session not selected by adapter");
 need(complete_driver.includes('const whole = pin(raw), step = /^[\\x00-\\x7f]*$/.test(raw) ? 3000000 : 900000;')&&complete_driver.includes("end--")&&complete_driver.includes('covered === whole.bytes'),"same exact whole raw segmentation and full byte coverage");
 need(complete_driver.includes('exitFailure = status !== "PASS_FINITE_LITERAL_OWNER_SOURCE_REGRESSION";'),"failed source report cannot yield successful process status");
 return{schema:"retainedfreed57.portable-six-input-adapter.source-review.v1",status:"PASS_SOURCE_ONLY_NODE_NOT_EXECUTED",checks:checks.length,complete_checks:checks,driver:identity(complete_driver),wrapper:identity(original_wrapper),six_inputs:entries,dependencies:deps,claims:{complete_source_inputs_unchanged:true,syntax_parsed:true,Node_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,filesystem_behavior_executed:false,new_workflow:false},scope:"Complete source and immutable-binding review only. Filesystem calls are reviewable implementation and have not been executed in this environment."};
}
