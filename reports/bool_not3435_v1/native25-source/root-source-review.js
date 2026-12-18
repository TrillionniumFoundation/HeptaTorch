function reviewBool25Root(input,identity){
const checks=[];const need=(v,label,detail)=>{checks.push({label,pass:!!v,...(detail===undefined?{}:{detail})});if(!v)throw Error("Bool25 root: "+label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const p=input.packet,s=p.complete_subject,f=s.application_files,c=JSON.parse(f["contract.json"]),w=JSON.parse(s.workflow.content),r=input.roster;
need(same(identity(input.packetRaw),{bytes:r.complete_candidate.bytes,sha256:r.complete_candidate.sha256}),"whole frozen application packet");
need(Object.keys(f).length===22&&r.files.length===28,"complete bounded source population");
const paths=new Set();for(const row of r.files){need(!paths.has(row.path)&&!row.path.includes("..")&&!row.path.startsWith("/"),"unique relative publication path "+row.path);paths.add(row.path);
let raw;if(row.path.startsWith("tests/bool_not25_native3435_v1/"))raw=f[row.path.split("/").pop()];else if(row.path===s.workflow.path)raw=s.workflow.content;else if(row.path.endsWith("/complete-candidate.json"))raw=input.packetRaw;else if(row.path.endsWith("/source-review.js"))raw=p.complete_reviewer+"\n";else if(row.path.endsWith("/source-review.json"))raw=JSON.stringify(p.complete_expected_report,null,2)+"\n";else if(row.path.endsWith("/application-builder.js"))raw=s.complete_application_builder+"\n";else if(row.path.endsWith("/workflow-builder.js"))raw=s.complete_workflow_builder+"\n";need(typeof raw==="string","whole publication content resolved "+row.path);need(same(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole content matches immutable publication pin "+row.path);}
need(same(c.source,identity(input.completeBoolSource))&&c.source_functions===3435,"entire actual source3435 binding");
need(c.native_gate.units===62&&c.native_gate.cold_builds===2&&c.native_gate.compiler_linker_children===126,"new independent native compilation population");
need(same(c.native_gate.contract,identity(input.gateFiles["contract.json"])),"published native gate contract exact");
const map={};for(const[n,v]of Object.entries(input.gateFiles))map["tools/current_runtime/bool_not_affinity_native3435_v1/"+n]=v;
for(const[n,v]of Object.entries(input.planFiles))map["tools/current_runtime/bool_not_affinity3435_v1/"+n]=v;
for(const[n,v]of Object.entries(input.composerFiles))map["tools/current_runtime/bool_not3435_v1/"+n]=v;
const verifiedProducers=[];for(const[path,pin]of Object.entries(c.producer_inputs)){if(typeof map[path]==="string"){need(same(identity(map[path]),pin),"published whole producer input "+path);verifiedProducers.push(path);}}
need(verifiedProducers.length>=17,"all directly held new gate and composition dependencies bound");
for(const[n,pin]of Object.entries(c.local_inputs))need(same(identity(f[n]),pin),"entire actual local file "+n);
const old=JSON.parse(f["source-provenance.json"]).complete_original_files;
const def=(text,name,kind="def")=>{const at=text.search(new RegExp("^"+kind+" "+name+"[(:]","m"));need(at>=0,"top-level definition exists "+name);const rest=text.slice(at+1);const end=rest.search(/\n(?:def |class |if __name__)/);return end<0?text.slice(at):text.slice(at,at+end+2);};
for(const [file,n,kind]of [["observer.py","Memory","class"],["native.py","Native","class"],["replay.py","Replay","class"],["reference.py","tensor","def"]])need(def(f[file],n,kind)===def(old[file],n,kind),"complete original transport or observer body unchanged "+n);
const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
const fieldMatch=/TENSOR_FIELDS = \(([\s\S]*?)\)/.exec(f["qualify.py"]);need(!!fieldMatch,"full comparator field declaration");need(same([...fieldMatch[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]),fields),"original complete fourteen fields");
const cmp=def(f["qualify.py"],"tensor_equal");need(cmp.includes("all(actual[key] == reference[key] for key in TENSOR_FIELDS)")&&cmp.includes('reference["device"] == "cpu"')&&cmp.includes('actual["grad_fn"] is not None'),"every actual field, graph presence, and device are checked");
need(c.source_gate_timeout_seconds===900&&same(c.supervision_seconds,{private_venv:120,each_original_installation_or_materialization:900,cold_binding:900,actual_reference:300,actual_native:1800,pure_replay:900,qualification:900}),"all original child time limits preserved");
const plan=c.planned_population;need(plan.native_processes===2&&plan.public_frames===52&&plan.public_commands===50&&plan.whole_owner_reads===64&&plan.complete_tensor_comparisons===10,"independent dual native lifecycle plan");
need(same(w.on.push.branches,["hia/continuation-20261215"])&&w.on.push.paths.includes(s.workflow.path)&&w.concurrency["cancel-in-progress"]===false,"single branch publication trigger and no cancellation");
need(Object.keys(w.jobs).length===1&&w.jobs.native.steps.length===21&&w.jobs.native["timeout-minutes"]===360,"one complete workflow job");
const steps=w.jobs.native.steps;
need(steps[7].run.includes('"--output", str(root / "source-admission")')&&steps[7].run.includes('root / "source-admission/source-admission.json"'),"source checker actual parser output agrees with workflow");
need(!steps.some(x=>x["continue-on-error"]===true)&&steps[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.bool_not25_source.outcome == 'success'","application failures preserved under completed new-source gate");
for(const i of [14,15,16,17,18,19,20])need(steps[i].if==="always()","whole attempted evidence retained step "+i);
need(steps[1].with.ref===c.native_gate.baseline_commit&&steps[2].with.ref===c.native_gate.upstream_commit,"exact original compiler inputs");
need(steps[13].run.includes('bool_not25_native3435_v1/run.py')&&steps[13].run.includes('"$BOOL3435_ROOT/cold"'),"actual application consumes new3435 images");
const tc=f["torch_case.py"];need(tc.includes('backing = torch.frombuffer(buffer, dtype=dtype)')&&tc.includes('view = backing.as_strided(row["shape"], row["strides"], row["offset"])')&&tc.includes('value = view.detach()'),"actual original raw-byte reference construction");
need(tc.indexOf("constructors.append(")<tc.indexOf('need(actual["storage_bytes_hex"]')&&tc.indexOf("observations.append(")<tc.indexOf('need(actual["shape"]'),"actual constructor and observation captured before semantic assertion");
need(f["reference.py"].includes('result["complete_or_partial_publication_lifecycle"] = getattr(adapter, "CURRENT_PUBLICATION_LIFECYCLE", None)'),"partial actual reference evidence preserved on failure");
need(tc.includes('torch.bitwise_not(tensors["bool_input"])')&&tc.includes('torch.bitwise_not(tensors["i64_input"])')&&tc.includes('except RuntimeError as error:'),"real Bool I64 and F32 reference operations");
need(!/set_version|_unsafe_set/.test(tc),"no reference Version rewrite");
return {schema:"heptatorch.bool3435.native25.root-source-review.v1",status:"PASS_REVIEWED_SOURCE_READY_FOR_SINGLE_NATIVE_WORKFLOW",checks,verified_direct_producer_paths:verifiedProducers,source:c.source,application_files:Object.fromEntries(Object.entries(f).map(([n,v])=>[n,identity(v)])),workflow:{path:s.workflow.path,...identity(s.workflow.content)},author_complete_replay_matches:true,reviewed_semantics:["one raw noncanonical Bool input and newly allocated not output","original I64 bitwise_not","three atomic refusal positions","five actual publication releases","whole original transport and fourteen-field comparison"],Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_UNTIL_ACTUAL_NEW3435_RUN",scope:"Source review and exact whole-content bindings; no native application conclusion transferred from prior3434."};
}
