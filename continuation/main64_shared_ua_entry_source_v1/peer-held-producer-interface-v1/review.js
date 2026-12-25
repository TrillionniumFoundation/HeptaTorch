async function reviewSharedUAProducerInterface(IO,H,pins) {
"use strict";
let checks=0;const whole=[],raws={},values={};
const need=(ok,label)=>{checks++;if(!ok)throw Error(label);};
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b,label)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),label);
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
for(const[key,pin]of Object.entries(pins)){const raw=await IO.read(pin);same(H.identity(raw),id(pin),"whole three identities "+key);raws[key]=raw;whole.push(pin);if(pin.path.endsWith(".json"))values[key]=JSON.parse(raw);}
const {I,D,PI,CI,manifest,C}=values,P=raws.P,PP=raws.PP;
const defs=raw=>{const rows=[...raw.matchAll(/^def (\w+)\(([\s\S]*?)\):/gm)],out={};for(let i=0;i<rows.length;i++){let end=rows[i+1]?.index??raw.length;const guard=raw.indexOf('\nif __name__ == "__main__":',rows[i].index);if(guard>=0&&guard<end)end=guard;out[rows[i][1]]={args:rows[i][2].split(",").map(x=>x.trim()).filter(Boolean),body:raw.slice(rows[i].index,end).trimEnd()+"\n"};}return out;};
const pd=defs(P),ppd=defs(PP),s=x=>x.replace(/\s+/g,"");
const constant=(raw,name)=>JSON.parse(raw.match(new RegExp("^"+name+" = ([^\\n]+)$","m"))[1]);
same(I.program,pins.P,"actual producer pin");same(D.program,pins.P,"actual derivation producer pin");same(I.derivation,pins.D,"actual complete derivation pin");
same(I.parent_program,pins.PP,"actual original finalseven producer");same(I.parent_input,pins.PI,"actual original finalseven input");
same(D.parent_program,I.parent_program,"D parent program");same(D.parent_input,I.parent_input,"D parent input");same(D.parent_ready,I.parent_ready,"D parent READY descriptor");
same(I.projection,pins.T,"actual Python component projection");same(I.graph,pins.G,"actual whole source graph algorithm");
same(I.component.input,pins.CI,"component complete input");
need(I.profile===D.profile&&I.profile==="main64-shared-ua-entry-public-source-v1","explicit new SOURCE profile");
same(constant(P,"PARENT"),pins.PP,"PARENT actual constant");same(constant(P,"PARENT_INPUT"),pins.PI,"PARENT_INPUT actual constant");
same(constant(P,"PROJECTION"),pins.T,"PROJECTION actual constant");same(constant(P,"GRAPH"),pins.G,"GRAPH actual constant");
same(constant(P,"OBJECT_PROGRAM"),pins.O,"original O helper constant");same(constant(P,"OBJECT_CONTRACT"),pins.C,"original C contract constant");
for(const [name,pin]of [["PARENT_READY",I.parent_ready],["COMPONENT_READY",I.component.ready],["COMPONENT_INPUT",I.component.input],["COMPONENT_DERIVATION",I.component.derivation]])same(constant(P,name),pin,"whole constant "+name);
same(pd.bind.args,["repository","input_path","input_sha256"],"original three bind arguments");
need(pd.bind.body.includes("return root, P, R, closed_round_binding, I, input_fact"),"real six binding slots");
need(s(pd.services.body).includes("returnP.services(closed_round_binding[1],closed_round_binding[3])"),"real finalseven service module and nested binding");
need(s(ppd.services.body).includes("A,C=P.services(bn_binding[3])"),"complete original parent service forwarder");
const names=["root","P","R","closed_round_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","batchnorm_output","closed_round_output","output"];
for(const n of ["run_source","read_source","calculate"])same(pd[n].args,names,"exact21 arguments "+n);
const previous=names.slice(6,-1);
need(previous.length===14,"fourteen true parent output roots");
need(s(pd.construct.body).includes("P.read_source(*closed_round_binding,"+previous.join(",")+")"),"first real20-argument finalseven read");
need(pd.construct.body.indexOf("P.read_source(")<pd.construct.body.indexOf("read_component("),"old complete parent read precedes projection");
need(pd.construct.body.includes("return before, after, client, D, PD, component, parent, facts, projection"),"complete nine-value construct return");
need(s(pd.calculate.body).includes("before,after,client,D,PD,component,parent,facts,projection=construct("),"calculate uses all nine real values");
need(pd.read_source.body.includes('"PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"'),"explicit stopped source status");
need(pd.read_source.body.includes("raw == R.encode(value) and R.same(R.decode(raw), value)"),"independent full report bytes and value equality");
need(pd.run_source.body.includes("not output.exists() and not output.is_symlink()")&&pd.run_source.body.includes("R.write_new(output / \"REPORT.json\", R.encode(value))"),"fresh output and complete original report");
need(pd.bind.body.includes("sys.flags.no_site")&&pd.bind.body.includes("not sys.flags.optimize")&&pd.bind.body.includes("sys.dont_write_bytecode"),"real strict CPython source flags");
need(pd.verify_hia.body.includes('old_summary["functions"] == 4396 and new_summary["functions"] == 4397'),"explicit true population change");
need(pd.calculate.body.includes("A.check_sources(B, R, closed_round_output / \"source82\", before)")&&pd.calculate.body.includes("A.check_sources(B, R, output / \"source82\", after)"),"both actual physical source builder gates");
need(pd.calculate.body.includes('C.import_complete_client(R, output, D["client14"])'),"full original client import gate");
const deriv=D.complete_program_derivation;
same(deriv.before,pins.PP,"whole before program identity");same(deriv.after,pins.P,"whole after program identity");
let forward=PP;for(const edit of deriv.literal_edits){need(forward.split(edit.before).length-1===1,"whole program before cardinality");forward=forward.replace(edit.before,edit.after);}need(forward===P,"whole producer forward equality");
let reverse=P;for(const edit of [...deriv.literal_edits].reverse()){need(reverse.split(edit.after).length-1===1,"whole program inverse cardinality");reverse=reverse.replace(edit.after,edit.before);}need(reverse===PP,"whole producer inverse equality");
for(const [which,table]of [["before",ppd],["after",pd]])same(deriv["complete_"+which+"_functions"],Object.entries(table).map(([name,f])=>({name,identity:H.identity(f.body)})),"all complete "+which+" function identities");
for(const row of deriv.exact_preserved_top_level_functions){need(ppd[row.name]?.body===pd[row.name]?.body,"whole retained original function "+row.name);same(H.identity(pd[row.name].body),row.identity,"retained function identity "+row.name);}
need(deriv.exact_preserved_top_level_functions.length===5,"only five claimed exact inherited function bodies");
const files=new Map();for(const p of I.files){need(!files.has(p.path),"unique current descriptor path");files.set(p.path,p);}
same([...files.keys()],[...files.keys()].sort(),"complete runtime descriptor path ordering");
same({files:I.files.length,python:I.files.filter(p=>p.path.endsWith(".py")).length,bytes:I.files.reduce((n,p)=>n+p.bytes,0)},{files:I.file_count,python:I.python_files,bytes:I.full_file_bytes},"full declared current runtime census");
same({files:I.file_count,python:I.python_files,bytes:I.full_file_bytes},{files:843,python:113,bytes:100007413},"fixed declared new runtime");
for(const p of PI.files)same(files.get(p.path),p,"complete original dependency descriptor "+p.path);
for(const p of CI.files)same(files.get(p.path),p,"complete component dependency descriptor "+p.path);
for(const p of [pins.P,pins.D,pins.T,pins.G,pins.PP,pins.PI,pins.CI,pins.C,pins.O,I.parent_ready,...Object.values(I.component)])same(files.get(p.path),p,"actual role belongs to declared runtime "+p.path);
same(D.source82_before,PI.source82,"entire original source82 mapping");same(D.before_counts,PI.source_counts,"entire original source census");
same(D.before_runtime,PI.source_runtime,"whole original runtime identity");same(D.source82_after,I.source82,"entire actual candidate source82 mapping");
same(D.after_runtime,I.source_runtime,"whole actual runtime identity");same(D.after_counts,I.source_counts,"entire new SOURCE census");
same(D.after_counts,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068},"actual new declared source counts");
same(D.client14,PI.client14,"complete original client14 mapping");same(I.client14,PI.client14,"input preserves all14 complete identities");
same(D.original14_limits,PI.original14_limits,"complete original fourteen limits");same(I.original14_limits,D.original14_limits,"input preserves fourteen limits");
need(Object.keys(I.source82).length===82&&Object.keys(I.client14).length===14&&Object.keys(I.original14_limits).length===14,"exact82/14/14 domains");
const changed=Object.keys(D.source82_before).filter(k=>JSON.stringify(D.source82_before[k])!==JSON.stringify(D.source82_after[k]));
same(changed.sort(),[...D.changed_source_paths].sort(),"exact complete changed source descriptor set");need(changed.length===3&&D.unchanged_source_count===79,"only aggregate manifest and unit28 descriptors change");
const mp=D.after_files.find(x=>x.source_path==="tools/current_runtime/source/manifest.json");
same(mp.pin,pins.manifest,"complete actual manifest carrier");same(id(pins.manifest),D.source82_after[mp.source_path],"manifest actual physical identity");
need(manifest.units.length===64&&manifest.runtime.functions===4397&&manifest.runtime.blocks===44504&&manifest.runtime.instructions===207471,"complete manifest true counts");
same(manifest.runtime.sha256,D.after_runtime.sha256,"manifest aggregate SHA");
for(const u of manifest.units)same(u.sha256,I.source82["tools/current_runtime/source/"+u.path].sha256,"all64 manifest descriptor identities");
const derive=Function("return "+raws.domain)();const domain=derive(C,I.source82,manifest);
same(domain,D.original_object_domain_after,"complete original52 object domain descriptor derivation");
same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"actual unchanged original52 partition");
need(raws.T.includes("def apply_complete(")&&raws.T.includes("def audit_function(")&&raws.T.includes("def specialize("),"all actual Python component entry functions");
need(raws.T.includes('typed(m[1].split(",") if m[1] else [], f["returns"], scope, "return")'),"actual return type follows complete function ABI");
need(!raws.T.includes("G.typed(")&&!pd.read_component.body.includes("G.typed("),"u32 domain does not invoke incompatible historical u64 gate");
need(pd.construct.body.includes("K.apply_complete(")&&pd.verify_global_authorities.body.includes('component["graph"].complete_graph(B, state[1])'),"real component and graph positive calls");
need(raws.G.includes("for v in calls if v != name")&&raws.G.includes('assert len(resolved) == len(edges), "source call graph cycle"'),"original direct-self edge rule and complete graph resolution gate");
need(pd.verify_global_authorities.body.includes("O.derive_domain(")&&pd.verify_global_authorities.body.includes('"separate_O_physical_admission_executed": False'),"descriptor domain remains separate from later physical O admission");
need(I.actual_CPython_executed===false&&I.actual_compile_executed===false&&I.actual_native_executed===false&&I.qualification_transferred===false,"all qualification boundaries explicit");
return {
schema:"heptatorch.shared-ua-producer.limited-interface-peer.v1",
status:"PASS_LIMITED_STATIC_PRODUCER_INTERFACE_NO_CONFIRMED_BLOCKER",
reviewer_relationship:"Reviewer authored the shared-UA component and later Q/outer authoring. Source33 authored this SOURCE producer and Python integration. This review is limited to that producer interface; it is not an independent repeat of the component semantics.",
pins,checks,whole_read_count:whole.length,whole_read_bytes:whole.reduce((n,p)=>n+p.bytes,0),
whole_reads:whole,declared_runtime:{files:I.file_count,python:I.python_files,bytes:I.full_file_bytes,all_runtime_bodies_read_in_this_peer:false},
interface:{bind:3,binding_slots:6,run_read_calculate_arguments:21,parent_read_arguments:20,parent_output_roots:previous,construct_return_slots:9,stopped_status:"PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK",python_projection_type_domain:"u32",old_u64_gate_modified:false},
full_program_inverse:{before:pins.PP,after:pins.P,full_replacement_rows:deriv.literal_edits.length,preserved_functions:deriv.exact_preserved_top_level_functions},
descriptors:{source_counts:I.source_counts,changed_paths:changed,unchanged_source_files:79,client_files_unchanged:14,original_object_domain:domain.counts,physical_object_admission_performed:false},
observed_source_contracts:{strict_CPython_flags_retained:true,both_physical_builder_calls_present:true,parent_complete_reader_before_projection:true,full_whole_report_recompute_present:true,all_parent_descriptors_preserved:true,complete_graph_api_present:true},
not_performed:{python_execution:true,source_entry_execution:true,component_entry_replay:true,whole64_units_read:true,aggregate_reconstruction:true,graph_resolution_execution:true,actual_stack_metadata_read:true,ELF_read:true,native_or_numeric_execution:true,Actions_logs_or_artifact_GET:true,refs_written:true},
pending:["Complete runtime body closure and source composition remain the producer author's separate review.","Actual SOURCE/CPython and fresh two-cold execution are unobserved here.","No machine-code or stack-size saving is inferred."]
};
}
return reviewSharedUAProducerInterface;
