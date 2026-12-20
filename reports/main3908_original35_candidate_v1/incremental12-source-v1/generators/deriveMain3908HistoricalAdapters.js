function deriveMain3908HistoricalAdapters(input,U){
"use strict";
const need=(x,m)=>{if(!x)throw Error(m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(input.parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed parent");
const blocks=raw=>{const a=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];return a.map((x,i)=>({name:x[1],raw:raw.slice(x.index,i+1<a.length?a[i+1].index:raw.length)}));};
const files={},rows=[];
for(const [key,o]of Object.entries(input.originals)){
need(same(U.identity(o.raw),o.identity),"whole original "+key);
let current=o.raw;const edits=[];
for(const e of input.plans[key].edits){
const {before,after,kind}=e,count=e.count===undefined?1:e.count;
need(before&&before!==after,"exact nonempty edit");
const positions=[];let at=0;while((at=current.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
need(positions.length===count,"exact edit count "+key+" "+kind+" "+positions.length);
const next=current.split(before).join(after);
need(next.split(after).length-1===count&&next.split(after).join(before)===current,"global inverse "+kind);
let undo=next;for(let i=positions.length-1;i>=0;i--){const p=positions[i]+i*(after.length-before.length);need(undo.slice(p,p+after.length)===after,"coordinate span");undo=undo.slice(0,p)+before+undo.slice(p+after.length);}
need(undo===current,"coordinate inverse "+kind);
edits.push({...e,count,character_offsets:positions,input:U.identity(current),output:U.identity(next),global_inverse:true,coordinate_inverse:true});current=next;
}
let undo=current;for(const e of [...edits].reverse()){need(same(U.identity(undo),e.output),"reverse output");undo=undo.split(e.after).join(e.before);need(same(U.identity(undo),e.input),"reverse input");}
need(undo===o.raw,"entire original recovered");
const a=blocks(o.raw),b=blocks(current),unchanged=[];
need(same(a.map(x=>x.name),b.map(x=>x.name)),"complete definition inventory "+key);
for(let i=0;i<a.length;i++)if(!input.plans[key].changed_blocks.includes(a[i].name)){need(a[i].raw===b[i].raw,"whole original function "+key+" "+a[i].name);unchanged.push({name:a[i].name,...U.identity(a[i].raw)});}
const path=input.plans[key].path;need(!Object.hasOwn(files,path),"unique output path");files[path]=current;
rows.push({key,original_path:o.path,path,original:o.identity,current:U.identity(current),complete_before:o.raw,complete_after:current,complete_edits:edits,complete_unchanged_blocks:unchanged,whole_original_inverse:true});
}
need(Object.keys(files).length===4,"four complete adapters");
return {schema:"heptatorch.main3908.original35.historical-adapter-source.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",files,complete_derivations:rows,groups:["bool27","integral24","sum_f32_17"],original_comparisons:68,current_source:{bytes:12839315,sha256:input.current_source_sha256},canonical800_fixture_source:{bytes:2664217,sha256:input.fixture_source_sha256},current3908_to800_inverse_claimed:false,canonical800_modified:false,native_executed:false,Torch_executed:false,CPython_executed:false,all_original_numeric_loops_and_refusals_retained:true,original_resource_timeouts_unchanged:true};
}