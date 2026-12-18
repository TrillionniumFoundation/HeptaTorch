function checkPublic32PartialAllocationRetry(report,initialBytes,originalDefinitions,engineCode,identity,observeOwner){
"use strict";
const need=(v,m)=>{if(!v)throw Error("public32 partial-allocation proof: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),equal=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
const fromHex=s=>{need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s),"complete canonical hex");return Uint8Array.from(s.match(/../g)||[],v=>parseInt(v,16));},hex=b=>Array.from(b,v=>v.toString(16).padStart(2,"0")).join("");
const q=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole word extent");let n=0n;for(let j=7;j>=0;j--)n=(n<<8n)|BigInt(raw[at+j]);return n;},B=139264,TAG=1n<<63n;
need(same(identity(initialBytes),report.initial)&&report.initial.bytes===305808&&report.case.initial_pool===131072,"exact original default initialization");
function decode(d){need(same(d.base,report.initial)&&d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference"&&d.full_bytes_compared===d.result_length,"complete normalized delta");
const out=new Uint8Array(d.result_length);out.set(initialBytes.slice(0,out.length));need(equal(fromHex(d.truncated_base_tail_hex),initialBytes.slice(Math.min(initialBytes.length,out.length))),"whole removed initial tail");let end=0;
for(const r of d.complete_byte_differences){const before=fromHex(r.before_hex),after=fromHex(r.after_hex);need(Number.isSafeInteger(r.offset)&&r.offset>=end&&before.length>0&&before.length===after.length&&r.offset+after.length<=out.length,"complete disjoint delta extent");for(let j=0;j<before.length;j++){need(out[r.offset+j]===before[j]&&before[j]!==after[j],"all changed byte values");out[r.offset+j]=after[j];}end=r.offset+after.length;}need(same(identity(out),d.result),"whole reconstructed bytes");return out;}
function tables(raw){const slots=Number(q(raw,B+16)),pool=Number(q(raw,B+24));need(slots===64&&B+144+552*slots+pool===raw.length,"complete fixed Owner extent");const all={};for(let k=1;k<=8;k++){all[k]=Array.from({length:slots},(_,i)=>Array.from({length:8},(_,w)=>String(q(raw,B+128+((k-1)*slots+i)*64+8*w))));}return all;}
const live=t=>Object.fromEntries(Object.entries(t).map(([k,v])=>[k,v.filter(r=>r[1]==="1").length]));
const histories=report.complete_public_histories.filter(h=>h.request_words.length===1&&h.request_words[0][0]==="32");need(histories.length===1,"one client public32 frame");const h=histories[0],attempts=h.attempts;
need(attempts.length===2&&same(attempts,report.public_call.attempts),"two complete actual target attempts");
need(attempts[0].entry_status==="3"&&attempts[0].pool==="524288"&&attempts[0].hint_pool==="1048576"&&attempts[0].discarded_trial_retry_from_original_committed===true,"capacity refusal and original retry");
need(attempts[1].entry_status==="0"&&attempts[1].pool==="1048576"&&attempts[1].committed===true,"larger successful original trial");
const records=report.complete_original_entry_attempts.filter(e=>e.request_hex===h.request_hex);need(records.length===2,"same complete client request in both entries");
for(let i=0;i<2;i++)need(records[i].response_hex===attempts[i].entry_response_hex&&records[i].returned===attempts[i].entry_returned,"exact actual target reply binding");
const setup=decode(report.complete_owner_phases[0].state),firstClone=decode(records[0].cloned_state),failed=decode(records[0].actual_trial_state),retryClone=decode(records[1].cloned_state),computed=decode(records[1].actual_trial_state);
need(equal(setup,firstClone)&&same(identity(setup),h.before),"first original clone equals complete committed setup");
const vm=eval("("+engineCode+")")(originalDefinitions,[]),replayed=new Uint8Array(Number(139264n+vm.run("so_state_size",[64n,1048576n]))),sourceId=identity(setup);
const cloned=vm.run("clone_state",[setup,replayed,64n,1048576n],1000000000),cloneSteps=vm.steps;
need(cloned===0n&&equal(replayed,retryClone)&&same(sourceId,identity(setup)),"every retry clone byte independently recreated from original committed setup");
need(q(failed,0)===3n&&q(failed,56)===1048576n&&q(failed,B+24)===524288n,"failed trial error, hint and original pool");
need(q(retryClone,0)===0n&&q(retryClone,48)===0n&&q(retryClone,56)===0n&&q(retryClone,80)===0n,"partial error, hints and private hold absent from retry clone");
const beforeTables=tables(setup),failedTables=tables(failed),retryTables=tables(retryClone);
need(same(beforeTables,retryTables),"all 512 original slot rows restored before retry");
need(same(live(beforeTables),{"1":2,"2":4,"3":2,"4":0,"5":0,"6":2,"7":0,"8":0}),"exact pre-call live census");
need(same(live(failedTables),{"1":3,"2":5,"3":2,"4":0,"5":0,"6":3,"7":0,"8":0}),"partial Tensor, geometry Storage and private Hold actually allocated");
const added={};for(const k of ["1","2","6"]){added[k]=failedTables[k].map((words,i)=>({slot:i+1,words})).filter(x=>x.words[1]==="1"&&beforeTables[k][x.slot-1][1]!=="1");need(added[k].length===1,"one new live partial object of kind "+k);}
const tensor=added[1][0],storage=added[2][0],hold=added[6][0],storageToken=(BigInt(storage.words[0])<<32n)|(2n<<24n)|BigInt(storage.slot),holdToken=(BigInt(hold.words[0])<<32n)|(6n<<24n)|BigInt(hold.slot);
need(same(tensor.words.slice(2),["0","0","0","0","3","0"]),"partial descriptor has no data Storage or Version");
need(same(storage.words.slice(2),["524096","144","144","1","1","0"])&&same(hold.words.slice(2),[String(storageToken),"1","0","0","0","0"])&&q(failed,80)===holdToken,"full private geometry Storage and Hold linkage");
need(q(failed,8)===4n&&q(failed,120)===3n&&q(setup,8)===3n&&q(setup,120)===2n&&q(retryClone,8)===3n&&q(retryClone,120)===2n,"failed descriptor and incarnation increments do not survive retry");
const start=raw=>B+144+552*Number(q(raw,B+16)),geometryOffset=start(failed)+Number(storage.words[2]),geometry=failed.slice(geometryOffset,geometryOffset+144);
need(Array.from({length:8},(_,i)=>q(geometry,8*i)).every(v=>v===0n),"geometry not yet attached to the result descriptor");
const shape=Array.from({length:5},(_,i)=>String(q(geometry,64+8*i))),strides=Array.from({length:5},(_,i)=>String(q(geometry,104+8*i)));
need(same(shape,report.independent_JS_reference.shape)&&same(strides,report.independent_JS_reference.strides),"complete result shape/stride allocation exists before data allocation refusal");
function inputSpans(raw,owner){const p=start(raw),out={};for(const [handle,o]of Object.entries(owner.seen)){
 const node=BigInt(o.node),page=q(raw,4096+8*Number(node>>8n));need((page&TAG)!==0n,"page pointer tag");
 const descriptorAt=p+Number(page&(TAG-1n))+672*Number(node&255n);
 const rows={};for(const [kind,token]of [[1,handle],[2,o.storage_token],[3,o.version_handle],...(o.geometry?[[6,o.geometry.hold],[2,o.geometry.storage_token]]:[])]){const h=BigInt(token),slot=Number(h&0xffffffn);rows[kind+":"+token]=Array.from({length:8},(_,i)=>String(q(raw,B+128+((kind-1)*64+slot-1)*64+8*i)));}
 out[handle]={descriptor:hex(raw.slice(descriptorAt,descriptorAt+672)),rows,physical:hex(raw.slice(p+Number(o.storage_row[2]),p+Number(o.storage_row[2])+Number(o.storage_row[3]))),geometry:o.geometry?hex(raw.slice(p+Number(o.geometry.storage_row[2]),p+Number(o.geometry.storage_row[2])+Number(o.geometry.storage_row[3]))):null};
}return out;}
const owner=report.complete_owner_phases[0].owner,beforeInputs=inputSpans(setup,owner);for(const raw of [failed,retryClone,computed])need(same(inputSpans(raw,owner),beforeInputs),"every input descriptor/row/physical/geometry byte preserved");
const computedOwner=observeOwner(computed,[...report.input_handles,report.public_call.result]);need(same(computedOwner,report.complete_owner_phases[1].owner)&&same(identity(computed),h.after),"complete committed result Owner");
const result=report.public_call.result,lastInput=report.input_handles.at(-1),afterInputs=report.complete_owner_phases.find(p=>p.label==="released-"+lastInput);
need(report.case.inputs_first===true&&afterInputs&&same(Object.keys(afterInputs.owner.seen),[result])&&same(afterInputs.owner.seen[result],computedOwner.seen[result]),"complete output lives unchanged after both inputs are released");
const final=report.complete_owner_phases.at(-1),finalRaw=decode(final.state),finalOwner=observeOwner(finalRaw,[]);need(final.label==="all-reclaimed"&&same(finalOwner,final.owner)&&same(identity(finalRaw),report.final),"whole final Owner reclamation");
need(same(Object.fromEntries(Object.entries(finalOwner.complete_eight_tables).map(([k,v])=>[k,Object.keys(v).length])),{"1":0,"2":1,"3":0,"4":0,"5":0,"6":1,"7":0,"8":0}),"only permanent page Storage and Hold remain");
return{schema:"heptatorch.public32-partial-allocation-retry-proof.v1",status:"PASS_PARTIAL_TARGET_ALLOCATION_DISCARD_RETRY_AND_INPUT_FIRST_LIFETIME_SOURCE_ONLY",target_attempts:attempts,setup:identity(setup),first_clone:identity(firstClone),failed_trial:identity(failed),retry_clone:identity(retryClone),independent_original_clone:{returned:String(cloned),source_instructions:cloneSteps,bytes:replayed.length,every_byte_equal:true,original_committed_input_unchanged:true},complete_before_tables:beforeTables,complete_failed_tables:failedTables,complete_retry_clone_tables:retryTables,partial_objects:added,partial_geometry:{identity:identity(geometry),complete_hex:hex(geometry),shape,strides},all_input_bytes_unchanged_across_failure_retry_and_success:true,output_after_input_releases:afterInputs.owner.seen[result],final_owner:finalOwner,native:false,Python:false,Torch:false,current3204:false,production:"HOLD"};
}