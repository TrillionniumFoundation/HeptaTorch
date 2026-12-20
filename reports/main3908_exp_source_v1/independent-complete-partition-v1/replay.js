async function replayExp6IndependentStage(I,stage,readWholePin,U,T,G,capture){
"use strict";
const reads=[];let generated=null;
const need=(v,s)=>{if(!v)throw Error("Exp6 independent replay: "+s);};
const read=async(p,label)=>{need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha),"complete pin "+label);const raw=await readWholePin(p,label);const id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole source/result "+label);reads.push({label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;};
const save=(key,raw)=>{need(typeof raw==="string","whole capture text");if(["phase-old","phase-new","delta-result","facts-and-metadata","python-source-and-workflow-interface","result"].includes(key))generated=raw;if(capture){const r=capture(stage+":"+key,raw);need(!(r&&typeof r.then==="function"),"capture must be synchronous; persist complete text before comparison");}};
need(I.schema==="heptatorch.main3908-exp.independent-phased-replay-input.v1"&&Object.prototype.hasOwnProperty.call(I.stages,stage),"exact allowed stage");
const row=I.stages[stage];
for(const[key,p]of Object.entries(I.helpers))await read(p,"fixed helper "+key);
const program=await read(row.program,"whole stage program"),input=JSON.parse(await read(row.input,"whole stage input"));
let result;
if(row.kind==="phase")result=await(new Function(program+";return reviewExp6Phase;")())(input,row.argument,read,U,T,G,save);
else if(row.kind==="delta")result=await(new Function(program+";return reviewExp6Delta;")())(input,read,U,T,G,save);
else if(row.kind==="api"){const api=new Function(program+";return createExp6ProductionReview;")()(U,T,G);result=await api[row.method](input,read,save);}
else if(row.kind==="parts")result=await(new Function(program+";return reviewExp6SourceParts;")())(input,read,U,T,G,save);
else if(row.kind==="final")result=await(new Function(program+";return reviewExp6FinalBinding;")())(input,read,U,T,G,save);
else throw Error("unknown exact stage kind");
need(generated!==null,"entire generated result captured");
if(typeof result==="string")need(result===generated,"entire returned string and capture equal");
else need(JSON.stringify(result)+(row.kind==="phase"?"\n":"")===generated||JSON.stringify(result,null,2)+"\n"===generated,"complete object return equals capture");
save("complete-before-comparison",generated);
let expected;
if(row.expected_parts){
 const m=JSON.parse(await read(row.expected_parts,"expected whole-result manifest")),pieces=[];let offset=0;
 for(const[i,p]of m.parts.entries()){need(p.index===i&&p.start===offset&&p.end===offset+p.bytes&&p.bytes>0&&p.bytes<=900000,"expected bounded ordered part");pieces.push(await read(p,"expected part "+i));offset=p.end;}
 expected=pieces.join("");const id=U.identity(expected);need(offset===m.whole.bytes&&id.bytes===m.whole.bytes&&id.sha256===m.whole.sha256&&G.gitBlob(T.encode(expected))===m.whole.blob_sha,"complete expected parts identity");
}else expected=await read(row.expected,"complete expected result");
need(generated===expected,"entire generated result equals expected before any qualification claim");
const obj=JSON.parse(generated);need(obj.checks===row.checks&&obj.qualification==="HOLD","exact independent count and unchanged HOLD");
const receipt={schema:"heptatorch.main3908-exp.independent-stage-fresh-replay.v1",status:"PASS_WHOLE_SOURCE_REPLAY_ONLY",stage,program:row.program,input:row.input,complete_result:{blob_sha:G.gitBlob(T.encode(generated)),...U.identity(generated)},checks:obj.checks,complete_generated_before_compare:true,complete_result_equal:true,complete_read_roster:reads,unique_sources:new Set(reads.map(x=>x.blob_sha)).size,whole_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),actual_Python_or_native_or_payload_or_log_or_START_or_refs:false,qualification:"HOLD"};
const out=JSON.stringify(receipt,null,2)+"\n";if(capture)capture(stage+":replay-receipt",out);return receipt;
}
