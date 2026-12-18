function reviewF32DagPrivateEvidence(input,identity){
const need=(x,m)=>{if(!x)throw Error("F32 private evidence: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ev=s=>new Function("return ("+s+"\n);")();
const p=input.packet,r=input.actual,source="hia-asm.v1 hepta.hia.program.v8 f32_dag_scoped_controls\n"+p.complete_sources.map(x=>x.complete_body).join("");
need(eq(identity(source),r.scoped_source)&&r.functions===296&&p.complete_sources.length===296,"entire actual scoped source");
const parser=ev(p.complete_parser)(identity),parsed=parser.strictSource(source),typed=ev(p.complete_typed_reviewer),bodies={},rng={};
for(const m of input.originalRng03.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm))rng[m[1]]=m[0];
const originals=[],added=[];
for(const x of p.complete_sources){need(!Object.hasOwn(bodies,x.name)&&eq(identity(x.complete_body),x.identity),"whole unique function "+x.name);bodies[x.name]=x.complete_body;
need(eq([...parsed.calls[x.name]].sort(),[...x.callees].sort()),"all original callee names "+x.name);
if(x.origin==="new")added.push(x);else{need(x.complete_body===(x.origin==="original_rng03"?rng[x.name]:input.originalBodies[x.name]),"all whole immutable original body "+x.name);originals.push({name:x.name,origin:x.origin,...x.identity});}}
need(added.length===14&&originals.length===282,"entire source origins");
const typedProofs=added.map(x=>typed(x.complete_body,parsed.signatures));need(eq(typedProofs,p.typed_new_functions),"entire strict typed proof");
const active=new Set(),done=new Set();function visit(n){need(bodies[n]&&!active.has(n),"complete acyclic function "+n);if(done.has(n))return;active.add(n);for(const t of parsed.calls[n])visit(t);active.delete(n);done.add(n);}for(const n of parsed.order)visit(n);need(done.size===296,"all complete callees");
const dec=ev(input.decoder)(identity,b=>identity(b).sha256),capture=ev(input.capture),base=dec.hex(r.complete_actual_before_state_hex,"complete actual before");
need(eq(identity(base),r.before)&&eq(r.before,{bytes:699024,sha256:"bcae645dcd1412fa087fe1ced4128408529ed6e56dfd2ad7d735193c8d5fa14c"})&&r.complete_actual_before_state_hex===p.complete_actual_before_hex,"original failure state complete bytes");
const states={},audits=[];
for(const [key,v]of Object.entries(r.complete_states)){const decoded=dec.decodeRow(base,r.before,key,{identity:v.identity,roles:v.roles,complete_delta_from_initial:v.complete_delta_from_actual_before});states[key]=decoded.bytes;audits.push(decoded.audit);}
need(audits.length===9&&Array.isArray(r.probes)&&r.probes.length===0,"exact numeric-only nine-state run");
const state=pin=>{need(states[pin.sha256]&&states[pin.sha256].length===pin.bytes,"whole referenced state");return states[pin.sha256];};
const simplify=t=>({node:t.node,descriptor_words:t.complete_descriptor_words,dtype:String(t.dtype),rank:String(t.rank),elements:t.numel,logical_hex:t.logical_hex,version:t.complete_Version_row[2],storage:t.complete_descriptor_words[27],version_token:t.complete_descriptor_words[28]});
const observations=[];function observe(pin,record,label){const t=capture(state(pin),record.descriptor_words[24]);need(eq(simplify(t),record),"every full tensor field "+label);observations.push({label,state:pin,complete_tensor:t});return t;}
need(r.original_inputs_before.length===4&&r.original_inputs_after.length===4,"all original inputs");
const oldInputs=r.original_inputs_before.map((x,i)=>observe(r.before,x,"original-before:"+i));let previous=r.before;
for(const [i,row]of r.numeric.entries()){need(eq(row.before,previous)&&row.error_word==="0"&&dec.get(state(row.after),0,"whole error")===0n,"entire sequential Owner and error "+i);
need(bodies[row.function]&&row.args.length+1===parsed.signatures[row.function][0].length&&row.args.every(x=>/^(0|[1-9][0-9]*)$/.test(x)),"exact helper ABI "+i);
need(Number.isSafeInteger(row.source_instructions)&&row.source_instructions>0,"actual per-call instruction field");
if(row.capture)observe(row.after,row.capture,row.label);previous=row.after;}
need(r.numeric.length===29,"all original actual numeric calls");
for(let i=0;i<4;i++)observe(previous,r.original_inputs_after[i],"original-after:"+i);
need(eq(r.original_inputs_before,r.original_inputs_after),"all original84 descriptor words and logical bytes unchanged");
for(const pin of Object.values(r.complete_states).map(x=>x.identity))for(let i=0;i<4;i++)need(eq(capture(state(pin),oldInputs[i].handle),oldInputs[i]),"complete original tensor/storage/Version/geometry unchanged at every state");
const named=label=>{const a=r.numeric.filter(x=>x.label===label);need(a.length===1,"unique original step "+label);return a[0];};
const first=named("explicit independent seed copy"),sum=named("fresh F32 sum"),alloc=named("original allocator deposit table"),second=named("second independent seed copy"),dep0=named("deposit borrowed owned0 seed"),dep1=named("second deposit fresh owned0 sum"),third=named("third independent seed copy"),dep2=named("third deposit owned1 inplace sum");

const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const seed=dec.hex(r.original_inputs_before[3].logical_hex,"seed values"),dv=new DataView(seed.buffer,seed.byteOffset,seed.byteLength),values=Array.from({length:seed.length/4},(_,i)=>dv.getFloat32(i*4,true));
need(values.length===4&&values.every(Number.isFinite),"complete finite F32 seed");
const expected=multiple=>{const b=new Uint8Array(seed.length),v=new DataView(b.buffer);values.forEach((x,i)=>v.setFloat32(i*4,multiple*x,true));return hex(b);};
for(const row of [first,second,third]){need(row.capture.logical_hex===expected(1)&&row.capture.storage!==r.original_inputs_before[3].storage&&row.capture.version_token!==r.original_inputs_before[3].version_token,"complete independent copy data and tokens");need(row.capture.descriptor_words[25]==="0"&&row.capture.descriptor_words[50]==="0","new private seed holds");}
need(new Set([first,second,third].map(x=>x.capture.storage)).size===3&&new Set([first,second,third].map(x=>x.capture.version_token)).size===3,"all three independent seed copies");
need(sum.capture.logical_hex===expected(2)&&sum.capture.node!==first.capture.node&&sum.capture.storage!==first.capture.storage,"independent complete F32 sum");
need(eq(capture(state(sum.after),first.capture.descriptor_words[24]),capture(state(first.after),first.capture.descriptor_words[24])),"complete summed source unchanged");
const TAG=1n<<63n,absolute=(raw,s)=>{const q=BigInt(s);return q>=TAG?139264+144+552*Number(dec.get(raw,139280,"slots"))+Number(q&(TAG-1n)):Number(q);};
const tableAt=pin=>absolute(state(pin),alloc.returned),word=(pin,offset)=>dec.get(state(pin),tableAt(pin)+offset,"whole gradient table");
need(alloc.args[0]==="168","exact original21-word table");
for(let i=0;i<21;i++){const row=named("zero table word "+i);need(row.function==="putw"&&BigInt(row.args[0])===BigInt(alloc.returned)+8n*BigInt(i)&&row.args[1]==="0"&&word(row.after,8*i)===0n,"all21 table words");}
for(const row of [dep0,dep1,dep2])need(row.returned==="1"&&row.args[0]===alloc.returned&&row.args[1]==="6"&&row.args[2]==="6","entire fixed deposit ABI and success");
need(dep0.args[4]==="0"&&word(dep0.after,48)===BigInt(first.returned)&&word(dep0.after,160)===0n,"first borrowed gradient table");
need(dep1.args[4]==="1"&&dep1.capture.logical_hex===expected(2)&&word(dep1.after,48)===BigInt(dep1.capture.node)&&word(dep1.after,160)===1n,"fresh owned gradient installed");
need(![first.returned,second.returned].includes(dep1.capture.node)&&![first.capture.storage,second.capture.storage].includes(dep1.capture.storage),"borrowed old plus incoming use fresh Storage");
const borrowedBefore=capture(state(dep0.after),first.capture.descriptor_words[24]),borrowedAfter=capture(state(dep1.after),first.capture.descriptor_words[24]);
need(borrowedBefore.logical_hex===borrowedAfter.logical_hex&&eq(borrowedBefore.complete_Version_row,borrowedAfter.complete_Version_row)&&borrowedAfter.complete_descriptor_words[25]==="0","borrowed complete data and Version preserved; temporary hold cleared");
need(dep2.capture.node===dep1.capture.node&&dep2.capture.storage===dep1.capture.storage&&dep2.capture.version_token===dep1.capture.version_token&&eq(dep2.capture.descriptor_words,dep1.capture.descriptor_words),"owned gradient same complete descriptor and tokens");
need(BigInt(dep2.capture.version)===BigInt(dep1.capture.version)+1n&&dep2.capture.logical_hex===expected(3)&&word(dep2.after,48)===BigInt(dep1.capture.node)&&word(dep2.after,160)===1n,"owned in-place complete arithmetic and exact Version increment");
need(r.status==="PASS_SCOPED_F32_PRIVATE_AND_ANCESTOR_CONTROLS"&&r.qualification.whole_public_entry_executed===false&&r.qualification.ordinary_backward_integrated===false&&r.qualification.native===false,"precise original private scope");
return {schema:"heptatorch.f32-dag-private-independent-whole-evidence.v1",status:"PASS_COMPLETE_SCOPED_F32_PRIVATE_EVIDENCE_ONLY",parent:p.parent,scoped_source:r.scoped_source,functions:296,complete_original_functions:originals,complete_new_function_typed_reviews:typedProofs,complete_function_call_DAG:true,
complete_actual_before:r.before,complete_state_audits:audits,complete_numeric_steps:r.numeric.map(x=>({label:x.label,function:x.function,args:x.args,returned:x.returned,error_word:x.error_word,before:x.before,after:x.after,reported_per_call_instructions:x.source_instructions})),complete_recomputed_tensor_observations:observations,
all_four_original_inputs_at_all_nine_states_recomputed:true,all84_descriptor_fields_and_complete_Tensor_Storage_Version_geometry_checked:true,seed_values:values,expected_complete_F32_hex:[expected(1),expected(2),expected(3)],borrowed_gradient_data_and_complete_Version_preserved:true,owned_gradient_same_descriptor_storage_and_version_token:true,owned_version_increment:1,original_probes_in_this_run:0,
graph_probe_claims_transferred_to_this_numeric_run:false,independent_data_decoder_executed:true,HIA_VM_reexecuted_by_root:false,native_executed:false,Torch_executed:false,ordinary_backward_integrated:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}