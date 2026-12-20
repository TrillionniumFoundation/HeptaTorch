async function checkTensor3908CaptureTextStorage(input,U,UTF8,Git,J){
"use strict";
const checks=[],cases=[],need=(v,s)=>{if(!v)throw Error("capture text SOURCE control: "+s);checks.push(s);},id=t=>({blob_sha:Git.gitBlob(UTF8.encode(t)),...U.identity(t)});
const create=new Function(input.complete_factor_source+";return createTensor3908CaptureTextStorage;")();
const sourceWords=["QUJD","REVG","R0hJ","SktM","TU5P","UFFS","U1RV","VldY"];
const sources=sourceWords.map((word,ordinal)=>{const complete_raw=word.repeat(40);return{ordinal,complete_raw,complete_pin:id(complete_raw)};});
const profile=J(JSON.stringify(input.complete_profile)).value;
profile.complete_existing_text_sources=sources.map(s=>({ordinal:s.ordinal,complete_existing_raw_text:s.complete_pin,source_kind:"entire-saved-canonical-Base64-text",source_raw_ZIP_interval:{scope:"NON_NATIVE_TEXT_ONLY"}}));
profile.complete_saved_ZIP_join=id("NON_NATIVE SOURCE JOIN\n");profile.complete_original_ZIP={scope:"NON_NATIVE_NO_ZIP"};
const api=create(U,UTF8,Git,J,profile);
const spec=raw=>({storage_scope_id:"NON_NATIVE-capturetext-v1",capture_label:"member-0000/phase-A",original_capture_raw:raw,complete_original_capture:id(raw)});
function make(raw){return api.factor(spec(raw),sources);}
async function rebuild(factor,override){
 const m=factor.manifest(),map=new Map(sources.map(s=>[s.complete_pin.blob_sha,s.complete_raw]));
 for(const row of m.complete_new_literal_containers){const c=factor.newContainer(row.ordinal);need(c.pin.bytes<=675000&&c.complete_raw!==spec("").original_capture_raw,"complete new scoped container cap");map.set(c.pin.blob_sha,c.complete_raw);}
 let reads=0;
 const out=await api.reconstruct(factor.manifestRaw,factor.manifestPin,async(p,role)=>{reads++;if(override)return override(p,role,map);need(map.has(p.blob_sha),"complete NON_NATIVE stored text present");return map.get(p.blob_sha);});
 return{out,reads,m,map};
}
const texts=[
 '{"source_scope":"NON_NATIVE","unsafe":9007199254740993,"decimal":1.00000000000000010e+2,"minusZero":-0,"unicode":"é🙂","all":'+JSON.stringify(sources.map(x=>x.complete_raw))+'}\n',
 JSON.stringify({scope:"NON_NATIVE",repeated:[sources[2].complete_raw,sources[2].complete_raw,sources[7].complete_raw,sources[2].complete_raw],throw:{value_type:"undefined"},null_throw:{value_type:"null",value:null}})+"\n",
 '{"scope":"NON_NATIVE","onlyLiteral":"No borrowed texts occur in this capture."}\n',
 JSON.stringify({scope:"NON_NATIVE",largeLiteral:"é🙂\u0000\n\\\"".repeat(14000),source:sources[4].complete_raw,tail:"完整"})+"\n",
 sources[0].complete_raw+sources[1].complete_raw+sources[0].complete_raw
];
for(let i=0;i<texts.length;i++){
 const f=make(texts[i]),{out,reads,m}=await rebuild(f);
 need(out.complete_original_capture_raw===texts[i]&&JSON.stringify(out.complete_original_capture)===JSON.stringify(id(texts[i])),"entire exact positive original capture "+i);
 need(m.borrowed_text_bytes+m.new_literal_text_bytes===id(texts[i]).bytes&&m.complete_segments.at(-1).character_end_exclusive===texts[i].length,"exact complete positive intervals/EOF "+i);
 need(out.Git_CREATES===0&&out.actual_member_invocations===0&&out.canonical_payload_decodes===0&&m.original_capture_modified===false&&m.original_runtime_modified===false,"no runtime/capture/decoder changes "+i);
 need(m.complete_new_literal_containers.every(c=>!sources.some(s=>s.complete_pin.blob_sha===c.complete_container.blob_sha)),"only independent new scoped container identities "+i);
 cases.push({name:"positive-"+i,scope:"NON_NATIVE",complete_input_identity:id(texts[i]),complete_plan:f.manifestPin,segments:m.complete_segments.length,new_containers:m.complete_new_literal_containers.length,borrowed_occurrences:m.borrowed_occurrences,local_text_reads:reads,exact_reconstruction:true});
}
let base=make(texts[0]),baseValues=await rebuild(base);
async function rejected(name,operation){
 let caught=false,error;
 try{await operation();}catch(e){caught=true;error={type:e===null?"null":typeof e,name:e?.name??null,message:e?.message??String(e)};}
 need(caught,"explicit NON_NATIVE refusal "+name);
 cases.push({name,scope:"NON_NATIVE",rejected:true,refusal:error,actual_tool_calls:0});
}
const altered=mutate=>{const m=base.manifest();mutate(m);const raw=JSON.stringify(m)+"\n";return api.reconstruct(raw,id(raw),async p=>{need(baseValues.map.has(p.blob_sha),"NON_NATIVE fixed map");return baseValues.map.get(p.blob_sha);});};
await rejected("capture whole identity mismatch",()=>api.factor({...spec(texts[0]),complete_original_capture:id(texts[0]+"x")},sources));
await rejected("existing raw text mismatch",()=>api.factor(spec(texts[0]),sources.map((x,i)=>i?x:{...x,complete_raw:x.complete_raw.slice(4)})));
await rejected("empty capture missing",()=>make(""));
await rejected("unpaired surrogate source text",()=>make("\ud800"));
await rejected("old scope lacks new storage suffix",()=>api.factor({...spec(texts[0]),storage_scope_id:"tensor3908-saved188-root-once-01"},sources));
await rejected("segment gap",()=>altered(m=>m.complete_segments[1].character_start++));
await rejected("wrong borrowed source identity",()=>altered(m=>{const r=m.complete_segments.find(r=>r.kind==="borrowed-entire-existing-text");r.complete_existing_source={...r.complete_existing_source,blob_sha:"0000000000000000000000000000000000000000"};}));
await rejected("partial borrowed source range",()=>altered(m=>m.complete_segments.find(r=>r.kind==="borrowed-entire-existing-text").source_character_start=1));
await rejected("reordered complete segments",()=>altered(m=>{const a=m.complete_segments[0];m.complete_segments[0]=m.complete_segments[1];m.complete_segments[1]=a;}));
await rejected("missing final complete segment",()=>altered(m=>m.complete_segments.pop()));
await rejected("wrong whole EOF",()=>altered(m=>m.complete_original_character_count++));
await rejected("wrong borrowed byte total",()=>altered(m=>m.borrowed_text_bytes++));
await rejected("wrong new container population",()=>altered(m=>m.complete_new_literal_containers.pop()));
await rejected("original capture mutation claim",()=>altered(m=>m.original_capture_modified=true));
await rejected("corrupt container readback",()=>rebuild(base,(p,role,map)=>role.startsWith("new-literal/")?map.get(p.blob_sha)+" ":map.get(p.blob_sha)));
await rejected("original bare borrowed text is not a new write candidate",()=>base.newContainer(base.manifest().complete_segments.find(r=>r.kind==="borrowed-entire-existing-text").ordinal));
need(texts[0].includes("9007199254740993")&&texts[0].includes("1.00000000000000010e+2")&&baseValues.out.complete_original_capture_raw===texts[0],"complete unsafe integer/decimal/-0 lexemes were never normalized");
return{schema:"heptatorch.public.tensor3908.capture-text-storage-NON_NATIVE-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_TEXT_CONTROLS_ONLY",checks:checks.length,complete_checks:checks,complete_cases:cases,positive_cases:texts.length,refusal_cases:cases.length-texts.length,original_runtime_capture_unchanged:true,original_actual_capture_read:false,actual_payload_or_log_reads:0,ZIP_or_member_decodes:0,member_executions:0,Git_CREATES:0,refs_written:false};
}
